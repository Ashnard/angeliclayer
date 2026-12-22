"""The language being built: "en" (default) or "es" (Latin American Spanish).

build.py --lang es sets LANG before anything reads the script. Spanish texts live in script/es/ under the same file names
as the English ones; pages.tsv there holds only id and es, everything else comes from script/pages.tsv.
"""
from __future__ import annotations

from pathlib import Path

LANG = "en"


def spanish() -> bool:
    return LANG == "es"


def text_file(english: Path) -> Path:
    """The file with this text in the current language."""
    return english.parent / "es" / english.name if spanish() else english
