"""Pipeline tests: codec roundtrip, extractor roundtrip, coverage, identity build."""
import csv
import re
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import extract  # noqa: E402
import nsarchive  # noqa: E402
import textcodec as tc  # noqa: E402
import vwf  # noqa: E402

ROM = ROOT / "rom" / "angeliclayer.gba"
PAGES = ROOT / "script" / "pages.tsv"


class CodecRoundtrip(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d = ROM.read_bytes()
        cls.units = extract.scan_units(cls.d)

    def test_units_found(self):
        self.assertGreater(len(self.units), 1900)

    def test_decode_encode_exact(self):
        for off, raw, text in self.units:
            pages = [tc.to_script(p) for p in tc.split_pages(text)]
            rebuilt = b"%p".join(tc.encode_jp(p) for p in pages)
            self.assertEqual(rebuilt, raw, f"unit 0x{off:x}")
            self.assertEqual(tc.to_rom(tc.to_script(text)), text, f"unit 0x{off:x}")

    def test_english_fullwidth(self):
        en = '[f1]MISAKI: "PHEW, I ARRIVED..."[n]  HELLO! 100 PERCENT?'
        problem = tc.page_problem(en)
        self.assertIsNone(problem)
        raw = tc.encode_en(en)
        dec = raw.decode("cp932")
        # tokens stay ASCII %form, plain text is full-width
        self.assertTrue(dec.startswith("%f1"))
        self.assertIn("%n", dec)
        self.assertNotIn("M", re.sub(r"%[!-~]+", "", dec))
        self.assertIn("ＭＩＳＡＫＩ：", dec)
        self.assertIn("「ＰＨＥＷ、", dec)
        self.assertIn("ＡＲＲＩＶＥＤ．．．」", dec)

    def test_unsafe_chars_rejected(self):
        for bad in ("5$", "50%", "a_b", "x[y", "caf\u00e9"):
            self.assertIsNotNone(tc.page_problem(bad), bad)
        self.assertIsNotNone(tc.page_problem('[oops'))

    def test_apostrophe_and_heart(self):
        en = "Don't stop" + tc.HEART
        self.assertIsNone(tc.page_problem(en))
        dec = tc.encode_en(en).decode("cp932")
        self.assertEqual(dec, "\uff24\uff4f\uff4e\u2019\uff54\u3000\uff53\uff54\uff4f\uff50\u221e")

    def test_apostrophe_glyph(self):
        """The spare kanji's slot becomes the apostrophe; nothing else in the ROM changes, and no text uses the kanji."""
        spare = vwf.SPARE_KANJI.to_bytes(2, "big").decode("cp932")
        self.assertFalse([off for off, _, text in self.units if spare in text])
        new = vwf.add_apostrophe(self.d)
        chart = [new[vwf.CHART + i * 2:vwf.CHART + i * 2 + 2] for i in range(512)]
        self.assertEqual(chart.count(vwf.APOSTROPHE.to_bytes(2, "big")), 1)
        i = chart.index(vwf.APOSTROPHE.to_bytes(2, "big"))
        top = vwf.FONT_BANK + i // 32 * 0x800 + i % 32 * 0x20
        allowed = {vwf.CHART + i * 2, vwf.CHART + i * 2 + 1, *range(top, top + 32), *range(top + 0x400, top + 0x420)}
        self.assertEqual(len(new), len(self.d))
        self.assertLessEqual({k for k, (a, b) in enumerate(zip(self.d, new)) if a != b}, allowed)
        self.assertTrue(any(new[top:top + 32]))


class ExtractorRoundtrip(unittest.TestCase):
    def test_pages_tsv_rebuilds_rom(self):
        with open(PAGES, encoding="utf-8", newline="") as f:
            rows = list(csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE))
        units = {}
        for r in rows:
            units.setdefault(r["unit"], []).append(r)
        d = ROM.read_bytes()
        scanned = {f"u{off:06x}": (off, raw, text) for off, raw, text in extract.scan_units(d)}
        self.assertEqual(set(units), set(scanned))
        for uid, (off, raw, text) in scanned.items():
            rebuilt = b"%p".join(tc.encode_jp(r["jp"]) for r in units[uid]) + b"\x00"
            self.assertEqual(rebuilt, raw + b"\x00", f"{uid} at 0x{off:x}")

    def test_coverage_of_pointed_text(self):
        d = ROM.read_bytes()
        refs = extract.pointer_targets(d)
        textlike = []
        pos = 0
        while pos < extract.HI:
            z = d.find(b"\x00", pos, extract.HI)
            if z < 0:
                break
            if pos >= extract.LO and pos in refs and d[pos:z]:
                try:
                    t = d[pos:z].decode("cp932")
                except UnicodeDecodeError:
                    t = None
                if t and (extract.JP.search(t) or t.startswith("%")) and not any(ord(c) < 0x20 for c in t):
                    textlike.append(pos)
            pos = z + 1
        scanned = {off for off, _, _ in extract.scan_units(d)}
        self.assertFalse(set(textlike) & set(extract.EXTRA))  # listed only because this scan cannot see them
        self.assertEqual(len(textlike) + len(extract.EXTRA), len(scanned))
        self.assertEqual(set(textlike) | set(extract.EXTRA), scanned)


class NSArchive(unittest.TestCase):
    def test_decompress_known_entries(self):
        d = ROM.read_bytes()
        ents = {name: (comp, decomp, data) for _, name, comp, decomp, data in nsarchive.entries(d)}
        for name, want in (("op_wing.bin", 24), ("fld_msg.fnt", 576), ("fld_msg.bin", 86),
                           ("fld_spr.bin", 394), ("title_sp.fnt", 6464), ("op_en.acg", 16384)):
            comp, decomp, data = ents[name]
            raw = nsarchive.decompress(d[data:data + comp], decomp)
            self.assertEqual(len(raw), want, name)

    def test_compress_roundtrip(self):
        d = ROM.read_bytes()
        ents = {name: (comp, decomp, data) for _, name, comp, decomp, data in nsarchive.entries(d)}
        comp, decomp, data = ents["fld_msg.fnt"]
        raw = nsarchive.decompress(d[data:data + comp], decomp)
        packed = nsarchive.compress(raw)
        self.assertEqual(nsarchive.decompress(packed, len(raw)), raw)
        self.assertLessEqual(len(packed), comp)


class IdentityBuild(unittest.TestCase):
    def test_opening_proof(self):
        subprocess.run([sys.executable, "-X", "utf8", "build.py", "--proof"], cwd=ROOT,
                       check=True, capture_output=True)
        proof = (ROOT / "build" / "proof.gba").read_bytes()
        pointer = int.from_bytes(proof[0x165E4:0x165E8], "little")
        self.assertEqual(pointer, 0x085FC018)
        opening = proof[pointer - 0x08000000:].split(b"\0", 1)[0]
        first, rest = opening.split(b"%p", 1)
        self.assertEqual(first.decode("cp932"), "%v$d4%f1ＭＩＳＡＫＩ：　Ｐｈｅｗ！%nＩ　ｍａｄｅ　ｉｔ！")
        self.assertEqual(rest, ROM.read_bytes()[0x452A8:].split(b"\0", 1)[0].split(b"%p", 1)[1])

    def test_identity_is_byte_identical(self):
        r = subprocess.run([sys.executable, "-X", "utf8", "build.py", "--identity"], cwd=ROOT,
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual((ROOT / "build" / "identity.gba").read_bytes(), ROM.read_bytes())


if __name__ == "__main__":
    unittest.main()
