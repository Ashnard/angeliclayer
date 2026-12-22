# Battle loop, waits, fades and walking

Everything here is **verified** in the emulator (logged calls and RAM per frame) unless marked guess. File offsets; bus
address = `0x08000000 | offset`. Used by `tools/qol.py` and `tools/menutext.py`.

## Modes and starting a battle

- `0x03003AB8` u8 picks the main routine from the table at 0x39BDE4: 2 = battle (0x6954), 3 = field (0x1B24).
- A story script starts battle N with `%$N` (handler 0x43F6): `0x37B4()`, `0x8ED4(N)` loads the setup, `0x3F8()` fades,
  `0x12A04()`, then mode = 2. Setup records are 8 bytes at 0x39D740; byte 0 * 2 = rounds.
- Debug start: retarget the `bl 0xEB7C` at 0x21B8 (pause menu, Angel) to code that does the same five steps. Battle 1 is
  the tutorial, 2 and 3 are normal ones.

## Waits

| Routine | Use |
|---|---|
| `0x558` | wait for vblank, then read the keys (0x2B4). Sound runs in the interrupt, not here |
| `0x769C(n)` | battle: n frames, logic in 0x7A10; its vblank wait is the `bl` at 0x7730 |
| `0x1D3C(n)` | field |
| `0xF6E0(n)` | Angel menu |
| `0x4BC4(n)` | picks one of the above for script code |

Keys: held `0x030035E4`, new `0x03003660`, new with repeat `0x03003638` (u16 each).
VRAM transfers queue at `0x142F4` (count `0x03000D48`, room for 32) and run at the next vblank.

## Battle phases

Per side (0 = player): phase `0x030009F8 + 4*side`, step `0x03000A00 + 4*side`; handlers at 0x39D5FC.

| Phase | Meaning | Steps that wait for the player |
|---|---|---|
| 1 | intro | |
| 2 | choose a square | 1 |
| 3 | walk to it | |
| 4 | choose modules (L ends the list) | 2 list, 3 yes/no, 6 help |
| 5 | clash: a timing bar (0x41 + 0x100 frames) | 2 |
| 6 | hits and damage | |

- Yes/no prompt: open `0x03002D30`, choice `0x03002CA8` (0 = yes), frames left after the answer `0x03002BF0`.
- Banners ("offensive turn start") come from `0x97B4(id)`; sprite pointer `0x03001E20` is set while one shows. The original
  holds 64 frames, fades 34 and waits 16 more. The table at `0x0803F37C` has 17 pairs of archive names (`btl_sp1`..`btl_sph`:
  `.bin` layout to `0x02002000`, `.fnt` tiles to `0x06012000`). To see any banner, point entry 0 or 1 at it in a scratch ROM:
  they show first in every battle. Colour 15 is the letter, 14 the outline; the largest original has 50 tiles (200 px wide).
- Module list (phase 4): 0xD0B0(row, module) draws the five rows when it opens, with its own copy loop cut at 12 characters;
  0xD120(row, first tile, module) redraws a row when it scrolls, through the copy that `tools/menutext.py` hooks. The
  Spanish build sends the first to the second (`BATTLE_JUMP`); the English build still shows "Straight Pun" on opening.
- Side to move `0x03002BDC`, half-turns played `0x03003A98`. Side data `0x03002DC0 + 0x10C*side`: HP at +0xB6.

## Fades

`0x340` (out) and `0x374` (in) write BLDY 0..31, one step per frame. The hardware stops at 16, so half of it is black.

## Walking

- Characters: 0x24 bytes each at `0x03001900`; +4 script pointer, +8/+0xC position (16.16), +0x10/+0x14 speed,
  +0x1A/+0x1B tile, +0x20 frames left, +0x21 pace (0x10 = 8 frames per tile). Player number: `0x03003EE0`.
- `0x3188` moves them; `0x3ADC` starts a step from a letter (`l r u d`). The d-pad (0x1ED8) queues one of the strings at
  0x3C32C. The start frame does not move, so the original walks 8 frames and stands still for 1.
- Stairs on maps 14 and 15 are steps of 32 frames with fixed speeds (0x3B14, 0x3B7A, 0x3BF6, 0x3C74).
- Tile events: grid of u16 at `0x0203DFA2 + 2*(47*[+0x1A] + [+0x1B])`, read when a step ends (0x31E0).
