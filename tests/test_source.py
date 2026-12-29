"""Pravila za kod: bez slova sa kvacicama, a na disk pise samo database.py."""

from pathlib import Path

import pytest

FOLDER = Path(__file__).resolve().parent.parent
FAJLOVI = [
    fajl for vrsta in ("*.py", "tests/*.py", "*.spec", "*.iss", "*.bat")
    for fajl in sorted(FOLDER.glob(vrsta))]
KVACICE = "\u0161\u010d\u0107\u017e\u0111\u0160\u010c\u0106\u017d\u0110"


@pytest.mark.parametrize("fajl", FAJLOVI, ids=lambda f: f.name)
def test_nema_slova_sa_kvacicama(fajl):
    tekst = fajl.read_text(encoding="utf-8")
    assert not set(KVACICE) & set(tekst)


def test_samo_database_koristi_bazu_i_fajlove():
    for fajl in FOLDER.glob("*.py"):
        if fajl.name == "database.py":
            continue
        tekst = fajl.read_text(encoding="utf-8")
        for zabranjeno in ("import sqlite3", "open(", "write_text", "QSettings", "import json"):
            assert zabranjeno not in tekst, f"{fajl.name}: {zabranjeno}"


def test_putanje_se_odreduju_samo_u_paths():
    for fajl in FOLDER.glob("*.py"):
        if fajl.name == "paths.py":
            continue
        tekst = fajl.read_text(encoding="utf-8")
        for zabranjeno in ("__file__", "_MEIPASS", "frozen\"", "LOCALAPPDATA\""):
            assert zabranjeno not in tekst, f"{fajl.name}: {zabranjeno}"
