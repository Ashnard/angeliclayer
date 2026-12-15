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

## Metrics (verified from screenshots)

- The runtime dialogue font is proportional (~9 px tall), average glyph pitch about 7-8 px; the dialogue box usable
  width is ~178 px. 22 full-width Japanese cells (the widest JP line) is the safe budget used for `max=22` until
  `boxes.py` measures per-group limits in phase 5. (Earlier note claiming 29 monospaced 8 px cells was wrong.)
- No VWF is implemented yet; the proof build uses the native full-width Latin glyphs. If a line will not fit, prefer
  relocating the block or using extra `%n` lines over abbreviating (decision D4).

## VRAM layout note

- Font tiles sit above 0x16000 (OBJ VRAM). A tile-allocating English redraw must reuse or free these slots; do not
  assume free VRAM.
