"""Boot logo, narration, link error, credits and small logo drawing tests."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import gfx_battle  # noqa: E402
import gfx_pause  # noqa: E402
import gfx_screens  # noqa: E402
import gfx_title  # noqa: E402
import nsarchive  # noqa: E402

ROM = ROOT / "rom" / "angeliclayer.gba"
BPP = {"evtbg_06": 8, "evtbg_33": 8, "show": 8}


class Screens(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rom = ROM.read_bytes()
        cls.arc = gfx_screens.Archive(cls.rom)
        cls.mods, cls.shots = gfx_screens.build(cls.rom)

    def tiles_name(self, name):
        return "op_font.acg" if name.startswith("opfont") else name + ".acg"

    def test_every_text_row_has_its_screen(self):
        self.assertLessEqual(set(gfx_screens.load_lines()), set(self.shots))
        self.assertLessEqual({f"al_stf{n:02}" for n in range(1, 14)}, set(self.shots))

    def test_blocks_keep_their_size(self):
        for name, raw in self.mods.items():
            self.assertEqual(len(raw), self.arc.blocks[name][2], name)

    def test_tiles_and_maps_give_back_the_picture(self):
        for name, (scr, _) in self.shots.items():
            again = gfx_screens.Screen(self.mods[self.tiles_name(name)], self.mods[name + ".asc"], BPP.get(name, 4))
            self.assertEqual(again.px, scr.px, name)

    def test_event_pictures_change_only_near_the_logo(self):
        for name, (_, scale, left, top) in gfx_screens.EVENT_LOGOS.items():
            old = gfx_screens.Screen(self.arc[name + ".acg"], self.arc[name + ".asc"], 8).px
            new = self.shots[name][0].px
            for y in range(160):
                for x in range(240):
                    if old[y][x] != new[y][x]:
                        self.assertTrue(left <= x <= left + 240 * scale + 1 and top <= y <= top + 74 * scale + 1, (name, x, y))

    def test_link_error_keeps_the_box_and_picture(self):
        old = gfx_screens.Screen(self.arc["errar.acg"], self.arc["errar.asc"], 4).px
        new = self.shots["errar"][0].px
        for y in range(160):
            for x in range(240):
                if not (58 <= x < 182 and 82 <= y < 110):
                    self.assertEqual(old[y][x], new[y][x], (x, y))

    def test_all_graphics_together_fit_the_archive(self):
        mods = dict(self.mods)
        for module in (gfx_title, gfx_pause, gfx_battle):
            other = module.replacements(self.rom)
            self.assertFalse(set(mods) & set(other))
            mods.update(other)
        out, _ = nsarchive.replace_entries(self.rom, mods)  # raises when the archive would grow past its end
        self.assertEqual(len(out), len(self.rom))


class Compressor(unittest.TestCase):
    def test_roundtrip(self):
        for raw in (b"", b"a", b"ab" * 40, bytes(5000), bytes(range(256)) * 20, b"x" + bytes(4095) + b"xyz" * 9):
            self.assertEqual(nsarchive.decompress(nsarchive.compress(raw), len(raw)), raw)


if __name__ == "__main__":
    unittest.main()
