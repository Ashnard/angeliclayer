"""recon_archive.py: parse the game's b'ns\\xff\\xff' resource archive entries.

Read-only survey. Prints each entry: offset, name, compressed/decompressed size, data offset.
"""
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ROM = ROOT / "rom" / "angeliclayer.gba"
MAGIC = b"ns\xff\xff"


def main():
    d = ROM.read_bytes()
    pos = 0
    rows = []
    while True:
        i = d.find(MAGIC, pos)
        if i < 0:
            break
        pos = i + 1
        if i + 32 > len(d):
            continue
        hdr_size, ver, comp, decomp = struct.unpack_from("<HHII", d, i + 4)
        if hdr_size != 0x20 or ver not in (0, 1, 2):
            continue
        name = d[i + 16:i + 32].split(b"\x00", 1)[0]
        if not name or any(c < 0x20 or c > 0x7E for c in name):
            continue
        data = i + hdr_size
        rows.append((i, name.decode("ascii", "replace"), comp, decomp, data))
    print(f"{len(rows)} entries")
    for i, name, comp, decomp, data in rows:
        print(f"0x{i:06x} {name:20s} comp={comp:8d} decomp={decomp:8d} data=0x{data:06x} end=0x{data + comp:06x}")


if __name__ == "__main__":
    sys.exit(main())
