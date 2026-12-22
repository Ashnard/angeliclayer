# Angelic Layer: Misaki and the Dream Angels English translation

Unofficial English fan translation of **Angelic Layer: Misaki and the Dream Angels** (Game Boy Advance, Epoch, 2001): the source text and tools that build the patch.

**First beta build:** v0.9-beta (2026-12-15). This is a work-in-progress beta: all dialogue, tutorials, system text, move/item text, the main title/menu graphics, the field pause menu and the Angel/equipment/name-entry menus are English, while some remaining tile-drawn graphics (boot logo, opening narration and credits) are still Japanese. The battle banners are English in builds from this repo, but not yet in the published beta. See the status table and known issues below.

**Just want to play?** Apply the BPS patch from the release zip to a clean dump of the Japanese game with any BPS patcher (for example RomPatcher.js, flips or beat). This repository holds no game data you can play; you need your own dump of the Japanese game. The patch contains no original ROM data, and no pre-patched ROM is distributed.

## Screenshots

![Title screen](docs/screenshots/01-title.png)

*Title screen*

![Main menu](docs/screenshots/02-main-menu.png)

*Main menu*

![Opening story dialogue](docs/screenshots/03-opening.png)

*Opening story dialogue*

## Translation status

| Part | Status |
|---|---|
| Dialogue / story | Translated (all 3,248 Japanese-bearing script pages; per-batch review fixes applied; minor polish and full story pass pending) |
| Tutorials | Translated (opening lesson, battle tutorial, Wizard's advanced tutorial and staff hints) |
| Menus, items, skills, system messages | Translated in the script text (menus, items, moves, modules, points, save/config prompts, battle messages) |
| Field pause menu and submenus | Translated graphics: `Angel`, `Save`, `Setup`, `Hints`; Angel command/status/parameter/module/design/switch screens; equipment screens; shared `Is this OK?` yes/no confirm dialog |
| Title screen, logos, graphics with text | Partially translated: title logo, subtitle, copyright footer, main menu and battle banners done; remaining tile-drawn graphics still Japanese |
| Name entry | Prompts, mode labels (`KATAKANA`/`HIRAGANA`), `OK` and confirm dialog translated; kana keyboard keys remain as input characters (Latin keys are also available) |
| Credits roll | Credits graphics still Japanese |

**Graphics still Japanese (pending redraw):** boot logo; opening narration; link error screen; staff credits and closing logos. The kana keys on the name-entry keyboard are input characters rather than labels (see decision D9). The full survey is in `docs/re/graphics.md`.

## Known issues

- Remaining tile-drawn graphics listed above are still Japanese; they are tracked in `docs/re/graphics.md`. The name-entry kana keyboard keys remain kana input characters (Latin keys are available for English names).
- Deferred Minor review notes have not yet been consolidated into a polish pass, and the full chapter story pass and visual-QA tour have not run yet.
- Report bugs with an issue: untranslated text, typos, overflow, crashes. Attaching a savestate helps most.

## What's here

| Path | What it is |
|---|---|
| `script/` | Every text block: original Japanese and English. Translation fixes go here. |
| `glossary.md` | Binding names, terms and style rules. |
| `build.py` | One-command patched ROM builder. |
| `tools/` | Python build chain: extract, insert, lint, patch, release. |
| `tests/` | Test suite (ROM-dependent tests skip when the ROM is absent). |
| `docs/re/` | Reverse-engineering notes. |
| `docs/decisions.md`, `docs/status.md`, `docs/status.json` | Rulings with their reasons; current progress and open bugs; each phase's check and whether it passed. |
| `docs/fonts.md` | Fonts used and their licences. |

## Build your own patched ROM

Needs Python 3.12+ and your own dump of the Japanese game.

```sh
git clone <this repository>
cd angeliclayer
# copy your dump to: rom/angeliclayer.gba
#   8,388,608 bytes, CRC32 B21EE600, MD5 1950bec3827a706bcf603bf27794c270,
#   SHA-1 1a93edf81ca484201c97e365777186714694c077
#   (the build refuses any other dump, see rom.sha1)
python -X utf8 build.py          # -> build/angeliclayer_en.gba
python -X utf8 tools/check.py    # tests + text lint
```

The build produces `build/angeliclayer_en.gba` (8,388,608 bytes, CRC32 C188299B, SHA-1 1b96af8bd4055e23ebfae0a559693b90bfc2821a). The published v0.9-beta was CRC32 2B05CD0D, SHA-1 3dca92ed5343d585164604fee3beb8a406076c4a.

### Optional: faster battles and running

`python -X utf8 build.py --qol` also writes `build/angeliclayer_en_qol.gba`, the same translation with these changes:

- Battle menus, camera moves and turn banners take about half the time. The timing bar in a clash keeps its original speed.
- Hold B to speed up hits and damage.
- Menu and map fades take 9 frames instead of 32.
- Walking no longer stalls for a frame on every tile, and holding B runs at double speed.

Saves work in both versions. Emulator savestates may not: load a normal save when you switch.

## Emulator testing

Cold-boot smoke tests were run in the bundled Mesen CE build (`tools/mesen/`, see `tools/mesen/SOURCE.txt`) with the GBA BIOS in `tools/mesen/Firmware/gba_bios.bin`.

## Licence

Tools and English translation: MIT. The original Japanese text in `script/` is Epoch's and is included only so the translation can be checked against it. Angelic Layer: Misaki and the Dream Angels is (c) Epoch; this project is not affiliated with them. Do not share patched ROMs.

The translation was made with extensive AI assistance. Corrections are very welcome.
