"""recon_text.py: survey Shift-JIS text runs and pointers in the Angelic Layer GBA dump.

Read-only recon helper. Usage:
    python -X utf8 tools/recon_text.py

Prints counts, byte totals and the list of NUL-terminated Japanese-bearing strings,
plus which of their start addresses are referenced by 4-byte-aligned u32 literals.
"""
import re
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ROM = ROOT / "rom" / "angeliclayer.gba"
JP = re.compile(r"[\u3040-\u30ff\u4e00-\u9fff]")


def decode(b):
    try:
        return b.decode("cp932")
    except UnicodeDecodeError:
        return None


def main():
    d = ROM.read_bytes()
    strings = []  # (offset, raw, text)
    start = 0
    for m in re.finditer(b"\x00", d):
        raw = d[start:m.start()]
        if raw:
            text = decode(raw)
            if text and JP.search(text):
                strings.append((start, raw, text))
        start = m.start() + 1
    print(f"total NUL-terminated Japanese strings: {len(strings)}")
    print(f"total raw bytes: {sum(len(r) for _, r, _ in strings):,}")

    refs = set()
    for i in range(0, len(d) - 3, 4):
        v = struct.unpack_from("<I", d, i)[0]
        if 0x08000000 <= v < 0x08000000 + len(d):
            refs.add(v - 0x08000000)
    pointed = [(o, r, t) for o, r, t in strings if o in refs]
    print(f"strings whose start is a 4-aligned u32 pointer target: {len(pointed)}")
    print(f"  bytes: {sum(len(r) for _, r, _ in pointed):,}")
    # group by 64 KiB page
    pages = {}
    for o, r, t in pointed:
        pages.setdefault(o >> 16, [0, 0])
        pages[o >> 16][0] += 1
        pages[o >> 16][1] += len(r)
    for p in sorted(pages):
        n, b = pages[p]
        print(f"  page 0x{p << 16:06x}: {n:5d} strings, {b:7d} bytes")
    print("\nfirst 40 pointed strings:")
    for o, r, t in pointed[:40]:
        print(f"0x{o:06x} {len(r):4d} {t[:70]!r}")
    print("\nlast 10 pointed strings:")
    for o, r, t in pointed[-10:]:
        print(f"0x{o:06x} {len(r):4d} {t[:70]!r}")


if __name__ == "__main__":
    sys.exit(main())
