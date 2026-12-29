"""Muzicke funkcije na kojima se zasnivaju grananje i provera unosa."""

import pytest

from music import (
    NOTE, STANDARDNI_STIM, STIMOVI, TONALITETI, broj_razlicitih_tonova,
    dijatonski_trozvuci, ime_akorda, ime_tonaliteta, imena_u_tonalitetu, intervali,
    ispravan_akord, je_dijatonski, klasa, klase_akorda, najdublji_ton,
    predlog_akorda, proceni_tonalitet, procitaj_akord, procitaj_tonalitet,
    razdvoji_akorde, tonovi_akorda, transponuj,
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


# --------------------------------------------------------------------------
# Teorija akorda i tonaliteta
# --------------------------------------------------------------------------
@pytest.mark.parametrize("naziv, tonovi", [
    ("C", "C E G"), ("Am", "A C E"), ("G7", "G B D F"), ("Cmaj7", "C E G B"),
    ("Dm7", "D F A C"), ("Cm7", "C Eb G Bb"), ("F#m", "F# A C#"),
    ("Bb", "Bb D F"), ("Bdim", "B D F"), ("Caug", "C E G#"), ("Asus2", "A B E"),
    ("Dsus4", "D G A"), ("E5", "E B"), ("Cadd9", "C E G D"), ("Bm7b5", "B D F A"),
    ("G9", "G B D F A"), ("Am6", "A C E F#"), ("C11", "C E G Bb D F"),
])
def test_tonovi_akorda(naziv, tonovi):
    akord = procitaj_akord(naziv)
    osnova = naziv[:len(naziv) - len(akord.tip)]
    assert tonovi_akorda(osnova, akord.tip) == tonovi.split()
    assert {klasa(ton) for ton in tonovi.split()} == klase_akorda(akord)


@pytest.mark.parametrize("tip, ocekivano", [
    ("", (0, 4, 7)), ("m", (0, 3, 7)), ("dim", (0, 3, 6)), ("aug", (0, 4, 8)),
    ("sus2", (0, 2, 7)), ("sus4", (0, 5, 7)), ("7", (0, 4, 7, 10)),
    ("maj7", (0, 4, 7, 11)), ("m7", (0, 3, 7, 10)), ("add9", (0, 4, 7, 14)),
    ("5", (0, 7)),
])
def test_formule_iz_tabele_2(tip, ocekivano):
    assert intervali(tip) == ocekivano


def test_citanje_i_pisanje_akorda():
    assert procitaj_akord("C#m7") == procitaj_akord("Dbm7") == (1, "m7", None)
    assert procitaj_akord("C/E") == (0, "", 4)
    assert procitaj_akord("C/C") == (0, "", None)
    assert ime_akorda(procitaj_akord("A#/D")) == "Bb/D"
    with pytest.raises(ValueError):
        procitaj_akord("H7")


@pytest.mark.parametrize("pomak, ocekivano", [
    (2, "Bm G D A"),        # TC7
    (-2, "Gm Eb Bb F"),     # TC8
    (12, "Am F C G"),
])
def test_transpozicija(pomak, ocekivano):
    akordi = [transponuj(procitaj_akord(a), pomak) for a in "Am F C G".split()]
    assert [ime_akorda(a) for a in akordi] == ocekivano.split()


def test_dijatonski_akordi():
    u_c_duru = [(0, ""), (2, "m"), (4, "m"), (5, ""), (7, ""), (9, "m"), (11, "dim")]
    assert dijatonski_trozvuci("C dur") == set(u_c_duru)
    assert dijatonski_trozvuci("A mol") == set(u_c_duru) | {(4, "")}
    for naziv, pripada in (("G7", True), ("Am7", True), ("D7", False), ("F5", True),
                           ("F#5", False), ("Dsus4", True)):
        assert je_dijatonski(procitaj_akord(naziv), "C dur") == pripada


@pytest.mark.parametrize("akordi, tonalitet", [
    ("Am F C G", "A mol"), ("C G Am F", "C dur"), ("G C D", "G dur"),
    ("Em C G D", "E mol"), ("E5 G5 A5", "E mol"), ("Dm7 G7 Cmaj7", "C dur"),
    ("Bb Eb F", "Bb dur"),
])
def test_procena_tonaliteta(akordi, tonalitet):
    assert proceni_tonalitet([procitaj_akord(a) for a in akordi.split()]) == tonalitet


def test_krstovi_i_bemoli_prema_tonalitetu():
    assert imena_u_tonalitetu("Bb dur")[3] == "Eb"
    assert imena_u_tonalitetu("E dur")[8] == "G#"
    for tonalitet in TONALITETI:
        assert ime_tonaliteta(*procitaj_tonalitet(tonalitet)) == tonalitet
