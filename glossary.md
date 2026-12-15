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
| 鈴原みさき / みさき | Misaki Suzuhara / Misaki | | main character, 12-year-old | Misaki-chan, Suzuhara-san |
| 三原一郎 / いっちゃん | Ichiro Mihara / Icchan | | eccentric creator of Angelic Layer | I-chan, Itchan |
| 小林虎太郎 / 虎太郎 | Kotaro Kobayashi / Kotaro | | Misaki's classmate and friend | Tora |
| 小林鳩子 / 鳩子 | Hatoko Kobayashi / Hatoko | | Kotaro's younger sister | Hatoko-chan |
| 木崎珠代 / 珠代 | Tamayo Kizaki / Tamayo | | Misaki's friend | Tamayo-chan |
| 浅見祥子 / 祥子 | Shoko Asami / Shoko | | Misaki's aunt, newscaster | Shouko, Sachiko |
| 三原王二郎 / 王二郎 | Ojiro Mihara / Ojiro | | Icchan's brother / rival | Ohjiro |
| ヒカル | Hikaru | | Misaki's Angel | Hikaru-chan |
| 鈴鹿 | Suzuka | | Angel | |
| マオ | Mao | | Angel | |
| エンジェル | Angel | | fighting doll | |
| デウス | Deus | | Angel controller/owner | |
| レイヤー | Layer | | battle arena / game | |
| エンジェルエッグ | Angel Egg | | starting item | |
| エンジェリックレイヤー | Angelic Layer | | the game/sport | |
| 〒ボタン | D-pad | | control-cross button | |
| αタイプ / βタイプ | Type Alpha / Type Beta | | control settings | |
| 林子 | Ringo | | character | |
| 円香 | Madoka | | character | |
| 楓 | Kaede | | character | |
| 最 | Sai | | character | |
| 萩子 | Shuko | | in-game furigana しゅうこ; use Shuko | Hagiko |
| 京子 | Kyoko | | character | |
| アテナ | Athena | | champion Angel | |
| エレーン | Elaine | | Angel | |
| 白姫 | Shirahime | | Angel | |
| ブランシェ | Blanche | | Angel | |
| ランガ | Ranga | | Angel | |
| 椿 | Tsubaki | | Angel | |
| バスケス | Vasquez | | character | |
| カタリナ | Katarina | | Angel | |
| クイーン | Queen | | Angel | |
| SI174号 | SI174 | | | |
| シャドウパンサー | Shadow Panther | | Angel | |
| ハイパーモード | Hyper Mode | | | |
| フィジカル | Physical | | stat/gauge | |
| きあいため | Spirit Charge | | move | |
| マテル | Mater | | Angel | |
| ぼうぐ | Armor | | equipment type | |
| エンジェルポイント | Angel Points | | currency | |
| エントリーコール | entry call | | | |
| αボタン / βボタン | A button / B button | | | |
| 山の手せん | Yamanote Line | | train line | |
| えびす駅 | Ebisu Station | | | |
| ラビットぐみ | Rabbit class | | school class | |
| ようとうぶ | kindergarten | | Eriol Academy kindergarten | |
| 尾形 | Ogata | | character | |
| 司会者 | Host | | announcer | |
| 店員 | Clerk | | shop clerk | |
| 警備員 | Guard | | | |
| みさきち | Misakichi | | Tamayo's nickname for Misaki | |
| チーフ | Chief | | Icchan's title | |
| しんかんせん | Shinkansen | | bullet train | |
| 真理子 | Mariko | | character | |
| 葵 | Aoi | | character | |
| みつお | Mitsuo | | character | |
| 笠井ゆうき / ゆうき | Yuki Kasai / Yuki | | character | |
| エンジェルカード | Angel Card | | | |
| でんきムチ | Electric Whip | | move | |
| ラリアット | Lariat | | move | |
| ピッフル | Piffle | | | |
| 大会会場 | Tournament Hall | | place | |
| マイエンジェルモード | My Angel Mode | | game mode | |
| 氷川優子 | Yuko Hikawa | | character | |
| 高速の鈴鹿 | Flash Suzuka | | Suzuka move/epithet | |
| 岬 / 岬了 | Ryo Misaki / Ryo / Misaki / RYO | | character, surname Misaki (not Misaki Suzuhara), speaker tag RYO | |
| にょろ | Nyoro | | Icchan's chant/sound | |
| ピッフルプリンセス | Piffle Princess | | store/venue | |
| 藤森 | Fujimori | | character | |
| 山田知子 | Tomoko Yamada | | character | |
| 一般人Ａ / 一般人Ｂ | Bystander A / Bystander B | | crowd | |
| 女子Ａ / 女子Ｂ | Girl A / Girl B | | crowd | |
| コンセントレーション | Concentration | | battle resource | |
| モジュール | Module | | equipped moves | |
| アイテム | Item | | | |
| シナリオ | Scenario | | story chapter | |

## Places
| JP | EN | max | notes | Avoid |
|---|---|---|---|---|
| 東京 | Tokyo | | | |
| 和歌山 | Wakayama | | | |
| エリオル学園 | Eriol Academy | | Misaki's school | |

## Items / skills / terms
| JP | EN | max | notes | Avoid |
|---|---|---|---|---|
| ウィザード | Wizard | | tutorial opponent | |
| アンジェル? | | | | |

## Decisions from earlier batches
- (none yet; batches b001-b024 split into work/tl, unassigned)
