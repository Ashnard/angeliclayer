"""Rebuild the graphics reference from the clean dump. See docs/re/graphics.md."""
import argparse
from html import escape
import re
import struct
import sys
from pathlib import Path

import check_rom
import nsarchive

OUT = nsarchive.ROOT / "work" / "survey"


def unpack(rom):
    cursor = 0x3B2685
    blocks = {}
    index = ["name\theader\tslot_bytes\traw_bytes"]
    for at, name, size, length, start in nsarchive.entries(rom):
        if at != cursor or name in blocks or not re.fullmatch(r"[\w-]+\.\w+", name):
            raise ValueError(f"unexpected archive entry {name} at {at:#x}, expected {cursor:#x}")
        cursor = start + size
        raw = nsarchive.decompress(rom[start:cursor], length)
        if len(raw) != length:
            raise ValueError(f"{name}: decoded {len(raw)}, expected {length}")
        blocks[name] = raw
        index.append(f"{name}\t{at:#08x}\t{size}\t{length}")
    if len(blocks) != 1509 or cursor != 0x5FB8B7:
        raise ValueError(f"incomplete archive: {len(blocks)} entries ending at {cursor:#x}")
    return blocks, index


def sources(stem):
    """Candidate BG sources. Keep guesses visible in maps.tsv."""
    art = stem
    if stem == "al_cc":
        art = "al_title"
    elif stem.startswith("opfont"):
        art = "op_font"
    elif stem.startswith("m_"):
        art = stem[:-1]
    elif stem.startswith("btl_con"):
        art = "btl_con"
    elif stem == "al_name2":
        art = "al_name"
    elif stem in ("al_bougu", "al_item"):
        art = "al_soubi"
    elif stem in ("al_kanr2", "al_kanr3", "al_type", "al_chan", "al_moju", "al_moju2", "al_state", "al_para"):
        art = "al_kanri"
    pal = "al_stf" if art.startswith("al_stf") else "al_kanri" if art == "al_soubi" else art
    return art + ".acg", pal + ".acl"


def render_maps(blocks, tiles):
    dest = OUT / "maps"
    dest.mkdir(exist_ok=True)
    rows = ["map\ttiles\tpalette\tformat\twidth\theight\tmissing_cells"]
    for name, data in sorted(blocks.items()):
        if not name.endswith(".asc"):
            continue
        stem = Path(name).stem
        art, pal = sources(stem)
        if art not in blocks:
            rows.append(f"{name}\t?\t?\t?\t-\t-\t-")
            continue
        affine = stem in ("al_title", "op_en") or stem in {
            "evtbg_01", "evtbg_12", "evtbg_17", "evtbg_21", "evtbg_28", "evtbg_31"}
        if affine:
            # Affine maps store one byte per cell, sometimes followed by padding.
            if any(data[1024:]) and data[1024:1028] != b"CLRF":
                raise ValueError(f"{name}: nonzero affine map tail")
            data = b"".join(struct.pack("<H", i) for i in data[:1024])
        fmt = "gba8" if stem.startswith("evtbg_") or art in (
            "al_title.acg", "al_end.acg", "al_edbg.acg", "al_op01.acg",
            "op_en.acg", "op_egg.acg", "show.acg") else "gba4"
        width = 64 if len(data) == 8192 else 32
        height, remainder = divmod(len(data), width * 2)
        if remainder:
            raise ValueError(f"{name}: incomplete row")
        raw = blocks[art]
        size = tiles.SIZE[fmt]
        missing = sum((w & 1023) * size >= len(raw) for w, in struct.iter_unpack("<H", data))
        # Reserve a complete tile bank so unresolved IDs cannot wrap into map data.
        bank = raw.ljust(1024 * size, b"\0")
        palette = OUT / "all" / pal if len(blocks.get(pal, b"")) == 512 or stem.startswith("al_stf") else None
        tiles.render_map(bank + data, fmt, len(bank), 0, width, height, palette, 1, dest / (stem + ".png"))
        mode = "affine8" if affine else fmt
        rows.append(f"{name}\t{art}\t{pal if palette else '-'}\t{mode}\t{width}\t{height}\t{missing}")
    return rows


def frames(data):
    """Title and battle label animation lists, followed by counted OBJ records."""
    first = struct.unpack_from("<H", data)[0]
    for at, in struct.iter_unpack("<H", data[:first]):
        if not at:
            break
        while struct.unpack_from("<H", data, at)[0]:
            frame = struct.unpack_from("<H", data, at + 2)[0]
            count = struct.unpack_from("<H", data, frame + 4)[0]
            objects = []
            for i in range(count):
                a, b, c = struct.unpack_from("<HHH", data, frame + 6 + i * 6)
                # These labels use unflipped 4bpp objects, all 16 pixels tall.
                width = {(0, 1): 2, (1, 2): 4, (2, 0): 1}[a >> 14, b >> 14]
                if a & 0x2100 or b & 0x3000:
                    raise ValueError("unsupported OBJ attributes")
                objects.append(((b + 256) % 512 - 256, (a + 128) % 256 - 128, width, c & 1023))
            yield frame, objects
            at += 4


def render_labels(blocks, tiles):
    dest = OUT / "labels"
    dest.mkdir(exist_ok=True)
    rows = ["source\tframe_offset\tpreview\twidth_px\theight_px\tfirst_tiles"]
    for name in sorted(blocks):
        if not re.fullmatch(r"(title_sp|btl_sp[1-9a-h])\.bin", name):
            continue
        stem = Path(name).stem
        raw = blocks[stem + ".fnt"]
        if stem == "title_sp":
            colors = tiles.palette(OUT / "all" / "title_sp.acl", 1, 4)
        else:
            # Contrast the two adjacent ink indices without needing a battle palette dump.
            colors = [(i * 17,) * 3 for i in range(16)]
            colors[14] = (0, 0, 0)
        for at, objects in frames(blocks[name]):
            if not objects:
                continue
            left = min(x for x, y, w, t in objects)
            top = min(y for x, y, w, t in objects)
            width = max(x + w * 8 for x, y, w, t in objects) - left
            height = max(y + 16 for x, y, w, t in objects) - top
            grid = [[(48, 72, 96)] * width for _ in range(height)]
            for x, y, w, tile in reversed(objects):
                for i in range(w * 2):
                    start = (tile + i) * 32
                    for j, color in enumerate(tiles.decode("gba4", raw[start:start + 32])):
                        if color:
                            px = x - left + i % w * 8 + j % 8
                            py = y - top + i // w * 8 + j // 8
                            grid[py][px] = colors[color]
            png = f"{stem}_{at:03}.png"
            tiles.sheetmod.write_png(dest / png, width * 2, height * 2, tiles.to_rows(grid, 2))
            starts = ",".join(str(t) for x, y, w, t in objects)
            rows.append(f"{stem}.fnt\t{at}\t{png}\t{width}\t{height}\t{starts}")
    return rows


def gallery(maps, labels):
    """Display known graphics text first, then the rest of the map survey."""
    groups = {
        "Boot and opening": ["epoch", "opfont1", "opfont2", "opfont3", "opfont4"],
        "Title": ["al_title", "al_cc"],
        "Field and link": ["fld_win", "errar"],
        "Angel management": ["al_kanri", "al_kanr2", "al_kanr3", "al_type", "al_chan",
                             "al_state", "al_para", "al_moju", "al_moju2", "al_soubi", "al_item", "al_bougu"],
        "Name entry": ["al_name", "al_name2"],
        "Credits": [f"al_stf{i:02}" for i in range(1, 14)],
        "Other logo copies": ["evtbg_33", "show"],
    }
    cards = {}
    for row in maps[1:]:
        name, art, pal, mode, w, h, missing = row.split("\t")
        if art != "?":
            key = Path(name).stem
            note = f" · {missing} unresolved cells" if missing != "0" else ""
            cards[key] = (f"maps/{key}.png", f"{name} · {art} · {mode}{note}")
    for row in labels[1:]:
        art, frame, png, w, h, starts = row.split("\t")
        key = Path(png).stem
        groups.setdefault("Title sprites" if key.startswith("title") else "Battle sprites", []).append(key)
        cards[key] = ("labels/" + png, f"{art} · frame @{frame} · {w} × {h} px")
    groups["Other candidate maps"] = sorted(set(cards).difference(*groups.values()))
    page = ['''<!doctype html><meta charset="utf-8"><title>Angelic Layer graphics survey</title>
<style>body{font:16px system-ui;margin:3%;background:#151925;color:#eef}a{color:#ace}
section{display:flex;flex-wrap:wrap;gap:1rem}figure{margin:0;padding:12px;background:#242b40}
img{image-rendering:pixelated;max-width:100%}figcaption{margin-top:8px;font:13px monospace}</style>
<h1>Angelic Layer graphics survey</h1>
<p>Static reconstructions. Open an image at native file size. Sprite previews are enlarged 2×.
Check palette and screen placement in the emulator before editing.</p>
<p><a href="archive.tsv">Archive slots</a> · <a href="maps.tsv">Map sources and gaps</a> ·
<a href="labels.tsv">Sprite tiles</a></p>''']
    page.extend(f'<a href="#g{i}">{group}</a> &nbsp; ' for i, group in enumerate(groups))
    for i, (group, keys) in enumerate(groups.items()):
        page.append(f'<h2 id="g{i}">{group}</h2><section>')
        for key in keys:
            path, caption = cards[key]
            page.append(f'<figure><a href="{path}"><img loading="lazy" src="{path}" alt="{key}"></a>'
                        f'<figcaption>{escape(caption)}</figcaption></figure>')
        page.append("</section>")
    (OUT / "index.html").write_text("\n".join(page), encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sweep", action="store_true", help="also index the ROM and every block in 4 and 8 bpp")
    args = parser.parse_args()
    check_rom.check()
    from skill import SCRIPTS
    sys.path.append(SCRIPTS)
    import tiles

    blocks, index = unpack(nsarchive.ROM.read_bytes())
    folder = OUT / "all"
    folder.mkdir(parents=True, exist_ok=True)
    for name, raw in blocks.items():
        (folder / name).write_bytes(raw)
    labels = render_labels(blocks, tiles)
    maps = render_maps(blocks, tiles)
    for name, rows in (("archive", index), ("maps", maps), ("labels", labels)):
        (OUT / (name + ".tsv")).write_text("\n".join(rows) + "\n", encoding="utf-8")
    gallery(maps, labels)
    print(f"{len(blocks)} blocks, {len(maps)-1} map records, {len(labels)-1} labels -> {OUT / 'index.html'}")
    if args.sweep:
        count, skipped = tiles.sweep(str(nsarchive.ROM), [str(folder / n) for n in sorted(blocks)],
                                     ["gba4", "gba8"], str(OUT / "sweep"))
        print(f"{count} sheets, {len(skipped)} skips (see sweep/skipped.tsv)")


if __name__ == "__main__":
    main()
