# Reverse-engineering notes

One file per subsystem (text engine, pointers, compression, font, graphics). Mark every finding with how far it is
proven, so a later session doesn't build on a guess:

- **verified** - and how: a decoded known string, a corrupt-and-boot test, a breakpoint hit on the drawing path, a
  passing roundtrip test. Name the test or savestate.
- **guess** - and why it seems likely (byte pattern, another game, an earlier patch's notes). Promote it to verified
  before code depends on it.

Addresses are for the dump in `rom.sha1` unless a note says otherwise.

| File | Covers | State |
|---|---|---|
| `text.md` | encoding, control codes, text ranges, translation encoding | mostly verified |
| `pointers.md` | pointer format, reference sites, relocation plan, free space | verified for starts |
| `compression.md` | `ns` resource archive, compressed graphics, uncompressed text | partly guessed |
| `font.md` | 4bpp glyph bank, ASCII/full-width Latin mapping, VRAM use | verified |
| `graphics.md` | tile-drawn Japanese survey | static sweep and gallery ready; title screen (G1/G2/G3/G6) redrawn in English, rest pending |
| `debug.md` | runtime state, text pointer/cursor, warp + string viewer | partial (story_open + strview working) |
| `save.md` | save file layout, fixture, load route, event/VM state | partial (fixture loads, no checksum; VM flags TBD) |
| `events.md` | 8-byte map-event record table, story-flag diffs, player coords | verified record layout/coords; map-id name TBD |
| `battle.md` | battle start, phases, waits, fades, walking code | verified |

## Quick facts

- ROM: 8 MiB, game code `AALJ`, SHA-1 `1a93edf81ca484201c97e365777186714694c077`.
- Text is Shift-JIS (`cp932`) in NUL-terminated blocks, mostly 0x3C3C4-0x7D88C.
- English renders as **full-width SJIS Latin** (e.g. `ＭＩＳＡＫＩ` = `82 6C 82 68 ...`). Single-byte ASCII in a
  text block draws nothing (tested), so do not insert raw ASCII.
- The game font already contains space, `!`-`~`, kana and kanji; no new glyphs are needed for English.
- 2.1 MB of zero fill at 0x5FC015-0x7FFFFF is free for relocated blocks.
