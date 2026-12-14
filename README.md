<div align="center">

<h1><picture><source media="(prefers-color-scheme: dark)" srcset="brand/tribune-wordmark-reversed.svg"><img src="brand/tribune-wordmark.svg" alt="Tribune: a native desktop client with Dictator's AI agent, for Linux and Windows" width="360"></picture></h1>

**A native desktop client for Linux and Windows, with Dictator's AI agent built in.**
Written in Rust on TDLib. The agent lives in an isolated VM, acts only within your rules, never sees your model key, and builds interface for you in Loom.

**English** · [Русский](README.ru.md)

![Status: pre-alpha](https://img.shields.io/badge/status-pre--alpha-E3A535.svg?labelColor=161617)
![Rust](https://img.shields.io/badge/Rust-native-3A3A3E.svg?labelColor=161617&color=3A3A3E)
![Platforms: Linux | Windows](https://img.shields.io/badge/platforms-Linux%20%7C%20Windows-3A3A3E.svg?labelColor=161617&color=3A3A3E)
[![Contributors welcome](https://img.shields.io/badge/contributors-welcome-3A3A3E.svg?labelColor=161617&color=3A3A3E)](CONTRIBUTING.md)

</div>

> **Status: pre-alpha, nothing to install yet.** Tribune is a community project. It is **not affiliated with, endorsed by or supported by Telegram**.

## What is Tribune?

[Dictator](https://github.com/TelegramMessenger/Dictator) is an AI agent built into Telegram for macOS: [Hermes Agent](https://github.com/NousResearch/hermes-agent) in a private VM that reads, searches, drafts and sends within the rules you set, and builds add-ons and changes the client's screens in **Loom**, Dictator's UI language. It exists only on the Mac.

**Tribune brings it to Linux and Windows as one native app**, not a web page and not a separate daemon:

- **A native messenger**: Rust and [TDLib](https://github.com/tdlib/td), one binary, no browser engine.
- **Loom, reimplemented in Rust**: the same documents Dictator uses for add-ons, widgets and the client's own screens run in Tribune.
- **Real isolation for the agent**: Hermes runs in a VM (QEMU with KVM on Linux, WHPX on Windows) and reaches your computer only through the app's host.
- **Your rules**: Allow, Ask or Never for every action. Secret chats and service messages are never available.
- **Your key stays yours**: the model key lives on the host, which adds it to each request and enforces limits.
- **Any model**: OpenRouter, Anthropic, OpenAI, a ChatGPT plan or a local model.

## How it works

```mermaid
%%{init: {"theme": "base", "themeVariables": {"fontFamily": "-apple-system, BlinkMacSystemFont, Segoe UI, Helvetica, Arial, sans-serif", "primaryColor": "#1C1C1E", "primaryTextColor": "#EDEDEC", "primaryBorderColor": "#3A3A3E", "lineColor": "#8E8E93", "clusterBkg": "#141415", "clusterBorder": "#2C2C2E", "titleColor": "#A1A1A6", "edgeLabelBackground": "#1C1C1E", "textColor": "#EDEDEC"}}}%%
flowchart LR
    subgraph App["tribune (Rust)"]
        S[Screens and add-ons<br/>Loom documents]
        L[Loom engine<br/>compiler · VM · runtime · layout]
        T[TDLib]
        A[Agent host<br/>policies · actions · proxy · secrets]
    end
    subgraph VM["Isolated VM"]
        H[Hermes Agent]
    end
    S --> L
    L <--> T
    A <--> T
    A <--> L
    H <-->|vsock / pipe only| A
    A -->|adds API key| M[(Model provider)]
    style VM stroke:#E3A535,stroke-width:1.5px
```

The full design, status, blockers and epics are in the [plan](docs/en/plan.md).

## Status

| Part | State |
|---|---|
| Loom engine: syntax, values, compiler, runtime, layout | ✅ all 702 of Dictator's Loom documents parse, 700 compile; 275 tests |
| Renderer | 🟡 basic views on a Slint paint layer |
| Native client | 🟡 sign-in (QR, phone, 2FA), chat list, history |
| Add-ons with live data, sending, media | next (v0.1) |
| Agent host, VM, Telegram actions, studio | v0.2 |
| Dictator's own screens as the app UI | v0.3 |

## Roadmap

| Release | What you get |
|---|---|
| **v0.1** native client demo (Linux) | a native messenger with Loom add-ons on live data |
| **v0.2** the agent | Hermes in a VM, actions under your rules, the AI chat, add-ons built by the agent; Windows alpha |
| **v0.3** Dictator's screens | the client's screens as Loom documents the agent can edit |
| **v1.0** parity | everything Dictator does, plus layout as data and text previews for models without vision |

## Progress

Generated daily from the [task board](https://github.com/tribune-project/tribune-port/issues) by [a workflow](.github/workflows/status.yml).

<!-- status:start -->
v0.1: **32 of 126** person-days done (25%) · 73 open tasks

```mermaid
%%{init: {"theme": "base", "themeVariables": {"fontFamily": "-apple-system, BlinkMacSystemFont, Segoe UI, Helvetica, Arial, sans-serif", "xyChart": {"backgroundColor": "transparent", "titleColor": "#8E8E93", "xAxisLabelColor": "#8E8E93", "yAxisLabelColor": "#8E8E93", "xAxisTitleColor": "#8E8E93", "yAxisTitleColor": "#8E8E93", "xAxisLineColor": "#8E8E93", "yAxisLineColor": "#8E8E93", "xAxisTickColor": "#8E8E93", "yAxisTickColor": "#8E8E93", "plotColorPalette": "#E3A535"}}}}%%
xychart-beta
  title "v0.1 native client demo by epic, % of estimated person-days done"
  x-axis ["E0", "E1", "E2", "E3", "E4", "E10"]
  y-axis "%" 0 --> 100
  bar [0, 21, 58, 10, 0, 0]
```

v0.2 agent: 0% done · v0.3 and Windows: 0% done

<sub>Updated automatically on 2026-12-15</sub>
<!-- status:end -->

## Contribute

1. Read [CONTRIBUTING.md](CONTRIBUTING.md): roles, how to claim a task, how we review.
2. Pick an issue labelled [`good first issue`](https://github.com/tribune-project/tribune-port/labels/good%20first%20issue) or one of your role's epics, and comment `/claim`.
3. AI-assisted contributions are welcome. Follow [AGENTS.md](AGENTS.md); you stay responsible for what you submit.

Most wanted: **Rust**, **2D rendering and text shaping**, **TDLib**, **QEMU/KVM**, **Linux packaging**, **Windows**.

## Repositories

| Repository | What it is |
|---|---|
| [tribune](https://github.com/tribune-project/tribune) | the app and the Loom engine (Rust); private until blocker B1 is settled |
| [tribune-port](https://github.com/tribune-project/tribune-port) | this repo: docs, plan, task board |
| [telegram-macos](https://github.com/tribune-project/telegram-macos), [Loom](https://github.com/tribune-project/Loom), [Dictator](https://github.com/tribune-project/Dictator) | read-only mirrors of upstream: the specification we port from |
| [agent-desktop](https://github.com/tribune-project/agent-desktop) | mirror of agent-desktop, for desktop control |
| [tribune-client](https://github.com/tribune-project/tribune-client) | archived: the earlier web prototype |

## FAQ

**Is this an official Telegram product?**
No. Tribune is an independent community project and is not affiliated with Telegram. Upstream Dictator belongs to its authors.

**Why native and not a web app?**
Speed, memory, and an interface the agent can build: Loom documents need a real UI engine, not a browser page with HTML glued on.

**Why rewrite Loom instead of embedding something else?**
Dictator's screens, add-ons and agent tools are all Loom. Running the same documents gives parity with Dictator without rewriting each screen.

**Can my account get banned?**
Automated actions through a third-party client can hit Telegram's limits. Tribune uses your own `api_id`, asks before writing by default and keeps conservative limits.

**What about the license?**
Dictator has no license file and Loom lives in GPLv2 code, so we are asking the rights holder (blocker B1). Until we hear back, the code repository stays private and we publish no builds. Docs in this repository are Apache-2.0.

## License

[Apache-2.0](LICENSE) for the docs and scripts in this repository. Upstream projects keep their own licenses.
