# Angelic Layer: Misaki and the Dream Angels – English and Spanish translation

**English** | [Español](#español)

An unofficial fan translation of **Angelic Layer: Misaki and the Dream Angels** (Game Boy Advance, Epoch, 2001) into
English and Latin American Spanish. The story, menus, battles and artwork are translated, and an optional version speeds up
battles and walking.

![Nine screenshots: title screen, opening narration, event art, story dialogue, battle banner, battle dialogue, Angel menu, status screen and module list](docs/screenshots/showcase.png)

## How to patch

You need your own dump of the Japanese game. No ROM is included here, and patched ROMs must not be shared.

1. **Check your dump.** It must match exactly:

   | Size | CRC32 | SHA-1 |
   |---|---|---|
   | 8,388,608 bytes | `B21EE600` | `1a93edf81ca484201c97e365777186714694c077` |

2. **Get a patch.** Download one `.bps` file from the [Releases page](https://github.com/Ashnard/angeliclayer/releases):
   `EN` is English and `ES` is Spanish, each as a normal version or a [QoL version](#normal-or-qol).
3. **Apply it** to the Japanese ROM with any BPS patcher, such as [RomPatcher.js](https://www.marcrobledo.com/RomPatcher.js/)
   (runs in the browser) or Flips.
4. **Play** the patched `.gba` file in a GBA emulator.

Patch the original Japanese ROM each time you update, not an already patched one.

## Normal or QoL?

Both versions have the same translation. The QoL version only changes the pace.

| | Normal | QoL |
|---|---|---|
| Battle round, same inputs | about 10 seconds | about 6 seconds |
| Turn banners stay up | 64 frames | 32 frames |
| Pause after a yes/no answer in battle | 32 frames | 16 frames |
| Hits and damage | original speed | original speed, faster while holding B |
| Timing bar in a clash | original speed | original speed |
| Menu and map fades | 32 frames | 9 frames |
| Walking | short stall on every tile | smooth |
| Running | – | hold B for double speed |
| Link battles | not tested | not tested; both players should use the same version |
| In-game saves | work in both | work in both |

The game runs at about 60 frames per second. Emulator savestates may not carry over between versions, so load an in-game
save when you switch.

## Project status

**Beta.** Everything we know of is translated, but nobody has played the whole game through in English or Spanish yet.
The table is about the English version; the Spanish one is newer, and its script has not had a second reader.

| Part | Status |
|---|---|
| Story and tutorials | Done, and reviewed against the Japanese |
| Menus, items, moves and messages | Done |
| Title screen, narration, battle banners and event art | Done |
| Credits | Done; some staff name readings are unconfirmed |
| Name entry | Prompts done; the kana keys stay, next to the A-Z keys |
| Full playthrough | Not done |
| Real hardware | Not tested (checked in the Mesen emulator only) |

Honorifics such as -san and -chan are kept, and names are in Western order.

Found a typo, cut-off text or a crash? Please open an issue and attach a save if you can.

## Español

Traducción no oficial, hecha por fans, de **Angelic Layer: Misaki and the Dream Angels** (Game Boy Advance, Epoch, 2001) al
español latinoamericano. La historia, los menús, los combates y los gráficos están traducidos, y hay una versión opcional que
agiliza los combates y el movimiento.

![Nueve capturas en español: pantalla de título, narración inicial, ilustración, diálogo de la historia, cartel de combate, diálogo de combate, menú del Ángel, pantalla de estado y lista de módulos](docs/screenshots/showcase_es.png)

### Cómo aplicar el parche

Necesitas tu propia copia del juego japonés. Aquí no hay ninguna ROM, y no se deben compartir ROMs parchadas.

1. **Revisa tu copia.** Debe medir 8,388,608 bytes y tener el CRC32 `B21EE600`
   (SHA-1 `1a93edf81ca484201c97e365777186714694c077`).
2. **Descarga un parche** de la [página de versiones](https://github.com/Ashnard/angeliclayer/releases): un archivo `.bps`
   con `ES` en el nombre, normal o QoL.
3. **Aplícalo** a la ROM japonesa con cualquier programa para parches BPS, como
   [RomPatcher.js](https://www.marcrobledo.com/RomPatcher.js/) (funciona en el navegador) o Flips.
4. **Juega** con el archivo `.gba` parchado en un emulador de GBA.

Cada vez que actualices, aplica el parche a la ROM japonesa original, no a una ya parchada.

### ¿Normal o QoL?

La traducción es la misma y las partidas guardadas en el juego sirven en las dos.

| | Normal | QoL |
|---|---|---|
| Combates, menús y transiciones | ritmo original | más rápidos |
| Golpes y daño | velocidad original | velocidad original, más rápidos si mantienes B |
| Barra de ritmo en los choques | velocidad original | velocidad original |
| Caminar | breve pausa en cada casilla | fluido |
| Correr | – | mantén B para ir al doble de velocidad |

### Estado del proyecto

**Beta.** Todo el texto que conocemos está traducido, pero nadie ha jugado todavía el juego completo en español y falta que
otra persona revise el guion. Solo se probó en el emulador Mesen, no en una consola real, y los combates por cable no se han
probado.

- El español es neutro (`tú` y `ustedes`). Se conservan los honoríficos como -san y -chan.
- Algunos textos de los gráficos siguen en inglés, igual que en el juego japonés: "yes" y "no", "PHYSICAL",
  "CONCENTRATION", "LV" y "PRESS START BUTTON".
- Al escribir nombres, las teclas japonesas siguen ahí, junto a las letras de la A a la Z. No hay teclas con acentos ni `ñ`.

¿Encontraste un error, un texto cortado o un fallo? Abre un [issue](https://github.com/Ashnard/angeliclayer/issues) y, si
puedes, adjunta tu partida guardada.

## Build it yourself

Needs Python 3.12 or newer with Pillow (`pip install pillow`). Copy your dump to `rom/angeliclayer.gba`, then run:

```sh
python -X utf8 build.py --qol
python -X utf8 tools/bps.py make rom/angeliclayer.gba build/angeliclayer_en.gba build/angeliclayer_en.bps
python -X utf8 tools/bps.py make rom/angeliclayer.gba build/angeliclayer_en_qol.gba build/angeliclayer_en_qol.bps
```

The first command writes both playable ROMs to `build/`; the other two make patches from them. Leave out `--qol` to build
only the normal version. Add `--lang es` for the Spanish version (`build/angeliclayer_es.gba`).
`python -X utf8 tools/check.py` runs the tests and the script check.

| Path | Contents |
|---|---|
| `script/` | The Japanese and English text; fix translations here |
| `script/es/` | The Spanish text; `python -X utf8 tools/spanish.py` checks it |
| `glossary.md`, `glossary_es.md` | Names, terms and style rules for each language |
| `build.py`, `tools/`, `tests/` | The build, its tools and tests |
| `docs/` | Decisions, script review, font licences and reverse-engineering notes (`docs/re/`) |

## Credits and licence

Translation project by [Ashnard](https://github.com/Ashnard), made with AI assistance. Some build tools come from an
MIT-licensed toolkit by minhnhattonthat.

The tools and both translations are under the [MIT licence](LICENSE). The fonts have their own licences, listed in
[docs/fonts.md](docs/fonts.md). The game and its Japanese text belong to their owners (© CLAMP / Angelic Production Committee, TV Tokyo;
© 2001 Epoch Co., Ltd.); the Japanese text is here only so the translation can be checked. This project is not affiliated
with them.
