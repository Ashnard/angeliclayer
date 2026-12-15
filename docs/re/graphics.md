# Graphics text survey

In scope by default (decision D5): every tile-drawn Japanese element is redrawn in English.

## Confirmed rows

| # | Screen / element | Where | Source | Status |
|---|---|---|---|---|
| G1 | Title logo: `機動天使エンジェリックレイヤー` | title screen | title screen uses OBJ tiles `title_sp.acg` (logo art) + `title_sp.fnt` (small text/font) found in VRAM at 0x10200-0x11B3F via vramfind; exact tile rects for redraw TBD | pending |
| G2 | Title subtitle: `みさきと夢の天使達` | title screen, under the logo | same title block (`title_sp.*`) | pending |
| G3 | Title copyright: `(C)CLAMP/エンジェリック製作委員会・テレビ東京` and `(C)2001 EPOCH CO.,LTD.` | title screen bottom | same title block or font tiles drawn small | pending |
| G4 | Epoch logo screen: `エポック社` | boot, before title | `op_*`/boot assets in `ns` archive | pending |

| G5 | Opening prologue text pre-rendered as tiles: `それは「卵」の入った歯車でした。` / `その名は` / `「エンジェルエッグ」` / `その卵をもれなく機密と愛と勇気で` / `「天使」に育てていく` / `それが・・・` | opening (`op_*` sequence) | **`op_font.acg`** (ns archive, 16384 bytes = 512 4bpp tiles), maps `opfont1-4.asc`; rendered proof `work/ns/op_font4.png` | pending redraw |
| G6 | Title menu labels pre-rendered as tiles: `アドベンチャーストーリー`, `はじめから`, `つづきから`, `マイエンジェルストーリー`, `対戦`, `サウンドライブラリ`, `２人対戦` | title menu | **`title_sp.acg`** (ns archive, 16384 bytes = 512 4bpp tiles) + `title_sp.bin` / `title_sp.acl`; rendered proof `work/ns/title_sp_acg4.png` | pending redraw |

**Newly extracted notes (verified by rendering `work/ns/all/`):** `title_sp.acg` also holds the subtitle `みさきと夢の天使達`
and `PRESS START BUTTON`; `title_sp.fnt` (6464 bytes) holds small title/menu text glyph tiles;
`op_font.acg` is the opening prologue text; `op_en.acg` is the looping line art; `title_00.acg` is background art.
The large logo `機動天使エンジェリックレイヤー` tile source is still not isolated (82 unmatched title VRAM tiles),
and the Epoch logo `エポック社` uses `epoch.acg`/`epoch.asc` (matched by vramfind at VRAM 0x8020-0x8EDF).

## Font-drawn, not graphics (no redraw needed)

- All dialogue, menus, move lists, scenario labels (`シナリオ１ー４` at 0x4BDAC), save/config messages, speaker names.
- "PRESS START BUTTON", "GAME BOY"/"Nintendo" (boot logo) are already English or emulator-owned.

## Still to tour (phase 1/2 with the debug tool)

- Chapter/scenario title cards and area-name banners.
- Battle result/win/lose labels drawn as tiles.
- Game over screen, staff roll/credits, ending.
- Any name-entry keyboard or menu sheet drawn as tiles.
- Static sweep: `tiles.py sweep rom/angeliclayer.gba --fmt gba4 --out work/sweep` and review `index.tsv`; then
  decompress the `ns` archive and sweep the decompressed blocks (currently blocked on the codec).

**Done when** every Japanese-on-screen element from the marker tour and static sweep is either a known string or a row
in this table.
