"""Regression tests: menu text hook and slots, name-entry keyboard tables, hook state address, untranslated counter."""
import csv
import re
import struct
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import batches  # noqa: E402
import extract  # noqa: E402
import menutext  # noqa: E402
import vwf  # noqa: E402

ROM = (ROOT / "rom" / "angeliclayer.gba").read_bytes()
KEYBOARDS = (0x445A4, 0x446D4)


def script_rows():
    with open(ROOT / "script" / "pages.tsv", encoding="utf-8", newline="") as f:
        return {r["id"]: r for r in csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE)}


class Keyboard(unittest.TestCase):
    def test_tables_are_lookup_tables(self):
        for off in KEYBOARDS:
            keys = ROM[off:ROM.index(b"\0", off)].decode("cp932")
            self.assertEqual(len(keys), 150)  # 6 rows of 25, read as keys[row * 25 + column]
            self.assertEqual(keys[4 * 25 + 21:5 * 25], "◎" * 4)  # kana mode key
            self.assertEqual(keys[-2:], "◎◎")  # OK key

    def test_tables_stay_japanese(self):
        rows, keep = script_rows(), (ROOT / "script" / "keep_jp.txt").read_text(encoding="utf-8")
        for off in KEYBOARDS:
            self.assertEqual(rows[f"u{off:06x}_00"]["en"], "")
            self.assertIn(f"u{off:06x}_00 ", keep)


class MenuText(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.out = menutext.apply(vwf.apply(ROM))

    def test_english_fits_every_menu_slot(self):
        rows, metrics, seen = script_rows(), menutext.Metrics(ROM), 0
        for off, slot in menutext.slots(ROM).items():
            row = rows.get(f"u{off:06x}_00")
            if row and row["en"]:
                seen += 1
                self.assertIsNone(metrics.problem(row["en"], slot), row["id"])
        self.assertGreater(seen, 200)

    def test_lint_reports_menu_overflow(self):
        entry = {"id": "u044884_00", "jp": "", "en": "", "max": 22}
        self.assertEqual(batches.width_problems(entry, "Please enter an entry call."), [])
        self.assertTrue(batches.width_problems(entry, "Please enter an[n]entry call."))
        self.assertTrue(batches.width_problems(entry, "Please enter " + "a very long " * 6 + "entry call."))

    def test_call_sites_reach_the_hook(self):
        for at in menutext.REF_SITES:
            self.assertEqual(menutext.bl_target(self.out, at), menutext.entry("ref"))
        for name, (_, sites) in menutext.DRAW_SITES.items():
            for at in sites:
                self.assertEqual(menutext.bl_target(self.out, at), menutext.entry(name))

    def test_hook_calls_land_on_known_code(self):
        # keystone once encoded a far bl 14 bytes off, which hung the module and name-entry screens
        code, targets = menutext.HOOK_BIN.read_bytes(), set()
        for p in range(0, len(code) - 3, 2):
            t = menutext.bl_target(self.out, menutext.HOOK_ADDR - 0x08000000 + p)
            if t:
                targets.add(t)
        end = menutext.HOOK_ADDR + len(code)
        far = {t for t in targets if not menutext.HOOK_ADDR <= t < end}
        self.assertEqual(far, {menutext.LINE, menutext.WRAPPED, menutext.OBJ})

    def test_hook_and_tables_fit_the_cave(self):
        self.assertLessEqual(menutext.HOOK_ADDR + len(menutext.HOOK_BIN.read_bytes()), menutext.NARROW_ADDR)
        self.assertGreaterEqual(menutext.HOOK_ADDR, vwf.ADV_ADDR + 512)

    def test_only_expected_bytes_change(self):
        base, cave = vwf.apply(ROM), range(menutext.HOOK_ADDR - 0x08000000, menutext.CAVE_END - 0x08000000)
        allowed = {menutext.SHOP_NAME_N, *range(menutext.BATTLE_LIST, menutext.BATTLE_LIST + 8)}
        for at in menutext.REF_SITES + tuple(s for _, sites in menutext.DRAW_SITES.values() for s in sites):
            allowed.update(range(at, at + 4))
        for at, _ in menutext.NAME_FUNCS:
            allowed.update(range(at, at + 0x34))
        diff = [i for i in range(len(base)) if base[i] != self.out[i] and i not in cave and i not in allowed]
        self.assertEqual(diff, [])


class HookState(unittest.TestCase):
    def test_state_is_outside_the_palette_backup(self):
        self.assertFalse(vwf.STATE < 0x0203F400 and vwf.STATE + 32 > 0x0203F200)  # DMA'd by menus, shop, name entry
        self.assertIn(struct.pack("<I", vwf.STATE), vwf.HOOK_BIN.read_bytes())


class Extraction(unittest.TestCase):
    def test_strings_after_binary_data_are_extracted(self):
        units = {off for off, _, _ in extract.scan_units(ROM)}
        self.assertTrue(set(extract.EXTRA) <= units)

    def test_rerun_keeps_the_english(self):
        with tempfile.TemporaryDirectory(dir=ROOT / "build") as tmp:
            copy = Path(tmp) / "pages.tsv"
            original = (ROOT / "script" / "pages.tsv").read_bytes()
            copy.write_bytes(original)
            old, extract.OUT = extract.OUT, copy
            try:
                extract.main([])
            finally:
                extract.OUT = old
            self.assertEqual(copy.read_bytes(), original)


class UntranslatedCounter(unittest.TestCase):
    def test_marker_build_counts_missing_english(self):
        """Blank one row in a copy of the script: the build must report exactly one untranslated page."""
        text = (ROOT / "script" / "pages.tsv").read_text(encoding="utf-8")
        cut = re.sub(r"(?m)^(u0449b4_00\t.*\t)[^\t\n]*$", r"\1", text)
        self.assertNotEqual(cut, text)
        for script, want in ((text, 0), (cut, 1)):
            with tempfile.TemporaryDirectory(dir=ROOT / "build") as tmp:
                path = Path(tmp) / "pages.tsv"
                path.write_text(script, encoding="utf-8", newline="\n")
                code = (f"import sys, pathlib, build; build.SCRIPT = pathlib.Path({str(path)!r}); "
                        f"build.BUILD = pathlib.Path({tmp!r}); build.ROOT = pathlib.Path({str(ROOT)!r}); "
                        "sys.exit(build.main(['--markers']))")
                r = subprocess.run([sys.executable, "-X", "utf8", "-c", code], cwd=ROOT, capture_output=True, text=True,
                                   encoding="utf-8")
                self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
                self.assertIn(f"{want} pages untranslated", r.stdout)


if __name__ == "__main__":
    unittest.main()
