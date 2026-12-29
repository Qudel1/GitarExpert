"""Tok sa izlazom: mesto IZLAZ, Nazad, ponavljanje, restart i P101."""

import random

import pytest

from flow import CUVANJE, IZLAZ, KRAJ_MODULA, MODUL, POCETAK, Tok
from helpers import nasumican_prolaz, prodji, udji_u_modul
from questions_m1 import PRIORITETI


class Dnevnik:
    """Zamena za bazu: pamti sta je tok trazio da se izracuna i upise."""

    def __init__(self):
        self.upisano = []
        self.greska = ""

    def izvedi(self, modul, odgovori):
        return {"naslov": f"Izlaz {modul}", "blokovi": [],
                "podaci": {"odgovora": len(odgovori)}}

    def sacuvaj(self, zapisi):
        if not self.greska:
            self.upisano += zapisi
        return self.greska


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


def test_izlaz_je_izmedu_poslednjeg_pitanja_i_p99(tok):
    zavrsi_m3(tok)
    assert tok.mesto == IZLAZ
    stanje = tok.trenutno()
    assert (stanje["id"], stanje["izlaz"]["naslov"]) == ("IZLAZ", "Izlaz M3")
    assert tok.dalje() == ""
    assert tok.trenutno()["id"] == "P99"
    assert tok.trenutno()["poruka"] == "Modul zavrsen"


def test_nazad_kroz_izlaz_i_nov_izlaz_iz_novih_odgovora(tok):
    zavrsi_m3(tok).dalje()
    tok.nazad()
    assert tok.mesto == IZLAZ
    tok.nazad()
    assert (tok.mesto, tok.trenutno()["id"]) == (MODUL, "P37")
    assert tok.izlazi == {} and tok.zavrseni == set()
    tok.nazad()
    prodji(tok, [("P33", "Da"), ("P33a", 3), ("P37", "Tabulatura")])
    assert tok.trenutno()["izlaz"]["podaci"]["odgovora"] == len(M3) + 1


def test_ponavljanje_modula_brise_stari_izlaz(tok):
    zavrsi_m3(tok).dalje()
    tok.dalje("Da, isti modul sa drugim podacima")
    assert tok.izlazi == {}
    assert tok.trenutno()["odgovor"] == ""
    prodji(tok, M3)
    assert tok.mesto == IZLAZ


def test_restart_brise_i_izlaze(tok, dnevnik):
    zavrsi_m3(tok).dalje()
    tok.dalje("Ne, zavrsi")
    tok.dalje("Da")
    tok.restartuj()
    assert vars(tok) == vars(Tok(tok.izvedi, tok.sacuvaj))
    assert len(dnevnik.upisano) == 1  # sacuvano ostaje u bazi


def test_p101_upisuje_sve_zavrsene_module(tok, dnevnik):
    zavrsi_m3(tok).dalje()
    tok.dalje("Da, drugi modul")
    nasumican_prolaz_do_izlaza("M4", tok)
    tok.dalje()
    assert tok.dalje("Ne, zavrsi") == ""
    assert tok.mesto == CUVANJE
    assert tok.trenutno()["tekst"] == "Zelite li da sacuvamo rezultat?"
    assert tok.dalje(None) != ""
    assert tok.dalje("Da") == ""
    assert tok.mesto == POCETAK
    assert tok.obavestenje == "Rezultat je sacuvan."
    assert [zapis[0] for zapis in dnevnik.upisano] == ["M3", "M4"]
    assert dnevnik.upisano[0][1] == dict(M3)
    assert dnevnik.upisano[0][2]["naslov"] == "Izlaz M3"

    # Vec sacuvan rezultat se ne upisuje jos jednom.
    tok.zapocni()
    assert tok.obavestenje == ""
    zavrsi_m3(tok).dalje()
    tok.dalje("Ne, zavrsi")
    tok.dalje("Da")
    assert [zapis[0] for zapis in dnevnik.upisano] == ["M3", "M4", "M3"]


def nasumican_prolaz_do_izlaza(modul, tok):
    """Kao nasumican_prolaz, ali za tok koji ima izlaz."""
    odgovori = nasumican_prolaz(modul, random.Random(1)).odgovori[modul]
    udji_u_modul(modul, tok)
    while tok.mesto == MODUL:
        assert tok.dalje(odgovori[tok.istorija[-1]]) == ""


def test_p101_ne_i_nazad(tok, dnevnik):
    zavrsi_m3(tok).dalje()
    tok.dalje("Ne, zavrsi")
    tok.nazad()
    assert tok.mesto == KRAJ_MODULA
    tok.dalje("Ne, zavrsi")
    assert tok.dalje("Ne") == ""
    assert (tok.mesto, tok.obavestenje, dnevnik.upisano) == (POCETAK, "", [])


def test_greska_pri_upisu_zadrzava_pitanje(tok, dnevnik):
    zavrsi_m3(tok).dalje()
    tok.dalje("Ne, zavrsi")
    dnevnik.greska = "disk je pun"
    assert tok.dalje("Da") == "disk je pun"
    assert tok.mesto == CUVANJE
    dnevnik.greska = ""
    assert tok.dalje("Da") == ""
    assert len(dnevnik.upisano) == 1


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
