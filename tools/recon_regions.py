"""recon_regions.py: map every NUL-terminated run in the text region and which are pointer targets.

Read-only recon. Usage: python -X utf8 tools/recon_regions.py
"""
import re
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ROM = ROOT / "rom" / "angeliclayer.gba"
JP = re.compile(r"[\u3040-\u30ff\u4e00-\u9fff]")
LO, HI = 0x3C000, 0x80000


def main():
    d = ROM.read_bytes()
    refs = {}
    for i in range(0, len(d) - 3, 4):
        v = struct.unpack_from("<I", d, i)[0]
        if 0x08000000 <= v < 0x08000000 + len(d):
            refs.setdefault(v - 0x08000000, []).append(i)
    runs = []
    pos = 0
    while pos < HI:
        z = d.find(b"\x00", pos, HI)
        if z < 0:
            break
        raw = d[pos:z]
        if raw:
            runs.append((pos, raw))
        pos = z + 1
    print(f"runs in 0x{LO:x}-0x{HI:x}: {len(runs)}")
    textlike = []
    other = []
    for o, raw in runs:
        if o < LO:
            continue
        try:
            t = raw.decode("cp932")
        except UnicodeDecodeError:
            t = None
        is_text = t is not None and (JP.search(t) or t.startswith("%")) and not raw.startswith((b"\xf3", b"\xf2", b"\xf1"))
        # exclude lines that are mostly control bytes
        if is_text:
            ctrl = sum(1 for c in t if ord(c) < 0x20 and c not in "\x00")
            if ctrl:
                is_text = False
        (textlike if is_text else other).append((o, raw, t))
    print(f"textlike: {len(textlike)}  other: {len(other)}")
    ptr_text = [x for x in textlike if x[0] in refs]
    noptr_text = [x for x in textlike if x[0] not in refs]
    print(f"  textlike with pointer at start: {len(ptr_text)}")
    print(f"  textlike without pointer: {len(noptr_text)}")
    print("\n--- textlike without pointer (first 80) ---")
    for o, raw, t in noptr_text[:80]:
        print(f"0x{o:06x} {len(raw):4d} {t[:64]!r}")
    # 'other' runs that are pointed to and could be text-ish (kana only)
    print("\n--- pointed other runs >=4 bytes (first 60) ---")
    k = 0
    for o, raw, t in other:
        if o in refs and len(raw) >= 4 and (t is None or not raw.startswith((b"\xf3", b"\xf2", b"\xf1"))):
            if t is not None and JP.search(t):
                print(f"0x{o:06x} {len(raw):4d} {t[:64]!r}")
                k += 1
                if k > 60:
                    break
    # biggest non-text gaps inside textlike span
    ts = sorted(o for o, _, _ in textlike)
    print(f"\ntextlike span 0x{ts[0]:x}-0x{max(o + len(r) for o, r, _ in textlike):x}")
    gaps = []
    end = ts[0]
    for o, raw, _ in sorted(textlike):
        if o > end + 1:
            gaps.append((end, o - end))
        end = max(end, o + len(raw) + 1)
    print(f"gaps >= 16 bytes: {len(gaps)}")
    for g, n in sorted(gaps, key=lambda x: -x[1])[:20]:
        print(f"  gap 0x{g:06x} len {n} first bytes {d[g:g + 16].hex()}")


if __name__ == "__main__":
    sys.exit(main())
