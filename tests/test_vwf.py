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
        # hook bytes are the checked-in assembled artifact
        self.assertEqual(out[ho:ho + len(vwf.HOOK_BIN.read_bytes())], vwf.HOOK_BIN.read_bytes())


if __name__ == "__main__":
    unittest.main()
