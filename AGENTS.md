# AGENTS.md

Rules for coding agents (Claude Code, Codex, Copilot and others) working on Tribune. Humans: see [CONTRIBUTING.md](CONTRIBUTING.md).

## Project

Tribune ports Dictator, an AI agent for Telegram, from macOS to Linux and Windows. Read [docs/en/porting-plan.md](docs/en/porting-plan.md) before your first task: section 1 is the current architecture, section 3 the blockers, section 4 the target design.

| Repository | Branch you work on | Contents |
|---|---|---|
| tribune-project/Dictator | `tribune` | the core being ported (Swift, SwiftPM) |
| tribune-project/tribune-port | `main` | docs, CI, new components (`tg-bridge`, desktop UI) |
| tribune-project/Loom, telegram-macos, agent-desktop | none | read-only mirrors |

## Rules

- **Never commit to `main` of a fork.** It mirrors upstream and automation overwrites it.
- **Wrap, do not rewrite.** macOS code stays unchanged under `#if os(macOS)`. Linux and Windows code goes into new files in `Platform/Linux/` and `Platform/Windows/` behind the platform protocols. Do not reformat, rename or move upstream files: every changed upstream line is a future merge conflict.
- **macOS behaviour must not change.** If a change cannot avoid touching shared logic, say so in the pull request.
- **Follow upstream style** in the core: clear names, no comments in code except task markers.
- **One task per pull request**, about 400 changed lines at most, with `Closes #<issue>`.
- **Prove it.** Run the build and the tests and quote the command and its result. Never claim something works without running it.
- **Tests:** add or update a test for every behaviour change.
- **Docs are bilingual.** When you change a document, change both the English and the Russian version (`*.md` and `*.ru.md`, or `docs/en/` and `docs/ru/`).
- **Security boundaries need care:** secrets, sockets and peer checks, Telegram policies and the VM boundary. Never weaken a check to make a test pass. Flag such changes for the S role.
- **No secrets** in code, logs, tests or fixtures: API keys, tokens, phone numbers, real chat content.
- **No Telegram branding:** do not use Telegram's name as our product name, and do not use its logo. Tribune is not affiliated with Telegram.
- **Commit identity:** use the contributor's GitHub no-reply email, never a personal one.

## Useful facts

- Upstream core: `Sources/HarnessCore` (~87k lines). About 62% uses only Foundation, 17% needs mechanical swaps (CryptoKit → swift-crypto, `os.Logger` → swift-log), 21% is tied to macOS.
- The client protocol is HTTP over a Unix socket, `/v1/*`, in `ClientServer.swift`. `tg-bridge` speaks the same protocol as Telegram for macOS's `LocalAgentClient`.
- The guest VM is Debian and already runs on Linux. Do not change guest scripts unless the task says so.
