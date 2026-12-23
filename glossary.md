# Glossary - Angelic Layer: Misaki and the Dream Angels

Binding for the whole script: use these names, terms and style rules everywhere.

## Rulings (asked of the user once; options and reasons in docs/decisions.md)
- Honorifics (D12): kept exactly where the Japanese has one on a name: -chan, -san, -kun, -sama ("Icchan-san",
  "Misaki Suzuhara-san"). A name without one in the Japanese gets none. In a pause, the honorific follows it
  ("Tamayo... -chan?"). せんぱい is senpai. Family words and job titles stay English (Mom, Sis, Aunt Shoko, Chief Mihara,
  "number 15"), and so do おきゃくさま and みなさん. Name order: Western (given name first).
- Romanisation source: official English spellings (anime/manga); Hepburn where no official spelling exists.
- Credits: English.
- Register / flavour: keep the anime's light, energetic tone. Sound effects: italic emphasis, e.g. *Slam!*.
- Abbreviations: full names and terms everywhere; prefer engine changes over shortening.

## Style rules (script-side English is plain ASCII + `[token]` controls)
- The build converts ASCII to the game's full-width font. Write normal English ASCII; never write full-width
  characters yourself.
- **Punctuation that works automatically:** `. ! ? : ; ( ) - / & # * + < = > @ ~` and `,` (build maps `,` to
  the Japanese comma glyph); `"` pairs become `「...」` automatically. Use `...` for ellipses (each dot is one cell).
- **Apostrophe `'`:** allowed since D11 (the build adds the glyph to the font). Characters speak with contractions
  (I'm, don't, let's, it's) and possessives (Misaki's Angel); keep the full form at the end of a sentence ("yes, she
  is"), before a pause ("I am...") and where a character is being stiff or emphatic on purpose.
- **Heart `♥`:** the one non-ASCII character allowed; the build writes the game's own heart glyph for it.
- **Forbidden characters (build rejects them):** `$` (write DOLLARS), `%` (write PERCENT), `_ ^ ` | \ [ ] { }`.
- Keep every `[token]` control code (e.g. `[n]`, `[f1]`, `[wt20]`, `[s$6e]`) exactly as present; only `[n]` line
  breaks may be added or moved freely. Do not reorder the other tokens.
- Line budget: a dialogue line holds 176 pixels, about 28 letters, and a box holds 3 lines; `batches.py check` measures
  them. Only `[C]` prompts keep the limit of 22 letters. `tools/english.py` breaks the lines: use the space for whole,
  natural sentences instead of clipping them.
- Write what the character would say in English, not the Japanese word for word: "Good luck!" or "Go get 'em!" for
  がんばって, "Let's have a match" for 対戦しよう. Read each line aloud; if nobody would say it, rewrite it.
- Preserve leading/trailing spaces exactly where the JP shows them (e.g. `[n]　　　　` indentation becomes spaces in
  English, usually 2-6 spaces to align continuation lines).

## Characters
| JP | EN | max | notes | Avoid |
|---|---|---|---|---|
| 鈴原みさき / みさき | Misaki Suzuhara / Misaki | | main character, 12-year-old | |
| 三原一郎 / いっちゃん | Ichiro Mihara / Icchan | | eccentric creator of Angelic Layer | I-chan, Itchan |
| 小林虎太郎 / 虎太郎 | Kotaro Kobayashi / Kotaro | | Misaki's classmate and friend | Tora |
| 小林鳩子 / 鳩子 | Hatoko Kobayashi / Hatoko | | Kotaro's younger sister | |
| 木崎珠代 / 珠代 | Tamayo Kizaki / Tamayo | | Misaki's friend | |
| 浅見祥子 / 祥子 | Shoko Asami / Shoko | | Misaki's aunt, newscaster | Shouko, Sachiko |
| 三原王二郎 / 王二郎 | Ojiro Mihara / Ojiro | | Icchan's brother / rival | Ohjiro |
| ヒカル | Hikaru | | Misaki's Angel | |
| ヒカルちゃん | Hikaru-chan / Hikaru | | Hikaru-chan only from the receptionist; elsewhere it is ヒカル + ちゃんと ("properly") | |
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
| 岬 / 岬了 | Ryo Misaki / Ryo / Misaki / RYO | | character, surname Misaki (not Misaki Suzuhara), speaker tag RYO; 岬くん = Misaki-kun, 岬さん = Misaki-san (sharing Misaki's name is the joke) | |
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
| 柴田まりあ / まりあ | Maria Shibata / Maria | | rival Deus, Angel Tsubaki | |
| 聖 / ひじり | Hijiri | | Maria's frail younger brother | |
| 有栖 / ありす | Arisu | | Madoka's younger sister, creator of Mao | Aris |
| 藤崎円香 / 円香 | Madoka Fujisaki / Madoka | | Deus of Mao | |
| 斉藤楓 / 楓 | Kaede Saito / Kaede | | Deus of Blanche | Saitou |
| 城乃内最 / 最 | Sai Jonouchi / Sai | | Deus of Shirahime, the "Ice Machine" | Jounouchi |
| 田中千歳 / 千歳 | Chitose Tanaka / Chitose | | tall Deus of Elaine | |
| 稲田修二 / 修二 | Shuji Inada / Shuji | | Angelic Layer employee, Deus of SI174 | |
| 瀬戸林子 / 林子 | Ringo Seto / Ringo | | idol and Deus of Ranga | |
| シュウ | Shu | | three-time champion Deus | Shuu |
| 夕子 | Yuko | | Hatoko's friend (speaker tag YUKO) | |
| ひろみ | Hiromi | | operator assisting Ojiro | |
| ナターシャ | Natasha | | Angel | |
| アイスマシーン | Ice Machine | | epithet for Sai Jonouchi | |
| ダンシングスタート | Dancing Start | | Ringo's battle call | |
| エンジェリック、ファイト！ / エンジェリック！！ファイト！！ | Angelic Fight!! | | host's battle-start call | |
| エンジェル、降臨！！ | Angel, descend!! | | standard summon call | |
| エントリィーー！！　エンジェル！！ | Entryyy!! Angel!! | | host's entry call | Entries!! Angels!! |
| イーストコーナー / ウエストコーナー | East corner / West corner | | host's corner calls | |
| 関西大会 | Kansai Tournament | | regional championship | |
| 関東大会 | Kanto Tournament | | regional championship | |
| 関東よせん | Kanto preliminaries / Kanto prelims | | Kanto preliminary rounds | |
| ウンピョウ | Unpyo | | Angel built by Arisu and Madoka | |
| モスドバーガー | Mosdo Burger | | burger shop | |
| 王ちゃん | O-chan | | Shuko's nickname for Ojiro | |
| つうしん対戦 | Link Battle | | two-player battle mode | |
| つうしん対戦レイヤー | Link Battle Layer | | | |
| 移動フェーズ | Move Phase | | battle phase | |
| モジュール選択フェーズ | Module Pick Phase | | battle phase | |
| リズムコンビネーション | Rhythm Combination | | battle tutorial term | |
| レイヤーアウト | Layer Out | | battle term | |
| ディフェンシブターン | Defense Turn | | battle phase | |
| カウンターストライク | Counter Strike | | counter move | |
| 返しぞくせい | Counter | | module attribute (Counter Module) | |
| マイエンジェルストーリー | My Angel Story | | game mode | |
| 男Ａ / 男Ｂ / 女Ａ / 女Ｂ | Man A / Man B / Woman A / Woman B | | crowd labels | |
| 男の子Ａ / 男の子 | Boy A / Boy | | crowd labels | |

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
| しのおどり / しのおどり２ | Dance of Death / Dance of Death 2 | | Mao's move | |
| 風彩龍刃 | Windy Dragon Blade | | Ranga's special move | |
| アストラルエミッション | Astral Emission | | Athena's special move | |
| ローリングサンダー / ＣＴＲローリングサンダー | Rolling Thunder / CTR Rolling Thunder | | Suzuka's special move | |
| ミドルキック | Middle Kick | | tutorial move | |
| アッパーカット | Uppercut | | move | |
| キャッチアンドスロー | Catch and Throw | | move | |
| マジックガード | Magic Guard | | Wizard's move | |
| レッグロックスロー | Leg Lock Throw | | move (CTR Leg Lock Throw) | |
| バックてん | Backflip | | move and tutorial term | Back Turn |
| バックフリップ | Back Toss | | throws the enemy behind you; not the backflip move above | Back Flip |
| むごんのふくじゅう | Silent Obedience | | move | Silent Revenge |
