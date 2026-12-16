# Angelic Layer: Misaki and the Dream Angels English translation

Unofficial English fan translation of **Angelic Layer: Misaki and the Dream Angels** (Game Boy Advance, Epoch, 2001): the source text and tools that build the patch.

**First beta build:** v0.9-beta (2026-12-15). This is a work-in-progress beta: all dialogue, tutorials, system text, move/item text and the main title/menu graphics are English, while some remaining tile-drawn graphics are still Japanese. See the status table and known issues below.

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
| Title screen, logos, graphics with text | Partially translated: title logo, subtitle, copyright footer and main menu done; remaining tile-drawn graphics still Japanese |
| Name entry | Prompts translated; kana keyboard graphics still Japanese |
| Credits roll | Credits graphics still Japanese |

**Graphics still Japanese (pending redraw):** boot logo; opening narration; field pause labels; Angel management, equipment and name-entry screens; battle/tutorial command banners, win/loss banners and round banners; staff credits and closing logos. The full survey is in `docs/re/graphics.md`.

## Known issues

- Remaining tile-drawn graphics listed above are still Japanese; they are tracked in `docs/re/graphics.md`.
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

The build produces `build/angeliclayer_en.gba` (8,388,608 bytes, CRC32 668A39AB, SHA-1 8e550de41c73ac6cb38f0bc71af4fcdc5ceb3e02) for the current beta.

## Emulator testing

Cold-boot smoke tests were run in the bundled Mesen CE build (`tools/mesen/`, see `tools/mesen/SOURCE.txt`) with the GBA BIOS in `tools/mesen/Firmware/gba_bios.bin`.

## Licence

Tools and English translation: MIT. The original Japanese text in `script/` is Epoch's and is included only so the translation can be checked against it. Angelic Layer: Misaki and the Dream Angels is (c) Epoch; this project is not affiliated with them. Do not share patched ROMs.

The translation was made with extensive AI assistance. Corrections are very welcome.
