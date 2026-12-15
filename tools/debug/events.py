"""tools/debug/events.py: decode the 8-byte map-event / object records at save 0x000-0x28F and ROM templates.

Record layout (verified by disassembling the loader at 0x08002F84 and the game's record updates):
  byte 0  type        (0x19 = map event/object trigger, 0x13/0x14/0x15/0x06/0x09/0x10/... = other entities,
                       0xFE = skipped/empty in a template, 0xFF = end of table)
  byte 1  index/id    (record's own id, template records 0x03..0x4B mostly sequential)
  byte 2  state       (incremented by 1 for every copied record when a template loads; modified during play)
  byte 3  event_id    (target/parameter; template0 station map uses 0x01..0x25 and story nodes 0x1D..0x22)
  byte 4  flags       (bit 0x40, 0x80 enabled/visible-like, bit 0x20 tested by animation code at 0x080032C6,
                       low bits 0x01/0x02/0x10 observed after progress)
  bytes 5-7  reserved (0 except record 0 runtime bytes 6-7 in the saved table)

ROM templates at 0x0839BE04, 0x0839C094, 0x0839C324, 0x0839C5B4 (pointer table 0x0839C844) are 0x290-byte
variants loaded into IWRAM 0x03001A20 by script opcode 0x6F (111) via 0x08004850 -> 0x08002F84.

Usage:
  python -X utf8 tools/debug/events.py save work/saves/field_story_open.sav [--template 0]
  python -X utf8 tools/debug/events.py template 0
"""
from __future__ import annotations

import argparse
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ROM = ROOT / "rom" / "angeliclayer.gba"
TEMPLATES = [0x39BE04, 0x39C094, 0x39C324, 0x39C5B4]
TYPE_NAMES = {0x19: "event", 0x13: "init", 0x14: "progressed", 0x15: "checkpoint", 0xFE: "skip"}


def records(data: bytes, base: int, limit: int = 0x288) -> list[tuple[int, int, int, int, int, int, int, int]]:
    out = []
    for i in range(0, limit, 8):
        b = data[base + i:base + i + 8]
        if len(b) < 8 or b[0] == 0xFF:
            break
        out.append((b[0], b[1], b[2], b[3], b[4], b[5], b[6], b[7]))
    return out


def fmt(r) -> str:
    t, idx, st, ev, fl, b5, b6, b7 = r
    name = TYPE_NAMES.get(t, f"type{t:02x}")
    return f"type={t:02x}({name:10s}) id={idx:02x} state={st:02x} event={ev:02x} flags={fl:02x} tail={b5:02x}{b6:02x}{b7:02x}"


def show(name: str, recs: list) -> None:
    print(f"{name}: {len(recs)} records")
    for i, r in enumerate(recs):
        mark = " <--" if r[0] in (0x14, 0x15) else ""
        print(f"  [{i:2d}] +{i * 8:03x} {fmt(r)}{mark}")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("save")
    p.add_argument("file", type=Path)
    p.add_argument("--template", type=int, default=0)
    p = sub.add_parser("template")
    p.add_argument("index", type=int)
    a = ap.parse_args(argv)
    rom = ROM.read_bytes()
    if a.cmd == "template":
        show(f"ROM template {a.index} @0x{TEMPLATES[a.index]:06x}", records(rom, TEMPLATES[a.index]))
        return 0
    sv = a.file.read_bytes()
    cur = records(sv, 0)
    tpl = records(rom, TEMPLATES[a.template])
    show("save active table (0x000)", cur)
    print("\nchanges vs ROM template", a.template)
    for i in range(max(len(cur), len(tpl))):
        c = cur[i] if i < len(cur) else None
        t = tpl[i] if i < len(tpl) else None
        if c != t:
            print(f"  [{i:2d}] was: {fmt(t) if t else '(none)'}")
            print(f"       now: {fmt(c) if c else '(end)'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
