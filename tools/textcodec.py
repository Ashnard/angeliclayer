"""textcodec.py: Angelic Layer text unit codec (cp932, control tokens, full-width English).

Shared by tools/extract.py, build.py and the tests. Verified on hardware via work/qa:
- A unit is a NUL-terminated cp932 byte string referenced by a u32 0x08000000|offset pointer.
- Units hold one or more pages separated by the %p control token.
- In the ROM a control token is ASCII `%` + printable ASCII without `%`/space (e.g. %p, %n, %f1, %wt20,
  %s$6e, %a0,4,16). The script (script/pages.tsv) writes the same token as `[p]`, `[n]`, `[f1]` so English
  ASCII text directly after a token is never swallowed as part of it.
- Display text is cp932. The dialogue renderer skips raw single-byte ASCII, so English is stored in the ROM
  in full-width cp932 forms; the script keeps readable ASCII English.
- Several full-width punctuation forms map to wrong/blank tiles in this font (verified by screenshots):
  " ' , $ % [ ] { } ^ _ ` | \\ are unsafe. Safe ASCII punctuation: ! # & ( ) * + - . / : ; < = > ? @ ~
  Build mapping: comma -> Japanese comma (U+3001), double quote toggles corner brackets 「 」, space -> U+3000,
  apostrophe -> U+2019 (its glyph is added by vwf.add_apostrophe), heart (U+2665) -> the infinity sign, which this
  font draws as a heart, other ASCII printable -> U+FF01..U+FF5E full-width forms. Dollar and percent are rejected.
"""
from __future__ import annotations

import re

import accents
import lang

ROM_TOKEN = re.compile(r"%([^\s%\x00-\x1f\x7f-\uffff]+)")
SCRIPT_TOKEN = re.compile(r"\[([^\s\[\]]+)\]")
ASCII_PRINT = range(0x20, 0x7F)
HEART = "\u2665"  # the one non-ASCII character English may use
UNSAFE = set("$%\\^_`{|}")  # rejected by page_problem (their full-width forms draw wrong/blank tiles)
SAFE_PUNCT = set("!#&()*+-./:;<=>?@~")  # verified drawing correctly; letters/digits/space handled separately


def to_script(rom_text: str) -> str:
    """ROM cp932-decoded text -> script form with [token] placeholders."""
    return ROM_TOKEN.sub(lambda m: f"[{m.group(1)}]", rom_text)


def to_rom(script_text: str) -> str:
    """Script [token] form -> ROM %token form (plain display characters untouched)."""
    return SCRIPT_TOKEN.sub(lambda m: f"%{m.group(1)}", script_text)


def decode_unit(raw: bytes) -> str:
    """Decode ROM bytes of one unit (without its NUL) as cp932 (ROM %token form)."""
    return raw.decode("cp932")


def split_pages(text: str) -> list[str]:
    """Pages split at %p tokens (ROM token form); pages do not include the %p separator."""
    pages, cur, pos = [], [], 0
    for m in ROM_TOKEN.finditer(text):
        if m.group(1) == "p":
            cur.append(text[pos:m.start()])
            pages.append("".join(cur))
            cur, pos = [], m.end()
    cur.append(text[pos:])
    pages.append("".join(cur))
    return pages


def join_pages(pages: list[str]) -> str:
    """Reassemble pages with %p between them (inverse of split_pages, ROM token form)."""
    return "%p".join(pages)


def encode_en(script_page: str) -> bytes:
    """cp932 bytes of an English script page: [token] -> %token (ASCII), plain text -> full-width."""
    state = {"quote": False}
    out, pos = [], 0
    for m in SCRIPT_TOKEN.finditer(script_page):
        out.append(_convert_plain(script_page[pos:m.start()], state))
        out.append("%" + m.group(1))
        pos = m.end()
    out.append(_convert_plain(script_page[pos:], state))
    return "".join(out).encode("cp932")


def _convert_plain(plain: str, state: dict) -> str:
    out = []
    for ch in plain:
        if ch == " ":
            out.append("\u3000")
        elif ch == ",":
            out.append("\u3001")
        elif ch == "'":
            out.append("\u2019")  # glyph added by vwf.add_apostrophe
        elif ch == HEART:
            out.append("\u221e")  # the game font draws a heart for the infinity sign
        elif ch == '"':
            out.append("\u300d" if state["quote"] else "\u300c")
            state["quote"] = not state["quote"]
        elif 0x21 <= ord(ch) <= 0x7E:
            out.append(chr(0xFF01 + ord(ch) - 0x21))
        elif lang.spanish() and ch in accents.KANJI:
            out.append(accents.KANJI[ch])  # accents.add draws the letter in this kanji's slot
        else:
            out.append(ch)
    return "".join(out)


def encode_jp(script_page: str) -> bytes:
    """cp932 bytes of a JP script page: [token] -> %token (ASCII), Japanese text unchanged."""
    out, pos = [], 0
    for m in SCRIPT_TOKEN.finditer(script_page):
        out.append(script_page[pos:m.start()])
        out.append("%" + m.group(1))
        pos = m.end()
    out.append(script_page[pos:])
    return "".join(out).encode("cp932")


def encode_jp_rom(rom_text: str) -> bytes:
    return rom_text.encode("cp932")


def page_problem(en: str) -> str | None:
    """Static check on a translated page: only safe ASCII display characters (plus accents in Spanish) and [tokens]."""
    plain = SCRIPT_TOKEN.sub("", en)
    extra = {HEART, *(accents.KANJI if lang.spanish() else ())}
    bad = sorted({c for c in plain if not (0x20 <= ord(c) <= 0x7E or c in extra)})
    if bad:
        return f"non-ASCII characters {bad!r} (write plain ASCII; the build makes it full-width)"
    if "[" in plain or "]" in plain:
        return "stray [ or ] in English (only [token] control codes may use brackets)"
    unsafe = sorted({c for c in plain if c in UNSAFE})
    if unsafe:
        return f"unsafe characters {unsafe} draw wrong/blank in this font ($/%: write DOLLARS/PERCENT)"
    if plain.count('"') % 2:
        return "unbalanced double quote"
    return None
