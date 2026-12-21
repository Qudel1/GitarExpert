"""Pravila za kod: bez slova sa kvacicama i bez cuvanja na disk."""

from pathlib import Path

import pytest

FOLDER = Path(__file__).resolve().parent.parent
FAJLOVI = sorted(FOLDER.glob("*.py")) + sorted((FOLDER / "tests").glob("*.py"))
KVACICE = "\u0161\u010d\u0107\u017e\u0111\u0160\u010c\u0106\u017d\u0110"


@pytest.mark.parametrize("fajl", FAJLOVI, ids=lambda f: f.name)
def test_nema_slova_sa_kvacicama(fajl):
    tekst = fajl.read_text(encoding="utf-8")
    assert not set(KVACICE) & set(tekst)


def test_aplikacija_ne_koristi_bazu_ni_fajlove():
    for fajl in FOLDER.glob("*.py"):
        tekst = fajl.read_text(encoding="utf-8")
        for zabranjeno in ("sqlite", "open(", "write_text", "QSettings", "json"):
            assert zabranjeno not in tekst, f"{fajl.name}: {zabranjeno}"
