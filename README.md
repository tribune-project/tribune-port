<div align="center">

<h1><picture><source media="(prefers-color-scheme: dark)" srcset="brand/tribune-wordmark-reversed.svg"><img src="brand/tribune-wordmark.svg" alt="Tribune: a cross-platform fork of Dictator" width="360"></picture></h1>

**Tribune is a cross-platform fork of [Dictator](https://github.com/TelegramMessenger/Dictator) for Linux and Windows.**
Dictator is the AI agent built into Telegram for macOS. Tribune brings the same agent, the same Allow / Ask / Never rules and the same Loom add-ons and screens to Linux and Windows, rewritten as one native Rust app.

**English** · [Русский](README.ru.md)

[![Docs: Apache-2.0](https://img.shields.io/badge/docs-Apache--2.0-3A3A3E.svg?labelColor=161617&color=3A3A3E)](LICENSE)
![Status: pre-alpha](https://img.shields.io/badge/status-pre--alpha-E3A535.svg?labelColor=161617)
![Platforms: Linux | Windows](https://img.shields.io/badge/platforms-Linux%20%7C%20Windows-3A3A3E.svg?labelColor=161617&color=3A3A3E)
[![Contributors welcome](https://img.shields.io/badge/contributors-welcome-3A3A3E.svg?labelColor=161617&color=3A3A3E)](CONTRIBUTING.md)

</div>

> **Status: pre-alpha, nothing to install yet.** The engine underneath works; the app is being built now, and we are looking for contributors.
> Tribune is a community project. It is **not affiliated with, endorsed by or supported by Telegram**.

<p align="center"><img src="brand/hero.png" alt="Tribune holds a message the agent wants to send as you until you allow it" width="100%"></p>

## What we are building

Dictator is only for the Mac: it needs Apple's virtualization and Telegram for macOS. Tribune is the same thing for everyone else. We take Dictator and Telegram for macOS as the reference and rebuild them as one native app for Linux and Windows:

| Dictator on macOS | Tribune on Linux and Windows |
|---|---|
| Telegram for macOS (Swift, AppKit) | a native client in Rust on [TDLib](https://github.com/tdlib/td) |
| Loom, the UI language of its screens and add-ons | the Loom engine rewritten in Rust: the same documents run unchanged |
| `Dictator.app`: VM, proxy, secrets, rules | the same host inside the app: QEMU/KVM or WHPX, Secret Service or DPAPI |
| [Hermes Agent](https://github.com/NousResearch/hermes-agent) in a Debian VM | unchanged |

What you get once it lands:

- **A personal AI agent in your chats.** Ask it in its own chat, or from your phone through your own bot: "summarise what I missed in Work", "tell Anna I'll be late", "every morning, list who is waiting on my reply".
- **Nothing happens behind your back.** Every action is Allow, Ask or Never. Reading is allowed, anything that writes asks first, secret chats and service messages are never available.
- **Real isolation.** The agent lives in a virtual machine and reaches your computer only through the app.
- **Your key stays yours.** The model API key never enters the VM: the app adds it to each request and enforces your limits.
- **Interface on request.** "Show unread mentions from work chats next to the chat list": the agent builds an add-on, shows it to you, and installs it after one click. Everything it changes can be undone.
- **Any model.** OpenRouter, Anthropic, OpenAI, a ChatGPT plan, or a local model.

## How it works

```mermaid
%%{init: {"theme": "base", "themeVariables": {"fontFamily": "-apple-system, BlinkMacSystemFont, Segoe UI, Helvetica, Arial, sans-serif", "primaryColor": "#1C1C1E", "primaryTextColor": "#EDEDEC", "primaryBorderColor": "#3A3A3E", "lineColor": "#8E8E93", "clusterBkg": "#141415", "clusterBorder": "#2C2C2E", "titleColor": "#A1A1A6", "edgeLabelBackground": "#1C1C1E", "textColor": "#EDEDEC"}}}%%
flowchart LR
    subgraph You
        P[Your phone<br/>via your own bot]
    end
    subgraph App["Tribune app (Rust)"]
        UI[Chats, screens, add-ons<br/>written in Loom]
        L[Loom engine]
        TG[TDLib<br/>acts as you]
        H[Agent host<br/>rules · approvals · proxy · secrets]
    end
    subgraph VM["Isolated VM (Debian)"]
        A[Hermes Agent<br/>memory · skills · tools]
    end
    UI <--> L <--> TG
    H <--> TG
    H <--> L
    P <--> H
    A <-->|vsock / pipe only| H
    H -->|adds API key| M[(Model provider)]
    style VM stroke:#E3A535,stroke-width:1.5px
```

The agent never touches your account directly. It asks the app to do something; the app checks your rule (Allow, Ask or Never), shows you a card when it has to ask, and only then acts through TDLib.

The interface is written in **Loom**, Dictator's own UI language. In Dictator, 702 Loom documents make up the client's screens, add-ons and widgets, and the agent edits them with its tools. Tribune reimplements the Loom engine in Rust, so the same documents and the same agent tools work here: parity with Dictator by construction instead of rewriting every screen. The engine is already ported: all 702 documents parse, 700 compile, and the runtime lays them out exactly as the Swift original does. Details in the [plan](docs/en/plan.md) and [Loom engine](docs/en/loom.md).

## Roadmap

```mermaid
%%{init: {"theme": "base", "themeVariables": {"fontFamily": "-apple-system, BlinkMacSystemFont, Segoe UI, Helvetica, Arial, sans-serif", "primaryColor": "#2A2A2D", "primaryTextColor": "#EDEDEC", "primaryBorderColor": "#3A3A3E", "lineColor": "#8E8E93", "textColor": "#8E8E93", "titleColor": "#8E8E93", "sectionBkgColor": "#8E8E93", "altSectionBkgColor": "#8E8E93", "sectionBkgColor2": "#8E8E93", "taskBkgColor": "#3A3A3E", "taskBorderColor": "#3A3A3E", "taskTextColor": "#EDEDEC", "taskTextLightColor": "#EDEDEC", "taskTextDarkColor": "#EDEDEC", "taskTextOutsideColor": "#8E8E93", "critBkgColor": "#E3A535", "critBorderColor": "#E3A535", "activeTaskBkgColor": "#E3A535", "activeTaskBorderColor": "#E3A535", "doneTaskBkgColor": "#5A5A5E", "doneTaskBorderColor": "#5A5A5E", "gridColor": "#8E8E93", "todayLineColor": "#E3A535"}}}%%
gantt
    title Road to Tribune v1.0
    dateFormat YYYY-MM-DD
    axisFormat %d %b
    section Done
    Loom engine in Rust (E2)                      :done, e2, 2026-12-07, 5d
    Sign-in, chats, history (E1)                  :done, e1a, 2026-12-07, 1d
    section v0.1 · native client
    Sending, media, avatars, notifications (E1)   :e1, 2026-12-16, 21d
    Renderer — exact text, effects, input (E3)     :e3, 2026-12-16, 28d
    Add-ons on live data (E4)                     :e4, 2026-12-23, 21d
    Packages — AppImage, .deb, AUR (E10)           :e10, 2027-01-06, 10d
    v0.1 · native client demo                     :milestone, crit, m1, 2027-01-18, 0d
    section v0.2 · the agent
    Agent host — VM, proxy, secrets (E5)           :e5, 2027-01-04, 28d
    Telegram actions under your rules (E6)        :e6, 2027-01-18, 21d
    AI chat and approvals (E7)                    :e7, 2027-01-25, 14d
    Studio — add-ons built by the agent (E8)       :e8, 2027-02-01, 14d
    v0.2 · the agent                              :milestone, crit, m2, 2027-02-15, 0d
    section v0.3 · Dictator's screens
    Data modules and screens (E9)                 :e9, 2027-02-15, 35d
    v0.3 · screens the agent can edit             :milestone, crit, m3, 2027-03-22, 0d
    section Windows
    Client, WHPX VM, installer (E11)              :e11, 2027-01-25, 35d
```

| Release | What you get | Platforms |
|---|---|---|
| **v0.1** native client | a native messenger with add-ons on live data | Linux |
| **v0.2** the agent | Hermes in a VM, actions under your rules, approvals, the AI chat, add-ons built by the agent | Linux, Windows alpha |
| **v0.3** Dictator's screens | the app's own screens as Loom documents the agent can change | Linux, Windows |
| **v1.0** parity | everything Dictator does, plus layout as data and text previews for models without vision | Linux, Windows |

Dates are targets for the current team and move with the number of contributors. macOS users: use upstream [Dictator](https://github.com/TelegramMessenger/Dictator).

## Progress

Generated daily from the [task board](https://github.com/tribune-project/tribune-port/issues) by [a workflow](.github/workflows/status.yml).

<!-- status:start -->
v0.1: **32 of 126** person-days done (26%) · 72 open tasks

```mermaid
%%{init: {"theme": "base", "themeVariables": {"fontFamily": "-apple-system, BlinkMacSystemFont, Segoe UI, Helvetica, Arial, sans-serif", "xyChart": {"backgroundColor": "transparent", "titleColor": "#8E8E93", "xAxisLabelColor": "#8E8E93", "yAxisLabelColor": "#8E8E93", "xAxisTitleColor": "#8E8E93", "yAxisTitleColor": "#8E8E93", "xAxisLineColor": "#8E8E93", "yAxisLineColor": "#8E8E93", "xAxisTickColor": "#8E8E93", "yAxisTickColor": "#8E8E93", "plotColorPalette": "#E3A535"}}}}%%
xychart-beta
  title "v0.1 native client demo by epic, % of estimated person-days done"
  x-axis ["E0", "E1", "E2", "E3", "E4", "E10"]
  y-axis "%" 0 --> 100
  bar [8, 21, 58, 10, 0, 0]
```

v0.2 agent: 0% done · v0.3 and Windows: 0% done

```mermaid
%%{init: {"theme": "base", "themeVariables": {"fontFamily": "-apple-system, BlinkMacSystemFont, Segoe UI, Helvetica, Arial, sans-serif", "xyChart": {"backgroundColor": "transparent", "titleColor": "#8E8E93", "xAxisLabelColor": "#8E8E93", "yAxisLabelColor": "#8E8E93", "xAxisTitleColor": "#8E8E93", "yAxisTitleColor": "#8E8E93", "xAxisLineColor": "#8E8E93", "yAxisLineColor": "#8E8E93", "xAxisTickColor": "#8E8E93", "yAxisTickColor": "#8E8E93", "plotColorPalette": "#E3A535"}}}}%%
xychart-beta
  title "v0.1 burndown, person-days left"
  x-axis ["12-15", "12-16", "12-17", "12-18", "12-19", "12-20", "12-21", "12-22", "12-23", "12-24", "12-25", "12-26"]
  y-axis "pd" 0 --> 94
  line [94, 94, 94, 94, 94, 93.5, 93.5, 93.5, 93.5, 93.5, 93.5, 93.5]
```

<sub>Updated automatically on 2026-12-26</sub>
<!-- status:end -->

## Contribute

We are building this with the community, and you can help even with a few hours a week.

1. Read [CONTRIBUTING.md](CONTRIBUTING.md): roles, how to claim a task, how we review.
2. Pick an issue labelled [`good first issue`](https://github.com/tribune-project/tribune-port/labels/good%20first%20issue) or one from [your role's epic](https://github.com/tribune-project/tribune-port/issues?q=is%3Aopen+label%3Aepic), and comment `/claim`.
3. AI-assisted contributions are welcome. Follow [AGENTS.md](AGENTS.md), and you stay responsible for what you submit.

Most wanted: **Rust**, **2D rendering and text shaping**, **TDLib**, **QEMU/KVM**, **Linux desktop packaging**, **Windows**.

## Repositories

| Repository | What it is |
|---|---|
| [tribune-port](https://github.com/tribune-project/tribune-port) | this repo: docs, plan, task board |
| [tribune](https://github.com/tribune-project/tribune) | the app and the Loom engine in Rust, GPL-3.0-or-later; private for now |
| [telegram-macos](https://github.com/tribune-project/telegram-macos) · [Loom](https://github.com/tribune-project/Loom) · [Dictator](https://github.com/tribune-project/Dictator) | mirrors of upstream: the specification we port from |
| [agent-desktop](https://github.com/tribune-project/agent-desktop) | mirror of agent-desktop, for desktop control |
| [tribune-client](https://github.com/tribune-project/tribune-client) | archived: the earlier web prototype |

Mirrors sync with upstream every 6 hours.

## FAQ

**Is Tribune Dictator for Linux and Windows?**
Yes: it is a cross-platform fork of Dictator. It keeps the same design (an agent in an isolated VM, a host that holds your API key, Allow/Ask/Never rules, add-ons in Loom) and is not made or endorsed by Telegram.

**How do I run it on Linux or Windows today?**
Not yet: Tribune is pre-alpha. Watch the repository for v0.1, or help build it (see [Contribute](#contribute)).

**Why not just run the macOS version in a VM?**
Dictator needs Apple's Virtualization framework and Telegram for macOS. Neither runs on Linux or Windows.

**Why a native app and not a web client?**
Speed and memory, and because the agent builds interface: Loom documents need a real UI engine, not a browser page with HTML glued on. We tried the web route first; it is archived in [tribune-client](https://github.com/tribune-project/tribune-client).

**Is it safe to let an AI act in my chats?**
The agent has no direct access to your account. It asks the app to run an action, and the app checks your rule first: Allow, Ask or Never per action. Secret chats and service messages are never available. Writes ask first by default.

**Can my account get banned?**
Automated actions through a third-party client can hit Telegram's limits. Tribune uses your own `api_id`, asks before writing by default, keeps conservative limits, and offers a bot-only mode that never acts as you.

**What about the code license?**
The app is GPL-3.0-or-later (blocker B1 closed). Vendored code keeps its own license. The code repository is private for now. Docs and scripts in this repository are Apache-2.0.

## License

[Apache-2.0](LICENSE) for the docs and scripts in this repository. Upstream projects keep their own licenses.

<sub>Keywords: Dictator for Linux, Dictator for Windows, Dictator AI agent, AI assistant for messengers on Linux, AI agent for Windows, self-hosted AI agent, native Rust messenger client, TDLib client, Loom UI engine, Hermes Agent, MCP tools, QEMU/KVM sandbox.</sub>
