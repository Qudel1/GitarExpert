"""Putanje pri razvoju i u zapakovanoj aplikaciji (sys.frozen)."""

import sys
from pathlib import Path

import pytest

import database
import screens
from database import Baza, GreskaBaze
from paths import putanja_do

FOLDER = Path(__file__).resolve().parent.parent


@pytest.fixture
def zapakovana(monkeypatch, tmp_path):
    """Kao da je program pokrenut iz instaliranog exe fajla."""
    monkeypatch.setattr(sys, "frozen", True, raising=False)
    monkeypatch.setattr(sys, "_MEIPASS", str(FOLDER), raising=False)
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path / "Local"))
    return tmp_path / "Local" / "GitarExpert"


def test_pri_razvoju_je_sve_pored_main():
    assert (FOLDER / "main.py").exists()
    assert Path(database.PUTANJA) == FOLDER / "gitarexpert.db"
    assert Path(database.PODACI) == FOLDER / "data"
    assert Path(screens.LOGO) == FOLDER / "assets" / "logo.jpg"
    assert Path(screens.LOGO).exists()


def test_prozor_ima_ikonu_od_logotipa(prozor):
    assert not prozor.windowIcon().isNull()


def test_zapakovana_cuva_bazu_u_localappdata(zapakovana):
    putanja = putanja_do("gitarexpert.db", upisiva=True)
    assert Path(putanja) == zapakovana / "gitarexpert.db"
    assert not zapakovana.exists()
    baza = Baza(putanja)  # pravi i folder
    assert len(baza.izvodaci()) == 350
    baza.sacuvaj_sesiju([("M2", {"P27": "Em"}, {"naslov": "A", "blokovi": []})])
    baza.zatvori()
    baza = Baza(putanja)  # drugo pokretanje koristi istu bazu
    assert len(baza.sesije()) == 1
    baza.zatvori()
    assert [f.name for f in zapakovana.iterdir()] == ["gitarexpert.db"]


def test_zapakovana_trazi_resurse_tamo_gde_ih_stavi_pyinstaller(
        zapakovana, monkeypatch, tmp_path):
    assert Path(putanja_do("data")) == FOLDER / "data"
    monkeypatch.delattr(sys, "_MEIPASS")
    monkeypatch.setattr(sys, "executable", str(tmp_path / "GitarExpert.exe"))
    assert Path(putanja_do("assets", "logo.jpg")) == tmp_path / "assets" / "logo.jpg"


def test_folder_koji_ne_moze_da_se_napravi_daje_jasnu_gresku(zapakovana):
    zapakovana.parent.write_text("ovo je fajl, a ne folder")
    with pytest.raises(GreskaBaze, match="ne moze da se otvori"):
        Baza(putanja_do("gitarexpert.db", upisiva=True))
