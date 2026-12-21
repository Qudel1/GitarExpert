"""Muzicke funkcije na kojima se zasnivaju grananje i provera unosa."""

import pytest

from music import (
    NOTE, STANDARDNI_STIM, STIMOVI, TONALITETI, broj_razlicitih_tonova,
    ispravan_akord, najdublji_ton, predlog_akorda, razdvoji_akorde,
)


@pytest.mark.parametrize("pragovi, broj, bas", [
    ("X 3 2 0 1 0", 3, "C"),    # C dur
    ("3 2 0 0 0 3", 3, "G"),    # G dur
    ("0 2 0 1 0 0", 4, "E"),    # E7
    ("X 0 2 2 X X", 2, "A"),    # A5
    ("0 3 2 0 1 0", 3, "E"),    # C/E
    ("X X X X X 15", 1, "G"),
])
def test_tonovi_sa_vrata(pragovi, broj, bas):
    pragovi = pragovi.split()
    assert broj_razlicitih_tonova(pragovi, STANDARDNI_STIM) == broj
    assert najdublji_ton(pragovi, STANDARDNI_STIM) == bas


def test_spiskovi():
    assert len(set(TONALITETI)) == 24
    assert len(set(NOTE)) == len(NOTE) == 49
    assert len(STIMOVI) == 5
    assert all(len(zice) == 6 for zice in STIMOVI.values())


@pytest.mark.parametrize("naziv", ["C", "Am7", "F#m", "Cadd9", "Bbmaj7", "C/E", "A5"])
def test_ispravni_akordi(naziv):
    assert ispravan_akord(naziv)


@pytest.mark.parametrize("naziv, predlog", [
    ("am7", "Am7"), ("Hm", "Bm"), ("bb", "Bb"), ("A mol", "Am"),
    ("CM7", "Cmaj7"), ("G dur", "G"), ("Cad9", "Cadd9"),
])
def test_predlog_ispravke(naziv, predlog):
    assert not ispravan_akord(naziv)
    assert predlog_akorda(naziv) == predlog


@pytest.mark.parametrize("tekst", ["Am F C G", "Am-F-C-G", "Am, F, C, G", " Am | F | C | G "])
def test_razdvajanje_progresije(tekst):
    assert razdvoji_akorde(tekst) == ["Am", "F", "C", "G"]
