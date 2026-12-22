"""Pause-menu/Angel-menu graphics generator and archive replacement tests."""
import struct
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import gfx_pause  # noqa: E402
import nsarchive  # noqa: E402

ROM = ROOT / "rom" / "angeliclayer.gba"
MAP_NAMES = [
    "fld_win", "al_kanri", "al_kanr2", "al_kanr3", "al_state", "al_para",
    "al_moju", "al_moju2", "al_chan", "al_type", "al_soubi", "al_bougu",
    "al_item", "al_name", "al_name2",
]


class PauseGfx(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rom = ROM.read_bytes()
        cls.mods = gfx_pause.replacements(cls.rom)
        cls.orig = {name: (comp, decomp, data) for _, name, comp, decomp, data in nsarchive.entries(cls.rom)}

    def test_expected_blocks(self):
        expected = {m + ".asc" for m in MAP_NAMES}
        expected |= {
            "fld_win.acg", "al_kanri.acg", "al_soubi.acg", "al_name.acg",
            "al_kansp.acg", "al_kansp.fnt", "al_namsp.acg", "al_namsp.fnt",
        }
        self.assertEqual(set(self.mods), expected)
        for name, raw in self.mods.items():
            self.assertEqual(len(raw), self.orig[name][1], name)

    def test_dynamic_cells_preserved(self):
        for gname, g in gfx_pause.GROUPS.items():
            orig_acg = gfx_pause.get_block(self.rom, g["acg"])
            for m in g["maps"]:
                orig_asc = gfx_pause.get_block(self.rom, m + ".asc")
                new_asc = self.mods[m + ".asc"]
                orig_entries = [e for (e,) in struct.iter_unpack("<H", orig_asc)]
                new_entries = [e for (e,) in struct.iter_unpack("<H", new_asc)]
                for idx, (oe, ne) in enumerate(zip(orig_entries, new_entries)):
                    if (oe & 0x3FF) >= g["dynamic_min"]:
                        self.assertEqual(oe, ne, f"{m} cell {idx // 32},{idx % 32}")
        # original tile bank bytes outside changed slots remain intact
        self.assertEqual(self.mods["al_kanri.acg"][896 * 32:], self.orig_acg("al_kanri.acg")[896 * 32:])
        self.assertEqual(self.mods["fld_win.acg"][192 * 32:], self.orig_acg("fld_win.acg")[192 * 32:])

    def test_menu_without_angel_starts_with_save(self):
        """Map row 8 is the menu's top row until Misaki has an Angel: the top of "Save", as in row 2."""
        asc, acg = self.mods["fld_win.asc"], self.mods["fld_win.acg"]

        def row(r):
            tiles = [acg[(e & 0x3FF) * 32:][:32] for (e,) in struct.iter_unpack("<H", asc[(r * 32 + 2) * 2:][:6])]
            return [t[y * 4:y * 4 + 4] for y in range(3, 8) for t in tiles]
        self.assertEqual(row(8), row(2))

    def orig_acg(self, name):
        return gfx_pause.get_block(self.rom, name)

    def test_confirm_dialog_fnt_matches_acg(self):
        for acg_name, top_id, bot_id in gfx_pause.CONFIRM_BANKS:
            acg = self.mods[acg_name]
            fnt = self.mods[acg_name[:-4] + ".fnt"]
            top_border, bot_border = top_id - 1, bot_id - 1
            fstart = gfx_pause.CONFIRM_FNT_START[acg_name]
            for n, (row, col) in enumerate(gfx_pause.CONFIRM_FNT_ORDER):
                src_t = (top_border if row == 0 else bot_border) + col
                dst_t = fstart + n
                self.assertEqual(
                    fnt[dst_t * 32:(dst_t + 1) * 32],
                    acg[src_t * 32:(src_t + 1) * 32],
                    f"{acg_name} cell {row},{col}",
                )

    def test_archive_replacement_valid(self):
        # Compress a representative subset (map + confirm sprite sheet) so the
        # test does not spend minutes running the optimal parser on every bank;
        # build.py exercises all blocks through the same replace_entries call.
        names = ["fld_win.asc", "al_moju.asc", "al_moju2.asc", "al_kansp.fnt"]
        subset = {n: self.mods[n] for n in names}
        newrom, stats = nsarchive.replace_entries(self.rom, subset)
        ents = list(nsarchive.entries(newrom))
        orig_ents = list(nsarchive.entries(self.rom))
        self.assertEqual(len(ents), len(orig_ents))
        orig_end = orig_ents[-1][4] + orig_ents[-1][2]
        new_end = ents[-1][4] + ents[-1][2]
        self.assertLessEqual(new_end, orig_end)
        self.assertEqual([n for _, n, *_ in ents], [n for _, n, *_ in orig_ents])
        for _, nm, comp, decomp, data in ents:
            if nm in subset:
                raw = nsarchive.decompress(newrom[data:data + comp], decomp)
                self.assertEqual(raw, subset[nm], nm)
        self.assertEqual(set(stats), set(subset))


if __name__ == "__main__":
    unittest.main()
