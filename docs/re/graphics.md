# Graphics text survey

In scope by default (decision D5): every tile-drawn Japanese element is redrawn in English.

## Confirmed rows

| # | Screen / element | Where | Source | Status |
|---|---|---|---|---|
| G1 | Title logo: `機動天使エンジェリックレイヤー` | title screen | **`title_sp.fnt`** (ns archive, 6464 bytes = 202 4bpp tiles, 16-col sheet) with palette bank 1 of `title_sp.acl`; proof `work/ns/title_logo_clean.png` and `work/ns/title_fnt_palettes.png` | identified; redraw pending |
| G2 | Title subtitle: `みさきと夢の天使達` | title screen, under the logo | same `title_sp.fnt` sheet (palette bank 1) | identified; redraw pending |
| G3 | Title copyright: `(C)CLAMP/エンジェリック製作委員会・テレビ東京` and `(C)2001 EPOCH CO.,LTD.` | title screen bottom | same title block or font tiles drawn small | pending |
| G4 | Epoch logo screen: `エポック社` | boot, before title | `op_*`/boot assets in `ns` archive | pending |

| G5 | Opening prologue text pre-rendered as tiles: `それは「卵」の入った歯車でした。` / `その名は` / `「エンジェルエッグ」` / `その卵をもれなく機密と愛と勇気で` / `「天使」に育てていく` / `それが・・・` | opening (`op_*` sequence) | **`op_font.acg`** (ns archive, 16384 bytes = 512 4bpp tiles), maps `opfont1-4.asc`; rendered proof `work/ns/op_font4.png` | pending redraw |
| G6 | Title menu labels pre-rendered as tiles: `アドベンチャーストーリー`, `はじめから`, `つづきから`, `マイエンジェルストーリー`, `対戦`, `サウンドライブラリ`, `２人対戦` | title menu | **`title_sp.fnt`** sheet (also `title_sp.acg` sprites + `title_sp.bin` frame data; palette `title_sp.acl` bank 1); proof `work/ns/title_logo_clean.png` | identified; redraw pending |

**Newly extracted notes (verified by rendering `work/ns/all/`):** `title_sp.fnt` (6464 bytes, 4bpp tiles, palette
bank 1 of `title_sp.acl`) holds the large logo `機動天使エンジェリックレイヤー`, `ANGELIC LAYER`, subtitle
`みさきと夢の天使達`, `PRESS START BUTTON` and all title menu labels — proof `work/ns/title_logo_clean.png`.
`title_sp.acg` holds companion sprites (207 matched tiles at OBJ VRAM), `op_font.acg` is the opening prologue text,
`op_en.acg` is the looping line art, `title_00.acg` is background art. Asset loading order at boot (logged with
`tools/debug/nslog.lua`, `work/qa/loadertest/log.txt`): f308 op_wing.bin/fnt, f309 title_sp.bin, f311 title_sp.fnt,
f315 title_sp.acl, f316 epoch.acg, f325 epoch.asc, f327 op_en.acg, f336 op_en.asc, f337 epoch.acl, f631 op_en.acl,
f760 op_egg.acg, f807 op_egg.acl, f808 op_egg.asc, f814 op_font.acg, f836 opfont1.asc.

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
