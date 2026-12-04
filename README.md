<div align="center">

<h1><picture><source media="(prefers-color-scheme: dark)" srcset="brand/tribune-wordmark-reversed.svg"><img src="brand/tribune-wordmark.svg" alt="Tribune" width="360"></picture></h1>

**Open-source, self-hosted AI agent for Telegram on Linux and Windows.**
A community port of [Dictator](https://github.com/TelegramMessenger/Dictator): the agent runs in an isolated virtual machine, reads and acts in your Telegram within the permissions you set, and never sees your model API key.

**English** · [Русский](README.ru.md)

[![License: Apache-2.0](https://img.shields.io/badge/license-Apache--2.0-blue.svg)](LICENSE)
![Status: pre-alpha](https://img.shields.io/badge/status-pre--alpha-orange.svg)
![Platforms: Linux | Windows](https://img.shields.io/badge/platforms-Linux%20%7C%20Windows-informational.svg)
[![Contributors welcome](https://img.shields.io/badge/contributors-welcome-brightgreen.svg)](CONTRIBUTING.md)

</div>

> **Status: pre-alpha, nothing to install yet.** We are porting now and looking for contributors.
> Tribune is a community project. It is **not affiliated with, endorsed by or supported by Telegram**.

## What is Tribune?

Dictator is an AI assistant that Telegram's team builds for **Telegram for macOS**. It runs a full AI agent ([Hermes Agent](https://github.com/NousResearch/hermes-agent)) inside a private Linux VM on your Mac and connects it to Telegram, where it can read, search, draft and send messages, run background tasks, use plugins and remember context, always within the rules you set.

It only exists for macOS, and nothing similar is planned for other desktops. **Tribune brings it to Linux and Windows.**

What you get once the port lands:

- **A personal AI agent in Telegram**: chat with it from any Telegram app through your own bot, or from a local chat window.
- **Real isolation**: the agent lives in a virtual machine (QEMU/KVM on Linux, Hyper-V on Windows). It reaches your computer only through narrow, audited channels.
- **Your key stays yours**: the model API key never enters the VM. The host proxy adds it to each request and enforces limits.
- **Permissions you control**: every Telegram action is Allow, Ask or Never. Out of the box, reading is allowed and anything that writes asks first.
- **Bring your own model**: OpenRouter, Anthropic, OpenAI, a ChatGPT plan, or a local model.
- **Plugins and MCP tools**: GitHub, Notion, Gmail, Linear, Slack, a browser and more, already written as plugins upstream.
- **Desktop control**: optional, through [agent-desktop](https://github.com/vercel-labs/agent-desktop), which already supports Linux (AT-SPI) and Windows (UI Automation).

## How it works

```mermaid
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
    D <-->|vsock / hvsock only| H
    D -->|adds API key| M[(Model provider)]
```

The core (`HarnessCore`, ~87k lines of Swift) is mostly portable: about 80% of it uses only Foundation or needs mechanical swaps. The hard parts are the hypervisor, the Telegram client that runs actions (macOS uses Telegram for macOS itself; we build `tg-bridge` on [TDLib](https://github.com/tdlib/td)), and a new cross-platform UI. The full analysis, with blockers and estimates, is in the [porting plan](docs/en/porting-plan.md).

## Roadmap

The target is a **Linux beta in about a month** with five active contributors, and a Windows alpha alongside it.

```mermaid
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
    M1 · agent answers from the VM            :milestone, m1, after wp1, 0d
    section Week 2 · First message
    Provisioning, bot channel (WP4, WP6)      :wp4, after m1, 7d
    tg-bridge reads Telegram (WP7)            :wp7a, after m1, 7d
    M2 · bot replies on clean Linux           :milestone, m2, after wp4, 0d
    section Week 3 · Features
    tg-bridge writes with approvals (WP7)     :wp7b, after m2, 7d
    Desktop UI and local chat (WP8)           :wp8, after m2, 7d
    Packages: AppImage, .deb (WP11)           :wp11, after m2, 7d
    M3 · Linux alpha                          :milestone, m3, after wp8, 0d
    section Week 4 · Release
    Hardening, security review, docs          :rel, after m3, 7d
    M4 · v0.1.0-beta                          :milestone, m4, after rel, 0d
    section Windows
    Core on Windows (W1)                      :win1, after m1, 7d
    Hyper-V backend (W2)                      :win2, after win1, 7d
    Installer, secrets (W3, W4)               :win3, after win2, 7d
```

| Platform | Target | Status |
|---|---|---|
| Linux (x86_64) | v0.1 beta | 🛠 porting |
| Windows 10/11 Pro | v0.1 alpha | 🛠 porting |
| Windows Home | later, weaker isolation (WSL2) | 📋 planned |
| Linux (arm64) | after beta | 📋 planned |
| macOS | use upstream [Dictator](https://github.com/TelegramMessenger/Dictator) | ✅ upstream |

## Progress

Generated daily from the [task board](https://github.com/tribune-project/tribune-port/issues) by [a workflow](.github/workflows/status.yml).

<!-- status:start -->
Linux MVP: **0 of 92** person-days done (0%) · 96 open tasks

```mermaid
xychart-beta
  title "Work package progress, % of estimated person-days done"
  x-axis ["WP0", "WP1", "WP2", "WP3", "WP4", "WP5", "WP6", "WP7", "WP8", "WP9", "WP11", "WP12", "WP13", "WP7b", "WP10", "WP14", "WP15", "W1", "W2", "W3", "W4", "W5", "W6"]
  y-axis "%" 0 --> 100
  bar [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]
```

Port branch is **0** upstream commits behind

<sub>Updated automatically on 2026-12-03</sub>
<!-- status:end -->

## Contribute

We are building this with the community, and you can help even with a few hours a week.

1. Read [CONTRIBUTING.md](CONTRIBUTING.md): roles, how to claim a task, how we review.
2. Pick an issue labelled [`good first issue`](https://github.com/tribune-project/tribune-port/labels/good%20first%20issue) or one for your role, and comment `/claim`.
3. AI-assisted contributions are welcome. Follow [AGENTS.md](AGENTS.md), and you stay responsible for what you submit.

Most wanted: **Swift on Linux**, **QEMU/KVM**, **TDLib**, **Tauri/TypeScript**, **Linux desktop packaging**, **Windows and Hyper-V**.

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

<sub>Keywords: Telegram AI assistant for Linux, Telegram AI agent for Windows, self-hosted AI agent, open-source Telegram bot with LLM, Hermes Agent, MCP tools, TDLib, QEMU/KVM sandbox, Dictator port.</sub>
