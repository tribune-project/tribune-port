# Contributing to Tribune

**English** · [Русский](CONTRIBUTING.ru.md)

Thank you for helping. Tribune is a native desktop client for Linux and Windows, written in Rust, with Dictator's AI agent and the Loom UI engine built in. The project is big, so we work in small, well-defined tasks that anyone can pick up. This guide gets you from "I want to help" to a merged pull request.

## 1. Read this first (15 minutes)

1. [README](README.md): what Tribune is and where we are.
2. [Plan](docs/en/plan.md): architecture, status, blockers, epics and roles.
3. [Loom engine](docs/en/loom.md) if you will work on Loom, and [Build from source](docs/en/build.md) to get the app running.

## 2. Pick a role

| Role | You know | You will work on |
|---|---|---|
| **R · Rust / Loom** | Rust, compilers, interpreters | the Loom engine, add-ons, the studio, data modules (E2, E4, E8, E9) |
| **G · Graphics** | 2D rendering, text shaping, UI toolkits | the renderer and the app's views (E3, E7) |
| **T · Telegram** | TDLib, Telegram API | the client, Telegram actions for the agent, data modules (E1, E6, E9) |
| **A · Agent / VM** | QEMU/KVM, Debian, Linux networking | the agent host: VM, guest image, proxy, Hermes link (E5) |
| **S · Security** | Linux IPC, secret storage, threat models | secrets, peer checks, policies, reviews (E5, E6) |
| **D · Desktop / DevOps** | Linux desktop, packaging, CI | CI, AppImage/.deb/AUR, signed updates (E0, E10) |
| **W · Windows** | Windows, WHPX, installers | the Windows build (E11) |

Not sure? Test builds on your system and file a "Tested on my system" report. That help is valuable too.

The [call for contributors](https://github.com/tribune-project/tribune-port/discussions/180) describes what each role is working on and where to start.

## 3. Take a task

1. Browse [open tasks](https://github.com/tribune-project/tribune-port/issues). Filter by `role:*`, `epic:*` or [`good first issue`](https://github.com/tribune-project/tribune-port/labels/good%20first%20issue).
2. Comment `/claim` on an unassigned task. A bot assigns it to you.
3. Post progress at least every 5 days. A claim without activity for 5 days goes back to the pool automatically, so nobody blocks a task by forgetting it. `/unclaim` releases a task early.
4. Each task says what "done" means and has an estimate in person-days. If it turns out much bigger, say so in the issue, and we will split it.

## 4. Where the code goes

| Change | Repository and branch |
|---|---|
| The app and the Loom engine (Rust) | [tribune-project/tribune](https://github.com/tribune-project/tribune), branch `main` (private until blocker B1 is settled; ask for access in an issue) |
| Docs, the plan, CI for this repository | [tribune-project/tribune-port](https://github.com/tribune-project/tribune-port), branch `main` |
| telegram-macos, Loom, Dictator, agent-desktop | read-only mirrors of upstream: do not open PRs there |

### Porting from Swift

The Swift sources of Dictator and Telegram for macOS are the specification:

- Port module by module and keep behaviour, including edge cases and error messages.
- Port the module's Swift tests with every assertion. A test that needs a part not ported yet stays, marked `#[ignore = "needs …"]`.
- Write every intentional deviation into the crate's `PORTING.md`.
- Loom changes also run the corpus checks (`loom-check`, `loom-compile`) over all of Dictator's documents.

## 5. Pull requests

- One task, one pull request. Write `Closes #<issue>` in the description.
- Keep it under about 400 changed lines. Bigger changes get split.
- Add or update a test when you change behaviour, or explain why a test is not possible.
- CI must be green.
- Docs come in two languages. If you change a document, update the English and the Russian version in the same pull request. If you cannot write one of them, say so, and a maintainer or another contributor will translate it.
- One approval from a maintainer of the area is needed. Security-sensitive code (secrets, sockets, policies, the VM boundary) needs a review from the S role.

## 6. AI-assisted contributions

You may use Claude Code, Codex, Copilot, Gemini or any other assistant. Porting from a clear specification is work AI does well. Rules:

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

Contributions to this repository (docs, scripts) are accepted under [Apache-2.0](LICENSE). The license of the `tribune` code repository is decided once blocker B1 is settled; see the [plan](docs/en/plan.md#4-blockers).

## Maintainers

- The mirror sync uses the `SYNC_TOKEN` repository secret: a fine-grained token owned by `tribune-project`, limited to the mirror repositories, with Contents and Workflows set to read and write. Renew it before it expires; the sync workflow fails with a clear error when it is missing.
