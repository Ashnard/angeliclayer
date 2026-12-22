"""tools/vwf.py: inject a variable-width dialogue font hook into the Angelic Layer GBA ROM.

Hooked call site: 0x08012EE4 (Thumb BL to glyph renderer 0x08012C80 inside the dialogue text loop 0x08012DA0).
Hook entry: 0x0820B338 (zero code cave, first 0xD00 bytes; no pointers target it).
Hook state: 0x0203F500 u16 pen_x, 0x0203F502 u16 last_y (free EWRAM 0x0203F400-0x0203FAFF).

For each glyph call (xcell, ycell, code):
- new line when ycell changes or xcell == 1: clear only the box interior pixel rows (global y 114..157, cols 1..22)
  to the background colour; the border rows y 112..113 and 158..159 stay untouched. pen_x = xcell*8.
- locate the glyph with the game's own lookup 0x08012D50
- draw the 8x16 glyph shifted to pen_x and 1 px up, using a per-glyph (minx, maxx, advance) table generated
  from the original font bank: fullwidth ASCII/punctuation (cp932 0x8140..0x829A) use ink-tight proportional
  advances; kana/kanji stay fixed 8px. Ink rows (3..14 in the glyph cell) become 114..125, 130..141, 146..157
  on a 3-line page, fitting inside the box interior without touching either border.
- advance pen_x by the table's advance
Other callers of 0x08012C80 (menus etc.) are untouched.
add_apostrophe() also gives the font an apostrophe, in the slot of a kanji that no text uses.
"""
from __future__ import annotations

import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import accents  # noqa: E402
import lang  # noqa: E402

ROM = ROOT / "rom" / "angeliclayer.gba"
HOOK_ADDR = 0x0820B338
MINX_ADDR = 0x0820B938
MAXX_ADDR = 0x0820BB38
ADV_ADDR = 0x0820BD38
CALL_SITE = 0x12EE4  # file offset of the BL inside the dialogue renderer
CHART = 0x44A8C
FONT_BANK = 0x3AA240
STATE = 0x0203F500  # between the 0x200-byte palette backup at 0x0203F200 and the buffer at 0x0203FB00
MAP_BASE = 0x03003EF0
VRAM_PTR = 0x03000D38
LOOKUP = 0x08012D50


# The original font has no apostrophe. The slot of a kanji that no text uses gets one.
APOSTROPHE = 0x8166  # cp932 right single quote, what textcodec writes for '
SPARE_KANJI = 0x8C71  # 繋
APOSTROPHE_ROWS = {4: 0x33, 5: 0x30, 6: 0x03}  # glyph row -> pixels 0 (low nibble) and 1, colour 3


def add_apostrophe(rom: bytes) -> bytes:
    swap = lambda c: (c & 0xFF) << 8 | c >> 8  # noqa: E731  (the chart holds the bytes in text order)
    chart = struct.unpack_from("<512H", rom, CHART)
    i = chart.index(swap(SPARE_KANJI))
    out = bytearray(rom)
    struct.pack_into("<H", out, CHART + i * 2, swap(APOSTROPHE))
    at = FONT_BANK + i // 32 * 0x800 + i % 32 * 0x20
    out[at:at + 32] = out[at + 0x400:at + 0x420] = bytes(32)
    for y, pixels in APOSTROPHE_ROWS.items():
        out[at + y * 4] = pixels
    return bytes(out)


def add_letters(rom: bytes) -> bytes:
    """The game font with every letter this language adds."""
    rom = add_apostrophe(rom)
    return accents.add(rom, CHART, FONT_BANK) if lang.spanish() else rom


# The dialogue loop also starts a new line after 22 letters (cmp r0, #0x16). Spanish lines are fitted by their pixel
# width (tools/spanish.py) and can hold more narrow letters, so that build raises the count out of the way.
LINE_CELLS = 0x12E9A


def build_tables(rom: bytes):
    vals = struct.unpack_from("<512H", rom, CHART)
    letters = accents.codes() if lang.spanish() else set()
    minx_t = bytearray(512)
    maxx_t = bytearray(512)
    adv_t = bytearray(512)
    for idx, code in enumerate(vals):
        group, col = divmod(idx, 32)
        p = FONT_BANK + group * 0x800 + col * 0x20
        top = rom[p:p + 32]
        bot = rom[p + 0x400:p + 0x420]
        xs = []
        for y in range(16):
            t = top if y < 8 else bot
            yy = y & 7
            for x in range(8):
                b = t[yy * 4 + x // 2]
                if (b >> (4 * (x & 1))) & 0xF:
                    xs.append(x)
        swapped = ((code & 0xFF) << 8) | (code >> 8)
        if 0x8140 <= swapped <= 0x829A or swapped in letters:
            if not xs:
                minx, maxx, adv = 0, 0, 4
            else:
                minx, maxx = min(xs), max(xs)
                adv = min(8, (maxx - minx + 1) + 1)
                if adv < 2:
                    adv = 2
        else:
            minx, maxx, adv = 0, 7, 8
        minx_t[idx], maxx_t[idx], adv_t[idx] = minx, maxx, adv
    return bytes(minx_t), bytes(maxx_t), bytes(adv_t)


def make_asm() -> str:
    return f"""
.thumb
hook:
  push {{r4-r7,lr}}
  sub sp, #80
  str r0, [sp, #0]       @ xcell
  str r1, [sp, #4]       @ ycell
  str r2, [sp, #8]       @ code
  ldr r3, =0x{STATE:08x}
  ldrh r1, [r3, #2]      @ last_y
  ldr r2, [sp, #4]
  cmp r1, r2
  bne new_line
  ldr r0, [sp, #0]
  cmp r0, #1
  beq new_line
  b cont_line
new_line:
  @ clear interior rows only (global y 114..157), preserving box border pixels
  ldr r4, =0x03000D41
  ldrb r4, [r4]
  lsls r5, r4, #4
  orrs r4, r5
  lsls r5, r4, #8
  orrs r4, r5
  lsls r5, r4, #16
  orrs r4, r5
  str r4, [sp, #60]
  ldr r0, =0x{MAP_BASE:08x}
  ldr r1, =0x{VRAM_PTR:08x}
  ldr r1, [r1]           @ vram base
  str r0, [sp, #64]      @ map base
  str r1, [sp, #68]      @ vram base
  ldr r2, [sp, #4]       @ ycell
  movs r7, #2
clr_row:
  lsls r3, r2, #6
  ldr r0, [sp, #64]
  adds r3, r0, r3
  adds r3, #2            @ col 1 entry
  movs r6, #22
clr_col:
  ldrh r5, [r3]
  ldr r4, =0x3ff
  ands r5, r4
  lsls r5, r5, #5
  ldr r4, [sp, #68]
  adds r5, r4, r5
  ldr r4, [sp, #60]
  lsls r0, r2, #3        @ global y0 of this map row
  movs r1, #0            @ pixel row within tile
  str r3, [sp, #72]
clr_rr:
  adds r3, r0, r1
  cmp r3, #114
  blt clr_skip
  cmp r3, #157
  bgt clr_skip
  lsls r3, r1, #2
  adds r3, r5, r3
  str r4, [r3]
clr_skip:
  adds r1, #1
  cmp r1, #8
  blt clr_rr
  ldr r3, [sp, #72]
  adds r3, #2
  subs r6, #1
  bne clr_col
  adds r2, #1
  subs r7, #1
  bne clr_row
  @ init pen_x = xcell*8, last_y = ycell
  ldr r0, [sp, #0]
  lsls r0, r0, #3
  ldr r3, =0x{STATE:08x}
  strh r0, [r3]
  ldr r2, [sp, #4]
  strh r2, [r3, #2]
cont_line:
  ldr r3, =0x{STATE:08x}
  ldrh r0, [r3]
  str r0, [sp, #12]      @ pen_x
  @ glyph pointer via game lookup
  ldr r0, [sp, #8]
  bl 0x{LOOKUP:08x}
  str r0, [sp, #16]      @ gp
  @ index = ((gp-FONT_BANK)>>11)*32 + ((off & 0x7ff)>>5)
  ldr r1, =0x{FONT_BANK + 0x08000000:08x}
  subs r0, r0, r1
  lsrs r1, r0, #11
  lsls r1, r1, #5
  ldr r2, =0x7ff
  ands r0, r2
  lsrs r0, r0, #5
  orrs r0, r1             @ index r0
  ldr r1, =0x{MINX_ADDR:08x}
  ldrb r2, [r1, r0]
  str r2, [sp, #20]       @ minx
  ldr r1, =0x{MAXX_ADDR:08x}
  ldrb r2, [r1, r0]
  str r2, [sp, #24]       @ maxx
  ldr r1, =0x{ADV_ADDR:08x}
  ldrb r2, [r1, r0]
  str r2, [sp, #28]       @ advance
  @ tile pointers for c0 = pen_x>>3
  ldr r0, [sp, #12]
  lsrs r0, r0, #3
  str r0, [sp, #32]       @ c0
  ldr r7, =0x{MAP_BASE:08x}
  ldr r1, [sp, #4]
  lsls r1, r1, #6
  adds r7, r7, r1         @ top row map ptr
  lsls r1, r0, #1
  adds r2, r7, r1         @ top c0 entry ptr
  ldr r1, =0x{VRAM_PTR:08x}
  ldr r1, [r1]            @ vram base
  ldr r3, =0x3ff
  ldrh r0, [r2]
  ands r0, r3
  lsls r0, r0, #5
  adds r0, r1, r0
  str r0, [sp, #36]       @ top0
  ldrh r0, [r2, #2]
  ands r0, r3
  lsls r0, r0, #5
  adds r0, r1, r0
  str r0, [sp, #40]       @ top1
  adds r2, #64
  ldrh r0, [r2]
  ands r0, r3
  lsls r0, r0, #5
  adds r0, r1, r0
  str r0, [sp, #44]       @ bot0
  ldrh r0, [r2, #2]
  ands r0, r3
  lsls r0, r0, #5
  adds r0, r1, r0
  str r0, [sp, #48]       @ bot1
  @ draw: row=0..15, col=minx..maxx
  movs r0, #0
  str r0, [sp, #52]       @ row
  ldr r0, =0x03000D40
  ldrb r0, [r0]
  str r0, [sp, #56]       @ ink colour offset
row_loop:
  ldr r4, [sp, #52]
  cmp r4, #0
  beq row_inc
  subs r0, r4, #1
  str r0, [sp, #76]       @ dest row = source row - 1 (shift glyph up 1 px)
  ldr r5, [sp, #20]       @ col=minx
col_loop:
  @ source row pointer
  ldr r0, [sp, #16]       @ gp
  cmp r4, #8
  blt src_top
  ldr r1, =0x400
  adds r0, r0, r1
  movs r1, r4
  subs r1, #8
  b src_row
src_top:
  mov r1, r4
src_row:
  lsls r1, r1, #2
  adds r0, r0, r1
  lsrs r1, r5, #1
  ldrb r3, [r0, r1]       @ byte with nibble
  movs r2, #1
  ands r2, r5
  lsls r2, r2, #2         @ 0 or 4
  lsrs r3, r2             @ nibble value (mask even-column high nibble)
  movs r2, #0x0f
  ands r3, r2
  cmp r3, #0
  beq skip_pixel
  ldr r2, [sp, #56]       @ add ink colour offset, mask nibble
  adds r3, r3, r2
  movs r2, #0x0f
  ands r3, r2
  @ dpx = pen_x + col - minx
  ldr r0, [sp, #12]
  adds r0, r0, r5
  ldr r1, [sp, #20]
  subs r0, r0, r1         @ dpx
  cmp r0, #240
  bhs skip_pixel
  @ choose tile ptr: dest row >=8 -> bot else top; dest col == c0 -> 0 else 1
  ldr r6, [sp, #76]
  cmp r6, #8
  blt use_top
  ldr r1, [sp, #44]       @ bot0
  ldr r2, [sp, #48]       @ bot1
  b picked_row
use_top:
  ldr r1, [sp, #36]       @ top0
  ldr r2, [sp, #40]       @ top1
picked_row:
  lsrs r6, r0, #3         @ dest col
  ldr r7, [sp, #32]       @ c0
  cmp r6, r7
  beq use_c0
  mov r1, r2
use_c0:
  @ halfword address = tile + (destrow&7)*4 + ((dpx&7)>=4 ? 2 : 0)
  ldr r6, [sp, #76]
  movs r2, #7
  ands r6, r2
  lsls r6, r6, #2
  adds r1, r1, r6
  movs r6, #7
  ands r0, r6             @ subpixel 0..7
  mov r6, r0
  movs r2, #4
  ands r6, r2
  lsrs r6, r6, #1         @ 0 or 2 byte offset within row
  adds r1, r1, r6
  mov r6, r0
  movs r2, #3
  ands r6, r2
  lsls r6, r6, #2         @ bit shift for nibble (0/4/8/12)
  ldrh r2, [r1]
  movs r7, #0x0f
  lsls r7, r6             @ mask for nibble
  ands r7, r2
  lsls r3, r6             @ new nibble shifted
  eors r7, r3
  eors r2, r7
  strh r2, [r1]
skip_pixel:
  adds r5, #1
  ldr r0, [sp, #24]       @ maxx
  cmp r5, r0
  ble col_loop
  ldr r4, [sp, #52]
row_inc:
  adds r4, #1
  str r4, [sp, #52]
  cmp r4, #16
  blt row_loop
  @ pen_x += advance
  ldr r0, [sp, #12]
  ldr r1, [sp, #28]
  adds r0, r0, r1
  ldr r3, =0x{STATE:08x}
  strh r0, [r3]
  add sp, #80
  pop {{r4-r7,pc}}
"""


HOOK_BIN = Path(__file__).resolve().with_name("vwf_hook.bin")


def assemble(asm_text: str, addr: int = HOOK_ADDR) -> bytes:
    """Assemble the hook with keystone (development only: pip package under work/asm)."""
    asm_dir = ROOT / "work" / "asm"
    sys.path.insert(0, str(asm_dir))
    from keystone import Ks, KS_ARCH_ARM, KS_MODE_THUMB
    ks = Ks(KS_ARCH_ARM, KS_MODE_THUMB)
    enc, _ = ks.asm(asm_text, addr=addr)
    return bytes(enc)


def hook_code() -> bytes:
    """Checked-in assembled hook bytes (tools/vwf_hook.bin); regenerate with tools/vwf.py --rebuild."""
    if HOOK_BIN.exists():
        return HOOK_BIN.read_bytes()
    return assemble(make_asm())


def apply(rom: bytes) -> bytes:
    if len(rom) != 0x800000:
        raise ValueError("unexpected ROM size")
    if any(rom[HOOK_ADDR - 0x08000000:HOOK_ADDR - 0x08000000 + 0x1000]):
        raise ValueError("VWF code cave is not zero")
    rom = add_letters(rom)
    minx_t, maxx_t, adv_t = build_tables(rom)
    code = hook_code()
    if len(code) > MINX_ADDR - HOOK_ADDR:
        raise ValueError(f"VWF hook too large: {len(code)}")
    out = bytearray(rom)
    ho = HOOK_ADDR - 0x08000000
    out[ho:ho + len(code)] = code
    for addr, tab in ((MINX_ADDR, minx_t), (MAXX_ADDR, maxx_t), (ADV_ADDR, adv_t)):
        o = addr - 0x08000000
        out[o:o + 512] = tab
    # patch BL at CALL_SITE (Thumb BL pair) to hook
    offset = (HOOK_ADDR - (0x08000000 + CALL_SITE + 4)) >> 1
    hi = 0xF000 | ((offset >> 11) & 0x7FF)
    lo = 0xF800 | (offset & 0x7FF)
    struct.pack_into("<HH", out, CALL_SITE, hi, lo)
    if lang.spanish():
        if out[LINE_CELLS:LINE_CELLS + 2] != b"\x16\x28":
            raise ValueError("unexpected line length code")
        out[LINE_CELLS] = 0x60
    return bytes(out)


if __name__ == "__main__":
    # CLI: python tools/vwf.py IN.gba OUT.gba | python tools/vwf.py --rebuild
    if len(sys.argv) == 2 and sys.argv[1] == "--rebuild":
        data = assemble(make_asm())
        HOOK_BIN.write_bytes(data)
        print(f"wrote {HOOK_BIN} ({len(data)} bytes)")
        sys.exit(0)
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    src = Path(sys.argv[1]).read_bytes()
    dst = apply(src)
    Path(sys.argv[2]).write_bytes(dst)
    print(f"VWF applied: {sys.argv[2]} ({len(dst)} bytes)")
