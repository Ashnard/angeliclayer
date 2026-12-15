# Map-event records, story flags, coords (decoded)

## 8-byte record table (save 0x000-0x28F / IWRAM 0x03001A20)

- The save keeps a **table of up to 128 8-byte records** ending at byte0 `0xFF` (or 0x7F index). It is loaded from
  one of four ROM templates by the loader `0x08002F84` (copies each 8-byte record, increments byte2, skips records
  whose type is `0xFE`); the script opcode `0x6F` (111) at `0x08004850` selects the template through the pointer
  table at `0x0839C844` = `[0x0839BE04, 0x0839C094, 0x0839C324, 0x0839C5B4]` (four map-event variants, 0x290
  bytes each). Station map (field_story_open save) uses **template 0 (0x0839BE04)**.
- Record fields (verified by loader/update code and save diff):

| Byte | Field | Notes |
|---|---|---|
| 0 | type | `0x19` = map event/object trigger (78 in template 0); `0x13` init/header; `0x14` progressed/triggered event; `0x15` checkpoint; `0xFE` skipped/empty in a template; `0xFF` end. Other observed types in other templates: `0x06,0x09,0x10,0x16,0x1a,0x1c,0x1e,0x21,0x26`. |
| 1 | index/id | record's own id (template 0: 0x1F,0x1C for header, then 0x03..0x4B mostly sequential) |
| 2 | state | incremented by 1 on every copied record when a template loads (all `00` -> `01`; header `0F` -> `10`), then changed during play on progressed records |
| 3 | event_id / param | template 0: 0x01, 0x2A, 0x02..0x25; story chain 0x1D..0x22 |
| 4 | flags | `0x40`/`0xC0`/`0x80`/`0x81`/`0x90`/`0x91`; bit `0x20` tested by update code at 0x080032C6 |
| 5-7 | reserved | zero except record 0 tail `66 e0` in the saved table |

- **Story flags on the station map (after opening scene):** records turned from type `0x19` into `0x14`
  ("progressed") — these are the named story-event flags set so far:

  | Record idx | event_id | rom -> save | Flag name |
  |---|---|---|---|
  | 1 | 0x29 | `13 1c 0c 29 00 00 00 00` -> `14 1d 13 29 02 00 00 00` | `station_intro_done` |
  | 38 | 0x1D | `19 21 00 1d 40...` -> `14 18 15 1d 01...` | `station_event_1d` |
  | 39 | 0x1E | `19 22 00 1e 40...` -> `14 13 14 1e 10...` | `station_event_1e` |
  | 48 | 0x1F | `19 2b 00 1f 40...` -> `14 1b 10 1f 02...` | `station_event_1f` |
  | 57 | 0x20 | `19 35 00 20 40...` -> `14 1a 1a 20 10...` | `station_event_20` |
  | 66 | 0x21 | `19 3e 00 21 40...` -> `14 22 14 21 13...` | `station_event_21` |
  | 75 | 0x22 | `19 47 00 22 40...` -> `14 1f 1c 22 01...` | `station_event_22` |

  All other `0x19` records only have state `00 -> 01` (loaded, not progressed). The same `event_id`s name flags on
  other maps/templates; `tools/debug/events.py save <save> --template N` prints every changed record.

- Other template-related diffs in the save are junk from the 0x400-byte DMA copy that follows template 0; bytes
  `0x290..0x43F` are the first 0x1B0 bytes of template 1 / zeros, not a second flag table.

## Player/map coordinates (verified)

- IWRAM `0x03001900` = live map object table, **0x24 bytes per entry** (7 entries); entry 0 is the player.
  - `+0x00` u32 pointer to entity/sprite struct (player `0x03000820`)
  - `+0x18` u16 tile/collision-event code written into the map grid (player = 1)
  - `+0x1A` u8 **x tile** and `+0x1B` u8 **y tile** (player: `(19,29)` at station start)
  - `+0x1C..` movement/animation bytes
- Verified by walking (`work/qa/coords1`): right 90 frames -> x 19→28, down -> y 29→19, left -> x 28→21,
  up -> y 19→23. Read by movement code PCs `0x080031DC`/`0x080031DE`, map-grid writer `0x08003498`-`0x080034AC`.
- Grid written by `0x080034A6`: base EWRAM `0x0203DFA2`, cell = `(x * 47 + y) * 2` (47 columns, u16 event code).
- **Map id:** no single explicit "map id" byte found yet; the active map-event variant is the template index
  (station = 0) and the current coordinates are the two bytes above. Template 0 loads at station start; other
  templates likely correspond to other maps/chapters. Add a named map id when another map is reached and diffed.

## Tool

`python -X utf8 tools/debug/events.py save work/saves/field_story_open.sav --template 0` — decodes the save table
and lists every record changed versus the ROM template. `template N` lists a ROM template raw.
