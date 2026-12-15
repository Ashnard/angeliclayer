"""nsarchive.py: read the Epoch `ns` resource archive in the Angelic Layer GBA ROM and decompress entries.

Format (verified against loader at 0x08014638/0x08014654 and roundtrip sizes on real entries):
  entry header 0x20 bytes: magic 'n','s',0xFF,0xFF; u16 header size (0x20); u16 version; u32 compressed size;
  u32 decompressed size; 16-byte NUL-padded ASCII name; then compressed payload.
  Decompression is a bit-stream LZSS (bits MSB first):
    1                     -> literal byte (read byte-aligned from payload)
    0 1                   -> 16-bit LE word: length=(w&0xF)+3, distance=(w>>4)+1
    0 0 b3 b4             -> length=2 + b3*2 + b4, distance=next_byte()+1
  The payload is consumed exactly (compressed size); output length equals decompressed size.

Usage:
  python -X utf8 tools/nsarchive.py list
  python -X utf8 tools/nsarchive.py extract work/ns [NAME ...]   (default: op_* title_sp* fld_msg*)
  python -X utf8 tools/nsarchive.py decompress NAME OUT
"""
from __future__ import annotations

import argparse
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ROM = ROOT / "rom" / "angeliclayer.gba"
MAGIC = b"ns\xff\xff"


def entries(d: bytes):
    pos = 0
    while True:
        i = d.find(MAGIC, pos)
        if i < 0:
            return
        pos = i + 1
        if i + 0x20 > len(d):
            continue
        hs, ver, comp, decomp = struct.unpack_from("<HHII", d, i + 4)
        if hs != 0x20 or ver not in (0, 1, 2):
            continue
        raw = d[i + 16:i + 32].split(b"\x00", 1)[0]
        if not raw or any(c < 0x20 or c > 0x7E for c in raw):
            continue
        yield i, raw.decode("ascii"), comp, decomp, i + 0x20


def decompress(data: bytes, decomp_size: int) -> bytes:
    pos = 0
    bitbyte = 0
    bits = 0
    out = bytearray()

    def next_byte() -> int:
        nonlocal pos
        if pos >= len(data):
            raise ValueError("compressed stream ran out")
        b = data[pos]
        pos += 1
        return b

    def next_bit() -> int:
        nonlocal bitbyte, bits
        if bits == 0:
            bitbyte = next_byte()
            bits = 8
        bits -= 1
        return (bitbyte >> bits) & 1

    while len(out) < decomp_size:
        if next_bit():
            out.append(next_byte())
            continue
        if next_bit():
            w = next_byte() | (next_byte() << 8)
            length = (w & 0xF) + 3
            dist = (w >> 4) + 1
        else:
            b3 = next_bit()
            b4 = next_bit()
            length = 2 + (2 if b3 else 0) + (1 if b4 else 0)
            dist = next_byte() + 1
        if dist > len(out):
            raise ValueError(f"bad distance {dist} at output {len(out)}")
        src = len(out) - dist
        for k in range(length):
            out.append(out[src + k])
    return bytes(out)


def compress(data: bytes) -> bytes:
    """LZSS encoder for this codec: optimal parse (DP over bit cost), roundtrip-verified."""
    n = len(data)
    from collections import defaultdict
    pos_by_key = defaultdict(list)
    for k in range(n - 2):
        pos_by_key[data[k:k + 3]].append(k)

    INF = 10 ** 18
    cost = [INF] * (n + 1)
    choice = [None] * (n + 1)
    cost[n] = 0
    for i in range(n - 1, -1, -1):
        # literal
        best = 9 + cost[i + 1]  # 8 payload bits + 1 control bit
        ch = ("lit", 1, 0)
        if i + 1 < n and data[i:i + 3] in pos_by_key:
            cands = [p for p in pos_by_key[data[i:i + 3]] if p < i and p >= i - 4096]
            # dedupe and prefer nearest distances up to 256; cap candidates per i
            if len(cands) > 96:
                cands = cands[-96:]
            seen = set()
            for j in cands:
                dist = i - j
                if dist in seen:
                    continue
                seen.add(dist)
                l = 0
                while l < 18 and i + l < n and data[j + l] == data[i + l]:
                    l += 1
                for L in range(3, l + 1):
                    c = 18 + cost[i + L]  # 16 payload + 2 control
                    if c < best:
                        best, ch = c, ("long", L, dist)
        # short matches (length 2..5, distance 1..256)
        for L in range(5, 1, -1):
            if i + L > n:
                continue
            found = None
            for j in range(i - 1, max(-1, i - 256) - 1, -1):
                if data[j:j + L] == data[i:i + L]:
                    found = i - j
                    break
            if found:
                c = 12 + cost[i + L]  # 8 payload + 4 control
                if c < best:
                    best, ch = c, ("short", L, found)
        cost[i] = best
        choice[i] = ch

    stream = bytearray()
    ctrl_pos = None
    bits_used = 8

    def emit_bits(bits: str) -> None:
        nonlocal ctrl_pos, bits_used
        for bit in bits:
            if ctrl_pos is None or bits_used == 8:
                stream.append(0)
                ctrl_pos = len(stream) - 1
                bits_used = 0
            if bit == "1":
                stream[ctrl_pos] |= 1 << (7 - bits_used)
            bits_used += 1

    i = 0
    while i < n:
        kind, L, dist = choice[i]
        if kind == "lit":
            emit_bits("1")
            stream.append(data[i])
            i += 1
        elif kind == "long":
            emit_bits("01")
            w = ((dist - 1) << 4) | (L - 3)
            stream.append(w & 0xFF)
            stream.append((w >> 8) & 0xFF)
            i += L
        else:
            emit_bits("00" + ("1" if (L - 2) & 2 else "0") + ("1" if (L - 2) & 1 else "0"))
            stream.append(dist - 1)
            i += L
    return bytes(stream)


def replace_entry(rom: bytes, name: str, raw: bytes) -> tuple[bytes, int, int]:
    """Replace one archive entry in place if the new compressed payload fits its original slot.

    Returns (new_rom_bytes, new_comp_size, original_slot_size). Raises ValueError if it does not fit."""
    for i, nm, comp, decomp, data in entries(rom):
        if nm != name:
            continue
        packed = compress(raw)
        if len(packed) > comp:
            raise ValueError(f"{name}: compressed {len(packed)} > original slot {comp} bytes; cannot grow archive in place")
        out = bytearray(rom)
        struct.pack_into("<II", out, i + 8, comp, len(raw))  # keep slot size, update decompressed size
        out[data:data + comp] = packed + b"\x00" * (comp - len(packed))
        check = decompress(out[data:data + comp], len(raw))
        if check != raw:
            raise ValueError(f"{name}: internal roundtrip failed")
        return bytes(out), len(packed), comp
    raise KeyError(name)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("list")
    p.add_argument("--grep", default="")
    p = sub.add_parser("extract")
    p.add_argument("out", type=Path)
    p.add_argument("names", nargs="*")
    p = sub.add_parser("decompress")
    p.add_argument("name")
    p.add_argument("out", type=Path)
    p = sub.add_parser("replace")
    p.add_argument("name")
    p.add_argument("raw", type=Path)
    p.add_argument("out", type=Path)
    p.add_argument("--rom", type=Path, default=ROM)
    a = ap.parse_args(argv)
    d = ROM.read_bytes()
    ents = list(entries(d))
    if a.cmd == "list":
        for i, name, comp, decomp, data in ents:
            if not a.grep or a.grep in name:
                print(f"0x{i:06x} {name:20s} comp={comp:7d} decomp={decomp:7d} data=0x{data:06x}")
        print(f"{len(ents)} entries")
        return 0
    if a.cmd == "replace":
        rom = a.rom.read_bytes()
        try:
            newrom, ncomp, slot = replace_entry(rom, a.name, a.raw.read_bytes())
        except (ValueError, KeyError) as e:
            sys.exit(str(e))
        a.out.write_bytes(newrom)
        print(f"{a.name}: replaced in place, compressed {ncomp}/{slot} slot bytes -> {a.out}")
        return 0
    if a.cmd == "decompress":
        for i, name, comp, decomp, data in ents:
            if name == a.name:
                raw = decompress(d[data:data + comp], decomp)
                a.out.write_bytes(raw)
                print(f"{name}: {len(raw)} bytes -> {a.out}")
                return 0
        sys.exit(f"entry {a.name} not found")
    names = a.names or [n for _, n, _, _, _ in ents if n.startswith(("op_", "title_sp")) or n.startswith("fld_msg")]
    a.out.mkdir(parents=True, exist_ok=True)
    want = set(names)
    done = 0
    for i, name, comp, decomp, data in ents:
        if name in want:
            raw = decompress(d[data:data + comp], decomp)
            (a.out / name).write_bytes(raw)
            done += 1
    print(f"extracted {done} entries to {a.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
