"""The Spanish build: script check, accented letters, graphics texts, the battle list fix, and no effect on English."""
import struct
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import accents  # noqa: E402
import gfx_battle  # noqa: E402
import gfx_pause  # noqa: E402
import gfx_title  # noqa: E402
import lang  # noqa: E402
import menutext  # noqa: E402
import narrowfont  # noqa: E402
import spanish  # noqa: E402
import textcodec as tc  # noqa: E402
import vwf  # noqa: E402

ROM = (ROOT / "rom" / "angeliclayer.gba").read_bytes()


class Spanish(unittest.TestCase):
    def setUp(self):
        lang.LANG = "es"
        self.addCleanup(setattr, lang, "LANG", "en")

    def test_every_page_is_translated_and_fits(self):
        self.assertEqual(spanish.check(spanish.rows(), spanish.load(), spanish.Fitter(ROM)), [])

    def test_accent_slots_are_free(self):
        """Text that stays Japanese in the ROM must not use a kanji whose slot now holds a letter."""
        taken = set(accents.KANJI.values())
        self.assertEqual(len(taken), len(accents.KANJI))
        for row in spanish.rows().values():
            if not row["en"]:
                self.assertFalse(taken & set(row["jp"]), row["id"])

    def test_accented_letters_stay_inside_their_cell(self):
        for ch, art in accents.ROWS.items():
            rows = art.split("/")
            self.assertLessEqual(accents.TOP[ch] + len(rows), 15, ch)
            self.assertLessEqual(max(map(len, rows)), 8, ch)

    def test_accents_are_written_as_their_kanji(self):
        self.assertIsNone(tc.page_problem("¿Qué? ¡Sí, mañana!"))
        lang.LANG = "en"
        self.assertIsNotNone(tc.page_problem("¿Qué? ¡Sí, mañana!"))

    def test_narrow_font_has_every_accent_used_in_menus(self):
        pages = spanish.load()
        used = set("".join(pages.get(i, "") for i in spanish.Fitter(ROM).slots))
        self.assertGreater(len(used & set(accents.KANJI)), 8)
        self.assertEqual(used & set(accents.KANJI) - set(narrowfont.glyphs()), set())

    def test_graphics_labels_cover_the_english_ones(self):
        for load in (gfx_title.load_strings, gfx_battle.load_strings):
            lang.LANG = "en"
            english = load()
            lang.LANG = "es"
            self.assertEqual(set(load()), set(english), load.__module__)
        self.assertTrue(gfx_pause.labels())

    def test_battle_list_uses_the_hooked_routine(self):
        out = menutext.apply(vwf.apply(ROM))
        at = menutext.BATTLE_LIST
        self.assertEqual(out[at:at + 8], menutext.BATTLE_JUMP)
        branch = struct.unpack_from("<H", out, at + 6)[0]
        self.assertEqual(branch >> 11, 0b11100)
        self.assertEqual(at + 6 + 4 + (branch & 0x3FF) * 2, 0xD120)

    def test_english_is_unchanged(self):
        """The language switch must not leak: English after Spanish equals English on its own."""
        lang.LANG = "en"
        before = menutext.apply(vwf.apply(ROM))
        lang.LANG = "es"
        self.assertNotEqual(menutext.apply(vwf.apply(ROM)), before)
        lang.LANG = "en"
        self.assertEqual(menutext.apply(vwf.apply(ROM)), before)
        at = menutext.BATTLE_LIST
        self.assertEqual(before[at:at + 8], ROM[at:at + 8])


if __name__ == "__main__":
    unittest.main()
