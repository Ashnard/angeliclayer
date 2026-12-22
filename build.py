"""build.py: assemble build/angeliclayer_en.gba from the clean ROM + script/pages.tsv.

    python -X utf8 build.py              # full build -> build/angeliclayer_en.gba
    python -X utf8 build.py --identity   # unpack+repack with no edits -> build/identity.gba (must equal the ROM)
    python -X utf8 build.py --proof      # one English page -> build/proof.gba
    python -X utf8 build.py --qol        # full build, plus build/angeliclayer_en_qol.gba with tools/qol.py applied
    python -X utf8 build.py --lang es    # Latin American Spanish, script/es/ -> build/angeliclayer_es.gba (--qol works too)

Checks the dump against rom.sha1 first. Units whose English fits the original byte budget stay in place (zero-padded);
longer ones are appended in free space (0x5FC018+) and every u32 pointer to the old address is rewritten.
Also writes build/strings.tsv (page id -> final unit address) for text coverage.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "tools"))
import textcodec as tc  # noqa: E402
import lang  # noqa: E402
import check_rom  # noqa: E402
import nsarchive  # noqa: E402
import vwf  # noqa: E402
import menutext  # noqa: E402
import qol  # noqa: E402

KEEP_JP = ROOT / "script" / "keep_jp.txt"  # rows that must stay as in the ROM (lookup tables)
ROM = ROOT / "rom" / "angeliclayer.gba"
SCRIPT = ROOT / "script" / "pages.tsv"
BUILD = ROOT / "build"
OUT = BUILD / "angeliclayer_en.gba"
FREE_START = 0x5FC018
ARCHIVE_START = 0x3B2685  # ns archive: never patch words at/after this offset
ROM_SIZE = 0x800000
PROOF_PAGE = "[v$d4][f1]MISAKI: Phew![n]I made it!"


def pointer_slots(d: bytes, target: int) -> list[int]:
    want = struct.pack("<I", 0x08000000 | target)
    hits, pos = [], 0
    while True:
        i = d.find(want, pos)
        if i < 0:
            return hits
        if i % 4 == 0 and i < ARCHIVE_START:
            hits.append(i)
        pos = i + 1


def load_pages() -> dict[str, list[dict]]:
    units: dict[str, list[dict]] = {}
    if not SCRIPT.exists():
        return units
    with open(SCRIPT, encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE):
            units.setdefault(row["unit"], []).append(row)
    if lang.spanish():
        with open(lang.text_file(SCRIPT), encoding="utf-8", newline="") as f:
            spanish = {r["id"]: r["es"] for r in csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE)}
        for row in (r for rows in units.values() for r in rows):
            row["en"] = spanish.pop(row["id"], "")  # a missing page counts as untranslated
        if spanish:
            sys.exit(f"{lang.text_file(SCRIPT)}: unknown pages {sorted(spanish)[:5]}")
    return units


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument("--identity", action="store_true", help="repack with no edits for the byte-identical test")
    mode.add_argument("--markers", action="store_true", help="marker build: every Japanese page becomes 'ID <unit> <page>'")
    mode.add_argument("--proof", action="store_true", help="only Misaki's first page in English")
    mode.add_argument("--qol", action="store_true",
                      help="also write <output>_qol.gba: faster battle menus and fades, smooth walking, hold B to run")
    ap.add_argument("--out", type=Path, help="output ROM path")
    ap.add_argument("--lang", choices=("en", "es"), default="en", help="es: Latin American Spanish, from script/es/")
    a = ap.parse_args(argv)
    lang.LANG = a.lang
    if a.proof and lang.spanish():
        ap.error("--proof is English only")

    check_rom.check()
    orig = ROM.read_bytes()
    d = bytearray(orig)
    units_script = {} if a.proof else load_pages()
    BUILD.mkdir(exist_ok=True)
    if a.out:
        out_path = a.out
    elif a.identity:
        out_path = BUILD / "identity.gba"
    elif a.markers:
        out_path = BUILD / "angeliclayer_markers.gba"
    elif a.proof:
        out_path = BUILD / "proof.gba"
    else:
        out_path = OUT.with_name("angeliclayer_es.gba") if lang.spanish() else OUT
    JP_DISPLAY = re.compile(r"[\u3001-\u30ff\u3400-\u9fff\uff01-\uff60]")

    # discover units from the original ROM
    sys.path.insert(0, str(ROOT / "tools"))
    import extract  # noqa: E402
    scanned = extract.scan_units(orig)
    by_addr = {f"u{off:06x}": (off, raw, text) for off, raw, text in scanned}

    cursor = FREE_START
    layout = {}
    relocations = 0
    inplace = 0
    strings = []
    missing_en = 0
    keep = {line.split()[0] for line in KEEP_JP.read_text(encoding="utf-8").splitlines()
            if line.strip() and not line.startswith("#")}

    for uid, (off, raw, text) in sorted(by_addr.items()):
        orig_pages = [tc.to_script(p) for p in tc.split_pages(text)]
        rows = units_script.get(uid)
        if rows is None:
            rows = [{"id": f"{uid}_{i:02d}", "jp": p, "en": ""} for i, p in enumerate(orig_pages)]
        if a.proof and uid == "u0452a8":
            rows[0]["en"] = PROOF_PAGE
        if [r["jp"] for r in rows] != orig_pages:
            sys.exit(f"{uid}: script/pages.tsv JP differs from the ROM (re-run tools/extract.py?): {rows[0]['jp']!r}")
        for r in rows:
            if r["id"] in keep:
                if r.get("en"):
                    sys.exit(f"{r['id']}: listed in script/keep_jp.txt, must have no English")
            elif not r.get("en") and JP_DISPLAY.search(tc.SCRIPT_TOKEN.sub("", r["jp"])):
                missing_en += 1
        translated = any(r.get("en") for r in rows)
        if a.identity:
            translated = False
            rebuilt = b"%p".join(tc.encode_jp(p) for p in orig_pages) + b"\x00"
        elif translated or a.markers:
            parts = []
            for r in rows:
                en = r.get("en")
                if a.markers and r["id"] not in keep and JP_DISPLAY.search(tc.SCRIPT_TOKEN.sub("", r["jp"])):
                    en = f"ID {uid[1:]} {int(r['page']):02d}"
                if not en and a.markers:
                    en = ""
                if en:
                    prob = tc.page_problem(en)
                    if prob:
                        sys.exit(f"{r['id']}: {prob}")
                    parts.append(tc.encode_en(en))
                else:
                    parts.append(tc.encode_jp(r["jp"]))
            if a.markers:
                translated = b"%p".join(parts) != b"%p".join(tc.encode_jp(r["jp"]) for r in rows)
            rebuilt = b"%p".join(parts) + b"\x00"
        else:
            rebuilt = raw + b"\x00"
        cap = len(raw) + 1
        if len(rebuilt) <= cap:
            if translated or a.identity:
                d[off:off + cap] = rebuilt + b"\x00" * (cap - len(rebuilt))
            final = off
            if translated:
                inplace += 1
        else:
            final = (cursor + 3) & ~3
            if final + len(rebuilt) > ROM_SIZE:
                sys.exit("out of free space in the ROM tail")
            d[final:final + len(rebuilt)] = rebuilt
            cursor = final + len(rebuilt)
            slots = pointer_slots(orig, off)
            if not slots:
                sys.exit(f"{uid}: needs relocation but no pointer slots found")
            for s in slots:
                struct.pack_into("<I", d, s, 0x08000000 | final)
            relocations += 1
        layout[uid] = {"orig": off, "addr": final, "len": len(rebuilt) - 1, "cap": cap, "translated": translated}
        for i, r in enumerate(rows):
            strings.append(f"{r['id']}\t{final:06x}")

    if a.identity:
        if bytes(d) != orig:
            diff = [i for i in range(len(orig)) if d[i] != orig[i]]
            sys.exit(f"identity build differs from the original at {len(diff)} bytes, first 0x{diff[0]:x}")
        out_path.write_bytes(d)
        print(f"identity ok: {out_path.relative_to(ROOT)} is byte-identical ({hashlib.sha1(d).hexdigest()})")
        return 0

    if a.proof:
        # The verified opening pointer and the relocated unit are the only permitted edits.
        start = 0x452A8
        slot = 0x165E4
        end = orig.index(b"\0", start) + 1
        rest = orig[orig.index(b"%p", start, end):end]
        message = tc.encode_en(PROOF_PAGE) + rest
        expected = bytearray(orig)
        struct.pack_into("<I", expected, slot, 0x08000000 | FREE_START)
        expected[FREE_START:FREE_START + len(message)] = message
        if d != expected:
            sys.exit("proof differs outside the opening page or its verified relocation")
        out_path.write_bytes(vwf.apply(bytes(d)))
        print(f"one-page proof: {out_path} ({hashlib.sha1(out_path.read_bytes()).hexdigest()})")
        return 0

    if not a.identity:
        d = bytearray(menutext.apply(vwf.apply(bytes(d))))
    if not (a.identity or a.proof or a.markers):
        import gfx_battle  # noqa: E402
        import gfx_pause  # noqa: E402
        import gfx_screens  # noqa: E402
        import gfx_title  # noqa: E402
        mods = gfx_title.replacements(orig)
        mods.update(gfx_pause.replacements(orig))
        mods.update(gfx_battle.replacements(orig))
        mods.update(gfx_screens.replacements(orig))
        d, gfx_stats = nsarchive.replace_entries(bytes(d), mods)
        d = bytearray(d)
        pack = ", ".join(f"{k}:{v[0]}/{v[1]}" for k, v in sorted(gfx_stats.items()))
        print(f"graphics: {pack}")
    out_path.write_bytes(d)
    tag = "_es" if lang.spanish() else ""
    (BUILD / f"layout{tag}.json").write_text(json.dumps(layout, indent=1) + "\n", encoding="utf-8")
    (BUILD / f"strings{tag}.tsv").write_text("\n".join(strings) + "\n", encoding="utf-8", newline="\n")
    print(f"built {out_path.relative_to(ROOT)}: {inplace} in place, {relocations} relocated, {missing_en} pages untranslated")
    if a.qol:
        qol_path = out_path.with_name(out_path.stem + "_qol.gba")
        qol_path.write_bytes(qol.apply(bytes(d)))
        print(f"built {qol_path}: the same ROM with the optional speed changes")
    return 0


if __name__ == "__main__":
    sys.exit(main())
