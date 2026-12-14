---
title: Движок Loom на Rust
description: Как Tribune переписывает Loom, язык интерфейса Dictator, на Rust: крейты, конвейер, проверка переноса по документам и тестам Dictator.
---

# Движок Loom на Rust

Loom — язык интерфейса форка Telegram для macOS, на котором работает Dictator. Loom-документ описывает состояние, функции, обработчики событий и дерево видов. Данные и действия ему дают библиотеки хоста (`ui`, `settings`, `communityList`, …). В Dictator 702 таких документа: экраны клиента, add-ons, виджеты и тесты. Агент их читает и правит.

Tribune переписывает движок на Rust, чтобы те же документы работали в Linux и Windows. Спецификация — исходники на Swift в [telegram-macos](https://github.com/tribune-project/telegram-macos) (`packages/Loom`).

## Конвейер

```
текст .loom ──▶ loom-syntax ──▶ AST ──▶ loom-compiler ──▶ Document (IR) ──▶ loom-runtime ──▶ дерево элементов с рамками ──▶ отрисовка
                лексер, парсер         кодоген, типы,        узлы, свойства,      состояние, обработчики,                  список примитивов,
                                       модули, инлайнинг     выражения            async, таймеры, раскладка                окно, ввод
```

| Крейт | Откуда перенесён (`packages/Loom/Sources/`) | Что делает |
|---|---|---|
| `loom-syntax` | `LoomCompiler/Syntax.swift`, `Parser.swift`, `Types.swift` | лексер, парсер, AST с позициями в исходнике; сообщения об ошибках и позиции как в Swift |
| `loom-core` | `LoomCore/Value.swift`, `Record.swift`, `Expr.swift`, `Document.swift`, `Binary.swift`, файлы стандартной библиотеки | значения и записи, 75 встроенных функций, IR документа, VM выражений с лимитами как в Swift, кодек `.loomb` |
| `loom-style` | `LoomCore/Style.swift`, `Motion.swift` | цвета, шрифты, отступы, выравнивание, свойства стиля, кривые анимаций |
| `loom-compiler` | `LoomCompiler/Codegen.swift` и вспомогательные файлы | AST в Document: виды, компоненты, слоты, модификаторы, действия, асинхронные действия, модули, проверка типов |
| `loom-runtime` | `LoomCore/Runtime.swift`, `Layout.swift`, `LazyGrid.swift`, `Library.swift`, файлы async и таймеров | дерево элементов, реактивные обновления, списки с ключами, асинхронные действия, таймеры, движок раскладки |

В каждом крейте есть `PORTING.md`: что чему соответствует, все намеренные отклонения, что отложено.

## Как проверяется перенос

- **Корпус.** `loom-check` разбирает, а `loom-compile` компилирует каждый `.loom`-файл в чекауте telegram-macos. Сейчас разбираются 702 из 702, компилируются 700 из 702; оставшиеся два — демо 3D-игр.
- **Перенесённые тесты Swift.** Тесты из `packages/Loom/Tests` переносятся со всеми проверками. Если тесту нужна ещё не перенесённая часть, он остаётся в коде с пометкой `#[ignore]` и причиной.
- **Паритет раскладки.** Движок раскладки точно воспроизводит 64-битную контрольную сумму из Swift-теста на сжатие стеков.
- **Текстовые предпросмотры.** С `TRIBUNE_LOOM_TREE=1` приложение печатает размеченное дерево элементов: вид, рамку, текст. Так экран проверяют люди и модели без зрения.

## Что ещё не перенесено

- 3D-сцены, игры, пользовательские шейдеры и компилятор SVG.
- Спекулятивные ускорители Swift (`FastTree`, kernels): семантику покрывает VM, ускорители вернутся там, где этого потребует профилирование.
- Модули данных `LoomTelegram` (эпик E9): без них собственные экраны Dictator запускаются, но остаются без данных.

## Запуск документа

```sh
# скомпилировать Loom-документ и отрисовать без окна в PNG
cargo run -- --loom examples/loom_showcase.loom --screenshot out/showcase.png

# экран Dictator с прелюдией Telegram и печатью дерева элементов
TRIBUNE_LOOM_TREE=1 cargo run -- --loom <telegram-macos>/packages/SettingsUI/Sources/SettingsUI/Loom/settings.general.loom \
  --prelude <telegram-macos>/packages/LoomTelegram/Sources/LoomTelegram/Resources/prelude.loom --screenshot out/general.png
```
