# Graphics text survey

In scope by default (decision D5): every tile-drawn Japanese element is redrawn in English.

## Confirmed rows

| # | Screen / element | Where | Source | Status |
|---|---|---|---|---|
| G1 | Title logo: `機動天使エンジェリックレイヤー` | title screen | title screen uses OBJ tiles `title_sp.acg` (logo art) + `title_sp.fnt` (small text/font) found in VRAM at 0x10200-0x11B3F via vramfind; exact tile rects for redraw TBD | pending |
| G2 | Title subtitle: `みさきと夢の天使達` | title screen, under the logo | same title block (`title_sp.*`) | pending |
| G3 | Title copyright: `(C)CLAMP/エンジェリック製作委員会・テレビ東京` and `(C)2001 EPOCH CO.,LTD.` | title screen bottom | same title block or font tiles drawn small | pending |
| G4 | Epoch logo screen: `エポック社` | boot, before title | `op_*`/boot assets in `ns` archive | pending |

Screenshot: `work/qa/setup/start/final.png` (title, 240x160); dump `work/qa/title_ppu/`.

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
