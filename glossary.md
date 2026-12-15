# Glossary - Angelic Layer: Misaki and the Dream Angels

Binding for every translator and reviewer. Agents propose additions in reports; only the controller edits this file.

## Rulings (asked of the user once; options and reasons in docs/decisions.md)
- Honorifics: dropped. Name order: Western (given name first).
- Romanisation source: official English spellings (anime/manga); Hepburn where no official spelling exists.
- Credits: English.
- Register / flavour: keep the anime's light, energetic tone. Sound effects: italic emphasis, e.g. *Slam!*.
- Abbreviations: full names and terms everywhere; prefer engine changes over shortening.

## Style rules (script-side English is plain ASCII + `[token]` controls)
- The build converts ASCII to the game's full-width font. Write normal English ASCII; never write full-width
  characters yourself.
- **Punctuation that works automatically:** `. ! ? : ; ( ) - / & # * + < = > @ ~` and `,` (build maps `,` to
  the Japanese comma glyph); `"` pairs become `「...」` automatically. Use `...` for ellipses (each dot is one cell).
- **Forbidden characters (build rejects them):** apostrophe `'` (write full forms: DO NOT, I AM, IT IS, CANNOT;
  avoid possessives with 's — rephrase "the Angel of Misaki" or "Misaki's" is not allowed), `$` (write DOLLARS),
  `%` (write PERCENT), `_ ^ ` | \ [ ] { }`.
- Keep every `[token]` control code (e.g. `[n]`, `[f1]`, `[wt20]`, `[s$6e]`) exactly as present; only `[n]` line
  breaks may be added or moved freely. Do not reorder the other tokens.
- Line budget: `max` column is the safe character count per line (22 for story pages at present). Use `[n]` to wrap
  long lines into the box's rows (up to 3 lines) rather than shortening names.
- Preserve leading/trailing spaces exactly where the JP shows them (e.g. `[n]　　　　` indentation becomes spaces in
  English, usually 2-6 spaces to align continuation lines).

## Characters
| JP | EN | max | notes | Avoid |
|---|---|---|---|---|

## Places
| JP | EN | max | notes | Avoid |
|---|---|---|---|---|

## Items / skills / terms
| JP | EN | max | notes | Avoid |
|---|---|---|---|---|

## Decisions from earlier batches
- <batch> <JP> -> <EN> (reason)
