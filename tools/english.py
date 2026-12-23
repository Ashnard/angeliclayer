"""The English script: put rewritten lines into script/pages.tsv, wrapped to the real width of the text box.

    python -X utf8 tools/english.py FILE...         check, then write
    python -X utf8 tools/english.py --dry FILE...   check only

FILE holds `id|text` rows (id without the leading u; # starts a comment). The text leaves out the control codes that open
the page and the speaker's name, which are kept from the page as it is; codes further in must stay, in the same order.
Line breaks are put in here; a [n] in the text is kept as a break. Pages with the same Japanese and English change too.
Every other page with a speaker is wrapped again as well, so the whole script uses the box the same way.
"""
from __future__ import annotations

import csv
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import batches  # noqa: E402
import lang  # noqa: E402
import spanish  # noqa: E402

CODE = r"\[[^\[\]\s]+\]"
HEAD = re.compile(rf"(?:(?!\[C\]|\[n\]){CODE})*")
SPEAKER = re.compile(rf"((?:{CODE})*[^:\[\]]{{1,22}}:)(?:\[n\]| )*")


def split_page(row: dict) -> tuple[str, str]:
    """(opening codes and speaker, what is said)."""
    en = row["en"]
    if "：" in row["jp"] and (m := SPEAKER.match(en)):
        return m[1] + " ", en[m.end():]
    m = HEAD.match(en)
    return m[0], en[m.end():]


def rewrap(row: dict, fitter: spanish.Fitter) -> str:
    """The page as it is, its lines broken for the real width; pages with no speaker keep their breaks."""
    head, body = split_page(row)
    if not head.endswith(": ") or row["id"] in fitter.slots or row["id"] in spanish.LONG_TESTS:
        return row["en"]
    if "[p!]" in body or "[s]" in body or body.endswith("[n]") or body.endswith(" "):  # [s] or a last space: a name follows
        return row["en"]
    return fitter.fit(row["id"], head + re.sub(r" *(?:\[n\])+ *", " ", body))


def main(argv: list[str]) -> int:
    dry = argv[:1] == ["--dry"]
    files = argv[dry:]
    if not files:
        sys.exit(__doc__)
    rows = spanish.rows()
    fitter = spanish.Fitter(spanish.ROM.read_bytes())
    lang.LANG = "en"
    same: dict[tuple, list[str]] = {}
    for i, r in rows.items():
        same.setdefault((r["jp"], r["en"]), []).append(i)
    new, bad = {}, []
    for file in files:
        for line in Path(file).read_text(encoding="utf-8").splitlines():
            if not line.strip() or line.startswith("#"):
                continue
            short, _, body = line.partition("|")
            i = "u" + short
            if i not in rows or not body:
                bad.append(f"{file}: {line!r}: no such page, or no text")
                continue
            head, _ = split_page(rows[i])
            new.update(dict.fromkeys(same[rows[i]["jp"], rows[i]["en"]], fitter.fit(i, head + body)))
    terms = batches.glossary()
    changed = 0
    for i, row in rows.items():
        if not row["en"]:
            continue
        en = new.get(i) or rewrap(row, fitter)
        found = batches.problems(row, en, terms) if en != row["en"] else []
        bad += [f"{i[1:]}: {p}\n    {en}" for p in dict.fromkeys(found)]
        changed += en != row["en"]
        row["en"] = en
    if bad:
        print("\n".join(bad))
        print(f"{len(bad)} problems, nothing written")
        return 1
    if not dry:
        with open(spanish.PAGES, "w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, list(next(iter(rows.values()))), delimiter="\t", quoting=csv.QUOTE_NONE,
                               quotechar=None, lineterminator="\n")
            w.writeheader()
            w.writerows(rows.values())
    print(f"{len(new)} pages rewritten, {changed} changed in all" + (" (dry run)" if dry else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
