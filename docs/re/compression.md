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
  `replace NAME RAW OUT [--rom]`. `compress()` is an optimal-parse encoder. The loader stops when the compressed
  byte count in header offset 8 is exhausted (it does **not** use the decompressed-size field at offset 12, and zero
  padding would be decoded as extra output), so a replacement must write its exact compressed length.
  `replace_entries()` (**verified** by the English title build) rewrites modified entries in order and shifts every
  following entry by the cumulative size delta, zeroing the freed tail; it refuses to grow past the archive's original
  end `0x5FB8B7` because fixed tables follow immediately. Only the archive base `0x083B2685` is referenced (literal at
  `0x1466c`); no ROM pointer targets an entry, so shifting entries is safe. Title build net size: −1,281 bytes.

## Title/menu assets extracted

`work/ns/` holds decompressed `op_wing.bin/.fnt`, `title_sp.bin/.fnt/.acl`, `op_en.acg/.acl/.asc`,
`op_egg.acg/.acl/.asc`, `op_font.acg/.acl`, `opfont1-4.asc`; archive also has `al_title.acg/.acl/.asc` and
`title_00..16.acg/.asc` (16384-byte tiles, 512-byte palettes, 2048-byte maps). Rendering `op_en.acg` as 8bpp
shows the looping blue line/art. See `graphics.md` for the logo in al_title.acg, copyright map and title sprites.

Runtime title notes: `title_sp.bin` (animation lists → frame records → 6-byte OBJ triples) is loaded to EWRAM
`0x02022200` and read by the sprite animation engine at `0x08013D00`/`0x08013D30`; `title_sp.fnt` (4bpp OBJ
tiles) loads to VRAM `0x06010200` (tile base 16 for the OAM tile numbers, room to ~tile 752 before the dialogue font),
`title_sp.acl` to OBJ palette `0x05000200`. `al_title.acg` loads to BG char block `0x06004000` (8bpp, 256 tiles,
shared by BG1/BG2), `al_title.asc` to `0x06001000` (affine BG2: logo, first 1024 bytes), `al_cc.asc` to `0x06000800`
(text BG1: footer, 16-bit cells), and the logo/footer palette comes from `al_op01.acl` at `0x05000000` (not
`al_title.acl`, which is an identical unused copy). `title_sp.acg` is never loaded; it is a dead duplicate. The title
build redraws these blocks via `tools/gfx_title.py` from `script/title_gfx.tsv`.
