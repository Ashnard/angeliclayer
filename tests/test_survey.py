"""Exercise the archive and sprite layouts without installing the optional QA tools."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import gfx_survey as survey
import nsarchive


class Survey(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rom = nsarchive.ROM.read_bytes()
        cls.blocks, cls.index = survey.unpack(cls.rom)

    def test_archive(self):
        self.assertEqual(len(self.index), 1510)
        maps = [n[:-4] for n in self.blocks if n.endswith(".asc")]
        self.assertEqual(len(maps), 197)
        self.assertEqual(sorted(n for n in maps if survey.sources(n)[0] not in self.blocks),
                         ["m_pass1", "m_pass2"])
        self.assertEqual(survey.sources("al_cc")[0], "al_title.acg")
        self.assertEqual(survey.sources("al_stf13")[1], "al_stf.acl")
        self.assertEqual(survey.sources("al_para")[0], "al_kanri.acg")

    def test_missing_entry_fails(self):
        with self.assertRaisesRegex(ValueError, "unexpected archive entry"):
            survey.unpack(self.rom[:0x3B2685] + b"xxxx" + self.rom[0x3B2689:])

    def test_labels(self):
        title = dict(survey.frames(self.blocks["title_sp.bin"]))
        self.assertEqual(sorted(title), [72, 108, 144, 150, 180, 198, 216, 252, 264])
        self.assertEqual(title[144], [])
        self.assertEqual(title[72][0], (-56, -8, 4, 0))
        for suffix in "123456789abcdefgh":
            stem = "btl_sp" + suffix
            (at, objects), = survey.frames(self.blocks[stem + ".bin"])
            self.assertEqual(at, 12)
            self.assertTrue(objects)
            for x, y, width, tile in objects:
                self.assertLessEqual((tile + 2 * width) * 32, len(self.blocks[stem + ".fnt"]))
