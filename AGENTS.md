# AGENTS.md

Rules for coding agents (Claude Code, Codex, Copilot, Gemini and others) working on Tribune. Humans: see [CONTRIBUTING.md](CONTRIBUTING.md).

## Project

Tribune is a native desktop client for Linux and Windows, written in Rust on TDLib, with Dictator's AI agent and the Loom UI engine built in. Read [docs/en/plan.md](docs/en/plan.md) before your first task: section 2 is the architecture, section 4 the blockers, section 5 the epics. For Loom work read [docs/en/loom.md](docs/en/loom.md).

| Repository | Branch | Contents |
|---|---|---|
| tribune-project/tribune | `main` | the app and the Loom engine, a Cargo workspace (private until blocker B1 is settled) |
| tribune-project/tribune-port | `main` | docs, plan, task board |
| tribune-project/telegram-macos, Loom, Dictator, agent-desktop | none | read-only mirrors of upstream: the specification |

## Rules

- **Port by reference.** When a task ports a Swift module, the Swift source is the specification. Keep behaviour, edge cases and error messages. Port the module's tests with every assertion; a test that needs an unported part stays, marked `#[ignore = "needs …"]`. Write every intentional deviation into the crate's `PORTING.md`.
- **Never copy code from projects other than the upstream mirrors** without the maintainers' approval in the issue.
- **Prove it.** Run `cargo build`, `cargo test` for the crates you touched and `cargo clippy`, and quote the commands and their results. Loom changes also run `loom-check` and `loom-compile` over a telegram-macos checkout. Never claim something works without running it.
- **One task per pull request**, about 400 changed lines at most, with `Closes tribune-project/tribune-port#<issue>`.
- **Rust:** edition 2024, no `unsafe` (crates use `#![forbid(unsafe_code)]`), no new dependencies without a reason written in the pull request.
- **Check screens without images when you cannot see them:** `TRIBUNE_LOOM_TREE=1` prints the laid-out element tree; `--screenshot` renders a PNG off screen.
- **Docs are bilingual.** When you change a document, change the English and the Russian version (`*.md` and `*.ru.md`, or `docs/en/` and `docs/ru/`).
- **Security boundaries need care:** secrets, local sockets and peer checks, Telegram policies (Allow/Ask/Never), the VM boundary. Never weaken a check to make a test pass. Flag such changes for the S role.
- **No secrets** in code, logs, tests or fixtures: API keys, `api_hash`, tokens, phone numbers, real chat content, sessions.
- **Never act on a real Telegram account in tests**: use the mock mode (`--mock`) or fixtures. Sending, editing or deleting messages needs a human.
- **No Telegram branding:** do not use Telegram's name as our product name, and do not use its logo. Tribune is not affiliated with Telegram.
- **Commit identity:** use the contributor's GitHub no-reply email, never a personal one.

## Useful facts

- Workspace crates: `loom-syntax` (parser), `loom-core` (values, builtins, Document IR, VM), `loom-style`, `loom-compiler` (codegen), `loom-runtime` (element tree, reactivity, layout). The app is the root crate: `src/tg.rs` (TDLib), `src/loom_host.rs` (Loom on the paint layer), `ui/` (Slint).
- Swift sources to port from live in the telegram-macos mirror under `packages/`: `Loom/Sources/LoomCore`, `Loom/Sources/LoomCompiler`, `LoomTelegram`, `LocalAgent`, `AssistantStudio`; the agent host's reference is `Sources/HarnessCore` in the Dictator mirror.
- TDLib is downloaded prebuilt by `tdlib-rs`; the build drops its unused `libunwind.so.1` dependency with `patchelf` and needs LLVM's `libc++` at run time.
