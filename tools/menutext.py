"""tools/menutext.py: proportional, clipped text for menus, shops and module/item lists.

The original menu code copies each string into a fixed buffer (0x0800E410 copies at most N characters, padding with
spaces so the old text is erased) and draws one 8 px cell per character. English names were cut at 12 characters and
longer lines ran past their box into shared background tiles.

Two changes, both made at call sites so the original routines stay intact:
- REF_SITES: the padded copy becomes `ref`, which stores a reference {01, N, u32 pointer, 00} instead of a cut copy.
- DRAW_SITES: calls to the string routines go through wrappers. References, and ROM strings of two or more characters,
  are drawn with the widths from tools/vwf.py, clipped to their slot. A reference also clears all of its N cells.
  A string with a line wider than its slot is drawn in the narrow letters of tools/narrowfont.py.
  Everything else (digits, typed names, runs of spaces) falls through to the original routine.

Slots, in pixels: SLOT_NAME for every name list, SLOT_DESC for the module help box, SLOT_WIDE for full-width boxes.
`python tools/menutext.py --rebuild` re-assembles menutext_hook.bin (needs keystone in work/asm).
"""
from __future__ import annotations

import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lang  # noqa: E402
import narrowfont  # noqa: E402
import textcodec as tc  # noqa: E402
import vwf  # noqa: E402

HOOK_ADDR = 0x0820BF40  # after the vwf.py hook and its three tables, same zero-filled cave
CAVE_END = 0x0820DB5C
NARROW_ADDR = 0x0820C400  # u8 per font index: narrow glyph number + 1
NARROW_ADV = NARROW_ADDR + 512
NARROW_DATA = NARROW_ADV + 96  # 48 bytes per glyph: cell rows 3..14, 4bpp
HOOK_BIN = Path(__file__).resolve().with_name("menutext_hook.bin")
ENTRIES = ("ref", "line", "wrapped", "obj")  # one 4-byte branch each at the start of the hook

SLOT_NAME = 12 * 8
SLOT_SHOP = 11 * 8  # the shop box hides the 12th cell of a name
SLOT_DESC = 14 * 8
SLOT_WIDE = 22 * 8

COPY, LINE, WRAPPED, OBJ = 0x0800E410, 0x0801309C, 0x0801315C, 0x0800D1BC
# padded copies whose buffer is only ever passed to one of the wrapped draw routines
REF_SITES = (0xB2E2, 0xD138, 0xD18C, 0xDF84, 0xDFB4, 0xDFCE, 0xE650, 0xE874, 0x1220A, 0x12360, 0x12616, 0x12634)
DRAW_SITES = {
    "line": (LINE, (0xFBC2, 0xFBCC, 0xFECA, 0xFEFE, 0x11C68, 0x1236A)),
    "wrapped": (WRAPPED, (0xB2F0, 0xDE50, 0xDF92, 0xDFC2, 0xDFDC, 0xE056, 0xE660, 0xE66C, 0xE684, 0xFBE6, 0xFF1A,
                          0x1026A, 0x10764, 0x12216, 0x12622, 0x12640)),
    "obj": (OBJ, (0xD156, 0xD1A2, 0xE88E)),
}
# two list-name routines copy by hand: (file offset, name table)
NAME_FUNCS = ((0x116B8, 0x083A20B4), (0x11718, 0x083A1EBC))
SHOP_NAME_N = 0xE872  # length operand of the shop list copy at 0xE874
# The battle module list is first drawn by a third hand copy (row, module), cut at 12 characters; scrolling uses the
# hooked routine at 0xD120 (row, first tile, module). BATTLE_JUMP sends the first one there too: movs r2, r1;
# movs r1, #0xc0; lsls r1, r1, #2 (tile 0x300, as before); b 0xd120. Only in the Spanish build so far: the published
# English ROM still has the cut.
BATTLE_LIST = 0xD0B0
BATTLE_JUMP = struct.pack("<4H", 0x1C0A, 0x21C0, 0x0089, 0xE033)

# record tables: (file offset, record size, records); each record starts with a name and a description pointer
MODULES = (0x39F900, 0x54, 115)
GOODS = (0x3A1EBC, 28, 36)  # armor, then items
# single strings: file offset -> (slot px, lines[, "wide": the hook sees a wider slot, so it never picks narrow letters])
SINGLE = {0x44300: (SLOT_WIDE, 1), 0x44324: (SLOT_WIDE, 1), 0x44354: (SLOT_WIDE, 2), 0x4457C: (SLOT_NAME, 1, "wide"),
          0x44860: (21 * 8, 1), 0x44884: (21 * 8, 1), 0x44944: (SLOT_DESC, 3, "wide"),
          0x443EC: (10 * 8, 1), 0x449AC: (8 * 8, 1),
          0x449B4: (8 * 8, 1), 0x449BC: (8 * 8, 1), 0x449C4: (8 * 8, 1), 0x449CC: (8 * 8, 1),
          0x449D4: (8 * 8, 1), 0x449DC: (8 * 8, 1)}


def slots(rom: bytes) -> dict[int, tuple]:
    """File offset of each menu string -> (width in px, lines) of the smallest slot it is drawn in."""
    out = dict(SINGLE)
    for (base, size, count), desc in ((MODULES, (SLOT_DESC, 3)), (GOODS, (SLOT_WIDE, 2))):
        for i in range(count):
            name, text = struct.unpack_from("<II", rom, base + i * size)
            for ptr, slot in ((text, desc), (name, (SLOT_SHOP, 1))):
                if ptr >> 24 == 8:
                    out[ptr & 0xFFFFFF] = slot
    return out


class Metrics:
    """Text widths in pixels, as the hook computes them."""

    def __init__(self, rom: bytes):
        if lang.spanish():
            rom = vwf.add_letters(rom)
        adv = vwf.build_tables(rom)[2]
        self.wide = {}
        for i, code in enumerate(struct.unpack_from("<512H", rom, vwf.CHART)):
            self.wide.setdefault(code.to_bytes(2, "little"), adv[i])

    def widths(self, text: str, narrow: bool = False) -> list[int]:
        """Per line of script text, without the last glyph's gap."""
        out, small = [], narrowfont.glyphs()
        for line in text.split("[n]"):
            line = tc.SCRIPT_TOKEN.sub("", line)
            total = 0
            for ch, code in zip(line, tc._convert_plain(line, {"quote": False})):
                if narrow and (ch == " " or ch in small):
                    total += narrowfont.advance(ch)
                else:
                    total += self.wide.get(code.encode("cp932"), 8)
            out.append(total - 1)
        return out

    def problem(self, text: str, slot: tuple) -> str | None:
        px, rows, *wide = slot
        lines = self.widths(text)
        if len(lines) > rows:
            return f"{len(lines)} lines in a {rows}-line menu slot"
        if wide and max(lines) > px:
            return f"{max(lines)} px in a {px} px menu slot"
        if max(lines) > px and max(self.widths(text, narrow=True)) > px:
            return f"{max(self.widths(text, narrow=True))} px in a {px} px menu slot, even in narrow letters"
        return None


def narrow_tables(rom: bytes) -> bytes:
    chars = " " + "".join(narrowfont.glyphs())
    if len(chars) > NARROW_DATA - NARROW_ADV:
        raise ValueError("too many narrow letters")
    index = bytearray(512)
    chart = struct.unpack_from("<512H", rom, vwf.CHART)
    for n, ch in enumerate(chars):
        code = int.from_bytes(tc._convert_plain(ch, {"quote": False}).encode("cp932"), "little")
        index[chart.index(code)] = n + 1
    adv = bytes(narrowfont.advance(c) for c in chars)
    return bytes(index) + adv.ljust(96, b"\0") + b"".join(narrowfont.pack(c) for c in chars)


def make_asm() -> str:
    return f"""
.thumb
  b ref
  nop
  b line
  nop
  b wrapped
  nop
  b obj
  nop

ref:                      @ (dst, src, pad, n)
  push {{r4, lr}}
  movs r4, #1
  strb r4, [r0]
  strb r3, [r0, #1]
  strb r1, [r0, #2]
  lsrs r1, r1, #8
  strb r1, [r0, #3]
  lsrs r1, r1, #8
  strb r1, [r0, #4]
  lsrs r1, r1, #8
  strb r1, [r0, #5]
  movs r4, #0
  strb r4, [r0, #6]
  pop {{r4}}
  pop {{r0}}
  bx r0

line:                     @ (x, y, str): one-line text and %n back to x, up to column 22
  push {{r4-r7, lr}}
  sub sp, #196
  mov r7, sp
  movs r3, r2
  bl classify
  bne line_new
  add sp, #196
  bl 0x{LINE:08x}
  b done
line_new:
  str r0, [r7, #0]
  str r1, [r7, #4]
  movs r2, #23
  subs r2, r2, r0
  str r2, [r7, #8]
  ldr r2, =0x06008000
  b bg_mode
  .ltorg

wrapped:                  @ (x, y, width | 0x100 for the other text layer, str)
  push {{r4-r7, lr}}
  sub sp, #196
  mov r7, sp
  bl classify
  bne wrapped_new
  add sp, #196
  bl 0x{WRAPPED:08x}
  b done
wrapped_new:
  str r0, [r7, #0]
  str r1, [r7, #4]
  movs r4, #0xff
  ands r4, r2
  str r4, [r7, #8]
  lsrs r4, r2, #8
  ldr r2, =0x06008000
  beq bg_mode
  ldr r2, =0x06004000
bg_mode:
  ldr r4, =0x{vwf.VRAM_PTR:08x}
  str r2, [r4]
  movs r4, #0
  str r4, [r7, #20]
  ldr r4, =0x03000D40
  b colours

obj:                      @ (x, y, base tile, str): sprite text used by the scrolling lists
  push {{r4-r7, lr}}
  sub sp, #196
  mov r7, sp
  ldrb r4, [r3]
  cmp r4, #1
  beq obj_new
  add sp, #196
  bl 0x{OBJ:08x}
  b done
  .ltorg
obj_new:
  str r0, [r7, #0]
  str r1, [r7, #4]
  str r2, [r7, #24]
  movs r4, #1
  str r4, [r7, #20]
  movs r4, #12
  str r4, [r7, #8]
  ldr r4, =0x030009F0
colours:
  ldrb r0, [r4]
  str r0, [r7, #36]
  ldrb r0, [r4, #1]
  ldr r1, =0x11111111
  muls r0, r1, r0
  str r0, [r7, #40]
  movs r1, r7             @ blank both cell buffers
  adds r1, #100
  movs r2, #24
blank_next:
  str r0, [r1]
  adds r1, #4
  subs r2, #1
  bne blank_next
  movs r0, #0
  str r0, [r7, #16]
  ldrb r0, [r3]
  cmp r0, #1
  bne have_ptr
  ldrb r0, [r3, #1]       @ reference: n cells to own, then the real pointer
  str r0, [r7, #16]
  ldr r1, [r7, #8]
  cmp r0, r1
  bge no_clip
  str r0, [r7, #8]
no_clip:
  ldrb r0, [r3, #5]
  lsls r0, r0, #8
  ldrb r1, [r3, #4]
  orrs r0, r1
  lsls r0, r0, #8
  ldrb r1, [r3, #3]
  orrs r0, r1
  lsls r0, r0, #8
  ldrb r1, [r3, #2]
  orrs r0, r1
  movs r3, r0
have_ptr:
  str r3, [r7, #12]
  movs r0, #0
  str r0, [r7, #28]
  str r0, [r7, #32]
  str r0, [r7, #80]       @ narrow = 0
  ldr r6, [r7, #8]
  lsls r6, r6, #3
  adds r6, #1             @ the last glyph's gap may hang over
  movs r4, r3
  movs r5, #0
measure:                  @ any line wider than the slot -> narrow letters for the whole string
  ldrb r0, [r4]
  cmp r0, #0
  beq next_char
  ldrb r1, [r4, #1]
  adds r4, #1
  cmp r0, #0x80
  bhs meas_glyph
  cmp r0, #0x25
  bne measure
  cmp r1, #0x6e
  bne measure
  movs r5, #0
  b measure
meas_glyph:
  adds r4, #1
  lsls r1, r1, #8
  orrs r0, r1
  bl metrics
  adds r5, r5, r3
  cmp r5, r6
  ble measure
  movs r0, #1
  str r0, [r7, #80]

next_char:
  ldr r4, [r7, #12]
  ldrb r0, [r4]
  cmp r0, #0
  beq text_end
  cmp r0, #0x80
  bhs two_bytes
  ldrb r1, [r4, #1]
  adds r4, #1
  cmp r0, #0x25
  bne single
  cmp r1, #0x6e
  bne single
  adds r4, #1
  str r4, [r7, #12]
  bl end_row
  b next_char
single:
  str r4, [r7, #12]
  b next_char
two_bytes:
  ldrb r1, [r4, #1]
  adds r4, #2
  str r4, [r7, #12]
  lsls r1, r1, #8
  orrs r0, r1
  bl glyph
  b next_char

text_end:                 @ erase the rest of the slot, including rows the text did not reach
  bl end_row
  ldr r0, [r7, #16]
  cmp r0, #0
  bgt text_end
  add sp, #196
done:
  pop {{r4-r7}}
  pop {{r0}}
  bx r0

classify:                 @ r3 = str; NE when the proportional path applies; keeps r0-r3
  ldrb r4, [r3]
  cmp r4, #1
  beq cls_yes
  lsrs r5, r3, #27
  cmp r5, #1
  bne cls_no
  cmp r4, #0x80
  blo cls_no
  ldrb r5, [r3, #2]
  cmp r5, #0
  beq cls_no
  lsls r4, r4, #8
  ldrb r5, [r3, #1]
  orrs r4, r5
  ldr r5, =0x8140         @ leading space: an eraser string
  cmp r4, r5
  beq cls_no
cls_yes:
  movs r4, #1
  bx lr
cls_no:
  movs r4, #0
  bx lr

end_row:
  push {{lr}}
  ldr r0, [r7, #16]
  ldr r1, [r7, #8]
  subs r2, r0, r1
  bge row_full
  movs r1, r0
  movs r2, #0
row_full:
  str r2, [r7, #16]
  ldr r0, [r7, #28]       @ also blank what a trailing space covers
  adds r0, #7
  lsrs r0, r0, #3
  ldr r2, [r7, #8]
  cmp r0, r2
  ble pen_ok
  movs r0, r2
pen_ok:
  cmp r1, r0
  bge cells_ok
  movs r1, r0
cells_ok:
  movs r0, r1
  bl flush_to
  ldr r0, [r7, #4]
  adds r0, #2
  str r0, [r7, #4]
  movs r0, #0
  str r0, [r7, #28]
  str r0, [r7, #32]
  pop {{r0}}
  bx r0

flush_to:                 @ copy finished cells below r0 to VRAM in one pass: lists redraw constantly, so clearing
  push {{r4-r6, lr}}      @ a cell and then drawing into it would flicker
  movs r5, r0
flush_next:
  ldr r4, [r7, #32]
  cmp r4, r5
  bge flush_done
  movs r0, r4
  bl cell_buffer
  movs r6, r0
  movs r0, r4
  movs r1, #0
  bl tile
  adds r0, #8
  bl copy_rows
  movs r0, r4
  movs r1, #1
  bl tile
  bl copy_rows
  adds r4, #1
  str r4, [r7, #32]
  b flush_next
flush_done:
  pop {{r4-r6}}
  pop {{r0}}
  bx r0

copy_rows:                @ six rows from r6 to r0; leaves the buffer blank
  movs r3, #6
  ldr r2, [r7, #40]
copy_next:
  ldr r1, [r6]
  str r1, [r0]
  str r2, [r6]
  adds r0, #4
  adds r6, #4
  subs r3, #1
  bne copy_next
  bx lr

cell_buffer:              @ cell number -> its 12-row buffer; two neighbouring cells are open at a time
  movs r1, #1
  ands r0, r1
  movs r1, #48
  muls r0, r1, r0
  adds r0, #100
  adds r0, r0, r7
  bx lr

tile:                     @ (cell in slot, half) -> VRAM address; uses r0-r3
  ldr r2, [r7, #0]
  adds r0, r0, r2
  ldr r2, [r7, #20]
  cmp r2, #0
  bne tile_obj
  ldr r2, [r7, #4]
  adds r1, r1, r2
  lsls r1, r1, #5
  adds r0, r0, r1
  lsls r0, r0, #1
  ldr r1, =0x{vwf.MAP_BASE:08x}
  ldrh r0, [r1, r0]
  ldr r1, =0x3ff
  ands r0, r1
  lsls r0, r0, #5
  ldr r1, =0x{vwf.VRAM_PTR:08x}
  ldr r1, [r1]
  adds r0, r0, r1
  bx lr
tile_obj:
  adds r0, #1
  lsls r1, r1, #4
  adds r0, r0, r1
  lsls r0, r0, #2
  ldr r1, =0x0803F604
  ldr r0, [r1, r0]
  ldr r1, [r7, #24]
  adds r0, r0, r1
  ldr r1, [r7, #4]
  asrs r1, r1, #1
  lsls r1, r1, #5
  adds r0, r0, r1
  lsls r0, r0, #5
  ldr r1, =0x06010000
  adds r0, r0, r1
  bx lr

metrics:                  @ r0 = character code -> r1 = first ink column, r2 = last, r3 = advance; keeps r4-r7
  push {{lr}}
  ldr r3, =0x{vwf.LOOKUP | 1:08x}  @ via a register: keystone mis-encodes this far bl by 14 bytes
  bl call_r3
  str r0, [r7, #60]
  ldr r1, =0x3e0          @ the lower glyph half is 0x400 further on
  str r1, [r7, #76]
  ldr r1, =0x{vwf.FONT_BANK + 0x08000000:08x}
  subs r0, r0, r1
  lsrs r1, r0, #11
  lsls r1, r1, #5
  lsls r0, r0, #21
  lsrs r0, r0, #26
  orrs r0, r1
  ldr r1, [r7, #80]
  cmp r1, #0
  beq wide
  ldr r1, =0x{NARROW_ADDR:08x}
  ldrb r2, [r1, r0]       @ narrow glyph number + 1, 0 = none
  cmp r2, #0
  beq wide
  subs r2, #1
  movs r3, #48
  muls r3, r2, r3
  ldr r0, =0x{NARROW_DATA - 12:08x}
  adds r0, r0, r3
  str r0, [r7, #60]
  movs r0, #0
  str r0, [r7, #76]
  ldr r1, =0x{NARROW_ADV:08x}
  ldrb r3, [r1, r2]
  movs r1, #0
  subs r2, r3, #2
  b have_metrics
wide:
  ldr r1, =0x{vwf.MINX_ADDR:08x}
  ldrb r1, [r1, r0]
  ldr r2, =0x{vwf.MAXX_ADDR:08x}
  ldrb r2, [r2, r0]
  ldr r3, =0x{vwf.ADV_ADDR:08x}
  ldrb r3, [r3, r0]
have_metrics:
  pop {{r0}}
  bx r0

call_r3:
  bx r3

glyph:                    @ r0 = character code
  push {{r4-r6, lr}}
  bl metrics
  str r1, [r7, #64]
  str r3, [r7, #72]
  subs r5, r2, r1
  adds r5, #1             @ ink width
  ldr r4, [r7, #28]       @ pen
  adds r5, r4, r5         @ right edge
  ldr r0, [r7, #8]
  lsls r0, r0, #3
  cmp r5, r0
  bgt glyph_adv           @ would leave the slot
  lsrs r6, r4, #3
  movs r0, r6
  bl flush_to
  movs r0, r6
  bl cell_buffer
  str r0, [r7, #44]
  adds r6, #1
  movs r0, r6
  bl cell_buffer
  str r0, [r7, #48]
  movs r6, #3            @ font rows 3..14 hold ink; drawn one row higher, as in dialogue
glyph_row:
  ldr r0, [r7, #60]
  lsls r1, r6, #2
  cmp r6, #8
  blt src_ok
  ldr r2, [r7, #76]
  adds r0, r0, r2
src_ok:
  ldr r0, [r0, r1]
  ldr r1, [r7, #64]
  lsls r1, r1, #2
  lsrs r0, r0, r1
  cmp r0, #0
  beq row_next
  movs r1, #0             @ coloured pixels
  movs r2, #0             @ mask
  movs r3, #0             @ shift
nib:
  movs r4, #15
  ands r4, r0
  beq nib_next
  ldr r5, [r7, #36]
  adds r4, r4, r5
  movs r5, #15
  ands r4, r5
  lsls r4, r3
  orrs r1, r4
  lsls r5, r3
  orrs r2, r5
nib_next:
  adds r3, #4
  lsrs r0, r0, #4
  bne nib
  ldr r3, [r7, #28]
  lsls r3, r3, #29
  lsrs r3, r3, #27        @ (pen & 7) * 4
  subs r5, r6, #3         @ buffer row
  lsls r5, r5, #2
  ldr r0, [r7, #44]
  adds r0, r0, r5
  ldr r4, [r7, #48]
  adds r5, r4, r5
  push {{r1, r2, r5}}
  lsls r1, r3
  lsls r2, r3
  ldr r4, [r0]
  bics r4, r2
  orrs r4, r1
  str r4, [r0]
  pop {{r1, r2, r5}}
  movs r4, #32
  subs r4, r4, r3
  lsrs r1, r4
  lsrs r2, r4
  beq row_next
  ldr r4, [r5]
  bics r4, r2
  orrs r4, r1
  str r4, [r5]
row_next:
  adds r6, #1
  cmp r6, #15
  blt glyph_row
glyph_adv:
  ldr r0, [r7, #28]
  ldr r1, [r7, #72]
  adds r0, r0, r1
  str r0, [r7, #28]
  pop {{r4-r6}}
  pop {{r0}}
  bx r0
"""


def bl(at: int, target: int) -> bytes:
    """Thumb BL at file offset `at` to bus address `target`."""
    off = (target - (0x08000000 + at + 4)) >> 1
    return struct.pack("<HH", 0xF000 | ((off >> 11) & 0x7FF), 0xF800 | (off & 0x7FF))


def bl_target(rom: bytes, at: int) -> int | None:
    hi, lo = struct.unpack_from("<HH", rom, at)
    if hi >> 11 != 0x1E or lo >> 11 != 0x1F:
        return None
    off = ((hi & 0x7FF) << 12) | ((lo & 0x7FF) << 1)
    return 0x08000000 + at + 4 + (off - 0x800000 if off & 0x400000 else off)


def entry(name: str) -> int:
    return HOOK_ADDR + 4 * ENTRIES.index(name)


def name_func(at: int, table: int) -> bytes:
    """(x, y, index): draw table[index].name (28-byte records) in a 12-cell slot."""
    code = bytearray(struct.pack("<11H",
        0xB530,  # push {r4, r5, lr}
        0xB088,  # sub sp, #0x20
        0x1C04,  # adds r4, r0, #0
        0x1C0D,  # adds r5, r1, #0
        0x201C,  # movs r0, #28
        0x4350,  # muls r0, r2
        0x4908,  # ldr r1, [pc, #32]  -> table literal at +0x30
        0x5809,  # ldr r1, [r1, r0]
        0x4668,  # mov r0, sp
        0x230C,  # movs r3, #12
        0x46C0))  # nop
    code += bl(at + len(code), entry("ref"))
    code += struct.pack("<3H", 0x1C20, 0x1C29, 0x466A)  # r0 = x, r1 = y, r2 = sp
    code += bl(at + len(code), entry("line"))
    code += struct.pack("<4H", 0xB008, 0xBC30, 0xBC01, 0x4700)  # add sp / pop {r4, r5} / pop {r0} / bx r0
    code += bytes(0x30 - len(code)) + struct.pack("<I", table)
    return bytes(code)


def apply(rom: bytes) -> bytes:
    """Install the hook. Run after vwf.apply (shares its width tables)."""
    out = bytearray(rom)
    code = HOOK_BIN.read_bytes()
    o = HOOK_ADDR - 0x08000000
    tables = narrow_tables(rom)
    if HOOK_ADDR + len(code) > NARROW_ADDR or NARROW_ADDR + len(tables) > CAVE_END:
        raise ValueError("menu text hook or narrow font too large")
    if any(out[o:CAVE_END - 0x08000000]):
        raise ValueError("menu text cave is not free")
    out[o:o + len(code)] = code
    t = NARROW_ADDR - 0x08000000
    out[t:t + len(tables)] = tables
    sites = [(s, COPY, "ref") for s in REF_SITES]
    sites += [(s, orig, name) for name, (orig, at) in DRAW_SITES.items() for s in at]
    for at, orig, name in sites:
        if bl_target(out, at) != orig:
            raise ValueError(f"0x{at:x} does not call 0x{orig:08x}")
        out[at:at + 4] = bl(at, entry(name))
    if out[SHOP_NAME_N:SHOP_NAME_N + 2] != b"\x0c\x23":  # movs r3, #12
        raise ValueError("unexpected shop list code")
    out[SHOP_NAME_N] = SLOT_SHOP // 8
    for at, table in NAME_FUNCS:
        if struct.unpack_from("<I", rom, at + 0x30)[0] != table:
            raise ValueError(f"unexpected list-name routine at 0x{at:x}")
        code = name_func(at, table)
        out[at:at + len(code)] = code
    if lang.spanish():
        if out[BATTLE_LIST:BATTLE_LIST + 8] != bytes.fromhex("30b588b0051c6a46"):
            raise ValueError("unexpected battle list code")
        out[BATTLE_LIST:BATTLE_LIST + 8] = BATTLE_JUMP
    return bytes(out)


if __name__ == "__main__":
    if sys.argv[1:] != ["--rebuild"]:
        sys.exit(__doc__)
    data = vwf.assemble(make_asm(), HOOK_ADDR)
    HOOK_BIN.write_bytes(data)
    print(f"wrote {HOOK_BIN} ({len(data)} bytes)")
