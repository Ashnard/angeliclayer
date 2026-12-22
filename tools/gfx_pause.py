"""Redraw the field pause menu and Angel-management submenu graphics in English.

Assets patched:
- fld_win.acg/.asc: pause menu labels (Angel / Save / Setup / Hints).
- al_kanri.acg + al_kanri.acl maps al_kanri, al_kanr2, al_kanr3, al_state,
  al_para, al_moju, al_moju2, al_chan, al_type: Angel command menus and subscreens.
- al_soubi.acg + al_kanri.acl maps al_soubi, al_bougu, al_item: equipment screens.
- al_name.acg/.acl maps al_name, al_name2: name-entry mode/confirm labels only
  (the kana/Latin key glyphs are input characters and stay as they are).
- al_kansp.acg and al_namsp.acg: the pre-rendered yes/no confirmation dialog
  ("Is this OK?"), shared by the module and name-entry screens.

Static Japanese labels are redrawn with the small pixel fonts in tools/pixelfont.py.
Dynamic text fields (names, stats, values) are left in their original map cells/tiles.
Existing tile data is never renumbered or overwritten: changed cells either reuse an
original tile with the same pixels or get a fresh tile id in a free slot.
"""
from __future__ import annotations

import argparse
import csv
import struct
import sys
from collections import Counter
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import lang  # noqa: E402
import nsarchive  # noqa: E402
import pixelfont  # noqa: E402

ROM = ROOT / "rom" / "angeliclayer.gba"
OUT = ROOT / "work" / "gfx" / "pause"

GROUPS = {
    "al_kanri": {
        "acg": "al_kanri.acg", "pal": "al_kanri.acl", "dynamic_min": 896,
        "maps": ["al_kanri", "al_kanr2", "al_kanr3", "al_state", "al_para",
                 "al_moju", "al_moju2", "al_chan", "al_type"],
    },
    "al_soubi": {
        "acg": "al_soubi.acg", "pal": "al_kanri.acl", "dynamic_min": 896,
        "maps": ["al_soubi", "al_bougu", "al_item"],
    },
    "al_name": {
        # al_name2 stores its katakana key glyphs in tiles 896-1017, so all of
        # this bank is static artwork.
        "acg": "al_name.acg", "pal": "al_name.acl", "dynamic_min": 1024,
        "maps": ["al_name", "al_name2"],
    },
    "fld_win": {
        "acg": "fld_win.acg", "pal": "fld_win.acl", "dynamic_min": 192,
        "maps": ["fld_win"],
    },
}

# (map, pair_row, draw_x, clear_x0, clear_x1, max_x, text, compact)
# pair_row r means the label sits in the 16-px cell pair at map rows r and r+1.
EDITS = [
    # ---- fld_win: pause menu labels (x16..~43 of the 48px window) ----
    ("fld_win", 0, 16, 15, 32, 45, "Angel", False),
    ("fld_win", 2, 16, 15, 40, 45, "Save", False),
    ("fld_win", 4, 16, 15, 40, 45, "Setup", False),
    ("fld_win", 6, 16, 15, 40, 45, "Hints", False),

    # ---- al_kanri: 3..6-item Angel command menu ----
    ("al_kanri", 1, 8, 8, 103, 112, "Choose a command", False),
    ("al_kanri", 4, 16, 16, 79, 112, "View Status", False),
    ("al_kanri", 6, 16, 16, 103, 136, "Items / Armor", False),
    ("al_kanri", 8, 16, 16, 71, 136, "Manage Modules", False),
    ("al_kanr2", 1, 8, 8, 103, 112, "Choose a command", False),
    ("al_kanr2", 4, 16, 16, 79, 136, "View Status", False),
    ("al_kanr2", 6, 16, 16, 103, 136, "Items / Armor", False),
    ("al_kanr2", 8, 16, 16, 71, 136, "Manage Modules", False),
    ("al_kanr2", 10, 16, 16, 71, 136, "Switch Angel", False),
    ("al_kanr2", 17, 16, 15, 37, 40, "ANGEL:", True),
    ("al_kanr3", 1, 8, 8, 103, 112, "Choose a command", False),
    ("al_kanr3", 4, 16, 16, 79, 136, "View Status", False),
    ("al_kanr3", 6, 16, 16, 103, 136, "Items / Armor", False),
    ("al_kanr3", 8, 16, 16, 71, 136, "Manage Modules", False),
    ("al_kanr3", 10, 16, 16, 71, 136, "Switch Angel", False),
    ("al_kanr3", 12, 16, 16, 95, 136, "Name / Entry", False),
    ("al_kanr3", 14, 16, 16, 71, 136, "Edit Parameters", False),
    ("al_kanr3", 17, 16, 15, 37, 40, "ANGEL:", True),

    # ---- al_state: Angel status screen ----
    ("al_state", 1, 8, 8, 37, 40, "Angel:", False),
    ("al_state", 4, 8, 8, 55, 56, "Misaki:LV", False),
    ("al_state", 10, 6, 8, 23, 24, "HAND", True),
    ("al_state", 10, 56, 56, 72, 72, "DEF", True),
    ("al_state", 10, 104, 104, 120, 120, "EVA", True),
    ("al_state", 12, 6, 8, 23, 24, "FOOT", True),
    ("al_state", 12, 56, 56, 71, 72, "ACC", True),
    ("al_state", 12, 104, 104, 119, 120, "POT", True),
    ("al_state", 14, 8, 8, 78, 80, "Angel Points", False),

    # ---- al_para: parameter editor ----
    ("al_para", 1, 8, 8, 119, 120, "Set Parameters", False),
    ("al_para", 6, 6, 8, 23, 24, "HAND", True),
    ("al_para", 6, 56, 56, 72, 72, "DEF", True),
    ("al_para", 6, 104, 104, 120, 120, "EVA", True),
    ("al_para", 8, 6, 8, 23, 24, "FOOT", True),
    ("al_para", 8, 56, 56, 71, 72, "ACC", True),
    ("al_para", 8, 104, 104, 119, 120, "POT", True),
    ("al_para", 12, 16, 15, 39, 40, "LIGHT", True),
    ("al_para", 12, 81, 80, 104, 105, "HEAVY", True),
    ("al_para", 14, 16, 15, 39, 40, "ATTACK", True),
    ("al_para", 14, 81, 80, 104, 105, "GUARD", True),
    ("al_para", 16, 16, 15, 39, 40, "HAND", True),
    ("al_para", 16, 81, 80, 103, 105, "FOOT", True),

    # ---- al_moju / al_moju2: modules ----
    ("al_moju", 0, 9, 8, 111, 112, "Equip Modules", False),
    ("al_moju2", 3, 8, 8, 103, 104, "CONCENTRATION COST", True),
    ("al_moju2", 5, 8, 8, 23, 24, "ATK", True),
    ("al_moju2", 7, 8, 8, 23, 24, "ACC", True),
    ("al_moju2", 9, 8, 8, 23, 24, "POT", True),
    ("al_moju2", 11, 8, 8, 23, 24, "ATTR", True),

    # ---- al_chan: switch Angel ----
    ("al_chan", 4, 16, 15, 37, 40, "ANGEL:", True),
    ("al_chan", 6, 16, 15, 37, 40, "ANGEL:", True),

    # ---- al_type: Angel design ----
    ("al_type", 1, 8, 8, 127, 128, "Choose Angel Design", False),
    ("al_type", 4, 16, 16, 87, 88, "Head: TYPE", False),
    ("al_type", 6, 16, 16, 87, 88, "Color: TYPE", False),
    ("al_type", 17, 16, 15, 37, 40, "ANGEL:", True),

    # ---- al_soubi group: equipment menus ----
    ("al_soubi", 1, 8, 8, 119, 140, "Equip Items and Armor", False),
    ("al_soubi", 13, 8, 8, 87, 140, "What will you equip?", False),
    ("al_soubi", 15, 24, 24, 39, 140, "Armor", False),
    ("al_soubi", 17, 24, 24, 55, 140, "Item", False),
    ("al_bougu", 1, 8, 8, 95, 112, "Which Armor?", False),
    ("al_item", 1, 8, 8, 111, 112, "Which Item?", False),
]
for m in ("al_soubi", "al_bougu", "al_item"):
    for r, word in ((2, "HAND"), (4, "FOOT"), (6, "DEF"), (8, "ACC"), (10, "EVA"), (12, "POT")):
        x0 = 150 if word in ("HAND", "FOOT") else 152
        EDITS.append((m, r, x0, 152, 168, 168, word, True))

# ---- al_name/al_name2: mode toggle and confirm labels only (keys are input chars) ----
for m, mode in (("al_name", "KATAKANA"), ("al_name2", "HIRAGANA")):
    EDITS.append((m, 15, 192, 192, 223, 223, mode, True))
    EDITS.append((m, 17, 208, 207, 223, 224, "OK", False))

# Pre-rendered yes/no dialog boxes: 11 tiles wide x 2 tiles tall; the inner
# 9 glyph tiles carry the old Japanese question in tall glyphs.
# (acg, top glyph tile id, bottom glyph tile id)
CONFIRM_BANKS = [
    ("al_kansp.acg", 193, 225),
    ("al_namsp.acg", 169, 201),
]
# (map, row, draw_x, clear_x0, clear_x1, max_x, text): spare map rows holding only the top 8 px of a label.
# Until Misaki has an Angel, the pause menu starts at "Save" and the game takes its top row from fld_win row 8.
HALF_EDITS = [("fld_win", 8, 16, 15, 40, 45, "Save")]
CONFIRM_TEXT = "Is this OK?"
# Spanish labels: the English text above -> the Spanish one, and "narrow" where only 4 px letters fit
SPANISH = ROOT / "script" / "es" / "pause_gfx.tsv"


def labels() -> dict[str, tuple[str, bool]]:
    """English label -> (label in the current language, drawn in narrow letters)."""
    if not lang.spanish():
        return {}
    with open(SPANISH, encoding="utf-8", newline="") as f:
        return {r["en"]: (r["es"], r["style"] == "narrow")
                for r in csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE)}


# The same box is also an OBJ sprite in the matching .fnt tile sheet: the
# frame stores 11x2 cells as 16px-high strips (top row then bottom row per
# object), with this cell order for 22 tiles starting at CONFIRM_FNT_START.
CONFIRM_FNT_START = {"al_kansp.acg": 169, "al_namsp.acg": 108}
CONFIRM_FNT_ORDER = [
    (0, 0), (0, 1), (0, 2), (0, 3), (1, 0), (1, 1), (1, 2), (1, 3),
    (0, 4), (0, 5), (0, 6), (0, 7), (1, 4), (1, 5), (1, 6), (1, 7),
    (0, 8), (0, 9), (1, 8), (1, 9), (0, 10), (1, 10),
]


def get_block(rom: bytes, name: str) -> bytes:
    for _, nm, comp, decomp, data in nsarchive.entries(rom):
        if nm == name:
            raw = nsarchive.decompress(rom[data:data + comp], decomp)
            if len(raw) != decomp:
                raise ValueError(f"{name}: decoded {len(raw)} != {decomp}")
            return raw
    raise KeyError(name)


def palette_from_acl(acl: bytes, count: int = 256):
    cols = []
    for i in range(count):
        if 2 * i + 1 < len(acl):
            v = struct.unpack_from("<H", acl, 2 * i)[0]
            cols.append(((v & 31) * 8, ((v >> 5) & 31) * 8, ((v >> 10) & 31) * 8))
        else:
            cols.append((0, 0, 0))
    return cols


class Cell:
    __slots__ = ("px", "pal", "dynamic", "orig_entry", "dirty")

    def __init__(self, px, pal, dynamic, orig_entry):
        self.px = px
        self.pal = pal
        self.dynamic = dynamic
        self.orig_entry = orig_entry
        self.dirty = False


class Screen:
    def __init__(self, name: str, asc: bytes, acg: bytes, dynamic_min: int):
        self.name = name
        self.cells = [[None] * 32 for _ in range(32)]
        entries = [e for (e,) in struct.iter_unpack("<H", asc)]
        for r in range(32):
            for c in range(32):
                e = entries[r * 32 + c]
                t, pal = e & 0x3FF, (e >> 12) & 15
                hf, vf = bool(e & 0x400), bool(e & 0x800)
                dynamic = t >= dynamic_min
                if dynamic:
                    self.cells[r][c] = Cell(None, pal, True, e)
                    continue
                raw = acg[t * 32:(t + 1) * 32]
                px = bytearray(64)
                for i in range(64):
                    px[i] = (raw[i // 2] >> (4 * (i & 1))) & 15
                if hf or vf:
                    out = bytearray(64)
                    for y in range(8):
                        for x in range(8):
                            sx, sy = (7 - x if hf else x), (7 - y if vf else y)
                            out[y * 8 + x] = px[sy * 8 + sx]
                    px = out
                self.cells[r][c] = Cell(px, pal, False, e)

    def cell_at(self, x: int, y: int) -> Cell:
        return self.cells[y // 8][x // 8]

    def edit(self, r: int, x0: int, cx0: int, cx1: int, max_x: int, text: str, compact: bool,
             half: bool = False, narrow: bool = False):
        """Replace one label; half: only its top 8 px, which is all that map row r shows."""
        rows, width = pixelfont.narrow_bitmap(text) if narrow else pixelfont.text_bitmap(text, compact)
        if x0 + width > max_x:
            raise ValueError(f"{self.name}: {text!r} width {width} exceeds {max_x - x0} (x0={x0})")
        y_band0, y_band1 = r * 8 + 3, r * 8 + (7 if half else 12)
        # detect background and ink indices from the old glyph
        counts = Counter()
        for y in range(y_band0, y_band1 + 1):
            for x in range(cx0, cx1 + 1):
                cell = self.cell_at(x, y)
                if cell.dynamic:
                    raise ValueError(f"{self.name}: edit rectangle touches dynamic cell at x={x},y={y}")
                counts[cell.px[(y % 8) * 8 + (x % 8)]] += 1
        bg = 15
        inks = [(n, v) for v, n in counts.items() if v != bg]
        ink = max(inks)[1] if inks else 14
        # clear old glyph band
        for y in range(y_band0, y_band1 + 1):
            for x in range(cx0, cx1 + 1):
                cell = self.cell_at(x, y)
                off = (y % 8) * 8 + (x % 8)
                if cell.px[off] != bg:
                    cell.px[off] = bg
                    cell.dirty = True
        # draw new text
        top = r * 8 + (3 if narrow else 10 - len(rows) if compact else 12 - len(rows))  # taller with an accent
        for yy, row in enumerate(rows):
            for xx, bit in enumerate(row):
                if not bit:
                    continue
                gx, gy = x0 + xx, top + yy
                if half and gy > y_band1:
                    continue
                cell = self.cell_at(gx, gy)
                if cell.dynamic:
                    raise ValueError(f"{self.name}: {text!r} draws into dynamic cell at x={gx},y={gy}")
                off = (gy % 8) * 8 + (gx % 8)
                if cell.px[off] != ink:
                    cell.px[off] = ink
                    cell.dirty = True
        return width, ink, bg

    def render(self, pal256):
        im = Image.new("RGB", (256, 256), (0, 0, 0))
        px = im.load()
        for r in range(32):
            for c in range(32):
                cell = self.cells[r][c]
                if cell.dynamic or cell.px is None:
                    for yy in range(8):
                        for xx in range(8):
                            px[c * 8 + xx, r * 8 + yy] = (40, 40, 40)
                    continue
                base = cell.pal << 4
                for yy in range(8):
                    for xx in range(8):
                        idx = cell.px[yy * 8 + xx]
                        px[c * 8 + xx, r * 8 + yy] = pal256[(base + idx) & 255]
        return im


def encode_gba4(px: bytes) -> bytes:
    return bytes((px[i] & 15) | ((px[i + 1] & 15) << 4) for i in range(0, 64, 2))


def build(rom: bytes, verbose: bool = True):
    """Return (modified blocks dict, list of Screen previews)."""
    mods = {}
    previews = []
    local = labels()
    if local and (missing := ({e[6] for e in EDITS} | {CONFIRM_TEXT}) ^ local.keys()):
        raise ValueError(f"{SPANISH.name}: labels do not match: {sorted(missing)}")
    for gname, g in GROUPS.items():
        acg = get_block(rom, g["acg"])
        maps = {}
        for m in g["maps"]:
            asc = get_block(rom, m + ".asc")
            maps[m] = Screen(m, asc, acg, g["dynamic_min"])
        # apply edits
        for (m, r, x0, cx0, cx1, max_x, text, compact) in EDITS:
            if m not in maps:
                continue
            text, narrow = local.get(text, (text, False))
            width, ink, bg = maps[m].edit(r, x0, cx0, cx1, max_x, text, compact, narrow=narrow)
            if verbose:
                print(f"{m:9s} r{r:<2d} x{x0:<3d} {width:3d}px ink{ink} bg{bg}  {text!r}")
        for (m, r, x0, cx0, cx1, max_x, text) in HALF_EDITS:
            if m in maps:
                text, narrow = local.get(text, (text, False))
                maps[m].edit(r, x0, cx0, cx1, max_x, text, False, half=True, narrow=narrow)
        # Keep the original tile bank intact.  Unchanged cells keep their original
        # entries (including dynamic placeholder cells >= dynamic_min).  Changed
        # cells reuse an original tile with identical pixels, or take a free id.
        tile_count = len(acg) // 32
        dmin = min(g["dynamic_min"], tile_count)
        orig_pixels = {}
        content_to_tid = {}
        for tid in range(tile_count):
            raw = acg[tid * 32:(tid + 1) * 32]
            px = bytes((raw[i // 2] >> (4 * (i & 1))) & 15 for i in range(64))
            orig_pixels[tid] = px
            if tid < dmin and px not in content_to_tid:
                content_to_tid[px] = tid
        used_orig = set()
        used_keep = set()
        for m in g["maps"]:
            for r in range(32):
                for c in range(32):
                    cell = maps[m].cells[r][c]
                    if cell.dynamic:
                        continue
                    tid = cell.orig_entry & 0x3FF
                    used_orig.add(tid)
                    if not cell.dirty:
                        used_keep.add(tid)
        free_ids = [tid for tid in range(dmin) if tid not in used_orig]
        reclaim_ids = [tid for tid in range(dmin)
                       if tid not in free_ids and tid not in used_keep]
        # Reuse old label tile slots first: the original map never treats ids
        # that were referenced by static art as scratch space, whereas the
        # originally unused ids may be used by the runtime text renderer.
        alloc_ids = reclaim_ids + free_ids
        # Ids in `avail` may still be overwritten with new tile data.  If an
        # existing tile is reused for its pixels, drop it from `avail` so it
        # stays intact.
        avail = set(alloc_ids)
        new_tiles = {}
        overwritten = set()
        new_maps = {}
        for m in g["maps"]:
            scr = maps[m]
            out = bytearray()
            for r in range(32):
                for c in range(32):
                    cell = scr.cells[r][c]
                    if cell.dynamic or not cell.dirty:
                        out += struct.pack("<H", cell.orig_entry)
                        continue
                    key = bytes(cell.px)
                    tid = content_to_tid.get(key)
                    if tid in overwritten:
                        tid = None
                    if tid is not None:
                        avail.discard(tid)
                    if tid is None:
                        tid = new_tiles.get(key)
                    if tid is None:
                        while alloc_ids and alloc_ids[0] not in avail:
                            alloc_ids.pop(0)
                        if not alloc_ids:
                            raise ValueError(f"{gname}: no free static tile slots")
                        tid = alloc_ids.pop(0)
                        avail.discard(tid)
                        overwritten.add(tid)
                        new_tiles[key] = tid
                    out += struct.pack("<H", tid | (cell.pal << 12))
            new_maps[m + ".asc"] = bytes(out)
        bank = bytearray(acg)
        for key, tid in new_tiles.items():
            bank[tid * 32:(tid + 1) * 32] = encode_gba4(key)
        if verbose:
            print(f"{gname}: {len(new_tiles)} new tiles, {len(free_ids)} primary free slots, "
                  f"{len(reclaim_ids)} reclaimed, {len(g['maps'])} maps")
        mods[g["acg"]] = bytes(bank)
        mods.update(new_maps)
        pal = palette_from_acl(get_block(rom, g["pal"]))
        for m in g["maps"]:
            previews.append((m, maps[m], pal))
    # Redraw the standalone confirmation dialog tile strip in place.
    rows, width = pixelfont.text_bitmap(local.get(CONFIRM_TEXT, (CONFIRM_TEXT, False))[0], False)
    if width > 84:
        raise ValueError(f"confirm text too wide: {width}")
    x0 = (88 - width) // 2
    for acg_name, top_id, bot_id in CONFIRM_BANKS:
        bank = bytearray(get_block(rom, acg_name))
        for i in range(9):
            for t in (top_id + i, bot_id + i):
                raw = bank[t * 32:(t + 1) * 32]
                px = [(raw[k // 2] >> (4 * (k & 1))) & 15 for k in range(64)]
                if t < bot_id:
                    y_range = range(2, 8)  # top tile: clear below top border
                else:
                    y_range = range(0, 6)  # bottom tile: clear above bottom border
                for y in y_range:
                    for x in range(8):
                        px[y * 8 + x] = 15
                bank[t * 32:(t + 1) * 32] = encode_gba4(bytes(px))
        for yy, row in enumerate(rows):
            gy = 12 - len(rows) + yy
            for xx, bit in enumerate(row):
                if not bit:
                    continue
                gx = x0 + xx
                if not (8 <= gx < 80 and 2 <= gy < 14):
                    raise ValueError(f"confirm text outside dialog interior at {gx},{gy}")
                local_x = gx - 8
                i, lx = divmod(local_x, 8)
                if gy < 8:
                    t, ly = top_id + i, gy
                else:
                    t, ly = bot_id + i, gy - 8
                raw = bank[t * 32:(t + 1) * 32]
                px = bytearray((raw[k // 2] >> (4 * (k & 1))) & 15 for k in range(64))
                px[ly * 8 + lx] = 14
                bank[t * 32:(t + 1) * 32] = encode_gba4(bytes(px))
        mods[acg_name] = bytes(bank)
        fnt_name = acg_name[:-4] + ".fnt"
        fnt_bank = bytearray(get_block(rom, fnt_name))
        fstart = CONFIRM_FNT_START[acg_name]
        # top_id/bot_id are the glyph tiles (col 1); the border tiles are
        # the neighbouring ids on either side.
        top_border, bot_border = top_id - 1, bot_id - 1
        for n, (row, col) in enumerate(CONFIRM_FNT_ORDER):
            src_t = (top_border if row == 0 else bot_border) + col
            dst_t = fstart + n
            fnt_bank[dst_t * 32:(dst_t + 1) * 32] = bank[src_t * 32:(src_t + 1) * 32]
        mods[fnt_name] = bytes(fnt_bank)
    return mods, previews


def replacements(rom: bytes) -> dict[str, bytes]:
    mods, _ = build(rom, verbose=False)
    return mods


def write_previews(rom: bytes, out_dir: Path, only=None):
    mods, previews = build(rom, verbose=True)
    out_dir.mkdir(parents=True, exist_ok=True)
    for m, scr, pal in previews:
        if only and m not in only:
            continue
        im = scr.render(pal)
        im.save(out_dir / f"{m}.png")
    print(f"previews -> {out_dir}")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--rom", type=Path, default=ROM)
    ap.add_argument("--preview", action="store_true")
    ap.add_argument("--only", nargs="*")
    a = ap.parse_args(argv)
    rom = a.rom.read_bytes()
    if a.preview:
        write_previews(rom, OUT, set(a.only) if a.only else None)
    else:
        mods, _ = build(rom)
        orig = {nm: comp for _, nm, comp, _, _ in nsarchive.entries(rom)}
        for nm in sorted(mods):
            packed = nsarchive.compress(mods[nm])
            old = orig.get(nm, 0)
            print(f"{nm:18s} raw {len(mods[nm]):6d} packed {len(packed):6d} slot {old:6d} {'OK' if len(packed) <= old else 'GROW'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
