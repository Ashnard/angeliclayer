"""The English title logo: letters drawn for this project after the Japanese one.

Kept from the original: tall narrow letters with heavy stems and sharp serifs, red with a pink edge lit from the upper
left, a dark grey line and a white line around them, and 機動天使 in black on the gold crown (here MOBILE ANGEL).
The first and last letters end in sweeps under the two wings, for the long last stroke of レイヤー.

A letter is (advance, shapes); a shape is (1 paint / 0 cut, "poly", points) or (1/0, "oval", box), in pixels from the
letter's top left corner. `tools/gfx_title.py` places the result in the title picture.
"""
from __future__ import annotations

from PIL import Image, ImageDraw

RED, RED_MID, PINK, GREY, BLACK, WHITE = 247, 248, 249, 253, 254, 255
GOLD = range(241, 247)  # dark to light
SCALE = 8
HEIGHT = 24


def box(x0, y0, x1, y1):
    return 1, "poly", ((x0, y0), (x1, y0), (x1, y1), (x0, y1))


def cut(x0, y0, x1, y1):
    return (0, *box(x0, y0, x1, y1)[1:])


def poly(*pts):
    return 1, "poly", pts


def sweep(p0, p1, p2, w0, w1):
    """A curved stroke from p0 to p2 (p1 pulls it), w0 high at the start and w1 at the end."""
    top, low = [], []
    for i in range(17):
        t = i / 16
        x, y = (sum(k * p[a] for k, p in zip(((1 - t) ** 2, 2 * t * (1 - t), t * t), (p0, p1, p2))) for a in (0, 1))
        w = w0 + (w1 - w0) * t
        top.append((x, y - w / 2))
        low.append((x, y + w / 2))
    return 1, "poly", (*top, *reversed(low))


A_BODY = (poly((5.4, 0), (7.4, 0), (3.2, 24), (1.4, 24)), poly((4.8, 0), (8.2, 0), (13, 24), (8.4, 24)),
          box(3.5, 14.5, 10, 16.5), box(7, 22, 14, 24))
R_BODY = (box(1, 0, 5, 24), (1, "oval", (1, 0, 11.5, 13)), box(0, 0, 6, 2), cut(5, 2, 6.2, 11),
          (0, "oval", (3.6, 2, 7.8, 11)), box(1, 0, 5, 24), box(0, 22, 6, 24))
LETTERS = {
    "A": (13, (*A_BODY, box(0, 22, 4.6, 24))),
    "C": (11, ((1, "oval", (0, 0, 13, 24)), (0, "oval", (4.2, 2, 13, 22)), cut(10, 0, 14, 24), box(8.5, 1, 10, 7),
               poly((6.5, 22), (10, 18), (10, 20.5), (7, 24)))),
    "E": (9, (box(1, 0, 5, 24), poly((0, 0), (8.4, 0), (8.4, 6), (6.6, 2), (0, 2)), box(5, 11, 7.4, 13),
              poly((8, 8.5), (8, 15.5), (6, 12)), poly((0, 22), (7, 22), (9, 17), (9, 24), (0, 24)))),
    "G": (12, ((1, "oval", (0, 0, 13, 24)), (0, "oval", (4.2, 2, 13, 22)), cut(10, 0, 14, 24), box(8.5, 1, 10, 7),
               box(7, 13, 11, 23), box(5.6, 13, 12, 15))),
    "I": (6, (box(1, 0, 5, 24), box(0, 0, 6, 2), box(0, 22, 6, 24))),
    "L": (9, (box(1, 0, 5, 24), box(0, 0, 6, 2), poly((0, 22), (6.6, 22), (9, 16), (9, 24), (0, 24)))),
    "N": (12, (box(1, 0, 3, 24), box(9.4, 0, 11.4, 24), poly((0, 0), (4.4, 0), (11.4, 18), (11.4, 24), (9.6, 24), (1, 3)),
               box(0, 22, 4.6, 24), box(7.8, 0, 12.4, 2))),
    "R": (12, (*R_BODY, poly((5, 11.5), (8, 11.5), (13, 24), (8.6, 24)))),
    "Y": (12, (poly((0.6, 0), (5, 0), (8, 10), (8, 14), (4, 14)), poly((9.6, 0), (11.4, 0), (8, 13), (6.4, 13)),
               box(4, 11, 8, 24), box(0, 0, 6, 2), box(8, 0, 13, 2), box(2.4, 22, 9.6, 24))),
}
# the first and last letter of the logo
SWASH = {
    "A": (13, (*A_BODY, sweep((3.4, 20), (-3, 31), (-25, 23), 4, 0.9))),
    "R": (12, (*R_BODY, poly((5, 11.5), (8.4, 11.5), (13, 21), (13, 24.5), (9.4, 22)),
               sweep((11, 21), (16, 31), (37, 23), 4, 0.9))),
}
KERN = {"AY": -2}
GAP, SPACE = 1, 3

TINY = {  # 6 px high, for the crown
    "A": ".#.|#.#|#.#|###|#.#|#.#", "B": "##.|#.#|##.|#.#|#.#|##.", "E": "###|#..|##.|#..|#..|###",
    "G": ".##|#..|#..|#.#|#.#|.##", "I": "#|#|#|#|#|#", "L": "#..|#..|#..|#..|#..|###",
    "M": "#...#|##.##|#.#.#|#...#|#...#|#...#", "N": "#..#|##.#|##.#|#.##|#.##|#..#", "O": ".#.|#.#|#.#|#.#|#.#|.#.",
    "V": "#.#|#.#|#.#|#.#|#.#|.#.",
    # with accent: 8 rows, two of them above the other letters
    "Á": "..#|.#.|...|.#.|#.#|###|#.#|#.#", "Ó": "..#|.#.|...|.#.|#.#|#.#|#.#|.#.",
}


def coverage(text: str) -> tuple[dict[tuple[int, int], float], int]:
    """Ink per pixel (0..1) with the text's top left at (0, 0), and the text's width without its sweeps."""
    placed, x = [], 0
    for i, ch in enumerate(text):
        if ch == " ":
            x += SPACE
            continue
        end = i in (0, len(text) - 1)
        advance, shapes = SWASH[ch] if end and ch in SWASH else LETTERS[ch]
        x += KERN.get(text[i - 1:i + 1], 0) if i else 0
        placed.append((x, shapes))
        x += advance + GAP
    margin, w, h = 40, x + 80, HEIGHT + 16
    total: dict[tuple[int, int], float] = {}
    for left, shapes in placed:  # one letter at a time, so that a cut never reaches its neighbour
        im = Image.new("L", (w * SCALE, h * SCALE))
        d = ImageDraw.Draw(im)
        for value, kind, pts in shapes:
            if kind == "poly":
                d.polygon([((px + left + margin) * SCALE, (py + 4) * SCALE) for px, py in pts], fill=255 * value)
            else:
                x0, y0, x1, y1 = pts
                d.ellipse(((x0 + left + margin) * SCALE, (y0 + 4) * SCALE, (x1 + left + margin) * SCALE - 1,
                           (y1 + 4) * SCALE - 1), fill=255 * value)
        small = im.resize((w, h), Image.BOX)
        for i, v in enumerate(small.tobytes()):
            if v:
                p = i % w - margin, i // w - 4
                total[p] = max(total.get(p, 0), v / 255)
    return total, x - GAP


def draw_title(img: list[list[int]], text: str, center_x: int, top_y: int) -> None:
    cover, width = coverage(text)
    left = center_x - width // 2
    ink = {(x + left, y + top_y): v for (x, y), v in cover.items() if v >= 0.45}

    def around(points):
        return {(x + dx, y + dy) for x, y in points for dx in (-1, 0, 1) for dy in (-1, 0, 1)}

    line = around(ink)
    colours = dict.fromkeys(around(line), WHITE) | dict.fromkeys(line, GREY)
    for (x, y), v in ink.items():
        if (x - 1, y) not in ink or (x, y - 1) not in ink:
            colours[x, y] = PINK
        else:
            colours[x, y] = RED_MID if v < 0.8 else RED
    for (x, y), c in colours.items():
        # the white line gives way to the crown and the wings
        if 0 <= y < len(img) and 0 <= x < 240 and not (c == WHITE and img[y][x]):
            img[y][x] = c


def draw_crown(img: list[list[int]], text: str) -> None:
    """Take the kanji off the crown, carry its slanted shine down over the gap, and write the text there."""
    above = {x: img[22][x] for x in range(90, 160) if img[22][x] in GOLD}
    for y in range(23, 33):
        for x in range(100, 140):
            # nothing darker than orange, or the black text is lost
            img[y][x] = max(243, above.get(x + (y - 22) * 2 // 3, 243))
    rows = [""] * 8
    for ch in text:
        glyph = TINY[ch].split("|") if ch != " " else ["."] * 6
        glyph = ["." * len(glyph[0])] * (8 - len(glyph)) + glyph
        rows = [r + g + "." for r, g in zip(rows, glyph)]
    left = 121 - len(rows[0]) // 2
    for y, row in enumerate(rows):
        for x, c in enumerate(row):
            if c == "#":
                img[23 + y][left + x] = BLACK
