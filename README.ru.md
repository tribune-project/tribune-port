<div align="center">

<h1><picture><source media="(prefers-color-scheme: dark)" srcset="brand/tribune-wordmark-reversed.svg"><img src="brand/tribune-wordmark.svg" alt="Tribune: ИИ-агент для твоего мессенджера, нативно на Linux и Windows" width="360"></picture></h1>

**ИИ-агент для твоего мессенджера, нативно на Linux и Windows.**
Tribune приносит [Dictator](https://github.com/TelegramMessenger/Dictator), ИИ-агента из Telegram для macOS, в Linux и Windows одним нативным приложением. Агент живёт в изолированной VM, действует только в рамках твоих правил, никогда не видит API-ключ модели и собирает интерфейс, который ты попросишь.

[English](README.md) · **Русский**

[![Документация: Apache-2.0](https://img.shields.io/badge/docs-Apache--2.0-3A3A3E.svg?labelColor=161617&color=3A3A3E)](LICENSE)
![Статус: пре-альфа](https://img.shields.io/badge/status-pre--alpha-E3A535.svg?labelColor=161617)
![Платформы: Linux | Windows](https://img.shields.io/badge/platforms-Linux%20%7C%20Windows-3A3A3E.svg?labelColor=161617&color=3A3A3E)
[![Ждём участников](https://img.shields.io/badge/contributors-welcome-3A3A3E.svg?labelColor=161617&color=3A3A3E)](CONTRIBUTING.ru.md)

</div>

> **Статус: пре-альфа, устанавливать пока нечего.** Движок под капотом уже работает, приложение собираем сейчас и ищем участников.
> Tribune — проект сообщества. Он **не связан с Telegram, не одобрен и не поддерживается им**.

<p align="center"><img src="brand/hero.png" alt="Tribune держит сообщение, которое агент хочет отправить от твоего имени, пока ты не разрешишь" width="100%"></p>

## Что такое Tribune?

**Dictator** — ИИ-ассистент, которого команда Telegram встраивает в **Telegram для macOS**. Полноценный ИИ-агент ([Hermes Agent](https://github.com/NousResearch/hermes-agent)) живёт в приватной VM на твоём Mac и работает в твоих чатах: читает, ищет, готовит черновики и отправляет, выполняет фоновые задачи, пользуется плагинами, помнит контекст и собирает add-ons и виджеты прямо внутри клиента — всегда в рамках заданных тобой правил.

Есть он только на Mac. **Tribune приносит его в Linux и Windows** — не веб-страницей, прикрученной к демону, а нативным мессенджером со встроенным агентом.

Что ты получаешь:

- **Личный ИИ-агент в твоих чатах.** Пиши ему в его чат или с телефона через своего бота: «перескажи, что я пропустил в Work», «скажи Ане, что я опоздаю», «каждое утро присылай, кто ждёт моего ответа».
- **Ничего не происходит за твоей спиной.** Каждое действие — Allow, Ask или Never. Чтение разрешено, всё, что пишет, сначала спрашивает; секретные чаты и служебные сообщения недоступны никогда.
- **Настоящая изоляция.** Агент живёт в виртуальной машине (QEMU с KVM на Linux, WHPX на Windows) и достаёт до компьютера только через приложение.
- **Ключ остаётся у тебя.** API-ключ модели никогда не попадает в VM: приложение само добавляет его к каждому запросу и следит за твоими лимитами.
- **Интерфейс по запросу.** «Покажи непрочитанные упоминания из рабочих чатов рядом со списком чатов»: агент собирает add-on, показывает его и ставит после одного клика. Всё, что он меняет, можно отменить.
- **Любая модель.** OpenRouter, Anthropic, OpenAI, подписка ChatGPT или локальная модель.
- **Быстрое нативное приложение.** Rust и [TDLib](https://github.com/tdlib/td), один бинарник, без браузерного движка.

## Как это работает

```mermaid
%%{init: {"theme": "base", "themeVariables": {"fontFamily": "-apple-system, BlinkMacSystemFont, Segoe UI, Helvetica, Arial, sans-serif", "primaryColor": "#1C1C1E", "primaryTextColor": "#EDEDEC", "primaryBorderColor": "#3A3A3E", "lineColor": "#8E8E93", "clusterBkg": "#141415", "clusterBorder": "#2C2C2E", "titleColor": "#A1A1A6", "edgeLabelBackground": "#1C1C1E", "textColor": "#EDEDEC"}}}%%
flowchart LR
    subgraph You["Ты"]
        P[Твой телефон<br/>через твоего бота]
    end
    subgraph App["Приложение Tribune (Rust)"]
        UI[Чаты, экраны, add-ons<br/>на Loom]
        L[Движок Loom]
        TG[TDLib<br/>действует от твоего имени]
        H[Хост агента<br/>правила · подтверждения · прокси · секреты]
    end
    subgraph VM["Изолированная VM (Debian)"]
        A[Hermes Agent<br/>память · навыки · инструменты]
    end
    UI <--> L <--> TG
    H <--> TG
    H <--> L
    P <--> H
    A <-->|только vsock / pipe| H
    H -->|добавляет API-ключ| M[(Провайдер модели)]
    style VM stroke:#E3A535,stroke-width:1.5px
```

У агента нет прямого доступа к аккаунту. Он просит приложение что-то сделать. Приложение проверяет твоё правило (Allow, Ask или Never), показывает карточку, если нужно спросить, и только потом действует через TDLib.

Интерфейс написан на **Loom** — собственном языке интерфейса Dictator. В Dictator из 702 Loom-документов состоят экраны клиента, add-ons и виджеты, и агент правит их своими инструментами. Tribune переписывает движок Loom на Rust, поэтому те же документы и те же инструменты агента работают и здесь: паритет с Dictator получается по построению, без переписывания каждого экрана. Движок уже перенесён: все 702 документа разбираются, 700 компилируются, а рантайм раскладывает их точно так же, как оригинал на Swift. Подробности — в [плане](docs/ru/plan.md) и в [описании движка Loom](docs/ru/loom.md).

## Дорожная карта

```mermaid
%%{init: {"theme": "base", "themeVariables": {"fontFamily": "-apple-system, BlinkMacSystemFont, Segoe UI, Helvetica, Arial, sans-serif", "primaryColor": "#2A2A2D", "primaryTextColor": "#EDEDEC", "primaryBorderColor": "#3A3A3E", "lineColor": "#8E8E93", "textColor": "#8E8E93", "titleColor": "#8E8E93", "sectionBkgColor": "#8E8E93", "altSectionBkgColor": "#8E8E93", "sectionBkgColor2": "#8E8E93", "taskBkgColor": "#3A3A3E", "taskBorderColor": "#3A3A3E", "taskTextColor": "#EDEDEC", "taskTextLightColor": "#EDEDEC", "taskTextDarkColor": "#EDEDEC", "taskTextOutsideColor": "#8E8E93", "critBkgColor": "#E3A535", "critBorderColor": "#E3A535", "activeTaskBkgColor": "#E3A535", "activeTaskBorderColor": "#E3A535", "doneTaskBkgColor": "#5A5A5E", "doneTaskBorderColor": "#5A5A5E", "gridColor": "#8E8E93", "todayLineColor": "#E3A535"}}}%%
gantt
    title Путь к Tribune v1.0
    dateFormat YYYY-MM-DD
    axisFormat %d %b
    section Сделано
    Движок Loom на Rust (E2)                      :done, e2, 2026-12-07, 5d
    Вход, чаты, история (E1)                      :done, e1a, 2026-12-07, 1d
    section v0.1 · нативный клиент
    Отправка, медиа, аватарки, уведомления (E1)   :e1, 2026-12-16, 21d
    Отрисовка: точный текст, эффекты, ввод (E3)   :e3, 2026-12-16, 28d
    Add-ons на живых данных (E4)                  :e4, 2026-12-23, 21d
    Пакеты: AppImage, .deb, AUR (E10)             :e10, 2027-01-06, 10d
    v0.1 · демо нативного клиента                 :milestone, crit, m1, 2027-01-18, 0d
    section v0.2 · агент
    Хост агента: VM, прокси, секреты (E5)         :e5, 2027-01-04, 28d
    Действия в Telegram по твоим правилам (E6)    :e6, 2027-01-18, 21d
    Чат с агентом и подтверждения (E7)            :e7, 2027-01-25, 14d
    Студия: add-ons от агента (E8)                :e8, 2027-02-01, 14d
    v0.2 · агент                                  :milestone, crit, m2, 2027-02-15, 0d
    section v0.3 · экраны Dictator
    Модули данных и экраны (E9)                   :e9, 2027-02-15, 35d
    v0.3 · экраны, которые правит агент           :milestone, crit, m3, 2027-03-22, 0d
    section Windows
    Клиент, VM на WHPX, установщик (E11)          :e11, 2027-01-25, 35d
```

| Релиз | Что получаешь | Платформы |
|---|---|---|
| **v0.1** нативный клиент | нативный мессенджер с add-ons на живых данных | Linux |
| **v0.2** агент | Hermes в VM, действия по твоим правилам, подтверждения, чат с агентом, add-ons от агента | Linux, альфа для Windows |
| **v0.3** экраны Dictator | собственные экраны приложения как Loom-документы, которые агент может менять | Linux, Windows |
| **v1.0** паритет | всё, что умеет Dictator, плюс раскладка как данные и текстовые предпросмотры для моделей без зрения | Linux, Windows |

Даты — цели для текущей команды, они сдвигаются вместе с числом участников. На macOS используй upstream [Dictator](https://github.com/TelegramMessenger/Dictator).

## Прогресс

Обновляется каждый день по [доске задач](https://github.com/tribune-project/tribune-port/issues) [этим workflow](.github/workflows/status.yml).

<!-- status:start -->
v0.1: выполнено **32 из 126** человеко-дней (25%) · открытых задач: 73

```mermaid
%%{init: {"theme": "base", "themeVariables": {"fontFamily": "-apple-system, BlinkMacSystemFont, Segoe UI, Helvetica, Arial, sans-serif", "xyChart": {"backgroundColor": "transparent", "titleColor": "#8E8E93", "xAxisLabelColor": "#8E8E93", "yAxisLabelColor": "#8E8E93", "xAxisTitleColor": "#8E8E93", "yAxisTitleColor": "#8E8E93", "xAxisLineColor": "#8E8E93", "yAxisLineColor": "#8E8E93", "xAxisTickColor": "#8E8E93", "yAxisTickColor": "#8E8E93", "plotColorPalette": "#E3A535"}}}}%%
xychart-beta
  title "v0.1, демо нативного клиента, по эпикам: % выполненных человеко-дней"
  x-axis ["E0", "E1", "E2", "E3", "E4", "E10"]
  y-axis "%" 0 --> 100
  bar [0, 21, 58, 10, 0, 0]
```

v0.2, агент: выполнено 0% · v0.3 и Windows: выполнено 0%

<sub>Обновлено автоматически 2026-12-15</sub>
<!-- status:end -->

## Как помочь

Мы делаем это вместе с сообществом, и помочь можно даже парой часов в неделю.

1. Прочитай [CONTRIBUTING.ru.md](CONTRIBUTING.ru.md): роли, как взять задачу, как мы ревьюим.
2. Выбери задачу с меткой [`good first issue`](https://github.com/tribune-project/tribune-port/labels/good%20first%20issue) или из [эпика своей роли](https://github.com/tribune-project/tribune-port/issues?q=is%3Aopen+label%3Aepic) и напиши в ней `/claim`.
3. Вклад с помощью ИИ приветствуется. Следуй [AGENTS.md](AGENTS.md); за то, что отправляешь, отвечаешь ты.

Больше всего нужны: **Rust**, **2D-отрисовка и шейпинг текста**, **TDLib**, **QEMU/KVM**, **пакеты для Linux-десктопа**, **Windows**.

## Репозитории

| Репозиторий | Что это |
|---|---|
| [tribune-port](https://github.com/tribune-project/tribune-port) | этот репозиторий: документация, план, доска задач |
| [tribune](https://github.com/tribune-project/tribune) | приложение и движок Loom на Rust; приватный, пока не решён вопрос лицензии (блокер B1) |
| [telegram-macos](https://github.com/tribune-project/telegram-macos) · [Loom](https://github.com/tribune-project/Loom) · [Dictator](https://github.com/tribune-project/Dictator) | зеркала upstream: спецификация, по которой переносим |
| [agent-desktop](https://github.com/tribune-project/agent-desktop) | зеркало agent-desktop для управления рабочим столом |
| [tribune-client](https://github.com/tribune-project/tribune-client) | в архиве: ранний веб-прототип |

Зеркала синхронизируются с upstream каждые 6 часов.

## Вопросы и ответы

**Tribune — это Dictator для Linux и Windows?**
Он приносит Dictator, ИИ-агента из Telegram для macOS, в Linux и Windows. Устройство то же: агент в изолированной VM, хост, который держит твой API-ключ, правила Allow/Ask/Never, add-ons на Loom. Его делает не Telegram, и Telegram его не одобрял.

**Как запустить его на Linux или Windows сегодня?**
Пока никак: Tribune в пре-альфе. Следи за репозиторием, чтобы не пропустить v0.1, или помоги его сделать (см. [Как помочь](#как-помочь)).

**Почему бы просто не запустить версию для macOS в VM?**
Dictator нужны Virtualization framework от Apple и Telegram для macOS. Ни то, ни другое не работает на Linux и Windows.

**Почему нативное приложение, а не веб-клиент?**
Скорость и память, а ещё потому, что агент собирает интерфейс: Loom-документам нужен настоящий движок интерфейса, а не браузерная страница с прикрученным HTML. Веб-путь мы попробовали первым, он в архиве: [tribune-client](https://github.com/tribune-project/tribune-client).

**Безопасно ли пускать ИИ в мои чаты?**
У агента нет прямого доступа к аккаунту. Он просит приложение выполнить действие, а приложение сначала проверяет твоё правило: Allow, Ask или Never для каждого действия. Секретные чаты и служебные сообщения недоступны никогда. Всё, что пишет, по умолчанию сначала спрашивает.

**Могут ли забанить аккаунт?**
Автоматические действия через сторонний клиент могут упереться в лимиты Telegram. Tribune использует твой собственный `api_id`, по умолчанию спрашивает перед отправкой, держит консервативные лимиты и умеет работать только через бота, никогда не действуя от твоего имени.

**Что с лицензией кода?**
У Dictator нет файла лицензии, а Loom живёт в Telegram для macOS (GPLv2), поэтому мы запрашиваем правообладателя (блокер B1). Пока ответа нет, репозиторий кода остаётся приватным и сборки мы не публикуем. Документация и скрипты в этом репозитории — под Apache-2.0.

## Лицензия

[Apache-2.0](LICENSE) для документации и скриптов в этом репозитории. У upstream-проектов свои лицензии.

<sub>Ключевые слова: Dictator для Linux, Dictator для Windows, ИИ-агент Dictator, ИИ-ассистент для мессенджера на Linux, ИИ-агент для Windows, self-hosted ИИ-агент, нативный клиент мессенджера на Rust, клиент на TDLib, движок интерфейса Loom, Hermes Agent, MCP-инструменты, песочница QEMU/KVM.</sub>
