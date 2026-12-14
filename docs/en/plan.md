---
title: Tribune plan — a native desktop client with Dictator's AI agent
description: Architecture, components, status, epics and roadmap of Tribune, a native Rust desktop client that brings Dictator's AI agent and Loom add-ons to Linux and Windows.
---

# Tribune plan

Tribune is a **native desktop client** for Linux and Windows, written in Rust, with **Dictator's AI agent built in**. It does for Linux and Windows what Dictator and its Telegram for macOS fork do on the Mac: one app that is your messenger, your agent's home and the place where the agent builds interface for you.

This page replaces the earlier porting plan (a Swift port of the Dictator core plus a web UI). That plan is retired: no web UI, no separate Swift daemon, no Web A client.

## 1. What we build

| You get | How |
|---|---|
| A fast native messenger | Rust + [TDLib](https://github.com/tdlib/td); one binary, no browser engine |
| An AI agent that acts for you within your rules | [Hermes Agent](https://github.com/NousResearch/hermes-agent) in an isolated VM, driven by an agent host written in Rust inside the app |
| Interface that the agent can build and change | **Loom**, Dictator's UI language, reimplemented in Rust: add-ons, widgets and the app's own screens are Loom documents |
| Permissions you control | Allow / Ask / Never for every action; secret chats and service messages are never available |
| Your model key stays yours | the key lives on the host; the VM only reaches the model through the host proxy |

## 2. Architecture

```mermaid
%%{init: {"theme": "base", "themeVariables": {"fontFamily": "-apple-system, BlinkMacSystemFont, Segoe UI, Helvetica, Arial, sans-serif", "primaryColor": "#1C1C1E", "primaryTextColor": "#EDEDEC", "primaryBorderColor": "#3A3A3E", "lineColor": "#8E8E93", "clusterBkg": "#141415", "clusterBorder": "#2C2C2E", "titleColor": "#A1A1A6", "edgeLabelBackground": "#1C1C1E", "textColor": "#EDEDEC"}}}%%
flowchart TB
    subgraph App["tribune — one native app (Rust)"]
        UI[Shell and screens<br/>Loom documents]
        LOOM[Loom engine<br/>syntax · compiler · VM · runtime · layout]
        R[Renderer<br/>paint list → window]
        TG[Telegram layer<br/>TDLib]
        DATA[Loom data modules<br/>telegram.* · ui.* · settings.*]
        HOST[Agent host<br/>policies · action queue · proxy · secrets · studio]
        VMM[VM manager<br/>QEMU/KVM · WHPX]
    end
    subgraph VM["Isolated VM (Debian)"]
        H[Hermes Agent<br/>memory · skills · MCP tools]
    end
    UI --> LOOM --> R
    LOOM <--> DATA <--> TG
    HOST <--> TG
    HOST <--> LOOM
    HOST --> VMM --> VM
    H <-->|vsock / named pipe only| HOST
    HOST -->|adds API key| M[(Model provider)]
    TG <--> T[(Telegram)]
    style VM stroke:#E3A535,stroke-width:1.5px
```

How it maps to Dictator:

| Dictator (macOS) | Tribune (Linux, Windows) |
|---|---|
| Telegram for macOS fork (Swift, AppKit, TelegramCore) | `tribune` app: Rust, TDLib |
| Loom (`LoomCore`, `LoomCompiler`, `LoomUI` on AppKit) | `loom-*` crates in Rust; renderer on our own paint layer |
| `LoomTelegram` data modules (`ui`, `settings`, `communityList`…) | Loom data modules on TDLib |
| `LocalAgent` (343 Telegram actions) and `AssistantStudio` (add-on tools) | agent host in Rust: action catalog, policies, studio |
| `Dictator.app` / `HarnessCore` (VM on Virtualization.framework, proxy, secrets in Keychain) | agent host in Rust: QEMU/KVM or WHPX, proxy, Secret Service or DPAPI |
| Hermes in a Debian VM | unchanged |

**Why Loom matters.** In Dictator, 702 screens of the Telegram client are Loom documents, and the agent edits them with `loom_*` tools and builds add-ons with `addon_*` tools. Reimplementing the Loom engine means those screens, add-ons and tools work in Tribune with the same documents, so parity comes by construction instead of rewriting every screen.

**Rendering.** The Loom runtime produces a laid-out element tree; the renderer turns it into a flat paint list. Today the paint layer is [Slint](https://slint.dev) (window, primitives, input). It is thin and replaceable: an evaluation of `winit` + `vello` + `parley` (exact text shaping shared by layout and paint, effects, a permissive license) is part of epic E3.

## 3. Status

| Area | State |
|---|---|
| Loom syntax (`loom-syntax`) | ✅ all 702 Loom documents of Dictator parse |
| Loom values and standard library (`loom-core`) | ✅ all 75 builtins |
| Loom compiler (`loom-compiler`) | ✅ 700 of 702 documents compile (the 2 left are 3D game demos) |
| Loom runtime and layout (`loom-runtime`) | ✅ element tree, reactivity, async actions, timers, lazy lists; layout matches Swift bit for bit on its stack-shrink digest |
| Renderer | 🟡 Slint paint layer: text, stacks, cards, buttons, toggles, fields, progress, sliders |
| Telegram client | 🟡 sign-in (QR, phone, code, 2FA), chat list, chat history; no sending yet |
| Loom data modules | ❌ not started: Dictator's screens compile and run but show no data |
| Agent host, VM, actions, studio | ❌ not started |
| Packages | ❌ not started |

Tests: 275 pass across the workspace (2026-12-15).

## 4. Blockers

| # | Blocker | Plan |
|---|---|---|
| B1 | **License of Dictator and Loom is unclear.** The Dictator repository has no license file; Telegram for macOS (where Loom lives) is GPLv2. | Ask the rights holder (E0). Until then the `tribune` code repository stays private and we publish no builds. |
| B2 | **Renderer license and fidelity.** Slint is GPLv3 or its own royalty-free license, which may not combine with GPLv2 code; text measurement is approximate. | Decide in E3 after B1: keep Slint or move to `vello` + `parley`. |
| B3 | **Telegram's infrastructure.** Dictator's guest images and updates are signed and delivered by Telegram. | Our own signing keys and GitHub Releases (E0, E10). |
| B4 | **Automated actions can hit Telegram limits.** | Each user's own `api_id`; writes ask first by default; conservative rate limits (E6). |

## 5. Epics and roadmap

Each epic is an issue labelled `epic` on the [task board](https://github.com/tribune-project/tribune-port/issues); its tasks carry the epic's label `epic:E<n>` and an estimate in person-days.

| Epic | Goal | Release |
|---|---|---|
| **E0** Project, license, CI | B1 answered, license chosen, CI, signing keys | v0.1 |
| **E1** Native client | a messenger you can live in: sending, media, avatars, notifications, folders, search | v0.1 |
| **E2** Loom engine | the language and runtime, complete apart from 3D and games | v0.1 |
| **E3** Renderer | exact text, effects, animation, media, accessibility, input; Slint or vello decision | v0.1 → v0.3 |
| **E4** Loom add-ons | add-ons with live Telegram data in the native shell: panels, badges, buttons, menu items | v0.1 |
| **E10** Linux packages | AppImage, .deb, AUR, signed updates | v0.1 |
| **E5** Agent host | VM on QEMU/KVM, guest image, proxy, secrets, peer checks, Hermes link | v0.2 |
| **E6** Telegram actions | the action catalog on TDLib with Allow/Ask/Never, confirmations, limits, bot channel | v0.2 |
| **E7** AI Assistant chat | the agent's chat, confirmation cards, activity, setup | v0.2 |
| **E8** Studio | the agent builds add-ons: `addon_*` tools, starters, text previews, versions, undo | v0.2 |
| **E9** Dictator screens | data modules on TDLib; Dictator's own screens as the app UI; `loom_*` screen tools | v0.3 |
| **E11** Windows | client, WHPX VM, secrets, installer | v0.2 → v0.3 |

Releases:

- **v0.1 — native client demo (Linux).** A native messenger with Loom add-ons on live data. No agent yet.
- **v0.2 — the agent.** Hermes in a VM, Telegram actions under your rules, the AI chat, add-ons built by the agent. Windows alpha.
- **v0.3 — Dictator's screens.** The app's own screens run as Loom documents; the agent edits them.
- **v1.0 — parity** with Dictator, plus Tribune's extras: layout as data the agent can read and edit, text previews for models without vision.

## 6. Roles

| Role | Profile | Epics |
|---|---|---|
| **L** Lead | architecture, reviews, license | E0 |
| **R** Rust / Loom | compilers, runtimes, Rust | E2, E4, E8, E9 |
| **G** Graphics | 2D rendering, text shaping, UI toolkits | E3, E7 |
| **T** Telegram | TDLib, Telegram API | E1, E6, E9 |
| **A** Agent / VM | QEMU/KVM, Linux, networking | E5 |
| **S** Security | IPC, secrets, threat models | E5, E6 |
| **D** Desktop / DevOps | packaging, CI, Linux desktop | E0, E10 |
| **W** Windows | Windows, WHPX, installers | E11 |

## 7. How we work

- **Port by reference.** The Swift sources of Dictator and Telegram for macOS are the specification; we port module by module and port their tests with every assertion. Deviations are written down in each crate's `PORTING.md`.
- **Prove it.** Every change runs the build and tests; Loom changes also run the corpus check (`loom-check`, `loom-compile`) over all of Dictator's documents.
- **AI-assisted work is welcome**, with a human responsible for every change ([AGENTS.md](https://github.com/tribune-project/tribune-port/blob/main/AGENTS.md)).
