# Tribune brand / Бренд Tribune

<p align="center"><img src="tribune-wordmark.svg" alt="Tribune" width="420"></p>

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
| Presentation | [`presentation/`](presentation) |

All masters are filled outlines: no strokes, no live text, no fonts needed. To change the geometry, edit [`source/build.py`](source/build.py) and run `python3 brand/source/build.py`. The social preview is the only file with live text (Inter Tight); its PNG is the deliverable.

### Colours

| Name | HEX | RGB | CMYK (approx.) | Use |
|---|---|---|---|---|
| Ink | `#14152B` | 20 21 43 | 53 51 0 83 | letters on light backgrounds |
| Paper | `#F6F3EC` | 246 243 236 | 0 1 4 4 | letters on dark backgrounds |
| Gold | `#D49B2C` | 212 155 44 | 0 27 79 17 | the i-dot only, and accents |
| Navy | `#0E1020` | 14 16 32 | 56 50 0 87 | icon tile, dark backgrounds |

Contrast: Ink on white 17.9:1, Paper on Navy 17.0:1, Gold on Navy 7.7:1. **Gold on white is 2.5:1: never use gold for text on light backgrounds.** It is fine as the decorative square.

### Rules

- **Clear space:** keep free space around the logo at least the size of the gold square on every side.
- **Minimum size:** wordmark 80 px wide on screen (20 mm in print). Below that, use the symbol or icon. Use `tribune-symbol-small.svg` below 32 px.
- **Backgrounds:** Ink wordmark on white or Paper; reversed wordmark on Navy or any dark colour. The square stays gold on both.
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
| Презентация | [`presentation/`](presentation) |

Все мастер-файлы — залитые контуры: без обводок, без живого текста, шрифты не нужны. Чтобы изменить геометрию, правьте [`source/build.py`](source/build.py) и запускайте `python3 brand/source/build.py`. Единственный файл с живым текстом (Inter Tight) — обложка для соцсетей; результат — её PNG.

### Цвета

| Название | HEX | RGB | CMYK (прибл.) | Где |
|---|---|---|---|---|
| Ink | `#14152B` | 20 21 43 | 53 51 0 83 | буквы на светлом фоне |
| Paper | `#F6F3EC` | 246 243 236 | 0 1 4 4 | буквы на тёмном фоне |
| Gold | `#D49B2C` | 212 155 44 | 0 27 79 17 | только точка над i и акценты |
| Navy | `#0E1020` | 14 16 32 | 56 50 0 87 | плитка иконки, тёмные фоны |

Контраст: Ink на белом 17,9:1, Paper на Navy 17,0:1, Gold на Navy 7,7:1. **Gold на белом — 2,5:1: никогда не используйте золотой для текста на светлом фоне.** Как декоративный квадрат он подходит.

### Правила

- **Охранное поле:** вокруг логотипа со всех сторон оставляйте свободное место не меньше размера золотого квадрата.
- **Минимальный размер:** словесный знак — 80 px в ширину на экране (20 мм в печати). Меньше — используйте символ или иконку. Меньше 32 px — `tribune-symbol-small.svg`.
- **Фоны:** знак цвета Ink — на белом или Paper; инверсный — на Navy или любом тёмном. Квадрат остаётся золотым на обоих.
- **Один цвет:** буквы и квадрат одного цвета (файлы в `variants/`). Берите символ, а не плитку иконки: в одном цвете плитка превращается в сплошной квадрат.

**Нельзя:** перекрашивать буквы в золотой или любой другой цвет; двигать, поворачивать или скруглять квадрат; растягивать и наклонять логотип; добавлять тени, обводки, градиенты и свечение; набирать имя шрифтом; ставить логотип рядом с бумажным самолётиком Telegram или в голубом цвете Telegram; использовать старые эскизы с кубом или шлемом.

### Не связан с Telegram

Tribune — проект сообщества и не связан с Telegram. Не сочетайте знак Tribune с именем или логотипом Telegram так, будто это не так.
