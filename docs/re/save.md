# Save layout (phase 2 partial)

## Summary (verified)

- Save medium: 8192-byte SRAM file (`angeliclayer.sav` in `emu.py` run dirs), all `0xFF` when blank.
- Game-written fixture: `work/saves/field_story_open.sav` (saved from the field pause menu after the opening scene;
  1,591 non-`FF` bytes). Regenerate by starting `work/states/field_menu.mss` (or replaying the route below) and
  choosing セーブ → left (YES) → A.
- **No checksum:** editing bytes at `0x400` and the hint pointer at `0x500` in a copy still loaded into the field
  (`work/qa/savedit1/final.png`). `tools/debug/save.py` edits raw fields safely.
- Loading a save: boot with `--sav work/saves/field_story_open.sav` and route
  `900 -;6 start;200 -;6 a;200 -;6 a;200 -;6 a;200 -;6 a;200 -` (title → アドベンチャーストーリー → つづきから → field).
  After load, IWRAM `0x03001A20` equals save offset `0x000+` (u32 at `0x03001A24` = `0xE0660040` proves the fixture
  was loaded). Verified with `scene_states.py regen ... --sav-cases "work/saves/field_story_open.sav" --sav-route
  "900 -;6 start;200 -;6 a;200 -;6 a;200 -;6 a;200 -;6 a;200 -" --sav-flag "0x03001A24=0xE0660040"` → pass.

## File layout

| Offset | Size | Meaning | Evidence |
|---|---|---|---|
| `0x000-0x43F` | ~1088 | **Event/script VM state** (story progress is encoded in this bytecode-state stream; not plain named flags). Mirrored live at IWRAM `0x03001A20`; saving copies it to SRAM. Header changes as the story runs (`13 1f 10 00 40 00 00 00 13 1c 0d 29...` at new-game opening vs `13 1f 10 00 40 00 66 e0 14 1d 13 29...` after saving). Bytes match ROM event-script blocks around `0x39BE04` / `0x39C091` with runtime state bytes patched. | `work/qa/save6` RAM vs save diff; `work/qa/savematch.py` |
| `0x500-0x503` | 4 | u32 ROM pointer to the current hint text unit (`0x0804582C` = `%f7%c4まちがって…` hint) | `tools/debug/save.py info` |
| `0x510-0x6FF` | 496 | config/data block; first bytes `06 07 08 09 0a 0b 0c` then zeros | `work/qa/savedump.py` |
| rest | - | `0xFF` unused | |

## Runtime event/VM state (verified by RAM dumps)

- `0x03001A20` — saved VM state base (size ~`0x440` bytes). Script "task" blocks start at IWRAM `0x03001900` with
  52-byte stride, holding IWRAM pointers like `0x03000820`, `0x03000840`, `0x03000860`, plus code pointers
  `0x030008xx`; these are active event contexts.
- `0x03000D3C` — current message unit base pointer; `0x03007E60` — read cursor (see `debug.md`).
- `0x03000D34` — message state halfword (`0x010E` field/menu, `0x120E` story box).
- EWRAM `0x02000000+` is runtime tile/graphics buffer, not flags.

## Tools

- `python -X utf8 tools/debug/save.py info FILE` — sections, hint pointer and decoded text.
- `python -X utf8 tools/debug/save.py edit IN --out OUT --set-u32 0x500=0x0804BD68 --set-byte 0x510=0x06` — raw edit.
- `tools/debug/warp.lua` + `tools/debug/scenes.tsv` (currently `story_open`); `tools/debug/strview.lua` string viewer.

## Still to map

- **Decoded** in `events.md`: the `0x000-0x28F` table is map-event records (type, index, state, event_id, flags);
  the four ROM templates, changed story-event records for the station map, and player/map coords at IWRAM
  `0x0300191A`/`0x0300191B` (object table `0x03001900`, stride 0x24).
- **Still to map:** a single explicit map-id byte (only the 4-template index 0..3 is known; station=0); named flags
  for other maps; `0x510` config block and `0x500` hint pointer gameplay effect; inventory/points fields.
- Add more game-written fixtures (later chapters, menus) once warps/save edits exist.
