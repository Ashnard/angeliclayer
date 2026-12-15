# Pointers and free space

## Format (verified)

- **32-bit little-endian absolute pointer**, value `0x08000000 | file_offset`.
- Stored in ARM literal pools (4-byte aligned) and in data tables; the *target* may start at any byte offset.
- Example: u32 at 0x165E4 = `A8 52 04 08` -> 0x080452A8, the opening-scene text block. Verified by booting
  `work/qa/test_zenkaku.gba`: changing the bytes at 0x452A8+ changed that exact on-screen line.
- Another example: the move-name table at 0x3A1E14 holds `0x08041E14`, `0x08041DDC`, ... pointing at move strings.

## Reference coverage (verified)

- Of 2,013 Japanese-bearing NUL-terminated strings in 0x3C3C4-0x7D88C, **1,954 start at a pointer target**.
- The 59 unmatched are mostly binary/font data and the kana chart at 0x44A88, not dialogue.
- A text block is referenced by its **start**; the `%p` message pages inside it are not separately pointed to.

## Relocation plan (for phase 4/7)

1. Extract each block as one unit with a stable id `text_<offset>`.
2. On insert, if English (cp932 full-width) fits the original byte length, write in place and pad with 0x00 to keep the
   next block's address; otherwise append the new block to free space and repoint.
3. To repoint: find every 4-aligned u32 in ROM equal to `0x08000000 | old_offset`. Patch those sites, but only after
   checking the site is in the code/data area (0x0-0x3B2685) or a known table (e.g. 0x3A1xxx); never patch matches
   inside the compressed archive (0x3B2685+) or inside other text blocks.
4. Verify with `romdiff.py`: writes must stay inside `tbl/`-declared ranges plus the relocated blocks and pointer
   sites. Then boot and tour the changed scenes (a pointer copied in two code paths breaks one of them if missed).

## Free space (verified)

- **0x5FC015-0x7FFFFF**: 2,113,515 bytes of 0x00, the tail of the 8 MiB image. Nothing in the ROM points into this
  range (pointer scan); still trap-test a chosen page by filling it with 0xFF and touring before shipping.
- Smaller zero runs exist around 0x20B338 (10 KB), 0x370B11 (9.9 KB), 0x230231 (8.6 KB), but they sit inside asset
  areas; prefer the tail.
- The ROM has 2 MB of headroom before 8 MiB; growing the image is not needed for this project.
