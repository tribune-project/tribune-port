#!/usr/bin/env python3
"""Builds the Tribune wordmark, symbol, lockups, icon and social preview as filled SVG geometry."""
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)

INK = "#14152B"
PAPER = "#F6F3EC"
GOLD = "#D49B2C"
NAVY = "#0E1020"

WEIGHT = 22
HALF = WEIGHT / 2
BASELINE, XHEIGHT, ASCENDER = 176, 80, 40
BOWL = 48


def num(value):
    text = f"{value:.2f}".rstrip("0").rstrip(".")
    return "0" if text == "-0" else text


def bar(x1, y1, x2, y2, half=HALF):
    if x1 == x2:
        top, bottom = min(y1, y2), max(y1, y2)
        return f'<rect x="{num(x1 - half)}" y="{num(top - half)}" width="{num(2 * half)}" height="{num(bottom - top + 2 * half)}" rx="{num(half)}"/>'
    left, right = min(x1, x2), max(x1, x2)
    return f'<rect x="{num(left - half)}" y="{num(y1 - half)}" width="{num(right - left + 2 * half)}" height="{num(2 * half)}" rx="{num(half)}"/>'


def point(cx, cy, radius, degrees):
    angle = math.radians(degrees)
    return cx + radius * math.cos(angle), cy + radius * math.sin(angle)


def arc(cx, cy, radius, start, end, half=HALF, caps=True):
    outer, inner = radius + half, radius - half
    sweep = 1 if end > start else 0
    large = 1 if abs(end - start) > 180 else 0
    ox0, oy0 = point(cx, cy, outer, start)
    ox1, oy1 = point(cx, cy, outer, end)
    ix1, iy1 = point(cx, cy, inner, end)
    ix0, iy0 = point(cx, cy, inner, start)
    shape = (f'<path d="M{num(ox0)} {num(oy0)} A{num(outer)} {num(outer)} 0 {large} {sweep} {num(ox1)} {num(oy1)} '
             f'L{num(ix1)} {num(iy1)} A{num(inner)} {num(inner)} 0 {large} {1 - sweep} {num(ix0)} {num(iy0)} Z"/>')
    if caps:
        for degrees in (start, end):
            x, y = point(cx, cy, radius, degrees)
            shape += f'<circle cx="{num(x)}" cy="{num(y)}" r="{num(half)}"/>'
    return shape


def ring(cx, cy, radius, half=HALF):
    outer, inner = radius + half, radius - half
    return (f'<path fill-rule="evenodd" d="M{num(cx - outer)} {num(cy)} A{num(outer)} {num(outer)} 0 1 1 {num(cx + outer)} {num(cy)} '
            f'A{num(outer)} {num(outer)} 0 1 1 {num(cx - outer)} {num(cy)} Z M{num(cx - inner)} {num(cy)} '
            f'A{num(inner)} {num(inner)} 0 1 0 {num(cx + inner)} {num(cy)} A{num(inner)} {num(inner)} 0 1 0 {num(cx - inner)} {num(cy)} Z"/>')


MID = BASELINE - BOWL
DOT = 26
DOT_TOP = 14

GLYPHS = {
    "t": (lambda x: bar(x + 22, 52, x + 22, 150) + arc(x + 48, 150, 26, 180, 90) + bar(x, 88, x + 48, 88), 0, 48),
    "r": (lambda x: bar(x, XHEIGHT, x, BASELINE) + arc(x + BOWL, MID, BOWL, 180, 270), 0, 48),
    "i": (lambda x: bar(x, XHEIGHT, x, BASELINE), 0, 0),
    "b": (lambda x: bar(x, ASCENDER, x, BASELINE) + ring(x + BOWL, MID, BOWL), 0, 96),
    "u": (lambda x: bar(x, XHEIGHT, x, MID) + arc(x + BOWL, MID, BOWL, 180, 0, caps=False) + bar(x + 96, XHEIGHT, x + 96, BASELINE), 0, 96),
    "n": (lambda x: bar(x, XHEIGHT, x, BASELINE) + arc(x + BOWL, MID, BOWL, 180, 360, caps=False) + bar(x + 96, MID, x + 96, BASELINE), 0, 96),
    "e": (lambda x: bar(x, MID, x + 96, MID) + arc(x + BOWL, MID, BOWL, 0, -315), 0, 96),
}
GAPS = {"tr": 24, "ri": 24, "ib": 32, "bu": 28, "un": 32, "ne": 28}


def wordmark_parts():
    ink, x, previous = [], HALF, None
    dot_x = None
    for letter in "tribune":
        draw, left, right = GLYPHS[letter]
        if previous:
            x += GAPS[previous + letter]
        origin = x - left + HALF
        ink.append(draw(origin))
        if letter == "i":
            dot_x = origin
        x = origin + right + HALF
        previous = letter
    width = x + HALF
    dot = f'<rect x="{num(dot_x - DOT / 2)}" y="{DOT_TOP}" width="{DOT}" height="{DOT}"/>'
    return "".join(ink), dot, width


def document(width, height, body, title):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {num(width)} {num(height)}" width="{num(width)}" '
            f'height="{num(height)}" role="img" aria-labelledby="title"><title id="title">{title}</title>{body}</svg>\n')


def write(name, content):
    path = os.path.join(OUT, name)
    with open(path, "w") as target:
        target.write(content)
    return path


INK_PATHS, DOT_RECT, WORD_WIDTH = wordmark_parts()
WORD_TOP, WORD_BOTTOM = DOT_TOP, BASELINE + HALF
WORD_HEIGHT = WORD_BOTTOM - WORD_TOP


def wordmark(ink, dot, x=0.0, y=0.0, scale=1.0):
    return (f'<g transform="translate({num(x)} {num(y)}) scale({num(scale)}) translate(0 {num(-WORD_TOP)})">'
            f'<g fill="{ink}">{INK_PATHS}</g><g fill="{dot}">{DOT_RECT}</g></g>')


def symbol(ink, dot, weight=30):
    half = weight / 2
    return (f'<g transform="translate(0 -4)"><g fill="{ink}">{bar(104, 72, 104, 168, half)}{arc(144, 168, 40, 180, 90, half)}'
            f'{bar(64, 112, 156, 112, half)}</g>'
            f'<rect fill="{dot}" x="168" y="40" width="{num(weight * 1.3)}" height="{num(weight * 1.3)}"/></g>')


def main():
    pad = 8
    width, height = WORD_WIDTH + 2 * pad, WORD_HEIGHT + 2 * pad
    word = lambda ink, dot: wordmark(ink, dot, pad, pad)
    write("tribune-wordmark.svg", document(width, height, word(INK, GOLD), "Tribune"))
    write("tribune-wordmark-reversed.svg", document(width, height, word(PAPER, GOLD), "Tribune"))
    write("tribune-symbol.svg", document(256, 256, symbol(INK, GOLD), "Tribune symbol"))
    write("tribune-symbol-reversed.svg", document(256, 256, symbol(PAPER, GOLD), "Tribune symbol"))
    write("tribune-symbol-small.svg", document(256, 256, symbol(INK, GOLD, weight=38), "Tribune symbol, small sizes"))
    write("tribune-icon.svg", document(256, 256, f'<rect width="256" height="256" rx="56" fill="{NAVY}"/>' + symbol(PAPER, GOLD, weight=34), "Tribune icon"))

    write("web/maskable.svg", document(256, 256, f'<rect width="256" height="256" fill="{NAVY}"/>'
          f'<g transform="translate(25.6 25.6) scale(0.8)">{symbol(PAPER, GOLD, weight=34)}</g>', "Tribune icon, maskable"))

    scale = 120 / WORD_HEIGHT
    lockup_width = 256 + 32 + WORD_WIDTH * scale
    icon = f'<rect width="256" height="256" rx="56" fill="{NAVY}"/>' + symbol(PAPER, GOLD, weight=34)
    write("tribune-lockup-horizontal.svg", document(lockup_width, 256, icon + wordmark(INK, GOLD, 288, 68, scale), "Tribune"))
    write("tribune-lockup-horizontal-reversed.svg", document(lockup_width, 256, icon + wordmark(PAPER, GOLD, 288, 68, scale), "Tribune"))
    stacked_scale = 96 / WORD_HEIGHT
    stacked_width = max(256, WORD_WIDTH * stacked_scale)
    write("tribune-lockup-stacked.svg", document(stacked_width, 256 + 40 + 96,
          f'<g transform="translate({num((stacked_width - 256) / 2)} 0)">{icon}</g>' + wordmark(INK, GOLD, (stacked_width - WORD_WIDTH * stacked_scale) / 2, 296, stacked_scale), "Tribune"))

    social_scale = 150 / WORD_HEIGHT
    social_x = (1280 - (WORD_WIDTH * social_scale)) / 2
    grid = "".join(f'<rect x="{x}" y="0" width="1" height="640" fill="{PAPER}" opacity="0.04"/>' for x in range(0, 1281, 64))
    grid += "".join(f'<rect x="0" y="{y}" width="1280" height="1" fill="{PAPER}" opacity="0.04"/>' for y in range(0, 641, 64))
    write("social-preview.svg", document(1280, 640, f'<rect width="1280" height="640" fill="{NAVY}"/>{grid}'
          + wordmark(PAPER, GOLD, social_x, 170, social_scale)
          + f'<g font-family="Inter Tight, Inter, DejaVu Sans, sans-serif" text-anchor="middle">'
          f'<text x="640" y="430" font-size="40" font-weight="600" fill="{GOLD}">Open-source AI agent for Telegram on Linux &amp; Windows</text>'
          f'<text x="640" y="486" font-size="24" fill="{PAPER}" opacity="0.6">Self-hosted · isolated VM · community port of Dictator · not affiliated with Telegram</text></g>',
          "Tribune: open-source AI agent for Telegram on Linux and Windows"))
    print(f"wordmark {num(WORD_WIDTH)}×{num(WORD_HEIGHT)}")


if __name__ == "__main__":
    main()
