"""Accented letters for the Spanish build, drawn for this project after the game's dialogue font.

The font has no free slots, so each letter takes the slot of a kanji that no text uses: textcodec.py writes that kanji's
code and add() draws the letter there. Rows start at cell row 3 (accents of capitals); capitals end on row 12.
"""
from __future__ import annotations

import struct

KANJI = {"á": "猫", "é": "魔", "í": "師", "ó": "奈", "ú": "椅", "ü": "右", "ñ": "能", "¿": "由", "¡": "軌",
         "Á": "涙", "É": "九", "Í": "札", "Ó": "組", "Ú": "甲", "Ñ": "板", "º": "荷"}

ROWS = {  # digits are the font's colours: 3 solid, 2 soft
    "á": "....3/...3.//..2333/.....3/..3333/.32..3/.3...3/..333.3",
    "é": "....3/...3.//..3333/.3....3/.333333/.3/.3....3/..3333",
    "í": "....3/...3.//...3/...3/...3/...3/...3/...3",
    "ó": "....3/...3.//..3333/.32..23/.3....3/.3....3/.32..23/..3333",
    "ú": "....3/...3.//.3...3/.3...3/.3...3/.3...3/.3..33/..33.2",
    "ü": ".//.3...3//.3...3/.3...3/.3...3/.3...3/.3..33/..33.2",
    "ñ": "..33.3/.3.33//23.33/.33..3/.3...3/.3...3/.3...3/.3...3",
    "¿": "...3//...3/...3/..32/.3/.3....3/.23..32/..2332",
    "¡": "...3//...3/...3/...3/...3/...3/...3/...3",
    "Á": "....3/...3//...3/..3.3/..3.3/.3...3/.33333/3.....3/3.....3",
    "É": "....3/...3//.333333/.3/.3/.33333/.3/.3/.333333",
    "Í": "....3/...3//..333/...3/...3/...3/...3/...3/..333",
    "Ó": "....3/...3//..333/.3...3/3.....3/3.....3/3.....3/.3...3/..333",
    "Ú": "....3/...3//.3....3/.3....3/.3....3/.3....3/.3....3/.23..32/..2332",
    "Ñ": "..33.3/.3.33//.3....3/.33...3/.3.3..3/.3.23.3/.3..3.3/.3...33/.3....3",
    "º": ".33/3..3/3..3/.33//3333",
}
TOP = {ch: 3 if ch in "ÁÉÍÓÚÑ" else 4 for ch in ROWS}


def codes() -> set[int]:
    """cp932 codes (as numbers) that hold a letter instead of their kanji."""
    return {int.from_bytes(k.encode("cp932"), "big") for k in KANJI.values()}


def add(rom: bytes, chart_at: int, bank: int) -> bytes:
    chart = struct.unpack_from("<512H", rom, chart_at)
    out = bytearray(rom)
    for ch, kanji in KANJI.items():
        i = chart.index(int.from_bytes(kanji.encode("cp932"), "little"))
        at = bank + i // 32 * 0x800 + i % 32 * 0x20
        out[at:at + 32] = out[at + 0x400:at + 0x420] = bytes(32)
        for y, row in enumerate(ROWS[ch].split("/"), TOP[ch]):
            for x, c in enumerate(row):
                if c != ".":
                    out[at + (0x400 if y > 7 else 0) + (y & 7) * 4 + x // 2] |= int(c) << 4 * (x & 1)
    return bytes(out)
