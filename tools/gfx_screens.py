"""Draw the remaining Japanese screens in English: boot logo, opening narration, link error, credits, small logos.

    python -X utf8 tools/gfx_screens.py     # sizes, and previews in work/gfx/screens

Texts, positions and the Japanese lines live in script/screens_gfx.tsv (x is a pixel or "c" for centred; y is the top of
the capitals). Text uses the game's own dialogue letters from the ROM. The company name is drawn from shapes here, and
the logos on the two event pictures and on show.acg reuse tools/logo.py. build.py calls replacements(rom).
"""
from __future__ import annotations

import csv
import struct
import sys
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import accents  # noqa: E402
import gfx_title  # noqa: E402
import lang  # noqa: E402
import logo  # noqa: E402
import nsarchive  # noqa: E402
import vwf  # noqa: E402

ROM = ROOT / "rom" / "angeliclayer.gba"
STRINGS = ROOT / "script" / "screens_gfx.tsv"
PREVIEW = ROOT / "work" / "gfx" / "screens"
CREDITS = [f"al_stf{n:02}" for n in range(1, 14)]

Canvas = list[list[int]]


def load_lines() -> dict[str, list[tuple[str, int, str]]]:
    out: dict[str, list[tuple[str, int, str]]] = {}
    with open(lang.text_file(STRINGS), encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE):
            out.setdefault(r["screen"], []).append((r["x"], int(r["y"]), r["text"]))
    return out


class Archive:
    def __init__(self, rom: bytes):
        self.blocks = {n: (data, comp, size) for _, n, comp, size, data in nsarchive.entries(rom)}
        self.rom = rom

    def __getitem__(self, name: str) -> bytes:
        data, comp, size = self.blocks[name]
        return nsarchive.decompress(self.rom[data:data + comp], size)

    def palette(self, name: str) -> list[tuple[int, int, int]]:
        raw = self[name]
        return [tuple((c >> s & 31) * 255 // 31 for s in (0, 5, 10)) for c, in struct.iter_unpack("<H", raw)]


# ---------------------------------------------------------------------------
# Tile screens

class Screen:
    """The visible 30 x 20 cells of a tile map as one picture of colour numbers."""

    def __init__(self, acg: bytes, asc: bytes, bpp: int):
        self.size, self.bpp = 8 * bpp, bpp
        self.cells = list(struct.unpack(f"<{len(asc) // 2}H", asc))
        self.px: Canvas = [[0] * 240 for _ in range(160)]
        for ty in range(20):
            for tx in range(30):
                cell = self.cells[ty * 32 + tx]
                at = (cell & 1023) * self.size
                tile = acg[at:at + self.size].ljust(self.size, b"\0")
                for i in range(64):
                    v = tile[i] if bpp == 8 else tile[i // 2] >> 4 * (i & 1) & 15
                    x = 7 - i % 8 if cell & 0x400 else i % 8
                    y = 7 - i // 8 if cell & 0x800 else i // 8
                    self.px[ty * 8 + y][tx * 8 + x] = v

    def pack(self, tiles: dict[bytes, int]) -> bytes:
        """The map for the current picture; new tiles are added to `tiles`."""
        cells = [c if i % 32 < 30 and i // 32 < 20 else 0 for i, c in enumerate(self.cells)]
        for ty in range(20):
            for tx in range(30):
                px = [self.px[ty * 8 + y][tx * 8 + x] for y in range(8) for x in range(8)]
                raw = bytes(px) if self.bpp == 8 else bytes(px[i] | px[i + 1] << 4 for i in range(0, 64, 2))
                cells[ty * 32 + tx] = self.cells[ty * 32 + tx] & 0xF000 | tiles.setdefault(raw, len(tiles))
        return struct.pack(f"<{len(cells)}H", *cells)


def bank(tiles: dict[bytes, int], size: int, name: str) -> bytes:
    raw = b"".join(tiles)
    if len(raw) > size:
        raise ValueError(f"{name}: {len(raw)} bytes of tiles, room for {size}")
    return raw.ljust(size, b"\0")


# ---------------------------------------------------------------------------
# Text in the game's dialogue letters

EXTRA = {  # characters the game font lacks, and a period on the base line: rows from the top of the capitals
    '"': "#.#|#.#|#.#", ".": "..|..|..|..|..|..|..|##|##",
",": "..|..|..|..|..|..|..|.#|.#|#.",
    "©": "..#####..|.#.....#.|#..###..#|#.#...#.#|#.#.....#|#.#...#.#|#..###..#|.#.....#.|..#####..",
}
SPACE = 4


class Font:
    def __init__(self, rom: bytes):
        self.rom = accents.add(rom, vwf.CHART, vwf.FONT_BANK) if lang.spanish() else rom
        self.chart = struct.unpack_from("<1024H", rom, vwf.CHART)

    def glyph(self, ch: str) -> tuple[set[tuple[int, int]], int]:
        """Ink with x from 0 and y from the top of the capitals, and the glyph's width."""
        if ch in EXTRA:
            rows = EXTRA[ch].split("|")
            return {(x, y) for y, r in enumerate(rows) for x, c in enumerate(r) if c == "#"}, len(rows[0])
        cell = accents.KANJI[ch] if lang.spanish() and ch in accents.KANJI else chr(ord(ch) + 0xFEE0)
        code = int.from_bytes(cell.encode("cp932"), "little")
        i = self.chart.index(code)
        at = vwf.FONT_BANK + i // 32 * 0x800 + i % 32 * 32
        ink = set()
        for y in range(16):
            for x in range(8):
                if self.rom[at + (0x400 if y > 7 else 0) + (y & 7) * 4 + x // 2] >> 4 * (x & 1) & 15:
                    ink.add((x, y - 4))
        left = min(x for x, _ in ink)
        return {(x - left, y) for x, y in ink}, max(x for x, _ in ink) - left + 1

    def text(self, text: str, bold: bool = False) -> tuple[set[tuple[int, int]], int]:
        ink, x = set(), 0
        for ch in text:
            if ch == " ":
                x += SPACE
                continue
            pts, w = self.glyph(ch)
            ink |= {(x + px, y) for px, y in pts}
            if bold:
                ink |= {(x + px + 1, y) for px, y in pts}
            x += w + 1 + bold
        return ink, x - 1


def place(font: Font, x: str, y: int, text: str, bold: bool = False) -> set[tuple[int, int]]:
    ink, width = font.text(text, bold)
    left = (240 - width) // 2 if x == "c" else int(x)
    if left < 1 or left + width > 239:
        raise ValueError(f"{text!r}: {width} px from x = {left} leaves the screen")
    return {(left + px, y + py) for px, py in ink}


def around(ink):
    return {(x + dx, y + dy) for x, y in ink for dx in (-1, 0, 1) for dy in (-1, 0, 1)}


# ---------------------------------------------------------------------------
# The company name (black sans capitals, after the original's エポック社 with 株式会社 stacked in small)

def company(scale: float) -> tuple[dict[tuple[int, int], float], int]:
    """Ink per pixel (0..1) of EPOCH with CO., and LTD. stacked after it, and the width, at 1.0 = 22 px high."""
    k = 8
    im = Image.new("L", (int(152 * scale + 2) * k, int(24 * scale + 2) * k))
    d = ImageDraw.Draw(im)

    def shape(kind, x0, y0, x1, y1, fill=255):
        a = [v * scale * k for v in (x0, y0, x1, y1)]
        getattr(d, kind)((a[0], a[1], a[2] - 1, a[3] - 1), fill=fill)

    def letter(ch, x, y, w, h, s):
        def bar(x0, y0, x1, y1, fill=255):
            shape("rectangle", x + x0, y + y0, x + x1, y + y1, fill)

        def ring(x0, y0, x1, y1):
            shape("ellipse", x + x0, y + y0, x + x1, y + y1)
            shape("ellipse", x + x0 + s, y + y0 + s, x + x1 - s, y + y1 - s, 0)

        t = s * 0.85  # flat strokes a little thinner than stems
        if ch in "EL":
            bar(0, 0, s, h), bar(0, h - t, w, h)
        if ch == "E":
            bar(0, 0, w, t), bar(0, (h - t) / 2, w * 0.92, (h + t) / 2)
        if ch == "P":
            ring(w - h * 0.62, 0, w, h * 0.62)
            bar(0, 0, w - h * 0.31, h * 0.62, 0), bar(0, 0, w - h * 0.31, t), bar(0, h * 0.62 - t, w - h * 0.31, h * 0.62)
            bar(0, 0, s, h)
        if ch in "OC":
            ring(0, 0, w, h)
        if ch == "C":
            bar(w * 0.62, h * 0.34, w, h * 0.66, 0)
        if ch == "D":
            ring(w - h, 0, w, h)
            bar(w - h - 1, 0, w - h / 2, h, 0), bar(0, 0, w - h / 2, t), bar(0, h - t, w - h / 2, h), bar(0, 0, s, h)
        if ch == "H":
            bar(0, 0, s, h), bar(w - s, 0, w, h), bar(0, (h - t) / 2, w, (h + t) / 2)
        if ch == "T":
            bar(0, 0, w, t), bar((w - s) / 2, 0, (w + s) / 2, h)
        if ch in ".,":
            bar(0, h - s, s, h)
        if ch == ",":
            bar(s * 0.4, h, s, h + s * 0.7)

    x = 1
    for ch, w in (("E", 18), ("P", 19), ("O", 23), ("C", 21), ("H", 20)):
        letter(ch, x, 1, w, 22, 5.2)
        x += w + 2.5
    right = x
    for y, row in ((1, (("C", 10), ("O", 10.5), (".", 2.2), (",", 2.2))), (13.5, (("L", 7), ("T", 8), ("D", 9), (".", 2.2)))):
        x = right + 2
        for ch, w in row:
            letter(ch, x, y, w, 9.5, 2.2)
            x += w + 1.2
    small = im.resize((im.width // k, im.height // k), Image.BOX)
    ink = {(i % small.width, i // small.width): v / 255 for i, v in enumerate(small.tobytes()) if v}
    return ink, max(x for x, _ in ink) + 1


# ---------------------------------------------------------------------------
# Pictures: colours are matched to the picture's own palette

def nearest(palette, rgb, among) -> int:
    return min(among, key=lambda i: sum((a - b) ** 2 for a, b in zip(palette[i], rgb)))


def title_logo(arc: Archive) -> tuple[Canvas, Canvas]:
    """The title logo in title colours: the whole picture, and only its new letters."""
    img = gfx_title.decode_logo(arc["al_title.acg"], arc["al_title.asc"])
    gfx_title.clear_text_pixels(img)
    texts = gfx_title.load_strings()
    logo.draw_crown(img, texts["title_sub"])
    logo.draw_title(img, texts["title_main"], 119, 38)
    letters = [[0] * 240 for _ in range(72)]
    logo.draw_title(letters, texts["title_main"], 119, 38)
    return img, letters


def heal(rgb: Image.Image, mask: set[tuple[int, int]]) -> None:
    """Fill the masked pixels smoothly from the picture beside and below them (the crown is above)."""
    top = min(y for _, y in mask)
    known = {(x, y): rgb.getpixel((x, y)) for x, y in around(mask) if 0 <= x < 240 and top <= y < 160}
    mean = [sum(c[i] for p, c in known.items() if p not in mask) / max(1, len(known) - len(mask)) for i in range(3)]
    val = {p: (mean if p in mask else c) for p, c in known.items()}
    order = sorted(mask)
    for _ in range(150):
        for x, y in order:
            near = [val[q] for q in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)) if q in val]
            val[x, y] = [sum(c[i] for c in near) / len(near) for i in range(3)]
    for p in order:
        rgb.putpixel(p, tuple(int(v + 0.5) for v in val[p]))


# picture: (palette offset of its colour numbers, scale of the logo, its left and top)
EVENT_LOGOS = {"evtbg_06": (128, 0.358, 18.6, 10.8), "evtbg_33": (0, 0.402, 130.3, 10.0)}


def event_picture(arc: Archive, name: str) -> tuple[Screen, list]:
    base, scale, left, top = EVENT_LOGOS[name]
    palette = arc.palette(name + ".acl")
    palette = [(0, 0, 0)] * base + palette
    scr = Screen(arc[name + ".acg"], arc[name + ".asc"], 8)
    rgb = Image.new("RGB", (240, 160))
    rgb.putdata([palette[v] for row in scr.px for v in row])

    def box(x0, y0, x1, y1):
        return {(x, y) for x in range(round(left + x0 * scale), round(left + x1 * scale))
                for y in range(round(top + y0 * scale), round(top + y1 * scale))}

    # the Japanese letters, and the small ANGELIC LAYER line that the new letters replace
    old = box(54, 36, 186, 60) | box(76, 59, 164, 73)
    heal(rgb, old)
    whole, letters = title_logo(arc)
    colours = arc.palette("al_op01.acl")
    changed = set(old)
    k = 10  # average the logo's pixels under each tenth of a target pixel
    for y in range(int(top), min(160, int(top + 74 * scale) + 1)):
        for x in range(int(left), min(240, int(left + 240 * scale) + 1)):
            hits = []
            for j in range(k):
                for i in range(k):
                    lx, ly = int((x + (i + 0.5) / k - left) / scale), int((y + (j + 0.5) / k - top) / scale)
                    if 0 <= lx < 240 and 0 <= ly < 72:
                        c = letters[ly][lx]
                        if not c and 98 <= lx < 143 and 24 <= ly < 33:
                            c = whole[ly][lx]  # the crown's text band, without its palest gold
                            c = min(c, 245) if c in logo.GOLD else c
                        # the white line is left out: these pictures have only a faint one
                        if c and c != logo.WHITE:
                            hits.append(colours[c])
            if hits:
                part = len(hits) / (k * k)
                under = rgb.getpixel((x, y))
                rgb.putpixel((x, y), tuple(int(sum(c[n] for c in hits) / len(hits) * part + under[n] * (1 - part))
                                           for n in range(3)))
                changed.add((x, y))
    used = sorted({v for row in scr.px for v in row})
    for x, y in changed:
        scr.px[y][x] = nearest(palette, rgb.getpixel((x, y)), used)
    return scr, palette


def company_colours(ink, palette, among, white, paper) -> dict[tuple[int, int], int]:
    out = {p: white for p in around(ink)}
    for p, v in ink.items():
        out[p] = nearest(palette, [c * (1 - v) for c in paper], among)
    return out


def boot_logo(arc: Archive) -> tuple[Screen, list]:
    palette = arc.palette("epoch.acl")
    scr = Screen(arc["epoch.acg"], arc["epoch.asc"], 4)
    for y in range(60, 100):
        for x in range(57, 240):
            scr.px[y][x] = 0
    ink, _ = company(1.0)
    greys = (1, 3, 4, 5, 6, 8, 9, 10, 12, 13, 15)
    for (x, y), c in company_colours(ink, palette, greys, 1, (246, 246, 246)).items():
        scr.px[68 + y][62 + x] = c
    return scr, palette


def show_picture(arc: Archive, line: tuple[str, int, str]) -> tuple[Screen, list]:
    palette = arc.palette("show.acl")
    scr = Screen(arc["show.acg"], arc["show.asc"], 8)
    used = sorted({v for row in scr.px for v in row})
    paper = scr.px[2][2]

    def clear(x0, y0, x1, y1):
        for y in range(y0, y1):
            scr.px[y][x0:x1] = [paper] * (x1 - x0)

    colours = arc.palette("al_op01.acl")
    clear(0, 0, 240, 97)
    match: dict[int, int] = {}
    for y, row in enumerate(title_logo(arc)[0]):
        for x, c in enumerate(row):
            if c:
                if c not in match:
                    match[c] = nearest(palette, colours[c], used)
                scr.px[8 + y][x] = match[c]
    sprite = gfx_title.subtitle_sprite(gfx_title.load_strings()["title_tagline"], 192)
    blues = arc.palette("title_sp.acl")
    for y, row in enumerate(sprite):
        for x, c in enumerate(row):
            if c:
                scr.px[82 + y][24 + x] = nearest(palette, blues[c], used)

    # the release line keeps the original's colour in every column
    old = [[scr.px[y][x] for y in range(103, 122)] for x in range(240)]
    flat = [c for x in range(44, 196) for c in old[x] if c != paper]
    blue = max(set(flat), key=flat.count)
    fill, last = {}, None
    for x in range(40, 201):
        inner = [c for c in old[x] if c not in (paper, blue)]
        last = max(set(inner), key=inner.count) if inner else last
        fill[x] = last if last is not None else used[-1]
    clear(39, 102, 202, 122)
    mask = gfx_title.text_mask(line[2], gfx_title.FONT_15, 18)
    left = 120 - len(mask[0]) // 2
    ink = {(left + x, line[1] + y) for y, r in enumerate(mask) for x, on in enumerate(r) if on}
    for x, y in around(ink):
        scr.px[y][x] = blue
    for x, y in ink:
        scr.px[y][x] = fill[x]

    clear(83, 132, 240, 158)
    ink, _ = company(0.61)
    greys = [i for i in used if max(palette[i]) - min(palette[i]) < 20]
    for (x, y), c in company_colours(ink, palette, greys, paper, palette[paper]).items():
        scr.px[137 + y][84 + x] = c
    return scr, palette


def build(rom: bytes) -> tuple[dict[str, bytes], dict[str, tuple[Screen, list]]]:
    arc, font, lines = Archive(rom), Font(rom), load_lines()
    out: dict[str, bytes] = {}
    shots: dict[str, tuple[Screen, list]] = {}

    def finish(name, scr, palette, limit=None):
        tiles = {bytes(scr.size): 0}
        out[name + ".asc"] = scr.pack(tiles)
        out[name + ".acg"] = bank(tiles, len(arc[name + ".acg"]), name)
        shots[name] = scr, palette

    finish("epoch", *boot_logo(arc))

    # narration: four maps over one tile bank, white letters with a black line
    tiles = {bytes(32): 0}
    palette = arc.palette("op_font.acl")[240:]
    for name in ("opfont1", "opfont2", "opfont3", "opfont4"):
        scr = Screen(arc["op_font.acg"], arc[name + ".asc"], 4)
        scr.cells = [0xF000] * len(scr.cells)
        scr.px = [[0] * 240 for _ in range(160)]
        ink = set().union(*(place(font, *line, bold=True) for line in lines[name]))
        for x, y in around(ink):
            scr.px[y][x] = 14
        for x, y in ink:
            scr.px[y][x] = 15
        out[name + ".asc"] = scr.pack(tiles)
        shots[name] = scr, palette
    out["op_font.acg"] = bank(tiles, len(arc["op_font.acg"]), "op_font")

    # link error: red line, then black line, in the white box
    scr = Screen(arc["errar.acg"], arc["errar.asc"], 4)
    for y in range(83, 110):
        scr.px[y][60:180] = [15] * 120
    for line, colour in zip(lines["errar"], (11, 3)):
        for x, y in place(font, *line):
            if not (58 <= x < 182 and 82 <= y < 110):
                raise ValueError(f"{line[2]!r} leaves the box")
            scr.px[y][x] = colour
    finish("errar", scr, arc.palette("errar.acl")[16:32])

    # credits: white with a line that is grey on the lit side and black on the other
    palette = arc.palette("al_stf.acl")
    for name in CREDITS:
        scr = Screen(arc[name + ".acg"], arc[name + ".asc"], 4)
        scr.px = [[0] * 240 for _ in range(160)]
        ink = set().union(*(place(font, *line) for line in lines[name]))
        for x, y in around(ink):
            shade = {(x - 1, y), (x, y - 1), (x - 1, y - 1)} & ink
            scr.px[y][x] = 14 if shade else 13
        for x, y in ink:
            scr.px[y][x] = 15
        finish(name, scr, palette)

    for name in EVENT_LOGOS:
        finish(name, *event_picture(arc, name))
    finish("show", *show_picture(arc, lines["show"][0]))
    return out, shots


def replacements(rom: bytes) -> dict[str, bytes]:
    return build(rom)[0]


def main() -> int:
    rom = ROM.read_bytes()
    mods, shots = build(rom)
    PREVIEW.mkdir(parents=True, exist_ok=True)
    for name, (scr, palette) in shots.items():
        im = Image.new("RGB", (240, 160))
        paper = (255, 255, 255) if name == "epoch" else (90, 60, 120)
        im.putdata([palette[v] if v or scr.bpp == 8 else paper for row in scr.px for v in row])
        im.save(PREVIEW / f"{name}.png")
    old = {n: c for _, n, c, _, _ in nsarchive.entries(rom)}
    new = {n: len(nsarchive.compress(b)) for n, b in mods.items()}
    for n in new:
        print(f"{n:14} {new[n]:6} / {old[n]:6}")
    print(f"packed {sum(new.values())} bytes, original {sum(old[n] for n in new)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
