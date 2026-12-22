# Fonts

Every font or glyph sheet the build reads ends up inside the released patch, so its licence must allow that. One row
per file; a font with no known licence doesn't go into a release.

| File | Source (URL, version) | Licence | Redistributable in a patch | Used for | Changes made |
|---|---|---|---|---|---|
| `fonts/Jersey15-Regular.ttf` | https://github.com/google/fonts/tree/main/ofl/jersey15 (Soft Type Project, 2023) | OFL 1.1 (`fonts/OFL-Jersey15.txt`) | yes, as rendered glyphs | subtitle, menu sprites (`tools/gfx_title.py`; the logo and battle banner letters are drawn for this project in `tools/logo.py` and `tools/gfx_battle.py`) | none |
| `fonts/Jersey10-Regular.ttf` | https://github.com/google/fonts/tree/main/ofl/jersey10 (Soft Type Project, 2023) | OFL 1.1 (`fonts/OFL-Jersey10.txt`) | yes, as rendered glyphs | title copyright footer (`tools/gfx_title.py`) | none |
