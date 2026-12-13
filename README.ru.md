<div align="center">

<h1><picture><source media="(prefers-color-scheme: dark)" srcset="brand/tribune-wordmark-reversed.svg"><img src="brand/tribune-wordmark.svg" alt="Tribune: Telegram Dictator для Linux и Windows" width="360"></picture></h1>

**Telegram Dictator для Linux и Windows.** Открытый self-hosted ИИ-агент для Telegram.
Порт [Dictator](https://github.com/TelegramMessenger/Dictator) от Telegram, который делает сообщество: агент работает в изолированной виртуальной машине, читает и действует в вашем Telegram только в рамках заданных вами разрешений и никогда не видит ваш API-ключ модели.

[English](README.md) · **Русский**

[![License: Apache-2.0](https://img.shields.io/badge/license-Apache--2.0-3A3A3E.svg?labelColor=161617&color=3A3A3E)](LICENSE)
![Status: pre-alpha](https://img.shields.io/badge/status-pre--alpha-E3A535.svg?labelColor=161617)
![Platforms: Linux | Windows](https://img.shields.io/badge/platforms-Linux%20%7C%20Windows-3A3A3E.svg?labelColor=161617&color=3A3A3E)
[![Contributors welcome](https://img.shields.io/badge/contributors-welcome-3A3A3E.svg?labelColor=161617&color=3A3A3E)](CONTRIBUTING.ru.md)

</div>

> **Статус: pre-alpha, устанавливать пока нечего.** Порт в работе, мы ищем участников.
> Tribune — проект сообщества. Он **не связан с Telegram, не одобрен и не поддерживается им**.

<p align="center"><img src="brand/hero.png" alt="Tribune держит сообщение, которое агент хочет отправить от вашего имени, пока вы его не разрешите" width="100%"></p>

## Что такое Tribune?

**Telegram Dictator** (Телеграм Диктатор) — ИИ-ассистент, который команда Telegram делает для **Telegram for macOS**. Он запускает полноценного ИИ-агента ([Hermes Agent](https://github.com/NousResearch/hermes-agent)) в отдельной Linux-VM на Mac и подключает его к Telegram. Там агент читает, ищет, готовит и отправляет сообщения, выполняет фоновые задачи, использует плагины и помнит контекст — всегда в рамках ваших правил.

Он существует только для macOS, и для других десктопов ничего похожего не планируется. **Tribune переносит его на Linux и Windows.**

Что будет после порта:

- **Личный ИИ-агент в Telegram**: пишите ему из любого приложения Telegram через собственного бота или из локального окна чата.
- **Настоящая изоляция**: агент живёт в виртуальной машине (QEMU с KVM на Linux, QEMU с WHPX на Windows) и достаёт до компьютера только через узкие проверяемые каналы.
- **Ключ остаётся у вас**: API-ключ модели не попадает в VM. Прокси на хосте добавляет его к каждому запросу и следит за лимитами.
- **Разрешения под вашим контролем**: каждое действие в Telegram — «Разрешить», «Спросить» или «Никогда». По умолчанию чтение разрешено, а всё, что пишет, сначала спрашивает.
- **Своя модель**: OpenRouter, Anthropic, OpenAI, подписка ChatGPT или локальная модель.
- **Плагины и MCP-инструменты**: GitHub, Notion, Gmail, Linear, Slack, браузер и другие — в апстриме они уже есть.
- **Управление компьютером** по желанию через [agent-desktop](https://github.com/vercel-labs/agent-desktop), который уже поддерживает Linux (AT-SPI) и Windows (UI Automation).

## Как это устроено

```mermaid
%%{init: {"theme": "base", "themeVariables": {"fontFamily": "-apple-system, BlinkMacSystemFont, Segoe UI, Helvetica, Arial, sans-serif", "primaryColor": "#1C1C1E", "primaryTextColor": "#EDEDEC", "primaryBorderColor": "#3A3A3E", "lineColor": "#8E8E93", "clusterBkg": "#141415", "clusterBorder": "#2C2C2E", "titleColor": "#A1A1A6", "edgeLabelBackground": "#1C1C1E", "textColor": "#EDEDEC"}}}%%
flowchart LR
    subgraph Вы
        TG[Telegram на любом устройстве<br/>через вашего бота]
        UI[Tribune Desktop<br/>настройки, подтверждения, локальный чат]
    end
    subgraph Host["Ваш компьютер с Linux / Windows"]
        D[tribuned<br/>прокси · политики · секреты · очередь действий]
        B[tg-bridge<br/>TDLib, действует от вашего имени]
    end
    subgraph VM["Изолированная VM (Debian)"]
        H[Hermes Agent<br/>память · навыки · инструменты]
    end
    TG <--> D
    UI <--> D
    B <--> D
    D <-->|только vsock / pipe| H
    style VM stroke:#E3A535,stroke-width:1.5px
    D -->|добавляет API-ключ| M[(Провайдер модели)]
```

Ядро (`HarnessCore`, ~87 тыс. строк на Swift) в основном переносимо: около 80% кода использует только Foundation или требует механических замен. Сложные части — гипервизор, Telegram-клиент, который исполняет действия (на macOS это сам Telegram for macOS, мы делаем `tg-bridge` на [TDLib](https://github.com/tdlib/td)), и новый кроссплатформенный интерфейс. Полный разбор с блокерами и оценками — в [плане порта](docs/ru/porting-plan.md).

## Дорожная карта

Цель — **Linux beta примерно за месяц** при пяти активных участниках и параллельно альфа под Windows.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"fontFamily": "-apple-system, BlinkMacSystemFont, Segoe UI, Helvetica, Arial, sans-serif", "primaryColor": "#2A2A2D", "primaryTextColor": "#EDEDEC", "primaryBorderColor": "#3A3A3E", "lineColor": "#8E8E93", "textColor": "#8E8E93", "titleColor": "#8E8E93", "sectionBkgColor": "#8E8E93", "altSectionBkgColor": "#8E8E93", "sectionBkgColor2": "#8E8E93", "taskBkgColor": "#3A3A3E", "taskBorderColor": "#3A3A3E", "taskTextColor": "#EDEDEC", "taskTextLightColor": "#EDEDEC", "taskTextDarkColor": "#EDEDEC", "taskTextOutsideColor": "#8E8E93", "critBkgColor": "#E3A535", "critBorderColor": "#E3A535", "activeTaskBkgColor": "#E3A535", "activeTaskBorderColor": "#E3A535", "doneTaskBkgColor": "#5A5A5E", "doneTaskBorderColor": "#5A5A5E", "gridColor": "#8E8E93", "todayLineColor": "#E3A535"}}}%%
gantt
    title Путь к Tribune v0.1 (Linux beta)
    dateFormat YYYY-MM-DD
    axisFormat %d %b
    section Неделя 0 · Подготовка
    Лицензия, доска задач, каркас CI          :w0, 2026-12-07, 3d
    section Неделя 1 · Собирается
    Ядро собирается на Linux (WP1, WP2)       :wp1, after w0, 7d
    QEMU/KVM запускает VM, vsock (WP3)        :wp3, after w0, 7d
    Секреты и проверка клиентов (WP5)         :wp5, after w0, 7d
    M1 · агент отвечает из VM                 :milestone, crit, m1, after wp1, 0d
    section Неделя 2 · Первое сообщение
    Установка VM, бот-канал (WP4, WP6)        :wp4, after m1, 7d
    tg-bridge читает Telegram (WP7)           :wp7a, after m1, 7d
    M2 · бот отвечает на чистом Linux         :milestone, crit, m2, after wp4, 0d
    section Неделя 3 · Функции
    tg-bridge пишет с подтверждением (WP7)    :wp7b, after m2, 7d
    Desktop UI и локальный чат (WP8)          :wp8, after m2, 7d
    Пакеты AppImage, .deb (WP11)              :wp11, after m2, 7d
    M3 · Linux alpha                          :milestone, crit, m3, after wp8, 0d
    section Неделя 4 · Релиз
    Стабилизация, аудит, документация         :rel, after m3, 7d
    M4 · v0.1.0-beta                          :milestone, crit, m4, after rel, 0d
    section Windows
    Ядро на Windows (W1)                      :win1, after m1, 7d
    Бэкенд QEMU + WHPX (W2)                   :win2, after win1, 7d
    Установщик, секреты (W3, W4)              :win3, after win2, 7d
```

| Платформа | Цель | Статус |
|---|---|---|
| Linux (x86_64) | v0.1 beta | 🛠 портируем |
| Windows 10/11 | v0.1 alpha | 🛠 портируем |
| macOS | используйте оригинальный [Dictator](https://github.com/TelegramMessenger/Dictator) | ✅ апстрим |

## Прогресс

Обновляется раз в день по [доске задач](https://github.com/tribune-project/tribune-port/issues) через [workflow](.github/workflows/status.yml).

<!-- status:start -->
Linux MVP: выполнено **0 из 92** человеко-дней (0%) · открытых задач: 96

```mermaid
%%{init: {"theme": "base", "themeVariables": {"fontFamily": "-apple-system, BlinkMacSystemFont, Segoe UI, Helvetica, Arial, sans-serif", "xyChart": {"backgroundColor": "transparent", "titleColor": "#8E8E93", "xAxisLabelColor": "#8E8E93", "yAxisLabelColor": "#8E8E93", "xAxisTitleColor": "#8E8E93", "yAxisTitleColor": "#8E8E93", "xAxisLineColor": "#8E8E93", "yAxisLineColor": "#8E8E93", "xAxisTickColor": "#8E8E93", "yAxisTickColor": "#8E8E93", "plotColorPalette": "#E3A535"}}}}%%
xychart-beta
  title "Linux MVP по пакетам работ, % выполненных человеко-дней"
  x-axis ["WP0", "WP1", "WP2", "WP3", "WP4", "WP5", "WP6", "WP7", "WP8", "WP9", "WP11", "WP12", "WP13"]
  y-axis "%" 0 --> 100
  bar [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]
```

После MVP: выполнено 0% · Windows: выполнено 0%

```mermaid
%%{init: {"theme": "base", "themeVariables": {"fontFamily": "-apple-system, BlinkMacSystemFont, Segoe UI, Helvetica, Arial, sans-serif", "xyChart": {"backgroundColor": "transparent", "titleColor": "#8E8E93", "xAxisLabelColor": "#8E8E93", "yAxisLabelColor": "#8E8E93", "xAxisTitleColor": "#8E8E93", "yAxisTitleColor": "#8E8E93", "xAxisLineColor": "#8E8E93", "yAxisLineColor": "#8E8E93", "xAxisTickColor": "#8E8E93", "yAxisTickColor": "#8E8E93", "plotColorPalette": "#E3A535"}}}}%%
xychart-beta
  title "Burndown Linux MVP, осталось человеко-дней"
  x-axis ["12-03", "12-04", "12-05", "12-06", "12-07", "12-08", "12-09", "12-10", "12-11", "12-12", "12-13"]
  y-axis "pd" 0 --> 92
  line [92, 92, 92, 92, 92, 92, 92, 92, 92, 92, 92]
```

Ветка порта отстаёт от апстрима на **373** коммитов

<sub>Обновлено автоматически 2026-12-13</sub>
<!-- status:end -->

## Как помочь

Мы делаем проект вместе с сообществом, и пользу можно принести даже за несколько часов в неделю.

1. Прочитайте [CONTRIBUTING.ru.md](CONTRIBUTING.ru.md): роли, как взять задачу, как проходит ревью.
2. Выберите issue с меткой [`good first issue`](https://github.com/tribune-project/tribune-port/labels/good%20first%20issue) или задачу для своей роли и напишите в комментарии `/claim`.
3. Код, написанный с ИИ, приветствуется. Следуйте [AGENTS.md](AGENTS.md) — за то, что отправляете, отвечаете вы.

Больше всего нужны: **Swift на Linux**, **QEMU/KVM**, **TDLib**, **Tauri/TypeScript**, **упаковка для Linux**, **Windows и QEMU/WHPX**.

## Репозитории

| Репозиторий | Что это |
|---|---|
| [tribune-port](https://github.com/tribune-project/tribune-port) | этот репозиторий: документация, план, доска задач, новые компоненты |
| [Dictator](https://github.com/tribune-project/Dictator) | форк ядра; `main` — зеркало апстрима, в `tribune` идёт порт |
| [Loom](https://github.com/tribune-project/Loom) | зеркало UI-движка Loom |
| [telegram-macos](https://github.com/tribune-project/telegram-macos) | зеркало Telegram for macOS, образец для `LocalAgent` |
| [agent-desktop](https://github.com/tribune-project/agent-desktop) | зеркало agent-desktop, управление компьютером |

Зеркала синхронизируются с апстримом каждые 6 часов, а в ветку порта раз в день приходит pull request синхронизации.

## Вопросы и ответы

**Tribune — это Telegram Dictator для Linux и Windows?**
Это порт Telegram Dictator, ИИ-агента из Telegram for macOS, на Linux и Windows, который делает сообщество. Устройство то же (агент в изолированной VM, прокси на хосте хранит ваш API-ключ, правила «Разрешить / Спросить / Никогда»), но Telegram его не делает и не одобряет.

**Как запустить Telegram Dictator на Linux или Windows уже сейчас?**
Пока никак: Tribune в стадии pre-alpha. Следите за репозиторием, чтобы не пропустить первую бету для Linux, или помогите её сделать (см. [Как помочь](#как-помочь)).

**Это официальный продукт Telegram?**
Нет. Tribune — независимый проект сообщества. Оригинальный Dictator принадлежит его авторам.

**Безопасно ли пускать ИИ в мой Telegram?**
Прямого доступа к аккаунту у агента нет. Он просит хост выполнить действие, а хост сначала проверяет вашу политику: «Разрешить», «Спросить» или «Никогда» для каждого действия. Секретные чаты и служебные сообщения Telegram недоступны никогда. Всё, что пишет, по умолчанию спрашивает разрешения.

**Могут ли заблокировать аккаунт?**
Автоматические действия через сторонний клиент могут упереться в лимиты Telegram. Tribune держит консервативные лимиты, по умолчанию спрашивает перед записью и предлагает режим «только бот», в котором агент никогда не действует от вашего имени.

**Почему бы не запустить версию для macOS в виртуалке?**
Dictator нужен фреймворк виртуализации Apple и Telegram for macOS. Ни то, ни другое не работает на Linux и Windows.

**Что с лицензией кода?**
Код, написанный для Tribune в этом репозитории, — под Apache-2.0. Код из форков апстрима остаётся на исходных условиях. Подробности — в [плане](docs/ru/porting-plan.md#3-блокеры), блокер B1.

## Лицензия

[Apache-2.0](LICENSE) для кода и документации в этом репозитории. У апстрим-проектов свои лицензии.

<sub>Ключевые слова: Telegram Dictator, Телеграм Диктатор, Telegram Dictator для Linux, Telegram Dictator для Windows, ИИ-ассистент Telegram для Linux, ИИ-агент Telegram для Windows, self-hosted ИИ-агент, открытый Telegram-бот с LLM, Hermes Agent, MCP-инструменты, TDLib, песочница QEMU/KVM, порт Dictator.</sub>
