"""Draw the English battle banners (btl_sp1..btl_spe: fight, turn starts, win/lose, game over, rounds).

    python -X utf8 tools/gfx_battle.py     # sizes, and a preview in work/gfx/battle

Each banner is one frame of 16 px high 4bpp objects, drawn at tile 0x100 of object memory: colour 15 is the letter,
14 its outline. The letters below are drawn for this project after the original's "WIN" and "LOSE", upright; SLANT leans
them like the original. Texts live in script/battle_gfx.tsv. btl_spf/btl_spg are English already, btl_sph is blank.
build.py calls replacements(rom).
"""
from __future__ import annotations

import csv
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import lang  # noqa: E402
import nsarchive  # noqa: E402

ROM = ROOT / "rom" / "angeliclayer.gba"
STRINGS = ROOT / "script" / "battle_gfx.tsv"
PREVIEW = ROOT / "work" / "gfx" / "battle"

MAX_WIDTH = 200  # 50 tiles, the largest original banner; other sprites follow in object memory
INK, OUTLINE = 15, 14
ROWS = 11
SLANT = 0.4  # px to the right per row up
GAP, SPACE = 2, 6

GLYPHS = {
    "A": "...###..|..#####.|..#####.|.###.##.|.###.###|###..###|########|########|###..###|###..###|###..###",
    "B": "#######.|########|###..###|###..###|#######.|#######.|###..###|###..###|###..###|########|#######.",
    "C": "..#####.|.#######|####..##|###.....|###.....|###.....|###.....|###.....|####..##|.#######|..#####.",
    "D": "######..|#######.|###.####|###..###|###..###|###..###|###..###|###..###|###.####|#######.|######..",
    "E": "########|########|###.....|###.....|#######.|#######.|###.....|###.....|###.....|########|########",
    "F": "########|########|###.....|###.....|#######.|#######.|###.....|###.....|###.....|###.....|###.....",
    "G": "..#####.|.#######|####..##|###.....|###.....|###.####|###.####|###..###|####.###|.#######|..####.#",
    "H": "###..###|###..###|###..###|###..###|########|########|###..###|###..###|###..###|###..###|###..###",
    "I": "###|###|###|###|###|###|###|###|###|###|###",
    "K": "###..###|###.####|###.###.|######..|#####...|#####...|######..|###.###.|###.###.|###..###|###..###",
    "L": "###.....|###.....|###.....|###.....|###.....|###.....|###.....|###.....|###.....|########|########",
    "M": "###....###|####..####|####..####|##########|##########|###.##.###|###.##.###|###....###|###....###|###....###|"
         "###....###",
    "N": "###...###|####..###|####..###|#####.###|#####.###|###.#####|###.#####|###..####|###..####|###...###|###...###",
    "O": "..####..|.######.|########|###..###|###..###|###..###|###..###|###..###|########|.######.|..####..",
    "P": "#######.|########|###..###|###..###|###..###|########|#######.|###.....|###.....|###.....|###.....",
    "R": "#######.|########|###..###|###..###|###..###|#######.|######..|###.###.|###.###.|###..###|###..###",
    "S": "..#####.|.#######|###..###|###.....|######..|.######.|..######|.....###|###..###|#######.|.#####..",
    "T": "########|########|..###...|..###...|..###...|..###...|..###...|..###...|..###...|..###...|..###...",
    "U": "###..###|###..###|###..###|###..###|###..###|###..###|###..###|###..###|########|.######.|..####..",
    "V": "###..###|###..###|###..###|###..###|###..###|###.###.|###.###.|.#####..|.#####..|.####...|..###...",
    "W": "###....###|###....###|###....###|###.##.###|###.##.###|##########|##########|##########|####..####|"
         "####..####|###....###",
    "Y": "###..###|###..###|###..###|.######.|.######.|..####..|..###...|..###...|..###...|..###...|..###...",
    "1": "..###|.####|#####|#####|..###|..###|..###|..###|..###|..###|..###",
    "2": ".######.|########|###..###|##...###|....####|...####.|..####..|.####...|####....|########|########",
    "3": ".######.|########|##...###|.....###|..#####.|..#####.|.....###|.....###|##...###|########|.######.",
    "!": "###|###|###|###|###|###|##.|##.|...|##.|##.",
    "…": "........|........|........|........|........|........|........|........|........|##.##.##|##.##.##",
    # Spanish: accented capitals are shorter, so that the accent fits the 16 px objects
    "J": "...#####|...#####|.....###|.....###|.....###|.....###|.....###|###..###|########|.######.|..####..",
    "Í": ".##|##.|...|###|###|###|###|###|###|###|###",
    "Ó": "....##..|...##...|........|..####..|.######.|###..###|###..###|###..###|###..###|.######.|..####..",
    "¡": ".##|.##|...|.##|.##|###|###|###|###|###|###",
}


def load_strings() -> dict[str, str]:
    with open(lang.text_file(STRINGS), encoding="utf-8", newline="") as f:
        return {r["id"]: r["text"] for r in csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE)}


def draw(text: str) -> list[list[int]]:
    """16 rows of colour numbers, as wide as the text with its outline."""
    ink, x = set(), 0
    for ch in text:
        if ch == " ":
            x += SPACE
            continue
        rows = GLYPHS[ch].split("|")
        if len(rows) != ROWS or len({len(r) for r in rows}) != 1:
            raise ValueError(f"glyph {ch!r} is not a {ROWS}-row block")
        for y, row in enumerate(rows):
            lean = int((ROWS - 1 - y) * SLANT + 0.5)
            ink.update((x + i + lean, y + 2) for i, c in enumerate(row) if c == "#")
        x += len(rows[0]) + GAP
    left, right = min(p[0] for p in ink) - 1, max(p[0] for p in ink) + 1
    out = [[0] * (right - left + 1) for _ in range(16)]
    for px, py in ink:
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                out[py + dy][px + dx - left] = OUTLINE
    for px, py in ink:
        out[py][px - left] = INK
    return out


def banner(text: str) -> tuple[bytes, bytes]:
    """(.fnt tiles, .bin layout) of one banner, centred on its position."""
    rows = draw(text)
    width = (len(rows[0]) + 7) & ~7
    if width > MAX_WIDTH:
        raise ValueError(f"{text!r}: {width} px, the limit is {MAX_WIDTH}")
    pad = (width - len(rows[0])) // 2
    rows = [[0] * pad + r + [0] * (width - pad - len(r)) for r in rows]
    fnt, objs, x, tile = bytearray(), b"", 0, 0
    while x < width:
        w = next(n for n in (32, 16, 8) if width - x >= n)
        for top in (0, 8):
            for tx in range(x, x + w, 8):
                px = [rows[top + y][tx + i] for y in range(8) for i in range(8)]
                fnt += bytes(px[i] | px[i + 1] << 4 for i in range(0, 64, 2))
        shape, size = {32: (0x4000, 0x8000), 16: (0x0000, 0x4000), 8: (0x8000, 0x0000)}[w]
        # 0x0400: semi-transparent, for the fade; y = -8
        objs += struct.pack("<HHH", shape | 0x04F8, size | (x - width // 2) & 0x1FF, tile)
        x, tile = x + w, tile + w // 4
    count = len(objs) // 6
    # one animation list holding frame 12 forever, as in the original
    return bytes(fnt), struct.pack("<6H", 4, 0, 4, 12, 0, 0) + struct.pack("<HHH", 0, 0, count) + objs


def replacements(rom: bytes) -> dict[str, bytes]:
    out = {}
    for name, text in load_strings().items():
        out[name + ".fnt"], out[name + ".bin"] = banner(text)
    return out


def main() -> int:
    from PIL import Image
    PREVIEW.mkdir(parents=True, exist_ok=True)
    texts = load_strings()
    sheet = Image.new("RGB", (208, 18 * len(texts)), (60, 90, 60))
    for i, (name, text) in enumerate(texts.items()):
        rows = draw(text)
        print(f"{name}: {len(rows[0])} px  {text}")
        for y, row in enumerate(rows):
            for x, c in enumerate(row):
                if c:
                    sheet.putpixel(((208 - len(row)) // 2 + x, 18 * i + 1 + y), (255,) * 3 if c == INK else (0,) * 3)
    sheet.resize((832, sheet.height * 4), 0).save(PREVIEW / "banners.png")
    old = {n: c for _, n, c, _, _ in nsarchive.entries(ROM.read_bytes())}
    new = {n: len(nsarchive.compress(b)) for n, b in replacements(b"").items()}
    print(f"packed {sum(new.values())} bytes, original {sum(old[n] for n in new)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
