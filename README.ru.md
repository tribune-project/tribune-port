<div align="center">

<h1><picture><source media="(prefers-color-scheme: dark)" srcset="brand/tribune-wordmark-reversed.svg"><img src="brand/tribune-wordmark.svg" alt="Tribune — кроссплатформенный форк Dictator" width="360"></picture></h1>

**Tribune — кроссплатформенный форк [Dictator](https://github.com/TelegramMessenger/Dictator) для Linux и Windows.**
Dictator — ИИ-агент, встроенный в Telegram для macOS. Мы переносим его на Linux и Windows: тот же агент, те же правила Allow / Ask / Never, те же add-ons и экраны на Loom. Всё это — одно нативное приложение на Rust.

[English](README.md) · **Русский**

[![Документация: Apache-2.0](https://img.shields.io/badge/docs-Apache--2.0-3A3A3E.svg?labelColor=161617&color=3A3A3E)](LICENSE)
![Статус: пре-альфа](https://img.shields.io/badge/status-pre--alpha-E3A535.svg?labelColor=161617)
![Платформы: Linux | Windows](https://img.shields.io/badge/platforms-Linux%20%7C%20Windows-3A3A3E.svg?labelColor=161617&color=3A3A3E)
[![Ждём участников](https://img.shields.io/badge/contributors-welcome-3A3A3E.svg?labelColor=161617&color=3A3A3E)](CONTRIBUTING.ru.md)

</div>

> **Пре-альфа, ставить пока нечего.** Движок уже работает, приложение собираем прямо сейчас. Нужны люди.
> Tribune делает сообщество. К Telegram проект **отношения не имеет**: Telegram его не делает, не одобряет и не поддерживает.

<p align="center"><img src="brand/hero.png" alt="Tribune придерживает сообщение, которое агент хочет отправить от вашего имени, пока вы не разрешите" width="100%"></p>

## Что мы делаем

Dictator работает только на Mac: ему нужны виртуализация от Apple и Telegram для macOS. Tribune — то же самое для всех остальных. Берём Dictator и Telegram для macOS за образец и пересобираем их в одно нативное приложение для Linux и Windows:

| Dictator на macOS | Tribune на Linux и Windows |
|---|---|
| Telegram для macOS (Swift, AppKit) | нативный клиент на Rust поверх [TDLib](https://github.com/tdlib/td) |
| Loom — язык, на котором написаны экраны и add-ons | движок Loom, переписанный на Rust: те же документы работают без изменений |
| `Dictator.app`: виртуалка, прокси, секреты, правила | тот же хост внутри приложения: QEMU/KVM или WHPX, Secret Service или DPAPI |
| [Hermes Agent](https://github.com/NousResearch/hermes-agent) в виртуалке с Debian | без изменений |

Что будет, когда доделаем:

- **Свой ИИ-агент прямо в чатах.** Пишете ему в отдельный чат или с телефона через своего бота: «что я пропустил в рабочих чатах», «напиши Ане, что опоздаю», «каждое утро присылай, кто ждёт моего ответа».
- **Ничего за вашей спиной.** На каждое действие — Allow, Ask или Never. Читать можно, всё, что пишет, сначала спрашивает. Секретные чаты и служебные сообщения агенту недоступны вообще.
- **Настоящая изоляция.** Агент сидит в виртуалке и до компьютера дотягивается только через приложение.
- **Ключ остаётся у вас.** API-ключ модели в виртуалку не попадает: приложение само подставляет его в запросы и следит за лимитами.
- **Интерфейс по просьбе.** «Покажи непрочитанные упоминания из рабочих чатов рядом со списком чатов» — агент собирает add-on, показывает, и после одного клика он на месте. Любое его изменение можно откатить.
- **Любая модель.** OpenRouter, Anthropic, OpenAI, подписка ChatGPT или локальная модель.

## Как это устроено

```mermaid
%%{init: {"theme": "base", "themeVariables": {"fontFamily": "-apple-system, BlinkMacSystemFont, Segoe UI, Helvetica, Arial, sans-serif", "primaryColor": "#1C1C1E", "primaryTextColor": "#EDEDEC", "primaryBorderColor": "#3A3A3E", "lineColor": "#8E8E93", "clusterBkg": "#141415", "clusterBorder": "#2C2C2E", "titleColor": "#A1A1A6", "edgeLabelBackground": "#1C1C1E", "textColor": "#EDEDEC"}}}%%
flowchart LR
    subgraph You["Вы"]
        P[Телефон<br/>через вашего бота]
    end
    subgraph App["Приложение Tribune (Rust)"]
        UI[Чаты, экраны, add-ons<br/>на Loom]
        L[Движок Loom]
        TG[TDLib<br/>действует от вашего имени]
        H[Хост агента<br/>правила · подтверждения · прокси · секреты]
    end
    subgraph VM["Изолированная виртуалка (Debian)"]
        A[Hermes Agent<br/>память · навыки · инструменты]
    end
    UI <--> L <--> TG
    H <--> TG
    H <--> L
    P <--> H
    A <-->|только vsock / pipe| H
    H -->|подставляет API-ключ| M[(Провайдер модели)]
    style VM stroke:#E3A535,stroke-width:1.5px
```

Агент не трогает аккаунт напрямую. Он просит приложение что-то сделать, приложение сверяется с вашим правилом (Allow, Ask или Never), при необходимости показывает карточку с вопросом — и только потом действует через TDLib.

Весь интерфейс написан на **Loom** — языке интерфейса самого Dictator. В Dictator на нём 702 документа: экраны клиента, add-ons, виджеты. Агент правит их своими инструментами. Мы переписали движок Loom на Rust, поэтому эти документы и инструменты агента работают у нас как есть, и не нужно переделывать каждый экран вручную. Движок уже готов: все 702 документа разбираются, 700 компилируются, а раскладка совпадает с оригиналом на Swift до бита. Подробнее — в [плане](docs/ru/plan.md) и [описании движка Loom](docs/ru/loom.md).

## Дорожная карта

```mermaid
%%{init: {"theme": "base", "themeVariables": {"fontFamily": "-apple-system, BlinkMacSystemFont, Segoe UI, Helvetica, Arial, sans-serif", "primaryColor": "#2A2A2D", "primaryTextColor": "#EDEDEC", "primaryBorderColor": "#3A3A3E", "lineColor": "#8E8E93", "textColor": "#8E8E93", "titleColor": "#8E8E93", "sectionBkgColor": "#8E8E93", "altSectionBkgColor": "#8E8E93", "sectionBkgColor2": "#8E8E93", "taskBkgColor": "#3A3A3E", "taskBorderColor": "#3A3A3E", "taskTextColor": "#EDEDEC", "taskTextLightColor": "#EDEDEC", "taskTextDarkColor": "#EDEDEC", "taskTextOutsideColor": "#8E8E93", "critBkgColor": "#E3A535", "critBorderColor": "#E3A535", "activeTaskBkgColor": "#E3A535", "activeTaskBorderColor": "#E3A535", "doneTaskBkgColor": "#5A5A5E", "doneTaskBorderColor": "#5A5A5E", "gridColor": "#8E8E93", "todayLineColor": "#E3A535"}}}%%
gantt
    title Путь к Tribune v1.0
    dateFormat YYYY-MM-DD
    axisFormat %d %b
    section Готово
    Движок Loom на Rust (E2)                      :done, e2, 2026-12-07, 5d
    Вход, чаты, история (E1)                      :done, e1a, 2026-12-07, 1d
    section v0.1 · нативный клиент
    Отправка, медиа, аватарки, уведомления (E1)   :e1, 2026-12-16, 21d
    Отрисовка — точный текст, эффекты, ввод (E3)   :e3, 2026-12-16, 28d
    Add-ons на живых данных (E4)                  :e4, 2026-12-23, 21d
    Пакеты — AppImage, .deb, AUR (E10)             :e10, 2027-01-06, 10d
    v0.1 · нативный клиент                        :milestone, crit, m1, 2027-01-18, 0d
    section v0.2 · агент
    Хост агента — виртуалка, прокси, секреты (E5)  :e5, 2027-01-04, 28d
    Действия в Telegram по правилам (E6)          :e6, 2027-01-18, 21d
    Чат с агентом и подтверждения (E7)            :e7, 2027-01-25, 14d
    Студия — агент собирает add-ons (E8)           :e8, 2027-02-01, 14d
    v0.2 · агент                                  :milestone, crit, m2, 2027-02-15, 0d
    section v0.3 · экраны Dictator
    Модули данных и экраны (E9)                   :e9, 2027-02-15, 35d
    v0.3 · экраны, которые правит агент           :milestone, crit, m3, 2027-03-22, 0d
    section Windows
    Клиент, виртуалка на WHPX, установщик (E11)   :e11, 2027-01-25, 35d
```

| Релиз | Что в нём | Где |
|---|---|---|
| **v0.1** нативный клиент | быстрый мессенджер с add-ons на живых данных | Linux |
| **v0.2** агент | Hermes в виртуалке, действия по вашим правилам, подтверждения, чат с агентом, add-ons, которые собирает агент | Linux, альфа на Windows |
| **v0.3** экраны Dictator | экраны самого приложения на Loom, и агент может их менять | Linux, Windows |
| **v1.0** паритет | всё, что умеет Dictator, плюс раскладка как данные и текстовый предпросмотр для моделей без зрения | Linux, Windows |

Сроки — ориентир при нынешнем составе. Будет больше людей — будет быстрее. На macOS ставьте оригинальный [Dictator](https://github.com/TelegramMessenger/Dictator).

## Прогресс

Считается каждый день по [доске задач](https://github.com/tribune-project/tribune-port/issues) — этим занимается [workflow](.github/workflows/status.yml).

<!-- status:start -->
v0.1: выполнено **32 из 126** человеко-дней (26%) · открытых задач: 72

```mermaid
%%{init: {"theme": "base", "themeVariables": {"fontFamily": "-apple-system, BlinkMacSystemFont, Segoe UI, Helvetica, Arial, sans-serif", "xyChart": {"backgroundColor": "transparent", "titleColor": "#8E8E93", "xAxisLabelColor": "#8E8E93", "yAxisLabelColor": "#8E8E93", "xAxisTitleColor": "#8E8E93", "yAxisTitleColor": "#8E8E93", "xAxisLineColor": "#8E8E93", "yAxisLineColor": "#8E8E93", "xAxisTickColor": "#8E8E93", "yAxisTickColor": "#8E8E93", "plotColorPalette": "#E3A535"}}}}%%
xychart-beta
  title "v0.1, демо нативного клиента, по эпикам: % выполненных человеко-дней"
  x-axis ["E0", "E1", "E2", "E3", "E4", "E10"]
  y-axis "%" 0 --> 100
  bar [8, 21, 58, 10, 0, 0]
```

v0.2, агент: выполнено 0% · v0.3 и Windows: выполнено 0%

```mermaid
%%{init: {"theme": "base", "themeVariables": {"fontFamily": "-apple-system, BlinkMacSystemFont, Segoe UI, Helvetica, Arial, sans-serif", "xyChart": {"backgroundColor": "transparent", "titleColor": "#8E8E93", "xAxisLabelColor": "#8E8E93", "yAxisLabelColor": "#8E8E93", "xAxisTitleColor": "#8E8E93", "yAxisTitleColor": "#8E8E93", "xAxisLineColor": "#8E8E93", "yAxisLineColor": "#8E8E93", "xAxisTickColor": "#8E8E93", "yAxisTickColor": "#8E8E93", "plotColorPalette": "#E3A535"}}}}%%
xychart-beta
  title "Burndown v0.1, осталось человеко-дней"
  x-axis ["12-15", "12-16", "12-17", "12-18", "12-19", "12-20", "12-21", "12-22", "12-23", "12-24", "12-25", "12-26"]
  y-axis "pd" 0 --> 94
  line [94, 94, 94, 94, 94, 93.5, 93.5, 93.5, 93.5, 93.5, 93.5, 93.5]
```

<sub>Обновлено автоматически 2026-12-26</sub>
<!-- status:end -->

## Как помочь

Помочь можно, даже если есть всего пара часов в неделю.

1. Прочитайте [CONTRIBUTING.ru.md](CONTRIBUTING.ru.md): какие есть роли, как взять задачу, как проходит ревью.
2. Найдите задачу с меткой [`good first issue`](https://github.com/tribune-project/tribune-port/labels/good%20first%20issue) или в [эпике своей роли](https://github.com/tribune-project/tribune-port/issues?q=is%3Aopen+label%3Aepic) и напишите в ней `/claim`.
3. Пишете с ИИ — пожалуйста. Дайте агенту [AGENTS.md](AGENTS.md), а за результат отвечаете вы.

Особенно нужны: **Rust**, **2D-графика и шейпинг текста**, **TDLib**, **QEMU/KVM**, **сборка пакетов под Linux**, **Windows**.

## Репозитории

| Репозиторий | Что там |
|---|---|
| [tribune-port](https://github.com/tribune-project/tribune-port) | этот репозиторий: документация, план, доска задач |
| [tribune](https://github.com/tribune-project/tribune) | приложение и движок Loom на Rust, GPL-3.0-or-later; пока закрыт |
| [telegram-macos](https://github.com/tribune-project/telegram-macos) · [Loom](https://github.com/tribune-project/Loom) · [Dictator](https://github.com/tribune-project/Dictator) | зеркала оригиналов, по которым мы переносим |
| [agent-desktop](https://github.com/tribune-project/agent-desktop) | зеркало agent-desktop — управление рабочим столом |
| [tribune-client](https://github.com/tribune-project/tribune-client) | в архиве: первый прототип на вебе |

Зеркала подтягивают изменения из оригиналов каждые 6 часов.

## Вопросы

**Tribune — это Dictator для Linux и Windows?**
Да, кроссплатформенный форк Dictator. Устройство то же: агент в изолированной виртуалке, хост, который хранит ваш API-ключ, правила Allow / Ask / Never, add-ons на Loom. Делает его сообщество, а не Telegram.

**Как запустить на Linux или Windows прямо сейчас?**
Пока никак — это пре-альфа. Подпишитесь на репозиторий, чтобы не пропустить v0.1, или присоединяйтесь (см. [Как помочь](#как-помочь)).

**А нельзя просто запустить версию для macOS в виртуалке?**
Нет. Dictator нужны Virtualization framework от Apple и Telegram для macOS, а на Linux и Windows нет ни того, ни другого.

**Почему нативное приложение, а не веб?**
Быстрее и легче, а главное — агент собирает интерфейс, и Loom-документам нужен настоящий движок, а не страница в браузере. Веб мы попробовали первым делом; тот прототип теперь в архиве: [tribune-client](https://github.com/tribune-project/tribune-client).

**Не страшно пускать ИИ в свои чаты?**
Прямого доступа к аккаунту у агента нет. Любое действие идёт через приложение, а оно сначала смотрит на ваше правило: Allow, Ask или Never. Секретные чаты и служебные сообщения закрыты всегда, а всё, что пишет, по умолчанию спрашивает разрешения.

**Аккаунт не забанят?**
Автоматические действия через сторонний клиент могут упереться в лимиты Telegram. Поэтому Tribune работает с вашим собственным `api_id`, по умолчанию спрашивает перед отправкой, держит лимиты с запасом и умеет работать только через бота, вообще не действуя от вашего имени.

**Что с лицензией?**
Приложение под GPL-3.0-or-later (блокер B1 закрыт). Сторонний код сохраняет свои лицензии. Репозиторий с кодом пока закрыт. Документация и скрипты здесь — под Apache-2.0.

## Лицензия

[Apache-2.0](LICENSE) — для документации и скриптов в этом репозитории. У оригинальных проектов свои лицензии.

<sub>Ключевые слова: Dictator для Linux, Dictator для Windows, форк Dictator, ИИ-агент Dictator, ИИ-ассистент для мессенджера на Linux, ИИ-агент для Windows, self-hosted ИИ-агент, нативный клиент мессенджера на Rust, клиент на TDLib, движок интерфейса Loom, Hermes Agent, MCP-инструменты, песочница QEMU/KVM.</sub>
