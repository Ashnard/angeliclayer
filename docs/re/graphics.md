# Graphics text survey

Run `python -X utf8 tools/gfx_survey.py` from the root and open `work/survey/index.html`.
This reads the checked original dump and uses `tools/tiles.py`. No save or prior extraction needed.
Add `--sweep` for the complete raw ROM and archive scan. Generated files stay under work/.

- `archive.tsv` lists all 1,509 contiguous headers, compressed slot sizes and decoded lengths. Raw blocks are in `all/`.
- `maps.tsv` lists all 197 .asc maps. 195 have candidate previews. 63 of those reference cells outside the
  selected bank, shown as tile data filled with zeroes. Two m_pass maps lack a known tileset.
  Regular cells are little-endian u16 with flips and palette. Affine maps use byte indices, excluding CLRF metadata.
- `labels.tsv` lists 25 nonempty OBJ frames by source, decimal offset in the matching .bin, dimensions and first
  tile per object. Each object is two tiles high in 1D order. Previews are 2×, battle colours are diagnostic.
- `sweep/index.tsv` locates 3,226 raw sheets in gba4 and gba8. The 306 skips are flat fill or shorter than a tile.
  Use the index to find the source offset. Do not redraw the raw font banks.

## Redraw inventory

Decision D5 covers all Japanese graphics, including credits (D3). Rows below are verified by static reconstruction
unless qualified. G1/G2/G3/G6 are redrawn in English by `tools/gfx_title.py` (strings in `script/title_gfx.tsv`,
build.py patches `al_title.acg`, `al_title.asc`, `al_cc.asc`, `title_sp.fnt`, `title_sp.bin` with archive
compaction). G7/G9/G10 and the mode/confirm labels of G11 are redrawn by `tools/gfx_pause.py` with the small pixel
fonts in `tools/pixelfont.py`; changed map cells reuse only old label slots or free slots, and dynamic text cells keep
their original entries. G12/G13/G14 are redrawn by `tools/gfx_battle.py` (texts in `script/battle_gfx.tsv`; the game picks
one from the table at `0x0803F37C`, see `battle.md`). G4/G5/G8/G15/G16/G17 are redrawn by `tools/gfx_screens.py` (texts in `script/screens_gfx.tsv`, set in
the game's dialogue letters). All rows are done; the other event pictures, maps and loose sheets hold no readable Japanese.
To see a screen, call its routine from a scratch ROM: credits `0x1868`, link error `0x136C8` (needs `0x03003ABC` = 1 and
`0x03003AB8` not 3), event picture n `0x4ED4(n)` (table `0x39D3E0`, three names each: tiles, palette, map). Shared maps and duplicate tile copies need runtime checks
before edits.

| ID | Screen and element | Archive source / gallery key |
|---|---|---|
| G1 | Main 機動天使エンジェリックレイヤー logo — **done**: red serif `ANGELIC LAYER` with sweeps under the wings, black `MOBILE ANGEL` on the crown (`tools/logo.py`, D10) | al_title.acg and affine al_title.asc |
| G2 | みさきと夢の天使達 — **done**: `MISAKI AND THE DREAM ANGELS` | title_sp.fnt frame 72, palette bank 0 |
| G3 | Title production committee and TV Tokyo copyright — **done**: `©CLAMP/Angelic Production Committee, TV Tokyo` + `©2001 EPOCH CO., LTD.` | al_cc.asc uses al_title.acg; palette loaded from al_op01.acl (identical unused al_title.acl copy) |
| G4 | 株式会社エポック社 boot logo — **done**: `EPOCH CO., LTD.` | epoch.acg + epoch.asc, 4bpp |
| G5 | Opening narration from それは「夢」の入った卵でした。 through それが・・・ — **done** | op_font.acg + opfont1–4.asc |
| G6 | アドバンスストーリー, はじめから, つづきから, マイエンジェルストーリー, 対戦, サウンドライブラリ — **done**: `ADVANCE STORY`, `NEW GAME`, `CONTINUE`, `MY ANGEL STORY`, `BATTLE`, `SOUND LIBRARY` | title_sp.fnt frames 150/180/198/216/252/264, palette banks 1 (active) / 3 (greyed). `title_sp.acg` is an unreferenced duplicate (no code name reference; title nslog loads only title_sp.fnt), so its ２Ｐ対戦 tiles are dead data |
| G7 | Field pause labels 天使 / セーブ / そうさ / ヒント — **done**: `Angel`, `Save`, `Setup`, `Hints` | fld_win.acg + fld_win.asc |
| G8 | Link error and return to title — **done**: `Link error!` / `Returning to title` | errar.acg + errar.asc |
| G9 | Angel commands, design, switching, stats, modules and parameters — **done**: command menus, status, parameters, design, switching and module screens redrawn (compact `HAND`/`FOOT`/`DEF`/`ACC`/`EVA`/`POT`/`ATK`/`ATTR` labels for the tight stat/parameter cells); yes/no confirm box in al_kansp.acg + al_kansp.fnt is `Is this OK?` | al_kanri.acg with al_kanri, al_kanr2/3, al_type, al_chan, al_state, al_para, al_moju/2; al_kansp.acg + al_kansp.fnt |
| G10 | Equipment prompts and stats — **done**: `Equip Items and Armor`, `What will you equip?`, `Which Armor?`, `Which Item?`, `Armor`/`Item`, compact stat labels | al_soubi.acg with al_soubi, al_bougu, al_item |
| G11 | Kana keyboards, mode and confirm labels — **done** for labels: mode labels are compact `KATAKANA`/`HIRAGANA` with `OK`, and the confirm box in al_namsp.acg + al_namsp.fnt is `Is this OK?`. Kana keyboard keys stay kana input characters (D9); coordinate layout changes with input code | al_name.acg with al_name and al_name2; al_namsp.acg + al_namsp.fnt |
| G12 | Fight, offense, rhythm combination and defense banners — **done**: `ANGELIC FIGHT!!`, `OFFENSIVE TURN START!`, `RHYTHM COMBINATION!`, `DEFENSIVE TURN START!` | btl_sp1–4.fnt/.bin |
| G13 | Hikaru, player 1 and player 2 win/loss banners — **done**: `HIKARU  WIN !!`, `PLAYER 1  LOSE…` and so on | btl_sp5–9 and btl_spa.fnt/.bin |
| G14 | Game over and rounds 1–3 — **done**: `GAME OVER`, `ROUND 1`–`ROUND 3` | btl_spb–e.fnt/.bin. f/g English, h blank |
| G15 | Cast, staff, special thanks, companies and copyright — **done** | al_stf01–13.acg and matching .asc, shared al_stf.acl. al_end already reads END |
| G16 | Logos over Misaki on two event pictures — **done**: the title logo of G1, made smaller | evtbg_06.acg (colours from 128) and evtbg_33.acg, 8bpp |
| G17 | Logo, subtitle, release date and publisher — **done** | show.acg, 8bpp, unused: no code names it |

## Runtime evidence and gaps

After `python -X utf8 build.py --markers` run (`emu.py` is a local emulator runner, not in this repo)

    emu.py build/angeliclayer_markers.gba --out work/qa/survey --route tools/routes/boot.txt --script tools/debug/nslog.lua --shots 420,540,600,780,1800 --sheet --smoke

The sheet and log confirm the Epoch, title and menu sequence and the opening story marker (story_open).
Title loads title_sp.bin/fnt/acl, al_title.acg/asc and al_cc.asc. The logo is separate from the menu sprites.
The prologue loads without skipping the intro (earlier log in work/qa/loadertest).

Phase 1 stays open until the marker tour covers chapter cards, area signs, battle, link, name entry,
game over, ending and credits. Check small signs, evtbg_06, m_pass and incomplete maps in the emulator.
Repeated character sheets were sampled. The static scan cannot rule out scattered lettering or tell which
duplicate copies are live. Record new Japanese elements here with scene and source.
