# Resource archive and compression

## Archive format (verified by parsing contiguous entries)

- Entries start with magic `6E 73 FF FF` (`ns\xff\xff`) followed by a 32-byte header:

  | Offset | Size | Value / meaning |
  |---|---|---|
  | 0 | 4 | `ns\xff\xff` |
  | 4 | 2 | header size, `0x0020` |
  | 6 | 2 | version/type, seen `0x0002` |
  | 8 | 4 | compressed size |
  | 12 | 4 | decompressed size |
  | 16 | 16 | NUL-padded ASCII file name |
  | 32 | ... | payload |

- `tools/recon_archive.py` finds **1,509 entries** starting at 0x3B2685. Consecutive entries' sizes line up with the
  next `ns` magic, which verifies the header interpretation.
- Names follow a per-object pattern: `angel_NN.acg/.acl` (palettes/layouts), `bchrNN_M.bin/.fnt` (battle character
  graphics/fonts), `mobj_*.bin`, `fchr_*.bin`, `fld_spr.*`, `fld_msg.bin`, `fld_msg.fnt`, `op_wing.*`, `title_sp.*`.
- Payloads are **not** GBA BIOS LZ77/Huffman/RL (headers do not match) and are not plain. `fld_msg.bin` payload starts
  `FF FF FF FF F0 06 ...`; `bchr00_0.fnt` starts `AA 00 0F 00...`. This is a custom Epoch codec (**guess**).

## What this means for text

- **The script text is not in the archive.** It is plain Shift-JIS in 0x3C000-0x7E000 and needs no decompressor.
- The archive matters for graphics text (title logo etc.) and the font descriptor `fld_msg.fnt`; a decompressor is a
  phase-6 graphics dependency, not a text dependency.
- `fld_msg.fnt` decompresses to 576 bytes = 288 x 16-bit values, matching the 288 glyph tiles at 0x7B900. Likely the
  glyph-code/width table (**guess**). Text rendering can proceed without it because full-width Latin is already
  mapped by the renderer.

## Next steps for graphics work

1. Locate the archive loader/decompressor in code: search for the `ns` magic constant and the `0x20` header test, or
   hook SWI calls. A 0xFFFFFFFF prefix on payloads is a useful signature.
2. Write `tools/nsarchive.py` with extract + rebuild, and prove **byte-identical repack** of unmodified entries
   (identity test) before editing any graphic.
3. Decompress `op_wing.*` / `title_sp.*` for the title logo and subtitle.
