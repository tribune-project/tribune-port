---
title: Сборка Tribune из исходников
description: Как собрать, запустить и протестировать нативный клиент Tribune и его движок Loom на Linux.
---

# Сборка из исходников

Код лежит в [tribune-project/tribune](https://github.com/tribune-project/tribune): это воркспейс Cargo. Репозиторий приватный, пока не решён вопрос лицензии (блокер B1 в [плане](plan.md)). Доступ можно запросить в задаче.

## Что нужно (Linux)

| Что | Зачем |
|---|---|
| Rust 1.95 или новее (`rustup update stable`) | этого требует Slint 1.19 |
| `patchelf` | сборка убирает из готовой TDLib неиспользуемую зависимость `libunwind.so.1` |
| `libc++` от LLVM (Arch: `libc++`; Debian/Ubuntu: `libc++1`) | готовая TDLib слинкована с ним |
| Около 4 ГБ свободного места | первая debug-сборка Slint и TDLib |

Саму TDLib скачивает крейт `tdlib-rs` во время сборки.

## Ключи Telegram

Tribune входит с твоими `api_id` и `api_hash` с [my.telegram.org](https://my.telegram.org). Положи их в `.env` в корне репозитория (git его игнорирует) или в переменные окружения:

```sh
TELEGRAM_API_ID=1234567
TELEGRAM_API_HASH=0123456789abcdef0123456789abcdef
```

Сессия хранится в `~/.local/share/tribune-native` (права 0700).

## Запуск

```sh
cargo run                          # вход (по умолчанию QR-код) и твои чаты
cargo run -- --mock                # тестовые чаты, без аккаунта
cargo run -- --mock --screenshot out/mock.png   # отрисовать один раз без окна, дисплей не нужен
cargo run -- --loom examples/loom_showcase.loom # запустить Loom-документ
```

Другие флаги: `--density compact|normal|comfortable`, `--chats N` (добавить N сгенерированных чатов в тестовом режиме), `--size WxH`, `--auth-preview qr|phone`, `--prelude <prelude.loom>`.

## Тесты

```sh
cargo test --workspace
```

Для проверки корпуса нужен чекаут [telegram-macos](https://github.com/tribune-project/telegram-macos): укажи путь в `LOOM_CORPUS` или положи его в `../upstream/telegram-macos`.

```sh
cargo run -p loom-syntax --bin loom-check -- <telegram-macos>       # parsed 702/702 files
cargo run -p loom-compiler --bin loom-compile -- <telegram-macos>   # compiled 700/702 files
```

## Устройство воркспейса

| Путь | Что там |
|---|---|
| `src/` | приложение: слой TDLib (`tg.rs`), хост Loom (`loom_host.rs`), оболочка |
| `ui/` | слой отрисовки на Slint и виды оболочки |
| `crates/loom-*` | движок Loom (см. [Движок Loom](loom.md)) |
| `examples/` | Loom-документы, чтобы попробовать движок |
