---
title: Build Tribune from source
description: How to build, run and test the Tribune native client and its Loom engine on Linux.
---

# Build from source

The code lives in [tribune-project/tribune](https://github.com/tribune-project/tribune), a Cargo workspace. The repository is private until the license question (blocker B1 in the [plan](plan.md)) is settled; ask in an issue for access.

## Requirements (Linux)

| What | Why |
|---|---|
| Rust 1.95 or newer (`rustup update stable`) | Slint 1.19 needs it |
| `patchelf` | the build removes an unused `libunwind.so.1` dependency from the prebuilt TDLib |
| LLVM's `libc++` (Arch: `libc++`; Debian/Ubuntu: `libc++1`) | the prebuilt TDLib links against it |
| About 4 GB of free disk | first debug build of Slint and TDLib |

TDLib itself is downloaded by the `tdlib-rs` crate during the build.

## Telegram credentials

Tribune signs in with your own `api_id` and `api_hash` from [my.telegram.org](https://my.telegram.org). Put them in `.env` in the repository root (it is ignored by git) or in the environment:

```sh
TELEGRAM_API_ID=1234567
TELEGRAM_API_HASH=0123456789abcdef0123456789abcdef
```

The session is stored in `~/.local/share/tribune-native` (mode 0700).

## Run

```sh
cargo run                          # sign in (QR code by default) and open your chats
cargo run -- --mock                # fixture chats, no account
cargo run -- --mock --screenshot out/mock.png   # render once off screen, no display needed
cargo run -- --loom examples/loom_showcase.loom # run a Loom document
```

Other flags: `--density compact|normal|comfortable`, `--chats N` (adds N generated chats in mock mode), `--size WxH`, `--auth-preview qr|phone`, `--prelude <prelude.loom>`.

## Test

```sh
cargo test --workspace
```

Corpus checks need a checkout of [telegram-macos](https://github.com/tribune-project/telegram-macos) (set `LOOM_CORPUS` to its path, or place it at `../upstream/telegram-macos`):

```sh
cargo run -p loom-syntax --bin loom-check -- <telegram-macos>       # parsed 702/702 files
cargo run -p loom-compiler --bin loom-compile -- <telegram-macos>   # compiled 700/702 files
```

## Workspace layout

| Path | What |
|---|---|
| `src/` | the app: TDLib layer (`tg.rs`), Loom host (`loom_host.rs`), shell |
| `ui/` | Slint paint layer and shell views |
| `crates/loom-*` | the Loom engine (see [Loom engine](loom.md)) |
| `examples/` | Loom documents for trying the engine |
