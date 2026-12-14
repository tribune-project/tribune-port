---
title: The Loom engine in Rust
description: How Tribune reimplements Loom, Dictator's UI language, in Rust: crates, pipeline, how the port is checked against Dictator's documents and tests.
---

# The Loom engine in Rust

Loom is the UI language of Dictator's Telegram for macOS fork. A Loom document declares state, functions, event handlers and a view tree; host libraries (`ui`, `settings`, `communityList`, …) give it data and actions. In Dictator, 702 documents cover the client's screens, add-ons, widgets and tests, and the agent reads and edits them.

Tribune reimplements the engine in Rust so the same documents run on Linux and Windows. The Swift sources in [telegram-macos](https://github.com/tribune-project/telegram-macos) (`packages/Loom`) are the specification.

## Pipeline

```
.loom text ──▶ loom-syntax ──▶ AST ──▶ loom-compiler ──▶ Document (IR) ──▶ loom-runtime ──▶ element tree with frames ──▶ renderer
                lexer, parser          codegen, types,       nodes, props,        state, handlers,                         paint list,
                                       modules, inlining     expressions          async, timers, layout                    window, input
```

| Crate | Ported from (`packages/Loom/Sources/`) | What it does |
|---|---|---|
| `loom-syntax` | `LoomCompiler/Syntax.swift`, `Parser.swift`, `Types.swift` | lexer, parser, AST with source locations; Swift's error messages and positions |
| `loom-core` | `LoomCore/Value.swift`, `Record.swift`, `Expr.swift`, `Document.swift`, `Binary.swift`, standard library files | values and records, the 75 builtins, the Document IR, the expression VM with Swift's budgets, the `.loomb` codec |
| `loom-style` | `LoomCore/Style.swift`, `Motion.swift` | colors, fonts, insets, alignment, style properties, motion curves |
| `loom-compiler` | `LoomCompiler/Codegen.swift` and helpers | AST to Document: views, components, slots, modifiers, actions, async actions, modules, type checks |
| `loom-runtime` | `LoomCore/Runtime.swift`, `Layout.swift`, `LazyGrid.swift`, `Library.swift`, async and timer files | element tree, reactive updates, keyed lists, async actions, timers, the layout engine |

Each crate has a `PORTING.md`: what maps to what, every intentional deviation, what is deferred.

## How the port is checked

- **The corpus.** `loom-check` parses and `loom-compile` compiles every `.loom` file in a telegram-macos checkout. Today: 702 of 702 parse, 700 of 702 compile; the two left are 3D game demos.
- **Swift's tests, ported.** Tests from `packages/Loom/Tests` are ported with every assertion. A test that needs a part not ported yet stays in the code, marked `#[ignore]` with the reason.
- **Layout parity.** The layout engine reproduces the 64-bit digest of Swift's stack-shrink test exactly.
- **Text previews.** With `TRIBUNE_LOOM_TREE=1` the app prints the laid-out element tree (kind, frame, text). This is how people and models without vision check a screen.

## Not ported yet

- 3D scenes, games, custom shaders and the SVG compiler.
- Swift's speculative performance tiers (`FastTree`, kernels): semantics are covered by the VM; the tiers come back where profiling asks for them.
- The data modules of `LoomTelegram` (epic E9): without them Dictator's own screens run but show no data.

## Running a document

```sh
# compile and render a Loom document off screen to a PNG
cargo run -- --loom examples/loom_showcase.loom --screenshot out/showcase.png

# a Dictator screen with the Telegram prelude, printing the element tree
TRIBUNE_LOOM_TREE=1 cargo run -- --loom <telegram-macos>/packages/SettingsUI/Sources/SettingsUI/Loom/settings.general.loom \
  --prelude <telegram-macos>/packages/LoomTelegram/Sources/LoomTelegram/Resources/prelude.loom --screenshot out/general.png
```
