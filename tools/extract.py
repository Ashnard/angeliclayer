"""extract.py: dump Angelic Layer text units from the clean ROM into script/pages.tsv.

    python -X utf8 tools/extract.py [--force]

Scans 0x3c000-0x7c000 for NUL-terminated cp932 units that start at a 4-aligned u32 pointer target and contain
Japanese (or start with a % control token), splits each unit into %p pages and writes one row per page:
    id  unit  page  speaker  box  max  jp  en
id = u<6 hex addr>_<2-digit page>. Existing English is preserved unless --force.
"""
from __future__ import annotations

import argparse
import csv
import re
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import textcodec as tc  # noqa: E402

ROM = ROOT / "rom" / "angeliclayer.gba"
OUT = ROOT / "script" / "pages.tsv"
LO, HI = 0x3C000, 0x7C000
EXTRA = (0x443EC, 0x449AC)  # drawn strings that follow binary data, not a NUL, so the scan steps over them
FIELDS = ["id", "unit", "page", "speaker", "box", "max", "jp", "en"]
JP = re.compile(r"[\u3040-\u30ff\u4e00-\u9fff]")
SPEAKER = re.compile(r"^\s*([^\s：:]{1,10})：")


def pointer_targets(d: bytes) -> dict[int, list[int]]:
    refs: dict[int, list[int]] = {}
    for i in range(0, len(d) - 3, 4):
        v = struct.unpack_from("<I", d, i)[0]
        if 0x08000000 <= v < 0x08000000 + len(d):
            refs.setdefault(v - 0x08000000, []).append(i)
    return refs


def scan_units(d: bytes) -> list[tuple[int, bytes, str]]:
    """All text units in address order: (offset, raw bytes without NUL, cp932 text)."""
    refs = pointer_targets(d)
    units = []
    pos = 0
    while pos < HI:
        z = d.find(b"\x00", pos, HI)
        if z < 0:
            break
        raw = d[pos:z]
        if raw and pos >= LO and pos in refs:
            try:
                t = raw.decode("cp932")
            except UnicodeDecodeError:
                t = None
            if t and (JP.search(t) or t.startswith("%")) and not any(ord(c) < 0x20 for c in t):
                units.append((pos, raw, t))
        pos = z + 1
    for off in EXTRA:
        raw = d[off:d.index(b"\x00", off)]
        units.append((off, raw, raw.decode("cp932")))
    return sorted(units)


def speak(page: str) -> str:
    plain = tc.SCRIPT_TOKEN.sub("", page)
    m = SPEAKER.match(plain)
    return m.group(1) if m else ""


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--force", action="store_true", help="overwrite script/pages.tsv (drops English)")
    a = ap.parse_args(argv)
    d = ROM.read_bytes()
    old_en = {}
    if OUT.exists() and not a.force:
        with open(OUT, encoding="utf-8", newline="") as f:
            for row in csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE):
                if row.get("en"):
                    old_en[row["id"]] = row["en"]
    rows = []
    units = scan_units(d)
    for off, raw, text in units:
        uid = f"u{off:06x}"
        pages = tc.split_pages(text)
        for i, page in enumerate(pages):
            pid = f"{uid}_{i:02d}"
            jp = tc.to_script(page)
            rows.append({"id": pid, "unit": uid, "page": str(i), "speaker": speak(jp),
                         "box": "story", "max": "22", "jp": jp, "en": old_en.get(pid, "")})
    OUT.parent.mkdir(parents=True, exist_ok=True)
    tmp = OUT.with_suffix(".tmp")  # a crash part-way must not truncate the translated script
    with open(tmp, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, FIELDS, delimiter="\t", quoting=csv.QUOTE_NONE, quotechar=None, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    tmp.replace(OUT)
    print(f"{len(units)} units, {len(rows)} pages -> {OUT.relative_to(ROOT)} ({sum(len(r['jp'].encode('cp932')) for r in rows):,} jp bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
