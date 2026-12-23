# Font

The raw sweep also identified a 4bpp font at 0x3AA240–0x3B263F (1,056 tiles).
Lookup at 0x08012D50 references the cp932 chart at 0x044A8C and literal 0x083AA240 at 0x12D98.
Exclude this bank from graphics redraws.

## Glyph bank (verified in the emulator)

- Text uses **8x8, 4bpp linear (GBA `gba4`) tiles**, copied to **OBJ VRAM** (font tiles at VRAM 0x16080-0x17BFF).
- Source bank in ROM: **0x7B900-0x7D600**, 0x2400 bytes = **288 tiles**.
- `vramfind.py work/qa/ppu1/ppu_001800.vram.bin rom/angeliclayer.gba --fmt gba4` matches 158 font tiles raw at
  0x7B9E0-0x7D55F; the rest of the loaded tiles are from adjacent/compressed sources.
- The bank rendered with the screen palette (`work/qa/font_atlas.png`, `work/qa/font_ascii.png`) shows, in order:
  blank/arrows, then **space, !, ", #, ... through ~**, then Japanese punctuation, kana, and kanji.
- **Verified mapping:** ASCII code `c` (0x20-0x7E) is tile `0x7BD80 + (c - 0x20) * 32`. Render of
  0x7BD80-0x7C07F shows space, !, ", #, $, ..., 8 in exact order.
- `fld_msg.fnt` (archive entry, 576 decompressed bytes) = 288 x 16-bit; probably a glyph index/width table. Not needed
  to insert English (**guess**).

## How Japanese and English map (verified)

- Japanese text uses cp932 2-byte codes; the renderer maps them to glyph tiles.
- **Full-width Latin cp932 codes draw the ASCII glyphs**: `ＭＩＳＡＫＩ：ＰＨＥＷ！` rendered as `MISAKI: PHEW!`
  in `work/qa/zen1/text.png`.
- Single-byte ASCII inside a message is skipped (test A in `text.md`).
- **The dialogue font is proportional and about 9 px tall**, drawn from tiles uploaded to BG VRAM at runtime
  (seen in `work/qa/gt_test_ppu` VRAM around 0x4000+); the static 8x8 bank at 0x7B900 is the bold/menu font.
  The box's usable text width is ~178 px; 22 full-width cells (the widest Japanese line) is the safe cell budget
  used for `max=22` until boxes.py measures per-group limits in phase 5.
- Punctuation coverage and the safe substitute mapping are in `text.md` (Charset conversion).
- The dialogue font's 512 characters are listed at 0x44A8C (cp932, 2 bytes each); glyph `i` is at
  0x3AA240 + (i / 32) * 0x800 + (i % 32) * 0x20, lower half 0x400 later. A character not in the list cannot be drawn.
  `vwf.add_apostrophe` replaces 繋 (0x8C71, used by no text) with an apostrophe (0x8166).

## Metrics (verified from screenshots)

- The runtime dialogue font is proportional (~9 px tall), average glyph pitch about 7-8 px; the dialogue box usable
  width is ~178 px. 22 full-width Japanese cells (the widest JP line) is the safe budget used for `max=22` until
  `boxes.py` measures per-group limits in phase 5. (Earlier note claiming 29 monospaced 8 px cells was wrong.)
- The dialogue loop starts a new line after 22 letters (`cmp r0, #0x16` at file offset 0x12E9A). `tools/vwf.py` raises
  this so that a line can use the full 176 px; the third line stops at 168 px, where the page arrow is drawn.
- **VWF (variable width) implemented:** `tools/vwf.py` + `tools/vwf_hook.bin` patch the dialogue renderer call at
  0x08012EE4 (Thumb BL to 0x08012C80) to a Thumb-1 hook at 0x0820B338, state at EWRAM 0x0203F500 (0x0203F200-0x0203F3FF is the
  palette backup that menus, shop and name entry DMA into; the state used to sit inside it). Fullwidth
  ASCII/Latin/punctuation (cp932 0x8140-0x829A) use ink-tight advances from `tools/vwf.py:build_tables`; kana/kanji
  stay 8px. New lines clear **only the box interior pixel rows y=114..157** (cols 1..22) to the background colour
  (0x03000D41), preserving the border rows y=112..113 and 158..159, and draw glyphs shifted 1px up with halfword
  read-modify-write (GBA VRAM byte stores mirror across the halfword). All glyph ink occupies source rows 3..14, so
  shifted rows fit three lines at y=114..125, 130..141, 146..157 inside the 44px interior without touching either
  border. `build.py` applies it to normal, marker and proof builds (not `--identity`). Verified in
  `work/qa/vwf_proof_run/zoom.png`, full build `work/qa/vwf_fullsmoke/zoom.png` and border fix
  `work/qa/final_border_check/zoom.png`. Regenerate hook bytes with `python -X utf8 tools/vwf.py --rebuild`
  (needs keystone in `work/asm`).

- **Menu text (`tools/menutext.py` + `tools/menutext_hook.bin` at 0x0820BF40, `tools/narrowfont.py` at 0x0820C400):**
  the original menu code cuts each string to N characters (0x0800E410) and draws 8 px cells. The hook replaces the cut
  copy with a pointer and draws proportionally, clipped to the slot and erasing all of it. A string with a line wider
  than its slot is drawn in 4 px letters. Slots: names 96 px in lists and 88 px in the shop (limit 88), module help
  3 x 112 px, shop and item descriptions 2 x 176 px. `batches.py check` and `tests/test_menutext.py` enforce them.
  Shop: 0x0800DDC8(r0 = shop number), record 0x03003AE0 + 96 * n (three lists of count + ids at +0, +0x20, +0x40),
  points u32 0x03003AD8; owned armor 0x03003C3D and items 0x03003C5E, each count + ids. Keystone encoded one
  far `bl` wrongly: long calls from the hook go through a register.

## VRAM layout note

- Font tiles sit above 0x16000 (OBJ VRAM). A tile-allocating English redraw must reuse or free these slots; do not
  assume free VRAM.
