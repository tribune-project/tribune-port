# Contributing to Tribune

**English** · [Русский](CONTRIBUTING.ru.md)

Thank you for helping. Tribune ports Dictator, an AI agent for Telegram, from macOS to Linux and Windows. The project is big, so we work in small, well-defined tasks that anyone can pick up. This guide gets you from "I want to help" to a merged pull request.

## 1. Read this first (15 minutes)

1. [README](README.md): what Tribune is and where we are.
2. [Porting plan](docs/en/porting-plan.md), sections 0–4: the current architecture, blockers and the target design. Section 6 lists the roles; section 7 says who does what each week.
3. Upstream [CONTRIBUTING.md](https://github.com/tribune-project/Dictator/blob/main/CONTRIBUTING.md): how the core is organised, if you will touch Swift code.

## 2. Pick a role

| Role | You know | You will work on |
|---|---|---|
| **C · Core** | Swift, SwiftPM, Linux | getting `HarnessCore` to build and pass tests on Linux, the platform layer |
| **V · VM / Infra** | QEMU/KVM, Debian, disk images | the Linux hypervisor backend, the amd64 guest image |
| **S · Security** | Linux IPC, secret storage, threat models | secret storage, socket peer checks, reviews |
| **T · Telegram** | TDLib, Telegram API | the bot channel and `tg-bridge`, which runs Telegram actions |
| **F · Frontend** | Tauri, TypeScript, Svelte or React | the desktop app: setup, settings, approvals, local chat |
| **D · Desktop / DevOps** | Linux desktop, packaging, CI | host tools, AppImage/.deb, release pipeline |
| **W · Windows** | Windows, QEMU/WHPX, Swift for Windows | the Windows port |

Not sure? Test builds on your system and file a "Tested on my system" report. That help is valuable too.

## 3. Take a task

1. Browse [open tasks](https://github.com/tribune-project/tribune-port/issues). Filter by `role:*`, `wp:*` or [`good first issue`](https://github.com/tribune-project/tribune-port/labels/good%20first%20issue).
2. Comment `/claim` on an unassigned task. A bot assigns it to you.
3. Post progress at least every 5 days. A claim without activity for 5 days goes back to the pool automatically, so nobody blocks a task by forgetting it. `/unclaim` releases a task early.
4. Each task says what "done" means and has an estimate in person-days. If it turns out much bigger, say so in the issue, and we will split it.

## 4. Where the code goes

| Change | Repository and branch |
|---|---|
| Porting the core (Swift, `HarnessCore`, the CLI) | [tribune-project/Dictator](https://github.com/tribune-project/Dictator), branch **`tribune`** |
| New components (`tg-bridge`, desktop UI), docs, CI | [tribune-project/tribune-port](https://github.com/tribune-project/tribune-port), branch `main` |
| Loom, telegram-macos, agent-desktop | read-only mirrors: do not open PRs there |

`main` in each fork mirrors upstream and is overwritten by automation. Never commit to it.

### Rules for the core port

The upstream project moves fast (dozens of commits a day). We stay able to merge it only if we wrap code instead of rewriting it:

- macOS code stays as it is, under `#if os(macOS)`. A Linux change must not change macOS behaviour.
- New platform code goes into new files, `Platform/Linux/*` and `Platform/Windows/*`, behind the platform protocols from the plan (section 4).
- Do not reformat, rename or move upstream files. Every changed line in an upstream file is a future merge conflict.
- Follow upstream style: clear names, no comments except task markers.

## 5. Pull requests

- One task, one pull request. Write `Closes #<issue>` in the description.
- Keep it under about 400 changed lines. Bigger changes get split.
- Add or update a test when you change behaviour, or explain why a test is not possible.
- CI must be green.
- Docs come in two languages. If you change a document, update the English and the Russian version in the same pull request. If you cannot write one of them, say so, and a maintainer or another contributor will translate it.
- One approval from a maintainer of the area is needed. Security-sensitive code (secrets, sockets, policies, the VM boundary) needs a review from the S role.

## 6. AI-assisted contributions

You may use Claude Code, Codex, Copilot or any other assistant. Most of this port is mechanical work that AI does well. Rules:

- You are responsible for every line you submit. Read it and understand it.
- Give your agent [AGENTS.md](AGENTS.md). It holds the project rules in a form agents follow.
- Use the build and the tests as the judge. "The agent says it works" is not evidence. Show the command and its output.
- Tick the AI box in the pull request template. It is not held against you: it helps reviewers know where to look.

## 7. Your identity in commits

Every commit records an email address, and anyone can read it. To keep yours private, turn on **Keep my email addresses private** in GitHub → Settings → Emails, and use your no-reply address:

```sh
git config user.email "<id>+<username>@users.noreply.github.com"
```

## 8. Talk to us

- Questions and ideas: [Discussions](https://github.com/tribune-project/tribune-port/discussions).
- A task is unclear: ask in its issue.
- Security problems: privately, as described in [SECURITY.md](SECURITY.md), never in a public issue.

Be kind: see the [Code of Conduct](CODE_OF_CONDUCT.md).

## 9. License of contributions

Contributions to this repository are accepted under [Apache-2.0](LICENSE). Changes you make in the forks are also offered under Apache-2.0, while the upstream code there keeps its original terms.

## Maintainers

- The mirror sync and the daily port sync use the `SYNC_TOKEN` repository secret: a fine-grained token owned by `tribune-project`, limited to the five repositories, with Contents, Pull requests and Workflows set to read and write. Renew it before it expires; the sync workflows fail with a clear error when it is missing.
- When the sync opens an `upstream-conflict` issue, the maintainer on duty resolves it the same day.
