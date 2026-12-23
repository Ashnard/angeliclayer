"""The Spanish script: fit new lines to the text box, check them, and write them to script/es/pages.tsv.

    python -X utf8 tools/spanish.py              check every Spanish page (tests/test_spanish.py runs the same check)
    python -X utf8 tools/spanish.py merge FILE   FILE holds id<TAB>Spanish rows: break their lines, check them, and
                                                 write them (and every page with the same Japanese and English)

Write text without line breaks: merge puts them in, as evenly as the box allows. A [n] in FILE is kept as a break.
Control codes must be the English page's codes in the same order. script/es/pages.tsv has two columns, id and es.
"""
from __future__ import annotations

import csv
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import lang  # noqa: E402
import menutext  # noqa: E402
import textcodec as tc  # noqa: E402

ROM = ROOT / "rom" / "angeliclayer.gba"
PAGES = ROOT / "script" / "pages.tsv"
SPANISH = ROOT / "script" / "es" / "pages.tsv"
BOX_PX, BOX_LINES = 176, 3
LAST_PX = 168  # the page arrow covers the end of the third line
INSTANT_CELLS = 22  # save and settings prompts, which all start with [C], use the original one-cell-per-letter drawing
FREE = {"n"}
LONG_TESTS = {"u044fd0_01", "u045104_00"}  # the developers' line-break tests: never shown, longer than the box


def rows() -> dict[str, dict]:
    with open(PAGES, encoding="utf-8", newline="") as f:
        return {r["id"]: r for r in csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE)}


def load(path: Path = SPANISH) -> dict[str, str]:
    with open(path, encoding="utf-8", newline="") as f:
        return {r["id"]: r["es"] for r in csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE)}


class Fitter:
    def __init__(self, rom: bytes):
        lang.LANG = "es"
        self.metrics = menutext.Metrics(rom)
        self.slots = {f"u{off:06x}_00": slot for off, slot in menutext.slots(rom).items()}

    def width(self, line: str) -> int:
        return self.metrics.widths(line)[0]

    def fit(self, row_id: str, text: str) -> str:
        """The text with line breaks for the place it is drawn in."""
        if row_id in LONG_TESTS:
            return text
        if row_id not in self.slots:
            return self.wrap(text)
        px, count, *_ = self.slots[row_id]
        fitted = self.wrap(text, px) if count > 1 else text
        return fitted if fitted.count("[n]") < count else text  # too long: the hook draws it in narrow letters

    def wrap(self, text: str, box: int = BOX_PX) -> str:
        """Break each [n]-separated part into the fewest lines that fit, with the lines as even as possible."""
        return "[n]".join(self._wrap(part, box) for part in text.split("[n]"))

    def _wrap(self, part: str, box: int) -> str:
        if self.width(part) <= box:
            return part
        words = part.split(" ")
        best = [(0, 0, 0)] + [None] * len(words)  # words used -> (lines, unevenness, start of the last line)
        for end in range(1, len(words) + 1):
            for start in range(end - 1, -1, -1):
                px = self.width(" ".join(words[start:end]))
                if px > box and start < end - 1:
                    break
                n, slack, _ = best[start]
                covered = n == BOX_LINES - 1 and px > LAST_PX
                option = n + 1, slack + max(0, box - px) ** 2 + covered * 10 ** 6, start
                if best[end] is None or option < best[end]:
                    best[end] = option
        out, end = [], len(words)
        while end:
            start = best[end][2]
            out.insert(0, " ".join(words[start:end]))
            end = start
        return "[n]".join(out)

    def problems(self, row: dict, es: str) -> list[str]:
        out = []
        if (found := tc.page_problem(es)):
            out.append(found)
            return out
        codes = [[t for t in tc.SCRIPT_TOKEN.findall(s) if t not in FREE] for s in (row["en"], es)]
        if codes[0] != codes[1]:
            out.append(f"control codes {codes[1]} differ from the English {codes[0]}")
        if row["id"] in self.slots:
            if (found := self.metrics.problem(es, self.slots[row["id"]])):
                out.append(found)
            return out
        if row["id"] in LONG_TESTS:
            return out
        for page in es.split("[p!]"):
            lines = page.removesuffix("[n]").split("[n]")
            if len(lines) > BOX_LINES:
                out.append(f"{len(lines)} lines, the box holds {BOX_LINES}")
            for line in lines:
                if self.width(line) > BOX_PX:
                    out.append(f"{self.width(line)} px, the box holds {BOX_PX}: {line!r}")
                if es.startswith("[C]") and len(tc.SCRIPT_TOKEN.sub("", line)) > INSTANT_CELLS:
                    out.append(f"over {INSTANT_CELLS} letters: {line!r}")
        text = tc.SCRIPT_TOKEN.sub("", es.replace("[n]", " "))
        for a, b in () if es.endswith("[n]") else ("¿?", "¡!"):  # a page ending in a break goes on in the next string
            if text.count(a) and not text.count(b):
                out.append(f"{a} without {b}")
        if re.search(r"\w[?!](?![?!.\s\")~♥]|$)", text):
            out.append("no space after ? or !")
        return out


def check(english: dict[str, dict], spanish: dict[str, str], fitter: Fitter) -> list[str]:
    bad = [f"{i}: not in script/pages.tsv" for i in spanish if i not in english]
    for i, row in english.items():
        if bool(row["en"]) != bool(spanish.get(i)):
            bad.append(f"{i}: " + ("no Spanish" if row["en"] else "must stay as in the ROM"))
        elif row["en"]:
            bad += [f"{i}: {p}" for p in fitter.problems(row, spanish[i])]
    return bad


def main(argv: list[str]) -> int:
    fitter, english = Fitter(ROM.read_bytes()), rows()
    if not argv:
        spanish = load()
        bad = check(english, spanish, fitter)
        print("\n".join(bad + [f"{len(spanish)} Spanish pages, {len(bad)} problems"]))
        return 1 if bad else 0
    if argv[0] != "merge" or len(argv) != 2:
        sys.exit(__doc__)
    same: dict[tuple, list[str]] = {}
    for i, r in english.items():
        same.setdefault((r["jp"], r["en"]), []).append(i)
    new, bad = {}, []
    for line in Path(argv[1]).read_text(encoding="utf-8").splitlines():
        i, es = line.split("\t")
        if i not in english:
            sys.exit(f"{i}: not in script/pages.tsv")
        row = english[i]
        fitted = fitter.fit(i, es)
        bad += [f"{i}: {p}\n    {es}" for p in fitter.problems(row, fitted)]
        new.update(dict.fromkeys(same[row["jp"], row["en"]], fitted))
    if bad:
        print("\n".join(bad))
        print(f"{len(bad)} problems, nothing written")
        return 1
    spanish = (load() if SPANISH.exists() else {}) | new
    SPANISH.parent.mkdir(exist_ok=True)
    body = "".join(f"{i}\t{spanish[i]}\n" for i in english if i in spanish)
    SPANISH.write_text("id\tes\n" + body, encoding="utf-8", newline="\n")
    print(f"wrote {len(new)} pages, {len(spanish)} in all")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
