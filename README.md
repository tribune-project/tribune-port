<div align="center">

<h1><picture><source media="(prefers-color-scheme: dark)" srcset="brand/tribune-wordmark-reversed.svg"><img src="brand/tribune-wordmark.svg" alt="Tribune: Telegram Dictator for Linux and Windows" width="360"></picture></h1>

**Telegram Dictator for Linux and Windows.** An open-source, self-hosted AI agent for Telegram.
A community port of Telegram's [Dictator](https://github.com/TelegramMessenger/Dictator): the agent runs in an isolated virtual machine, reads and acts in your Telegram within the permissions you set, and never sees your model API key.

**English** · [Русский](README.ru.md)

[![License: Apache-2.0](https://img.shields.io/badge/license-Apache--2.0-3A3A3E.svg?labelColor=161617&color=3A3A3E)](LICENSE)
![Status: pre-alpha](https://img.shields.io/badge/status-pre--alpha-E3A535.svg?labelColor=161617)
![Platforms: Linux | Windows](https://img.shields.io/badge/platforms-Linux%20%7C%20Windows-3A3A3E.svg?labelColor=161617&color=3A3A3E)
[![Contributors welcome](https://img.shields.io/badge/contributors-welcome-3A3A3E.svg?labelColor=161617&color=3A3A3E)](CONTRIBUTING.md)

</div>

> **Status: pre-alpha, nothing to install yet.** We are porting now and looking for contributors.
> Tribune is a community project. It is **not affiliated with, endorsed by or supported by Telegram**.

<p align="center"><img src="brand/hero.png" alt="Tribune holds a message the agent wants to send as you until you allow it" width="100%"></p>

## What is Tribune?

**Telegram Dictator** is an AI assistant that Telegram's team builds for **Telegram for macOS**. It runs a full AI agent ([Hermes Agent](https://github.com/NousResearch/hermes-agent)) inside a private Linux VM on your Mac and connects it to Telegram, where it can read, search, draft and send messages, run background tasks, use plugins and remember context, always within the rules you set.

It only exists for macOS, and nothing similar is planned for other desktops. **Tribune brings it to Linux and Windows.**

What you get once the port lands:

- **A personal AI agent in Telegram**: chat with it from any Telegram app through your own bot, or from a local chat window.
- **Real isolation**: the agent lives in a virtual machine (QEMU with KVM on Linux, QEMU with WHPX on Windows). It reaches your computer only through narrow, audited channels.
- **Your key stays yours**: the model API key never enters the VM. The host proxy adds it to each request and enforces limits.
- **Permissions you control**: every Telegram action is Allow, Ask or Never. Out of the box, reading is allowed and anything that writes asks first.
- **Bring your own model**: OpenRouter, Anthropic, OpenAI, a ChatGPT plan, or a local model.
- **Plugins and MCP tools**: GitHub, Notion, Gmail, Linear, Slack, a browser and more, already written as plugins upstream.
- **Desktop control**: optional, through [agent-desktop](https://github.com/vercel-labs/agent-desktop), which already supports Linux (AT-SPI) and Windows (UI Automation).

## How it works

```mermaid
%%{init: {"theme": "base", "themeVariables": {"fontFamily": "-apple-system, BlinkMacSystemFont, Segoe UI, Helvetica, Arial, sans-serif", "primaryColor": "#1C1C1E", "primaryTextColor": "#EDEDEC", "primaryBorderColor": "#3A3A3E", "lineColor": "#8E8E93", "clusterBkg": "#141415", "clusterBorder": "#2C2C2E", "titleColor": "#A1A1A6", "edgeLabelBackground": "#1C1C1E", "textColor": "#EDEDEC"}}}%%
flowchart LR
    subgraph You
        TG[Telegram on any device<br/>via your bot]
        UI[Tribune Desktop<br/>settings, approvals, local chat]
    end
    subgraph Host["Your Linux / Windows machine"]
        D[tribuned<br/>proxy · policies · secrets · action queue]
        B[tg-bridge<br/>TDLib, acts as you]
    end
    subgraph VM["Isolated VM (Debian)"]
        H[Hermes Agent<br/>memory · skills · tools]
    end
    TG <--> D
    UI <--> D
    B <--> D
    D <-->|vsock / pipe only| H
    style VM stroke:#E3A535,stroke-width:1.5px
    D -->|adds API key| M[(Model provider)]
```

The core (`HarnessCore`, ~87k lines of Swift) is mostly portable: about 80% of it uses only Foundation or needs mechanical swaps. The hard parts are the hypervisor, the Telegram client that runs actions (macOS uses Telegram for macOS itself; we build `tg-bridge` on [TDLib](https://github.com/tdlib/td)), and a new cross-platform UI. The full analysis, with blockers and estimates, is in the [porting plan](docs/en/porting-plan.md).

## Roadmap

The target is a **Linux beta in about a month** with five active contributors, and a Windows alpha alongside it.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"fontFamily": "-apple-system, BlinkMacSystemFont, Segoe UI, Helvetica, Arial, sans-serif", "primaryColor": "#2A2A2D", "primaryTextColor": "#EDEDEC", "primaryBorderColor": "#3A3A3E", "lineColor": "#8E8E93", "textColor": "#8E8E93", "titleColor": "#8E8E93", "sectionBkgColor": "#8E8E93", "altSectionBkgColor": "#8E8E93", "sectionBkgColor2": "#8E8E93", "taskBkgColor": "#3A3A3E", "taskBorderColor": "#3A3A3E", "taskTextColor": "#EDEDEC", "taskTextLightColor": "#EDEDEC", "taskTextDarkColor": "#EDEDEC", "taskTextOutsideColor": "#8E8E93", "critBkgColor": "#E3A535", "critBorderColor": "#E3A535", "activeTaskBkgColor": "#E3A535", "activeTaskBorderColor": "#E3A535", "doneTaskBkgColor": "#5A5A5E", "doneTaskBorderColor": "#5A5A5E", "gridColor": "#8E8E93", "todayLineColor": "#E3A535"}}}%%
gantt
    title Road to Tribune v0.1 (Linux beta)
    dateFormat YYYY-MM-DD
    axisFormat %d %b
    section Week 0 · Prep
    License, task board, CI skeleton          :w0, 2026-12-07, 3d
    section Week 1 · It builds
    Core builds on Linux (WP1, WP2)           :wp1, after w0, 7d
    QEMU/KVM boots the VM, vsock (WP3)        :wp3, after w0, 7d
    Secrets and peer checks (WP5)             :wp5, after w0, 7d
    M1 · agent answers from the VM            :milestone, crit, m1, after wp1, 0d
    section Week 2 · First message
    Provisioning, bot channel (WP4, WP6)      :wp4, after m1, 7d
    tg-bridge reads Telegram (WP7)            :wp7a, after m1, 7d
    M2 · bot replies on clean Linux           :milestone, crit, m2, after wp4, 0d
    section Week 3 · Features
    tg-bridge writes with approvals (WP7)     :wp7b, after m2, 7d
    Desktop UI and local chat (WP8)           :wp8, after m2, 7d
    AppImage and .deb packages (WP11)         :wp11, after m2, 7d
    M3 · Linux alpha                          :milestone, crit, m3, after wp8, 0d
    section Week 4 · Release
    Hardening, security review, docs          :rel, after m3, 7d
    M4 · v0.1.0-beta                          :milestone, crit, m4, after rel, 0d
    section Windows
    Core on Windows (W1)                      :win1, after m1, 7d
    QEMU + WHPX backend (W2)                  :win2, after win1, 7d
    Installer, secrets (W3, W4)               :win3, after win2, 7d
```

| Platform | Target | Status |
|---|---|---|
| Linux (x86_64) | v0.1 beta | 🛠 porting |
| Windows 10/11 | v0.1 alpha | 🛠 porting |
| macOS | use upstream [Dictator](https://github.com/TelegramMessenger/Dictator) | ✅ upstream |

## Progress

Generated daily from the [task board](https://github.com/tribune-project/tribune-port/issues) by [a workflow](.github/workflows/status.yml).

<!-- status:start -->
Linux MVP: **0 of 92** person-days done (0%) · 96 open tasks

```mermaid
%%{init: {"theme": "base", "themeVariables": {"fontFamily": "-apple-system, BlinkMacSystemFont, Segoe UI, Helvetica, Arial, sans-serif", "xyChart": {"backgroundColor": "transparent", "titleColor": "#8E8E93", "xAxisLabelColor": "#8E8E93", "yAxisLabelColor": "#8E8E93", "xAxisTitleColor": "#8E8E93", "yAxisTitleColor": "#8E8E93", "xAxisLineColor": "#8E8E93", "yAxisLineColor": "#8E8E93", "xAxisTickColor": "#8E8E93", "yAxisTickColor": "#8E8E93", "plotColorPalette": "#E3A535"}}}}%%
xychart-beta
  title "Linux MVP by work package, % of estimated person-days done"
  x-axis ["WP0", "WP1", "WP2", "WP3", "WP4", "WP5", "WP6", "WP7", "WP8", "WP9", "WP11", "WP12", "WP13"]
  y-axis "%" 0 --> 100
  bar [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]
```

After the MVP: 0% done · Windows: 0% done

```mermaid
%%{init: {"theme": "base", "themeVariables": {"fontFamily": "-apple-system, BlinkMacSystemFont, Segoe UI, Helvetica, Arial, sans-serif", "xyChart": {"backgroundColor": "transparent", "titleColor": "#8E8E93", "xAxisLabelColor": "#8E8E93", "yAxisLabelColor": "#8E8E93", "xAxisTitleColor": "#8E8E93", "yAxisTitleColor": "#8E8E93", "xAxisLineColor": "#8E8E93", "yAxisLineColor": "#8E8E93", "xAxisTickColor": "#8E8E93", "yAxisTickColor": "#8E8E93", "plotColorPalette": "#E3A535"}}}}%%
xychart-beta
  title "Linux MVP burndown, person-days left"
  x-axis ["12-03", "12-04", "12-05", "12-06", "12-07", "12-08", "12-09", "12-10", "12-11", "12-12", "12-13"]
  y-axis "pd" 0 --> 92
  line [92, 92, 92, 92, 92, 92, 92, 92, 92, 92, 92]
```

Port branch is **373** upstream commits behind

<sub>Updated automatically on 2026-12-13</sub>
<!-- status:end -->

## Contribute

We are building this with the community, and you can help even with a few hours a week.

1. Read [CONTRIBUTING.md](CONTRIBUTING.md): roles, how to claim a task, how we review.
2. Pick an issue labelled [`good first issue`](https://github.com/tribune-project/tribune-port/labels/good%20first%20issue) or one for your role, and comment `/claim`.
3. AI-assisted contributions are welcome. Follow [AGENTS.md](AGENTS.md), and you stay responsible for what you submit.

Most wanted: **Swift on Linux**, **QEMU/KVM**, **TDLib**, **Tauri/TypeScript**, **Linux desktop packaging**, **Windows and QEMU/WHPX**.

## Repositories

| Repository | What it is |
|---|---|
| [tribune-port](https://github.com/tribune-project/tribune-port) | this repo: docs, plan, task board, new components |
| [Dictator](https://github.com/tribune-project/Dictator) | fork of the core; `main` mirrors upstream, `tribune` holds the port |
| [Loom](https://github.com/tribune-project/Loom) | mirror of the Loom UI engine |
| [telegram-macos](https://github.com/tribune-project/telegram-macos) | mirror of Telegram for macOS, the reference for `LocalAgent` |
| [agent-desktop](https://github.com/tribune-project/agent-desktop) | mirror of agent-desktop, desktop control |

Mirrors sync with upstream every 6 hours, and the port branch gets a sync pull request every day.

## FAQ

**Is Tribune the Telegram Dictator for Linux and Windows?**
It is a community port of Telegram Dictator, the AI agent from Telegram for macOS, to Linux and Windows. It keeps the same design (an agent in an isolated VM, a host proxy that holds your API key, Allow/Ask/Never rules) and is not made or endorsed by Telegram.

**How do I run Telegram Dictator on Linux or Windows today?**
Not yet: Tribune is pre-alpha. Watch the repository for the first Linux beta, or help build it (see [Contribute](#contribute)).

**Is this an official Telegram product?**
No. Tribune is an independent community project. Upstream Dictator belongs to its authors.

**Is it safe to let an AI act in my Telegram?**
The agent has no direct access to your account. It asks the host to run an action, and the host checks your policy first: Allow, Ask or Never per action. Secret chats and Telegram service messages are never available. Writes ask first by default.

**Can my account get banned?**
Automated actions through a third-party client can hit Telegram's limits. Tribune keeps conservative limits, asks before writing by default, and offers a bot-only mode that never acts as you.

**Why not just use the macOS version in a VM?**
Dictator needs Apple's Virtualization framework and Telegram for macOS. Neither runs on Linux or Windows.

**What about the code license?**
Code written for Tribune in this repository is Apache-2.0. Forked upstream code keeps its original terms. See [the plan](docs/en/porting-plan.md#3-blockers), blocker B1.

## License

[Apache-2.0](LICENSE) for code and docs in this repository. Upstream projects keep their own licenses.

<sub>Keywords: Telegram Dictator, Telegram Dictator for Linux, Telegram Dictator for Windows, Dictator AI agent, Telegram AI assistant for Linux, Telegram AI agent for Windows, self-hosted AI agent, open-source Telegram bot with LLM, Hermes Agent, MCP tools, TDLib, QEMU/KVM sandbox, Dictator port.</sub>
