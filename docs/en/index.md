---
title: Tribune — a native desktop client with Dictator's AI agent, for Linux and Windows
description: Tribune is a native desktop client for Linux and Windows, written in Rust, with Dictator's AI agent and Loom add-ons built in. The agent runs in an isolated VM and acts only within your Allow / Ask / Never rules.
---

# Tribune

**A native desktop client for Linux and Windows, with Dictator's AI agent built in.**

Tribune is written in Rust on top of [TDLib](https://github.com/tdlib/td). It brings what [Dictator](https://github.com/TelegramMessenger/Dictator) does on the Mac to Linux and Windows: an AI agent that lives in an isolated virtual machine, acts in your chats only within the rules you set, never sees your model API key, and builds interface for you in **Loom**, Dictator's UI language, which Tribune reimplements in Rust.

!!! warning "Pre-alpha"
    Nothing to install yet. Tribune is a community project and is not affiliated with Telegram.

## Why Tribune

- **Native, not a web page.** One Rust binary, no browser engine.
- **An agent with real isolation.** [Hermes Agent](https://github.com/NousResearch/hermes-agent) runs in a VM (QEMU with KVM on Linux, WHPX on Windows) and reaches your computer only through the app's host.
- **Your rules.** Allow, Ask or Never for every action; secret chats and service messages are never available.
- **Your key stays on your machine.** The host proxy adds it to each model request.
- **Interface the agent can build.** Add-ons, widgets and the app's own screens are Loom documents, the same ones Dictator uses.

## Where we are

The Loom engine is ported: all 702 of Dictator's Loom documents parse and 700 compile; the runtime and layout engine run them. The client signs in (QR or phone), shows chats and history. Next: sending and media, add-ons on live data, then the agent. Details in the [plan](plan.md).

## Read next

- [Plan](plan.md): architecture, status, blockers, epics, roadmap, roles.
- [Loom engine](loom.md): how the Loom port is built and checked.
- [Build from source](build.md): for contributors.
- [Task board](https://github.com/tribune-project/tribune-port/issues) and the [contributor guide](https://github.com/tribune-project/tribune-port/blob/main/CONTRIBUTING.md).
