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

## Codec — solved (verified)

- Loader/decompressor: `0x08014638`/`0x08014654` (called with a filename pointer and destination; scans entries from
  `0x083B2685`, matches `entry+0x10` 16-byte name, reads compressed size at `entry+8`, payload at `entry+0x20`).
- The payload codec is **MSB-first bit-stream LZSS** (`tools/nsarchive.py`, implemented and verified against real
  entries — output length equals decompressed size and compressed bytes are consumed exactly for `op_wing.bin`,
  `fld_msg.fnt`, `fld_msg.bin`, `fld_spr.bin`, `title_sp.fnt`, `op_en.acg`):
  - bit `1` -> literal byte (read byte-aligned from payload)
  - bits `0 1` -> 16-bit LE word `w`: length = `(w & 0xF) + 3`, distance = `(w >> 4) + 1`
  - bits `0 0 b3 b4` -> length = `2 + b3*2 + b4`, distance = `next_byte() + 1`
- Tool: `python -X utf8 tools/nsarchive.py list [--grep]`, `extract OUT [NAME...]`, `decompress NAME OUT`,
  `replace NAME RAW OUT [--rom]`. `compress()` is an optimal-parse encoder; `replace` rewrites one entry **in place**
  only if the new compressed payload fits the original slot (original `comp_size` kept, payload zero-padded; verified
  on `title_sp.fnt` 3007/3171). Entries sit back-to-back from `0x083B2685` to `0x5FB8B7` followed by pointer tables,
  so growing an entry needs an archive re-layout (not done yet).

## Title/menu assets extracted

`work/ns/` holds decompressed `op_wing.bin/.fnt`, `title_sp.bin/.fnt/.acl`, `op_en.acg/.acl/.asc`,
`op_egg.acg/.acl/.asc`, `op_font.acg/.acl`, `opfont1-4.asc`; archive also has `al_title.acg/.acl/.asc` and
`title_00..16.acg/.asc` (16384-byte tiles, 512-byte palettes, 2048-byte maps). Rendering `op_en.acg` as 8bpp
shows the looping blue line/art, not the logo text itself; title text tiles/source still to identify among
`title_sp.*` / `al_title.*` / `title_NN.*`.
