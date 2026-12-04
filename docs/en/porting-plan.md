# Tribune: plan for porting Dictator to Linux (and Windows)

Tribune is a community fork of [Dictator](https://github.com/TelegramMessenger/Dictator) that ports it to Linux and Windows. The project is not affiliated with Telegram.

Status: draft v2, 2026-12-04 (v2 fixed Windows isolation, estimate totals, the upstream pace and milestone M2). Code snapshot: `main` @ `79f796c`; dependencies from a sparse checkout of `telegram-macos` @ `098396d`.

This document is for the people who will write the fork's code: how things work today, what stands in the way, the architecture we are building, who does what each week, and what it costs in person-days with AI assistants.

---

## 0. Summary

- **The core is portable.** `HarnessCore` is 86.6k lines of Swift. About 53.7k (62%) use only Foundation, about 14.6k (17%) need mechanical swaps (CryptoKit → swift-crypto, `os.Logger` → swift-log), and about 18.4k (21%) are tied to macOS. The guest side (Debian, Hermes, `harness_mcp.py`) already runs on Linux.
- **The main problem is the Telegram client, not the core.** On macOS the agent's chat and the execution of 343 Telegram actions live inside a fork of Telegram for macOS (`LocalAgent`, 44k lines, plus `AIAssistantUI`, 25k lines, on `TelegramCore`/`Postbox`/AppKit). It does not exist for Linux and Windows and never will. We replace it with our own component.
- **We do not port the GUI app.** `AgentHarnessApp` (30k lines of AppKit + TGUIKit) is rewritten as a web UI on top of the existing `/v1/*` API inside a Tauri shell: one codebase for Linux and Windows.
- **Loom widgets and edits to Telegram's own screens are out of the MVP:** `LoomUI` (62k lines) is pure AppKit, and Telegram for macOS is what draws the widgets.
- **What a month can realistically deliver:** a Linux beta (VM on QEMU/KVM, bot channel, local chat, a basic set of Telegram actions through TDLib, web UI, AppImage/.deb). That is about 92 person-days with AI, so 5 active contributors for 4 weeks. Windows in the same month is a core alpha with a QEMU VM accelerated by WHPX, given two dedicated contributors. Full parity with macOS takes 2–3 months.

---

## 1. Current architecture

### 1.1 Diagram

```
Telegram for macOS (GPLv2, separate repository)            Dictator.app (this repository)                      Linux VM (Debian 13 arm64)
┌────────────────────────────────────┐   unix socket   ┌────────────────────────────────────────┐   vsock   ┌──────────────────────────────┐
│ AIAssistantUI  — "AI Assistant" chat│  agent.sock     │ ClientServer  /v1/* (~80 routes)       │  :8642    │ Hermes API server            │
│ LocalAgent     — LocalAgentClient   │───────────────▶│ ClientPeer    client signature check    │─────────▶│  memory, skills, tools        │
│                — 343 actions on     │◀── poll ───────│ ActionBroker  action queue              │           │  opencode, plugins           │
│                  TelegramCore       │ /v1/actions/*   │ AgentLink     sessions, streaming       │◀─────────│ harness_mcp.py               │
│ AssistantStudio — add-ons, Loom     │                 │ ProxyServer   :8080, model key          │   :8080   │  mcp__telegram__*, mcp__mac__*│
│ Loom (LoomUI)   — widget rendering  │                 │ ToolRouter    ~30 tool services         │           └──────────────────────────────┘
└────────────────────────────────────┘                 │ SecretStore   Keychain                  │
                                                       │ HarnessVirtualMachine  Virtualization.fw│
Bot API (phone) ◀── long poll ────────────────────────▶│ TelegramBotRunner  remote bot           │
                                                       │ Dictation, MacScripts, agent-desktop    │
                                                       │ AgentHarnessApp  (AppKit UI, menu bar)  │
                                                       └────────────────────────────────────────┘
```

### 1.2 Components and size

| Component | Where | Lines | Platform | Role |
|---|---|---:|---|---|
| `HarnessCore` | `Sources/HarnessCore` | 86,644 | mostly Foundation | VM, proxy, sockets, action queue, policies, memory, plugins, bot, dictation |
| `AgentHarnessApp` | `Sources/AgentHarnessApp` | 29,915 | AppKit, TGUIKit, SwiftUI, Metal | window and menu bar: setup, model, secrets, permissions, activity |
| `AgentHarness` (CLI `agent-harness`) | `Sources/AgentHarness` | 406 | Foundation | the same core for scripts and tests |
| `DictatorSetup` + `dictator` | `Sources/DictatorSetup`, `DictatorTool` | 1,036 | Foundation | setup helper and MCP server for outside agents |
| `LoomWidgetKit` | `Sources/LoomWidgetKit` | 402 | AppKit through Loom | compiling and checking widgets |
| Tests | `Tests/` | 53,254 | XCTest | the basis for verifying the port |
| `agent-desktop` (Vercel, Apache-2.0) | `third-party/agent-desktop` | Rust | **already has `crates/linux` (124k) and `crates/windows` (79k)** | operating apps through the accessibility tree |
| External: `LocalAgent` | telegram-macos | 43,877 | TelegramCore, Postbox, AppKit | socket client and the 343 Telegram actions |
| External: `AIAssistantUI` | telegram-macos | 25,340 | Cocoa, TGUIKit | chat, pairing sheet, settings |
| External: `Loom` | telegram-macos | ~222,000 | `LoomCore`/`LoomCompiler` are nearly pure Swift, `LoomUI` is AppKit | UI language and engine |
| External: `TGUIKit`, `ColorPalette`, `NeuralActivityUI` | telegram-macos | ~41,800 | AppKit | only for `AgentHarnessApp` |

### 1.3 Key flows

1. **Chat.** Telegram → `POST /v1/message` → `AgentLink` → Hermes in the VM over vsock 8642 → the reply streams back.
2. **Agent tools.** Hermes calls `mcp__<service>__<tool>` → `harness_mcp.py` → `ProxyServer` (vsock 8080) `/harness/<service>/<tool>` → `ToolRouter` → `ToolHandler`.
3. **Telegram actions.** The agent queues an action in `ActionBroker` → Telegram polls `/v1/actions/next`, checks the policy (Allow/Ask/Never), runs it through `TelegramCore` and returns `/v1/actions/result`. The catalog is `telegram-tools.json` (343 tools in 17 groups).
4. **Model.** The provider key lives only on the host. `ProxyServer` adds it and restricts routes, models, `max_tokens` and the daily limit.
5. **Bot channel.** `TelegramBotRunner` polls the Bot API from the host, pairs with `/pair <code>`, and uses the same `/v1/message` flow. **This channel does not need Telegram for macOS.**

### 1.4 The security model the macOS version relies on

- The model key never enters the VM; the VM has only vsock channels (and NAT when internet access is on).
- `agent.sock` is mode 0600, and the client's code signature is checked (`ClientPeer`, team `6N38VWS5BX`, hardened runtime).
- Policies, pairing and Lockdown are kept in the Keychain (`StateSeal`, `PairingSeal`), so editing files cannot loosen the rules.
- Updates are signed with DSA/Ed25519 (`AppUpdates`); golden images are signed with Telegram's key and delivered through Telegram's update channel.

---

## 2. Portability map

| Subsystem | Main files | On macOS | Linux replacement | Windows replacement | Difficulty |
|---|---|---|---|---|---|
| Hypervisor | `HarnessVirtualMachine.swift` (233), `Harness+Computer.swift`, `VMStorage.swift`, `Harness+DiskCopies.swift` | Virtualization.framework, EFI, virtio-vsock/fs/net, APFS clones | QEMU/KVM (`vhost-vsock-pci`, virtiofsd, passt/slirp, QMP), qcow2 backing files or reflink | the same QEMU with WHPX acceleration (every Windows edition); virtio-serial to a named pipe instead of vsock; 9p or file transfer over the channel instead of virtiofs | High |
| Guest image | `ImageStore.swift`, `GoldenBuilder.swift`, `scripts/golden*` | Debian arm64 raw, built on Apple Silicon | Debian amd64 only, built in Linux CI | the same amd64 image | Medium |
| Secrets and seals | `SecretStore.swift`, `StateSeal.swift`, `PairingSeal.swift`, `Harness+Credentials.swift` | Keychain with ACLs | Secret Service (libsecret) with an encrypted file fallback | DPAPI / Credential Manager | Medium |
| Socket client check | `ClientPeer.swift`, `ClientServer.swift` | `SecCode`, audit token | `SO_PEERCRED` → `/proc/<pid>/exe` → hash or path allowlist | named pipe + `GetNamedPipeClientProcessId` + Authenticode | Medium |
| Sockets, processes | `UnixSocketClient.swift`, `ProxyServer.swift`, `GuestGuardian.swift` and others (`import Darwin`) | Darwin, kqueue | Glibc, epoll/Dispatch | WinSDK, AF_UNIX (Win10 1803+) or named pipes | Low (Linux) / Medium (Win) |
| Crypto, logging | 24 files `CryptoKit`, 11 `os` | CryptoKit, os.Logger | swift-crypto (same API), swift-log | same | Low |
| HTTP client | 15 files `URLSession` | URLSession | `FoundationNetworking` (curl); check streaming and WebSocket | same | Low–medium |
| Media and on-device AI | `Tools/MediaTools.swift`, `Tools/OnDeviceAI.swift`, `TextLanguage.swift` | AVFoundation, Vision, Speech, NaturalLanguage, FoundationModels | ffmpeg/ffprobe, tesseract, whisper.cpp, fastText-lid, or move into the VM | same | Medium |
| Dictation | `Dictation/*` (~6,000 lines) | event tap, Carbon hotkeys, Speech, Metal HUD, clipboard | PipeWire/Pulse, whisper.cpp, hotkeys through the GlobalShortcuts portal or evdev, typing through wtype/ydotool/xdotool | WASAPI, RegisterHotKey, SendInput | High (Wayland) |
| Computer control | `MacMCP.swift`, `MacAccess.swift`, `MacRender.swift`, `agent-desktop` | AX API, helper | `agent-desktop` linux (AT-SPI), already written | `agent-desktop` windows (UIA), already written | Low–medium |
| AppleScript | `MacScripts.swift`, `XcodeAutopilot.swift` | osascript | a `LinuxScripts` set: xdg-open, notify-send, D-Bus (MPRIS), wl-copy/xclip | PowerShell scripts | Medium |
| Calendar | `EventKitCalendarStore.swift`, `Tools/MacCalendarTools.swift` | EventKit | drop (the Google Calendar plugin remains) or CalDAV | drop | Low |
| Updates | `Updates/AppUpdates.swift` | Sparkle-like appcast, Telegram's signature | GitHub Releases + minisign/Ed25519 with our own key; AppImage update info | winget/MSIX | Low |
| Paths | `MacFiles.swift`, `MacRuntimes.swift`, `AddonProfiles.swift`, `DiagnosticsBundle.swift` | `~/Library/Application Support`, `.app/Contents` | XDG (`$XDG_DATA_HOME/tribune` etc.) | `%APPDATA%\Tribune` | Low |
| "Duck", rendering | `DuckRender/*` | Metal, CoreGraphics | disable in the MVP | disable | — |
| GUI | `AgentHarnessApp` | AppKit, TGUIKit | web UI in Tauri | same | High (new code) |
| Telegram client | `LocalAgent`, `AIAssistantUI` (external) | fork of Telegram for macOS | bot channel + our own `tg-bridge` on TDLib + local chat in the UI | same | **Very high** |
| Loom widgets, add-ons | `LoomWidgetKit`, `GuestWidgets.swift`, `GuestAddons.generated.swift` | drawn by Telegram for macOS | MVP: disable; later, HTML/Mini App in the local chat | same | High |

---

## 3. Blockers

Priority: **P0** — without a solution the fork cannot start or makes no sense; **P1** — no MVP without it; **P2** — affects parity.

| # | Blocker | Priority | Problem | Solution | Owner |
|---|---|---|---|---|---|
| B1 | **License** | P0 | The Dictator repository has **no LICENSE file**, which by default means "all rights reserved". Telegram for macOS is GPLv2; no license is visible for Loom. A public fork without a clear license is legally exposed. | Ask the rights holder (TelegramMessenger) for a license or explicit permission. Forking on GitHub is allowed by GitHub's terms (forks of public repositories are always public), but until we hear back we do not distribute builds and keep Dictator-derived code only in the GitHub fork; code taken from GPL parts stays GPLv2. | Lead |
| B2 | **No Telegram client for Linux/Windows** | P0 | The "AI Assistant" chat and the 343 actions live in Telegram for macOS (`LocalAgent` on `TelegramCore`, Apple platforms only). | Three layers: (1) the bot channel `TelegramBotRunner` as the main entry point, which already exists; (2) a local chat in the web UI on top of `/v1/message`; (3) a new process, `tg-bridge`, on TDLib, which talks to the core with the same protocol as `LocalAgentClient` (`/v1/actions/next`, `/v1/actions/result`, `/v1/confirm`, `/v1/status`). The core barely changes. | Telegram team |
| B3 | **Dependence on Telegram's infrastructure** | P0 | Golden images and the appcast are delivered through Telegram's update channel and signed with its key; `ServerlessDeployProxy` → `cloud.telegram.org`; Mini Apps on `tgcloud.ai`; `assets.fetch` through the Telegram client. None of this is available to a fork. | Our own Ed25519 keys, images delivered through GitHub Releases or S3; tgcloud/Mini Apps disabled or replaced by our own tunnel (cloudflared; there is a `tunnel` plugin). | DevOps |
| B4 | **Hypervisor** | P1 | `Virtualization.framework` exists only on macOS. We need vsock, virtiofs, NAT, a memory balloon, a console, clean shutdown and disk snapshots. | A `Hypervisor` protocol in the core; Linux uses QEMU/KVM (`/dev/kvm`, `/dev/vhost-vsock`; the user must be in the `kvm` group); Windows uses the same QEMU with WHPX acceleration: it works on every Windows 10/11 edition, Home included, while Hyper-V exists only in Pro, Enterprise and Education. The guest channel goes over virtio-serial to a Windows named pipe that only the current user can open (QEMU on Windows has no vhost-vsock, and a localhost TCP port would be open to every local process). Enabling the Windows Hypervisor Platform feature needs admin rights once. **WSL2 is rejected:** by default the guest mounts the Windows drives (`/mnt/c`) and can run `.exe` files on the host; turning that off happens in `/etc/wsl.conf` inside the guest, which the agent's root can undo, and all WSL distributions share one VM and kernel. | VM team |
| B5 | **amd64 image** | P1 | The image is built only for arm64 on Apple Silicon (`dictator-arm64.raw.zst`), and the Deep Memory Python lock files are arm64 only. | Move `golden-build.sh` to Linux + QEMU, add amd64 locks, build in CI. The fallback (provisioning from `cloud.debian.org`) already exists in the code. | VM team |
| B6 | **Swift on Linux/Windows** | P1 | The code has **zero** `#if os(...)`: it has never been built outside macOS. `NSObject` delegates, `import Darwin`, `Security`, `Bundle.module`, `FoundationNetworking`. The `HarnessObjC` target contains Objective-C (`@try/@catch` for NSException), and Linux has no ObjC runtime; only dictation and the "duck" use it. | A "compile at any cost" phase: stubs under `#if os(macOS)`, then the platform abstraction layer (PAL). Toolchain: Swift 6.x (official images for Linux and Windows). | Core team |
| B7 | **A weaker security model** | P1 | There is no code-signing equivalent for checking the socket client; Secret Service is readable by any process of the same user; the Keychain seal for policies has no one-to-one replacement. | `SO_PEERCRED` + an allowlist of binaries by hash; the socket in `$XDG_RUNTIME_DIR` with mode 0600; a pairing token for the UI and `tg-bridge`; document honestly what this does not protect against. Optionally run the core as a separate system user. | Security |
| B8 | **No GUI** | P1 | 30k lines of AppKit do not carry over. | A new web UI (Tauri v2 + Svelte or React) on top of `/v1/*`; a tray app; notifications for approvals. | Frontend |
| B9 | **TDLib terms and bans** | P1 | Automated actions on behalf of a user through a third-party client (a userbot) hit flood limits and can get the account banned. We need our own `api_id`. | Each user enters their own `api_id`/`api_hash`; conservative limits; every write action defaults to Ask; the bot channel is the safe default. | Telegram team |
| B10 | **Divergence from upstream** | P1 | Upstream makes 32–88 commits a day (measured 1–3 December 2026), mostly in `HarnessCore`. If the fork drifts even for a week, merging becomes a project of its own. | Wrap, do not rewrite: macOS code stays under `#if os(macOS)`, Linux implementations go into new files `Platform/Linux/*`. **Daily** automated sync: CI merges upstream into the port branch and opens a PR; on a conflict it files an `upstream-conflict` issue, which the maintainer on duty resolves the same day. | Lead + Core |
| B11 | **Wayland** | P2 | Global hotkeys, typing and screen capture are restricted on Wayland, and the ways around it differ between GNOME, KDE and wlroots. | The GlobalShortcuts/RemoteDesktop portals where available, `ydotool` (uinput) as a fallback, X11 as a separate path. Dictation ships after the MVP. | Desktop |
| B12 | **Loom widgets and add-ons** | P2 | Without Telegram for macOS there is nothing to draw them; `LoomUI` is AppKit. | MVP: disable the widget and add-on tools in the catalog. Later: render HTML or a Mini App in the local chat. | Frontend (after MVP) |
| B13 | **Apple on-device AI** | P2 | Speech, Vision, NaturalLanguage, FoundationModels. | whisper.cpp, tesseract, fastText-lid; drop FoundationModels. | Desktop |

---

## 4. Target architecture of the fork

```
                  ┌────────────── Tribune Desktop (Tauri v2, Linux/Windows) ────────────────┐
                  │ Setup · Model · Secrets · Permissions · Plugins · Activity · Chat · Tray │
                  └───────────────┬──────────────────────────────────────────────────────────┘
                                  │ HTTP /v1/* over a unix socket (Linux) / named pipe (Windows) + token
┌──────────────┐  /v1/actions/*   ▼
│ tg-bridge    │◀──────────▶ ┌──────────────────────────── tribuned (HarnessCore, Swift) ──────────────────────────────┐
│ (TDLib)      │             │ ClientServer · AgentLink · ProxyServer · ToolRouter · ActionBroker · TelegramBotRunner   │
│ 343 → MVP 80 │             │ ─────────────────────────── Platform Abstraction Layer ──────────────────────────────── │
└──────────────┘             │ Hypervisor · SecretVault · PeerAuthenticator · AppPaths · Notifier · Updater ·           │
                             │ MediaProbe · SpeechToText · OCR · HotkeyService · TextInjector · AudioCapture ·          │
                             │ DesktopControl(agent-desktop) · HostScripts                                               │
                             │   macOS impl (as today)    │  Linux impl (QEMU, libsecret…)  │ Windows impl (WHPX, DPAPI…)   │
                             └────────────────────────────────────┬────────────────────────────────────────────────────┘
                                                                  │ vsock (Linux) / virtio-serial over a named pipe (Windows)
                                                       ┌──────────▼──────────┐
                                                       │ Debian amd64 guest  │  unchanged: Hermes, harness_mcp.py
                                                       └─────────────────────┘
```

Decisions we take now and do not reopen:

1. **The core stays in Swift.** Rewriting 86k lines in Rust or Go takes longer than porting and would cut us off from upstream merges.
2. **The core is a daemon, `tribuned`**, and the CLI is `tribune` (a systemd user service on Linux, a service or background process on Windows); the UI is a separate process. On macOS nothing changes.
3. **`tg-bridge` is a separate process** speaking the `LocalAgentClient` protocol. The Telegram team picks the language in week 1: Rust (`tdlib-rs`) or Python (`python-telegram`/`aiotdlib`). Recommendation: Rust, which shares the build with `agent-desktop` and ships as one binary.
4. **The Linux hypervisor is QEMU/KVM.** Cloud Hypervisor stays an option for later (its hybrid vsock over a unix socket needs no access to `/dev/vhost-vsock`).
5. **The Windows VM is the same QEMU, accelerated by WHPX.** It works on every Windows edition, reuses the Linux backend (WP3) and keeps the agent in a real VM. Hyper-V would leave out Windows Home, and WSL2 does not isolate the agent (see B4). A Hyper-V backend can come later if WHPX proves too slow.
6. **The Telegram tool catalog gets a `platforms` flag**; tools that `tg-bridge` cannot run yet stay out of the MCP schemas.
7. **x86_64 only.** arm64 hosts are not planned. Asahi users can run upstream Dictator on macOS; a Raspberry Pi lacks the memory and disk speed for the VM; cloud ARM servers (Oracle Ampere, AWS Graviton) usually have no nested virtualization, so there is no `/dev/kvm` to run the VM; Windows on Snapdragon is a niche. Supporting it would add an ARM CI and tests to every release for almost no users. The code stays architecture-neutral (no hard-coded image names or QEMU machine types), so a community arm64 port remains a small task, and such PRs are welcome.

---

## 5. Scope and estimates

Estimates are in **person-days (pd)**. "Without AI" is an experienced developer working by hand. "With AI" is the same developer with Claude Code/Codex in a "compile → test → fix" loop. The savings differ by kind of work: mechanical porting ×0.3–0.4, new infrastructure ×0.6, UI ×0.5, VM integration and debugging ×0.6–0.8 (AI helps little where you must watch a live system).

### 5.1 Linux MVP (the goal for the month)

| WP | Work package | Contents | Without AI | With AI | Depends on |
|---|---|---|---:|---:|---|
| WP0 | Fork and infrastructure | license (B1), rebranding, vendoring the needed external packages, a Swift 6 Docker image, CI (GitHub Actions: build + test), task board | 6 | 4 | — |
| WP1 | Core builds on Linux | `Package.swift` with conditional targets; remove AppKit/Loom from the core's dependency graph; swift-crypto, swift-log, `FoundationNetworking`, `Glibc`; stubs for macOS files | 20 | 7 | WP0 |
| WP2 | Platform abstraction layer (PAL) | the protocols from §4, macOS implementation = today's code, injected through `Harness` | 10 | 5 | WP1 |
| WP3 | QEMU/KVM hypervisor | configuration, vsock both ways (`AF_VSOCK`; pick a free CID and store it in the config, or two VMs on one machine collide), virtiofsd, passt/slirp NAT, QMP (shutdown, balloon, stats), serial console to the log, snapshots (qcow2 backing / reflink), crash recovery | 16 | 10 | WP2 |
| WP4 | amd64 image | `golden-build.sh` on Linux, amd64 locks for Hermes and Deep Memory, provisioning from `cloud.debian.org`, signing and delivery with our keys | 9 | 6 | WP3 |
| WP5 | Security | `SecretVault` (libsecret + fallback), `StateSeal`/`PairingSeal` on top of the vault, `PeerAuthenticator` (`SO_PEERCRED`), tokens for the UI and `tg-bridge`, threat model | 10 | 6 | WP2 |
| WP6 | Bot channel on Linux | run `TelegramBotRunner` and its tests, approvals through the bot as the main Ask path | 5 | 3 | WP1, WP5 |
| WP7 | `tg-bridge` on TDLib (MVP) | sign-in (phone, code, 2FA, QR), the `/v1/actions/*` and `/v1/confirm` protocol, the policy engine (Allow/Ask/Never, no secret chats and no 777000, blocked chats), ~80 tools: reading, search, sending, replies, files, folders, contacts | 30 | 15 | WP1 |
| WP8 | Desktop UI (Tauri) | tray; screens for Setup, Model/ChatGPT OAuth, Secrets, Telegram policy, Plugins, Activity/journal, Computer/VM; approval dialogs; a **local chat** streaming `/v1/message` | 30 | 15 | WP1 (API) |
| WP9 | Host tools | `MediaTools` → ffmpeg; OCR/STT → tesseract/whisper.cpp; `HostScripts` for Linux; bundle `agent-desktop` linux; XDG paths; drop EventKit and Xcode | 14 | 8 | WP2 |
| WP11 | Packages and updates | AppImage + .deb (+ AUR), systemd user unit, autostart, signed update checks through GitHub Releases | 6 | 4 | WP8, WP4 |
| WP12 | Tests | run the 53k lines of tests on Linux, mark macOS-only ones, an integration test "VM → Hermes → reply" in CI with KVM | 12 | 6 | WP1 |
| WP13 | Documentation | fork README, installation, threat model, contributor guide, AGENTS.md/CLAUDE.md for AI agents | 4 | 3 | — |
| | **Linux MVP total** | | **172** | **92** | |

### 5.2 After the MVP (Linux parity)

| WP | Package | Without AI | With AI |
|---|---|---:|---:|
| WP7b | The remaining ~260 Telegram tools in `tg-bridge` | 40 | 20 |
| WP10 | Dictation: PipeWire, whisper.cpp, hotkeys (portal/evdev), typing, HUD | 18 | 10 |
| WP14 | Widgets and add-ons through HTML/Mini App in the local chat | 20 | 12 |
| WP15 | Desktop view (SPICE/VNC instead of `VZVirtioGraphics`) | 6 | 4 |
| | **Total** | **84** | **46** |

### 5.3 Windows

| WP | Package | Without AI | With AI |
|---|---|---:|---:|
| W1 | Core on Swift for Windows: WinSDK sockets, named pipes, `Process`, paths | 14 | 8 |
| W2 | `Hypervisor` on Windows: the QEMU backend from WP3 with WHPX acceleration, virtio-serial over a named pipe instead of vsock, the shared folder through 9p or the channel (spike first), enabling the Windows Hypervisor Platform feature | 18 | 10 |
| W3 | DPAPI/Credential Manager, pipe client checks | 5 | 3 |
| W4 | Installer (MSIX or NSIS through Tauri), autostart, updates | 5 | 3 |
| W5 | Host tools and `agent-desktop` windows | 7 | 4 |
| W6 | Dictation (WASAPI, RegisterHotKey, SendInput) | 10 | 6 |
| | **Windows total** (UI and `tg-bridge` are reused) | **59** | **34** |

### 5.4 Summary

| Scope | Without AI | With AI | People for 4 weeks (5 pd a week each) |
|---|---:|---:|---:|
| Linux MVP | 172 | 92 | ~5 |
| + Windows alpha (W1–W5) | 49 | 28 | +1.5 |
| Full parity, Linux + Windows | 315 | 172 | ~8.5, or 5 people for 7 weeks |

**About "a month":** a Linux beta in a month is realistic with five people who actually close tasks (not people who "joined the chat"), and only if B1 and B3 are settled in week 0. Windows in a month gives an alpha: core, VM and UI without dictation. Full parity with macOS takes another 4–6 weeks.

---

## 6. Team and roles

There are no names yet, so these are roles. The Linux MVP needs at least 5 people plus a lead; Windows needs 1–2 more.

| Role | Count | Profile | Packages |
|---|---:|---|---|
| **L — Lead/maintainer** | 1 | knows Swift and the core's architecture | B1, PAL interfaces (WP2), reviews of all PRs, upstream merges, catalog decisions |
| **C — Core** | 1 | Swift, Linux, SwiftPM | WP1, WP2 (implementation), WP12 |
| **V — VM/Infra** | 1 | QEMU/KVM, Debian, images | WP3, WP4, WP15 |
| **S — Security** | 0.5 | Linux IPC, libsecret, threat modelling | WP5, pre-release audit |
| **T — Telegram** | 1–2 | TDLib, Telegram API | WP6, WP7, WP7b |
| **F — Frontend** | 1 | Tauri, TS/Svelte or React | WP8, WP14 |
| **D — Desktop/DevOps** | 1 | Linux desktop, packaging, CI | WP0 (CI), WP9, WP11, WP10 |
| **W — Windows** | 1–2 | Windows, QEMU/WHPX, Swift for Windows | W1–W6, from week 2 |

---

## 7. Calendar: who does what, and when

Week 0 is preparation (2–3 days before the start). Weeks 1–4 are development. Every week ends with a milestone and a demo.

### Week 0: preparation (lead + DevOps)

| Who | Task | Done when |
|---|---|---|
| L | B1: settle the license; decide when to open the showcase repository | written answer or decision |
| L | Cut WP0–WP13 into issues of 0.5–2 pd with acceptance criteria; task board | ≥ 60 issues, each with a WP label and a role |
| L | Draft the PAL protocols (signatures) and the `#if os(...)` rules | `Platform/README.md` in the fork |
| D | Swift 6 Docker image + CI skeleton (the build fails but runs) | a green "hello" pipeline |
| L | AGENTS.md for AI agents: fork rules, how to run the build and tests | ✅ file in the repository; add build commands once they exist |

### Week 1: "it builds and boots the VM"

| Who | Task | Result |
|---|---|---|
| C | WP1: the core builds on Linux (stubs for macOS files), `agent-harness --help` runs | `swift build` green in CI |
| L + C | WP2: PAL protocols in code, macOS implementations by moving existing code | upstream macOS build not broken |
| V | WP3: QEMU boots the Debian amd64 cloud image, vsock 8642/8080 both ways (as a standalone tool; wired into the core in week 2, once WP2 is ready) | vsock ping host ↔ guest |
| S | WP5: `SecretVault` on libsecret, `PeerAuthenticator` on `SO_PEERCRED`, as a standalone module wired into the core in week 2 | unit tests |
| T | WP7: TDLib prototype: sign-in, `getChats`, `sendMessage`; choose the `tg-bridge` language | demo script |
| F | WP8: Tauri skeleton, tray, Status screen from `/v1/status` (against a mock) | the window opens on Linux and Windows |
| D | WP0: CI with tests; WP9: XDG paths and an ffmpeg wrapper | CI runs `swift test` |

**M1 (end of week 1):** `agent-harness` on Linux starts the VM through QEMU, and Hermes answers a request from the CLI.

### Week 2: "first message"

| Who | Task | Result |
|---|---|---|
| C | WP12: HarnessCore tests on Linux, macOS-only ones marked | ≥ 70% of tests green |
| V | WP3: virtiofs, NAT, QMP shutdown, recovery; WP4: provisioning without a golden image | full setup from scratch on a clean machine |
| S + C | WP5: `StateSeal`/`PairingSeal` on top of the vault, client tokens | UI ↔ daemon pairing |
| T | WP6: bot channel on Linux; WP7: the `/v1/actions/*` protocol, policy engine, 20 read and search tools | the agent reads chats through `tg-bridge` |
| F | WP8: Setup, Model (API key + ChatGPT OAuth), Secrets, local chat with streaming | you can set it up and talk from the UI |
| D | WP9: `agent-desktop` linux in the build, `HostScripts` | `mac__*` tools → `desktop__*` |
| W | W1: the core builds on Swift for Windows | `swift build` on a Windows runner |

**M2 (end of week 2):** on a clean Linux machine a user installs from source, sets up through the CLI (`tribune setup`, based on the existing `dictator setup`), messages the bot in Telegram from a phone and gets an answer from the agent in the VM.

### Week 3: "features"

| Who | Task | Result |
|---|---|---|
| T (×2) | WP7: write tools (send, reply, forward, files, folders, contacts) with Ask; approvals in the UI and the bot | ~80 MVP tools |
| F | WP8: Telegram policy, Plugins, Activity/journal, Computer/VM, approval notifications | all MVP screens |
| V | WP4: amd64 golden image in CI, signed with our key, delivered through Releases | install < 5 minutes on a good connection |
| C | Plugins (`plugins/*.md`) on Linux, unavailable tools hidden by the `platforms` flag | an honest catalog |
| D | WP11: AppImage + .deb + systemd user unit | the package installs and starts |
| S | Review of IPC and secrets, threat model in the docs | document + fixed findings |
| W | W2: QEMU + WHPX backend (named-pipe link to the guest) | Hermes answers on Windows from the CLI |

**M3 (end of week 3):** feature-complete Linux alpha: UI, bot, local chat, ~80 Telegram actions with policies, packages.

### Week 4: "stabilise and release"

| Who | Task | Result |
|---|---|---|
| Everyone | Bug fixing from community testing (Ubuntu 24.04, Fedora 41, Arch; GNOME, KDE) | 0 blocking bugs |
| C + L | Work through pending upstream sync PRs, final check that the macOS build is not broken | the fork stays mergeable |
| S | Pre-release audit | checklist closed |
| D | Signed release, download page, AUR | `v0.1.0-beta` |
| F / D | If time allows, start WP10 (dictation) or WP14 | groundwork for v0.2 |
| W | W3–W5: secrets, installer, `agent-desktop` windows | `v0.1.0-alpha-windows` |
| L + everyone | WP13: docs, retrospective, v0.2 plan | published |

**M4 (end of week 4):** Linux `v0.1.0-beta`, Windows `v0.1.0-alpha`.

### Critical path

`B1 → WP1 → WP2 → WP3 → WP4 → integration test → release`. Any delay here moves the whole month. WP7 (`tg-bridge`) and WP8 (UI) run in parallel against a mock API and do not block the critical path until week 3: M2 is checked through the CLI, and setup in the UI belongs to M3.

---

## 8. Using AI so the estimates hold

- **"The compiler is the oracle"** (WP1, W1): an agent in a Docker container loops `swift build` → fix until the build is green, one directory or subsystem per task. A human reviews only the `#if` boundaries and the stubs.
- **Tests as the specification** (WP12, WP7): the 53k lines of tests already describe the behaviour. For `tg-bridge` we first generate contract tests from `telegram-tools.json` (schema → expected TDLib call), then the implementation.
- **Catalog → code** (WP7, WP7b): each of the 343 tools is its own task: "schema from JSON + TDLib method + test". It parallelises well across people and agents.
- **Where AI does not save time:** debugging QEMU and vsock, Wayland, TDLib behaviour on a live account, security review. We budget human time there, and the multipliers in §5 account for it.
- **Rules for AI pull requests:** every PR has a test; at most ~400 changed lines; reviewed by a human from the relevant role; changes in `Platform/*` and in security only with a review from S or L.

---

## 9. Risks

| Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|
| The license does not allow a public fork (B1) | medium | critical | settle in week 0; fallback: keep the showcase private, or a clean-room rewrite of disputed parts |
| Community contributors drop out after week 1 | high | high | issues of 0.5–2 pd, a backup for every role, weekly demos |
| Upstream changes faster than we merge (B10) | high | high | PAL instead of rewriting, a daily automated sync PR and a maintainer on duty |
| Account bans through TDLib (B9) | medium | high | bot channel by default, Ask for writes, limits, a warning in the UI |
| Users lack access to `/dev/kvm` and `/dev/vhost-vsock` | high | medium | a check in `tribune doctor`, clear instructions, a udev rule in the .deb |
| Holidays: with a 7 December start, weeks 3–4 fall on 24 December – 6 January | high | high | move the start to January, or ask contributors about availability up front and count weeks 3–4 as half weeks |
| Surprises in `FoundationNetworking` (SSE streaming, WebSocket) | medium | medium | a spike in week 1; fallback: AsyncHTTPClient |
| Swift for Windows is unstable at this scale | medium | medium | Windows is an alpha; its schedule does not pressure Linux |
| QEMU with WHPX is slower or less stable than KVM | medium | medium | measure it in the W2 spike; a Hyper-V backend for Pro editions as the fallback |
| Hermes or guest packages do not build for amd64 | low | medium | the provisioning path from `cloud.debian.org` already exists |

---

## 10. The first 48 hours

1. Lead: write to the rights holder about B1. ✅ The forks exist in the `tribune-project` organisation; the `tribune-port` showcase is private for now.
2. Lead: open the showcase, the task board and a coordination channel; announce the call for roles C, V, T, F, D, S, W.
3. DevOps: a Swift 6 Docker image + CI that at least runs `swift build`.
4. Core: a `linux/compile` branch off `tribune` in `tribune-project/Dictator`. First goal: `HarnessCore` without `AgentHarnessApp` and `LoomWidgetKit`; from `HarnessObjC`, keep only the C part (`DuckSharedMemory.c`) on Linux and put `HarnessObjC.m` under macOS.
5. VM: on a machine with `/dev/kvm`, boot the Debian amd64 cloud image in QEMU with `vhost-vsock-pci` and check the host ↔ guest connection.
