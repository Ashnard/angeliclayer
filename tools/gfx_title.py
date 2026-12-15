"""Redraw the English title screen graphics (title logo, footer, subtitle and menu sprites).

Sources are the clean archive blocks in rom/angeliclayer.gba plus fonts/Jersey15-Regular.ttf and
fonts/Jersey10-Regular.ttf (SIL OFL 1.1, licences in fonts/).  Strings live in script/title_gfx.tsv.

    python -X utf8 tools/gfx_title.py             # print sizes and write previews to work/gfx/title

Generated blocks: al_title.acg/.asc, al_cc.asc (BG image + footer), title_sp.fnt/.bin (sprites).
build.py calls replacements(rom) to patch these archive entries into the ROM.
"""
from __future__ import annotations

import csv
import struct
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import nsarchive  # noqa: E402

ROM = ROOT / "rom" / "angeliclayer.gba"
STRINGS = ROOT / "script" / "title_gfx.tsv"
FONT_DIR = ROOT / "fonts"
FONT_15 = FONT_DIR / "Jersey15-Regular.ttf"
FONT_10 = FONT_DIR / "Jersey10-Regular.ttf"
PREVIEW = ROOT / "work" / "gfx" / "title"

# Palette roles in al_op01.acl (loaded at title; identical to unused al_title.acl copy).
P_LOGO_WHITE_OUT = 255
P_LOGO_DARK_OUT = 253
P_LOGO_RED = 247
P_LOGO_RED_MID = 248
P_LOGO_RED_HI = 249
P_LOGO_CLEAR = 0

P_FOOT_OUT = 233      # white halo
P_FOOT_FILL = 239     # dark grey (ramp 233..239 is white -> dark)


def load_strings() -> dict[str, str]:
    out = {}
    with open(STRINGS, encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE):
            if row.get("id"):
                out[row["id"]] = row["text"]
    return out


def get_block(rom: bytes, name: str) -> bytes:
    for _, nm, comp, decomp, data in nsarchive.entries(rom):
        if nm == name:
            raw = nsarchive.decompress(rom[data:data + comp], decomp)
            if len(raw) != decomp:
                raise ValueError(f"{name}: decoded {len(raw)} != {decomp}")
            return raw
    raise KeyError(name)


def text_mask(text: str, font_path: Path, size: int) -> list[list[bool]]:
    """Render text to a tight 1-bit mask (PIL antialias thresholded)."""
    font = ImageFont.truetype(str(font_path), size)
    im = Image.new("L", (max(8, len(text) * size + 16), size * 3), 0)
    ImageDraw.Draw(im).text((2, 2), text, font=font, fill=255)
    bb = im.getbbox()
    if not bb:
        return []
    px = im.load()
    x0, y0, x1, y1 = bb
    return [[px[x, y] > 128 for x in range(x0, x1)] for y in range(y0, y1)]


def dilate(mask: list[list[bool]], r: int = 1) -> list[list[bool]]:
    h = len(mask); w = len(mask[0]) if h else 0
    pad = [[False] * (w + 2 * r) for _ in range(h + 2 * r)]
    for y in range(h):
        for x in range(w):
            if mask[y][x]:
                pad[y + r][x + r] = True
    out = [[False] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            if mask[y][x]:
                out[y][x] = True
                continue
            hit = False
            for dy in range(-r, r + 1):
                for dx in range(-r, r + 1):
                    if pad[y + r + dy][x + r + dx]:
                        hit = True
                        break
                if hit:
                    break
            out[y][x] = hit
    return out


def stamp_layers(layers: dict[int, list[tuple[int, int]]], w: int, h: int) -> list[list[int]]:
    out = [[0] * w for _ in range(h)]
    for idx in sorted(layers):  # higher palette index painted later only where layers do not overlap
        pass
    for idx, pts in layers.items():
        for x, y in pts:
            if 0 <= x < w and 0 <= y < h:
                out[y][x] = idx
    return out


# ---------------------------------------------------------------------------
# Sprite styles (title_sp.fnt is 4bpp, 16 px high frames)

def menu_sprite(text: str, width_px: int, dark_idx: int) -> list[list[int]]:
    """16 px high menu label using palette bank 1 (blue) / bank 3 (grey).

    Original look: blue fill with a white outer line and dark inner outline.
    """
    g = text_mask(text, FONT_15, 18)
    gh, gw = len(g), len(g[0])
    total_w, total_h = gw + 4, gh + 4
    if total_w > width_px:
        raise ValueError(f"{text!r}: {total_w}px wider than frame {width_px}px")
    canvas = [[0] * width_px for _ in range(16)]
    ox = (width_px - total_w) // 2 + 2
    oy = (16 - total_h) // 2 + 2
    # build boolean mask on canvas coordinates
    fill = [[False] * width_px for _ in range(16)]
    for y in range(gh):
        for x in range(gw):
            if g[y][x]:
                fill[y + oy][x + ox] = True
    d1 = dilate([[fill[y][x] for x in range(width_px)] for y in range(16)], 1)
    d2 = dilate(d1, 1)
    # vertical fill ramp across the glyph rows: pale top -> medium -> deep blue
    for y in range(16):
        for x in range(width_px):
            if fill[y][x]:
                fy = y - oy
                frac = fy / max(1, gh - 1)
                idx = 10 if frac < 0.34 else 9 if frac < 0.72 else 8
                canvas[y][x] = idx
            elif d1[y][x]:
                canvas[y][x] = dark_idx
            elif d2[y][x]:
                canvas[y][x] = 1
    return canvas


def subtitle_sprite(text: str, width_px: int) -> list[list[int]]:
    """16 px high subtitle sprite using palette bank 0 (white -> blue gradient, dark navy outline)."""
    g = text_mask(text, FONT_15, 16)
    gh, gw = len(g), len(g[0])
    total_w, total_h = gw + 2, gh + 2
    if total_w > width_px:
        raise ValueError(f"subtitle {text!r}: {total_w}px wider than frame {width_px}px")
    fill = [[False] * width_px for _ in range(16)]
    ox = (width_px - total_w) // 2 + 1
    oy = (16 - total_h) // 2 + 1
    for y in range(gh):
        for x in range(gw):
            if g[y][x]:
                fill[y + oy][x + ox] = True
    d1 = dilate(fill, 1)
    canvas = [[0] * width_px for _ in range(16)]
    for y in range(16):
        for x in range(width_px):
            if fill[y][x]:
                fy = y - oy
                frac = fy / max(1, gh - 1)
                idx = 1 + int(round(frac * 9))  # 1 (white) .. 10 (medium blue)
                canvas[y][x] = max(1, min(10, idx))
            elif d1[y][x]:
                canvas[y][x] = 15  # dark navy outline
    return canvas


def original_frame_bitmaps(fnt: bytes, bin_: bytes, frame_at: int) -> tuple[list[list[int]], list[int]]:
    """Decode an existing frame's object bitmaps (16 px high canvases) and object tile widths."""
    first = struct.unpack_from("<H", bin_)[0]
    objs = None
    for at, in struct.iter_unpack("<H", bin_[:first]):
        if not at:
            break
        q = at
        while struct.unpack_from("<H", bin_, q)[0]:
            fr = struct.unpack_from("<H", bin_, q + 2)[0]
            if fr == frame_at:
                count = struct.unpack_from("<H", bin_, fr + 4)[0]
                recs = [struct.unpack_from("<HHH", bin_, fr + 6 + i * 6) for i in range(count)]
                objs = recs
            q += 4
    if objs is None:
        raise KeyError(frame_at)
    out = []
    widths = []
    wmap = {(0, 1): 2, (1, 2): 4, (0, 0): 1, (2, 0): 1}
    for a, b, c in objs:
        w = wmap[(a >> 14, b >> 14)]
        widths.append(w)
        tile = c & 1023
        canvas = [[0] * (w * 8) for _ in range(16)]
        for i in range(w * 2):
            raw = fnt[(tile + i) * 32:(tile + i + 1) * 32]
            for j in range(64):
                idx = (raw[j // 2] >> (4 * (j & 1))) & 15
                if idx:
                    px = (i % w) * 8 + (j % 8)
                    py = (i // w) * 8 + (j // 8)
                    canvas[py][px] = idx
        out.append(canvas)
    return out, widths


def encode_tile_gba4(canvas: list[list[int]], ox: int, oy: int) -> bytes:
    px = []
    for y in range(8):
        for x in range(8):
            px.append(canvas[oy + y][ox + x] & 15)
    return bytes(px[i] | (px[i + 1] << 4) for i in range(0, 64, 2))


def make_frame(text: str, width_px: int, kind: str, dark_idx: int = 7) -> tuple[list[list[int]], list[int]]:
    if kind == "menu":
        canvas = menu_sprite(text, width_px, dark_idx)
    elif kind == "subtitle":
        canvas = subtitle_sprite(text, width_px)
    else:
        raise ValueError(kind)
    widths = []
    left = width_px
    while left > 0:
        w = 4 if left >= 32 else 2 if left >= 16 else 1
        widths.append(w)
        left -= w * 8
    if any(w == 1 for w in widths):
        raise ValueError(f"{text}: unsupported 8px piece in width {width_px}")
    objs = []
    x = 0
    for w in widths:
        objs.append([row[x:x + w * 8] for row in canvas])
        x += w * 8
    return objs, widths


def build_title_sp(rom: bytes, strings: dict[str, str]) -> tuple[bytes, bytes, dict]:
    orig_fnt = get_block(rom, "title_sp.fnt")
    orig_bin = get_block(rom, "title_sp.bin")
    press_objs, press_widths = original_frame_bitmaps(orig_fnt, orig_bin, 108)
    press_canvas = [[0] * (sum(w * 8 for w in press_widths)) for _ in range(16)]
    xx = 0
    for ob, w in zip(press_objs, press_widths):
        for y in range(16):
            press_canvas[y][xx:xx + w * 8] = ob[y]
        xx += w * 8

    # (frame_offset, animation index, text, width_px, kind, dark_idx, palette, template_a)
    frames_spec = [
        (72, 0, strings["title_tagline"], 192, "subtitle", 7, 0, {"4": 0x44F8, "2": 0x04F8}),
        (108, 1, None, 144, "press", 7, 1, {"4": 0x40F8, "2": 0x00F8}),
        (144, 1, None, 0, "blank", 7, 1, {}),
        (150, 2, strings["menu_advance"], 112, "menu", 7, 1, {"4": 0x40F8, "2": 0x00F8}),
        (180, 3, strings["menu_new"], 80, "menu", 7, 1, {"4": 0x40F8, "2": 0x00F8}),
        (198, 4, strings["menu_continue"], 64, "menu", 7, 1, {"4": 0x40F8, "2": 0x00F8}),
        (216, 5, strings["menu_myangel"], 112, "menu", 6, 1, {"4": 0x40F8, "2": 0x00F8}),
        (252, 6, strings["menu_battle"], 64, "menu", 6, 1, {"4": 0x40F8, "2": 0x00F8}),
        (264, 7, strings["menu_sound"], 112, "menu", 6, 1, {"4": 0x40F8, "2": 0x00F8}),
    ]
    # build canvases + object widths
    built = {}
    for fr, anim, text, width_px, kind, dark, pal, templ in frames_spec:
        if kind == "press":
            objs, widths = press_objs, press_widths
        elif kind == "blank":
            objs, widths = [], []
        else:
            objs, widths = make_frame(text, width_px, kind, dark)
        built[fr] = (objs, widths, pal, templ)

    # allocate tiles in frame order (excluding blank)
    fnt = bytearray()
    tile_start = {}
    next_tile = 0
    for fr, anim, text, width_px, kind, dark, pal, templ in frames_spec:
        if kind == "blank":
            tile_start[fr] = next_tile
            continue
        objs, widths, pal, templ = built[fr]
        tile_start[fr] = next_tile
        for ob, w in zip(objs, widths):
            # 1D OBJ: top row of tiles then bottom row
            for ty in (0, 8):
                for tx in range(w):
                    fnt += encode_tile_gba4(ob, tx * 8, ty)
            next_tile += w * 2
    n_tiles = next_tile

    # animation lists: header (8 u16 offsets) + null, then lists, pad to 4, then frames
    lists = {
        0: [(0x7F, 72)],
        1: [(0x20, 108), (0x14, 144)],
        2: [(0x7F, 150)],
        3: [(0x7F, 180)],
        4: [(0x7F, 198)],
        5: [(0x7F, 216)],
        6: [(0x7F, 252)],
        7: [(0x7F, 264)],
    }
    header_size = 8 * 2 + 2
    cursor = header_size
    list_offsets = {}
    list_blob = bytearray()
    for idx in range(8):
        list_offsets[idx] = cursor
        for delay, fr in lists[idx]:
            list_blob += struct.pack("<HH", delay, fr)
        list_blob += b"\x00\x00"
        cursor += 4 * len(lists[idx]) + 2
    # frames follow, 4-aligned after lists
    pad = (-cursor) % 4
    frame_start = cursor + pad
    frame_blob = bytearray()
    frame_offsets = {}
    cur = frame_start
    for fr, anim, text, width_px, kind, dark, pal, templ in frames_spec:
        frame_offsets[fr] = cur
        objs, widths, pal, templ = built[fr]
        rec = bytearray(struct.pack("<HHH", 0, 0, len(objs)))
        # Note: original frame header layout is 4 zero bytes + count u16 at +4.
        rec = bytearray(b"\x00\x00\x00\x00" + struct.pack("<H", len(objs)))
        total_w = sum(w * 8 for w in widths)
        x = -(total_w // 2)
        tile = tile_start[fr]
        for w in widths:
            a = templ[str(w)]
            b = ((2 if w == 4 else 1 if w == 2 else 0) << 14) | (x & 0x1FF)
            c = (pal << 12) | tile
            rec += struct.pack("<HHH", a, b, c)
            x += w * 8
            tile += w * 2
        frame_blob += rec
        cur += len(rec)
    # patch frame offsets in list blob
    list_blob2 = bytearray(list_blob)
    q = 0
    for idx in range(8):
        for delay, fr in lists[idx]:
            struct.pack_into("<HH", list_blob2, q, delay, frame_offsets[fr])
            q += 4
        q += 2
    header = bytearray()
    for idx in range(8):
        header += struct.pack("<H", list_offsets[idx])
    header += b"\x00\x00"
    bin_raw = bytes(header + list_blob2 + b"\x00" * pad + frame_blob)
    info = {"tiles": n_tiles, "fnt_bytes": len(fnt), "bin_bytes": len(bin_raw), "frame_offsets": frame_offsets}
    return bytes(fnt), bin_raw, info


# ---------------------------------------------------------------------------
# Logo / footer background assets (al_title.acg 8bpp 256 tiles, al_title.asc map, al_cc.asc map)

def decode_logo(acg: bytes, asc: bytes) -> list[list[int]]:
    mp = asc[:1024]
    img = [[0] * 240 for _ in range(72)]
    for y in range(72):
        for x in range(240):
            t = mp[(y // 8) * 32 + (x // 8)]
            if t == 0:
                continue
            v = acg[t * 64 + (y % 8) * 8 + (x % 8)]
            img[y][x] = v
    return img


def clear_text_pixels(img: list[list[int]]) -> None:
    # Main red logo text: red fill colours and outline pixels within chebyshev distance 3 of red.
    red = {(x, y) for y in range(36, 59) for x in range(50, 190) if img[y][x] in (247, 248, 249)}
    mask = set(red)
    for x, y in list(red):
        for dy in range(-3, 4):
            for dx in range(-3, 4):
                nx, ny = x + dx, y + dy
                if 36 <= ny <= 58 and 50 <= nx <= 190 and img[ny][nx] not in (0, 250, 251):
                    mask.add((nx, ny))
    for x, y in mask:
        img[y][x] = 0
    # crown-band corner leftovers at y=35 (crown outline itself is x=96..145)
    for y in (35,):
        for x in range(50, 190):
            if not (95 <= x <= 146) and img[y][x] in (247, 248, 249, 252, 253, 254, 255):
                img[y][x] = 0
    # Small bottom line "ANGELIC LAYER": rectangle holds only that text.
    for y in range(59, 72):
        for x in range(80, 162):
            img[y][x] = 0


def clear_crown_band(img: list[list[int]]) -> None:
    """Remove the four black kanji inside the crown band and repaint the gold band cleanly.

    Row 23 above the text and row 33 below it hold the untouched top/bottom gold gradient;
    blend them vertically across rows 24..32 inside each row's gold interior span.
    """
    def ord_at(y: int, x: int) -> int | None:
        for dx in range(0, 8):
            for nx in (x - dx, x + dx):
                if 0 <= nx < 240 and 241 <= img[y][nx] <= 246:
                    return img[y][nx] - 240
        return None

    top_ord = {x: ord_at(23, x) for x in range(88, 156)}
    bot_ord = {x: ord_at(33, x) for x in range(88, 156)}
    for y in range(24, 33):
        gold_x = [x for x in range(88, 154) if img[y][x] in (241, 242, 243, 244, 245, 246)]
        if not gold_x:
            continue
        lo, hi = min(gold_x), max(gold_x)
        t = (y - 23) / 10.0
        for x in range(lo, hi + 1):
            v = img[y][x]
            if v not in (241, 242, 243, 244, 245, 246, 252, 253, 254, 0):
                continue
            a = top_ord.get(x)
            b = bot_ord.get(x)
            if a is None and b is None:
                val = 3
            elif a is None:
                val = b
            elif b is None:
                val = a
            else:
                val = a + (b - a) * t
            img[y][x] = 240 + max(1, min(6, int(round(val))))


def blit_logo_text(img: list[list[int]], text: str, font_size: int, style: str, center_x: int, top_y: int) -> None:
    g = text_mask(text, FONT_15, font_size)
    gh, gw = len(g), len(g[0])
    fill = [[False] * gw for _ in range(gh)]
    for y in range(gh):
        for x in range(gw):
            fill[y][x] = g[y][x]
    # work on padded mask for dilation
    if style == "red":
        # outer white line, inner dark-grey line, pink highlight on top/left, red body
        pad = 2
        w, h = gw + 2 * pad, gh + 2 * pad
        fpad = [[False] * w for _ in range(h)]
        for y in range(gh):
            for x in range(gw):
                fpad[y + pad][x + pad] = fill[y][x]
        d1 = dilate(fpad, 1)
        d2 = dilate(d1, 1)
        x0 = center_x - w // 2
        y0 = top_y
        for y in range(h):
            for x in range(w):
                col = 0
                if fpad[y][x]:
                    above = y > 0 and fpad[y - 1][x]
                    left = x > 0 and fpad[y][x - 1]
                    if not above or not left:
                        col = P_LOGO_RED_HI
                    else:
                        # subtle lower-right darker red edge
                        below = y + 1 < h and fpad[y + 1][x]
                        right = x + 1 < w and fpad[y][x + 1]
                        col = P_LOGO_RED_MID if (not below or not right) else P_LOGO_RED
                elif d1[y][x]:
                    col = P_LOGO_DARK_OUT
                elif d2[y][x]:
                    col = P_LOGO_WHITE_OUT
                if col:
                    px, py = x0 + x, y0 + y
                    if 0 <= px < 240 and 0 <= py < 72:
                        img[py][px] = col
    elif style == "small":
        pad = 1
        w, h = gw + 2 * pad, gh + 2 * pad
        fpad = [[False] * w for _ in range(h)]
        for y in range(gh):
            for x in range(gw):
                fpad[y + pad][x + pad] = fill[y][x]
        d1 = dilate(fpad, 1)
        x0 = center_x - w // 2
        y0 = top_y
        for y in range(h):
            for x in range(w):
                col = 0
                if fpad[y][x]:
                    below = y + 1 < h and fpad[y + 1][x]
                    right = x + 1 < w and fpad[y][x + 1]
                    col = 253 if (not below or not right) else 255
                elif d1[y][x]:
                    col = 254
                if col:
                    px, py = x0 + x, y0 + y
                    if 0 <= px < 240 and 0 <= py < 72:
                        img[py][px] = col
    else:
        raise ValueError(style)


def footer_line_bitmap(text: str, size: int = 12) -> tuple[list[list[int]], int, int]:
    """Returns indexed rows (0 transparent, 233 halo, 239 dark ink)."""
    g = text_mask(text, FONT_10, size)
    gh, gw = len(g), len(g[0])
    w, h = gw + 2, gh + 2
    fill = [[False] * w for _ in range(h)]
    for y in range(gh):
        for x in range(gw):
            fill[y + 1][x + 1] = g[y][x]
    d1 = dilate(fill, 1)
    out = [[0] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            if fill[y][x]:
                out[y][x] = P_FOOT_FILL
            elif d1[y][x]:
                out[y][x] = P_FOOT_OUT
    return out, w, h


def build_logo_and_footer(rom: bytes, strings: dict[str, str]) -> tuple[dict[str, bytes], dict]:
    orig_acg = get_block(rom, "al_title.acg")
    orig_asc = get_block(rom, "al_title.asc")
    orig_cc = get_block(rom, "al_cc.asc")
    img = decode_logo(orig_acg, orig_asc)
    clear_text_pixels(img)
    clear_crown_band(img)
    blit_logo_text(img, strings["title_main"], 25, "red", 120, 37)
    blit_logo_text(img, strings["title_sub"], 18, "small", 120, 59)

    # Footer bitmap in rows 16..19 (y=128..159) so lines at y=138 and y=149 fit
    footer = [[0] * 240 for _ in range(240)]  # only 20 rows visible; allocate 20 rows
    footer = [[0] * 240 for _ in range(20)]  # y 0..159? use y>=128 only via rows 0..19? simpler full 160
    # make full 160-row canvas to use absolute y positions
    footer = [[0] * 240 for _ in range(160)]
    for i, key in enumerate(("credit_line1", "credit_line2")):
        bmp, w, h = footer_line_bitmap(strings[key])
        x0 = (240 - w) // 2
        y0 = 137 if i == 0 else 148
        for y in range(h):
            for x in range(w):
                v = bmp[y][x]
                if v and 0 <= y0 + y < 160 and 0 <= x0 + x < 240:
                    footer[y0 + y][x0 + x] = v

    # Pack tiles for logo (30x9 cells) and footer (rows 17..19, cols 0..29)
    tiles: list[bytes] = [bytes(64)]  # index 0 = blank
    index: dict[bytes, int] = {tiles[0]: 0}

    def cell_bytes(getpx) -> bytes:
        return bytes(getpx(x, y) for y in range(8) for x in range(8))

    def tile_for(raw: bytes) -> int:
        if raw in index:
            return index[raw]
        if len(tiles) >= 256:
            raise ValueError("al_title.acg: more than 256 unique tiles needed")
        index[raw] = len(tiles)
        tiles.append(raw)
        return index[raw]

    logo_map = bytearray(1024)
    for ty in range(9):
        for tx in range(30):
            raw = cell_bytes(lambda dx, dy, ty=ty, tx=tx: img[ty * 8 + dy][tx * 8 + dx])
            idx = tile_for(raw)
            logo_map[ty * 32 + tx] = idx
    footer_map = bytearray(2048)
    for ty in range(17, 20):
        for tx in range(30):
            raw = cell_bytes(lambda dx, dy, ty=ty, tx=tx: footer[ty * 8 + dy][tx * 8 + dx])
            if any(raw):
                idx = tile_for(raw)
                struct.pack_into("<H", footer_map, (ty * 32 + tx) * 2, idx)
    # fill remaining map bytes in footer already zero (blank)

    acg = bytearray(256 * 64)
    for i, t in enumerate(tiles):
        acg[i * 64:(i + 1) * 64] = t
    asc = bytes(logo_map) + orig_asc[1024:]
    cc = bytes(footer_map)
    info = {"logo_tiles": len(tiles), "logo_bytes": len(acg), "footer_cells": sum(1 for i in range(0, 2048, 2) if cc[i] or cc[i + 1])}
    return {"al_title.acg": bytes(acg), "al_title.asc": asc, "al_cc.asc": cc}, info, img, footer


def replacements(rom: bytes) -> dict[str, bytes]:
    strings = load_strings()
    fnt, bin_, _ = build_title_sp(rom, strings)
    logo_blocks, _, _, _ = build_logo_and_footer(rom, strings)
    out = {"title_sp.fnt": fnt, "title_sp.bin": bin_}
    out.update(logo_blocks)
    return out


def write_previews(rom: bytes, out_dir: Path) -> None:
    strings = load_strings()
    out_dir.mkdir(parents=True, exist_ok=True)
    fnt, bin_, info = build_title_sp(rom, strings)
    logo_blocks, linfo, img, footer = build_logo_and_footer(rom, strings)
    # palette for previews
    acl = get_block(rom, "al_op01.acl")
    pal = []
    for i in range(256):
        v = struct.unpack_from("<H", acl, 2 * i)[0]
        pal.append(((v & 31) * 8, ((v >> 5) & 31) * 8, ((v >> 10) & 31) * 8))
    im = Image.new("RGB", (240, 160), (248, 240, 244))
    for y in range(72):
        for x in range(240):
            c = img[y][x]
            if c:
                im.putpixel((x, y), pal[c])
    for y in range(160):
        for x in range(240):
            c = footer[y][x]
            if c:
                im.putpixel((x, y), pal[c])
    im.save(out_dir / "bg_preview.png")

    # sprite preview: decode title_sp fnt with acl palette banks
    ks = get_block(rom, "title_sp.acl")
    banks = []
    for b in range(4):
        bank = []
        for i in range(16):
            v = struct.unpack_from("<H", ks, b * 32 + 2 * i)[0]
            bank.append(((v & 31) * 8, ((v >> 5) & 31) * 8, ((v >> 10) & 31) * 8))
        banks.append(bank)
    # rebuild frames from generated bin
    sheet = Image.new("RGB", (240, 160), (248, 240, 244))
    # cache strings frames labels for preview
    labels = [(72, 0, "title_tagline"), (150, 1, "menu_advance"), (180, 1, "menu_new"), (198, 1, "menu_continue"),
              (216, 3, "menu_myangel"), (252, 3, "menu_battle"), (264, 3, "menu_sound")]
    # decode frame data via raw bin parser
    import gfx_survey as gs
    frs = {at: objs for at, objs in gs.frames(bin_)}
    ypos = 0
    for fr, anim, _ in labels:
        objs = frs[info["frame_offsets"][fr]]
        left = min(x for x, y, w, t in objs); top = min(y for x, y, w, t in objs)
        wpx = max(x + w * 8 for x, y, w, t in objs) - left
        hpx = 16
        grid = [[0] * wpx for _ in range(hpx)]
        for x, y, w, tile in objs:
            for i in range(w * 2):
                raw = fnt[(tile + i) * 32:(tile + i + 1) * 32]
                for j in range(64):
                    c = (raw[j // 2] >> (4 * (j & 1))) & 15
                    if c:
                        gx = x - left + (i % w) * 8 + (j % 8)
                        gy = y - top + (i // w) * 8 + (j // 8)
                        grid[gy][gx] = c
        x0 = (240 - wpx) // 2
        for yy in range(16):
            for xx in range(wpx):
                c = grid[yy][xx]
                if c:
                    if x0 + xx < 240 and ypos + yy < 160:
                        sheet.putpixel((x0 + xx, ypos + yy), banks[anim][c])
        ypos += 18
    sheet.save(out_dir / "sprites_preview.png")
    print(f"title_sp: {info['tiles']} tiles, fnt {info['fnt_bytes']} bytes, bin {info['bin_bytes']} bytes")
    print(f"logo: {linfo['logo_tiles']} tiles ({linfo['footer_cells']} footer cells); previews -> {out_dir}")


def main(argv=None) -> int:
    ap = __import__("argparse").ArgumentParser(description=__doc__)
    ap.add_argument("--rom", type=Path, default=ROM)
    ap.add_argument("--preview", action="store_true", help="write preview PNGs to work/gfx/title")
    args = ap.parse_args(argv)
    rom = args.rom.read_bytes()
    reps = replacements(rom)
    orig_slots = {}
    for _, nm, comp, decomp, data in nsarchive.entries(rom):
        if nm in reps:
            orig_slots[nm] = (comp, decomp)
    total_old = total_new = 0
    for nm, raw in reps.items():
        packed = nsarchive.compress(raw)
        oc, od = orig_slots[nm]
        total_old += oc; total_new += len(packed)
        print(f"{nm:14s} raw {len(raw):5d} (orig {od:5d})  packed {len(packed):5d} / slot {oc:5d}  {'OK' if len(packed) <= oc else 'OVER'}")
    print(f"total packed {total_new} vs original slots {total_old} (delta {total_new - total_old:+d})")
    if args.preview:
        write_previews(rom, PREVIEW)
    return 0


if __name__ == "__main__":
    sys.exit(main())
