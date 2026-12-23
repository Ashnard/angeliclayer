"""VWF hook checks: width tables and ROM patch."""
import struct
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import vwf  # noqa: E402


class VWF(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rom = (ROOT / "rom" / "angeliclayer.gba").read_bytes()
        cls.minx, cls.maxx, cls.adv = vwf.build_tables(cls.rom)
        cls.vals = struct.unpack_from("<512H", cls.rom, vwf.CHART)

    def idx(self, ch):
        return self.vals.index(struct.unpack("<H", ch.encode("cp932"))[0])

    def test_widths(self):
        self.assertEqual((self.minx[self.idx("Ｍ")], self.maxx[self.idx("Ｍ")], self.adv[self.idx("Ｍ")]), (0, 6, 8))
        self.assertEqual((self.minx[self.idx("Ｉ")], self.maxx[self.idx("Ｉ")], self.adv[self.idx("Ｉ")]), (2, 4, 4))
        self.assertEqual(self.adv[self.idx("　")], 4)
        self.assertEqual((self.minx[self.idx("あ")], self.maxx[self.idx("あ")], self.adv[self.idx("あ")]), (0, 7, 8))

    def test_apply_patches_call_site(self):
        out = vwf.apply(self.rom)
        self.assertEqual(len(out), len(self.rom))
        self.assertNotEqual(out[vwf.CALL_SITE:vwf.CALL_SITE + 4], self.rom[vwf.CALL_SITE:vwf.CALL_SITE + 4])
        ho = vwf.HOOK_ADDR - 0x08000000
        self.assertTrue(any(out[ho:ho + 0x100]))
        # hook bytes are the checked-in assembled artifact and fit the code cave
        code = vwf.HOOK_BIN.read_bytes()
        self.assertLessEqual(len(code), vwf.MINX_ADDR - vwf.HOOK_ADDR)
        self.assertEqual(out[ho:ho + len(code)], code)

    def test_lines_are_not_cut_after_22_letters(self):
        self.assertEqual(self.rom[vwf.LINE_CELLS], 22)
        self.assertGreater(vwf.apply(self.rom)[vwf.LINE_CELLS], 176 // 3)  # more letters than a line can hold

    def test_glyph_ink_rows_fit_three_line_box_interior(self):
        # Hook shifts glyphs up 1 px and clears only interior rows 114..157; every glyph's ink must
        # source-fit rows 3..14 (dest 2..13) so 3 lines land at 114..125, 130..141, 146..157.
        lo, hi = 16, -1
        for idx in range(512):
            group, col = divmod(idx, 32)
            p = vwf.FONT_BANK + group * 0x800 + col * 0x20
            top, bot = self.rom[p:p + 32], self.rom[p + 0x400:p + 0x420]
            for y in range(16):
                t = top if y < 8 else bot
                yy = y & 7
                if any((t[yy * 4 + x // 2] >> (4 * (x & 1))) & 0xF for x in range(8)):
                    lo, hi = min(lo, y), max(hi, y)
        self.assertGreaterEqual(lo, 3)
        self.assertLessEqual(hi, 14)


if __name__ == "__main__":
    unittest.main()
