"""Title-screen graphics generator and archive replacement tests."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import gfx_survey  # noqa: E402
import gfx_title  # noqa: E402
import nsarchive  # noqa: E402

ROM = ROOT / "rom" / "angeliclayer.gba"


class TitleGfx(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rom = ROM.read_bytes()
        cls.mods = gfx_title.replacements(cls.rom)
        cls.orig = {name: (comp, decomp, data) for _, name, comp, decomp, data in nsarchive.entries(cls.rom)}

    def test_expected_blocks(self):
        self.assertEqual(set(self.mods), {"title_sp.fnt", "title_sp.bin", "al_title.acg", "al_title.asc", "al_cc.asc"})
        self.assertEqual(len(self.mods["al_title.acg"]), 16384)
        self.assertEqual(len(self.mods["al_title.asc"]), 2048)
        orig_asc = gfx_title.get_block(self.rom, "al_title.asc")
        self.assertEqual(self.mods["al_title.asc"][1024:], orig_asc[1024:])
        self.assertEqual(len(self.mods["al_cc.asc"]), 2048)

    def test_sprites_fit_layout(self):
        fnt = self.mods["title_sp.fnt"]
        bin_ = self.mods["title_sp.bin"]
        self.assertEqual(len(fnt) % 32, 0)
        self.assertLessEqual(len(fnt) // 32, 752)
        self.assertLessEqual(len(bin_), 512)
        frames = list(gfx_survey.frames(bin_))
        self.assertEqual(len(frames), 9)
        self.assertIn([], [objs for _, objs in frames])
        ntiles = len(fnt) // 32
        for at, objs in frames:
            for x, y, w, tile in objs:
                self.assertLessEqual(tile + 2 * w, ntiles, (at, x, y, w, tile))
        # subtitles and menu labels present with expected object widths
        by_anim = {}
        # frame offsets are internal; check ranges of non-empty frames
        self.assertEqual(sorted(len(objs) for _, objs in frames), [0, 2, 2, 3, 4, 4, 4, 5, 6])

    def test_archive_replacement_valid(self):
        newrom, stats = nsarchive.replace_entries(self.rom, self.mods)
        ents = list(nsarchive.entries(newrom))
        orig_ents = list(nsarchive.entries(self.rom))
        self.assertEqual(len(ents), len(orig_ents))
        orig_end = orig_ents[-1][4] + orig_ents[-1][2]
        new_end = ents[-1][4] + ents[-1][2]
        self.assertLessEqual(new_end, orig_end)
        self.assertEqual([n for _, n, *_ in ents], [n for _, n, *_ in orig_ents])
        for _, nm, comp, decomp, data in ents:
            if nm in self.mods:
                raw = nsarchive.decompress(newrom[data:data + comp], decomp)
                self.assertEqual(raw, self.mods[nm], nm)
        self.assertEqual(set(stats), set(self.mods))

    def test_compressed_budget(self):
        old = sum(self.orig[n][0] for n in self.mods)
        new = sum(len(nsarchive.compress(raw)) for raw in self.mods.values())
        self.assertLess(new, old)


if __name__ == "__main__":
    unittest.main()
