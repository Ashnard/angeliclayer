"""tools/qol.py: optional speed and movement changes (`build.py --qol`). Not part of the plain translation build.

Battle (0x0800769C runs the battle for N frames; its vblank wait at 0x7730 goes through `fast`):
- While the battle is only animating between menus (intro, camera moves, lists sliding in, turn banners, the pause after
  a yes/no answer), two logic steps run per frame. Hits and damage run at normal speed unless B is held.
- The clash (phase 5, a timing bar the player must hit) always runs at its original speed.
- `fast` always waits for a real vblank while a menu wants input, in link battles, and when a transfer is queued.
  Input is read only in the real wait, so a skipped wait clears the new-press words: one press never counts twice.
- SMALL: shorter banner and yes/no pauses.

Fades: 0x08000340/0x08000374 (used by menus, shops, battles and map changes) step BLDY 0..31, but 16 is already black.
They now stop at 16 and move two steps per frame: 9 frames instead of 32.

Walking (0x08003188 moves the map characters; the step start at 0x32B8 goes through `walk`):
- The original spends 1 frame starting each 8-frame step without moving. `walk` moves in that frame, so steps join up.
- Holding B doubles the speed of a normal step. Stairs keep their speed; cutscene and other characters are not touched.

`python tools/qol.py --rebuild` re-assembles qol_hook.bin (needs keystone in work/asm).
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import vwf  # noqa: E402
from menutext import CAVE_END, bl, bl_target  # noqa: E402

HOOK_ADDR = 0x0820D800  # after the menutext.py tables, same zero-filled cave
HOOK_BIN = Path(__file__).resolve().with_name("qol_hook.bin")
ENTRIES = ("fast", "walk")  # one 4-byte branch each at the start of the hook
STATE = 0x0203F5F0  # u8, bit 0 toggles per wait; free EWRAM next to the vwf.py state
SITES = {"fast": (0x7730, 0x08000558), "walk": (0x32B8, 0x08003ADC)}

# file offset -> (original bytes, new bytes); Thumb halfwords
SMALL = {
    0x99FA: ("4020", "2020"),  # banner hold: 64 -> 32
    0x9A7A: ("1020", "0420"),  # after a banner: 16 -> 4
    0x861A: ("2020", "1020"),  # pause after yes/no with A: 32 -> 16
    0x8656: ("2020", "1020"),  # the same with B
    0x034E: ("1f28", "1028"),  # fade out: "already black" test
    0x0360: ("0134", "0234"),  # fade out: step 2
    0x0362: ("1f2c", "102c"),  # fade out: last value 16
    0x038A: ("1f24", "1024"),  # fade in: start at 16
    0x0394: ("013c", "023c"),  # fade in: step 2
    0x11E6C: ("081d2080", "08312180"),  # Angel menu cursor slide: 4 -> 8 px per frame
}


def make_asm() -> str:
    return f"""
  b fast
  nop
  b walk
  nop

fast:
  push {{r4, r5, lr}}
  ldr r0, =0x03003ABC       @ link battle
  ldrb r0, [r0]
  cmp r0, #0
  bne real
  ldr r0, =0x03000D48       @ queued VRAM transfers
  ldr r0, [r0]
  cmp r0, #0
  bne real
  ldr r0, =0x03002D30       @ yes/no prompt open
  ldr r0, [r0]
  cmp r0, #0
  beq phases
  ldr r0, =0x03002BF0       @ frames left after the answer
  ldr r0, [r0]
  cmp r0, #0
  ble real
  b skip
phases:
  ldr r4, =0x030009F8       @ phase per side; its step is 8 bytes further
  movs r5, #0
  movs r3, #2
side:
  ldr r0, [r4]
  ldr r1, [r4, #8]
  cmp r0, #2                @ choose a square: step 1 reads the cursor
  bne side_list
  cmp r1, #1
  beq real
side_list:
  cmp r0, #4                @ choose modules: steps 2 and up are the list, prompt and help
  bne side_any
  cmp r1, #2
  bge real
side_any:
  cmp r0, #5                @ the clash: a timing bar the player must hit, never sped up
  beq real
  subs r0, #1
  cmp r0, #4                @ phases 1-4 (intro, square, walk, modules) are menu phases
  bhs side_next
  movs r5, #1
side_next:
  adds r4, #4
  subs r3, #1
  bne side
  cmp r5, #0
  bne skip
  ldr r0, =0x03001E20       @ banner on screen
  ldr r0, [r0]
  cmp r0, #0
  bne skip
  ldr r0, =0x030035E4       @ held keys
  ldrh r0, [r0]
  movs r1, #2
  tst r0, r1
  beq real
skip:
  ldr r0, ={STATE:#x}
  ldrb r1, [r0]
  movs r2, #1
  eors r1, r2
  strb r1, [r0]
  tst r1, r2
  beq real
  movs r1, #0
  ldr r0, =0x03003660       @ new presses
  strh r1, [r0]
  ldr r0, =0x03003638       @ presses with repeat
  strh r1, [r0]
  b fast_end
real:
  ldr r4, =0x08000559
  bl call_r4
fast_end:
  pop {{r4, r5}}
  pop {{r0}}
  bx r0
call_r4:
  bx r4

@ r0 = character, r1 = step letter, r7 = character number (from the caller)
walk:
  push {{r4, r5, r6, lr}}
  adds r5, r0, #0
  ldr r4, =0x08003ADD
  bl call_r4
  ldr r0, =0x03003EE0       @ the player's character number
  ldrb r0, [r0]
  cmp r0, r7
  bne walk_end
  ldr r0, [r5, #4]          @ the d-pad steps are the four strings at 0x0803C32C
  subs r0, #1
  ldr r1, =0x0803C32C
  subs r0, r0, r1
  cmp r0, #12
  bhi walk_end
  adds r6, r5, #0
  adds r6, #0x20
  ldrb r0, [r6]             @ frames left in this step
  ldr r1, [r5, #0x10]
  ldr r2, [r5, #0x14]
  cmp r0, #8                @ stairs take 32
  bne walk_move
  ldr r3, =0x030035E4
  ldrh r3, [r3]
  movs r4, #2               @ B
  tst r3, r4
  beq walk_move
  lsls r1, r1, #1
  lsls r2, r2, #1
  str r1, [r5, #0x10]
  str r2, [r5, #0x14]
  movs r0, #4
walk_move:
  cmp r0, #2
  blo walk_end
  subs r0, #1
  strb r0, [r6]
  ldr r3, [r5, #0xC]
  adds r3, r3, r1
  str r3, [r5, #0xC]
  ldr r3, [r5, #8]
  adds r3, r3, r2
  str r3, [r5, #8]
walk_end:
  pop {{r4, r5, r6}}
  pop {{r0}}
  bx r0
.pool
"""


def apply(rom: bytes) -> bytes:
    """Return rom (already through menutext.apply, or the original) with the speed and movement changes."""
    out = bytearray(rom)
    code = HOOK_BIN.read_bytes()
    o = HOOK_ADDR - 0x08000000
    if HOOK_ADDR + len(code) > CAVE_END:
        raise ValueError("qol hook does not fit its cave")
    if any(out[o:CAVE_END - 0x08000000]):
        raise ValueError("qol hook area is not free")
    out[o:o + len(code)] = code
    for name, (site, target) in SITES.items():
        if bl_target(rom, site) != target:
            raise ValueError(f"unexpected code at {site:#x}")
        out[site:site + 4] = bl(0x08000000 + site, HOOK_ADDR + 4 * ENTRIES.index(name))
    for off, (old, new) in SMALL.items():
        old, new = bytes.fromhex(old), bytes.fromhex(new)
        if out[off:off + len(old)] != old:
            raise ValueError(f"unexpected code at {off:#x}")
        out[off:off + len(new)] = new
    return bytes(out)


if __name__ == "__main__":
    if sys.argv[1:] != ["--rebuild"]:
        sys.exit(__doc__)
    data = vwf.assemble(make_asm(), HOOK_ADDR)
    HOOK_BIN.write_bytes(data)
    print(f"wrote {HOOK_BIN} ({len(data)} bytes)")
