"""Battle banner and title logo drawing tests."""
import struct
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import gfx_battle  # noqa: E402
import gfx_survey  # noqa: E402
import logo  # noqa: E402
import nsarchive  # noqa: E402

ROM = ROOT / "rom" / "angeliclayer.gba"


class BattleBanners(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.texts = gfx_battle.load_strings()
        cls.mods = gfx_battle.replacements(b"")
        cls.names = {name for _, name, *_ in nsarchive.entries(ROM.read_bytes())}

    def test_every_japanese_banner_is_replaced(self):
        self.assertEqual(set(self.texts), {f"btl_sp{c}" for c in "123456789abcde"})
        self.assertLessEqual(set(self.mods), self.names)

    def test_objects_show_the_drawn_banner(self):
        for name, text in self.texts.items():
            fnt, layout = self.mods[name + ".fnt"], self.mods[name + ".bin"]
            (_, objs), = gfx_survey.frames(layout)
            seen = {}
            for x, y, w, tile in objs:
                self.assertEqual(y, -8)
                self.assertLessEqual((tile + 2 * w) * 32, len(fnt), name)
                for t in range(2 * w):
                    for j in range(64):
                        v = fnt[(tile + t) * 32 + j // 2] >> 4 * (j & 1) & 15
                        if v:
                            seen[x + t % w * 8 + j % 8, t // w * 8 + j // 8] = v
            rows = gfx_battle.draw(text)
            left = min(p[0] for p in seen)
            want = {(left + x, y): v for y, row in enumerate(rows) for x, v in enumerate(row) if v}
            self.assertEqual(seen, want, name)
            # centred, and inside the 240 px screen around x = 120
            self.assertLessEqual(abs(left + max(p[0] for p in seen)), 2, name)
            self.assertLess(max(abs(p[0]) for p in seen), 104, name)

    def test_tiles_stay_inside_the_original_space(self):
        for name in self.texts:
            self.assertLessEqual(len(self.mods[name + ".fnt"]), 1600, name)
            count, = struct.unpack_from("<H", self.mods[name + ".bin"], 16)
            self.assertLessEqual(count, 8, name)

    def test_too_long_text_is_refused(self):
        with self.assertRaises(ValueError):
            gfx_battle.banner("RHYTHM COMBINATION START!")


class Logo(unittest.TestCase):
    def test_letters_stay_apart(self):
        # a clear column between the two words, and no sweep reaching the picture's bottom row
        cover, width = logo.coverage("ANGELIC LAYER")
        ink = {p for p, v in cover.items() if v >= 0.45}
        columns = {x for x, y in ink}
        self.assertTrue(any({x, x + 1, x + 2, x + 3}.isdisjoint(columns) for x in range(width)))
        self.assertLess(max(y for _, y in ink) + 38 + 2, 72)


if __name__ == "__main__":
    unittest.main()
