"""The optional speed changes (tools/qol.py): what they touch, and that they fit beside the other hooks."""
import struct
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import menutext  # noqa: E402
import qol  # noqa: E402
import vwf  # noqa: E402

ROM = (ROOT / "rom" / "angeliclayer.gba").read_bytes()


class Qol(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base = menutext.apply(vwf.apply(ROM))
        cls.out = qol.apply(cls.base)

    def test_only_expected_bytes_change(self):
        start = qol.HOOK_ADDR - 0x08000000
        allowed = set(range(start, start + qol.HOOK_BIN.stat().st_size))
        for site, _ in qol.SITES.values():
            allowed.update(range(site, site + 4))
        for off, (old, _) in qol.SMALL.items():
            allowed.update(range(off, off + len(old) // 2))
        self.assertEqual([i for i in range(len(ROM)) if self.base[i] != self.out[i] and i not in allowed], [])

    def test_sites_call_the_hook(self):
        for i, (site, _) in enumerate(qol.SITES.values()):
            self.assertEqual(menutext.bl_target(self.out, site), qol.HOOK_ADDR + 4 * i)

    def test_refuses_a_rom_that_has_it_already(self):
        with self.assertRaises(ValueError):
            qol.apply(self.out)

    def test_fades_still_end_black_and_clear(self):
        def imm(off):
            return struct.unpack_from("<H", self.out, off)[0] & 0xFF
        self.assertEqual(max(range(0, imm(0x362) + 1, imm(0x360))), 16)  # BLDY 16 is full black
        self.assertEqual(min(range(imm(0x38A), -1, -imm(0x394))), 0)

    def test_state_byte_is_outside_the_other_buffers(self):
        self.assertTrue(vwf.STATE + 32 <= qol.STATE < 0x0203FB00)

    def test_hook_matches_its_source(self):
        try:
            code = vwf.assemble(qol.make_asm(), qol.HOOK_ADDR)
        except ImportError:
            self.skipTest("keystone is not installed in work/asm")
        self.assertEqual(code, qol.HOOK_BIN.read_bytes())


if __name__ == "__main__":
    unittest.main()
