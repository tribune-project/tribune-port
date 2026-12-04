# Tribune: план порта Dictator на Linux (и Windows)

Tribune — общественный форк [Dictator](https://github.com/TelegramMessenger/Dictator) с портом на Linux и Windows. Проект не связан с Telegram.

Статус: черновик v2, 2026-12-04 (v2: исправлены изоляция на Windows, итоги оценок, темп upstream, контрольная точка M2). Снимок кода: `main` @ `79f796c`, зависимости из sparse-checkout `telegram-macos` @ `098396d`.

Документ для тех, кто будет писать код форка: что сейчас устроено, что мешает порту, какую архитектуру строим, кто чем занимается по неделям и сколько это стоит в человеко-днях с учётом ИИ-ассистентов.

---

## 0. Коротко

- **Ядро портируемо.** `HarnessCore` — 86,6 тыс. строк Swift. Из них ~53,7 тыс. (62%) используют только Foundation, ~14,6 тыс. (17%) требуют механических замен (CryptoKit → swift-crypto, `os.Logger` → swift-log), ~18,4 тыс. (21%) завязаны на macOS. Гостевая сторона (Debian, Hermes, `harness_mcp.py`) уже Linux.
- **Главная проблема — не ядро, а Telegram-клиент.** На macOS интерфейс агента и исполнение 343 Telegram-действий живут внутри форка Telegram for macOS (`LocalAgent` 44 тыс. + `AIAssistantUI` 25 тыс. строк на `TelegramCore`/`Postbox`/AppKit). Под Linux и Windows его нет и не будет. Его нужно заменить своим компонентом.
- **GUI-приложение не портируем.** `AgentHarnessApp` (30 тыс. строк AppKit + TGUIKit) пишем заново как веб-интерфейс поверх уже существующего API `/v1/*` в оболочке Tauri, одна кодовая база для Linux и Windows.
- **Loom-виджеты и правка экранов Telegram в MVP не входят:** `LoomUI` (62 тыс. строк) целиком на AppKit, а рисует виджеты Telegram for macOS.
- **Реалистичный объём за месяц:** Linux beta (VM на QEMU/KVM, бот-канал, локальный чат, базовый набор Telegram-действий через TDLib, веб-UI, AppImage/.deb). Это ~92 человеко-дня с ИИ, то есть 5 активных участников на 4 недели. Windows за тот же месяц — альфа ядра с VM на QEMU с ускорением WHPX при двух отдельных участниках. Полный паритет с macOS займёт 2–3 месяца.

---

## 1. Текущая архитектура

### 1.1 Схема

```
Telegram for macOS (GPLv2, отдельный репозиторий)          Dictator.app (этот репозиторий)                      Linux VM (Debian 13 arm64)
┌────────────────────────────────────┐   unix socket   ┌────────────────────────────────────────┐   vsock   ┌──────────────────────────────┐
│ AIAssistantUI  — чат «AI Assistant» │  agent.sock     │ ClientServer  /v1/* (~80 маршрутов)    │  :8642    │ Hermes API server            │
│ LocalAgent     — LocalAgentClient   │───────────────▶│ ClientPeer    проверка подписи клиента  │─────────▶│  память, навыки, инструменты  │
│                — 343 действия на    │◀── poll ───────│ ActionBroker  очередь действий          │           │  opencode, плагины           │
│                  TelegramCore       │ /v1/actions/*   │ AgentLink     сессии, стриминг          │◀─────────│ harness_mcp.py               │
│ AssistantStudio — add-ons, Loom     │                 │ ProxyServer   :8080, ключ модели        │   :8080   │  mcp__telegram__*, mcp__mac__*│
│ Loom (LoomUI)   — рендер виджетов   │                 │ ToolRouter    ~30 сервисов инструментов │           └──────────────────────────────┘
└────────────────────────────────────┘                 │ SecretStore   Keychain                  │
                                                       │ HarnessVirtualMachine  Virtualization.fw│
Bot API (телефон) ◀── long poll ──────────────────────▶│ TelegramBotRunner  удалённый бот        │
                                                       │ Dictation, MacScripts, agent-desktop    │
                                                       │ AgentHarnessApp  (AppKit UI, меню-бар)  │
                                                       └────────────────────────────────────────┘
```

### 1.2 Компоненты и объём

| Компонент | Где | Строк | Платформа | Роль |
|---|---|---:|---|---|
| `HarnessCore` | `Sources/HarnessCore` | 86 644 | в основном Foundation | VM, прокси, сокеты, очередь действий, политики, память, плагины, бот, диктовка |
| `AgentHarnessApp` | `Sources/AgentHarnessApp` | 29 915 | AppKit, TGUIKit, SwiftUI, Metal | окно и меню-бар: настройка, модель, секреты, разрешения, активность |
| `AgentHarness` (CLI `agent-harness`) | `Sources/AgentHarness` | 406 | Foundation | то же ядро для скриптов и тестов |
| `DictatorSetup` + `dictator` | `Sources/DictatorSetup`, `DictatorTool` | 1 036 | Foundation | помощник установки и MCP-сервер для внешних агентов |
| `LoomWidgetKit` | `Sources/LoomWidgetKit` | 402 | AppKit через Loom | компиляция и проверка виджетов |
| Тесты | `Tests/` | 53 254 | XCTest | основа проверки порта |
| `agent-desktop` (Vercel, Apache-2.0) | `third-party/agent-desktop` | Rust | **уже есть `crates/linux` (124 тыс.) и `crates/windows` (79 тыс.)** | управление приложениями через дерево доступности |
| Внешние: `LocalAgent` | telegram-macos | 43 877 | TelegramCore, Postbox, AppKit | клиент сокета и исполнение 343 Telegram-действий |
| Внешние: `AIAssistantUI` | telegram-macos | 25 340 | Cocoa, TGUIKit | чат, лист сопряжения, настройки |
| Внешние: `Loom` | telegram-macos | ~222 000 | `LoomCore`/`LoomCompiler` почти чистый Swift, `LoomUI` на AppKit | язык и движок UI |
| Внешние: `TGUIKit`, `ColorPalette`, `NeuralActivityUI` | telegram-macos | ~41 800 | AppKit | только для `AgentHarnessApp` |

### 1.3 Ключевые потоки

1. **Чат.** Telegram → `POST /v1/message` → `AgentLink` → Hermes в VM по vsock 8642 → стриминг ответа обратно.
2. **Инструменты агента.** Hermes вызывает `mcp__<service>__<tool>` → `harness_mcp.py` → `ProxyServer` (vsock 8080) `/harness/<service>/<tool>` → `ToolRouter` → `ToolHandler`.
3. **Telegram-действия.** Агент ставит действие в `ActionBroker` → Telegram опрашивает `/v1/actions/next`, проверяет политику (Allow/Ask/Never), исполняет через `TelegramCore`, отдаёт `/v1/actions/result`. Каталог — `telegram-tools.json` (343 инструмента, 17 групп).
4. **Модель.** Ключ провайдера хранится только на хосте. `ProxyServer` подставляет его, ограничивает маршруты, модели, `max_tokens` и дневной лимит.
5. **Бот-канал.** `TelegramBotRunner` опрашивает Bot API с хоста, сопряжение по `/pair <code>`, тот же поток `/v1/message`. **Этот канал не требует Telegram for macOS.**

### 1.4 Модель безопасности, на которую опирается macOS-версия

- Ключ модели никогда не попадает в VM; у VM только vsock-каналы (и NAT, если включён интернет).
- `agent.sock` 0600 + проверка code signature клиента (`ClientPeer`, team `6N38VWS5BX`, hardened runtime).
- Политики, сопряжение и Lockdown хранятся в Keychain (`StateSeal`, `PairingSeal`): правка файлов не ослабит правила.
- Обновления подписаны DSA/Ed25519 (`AppUpdates`), golden-образы подписаны ключом Telegram и раздаются через канал обновлений Telegram.

---

## 2. Карта портируемости

| Подсистема | Файлы (основные) | Что на macOS | Замена на Linux | Замена на Windows | Сложность |
|---|---|---|---|---|---|
| Гипервизор | `HarnessVirtualMachine.swift` (233), `Harness+Computer.swift`, `VMStorage.swift`, `Harness+DiskCopies.swift` | Virtualization.framework, EFI, virtio-vsock/fs/net, APFS-клоны | QEMU/KVM (`vhost-vsock-pci`, virtiofsd, passt/slirp, QMP), qcow2 backing files или reflink | тот же QEMU с ускорением WHPX (любой выпуск Windows); virtio-serial в именованный канал вместо vsock; 9p или передача файлов по каналу вместо virtiofs | Высокая |
| Гостевой образ | `ImageStore.swift`, `GoldenBuilder.swift`, `scripts/golden*` | Debian arm64 raw, сборка на Apple Silicon | только Debian amd64, сборка в Linux CI | тот же amd64-образ | Средняя |
| Секреты и печати | `SecretStore.swift`, `StateSeal.swift`, `PairingSeal.swift`, `Harness+Credentials.swift` | Keychain с ACL | Secret Service (libsecret) с запасным зашифрованным файлом | DPAPI / Credential Manager | Средняя |
| Проверка клиента сокета | `ClientPeer.swift`, `ClientServer.swift` | `SecCode`, audit token | `SO_PEERCRED` → `/proc/<pid>/exe` → хэш или путь из allowlist | named pipe + `GetNamedPipeClientProcessId` + Authenticode | Средняя |
| Сокеты, процессы | `UnixSocketClient.swift`, `ProxyServer.swift`, `GuestGuardian.swift` и др. (`import Darwin`) | Darwin, kqueue | Glibc, epoll/Dispatch | WinSDK, AF_UNIX (Win10 1803+) или named pipes | Низкая (Linux) / Средняя (Win) |
| Криптография, логи | 24 файла `CryptoKit`, 11 `os` | CryptoKit, os.Logger | swift-crypto (тот же API), swift-log | так же | Низкая |
| HTTP-клиент | 15 файлов `URLSession` | URLSession | `FoundationNetworking` (curl); проверить стриминг и WebSocket | так же | Низкая–средняя |
| Медиа и on-device AI | `Tools/MediaTools.swift`, `Tools/OnDeviceAI.swift`, `TextLanguage.swift` | AVFoundation, Vision, Speech, NaturalLanguage, FoundationModels | ffmpeg/ffprobe, tesseract, whisper.cpp, fastText-lid, либо вынести в VM | так же | Средняя |
| Диктовка | `Dictation/*` (~6 000 строк) | event tap, Carbon hotkeys, Speech, HUD на Metal, буфер обмена | PipeWire/Pulse, whisper.cpp, горячие клавиши через portal GlobalShortcuts или evdev, ввод текста через wtype/ydotool/xdotool | WASAPI, RegisterHotKey, SendInput | Высокая (Wayland) |
| Управление компьютером | `MacMCP.swift`, `MacAccess.swift`, `MacRender.swift`, `agent-desktop` | AX API, helper | `agent-desktop` linux (AT-SPI), уже написан | `agent-desktop` windows (UIA), уже написан | Низкая–средняя |
| AppleScript | `MacScripts.swift`, `XcodeAutopilot.swift` | osascript | набор `LinuxScripts`: xdg-open, notify-send, D-Bus (MPRIS), wl-copy/xclip | PowerShell-сценарии | Средняя |
| Календарь | `EventKitCalendarStore.swift`, `Tools/MacCalendarTools.swift` | EventKit | убрать (остаётся плагин Google Calendar) или CalDAV | убрать | Низкая |
| Обновления | `Updates/AppUpdates.swift` | Sparkle-подобный appcast, подпись Telegram | GitHub Releases + minisign/Ed25519 своего ключа; AppImage update info | winget/MSIX | Низкая |
| Пути | `MacFiles.swift`, `MacRuntimes.swift`, `AddonProfiles.swift`, `DiagnosticsBundle.swift` | `~/Library/Application Support`, `.app/Contents` | XDG (`$XDG_DATA_HOME/tribune` и т. д.) | `%APPDATA%\Tribune` | Низкая |
| «Утка», рендер | `DuckRender/*` | Metal, CoreGraphics | отключить в MVP | отключить | — |
| GUI | `AgentHarnessApp` | AppKit, TGUIKit | веб-UI в Tauri | тот же | Высокая (новый код) |
| Telegram-клиент | `LocalAgent`, `AIAssistantUI` (внешние) | форк Telegram for macOS | бот-канал + свой `tg-bridge` на TDLib + локальный чат в UI | тот же | **Очень высокая** |
| Loom-виджеты, add-ons | `LoomWidgetKit`, `GuestWidgets.swift`, `GuestAddons.generated.swift` | рисует Telegram for macOS | MVP: отключить; позже — HTML/Mini App в локальном чате | так же | Высокая |

---

## 3. Блокеры

Приоритет: **P0** — без решения форк не стартует или не имеет смысла; **P1** — без решения нет MVP; **P2** — влияет на паритет.

| # | Блокер | Приоритет | Суть | Решение | Владелец |
|---|---|---|---|---|---|
| B1 | **Лицензия** | P0 | В репозитории Dictator **нет файла LICENSE**, а значит по умолчанию «все права защищены». Telegram for macOS — GPLv2, у Loom в sparse-checkout лицензии не видно. Публичный форк без ясной лицензии юридически уязвим. | Выяснить лицензию у правообладателя (TelegramMessenger) или получить её явно. Форк на GitHub разрешён правилами GitHub (форки публичных репозиториев всегда публичны), но до ответа не распространяем сборки и держим производный от Dictator код только в GitHub-форке; код, полученный из GPL-частей, — только под GPLv2. | Лид |
| B2 | **Нет Telegram-клиента под Linux/Windows** | P0 | Чат «AI Assistant» и исполнение 343 действий живут в Telegram for macOS (`LocalAgent` на `TelegramCore`, только Apple-платформы). | Три слоя: (1) бот-канал `TelegramBotRunner` как основной вход, он уже есть; (2) локальный чат в веб-UI поверх `/v1/message`; (3) новый процесс `tg-bridge` на TDLib, который говорит с ядром тем же протоколом, что `LocalAgentClient` (`/v1/actions/next`, `/v1/actions/result`, `/v1/confirm`, `/v1/status`). Ядро при этом почти не меняется. | Команда Telegram |
| B3 | **Зависимость от инфраструктуры Telegram** | P0 | Golden-образы и appcast раздаются через канал обновлений Telegram и подписаны его ключом; `ServerlessDeployProxy` → `cloud.telegram.org`; Mini Apps на `tgcloud.ai`; `assets.fetch` через клиента Telegram. Форку это недоступно. | Свои ключи Ed25519, раздача образов через GitHub Releases или S3; tgcloud/Mini Apps отключить или заменить на свой туннель (cloudflared, есть плагин `tunnel`). | DevOps |
| B4 | **Гипервизор** | P1 | `Virtualization.framework` есть только на macOS. Нужны vsock, virtiofs, NAT, балун памяти, консоль, корректная остановка, снапшоты диска. | Протокол `Hypervisor` в ядре; Linux — QEMU/KVM (`/dev/kvm`, `/dev/vhost-vsock` — пользователь должен быть в группе `kvm`); Windows — тот же QEMU с ускорением WHPX: он работает в любом выпуске Windows 10/11, включая Home, а Hyper-V есть только в Pro, Enterprise и Education. Канал к гостю идёт через virtio-serial в именованный канал Windows, который может открыть только текущий пользователь (в QEMU под Windows нет vhost-vsock, а TCP-порт на localhost был бы открыт любому локальному процессу). Чтобы включить компонент «Платформа гипервизора Windows», один раз нужны права администратора. **WSL2 отвергнут:** по умолчанию в гостя смонтированы диски Windows (`/mnt/c`) и из гостя можно запускать `.exe` на хосте; отключается это в `/etc/wsl.conf` внутри гостя, который root агента может вернуть, а все WSL-дистрибутивы делят одну VM и ядро. | Команда VM |
| B5 | **Образ под amd64** | P1 | Образ собирается только для arm64 на Apple Silicon (`dictator-arm64.raw.zst`), lock-файлы Python для Deep Memory тоже только для arm64. | Перенести `golden-build.sh` на Linux + QEMU, добавить amd64-локи, собирать в CI. Запасной путь (provision из `cloud.debian.org`) уже есть в коде. | Команда VM |
| B6 | **Swift на Linux/Windows** | P1 | В коде **ноль** `#if os(...)`, он никогда не собирался вне macOS. `NSObject`-делегаты, `import Darwin`, `Security`, `Bundle.module`, `FoundationNetworking`. Таргет `HarnessObjC` содержит Objective-C (`@try/@catch` для NSException), а ObjC runtime на Linux нет; его используют только диктовка и «утка». | Этап «скомпилировать любой ценой»: заглушки под `#if os(macOS)`, затем слой абстракции платформы (PAL). Toolchain — Swift 6.x (официальные образы для Linux и Windows). | Команда Core |
| B7 | **Модель безопасности слабее** | P1 | Нет аналога code signing для проверки клиента сокета; Secret Service доступен любому процессу того же пользователя; печать политик в Keychain нечем заменить один к одному. | `SO_PEERCRED` + allowlist бинарников по хэшу; сокет в `$XDG_RUNTIME_DIR` с 0600; токен сопряжения для UI и `tg-bridge`; честно описать в документации, от чего это не защищает. Опционально — запуск ядра отдельным системным пользователем. | Security |
| B8 | **Нет GUI** | P1 | 30 тыс. строк AppKit не переносятся. | Новый веб-UI (Tauri v2 + Svelte или React) поверх `/v1/*`; приложение в трее; уведомления для подтверждений. | Frontend |
| B9 | **ToS и баны TDLib** | P1 | Автоматические действия от имени пользователя через сторонний клиент (userbot) нарушают flood-лимиты и могут привести к блокировке аккаунта. Нужен свой `api_id`. | Каждый пользователь вводит свой `api_id`/`api_hash`; консервативные лимиты; все действия на запись по умолчанию в режиме Ask; бот-канал как безопасный вариант по умолчанию. | Команда Telegram |
| B10 | **Расхождение с upstream** | P1 | Upstream делает 32–88 коммитов в день (замер 1–3 декабря 2026), большая часть — в `HarnessCore`. Если форк расходится хотя бы неделю, мерж превращается в отдельный проект. | Не переписывать, а оборачивать: macOS-код остаётся под `#if os(macOS)`, Linux-реализации — в новых файлах `Platform/Linux/*`. **Ежедневная** автоматическая синхронизация: CI вливает upstream в ветку порта и открывает PR, при конфликте создаёт issue `upstream-conflict`; разбирает дежурный в тот же день. | Лид + Core |
| B11 | **Wayland** | P2 | Глобальные горячие клавиши, ввод текста и захват экрана на Wayland ограничены; пути различаются для GNOME, KDE и wlroots. | portal GlobalShortcuts/RemoteDesktop где доступны, `ydotool` (uinput) как запасной путь, X11 — отдельная ветка. Диктовка выходит после MVP. | Desktop |
| B12 | **Loom-виджеты и add-ons** | P2 | Без Telegram for macOS их негде рисовать; `LoomUI` на AppKit. | MVP: отключить инструменты виджетов и add-ons в каталоге. Позже — рендер HTML или Mini App в локальном чате. | Frontend (после MVP) |
| B13 | **On-device AI Apple** | P2 | Speech, Vision, NaturalLanguage, FoundationModels. | whisper.cpp, tesseract, fastText-lid; FoundationModels убрать. | Desktop |

---

## 4. Целевая архитектура форка

```
                  ┌────────────── Tribune Desktop (Tauri v2, Linux/Windows) ────────────────┐
                  │ Setup · Model · Secrets · Permissions · Plugins · Activity · Chat · Tray │
                  └───────────────┬──────────────────────────────────────────────────────────┘
                                  │ HTTP /v1/* через unix socket (Linux) / named pipe (Windows) + токен
┌──────────────┐  /v1/actions/*   ▼
│ tg-bridge    │◀──────────▶ ┌──────────────────────────── tribuned (HarnessCore, Swift) ──────────────────────────────┐
│ (TDLib)      │             │ ClientServer · AgentLink · ProxyServer · ToolRouter · ActionBroker · TelegramBotRunner   │
│ 343 → MVP 80 │             │ ─────────────────────────── Platform Abstraction Layer ──────────────────────────────── │
└──────────────┘             │ Hypervisor · SecretVault · PeerAuthenticator · AppPaths · Notifier · Updater ·           │
                             │ MediaProbe · SpeechToText · OCR · HotkeyService · TextInjector · AudioCapture ·          │
                             │ DesktopControl(agent-desktop) · HostScripts                                               │
                             │   macOS impl (как сейчас)  │  Linux impl (QEMU, libsecret…)  │ Windows impl (WHPX, DPAPI…)   │
                             └────────────────────────────────────┬────────────────────────────────────────────────────┘
                                                                  │ vsock (Linux) / virtio-serial через именованный канал (Windows)
                                                       ┌──────────▼──────────┐
                                                       │ Debian amd64 гость  │  без изменений: Hermes, harness_mcp.py
                                                       └─────────────────────┘
```

Решения, которые принимаем сразу и больше не обсуждаем:

1. **Ядро остаётся на Swift.** Переписывать 86 тыс. строк на Rust или Go дольше, чем портировать, и это отрежет мержи из upstream.
2. **Ядро — демон `tribuned`**, CLI — `tribune` (systemd user service на Linux, служба или фоновый процесс на Windows); UI — отдельный процесс. На macOS всё остаётся как есть.
3. **`tg-bridge` — отдельный процесс** с протоколом `LocalAgentClient`. Язык выбирает команда Telegram в первую неделю: Rust (`tdlib-rs`) или Python (`python-telegram`/`aiotdlib`). Рекомендация — Rust: та же сборка, что у `agent-desktop`, один бинарник.
4. **Гипервизор на Linux — QEMU/KVM.** Cloud Hypervisor держим как вариант на будущее (его гибридный vsock через unix-сокет не требует прав на `/dev/vhost-vsock`).
5. **Windows-VM — тот же QEMU с ускорением WHPX.** Он работает в любом выпуске Windows, переиспользует бэкенд Linux (WP3) и держит агента в настоящей VM. Hyper-V оставил бы за бортом Windows Home, а WSL2 не изолирует агента (см. B4). Бэкенд на Hyper-V можно добавить позже, если WHPX окажется слишком медленным.
6. **Каталог Telegram-инструментов** получает флаг `platforms`; инструменты, которые `tg-bridge` ещё не умеет, не попадают в MCP-схемы.
7. **Только x86_64.** Хосты на arm64 не планируются. Пользователи Asahi могут запустить оригинальный Dictator на macOS; у Raspberry Pi не хватает памяти и скорости диска для VM; в облачных ARM-серверах (Oracle Ampere, AWS Graviton) обычно нет вложенной виртуализации, то есть нет `/dev/kvm` для запуска VM; Windows на Snapdragon — ниша. Поддержка добавила бы CI на ARM и тесты к каждому релизу почти без пользователей. Код остаётся независимым от архитектуры (без зашитых имён образов и типов машин QEMU), поэтому порт на arm64 силами сообщества останется небольшой задачей, и такие PR приветствуются.

---

## 5. Объём работ и оценки

Оценки в **человеко-днях (чд)**. «Без ИИ» — опытный разработчик вручную. «С ИИ» — тот же разработчик с Claude Code/Codex в цикле «компиляция → тесты → правка». Коэффициент экономии разный: механический порт ×0,3–0,4, новая инфраструктура ×0,6, UI ×0,5, интеграция и отладка VM ×0,6–0,8 (ИИ слабо помогает там, где нужно смотреть на живую систему).

### 5.1 Linux MVP (цель месяца)

| WP | Пакет работ | Содержание | Без ИИ | С ИИ | Зависит от |
|---|---|---|---:|---:|---|
| WP0 | Форк и инфраструктура | лицензия (B1), ребрендинг, вендоринг нужных внешних пакетов, Docker-образ Swift 6, CI (GitHub Actions: build + test), доска задач | 6 | 4 | — |
| WP1 | Сборка ядра на Linux | `Package.swift` с условными таргетами; убрать AppKit/Loom из графа зависимостей ядра; swift-crypto, swift-log, `FoundationNetworking`, `Glibc`; заглушки для macOS-файлов | 20 | 7 | WP0 |
| WP2 | Слой абстракции платформы (PAL) | протоколы из §4, macOS-реализация = текущий код, внедрение через `Harness` | 10 | 5 | WP1 |
| WP3 | Гипервизор QEMU/KVM | конфиг, vsock в обе стороны (`AF_VSOCK`; CID выбирается свободный и сохраняется в конфиг, иначе две VM на одной машине конфликтуют), virtiofsd, passt/slirp NAT, QMP (остановка, балун, статистика), серийная консоль в лог, снапшоты (qcow2 backing / reflink), восстановление после аварии | 16 | 10 | WP2 |
| WP4 | Образ amd64 | `golden-build.sh` на Linux, amd64-локи Hermes и Deep Memory, provision из `cloud.debian.org`, подпись и раздача своими ключами | 9 | 6 | WP3 |
| WP5 | Безопасность | `SecretVault` (libsecret + запасной вариант), `StateSeal`/`PairingSeal` поверх vault, `PeerAuthenticator` (`SO_PEERCRED`), токены для UI и `tg-bridge`, модель угроз | 10 | 6 | WP2 |
| WP6 | Бот-канал на Linux | прогнать `TelegramBotRunner` и связанные тесты, подтверждения через бота как основной путь Ask | 5 | 3 | WP1, WP5 |
| WP7 | `tg-bridge` на TDLib (MVP) | авторизация (телефон, код, 2FA, QR), протокол `/v1/actions/*` и `/v1/confirm`, движок политик (Allow/Ask/Never, запрет секретных чатов и 777000, блокированные чаты), ~80 инструментов: чтение, поиск, отправка, ответы, файлы, папки, контакты | 30 | 15 | WP1 |
| WP8 | Desktop UI (Tauri) | трей; экраны Setup, Model/ChatGPT OAuth, Secrets, Telegram policy, Plugins, Activity/journal, Computer/VM; диалоги подтверждений; **локальный чат** со стримингом `/v1/message` | 30 | 15 | WP1 (API) |
| WP9 | Хостовые инструменты | `MediaTools` → ffmpeg; OCR/STT → tesseract/whisper.cpp; `HostScripts` для Linux; встроить `agent-desktop` linux; XDG-пути; убрать EventKit и Xcode | 14 | 8 | WP2 |
| WP11 | Пакеты и обновления | AppImage + .deb (+ AUR), systemd user unit, автозапуск, проверка обновлений через GitHub Releases с подписью | 6 | 4 | WP8, WP4 |
| WP12 | Тесты | запустить 53 тыс. строк тестов на Linux, пометить macOS-only, интеграционный тест «VM → Hermes → ответ» в CI с KVM | 12 | 6 | WP1 |
| WP13 | Документация | README форка, установка, модель угроз, гайд контрибьютора, AGENTS.md/CLAUDE.md для ИИ-агентов | 4 | 3 | — |
| | **Итого Linux MVP** | | **172** | **92** | |

### 5.2 После MVP (Linux, паритет)

| WP | Пакет | Без ИИ | С ИИ |
|---|---|---:|---:|
| WP7b | Остальные ~260 Telegram-инструментов в `tg-bridge` | 40 | 20 |
| WP10 | Диктовка: PipeWire, whisper.cpp, горячие клавиши (portal/evdev), ввод текста, HUD | 18 | 10 |
| WP14 | Виджеты и add-ons через HTML/Mini App в локальном чате | 20 | 12 |
| WP15 | Desktop view (SPICE/VNC вместо `VZVirtioGraphics`) | 6 | 4 |
| | **Итого** | **84** | **46** |

### 5.3 Windows

| WP | Пакет | Без ИИ | С ИИ |
|---|---|---:|---:|
| W1 | Сборка ядра на Swift for Windows: WinSDK-сокеты, named pipes, `Process`, пути | 14 | 8 |
| W2 | `Hypervisor` на Windows: бэкенд QEMU из WP3 с ускорением WHPX, virtio-serial через именованный канал вместо vsock, общая папка через 9p или канал (сначала спайк), включение «Платформы гипервизора Windows» | 18 | 10 |
| W3 | DPAPI/Credential Manager, проверка клиента pipe | 5 | 3 |
| W4 | Инсталлятор (MSIX или NSIS через Tauri), автозапуск, обновления | 5 | 3 |
| W5 | Хостовые инструменты и `agent-desktop` windows | 7 | 4 |
| W6 | Диктовка (WASAPI, RegisterHotKey, SendInput) | 10 | 6 |
| | **Итого Windows** (UI и `tg-bridge` переиспользуются) | **59** | **34** |

### 5.4 Сводка

| Объём | Без ИИ | С ИИ | Людей на 4 недели (по 5 чд в неделю) |
|---|---:|---:|---:|
| Linux MVP | 172 | 92 | ~5 |
| + Windows alpha (W1–W5) | 49 | 28 | +1,5 |
| Полный паритет Linux + Windows | 315 | 172 | ~8,5, или 5 человек на 7 недель |

**Вывод про «месяц»:** Linux beta за месяц реальна при пяти людях, которые реально закрывают задачи (не «присоединились в чат»), и при условии, что B1 и B3 решены в нулевую неделю. Windows за месяц даёт альфу: ядро, VM и UI без диктовки. Полный паритет с macOS займёт ещё 4–6 недель.

---

## 6. Команда и роли

Имён пока нет, поэтому роли. Минимум для Linux MVP — 5 человек плюс лид; для Windows нужны ещё 1–2.

| Роль | Кол-во | Профиль | Пакеты |
|---|---:|---|---|
| **L — Лид/мейнтейнер** | 1 | знает Swift и архитектуру ядра | B1, PAL-интерфейсы (WP2), ревью всех PR, rebase на upstream, решения по каталогу |
| **C — Core** | 1 | Swift, Linux, SwiftPM | WP1, WP2 (реализация), WP12 |
| **V — VM/Infra** | 1 | QEMU/KVM, Debian, образы | WP3, WP4, WP15 |
| **S — Security** | 0,5 | Linux IPC, libsecret, угрозы | WP5, аудит перед релизом |
| **T — Telegram** | 1–2 | TDLib, Telegram API | WP6, WP7, WP7b |
| **F — Frontend** | 1 | Tauri, TS/Svelte или React | WP8, WP14 |
| **D — Desktop/DevOps** | 1 | Linux-десктоп, упаковка, CI | WP0 (CI), WP9, WP11, WP10 |
| **W — Windows** | 1–2 | Windows, QEMU/WHPX, Swift for Windows | W1–W6, с недели 2 |

---

## 7. Календарь: кто, когда и что делает

Неделя 0 — подготовка (2–3 дня до старта). Недели 1–4 — разработка. Каждая неделя заканчивается контрольной точкой (milestone) с демонстрацией.

### Неделя 0: подготовка (лид + DevOps)

| Кто | Задача | Готово, когда |
|---|---|---|
| L | B1: выяснить лицензию; решить, когда открывать витрину | есть письменный ответ или решение |
| L | Нарезать задачи WP0–WP13 на issue по 0,5–2 чд с критериями приёмки; доска | ≥ 60 issue, у каждого метка WP и роль |
| L | Набросать PAL-протоколы (сигнатуры) и правила `#if os(...)` | `Platform/README.md` в форке |
| D | Docker-образ Swift 6 + CI-заготовка (сборка падает, но запускается) | зелёный пайплайн «hello» |
| L | AGENTS.md для ИИ-агентов: правила форка, как гонять сборку и тесты | ✅ файл в репозитории; дополнить командами сборки, когда они появятся |

### Неделя 1: «собирается и грузит VM»

| Кто | Задача | Результат |
|---|---|---|
| C | WP1: ядро собирается на Linux (заглушки для macOS-файлов), `agent-harness --help` запускается | `swift build` зелёный в CI |
| L + C | WP2: PAL-протоколы в коде, macOS-реализации через перенос существующего кода | macOS-сборка upstream не сломана |
| V | WP3: QEMU поднимает Debian amd64 cloud image, vsock 8642/8080 в обе стороны (отдельной утилитой; в ядро встраивается в неделю 2, когда готов WP2) | ping по vsock хост ↔ гость |
| S | WP5: `SecretVault` на libsecret, `PeerAuthenticator` на `SO_PEERCRED` — отдельным модулем, в ядро встраивается в неделю 2 | unit-тесты |
| T | WP7: прототип на TDLib — авторизация, `getChats`, `sendMessage`; выбор языка `tg-bridge` | демо-скрипт |
| F | WP8: каркас Tauri, трей, экран Status через `/v1/status` (на моке) | окно открывается на Linux и Windows |
| D | WP0: CI с тестами; WP9: XDG-пути и ffmpeg-обёртка | CI гоняет `swift test` |

**M1 (конец недели 1):** `agent-harness` на Linux стартует VM через QEMU, Hermes отвечает на запрос из CLI.

### Неделя 2: «первое сообщение»

| Кто | Задача | Результат |
|---|---|---|
| C | WP12: тесты HarnessCore на Linux, macOS-only помечены | ≥ 70% тестов зелёные |
| V | WP3: virtiofs, NAT, QMP-остановка, восстановление; WP4: provision без golden-образа | полный setup с нуля на чистой машине |
| S + C | WP5: `StateSeal`/`PairingSeal` поверх vault, токены клиента | сопряжение UI ↔ демон |
| T | WP6: бот-канал на Linux; WP7: протокол `/v1/actions/*`, движок политик, 20 инструментов чтения и поиска | агент читает чаты через `tg-bridge` |
| F | WP8: Setup, Model (ключ API + ChatGPT OAuth), Secrets, локальный чат со стримингом | можно настроить и поговорить из UI |
| D | WP9: `agent-desktop` linux в сборке, `HostScripts` | инструменты `mac__*` → `desktop__*` |
| W | W1: ядро собирается на Swift for Windows | `swift build` на Windows-раннере |

**M2 (конец недели 2):** на чистом Linux пользователь ставит из исходников, проходит настройку через CLI (`tribune setup`, на базе существующего `dictator setup`), пишет боту в Telegram с телефона и получает ответ агента из VM.

### Неделя 3: «фичи»

| Кто | Задача | Результат |
|---|---|---|
| T (×2) | WP7: инструменты на запись (send, reply, forward, files, folders, contacts) с Ask; подтверждения в UI и в боте | ~80 инструментов MVP |
| F | WP8: Telegram policy, Plugins, Activity/journal, Computer/VM, уведомления-подтверждения | все экраны MVP |
| V | WP4: amd64 golden-образ в CI, подпись своим ключом, раздача через Releases | установка < 5 минут на хорошем канале |
| C | Плагины (`plugins/*.md`) на Linux, отключение недоступных инструментов по флагу `platforms` | каталог честный |
| D | WP11: AppImage + .deb + systemd user unit | пакет ставится и стартует |
| S | Ревью IPC и секретов, модель угроз в документации | документ + исправленные находки |
| W | W2: бэкенд QEMU + WHPX (связь с гостем через именованный канал) | Hermes отвечает на Windows из CLI |

**M3 (конец недели 3):** feature-complete Linux alpha: UI, бот, локальный чат, ~80 Telegram-действий с политиками, пакеты.

### Неделя 4: «стабилизация и релиз»

| Кто | Задача | Результат |
|---|---|---|
| Все | Багфикс по результатам тестирования сообщества (Ubuntu 24.04, Fedora 41, Arch; GNOME, KDE) | 0 блокирующих багов |
| C + L | Разбор накопившихся PR синхронизации с upstream, финальная проверка, что macOS-сборка не сломана | форк мержабелен |
| S | Аудит перед релизом | чек-лист закрыт |
| D | Подписанный релиз, страница загрузки, AUR | `v0.1.0-beta` |
| F / D | Если остаётся время — начать WP10 (диктовка) или WP14 | задел на v0.2 |
| W | W3–W5: секреты, инсталлятор, `agent-desktop` windows | `v0.1.0-alpha-windows` |
| L + все | WP13: документация, ретро, план v0.2 | опубликовано |

**M4 (конец недели 4):** Linux `v0.1.0-beta`, Windows `v0.1.0-alpha`.

### Критический путь

`B1 → WP1 → WP2 → WP3 → WP4 → интеграционный тест → релиз`. Любая задержка здесь сдвигает весь месяц. WP7 (`tg-bridge`) и WP8 (UI) идут параллельно, против мока API, и не блокируют критический путь до недели 3: M2 проверяется через CLI, UI-настройка входит только в M3.

---

## 8. Как использовать ИИ, чтобы оценки сбылись

- **Порт «компилятор как оракул»** (WP1, W1): агент в Docker-контейнере крутит цикл `swift build` → правка до зелёной сборки, одна директория или подсистема на задачу. Человек ревьюит только `#if`-границы и заглушки.
- **Тесты как спецификация** (WP12, WP7): 53 тыс. строк тестов уже описывают поведение. Для `tg-bridge` сначала генерируем контрактные тесты из `telegram-tools.json` (схема → ожидаемый вызов TDLib), потом реализацию.
- **Каталог → код** (WP7, WP7b): каждый из 343 инструментов — отдельная задача «схема из JSON + метод TDLib + тест». Хорошо распараллеливается между людьми и агентами.
- **Где ИИ не экономит:** отладка QEMU и vsock, Wayland, поведение TDLib на живом аккаунте, ревью безопасности. Здесь закладываем человеческое время, и коэффициенты в §5 это учитывают.
- **Правила для PR от ИИ:** каждый PR с тестом; не больше ~400 строк изменений; ревью человеком из соответствующей роли; изменения в `Platform/*` и в безопасности — только с ревью S или L.

---

## 9. Риски

| Риск | Вероятность | Влияние | Митигация |
|---|---|---|---|
| Лицензия не позволяет публичный форк (B1) | средняя | критическое | решить в неделю 0; запасной план — держать витрину приватной или переписать спорные части «в чистой комнате» |
| Участники сообщества отваливаются после недели 1 | высокая | высокое | issue по 0,5–2 чд, у каждой роли есть дублёр, еженедельные демо |
| Upstream меняется быстрее, чем мы мержим (B10) | высокая | высокое | PAL вместо переписывания, ежедневный автоматический PR синхронизации и дежурный |
| Баны аккаунтов через TDLib (B9) | средняя | высокое | бот-канал по умолчанию, Ask на запись, лимиты, предупреждение в UI |
| Права на `/dev/kvm` и `/dev/vhost-vsock` у пользователей | высокая | среднее | проверка в `tribune doctor`, понятная инструкция, udev-правило в .deb |
| Праздники: при старте 7 декабря недели 3–4 приходятся на 24 декабря – 6 января | высокая | высокое | сдвинуть старт на январь или заранее спросить участников о доступности и считать недели 3–4 за половину |
| Сюрпризы `FoundationNetworking` (стриминг SSE, WebSocket) | средняя | среднее | spike в неделю 1; запасной путь — AsyncHTTPClient |
| Swift for Windows нестабилен для такого объёма | средняя | среднее | Windows — альфа, сроки не давят на Linux |
| QEMU с WHPX медленнее или менее стабилен, чем KVM | средняя | среднее | замерить в спайке W2; запасной вариант — бэкенд Hyper-V для выпусков Pro |
| Hermes или гостевые пакеты не собираются под amd64 | низкая | среднее | provision-путь из `cloud.debian.org` уже существует |

---

## 10. Что сделать в первые 48 часов

1. Лид: написать правообладателю по B1. ✅ Форки в организации `tribune-project` созданы, витрина `tribune-port` пока приватная.
2. Лид: открыть витрину, доску задач и канал координации; объявить набор на роли C, V, T, F, D, S, W.
3. DevOps: Docker-образ Swift 6 + CI, который хотя бы запускает `swift build`.
4. Core: ветка `linux/compile` от `tribune` в `tribune-project/Dictator`, первая цель — `HarnessCore` без `AgentHarnessApp` и `LoomWidgetKit`; из `HarnessObjC` на Linux оставить только C-часть (`DuckSharedMemory.c`), `HarnessObjC.m` — под macOS.
5. VM: на машине с `/dev/kvm` поднять Debian amd64 cloud image в QEMU с `vhost-vsock-pci` и проверить соединение хост ↔ гость.
