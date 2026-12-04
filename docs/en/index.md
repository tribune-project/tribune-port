---
title: Tribune — Telegram Dictator for Linux and Windows
description: Tribune is Telegram Dictator for Linux and Windows, a community port of Dictator, a self-hosted AI agent for Telegram that runs in an isolated VM, to Linux and Windows.
---

# Tribune

**Telegram Dictator for Linux and Windows: an open-source, self-hosted AI agent for Telegram.**

Tribune is a community port of [Dictator](https://github.com/TelegramMessenger/Dictator), the AI assistant that Telegram's team builds for Telegram for macOS. The agent runs in an isolated virtual machine, reads and acts in your Telegram only within the permissions you set, and never sees your model API key.

!!! warning "Pre-alpha"
    Nothing to install yet: the port is in progress. Tribune is not affiliated with Telegram.

## Why Tribune

- **A personal AI agent in Telegram**, reachable from any Telegram app through your own bot or from a local chat window.
- **Real isolation:** QEMU with KVM on Linux, QEMU with WHPX on Windows. The agent reaches your computer only through narrow, audited channels.
- **Your API key stays on the host.** The proxy adds it to requests and enforces limits.
- **Permissions you control:** Allow, Ask or Never for every Telegram action.
- **Any model:** OpenRouter, Anthropic, OpenAI, a ChatGPT plan or a local model.
- **Plugins and MCP tools:** GitHub, Notion, Gmail, Linear, Slack, a browser and more.

## Where we are

Read the [porting plan](porting-plan.md): the current architecture, the blockers, the target design, the estimates and the week-by-week schedule. Live progress is on the [project page on GitHub](https://github.com/tribune-project/tribune-port#progress).

## Help build it

We need Swift, QEMU/KVM, TDLib, Tauri/TypeScript, Linux packaging and Windows/QEMU skills. Start with the [contributor guide](https://github.com/tribune-project/tribune-port/blob/main/CONTRIBUTING.md) and pick a [good first issue](https://github.com/tribune-project/tribune-port/labels/good%20first%20issue).
