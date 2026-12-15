# Debug tool and runtime notes (phase 2, partial)

Status: **partial** — one input-driven scene (`story_open`) and a working string viewer; full RAM scene warps are
not mapped yet.

## Verified runtime addresses (original ROM, Mesen `gbaMemory`)

| Address | Meaning | Evidence |
|---|---|---|
| `0x03000D3C` | u32 base pointer of the current script/message unit (`0x08000000\|off`); written at frames 839/898/905/977 during boot (`PC 0x08012B26`) | `work/qa/force2/log.txt`, `work/qa/force4/log.txt` |
| `0x03007E60` | script read cursor inside the unit (e.g. `0x080452D4` = after page 0 of unit `0x0452A8`) | RAM dumps `work/qa/ram1` |
| `0x08012F32`, `0x08012ED8` | code bytes that read the text stream (high/low bytes) | `work/qa/force4/log.txt` |
| `0x03000D34` | message state halfword: `0x010E` at title/menu, `0x120E` once the story box is active | RAM dumps `work/qa/ram1/ram_000900..1020.bin` |
| IWRAM `0x03003BBB`-ish | RAM copy of system/UI strings (e.g. unit `0x03C3C4` bytes) | `work/qa/ram1/ram_001440.bin` |

- EWRAM `0x02000000+` holds tile/runtime buffers (not globals).
- The title flow: boot logos → Epoch logo → title screen (~frame 540) → title menu (`アドベンチャーストーリー`,
  `はじめから` at ~660-720) → story map (~960) → opening message box (~1800). Input schedule used in `warp.lua`:
  `300 -; 6 start; 120 -; 6 a; 120 -; 6 a; 120 -; 6 a; 120 -; 6 a`.

## Tools

- `tools/debug/warp.lua` + `tools/debug/scenes.tsv` — scene list. Currently:
  - `story_open` (input schedule; flag `0x03000D3C == 0x080452A8`, frame 1800).
  - Run: `python -X utf8 .agents/skills/translate-retro-game/scripts/scene_states.py regen tools/debug/scenes.tsv --rom build/angeliclayer_en.gba --warp tools/debug/warp.lua --out work/states` (passes for `story_open`; state in `work/states/story_open.mss`).
- `tools/debug/strview.lua` — **string viewer**: once the story box opens (base pointer `START`, default `0x080452A8`),
  every ROM read of the current unit is redirected to another NUL-terminated unit `TARGET` (default `0x0804BD68`), so
  the game's own dialogue box draws it. Verified: `work/qa/force7/crop.png` shows `女：ここではモジュールやアイテムを買うことができるのよ`
  in place of the opening line. Options: `TARGET`, `START`, `PRESS`, `LOGTEXT=1` (logs `TEXT <hex>`).
- `build.py --markers` — marker build (`build/angeliclayer_markers.gba`): every Japanese page becomes `ID <unit> <page>`;
  verified at opening (`work/qa/markers1/crop.png` shows `ID 0452a8 00`). 772 pages in place, 235 units relocated.

## Next steps to finish phase 2

1. Map story/chapter flags, current map id, player coords, party/battle state in EWRAM/IWRAM (use `ramsearch.py` over
   `ramdump.lua` probes plus `L.on_write`/`L.on_read` PC logging on candidate addresses).
2. Add RAM pokes + triggers in `warp.lua` for each chapter, menus, battle, game over, credits; add a scene per group to
   `scenes.tsv` and run `scene_states.py regen` until all pass.
3. Map the save layout (`.sav` 8 KB SRAM) and add `tools/debug/save.py` with checksum for stress saves.
4. Extend `strview.lua` to page through all pages of a unit and log each unit for `textcover.py`.
