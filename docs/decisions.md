# Decisions

The user's rulings on scope, style and trade-offs, newest last. Read before asking the user anything; if a later
decision replaces one, mark the old one "replaced by D<n>" instead of deleting it. Binding term spellings live in
`glossary.md`; this file holds the why.

| # | Date | Question | Options offered | Decision and reason |
|---|---|---|---|---|
| D1 | 2026-12-14 | Honorifics and name order | keep (-san), drop; JP or Western order | Drop honorifics, Western order. Natural English flow. Honorifics part replaced by D12. |
| D2 | 2026-12-14 | Romanization source for names | official art, earlier patch, Hepburn | Official English spellings from official Angelic Layer anime/manga materials; fall back to Hepburn for anything unpublished. |
| D3 | 2026-12-14 | Credits | stay Japanese, translate | Translate (matches D5: all graphics text in scope). |
| D4 | 2026-12-14 | Abbreviations | engine work first (default), abbreviate | Engine work first (default): widen boxes, VWF, or relocate before abbreviating; abbreviations only as a flagged last resort. |
| D5 | 2026-12-14 | Graphics text left in Japanese | none (default), list | None - every tile-drawn Japanese element (title, menus, banners, credits) is redrawn in English. |
| D6 | 2026-12-14 | Specs and plans | need approval, pre-approved | Pre-approved: keep going through checkpoints and report at the end. |
| D7 | 2026-12-14 | Git commit identity | user identity, repo-local placeholder | Repo-local placeholder, because no global identity was configured. Replaced by D13. |
| D8 | 2026-12-14 | Punctuation with missing/broken game glyphs | engine/font edit vs substitutes | Use substitutes now: comma -> Japanese comma glyph, `"` pair -> `「」`, apostrophe forbidden (write full forms), `$`/`%` spelled out; revisit a font patch only if reviews demand it. Apostrophe part replaced by D11. |
| D9 | 2026-12-15 | Kana keyboard keys on the name-entry screen | redraw as Latin keys, leave kana input characters | Leave the kana keys as input characters: they are selectable characters, not interface labels, and the Latin A-Z/a-z keys remain available for English names. Redraw the mode and confirm labels (`KATAKANA`, `HIRAGANA`, `OK`) and the shared yes/no confirm dialog. |
| D10 | 2026-12-22 | Title logo style | plain pixel font (beta), redraw after the original | Redraw with more style while keeping true to the original: tall red serif letters with a pink edge, sweeps under the wings, `MOBILE ANGEL` on the crown where 機動天使 was. |
| D11 | 2026-12-22 | Apostrophe, and the script review | keep D8 (full forms only), add an apostrophe to the font | Add the apostrophe, use contractions and possessives, and apply every fix in `docs/polish.md`. `tools/vwf.py` draws it in the slot of 繋, a kanji no text uses. |
| D12 | 2026-12-22 | Honorifics, again | keep D1 (dropped), bring them back | Bring them back and rework the dialogue around them. They carry jokes (Icchan-san, "Ko-ta-ro... -chan!!") and show who is close to whom. Name order stays Western; the exact rule is in `glossary.md`. |
| D13 | 2026-12-22 | Project identity and repo contents | placeholder identity, the owner's GitHub account | The project belongs to GitHub user Ashnard: all commits use that account's private noreply address. Assistant tooling and working notes stay on the owner's disk and out of git, including its history. |
| D14 | 2026-12-22 | Spanish version | asked for by the owner: Latin American Spanish | A second language in the same repository: `build.py --lang es` with the text in `script/es/`. Neutral Latin American Spanish (`tú`, `ustedes`), same honorifics and name order as the English (D12); details chosen while translating are in `glossary_es.md`. |
| D15 | 2026-12-22 | English that reads stilted | asked for by the owner: a general review of the English | Rewrite the whole script as natural English, with full sentences. Lines use the real width of the box (176 pixels) instead of 22 letters, which had forced clipped phrasing. `tools/english.py` merges and wraps the text. |
