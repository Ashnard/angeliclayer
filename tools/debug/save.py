"""tools/debug/save.py: inspect and edit Angelic Layer GBA SRAM saves (8192 bytes, no checksum found).

Game-written save format (verified with work/saves/field_story_open.sav; game accepts edited saves):
  0x000-0x43F  event/script VM state, mirrored at IWRAM 0x03001A20 while playing (story progress lives here)
  0x500-0x503  u32 ROM pointer to the current hint text unit (e.g. 0x0804582C)
  0x510-0x6FF  small table / config block
  rest 0xFF    unused

Usage:
  python -X utf8 tools/debug/save.py info work/saves/field_story_open.sav
  python -X utf8 tools/debug/save.py edit IN.sav --out NEW.sav --set-u32 0x500=0x0804BD68
  python -X utf8 tools/debug/save.py edit IN.sav --out NEW.sav --set-byte 0x510=0x06
"""
from __future__ import annotations

import argparse
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ROM = ROOT / "rom" / "angeliclayer.gba"


def num(s: str) -> int:
    return int(s, 0)


def info(path: Path) -> int:
    d = path.read_bytes()
    if len(d) != 8192:
        print(f"{path}: unexpected size {len(d)} (expected 8192)")
    nz = sum(1 for b in d if b != 0xFF)
    print(f"{path}: {len(d)} bytes, {nz} non-0xFF")
    sections = [(0x000, 0x43F, "event/script VM state (RAM 0x03001A20 mirror)"),
                (0x500, 0x503, "hint text pointer (u32 ROM address)"),
                (0x510, 0x6FF, "config/data block")]
    for lo, hi, name in sections:
        chunk = d[lo:hi + 1]
        used = any(b != 0xFF for b in chunk)
        print(f"  {lo:#05x}-{hi:#05x} {name}: {'present' if used else 'empty/FF'} head={chunk[:16].hex(' ')}")
    ptr = struct.unpack_from("<I", d, 0x500)[0]
    print(f"  hint pointer @0x500 = 0x{ptr:08x}")
    if ROM.exists() and 0x0803C000 <= ptr < 0x0807C000:
        rom = ROM.read_bytes()
        off = ptr - 0x08000000
        z = rom.find(b"\x00", off)
        try:
            print(f"    text: {rom[off:z].decode('cp932')[:80]!r}")
        except UnicodeDecodeError:
            print("    (not cp932)")
    print(f"  VM state first 16 bytes: {d[:16].hex(' ')}")
    return 0


def edit(src: Path, out: Path, sets: list[tuple[str, str]]) -> int:
    d = bytearray(src.read_bytes())
    if len(d) != 8192:
        sys.exit(f"{src}: not an 8192-byte save")
    for kind, item in sets:
        off_s, val_s = item.split("=", 1)
        off, val = num(off_s), num(val_s)
        if kind == "byte":
            d[off] = val & 0xFF
            print(f"  @0x{off:x} <- 0x{val & 0xFF:02x}")
        else:
            struct.pack_into("<I", d, off, val & 0xFFFFFFFF)
            print(f"  @0x{off:x} <- 0x{val & 0xFFFFFFFF:08x} (u32)")
    out.write_bytes(d)
    print(f"wrote {out}")
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("info")
    p.add_argument("file", type=Path)
    p = sub.add_parser("edit")
    p.add_argument("file", type=Path)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--set-u32", action="append", default=[], metavar="OFF=VAL", help="set little-endian u32")
    p.add_argument("--set-byte", action="append", default=[], metavar="OFF=VAL", help="set one byte")
    a = ap.parse_args(argv)
    if a.cmd == "info":
        return info(a.file)
    sets = [("u32", x) for x in a.set_u32] + [("byte", x) for x in a.set_byte]
    return edit(a.file, a.out, sets)


if __name__ == "__main__":
    sys.exit(main())
