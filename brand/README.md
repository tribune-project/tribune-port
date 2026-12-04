# Tribune brand / Бренд Tribune

<p align="center"><picture><source media="(prefers-color-scheme: dark)" srcset="tribune-wordmark-reversed.svg"><img src="tribune-wordmark.svg" alt="Tribune" width="420"></picture></p>

**English** · [Русский](#русский)

## English

### The idea

The wordmark is lowercase *tribune*, built from one 22-unit stroke and one 48-unit bowl radius. The dot of the **i** is a gold square raised above the other letters: one voice standing up, as a tribune of the people stood up against a dictator. It is the only colour in the mark and its one ownable detail.

### Files

| Use | File |
|---|---|
| Wordmark on light backgrounds (main logo) | [`tribune-wordmark.svg`](tribune-wordmark.svg) |
| Wordmark on dark backgrounds | [`tribune-wordmark-reversed.svg`](tribune-wordmark-reversed.svg) |
| Icon + wordmark, horizontal | [`tribune-lockup-horizontal.svg`](tribune-lockup-horizontal.svg), [`-reversed`](tribune-lockup-horizontal-reversed.svg) |
| Icon + wordmark, stacked | [`tribune-lockup-stacked.svg`](tribune-lockup-stacked.svg) |
| Symbol (t + gold square) | [`tribune-symbol.svg`](tribune-symbol.svg), [`-reversed`](tribune-symbol-reversed.svg) |
| Symbol below 32 px (heavier cut) | [`tribune-symbol-small.svg`](tribune-symbol-small.svg) |
| App icon, avatar | [`tribune-icon.svg`](tribune-icon.svg) |
| One colour | [`variants/`](variants) (black, white, ink) |
| Favicons, web app icons | [`web/`](web), with [`head-snippet.html`](web/head-snippet.html) |
| Social preview 1280×640 | [`social-preview.png`](social-preview.png) |
| Product scene for README and posts | [`hero.png`](hero.png), source [`source/scene.html`](source/scene.html) |

All masters are filled outlines: no strokes, no live text, no fonts needed. To change the geometry, edit [`source/build.py`](source/build.py) and run `python3 brand/source/build.py`. The social preview and the README scene are HTML ([`source/scene.html`](source/scene.html), Inter Tight and JetBrains Mono) screenshotted at 2× in Chromium; the PNGs are the deliverables.

### Colours

| Name | HEX | RGB | CMYK (approx.) | Use |
|---|---|---|---|---|
| Ink | `#161617` | 22 22 23 | 4 4 0 91 | letters on light backgrounds |
| Paper | `#EDEDEC` | 237 237 236 | 0 0 0 7 | letters on dark backgrounds |
| Gold | `#E3A535` | 227 165 53 | 0 27 77 11 | the i-dot only, and one accent per surface |
| Graphite | `#262628` → `#121213` | 38 38 40 → 18 18 19 | 5 5 0 84 → 5 5 0 93 | icon tile (a tone shift inside one grey), dark surfaces |

Contrast: Ink on white 18.1:1, Paper on Graphite 15.4:1, Gold on Graphite 8.4:1. **Gold on white is 2.2:1: never use gold for text on light backgrounds.** It is fine as the decorative square.

### Surfaces

Neutrals stay grey, with no blue or warm tint: `#0F0F10` page, `#141415` surface, `#1C1C1E` raised, hairlines white at 8%. Text has three roles: `#EDEDEC`, `#A1A1A6`, `#6E6E73`. Colour lives in one moment per image (the pending approval), and every colour there means something: gold waits for you, green `#4FB37E` was allowed, red `#D2675F` is never allowed.

### Rules

- **Clear space:** keep free space around the logo at least the size of the gold square on every side.
- **Minimum size:** wordmark 80 px wide on screen (20 mm in print). Below that, use the symbol or icon. Use `tribune-symbol-small.svg` below 32 px.
- **Backgrounds:** Ink wordmark on white or Paper; reversed wordmark on Graphite or any dark neutral. The square stays gold on both.
- **One colour:** letters and square in the same colour (files in `variants/`). Use the symbol, not the icon tile: the tile becomes a solid block in one colour.

**Don't:** recolour the letters gold or any other colour; move, rotate or round the square; stretch or skew the logo; add shadows, outlines, gradients or glows; retype the name in a font; place the logo next to Telegram's paper plane or in Telegram's blue; use the old cube or helmet sketches.

### Not affiliated

Tribune is a community project and is not affiliated with Telegram. Never combine the Tribune mark with Telegram's name or logo in a way that suggests otherwise.

---

## Русский

### Идея

Словесный знак — *tribune* строчными буквами, построенными из одного штриха толщиной 22 единицы и одного радиуса чаши 48 единиц. Точка над **i** — золотой квадрат, поднятый над остальными буквами: один голос, который встал, как народный трибун встал против диктатора. Это единственный цвет в знаке и его единственная фирменная деталь.

### Файлы

| Где использовать | Файл |
|---|---|
| Словесный знак на светлом фоне (основной логотип) | [`tribune-wordmark.svg`](tribune-wordmark.svg) |
| Словесный знак на тёмном фоне | [`tribune-wordmark-reversed.svg`](tribune-wordmark-reversed.svg) |
| Иконка + надпись, горизонтально | [`tribune-lockup-horizontal.svg`](tribune-lockup-horizontal.svg), [`-reversed`](tribune-lockup-horizontal-reversed.svg) |
| Иконка + надпись, вертикально | [`tribune-lockup-stacked.svg`](tribune-lockup-stacked.svg) |
| Символ (t + золотой квадрат) | [`tribune-symbol.svg`](tribune-symbol.svg), [`-reversed`](tribune-symbol-reversed.svg) |
| Символ меньше 32 px (утяжелённая версия) | [`tribune-symbol-small.svg`](tribune-symbol-small.svg) |
| Иконка приложения, аватар | [`tribune-icon.svg`](tribune-icon.svg) |
| Один цвет | [`variants/`](variants) (чёрный, белый, Ink) |
| Favicon и веб-иконки | [`web/`](web), с [`head-snippet.html`](web/head-snippet.html) |
| Обложка для соцсетей 1280×640 | [`social-preview.png`](social-preview.png) |
| Сцена продукта для README и постов | [`hero.png`](hero.png), исходник [`source/scene.html`](source/scene.html) |

Все мастер-файлы — залитые контуры: без обводок, без живого текста, шрифты не нужны. Чтобы изменить геометрию, правьте [`source/build.py`](source/build.py) и запускайте `python3 brand/source/build.py`. Обложка и сцена для README — это HTML ([`source/scene.html`](source/scene.html), шрифты Inter Tight и JetBrains Mono), снятый в Chromium в 2×; результат — PNG.

### Цвета

| Название | HEX | RGB | CMYK (прибл.) | Где |
|---|---|---|---|---|
| Ink | `#161617` | 22 22 23 | 4 4 0 91 | буквы на светлом фоне |
| Paper | `#EDEDEC` | 237 237 236 | 0 0 0 7 | буквы на тёмном фоне |
| Gold | `#E3A535` | 227 165 53 | 0 27 77 11 | только точка над i и один акцент на поверхность |
| Graphite | `#262628` → `#121213` | 38 38 40 → 18 18 19 | 5 5 0 84 → 5 5 0 93 | плитка иконки (переход тона внутри одного серого), тёмные поверхности |

Контраст: Ink на белом 18,1:1, Paper на графите 15,4:1, Gold на графите 8,4:1. **Gold на белом — 2,2:1: никогда не используйте золотой для текста на светлом фоне.** Как декоративный квадрат он подходит.

### Поверхности

Нейтральные цвета остаются серыми, без синего или тёплого оттенка: страница `#0F0F10`, поверхность `#141415`, приподнятый слой `#1C1C1E`, волосяные линии — белый на 8%. У текста три роли: `#EDEDEC`, `#A1A1A6`, `#6E6E73`. Цвет живёт в одном моменте на картинку (запрос на подтверждение), и каждый цвет там что-то значит: золото ждёт вас, зелёный `#4FB37E` — разрешено, красный `#D2675F` — запрещено всегда.

### Правила

- **Охранное поле:** вокруг логотипа со всех сторон оставляйте свободное место не меньше размера золотого квадрата.
- **Минимальный размер:** словесный знак — 80 px в ширину на экране (20 мм в печати). Меньше — используйте символ или иконку. Меньше 32 px — `tribune-symbol-small.svg`.
- **Фоны:** знак цвета Ink — на белом или Paper; инверсный — на графите или любом тёмном нейтральном. Квадрат остаётся золотым на обоих.
- **Один цвет:** буквы и квадрат одного цвета (файлы в `variants/`). Берите символ, а не плитку иконки: в одном цвете плитка превращается в сплошной квадрат.

**Нельзя:** перекрашивать буквы в золотой или любой другой цвет; двигать, поворачивать или скруглять квадрат; растягивать и наклонять логотип; добавлять тени, обводки, градиенты и свечение; набирать имя шрифтом; ставить логотип рядом с бумажным самолётиком Telegram или в голубом цвете Telegram; использовать старые эскизы с кубом или шлемом.

### Не связан с Telegram

Tribune — проект сообщества и не связан с Telegram. Не сочетайте знак Tribune с именем или логотипом Telegram так, будто это не так.
