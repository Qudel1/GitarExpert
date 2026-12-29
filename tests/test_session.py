"""Rezultati u memoriji, zavrsni ekran, ponavljanje, restart i P101."""

import random

import pytest

from flow import KRAJ_MODULA, MODUL, POCETAK, ZAVRSNI, Tok
from helpers import nasumican_prolaz, prodji, udji_u_modul
from questions import MODULI
from questions_m1 import PRIORITETI

DRUGI, PONOVI, KRAJ_SESIJE = (
    "Drugi modul", "Ponovi isti modul", "Kraj, prikazi rezultate")


class Dnevnik:
    """Zamena za bazu: pamti sta je tok trazio da se izracuna i upise."""

    def __init__(self):
        self.redovi = {}  # id sesije -> zapisi
        self.greska = ""

    def izvedi(self, modul, odgovori):
        return {"naslov": f"Izlaz {modul}", "blokovi": [],
                "podaci": {"odgovora": len(odgovori)}}

    def sacuvaj(self, zapisi, id_sesije):
        if self.greska:
            return id_sesije, self.greska
        id_sesije = id_sesije or len(self.redovi) + 1
        self.redovi[id_sesije] = zapisi
        return id_sesije, ""

    def moduli(self):
        """Moduli u svakom upisanom redu."""
        return [[zapis[0] for zapis in red] for red in self.redovi.values()]


@pytest.fixture
def dnevnik():
    return Dnevnik()


@pytest.fixture
def tok(dnevnik):
    return Tok(dnevnik.izvedi, dnevnik.sacuvaj)


M3 = [("P30", "Am F C G"), ("P30a", "Ne"),
      ("P31", "Zelim tacno odreden tonalitet"), ("P34", "D mol"), ("P33", "Ne"),
      ("P37", "Samo akordi")]


def zavrsi_m3(tok):
    return prodji(udji_u_modul("M3", tok), M3)


def zavrsi(tok, *moduli):
    """Zavrsava module datim redom i staje na P99."""
    for modul in moduli:
        if tok.mesto == KRAJ_MODULA:
            tok.dalje(DRUGI)
        nasumican_prolaz(modul, random.Random(1), tok=tok)
    return tok


def prikazani(tok):
    """Nazivi modula na zavrsnom ekranu."""
    assert tok.mesto == ZAVRSNI
    return [naziv for naziv, _ in tok.trenutno()["izlazi"]]


# --------------------------------------------------------------------------
# Rezultati i zavrsni ekran
# --------------------------------------------------------------------------
def test_posle_modula_ide_samo_p99_a_rezultat_je_u_memoriji(tok):
    zavrsi_m3(tok)
    stanje = tok.trenutno()
    assert (stanje["id"], stanje["poruka"]) == ("P99", "Modul zavrsen")
    assert "izlazi" not in stanje
    assert tok.izlazi["M3"]["naslov"] == "Izlaz M3"
    assert tok.odgovori["M3"] == dict(M3)


@pytest.mark.parametrize("redosled", [
    ["M3"], ["M6", "M1"], ["M5", "M2", "M4"], ["M6", "M5", "M4", "M3", "M2", "M1"],
])
def test_zavrsni_ekran_ima_samo_zavrsene_module_redom(tok, redosled):
    zavrsi(tok, *redosled)
    assert tok.dalje(KRAJ_SESIJE) == ""
    stanje = tok.trenutno()
    assert (stanje["id"], stanje["tekst"]) == (
        "P101", "Zelite li da sacuvamo rezultat?")
    assert prikazani(tok) == [MODULI[modul]["naziv"] for modul in sorted(redosled)]
    assert [izlaz["naslov"] for _, izlaz in stanje["izlazi"]] == [
        f"Izlaz {modul}" for modul in sorted(redosled)]


def test_nezavrsen_modul_se_ne_prikazuje_i_ne_cuva(tok, dnevnik):
    zavrsi(tok, "M2")
    tok.dalje(DRUGI)
    prodji(udji_u_modul("M3", tok), M3[:1])
    for _ in range(3):  # P30a -> P30 -> P0 -> P99
        tok.nazad()
    tok.dalje(KRAJ_SESIJE)
    assert prikazani(tok) == [MODULI["M2"]["naziv"]]
    tok.dalje("Da")
    assert dnevnik.moduli() == [["M2"]]


def test_nazad_sa_zavrsnog_ekrana_vraca_na_p99(tok):
    zavrsi(tok, "M2", "M3")
    tok.dalje(KRAJ_SESIJE)
    tok.nazad()
    assert (tok.mesto, tok.modul) == (KRAJ_MODULA, "M3")
    tok.dalje(DRUGI)
    zavrsi(tok, "M1")
    tok.dalje(KRAJ_SESIJE)
    assert prikazani(tok) == [MODULI[modul]["naziv"] for modul in ("M1", "M2", "M3")]


def test_ponavljanje_modula_brise_odgovore_i_rezultat(tok):
    zavrsi(tok, "M2")
    tok.dalje(DRUGI)
    zavrsi_m3(tok)
    tok.dalje(PONOVI)
    assert (tok.mesto, tok.odgovori["M3"]) == (MODUL, {})
    assert (list(tok.izlazi), tok.zavrseni) == (["M2"], ["M2"])
    assert tok.trenutno()["odgovor"] == ""
    prodji(tok, M3[:-1] + [("P37", "Tabulatura")])
    assert tok.odgovori["M3"]["P37"] == "Tabulatura"
    tok.dalje(KRAJ_SESIJE)
    assert prikazani(tok) == [MODULI["M2"]["naziv"], MODULI["M3"]["naziv"]]


def test_ponavljanje_jedinog_modula_pa_odustajanje(tok):
    """Tada nema nijednog zavrsenog modula, pa ni P99."""
    zavrsi(tok, "M3")
    tok.dalje(PONOVI)
    tok.nazad()
    tok.nazad()
    assert (tok.mesto, tok.zavrseni, tok.izlazi) == (POCETAK, [], {})


@pytest.mark.parametrize("sacuvaj", [True, False])
def test_restart_ponovo_omogucava_sve_module(tok, dnevnik, sacuvaj):
    zavrsi(tok, *MODULI)
    tok.dalje(KRAJ_SESIJE)
    if sacuvaj:
        tok.dalje("Da")
    tok.restartuj()
    assert vars(tok) == vars(Tok(tok.izvedi, tok.sacuvaj))
    tok.zapocni()
    assert tok.trenutno()["onemogucene"] == {}
    assert tok.nezavrseni() == list(MODULI)
    assert len(dnevnik.redovi) == sacuvaj  # sacuvano ostaje u bazi


# --------------------------------------------------------------------------
# P101
# --------------------------------------------------------------------------
def test_p101_upisuje_jedan_red_za_celu_sesiju(tok, dnevnik):
    zavrsi(tok, "M4")
    tok.dalje(DRUGI)
    zavrsi_m3(tok)
    tok.dalje(KRAJ_SESIJE)
    assert tok.dalje(None) != ""
    assert tok.dalje("Da") == ""
    assert (tok.mesto, tok.trenutno()["odgovor"]) == (ZAVRSNI, "Da")
    assert dnevnik.moduli() == [["M3", "M4"]]
    (modul, odgovori, rezultat), _ = dnevnik.redovi[1]
    assert (modul, odgovori) == ("M3", dict(M3))
    assert rezultat["naslov"] == "Izlaz M3" and rezultat["odgovora"] > 0

    # Ponovljen odgovor ne pravi nov red, a sacuvano ostaje sacuvano.
    assert tok.dalje("Da") == tok.dalje("Ne") == ""
    assert tok.cuvanje == "Da" and len(dnevnik.redovi) == 1


def test_nastavljena_sesija_ostaje_jedan_red(tok, dnevnik):
    zavrsi(tok, "M3")
    tok.dalje(KRAJ_SESIJE)
    tok.dalje("Da")
    tok.nazad()
    zavrsi(tok, "M1")
    tok.dalje(KRAJ_SESIJE)
    assert tok.trenutno()["odgovor"] is None  # novi rezultat jos nije sacuvan
    tok.dalje("Da")
    assert dnevnik.moduli() == [["M1", "M3"]]


def test_nova_sesija_dobija_nov_red(tok, dnevnik):
    for modul in ("M3", "M5"):
        zavrsi(tok, modul)
        tok.dalje(KRAJ_SESIJE)
        tok.dalje("Da")
        tok.restartuj()
    assert dnevnik.moduli() == [["M3"], ["M5"]]


def test_p101_ne_pa_da(tok, dnevnik):
    zavrsi(tok, "M3")
    tok.dalje(KRAJ_SESIJE)
    assert tok.dalje("Ne") == ""
    assert (tok.mesto, tok.cuvanje, dnevnik.redovi) == (ZAVRSNI, "Ne", {})
    assert tok.dalje("Da") == ""  # korisnik se predomislio
    assert dnevnik.moduli() == [["M3"]]


def test_greska_pri_upisu_zadrzava_pitanje(tok, dnevnik):
    zavrsi(tok, "M3")
    tok.dalje(KRAJ_SESIJE)
    dnevnik.greska = "disk je pun"
    assert tok.dalje("Da") == "disk je pun"
    assert (tok.mesto, tok.cuvanje) == (ZAVRSNI, None)
    dnevnik.greska = ""
    assert tok.dalje("Da") == ""
    assert len(dnevnik.redovi) == 1


# --------------------------------------------------------------------------
# Rangiranje
# --------------------------------------------------------------------------
def test_rang_se_pamti_kao_lista_po_redosledu():
    tok = prodji(udji_u_modul("M1"), [
        ("P1", "Vise od 2 godine"), ("P1a", 9), ("P1b", ["Barre akordi"]),
        ("P2", "Elektricna"), ("P3", "Dzez"), ("P3c", 5), ("P5", "Da"),
        ("P5a", "G dur"), ("P6a", "Srednja (raspon do 4 praga)"), ("P6b", 5),
        ("P6c", ["Nista od navedenog"]), ("P7", "4 akorda"), ("P7b", 100)])
    assert tok.trenutno()["tip"] == "rang"
    assert tok.trenutno()["odgovor"] == PRIORITETI
    poredano = PRIORITETI[::-1]
    tok.sacuvaj_nacrt(poredano)  # prevuceno, pa Nazad bez Dalje
    tok.nazad()
    tok.dalje(100)
    assert tok.trenutno()["odgovor"] == poredano
    assert tok.dalje(poredano) == ""
    assert tok.odgovori["M1"]["P9"] == poredano
    tok.nazad()
    assert tok.trenutno()["odgovor"] == poredano
    for neispravno in ([], PRIORITETI[:3], PRIORITETI[:3] + PRIORITETI[:1]):
        assert "tacno jednom" in tok.dalje(neispravno)
