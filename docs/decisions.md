# Decisions

The user's rulings on scope, style and trade-offs, newest last. Read before asking the user anything; if a later
decision replaces one, mark the old one "replaced by D<n>" instead of deleting it. Binding term spellings live in
`glossary.md`; this file holds the why.

| # | Date | Question | Options offered | Decision and reason |
|---|---|---|---|---|
| D1 | 2026-12-14 | Honorifics and name order | keep (-san), drop; JP or Western order | Drop honorifics, Western order. Natural English flow. |
| D2 | 2026-12-14 | Romanization source for names | official art, earlier patch, Hepburn | Official English spellings from official Angelic Layer anime/manga materials; fall back to Hepburn for anything unpublished. |
| D3 | 2026-12-14 | Credits | stay Japanese, translate | Translate (matches D5: all graphics text in scope). |
| D4 | 2026-12-14 | Abbreviations | engine work first (default), abbreviate | Engine work first (default): widen boxes, VWF, or relocate before abbreviating; abbreviations only as a flagged last resort. |
| D5 | 2026-12-14 | Graphics text left in Japanese | none (default), list | None - every tile-drawn Japanese element (title, menus, banners, credits) is redrawn in English. |
| D6 | 2026-12-14 | Specs and plans | need approval, pre-approved | Pre-approved: keep going through checkpoints and report at the end. |
| D7 | 2026-12-14 | Git commit identity | user identity, repo-local placeholder | Repo-local placeholder because no global identity is configured; easy to change later. |
| D8 | 2026-12-14 | Punctuation with missing/broken game glyphs | engine/font edit vs substitutes | Use substitutes now: comma -> Japanese comma glyph, `"` pair -> `「」`, apostrophe forbidden (write full forms), `$`/`%` spelled out; revisit a font patch only if reviews demand it. |
| D9 | 2026-12-15 | Kana keyboard keys on the name-entry screen | redraw as Latin keys, leave kana input characters | Leave the kana keys as input characters: they are selectable characters, not interface labels, and the Latin A-Z/a-z keys remain available for English names. Redraw the mode and confirm labels (`KATAKANA`, `HIRAGANA`, `OK`) and the shared yes/no confirm dialog. |
| D10 | 2026-12-22 | Title logo style | plain pixel font (beta), redraw after the original | Redraw with more style while keeping true to the original: tall red serif letters with a pink edge, sweeps under the wings, `MOBILE ANGEL` on the crown where 機動天使 was. |
