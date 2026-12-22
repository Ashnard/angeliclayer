# Script review, 2026-12-22

All unique pages of `script/pages.tsv` read against the Japanese. Applied the same day (D11, D12). "Now" is the old text; "Better" gives the meaning, so the script's wording can
differ where the 22-cell limit forced it. IDs are page ids (`u` + unit + page).

## 1. Wrong meaning (fix first)

| Page | Now | Better | Why |
|---|---|---|---|
| u04a5fc_10 | When did I last see my sister Shuko? | When did you last see Shuko? | Shoko asks Misaki, who then answers "Back in kindergarten" |
| u06ccb4_04 | For Shuko... For the daughter of Shuko too... | I will beat you, Shuko... and your daughter too... | Follows "I will win"; he means against them |
| u061118_10, _11 | If we could attach a transmitter... If that could work... | If someone put a transmitter on Hikaru... it could be done. | Icchan suspects sabotage; now he seems to plan it |
| u052ce8_23 | The official meet is practice; it shows your flaws... | The tournament will teach you what practice cannot... | Reversed |
| u04e34c_03 | I entered an official tournament, so I am qualified! | She fought in a sanctioned match, so she qualifies! | He is talking about Misaki |
| u05e988_15 | Eat my sandwiches with me, Misakichi! | Let us eat the sandwiches Misakichi made! | Misaki made them |
| u0568fc_00 | Why do I have to face Hatoko?! | Why do you have to face Hatoko?! | Misaki is the one fighting |
| u055904_02 | I only hurt my arm, so I will heal soon. | It is only a small arm injury. She will heal soon. | Hatoko means the Angel |
| u059890_10 | Even if it was luck, I still won, so... | Well? Still going to say she won by luck...? | Tamayo is taunting the girls |
| u04fa38_13 | just borrow courage! | just go and learn from the stronger ones! | Idiom: 胸を借りる |
| u04c834_10 | So many... | All full, huh... | Every Layer is taken, which is why they pick on Misaki |
| u04d668_08 | H-here I go! | L-let us go! | Kyoko is leaving |
| u04e834_21 | see that white Angel at Tokyo Station! | see the white Angel from Tokyo Station! | She saw it there; it is not there now |
| u0452a8_18 (and _19) | W-we won...! / We won, we won | It won...! | Misaki is only watching Athena |
| u0452a8_11 | a small kid gets nothing... | being small is never any good... | Theme of the whole story |
| u05b230_00 | Misaki, you won... | Misaki won... | Yuko says it to Shuko in the stands |
| u058e8c_03 | You grew up kind, as you wished! | You are the kind girl I hoped for! | The mother's wish, which is why Maria cries |
| u071658_12 | No thanks. | No need to thank me. | Reads as a refusal |
| u0724bc_07, u07580c_02 | does he / He laughs | does she / She laughs | Sai is a woman |
| u06ff78_00 | Open the future / wings of Athena! | Wings of Athena, open the future! | Reads as "future wings" |
| u06583c_06 | Height and age do not matter in Angelic Layer, Misaki! | Win, Misaki... Win, and prove that height and age do not matter! | The plea itself was dropped |
| u055f0c_05 | trust Misaki and Hikaru... | trust myself and Hikaru... | Misaki speaking |
| u07b630_02 | Hatoko! Athena taught me... | Hatoko and Athena taught me that! | |
| u04f62c_00 | We will wait here with Kotaro. | Kotaro and I will wait here. | |
| u0549b8_24, _25 | Hikaru, Icchan fixed you up... Right?? | Icchan fixed Hikaru for me... Huh?? | She turns round and he has gone |
| u05e988_07 | Career does not matter! | Experience does not matter! | |

## 2. Lost or weakened jokes

| Page | Japanese joke | Now | Better |
|---|---|---|---|
| u04e34c_11 | Punishment: ハナからスパゲッティー, spaghetti through the nose (Ogata's stuffed-up "Faaai" follows) | Spaghetti from the start | Bzzt! Your punishment: spaghetti up the nose!! |
| u0634f8_10 | Order free "smiles" to go for the whole staff (the zero-yen smile at burger chains) | Smile and bring back takeout for everyone | Go to Mosdo Burger and order a smile to go for everyone here! |
| u0452a8_04, _06 | Misaki mishears the name; children correct her | Engemick Layer? / En-ge-lick!! | Angemic Layer? / An-gel-ic!! |
| u047f40_14 | Tamayo has squeezed Kotaro half to death | Kobayashi is worn out, though... | Um... I think Kobayashi is dying... |
| u0489f4_19, u04e834_22, u0549b8_01, u05a330_11, u06e760_04 | Icchan's catchphrase いっちゃんにょろよ | Five different versions, two without "nyoro" | One line everywhere: Icchan is here, nyoro~! |
| u0535bc_00 and 6 repeats | 抵抗はむいみだ | It is futile! / Futile! | Resistance is futile! |
| u03ecfc_00, u03ee44_00 | The last symbol is drawn as a heart in the game font | Ringo asks, forever! | Ringo is asking you, then the heart (the sign needs passing through the build) |
| u0489f4_13, u051ba4_00 | Tamayo always says みさきち | Misaki! | Misakichi! |
| u0724bc_19, _20 | Teasing "Ko-ta-ro-u... chan!!" | Ko-ta-ro-o... / ...chan!! | "-chan" appears nowhere else. For example: Ko-ta-ro... / Sweetie!! |
| u043364, u04342c, u043494 | The armour is named after demons and angels | Werie, Rostel, Oeireto | Verrier, Rosier (likely), Oeillet, to match Asmodeus, Balberith and Astaroth |
| いっちゃんさん (throughout) | Misaki adds a polite title to a nickname | Icchan | Icchan-san, now that honorifics are back (D12) |

## 3. Things a player will trip over

- u066f74_05: the Counter Strike hint shows `>`; the Japanese symbol is the R button. Write `R button`, as `L button` is.
- u0584e4_00: ends in a visible stray `&` ("next opponent?&").
- u071658_16: opening bracket never closed.
- u057274_14: "H-Shuko" should be "Sh-Shuko".
- u047ab8_02: "Suzuhara, new Angelic Layer, right?" is broken English: "You are new to Angelic Layer, right?"
- u042f90 Back Flip (a throw) and u0431d8 Backflip (an evade) look like the same move: rename the throw "Back Toss".
- u0662c0_03, u066608_06: Hatoko's title 常勝の女神, "goddess of victory", is missing. u05f8dc_41 omits that Ojiro was twice
  runner-up nationally.
- u0662c0_02: corner and Angel are in the opposite order to every other introduction.
- u05e1cc_00: 男子 is a schoolboy: BOY, not MAN.

## 4. Consistency

- Summon calls change between scenes. Pick one each: Misaki (beckon / lead / guide; Tamayo's scene fixes "beckon"),
  Sai (3 versions), Chitose (3), Ojiro (3), Shuko (2), Hatoko (2), Kyoko (3), Madoka (2), Kaede (2), Yuki (2), Yuko (2).
  "Dance in Layer, hear wind, Katarina!" is also missing its small words.
- Speaker tag for 受付: DESK (11 pages) and RECEPTION (42).
- Misaki says "Mom" all game but "Mother" in the last battle (u07b7c8_00, u07b82c_00, _01).
- Shuko's "O-chan" becomes "Ojiro" in u071658_11.
- Battle prompts: "Fight X! / Is that all right?" and "Battle X! / Are you sure?".
- Missing final punctuation: u055048_19, _21; u0554d8_01, _03; u0557ec_04; u0634f8_10, _17; u066608_04; u06ffe4_10, _11;
  u070400_05; and "MISAKI: Yes" at the reception desks (8 pages).

## 5. Stiff English (one cause)

The game font has no apostrophe (D8), so no line may use a contraction or a possessive. A simple search finds 710 pages
with forms such as "I will not", "let us" and "it is", plus phrases like "the Angel of Mom" and "the weakness of Hikaru".
Children and Icchan sound formal, and the longer forms force words out elsewhere. The font lookup at `0x08012D50` reads a
table of characters at `0x44A8C`, so an unused kanji there could be replaced by an apostrophe. Done:
`vwf.add_apostrophe`, seen in the emulator; the script now uses contractions and possessives.
