<div align="center">

<h1><picture><source media="(prefers-color-scheme: dark)" srcset="brand/tribune-wordmark-reversed.svg"><img src="brand/tribune-wordmark.svg" alt="Tribune: нативный десктоп-клиент с ИИ-агентом Dictator для Linux и Windows" width="360"></picture></h1>

**Нативный десктоп-клиент для Linux и Windows со встроенным ИИ-агентом Dictator.**
Написан на Rust поверх TDLib. Агент живёт в изолированной VM, действует только в рамках твоих правил, никогда не видит ключ модели и собирает для тебя интерфейс на Loom.

[English](README.md) · **Русский**

![Статус: пре-альфа](https://img.shields.io/badge/status-pre--alpha-E3A535.svg?labelColor=161617)
![Rust](https://img.shields.io/badge/Rust-native-3A3A3E.svg?labelColor=161617&color=3A3A3E)
![Платформы: Linux | Windows](https://img.shields.io/badge/platforms-Linux%20%7C%20Windows-3A3A3E.svg?labelColor=161617&color=3A3A3E)
[![Ждём участников](https://img.shields.io/badge/contributors-welcome-3A3A3E.svg?labelColor=161617&color=3A3A3E)](CONTRIBUTING.ru.md)

</div>

> **Статус: пре-альфа, устанавливать пока нечего.** Tribune — проект сообщества. Он **не связан с Telegram, не одобрен и не поддерживается им**.

## Что такое Tribune?

[Dictator](https://github.com/TelegramMessenger/Dictator) — ИИ-агент, встроенный в Telegram для macOS. Это [Hermes Agent](https://github.com/NousResearch/hermes-agent) в приватной VM: он читает, ищет, готовит черновики и отправляет сообщения в рамках твоих правил, а ещё собирает add-ons и меняет экраны клиента на **Loom**, языке интерфейса Dictator. Есть он только на Mac.

**Tribune приносит его в Linux и Windows одним нативным приложением** — не веб-страницей и не отдельным демоном:

- **Нативный мессенджер**: Rust и [TDLib](https://github.com/tdlib/td), один бинарник, без браузерного движка.
- **Loom, переписанный на Rust**: те же документы, на которых в Dictator сделаны add-ons, виджеты и экраны клиента, работают в Tribune.
- **Настоящая изоляция агента**: Hermes работает в VM (QEMU с KVM на Linux, WHPX на Windows) и достаёт до компьютера только через хост приложения.
- **Твои правила**: Allow, Ask или Never на каждое действие. Секретные чаты и служебные сообщения недоступны никогда.
- **Ключ остаётся у тебя**: ключ модели живёт на хосте, который сам добавляет его к каждому запросу и следит за лимитами.
- **Любая модель**: OpenRouter, Anthropic, OpenAI, подписка ChatGPT или локальная модель.

## Как это устроено

```mermaid
%%{init: {"theme": "base", "themeVariables": {"fontFamily": "-apple-system, BlinkMacSystemFont, Segoe UI, Helvetica, Arial, sans-serif", "primaryColor": "#1C1C1E", "primaryTextColor": "#EDEDEC", "primaryBorderColor": "#3A3A3E", "lineColor": "#8E8E93", "clusterBkg": "#141415", "clusterBorder": "#2C2C2E", "titleColor": "#A1A1A6", "edgeLabelBackground": "#1C1C1E", "textColor": "#EDEDEC"}}}%%
flowchart LR
    subgraph App["tribune (Rust)"]
        S[Экраны и add-ons<br/>Loom-документы]
        L[Движок Loom<br/>компилятор · VM · рантайм · раскладка]
        T[TDLib]
        A[Хост агента<br/>политики · действия · прокси · секреты]
    end
    subgraph VM["Изолированная VM"]
        H[Hermes Agent]
    end
    S --> L
    L <--> T
    A <--> T
    A <--> L
    H <-->|только vsock / pipe| A
    A -->|добавляет API-ключ| M[(Провайдер модели)]
    style VM stroke:#E3A535,stroke-width:1.5px
```

Вся архитектура, статус, блокеры и эпики — в [плане](docs/ru/plan.md).

## Статус

| Часть | Состояние |
|---|---|
| Движок Loom: синтаксис, значения, компилятор, рантайм, раскладка | ✅ все 702 Loom-документа Dictator разбираются, 700 компилируются; 275 тестов |
| Отрисовка | 🟡 базовые виды на слое Slint |
| Нативный клиент | 🟡 вход (QR, телефон, 2FA), список чатов, история |
| Add-ons на живых данных, отправка, медиа | следующие (v0.1) |
| Хост агента, VM, действия в Telegram, студия | v0.2 |
| Собственные экраны Dictator как интерфейс приложения | v0.3 |

## Дорожная карта

| Релиз | Что получаешь |
|---|---|
| **v0.1** демо нативного клиента (Linux) | нативный мессенджер с add-ons на Loom на живых данных |
| **v0.2** агент | Hermes в VM, действия по твоим правилам, чат с агентом, add-ons, которые собирает агент; альфа для Windows |
| **v0.3** экраны Dictator | экраны клиента как Loom-документы, которые агент может править |
| **v1.0** паритет | всё, что умеет Dictator, плюс раскладка как данные и текстовые предпросмотры для моделей без зрения |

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

1. Прочитай [CONTRIBUTING.ru.md](CONTRIBUTING.ru.md): роли, как взять задачу, как мы ревьюим.
2. Выбери задачу с меткой [`good first issue`](https://github.com/tribune-project/tribune-port/labels/good%20first%20issue) или из эпика своей роли и напиши в ней `/claim`.
3. Вклад с помощью ИИ приветствуется. Следуй [AGENTS.md](AGENTS.md); за то, что отправляешь, отвечаешь ты.

Больше всего нужны: **Rust**, **2D-отрисовка и шейпинг текста**, **TDLib**, **QEMU/KVM**, **пакеты для Linux**, **Windows**.

## Репозитории

| Репозиторий | Что это |
|---|---|
| [tribune](https://github.com/tribune-project/tribune) | приложение и движок Loom (Rust); приватный, пока не решён блокер B1 |
| [tribune-port](https://github.com/tribune-project/tribune-port) | этот репозиторий: документация, план, доска задач |
| [telegram-macos](https://github.com/tribune-project/telegram-macos), [Loom](https://github.com/tribune-project/Loom), [Dictator](https://github.com/tribune-project/Dictator) | зеркала upstream только для чтения: спецификация, по которой переносим |
| [agent-desktop](https://github.com/tribune-project/agent-desktop) | зеркало agent-desktop для управления рабочим столом |
| [tribune-client](https://github.com/tribune-project/tribune-client) | в архиве: ранний веб-прототип |

## Вопросы и ответы

**Это официальный продукт Telegram?**
Нет. Tribune — независимый проект сообщества, он не связан с Telegram. Upstream Dictator принадлежит его авторам.

**Почему нативное приложение, а не веб?**
Скорость, память и интерфейс, который может собирать агент: Loom-документам нужен настоящий движок интерфейса, а не браузерная страница с прикрученным HTML.

**Зачем переписывать Loom, а не встроить что-то другое?**
Экраны Dictator, его add-ons и инструменты агента — всё это Loom. Запуская те же документы, мы получаем паритет с Dictator без переписывания каждого экрана.

**Могут ли забанить аккаунт?**
Автоматические действия через сторонний клиент могут упереться в лимиты Telegram. Tribune использует твой собственный `api_id`, по умолчанию спрашивает перед отправкой и держит консервативные лимиты.

**Что с лицензией?**
У Dictator нет файла лицензии, а Loom живёт в коде под GPLv2, поэтому мы запрашиваем правообладателя (блокер B1). Пока ответа нет, репозиторий кода остаётся приватным и сборки мы не публикуем. Документация в этом репозитории — под Apache-2.0.

## Лицензия

[Apache-2.0](LICENSE) для документации и скриптов в этом репозитории. У upstream-проектов свои лицензии.
