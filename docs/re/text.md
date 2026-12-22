# Text and encoding

## Summary (verified)

- Each text unit is a **NUL-terminated byte string** in ROM, usually with a second NUL pad after it.
- Text is **Shift-JIS / cp932**: 2-byte kana, kanji and full-width Latin; single-byte ASCII exists in cp932 but the
  renderer does not draw it inside a message (see the ASCII test below).
- Control codes are ASCII `%` sequences inside the same string. `%p` ends one message page; `%n` is a line break.
- A unit can hold many message pages. The opening scene block at 0x452A8 is a single NUL-terminated unit containing
  several `%p`-separated pages.
- The font supports **full-width Latin** (cp932 0x824F-0x829A) and draws it with the same 8-px cells as kana. This is
  the way to write English without new glyphs.

## Ranges and counts (verified with `tools/recon_text.py`)

- NUL-terminated Japanese-bearing strings in the whole ROM: 15,844 (includes code/data false positives).
- Text region: **0x3C3C4-0x7D88C**.
- Japanese-bearing strings in that region: 2,013; **1,954 start at a 4-aligned u32 pointer target**, totalling
  **227,175 bytes**.
- Story/event text starts around 0x40000 (`みさき：ふー、とうちゃくした・・・` is at 0x452B0 in a block at 0x452A8,
  referenced from literal pool 0x165E4).
- System/menu strings live at 0x3C3F0 onward (save/load/config messages), e.g. 0x3C3F0
  `%C大切な天使のかんりをおこないます`.
- Non-text islands inside the range: asset-name tables near 0x3C000-0x3C3C4, the raw glyph bank at
  0x7B900-0x7D600 (see `font.md`), and binary records around move tables. The phase-4 extractor must exclude them.

## Two copies of some messages (verified)

Save/prompt text appears at both 0x3C3F0+ and 0x3EB8C+ (same bytes). Grep for every copy before inserting; keep the
duplicates identical or update both through the build.

## Control codes (verified present; argument counts partly guessed)

Top codes by frequency in pointed text units:

| Code | Meaning (working) | Verified how |
|---|---|---|
| `%p` | end message page, wait for input | on-screen pages match `%p` boundaries |
| `%n` | line break | displayed line breaks line up |
| `%fN` | portrait/face id | portraits change at `%f` boundaries |
| `%flN` | face + palette? | often precedes `%s$XX` |
| `%s$XX` | speaker/name string id | speaker names change accordingly |
| `%C` | clear window before text | system messages start with it |
| `%cN` | text colour / style | colour changes after `%c4`/`%c8`/`%c0` |
| `%wtN` | wait N frames | pause lengths change with N |
| `%a`, `%af`, `%g`, `%z`, `%x`, `%B`, `%bc`, `%bl`, `%br`, `%i`, `%j`, `%t`, `%v`, `%w` | animation, camera, background and sound commands | guess; preserve them verbatim |

Rule for translation: **treat every `%`-token as opaque and keep it, in order**. Do not translate or reorder them.
Argument parsing is not needed to translate, only splitting at `%p`/`%n`.

## English encoding test (verified in emulator)

Test A: patched the opening line with single-byte ASCII `MISAKI: PHEW, I ARRIVED...` in `work/qa/test_ascii.gba`.
Result: no text box drawn (the renderer ignored the single-byte run). Do not use raw ASCII.

Test B: patched the same line with full-width cp932 `ＭＩＳＡＫＩ：ＰＨＥＷ！` in `work/qa/test_zenkaku.gba`.
Result: screenshot `work/qa/zen1/text.png` shows `MISAKI: PHEW!` in the normal dialogue box. This is the insertion
encoding.

- Full-width Latin is 2 bytes per character, exactly like Japanese, so box width is 8 px per character.
- The dialogue box shows about 29 cells per line; `%n` starts a new line.
- Keep the original byte length when inserting in place, or relocate the whole block (see `pointers.md`).

## Charset conversion

- Source decode: Python `cp932`. Script form (`script/pages.tsv`): plain cp932 text with `%`-tokens turned into
  `[token]` placeholders (e.g. `[p]`, `[n]`, `[f1]`, `[s$6e]`, `[a0,4,16]`). The build converts `[token]` back
  to `%token` and translates English to full-width cp932.
- **Verified punctuation (screenshots `work/qa/gt_test.png`, `work/qa/en4/text.png`):**
  - Works: letters `A-Z a-z` -> `Ａ-Ｚ ａ-ｚ` (0x8260- / 0x8281-), digits -> `０-９`, space -> U+3000,
    and punctuation `! # & ( ) * + - . / : ; < = > ? @ ~` (full-width forms).
  - **Broken/blank for full-width ASCII forms:** `" ' , $ % [ ] { } ^ _ ` | \` (map to missing/wrong glyph tiles).
  - Safe substitutes chosen in `tools/textcodec.py`: `,` -> `、` (U+3001), `"` toggles `「`/`」`, and
    dollar/percent are rejected by the lint (write DOLLARS, PERCENT).
  - Apostrophe -> U+2019 (cp932 0x8166), which the original font lacks: `vwf.add_apostrophe` adds it (see `font.md`).
  - Heart: the font draws U+221E (∞) as a heart. The script writes `♥` and the build converts it.
- The build validates every English page (`textcodec.page_problem`): ASCII (plus `♥`) only, no unsafe punctuation,
  balanced double quotes.
- A `tbl/` table mapping cp932 bytes to characters can be generated; `jp_left.py --sjis` works on the Japanese ROM
  without a table.

## Insertion safety (verified)

- `build.py` keeps a unit in place when the English cp932 bytes fit its original budget (zero-padded), otherwise
  appends it at 0x5FC018+ and rewrites every 4-aligned u32 pointer < 0x3B2685 that equals the old address.
- Manual test `work/qa/en4` relocated the opening unit and displayed `MISAKI: 「PHEW、 I AM!」` correctly.
- Identity build (`python -X utf8 build.py --identity`) rebuilds every unit from decoded JP and is byte-identical
  to the ROM (`build/identity.gba`).
