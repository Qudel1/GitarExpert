"""Modul M4: sve grane iz poglavlja 4.6 dokumentacije."""

import pytest

from helpers import ocekivani_prelazi, prodji, prodji_modul, svi_prelazi, udji_u_modul

GRANANJE = {
    "P40a": "P40b", "P40b": "P40", "P40": "P41 P44 P46 P48 P49 P401",
    "P41": "P41a", "P41a": "P42 P43", "P42": "P42a", "P42a": "P43",
    "P43": "P43a P43b", "P43a": "P43b", "P43b": "KRAJ",
    "P44": "P45", "P45": "P45a", "P45a": "P45b", "P45b": "KRAJ",
    "P46": "P47", "P47": "P47a", "P47a": "P47b", "P47b": "KRAJ",
    "P48": "P48a", "P48a": "P48b", "P48b": "KRAJ",
    "P49": "P49a", "P49a": "P43b",
    "P401": "P402", "P402": "P47b",
}

OPIS = [("P40a", ""), ("P40b", 5)]
STARE_ZICE = ("P43b", "Nikada ili ne znam")


def test_sve_grane_kao_u_dokumentaciji():
    assert svi_prelazi("M4") == ocekivani_prelazi(GRANANJE)


@pytest.mark.parametrize("koraci", [
    # zujanje: jedna zica, svi akordi
    [("P40", "Zujanje ili prigusen zvuk"), ("P41", "Jedna zica"),
     ("P41a", ["Zica 3 (G)"]), ("P42", "Ne"), ("P42a", "Mali"),
     ("P43", "Na svim akordima"), STARE_ZICE],
    # zujanje: vise zica, samo neki akordi
    [("P40", "Zujanje ili prigusen zvuk"), ("P41", "Vise zica"),
     ("P41a", ["Zica 2 (B)", "Zica 1 (e)"]),
     ("P43", "Samo na odredenim"), ("P43a", ["F", "Dsus4"]), STARE_ZICE],
    [("P40", "Bol u prstima ili ruci"), ("P44", 45), ("P45", "Ne"),
     ("P45a", ["Vrhovi prstiju"]), ("P45b", "3")],
    [("P40", "Tesko menjam akorde"), ("P46", ["C", "G"]), ("P47", "Ne"),
     ("P47a", 3), ("P47b", 0)],
    [("P40", "Barre ne zvuci cisto"), ("P48", "Neki ne zvuce"),
     ("P48a", ["Zica 1 (e)"]), ("P48b", 1)],
    [("P40", "Gitara zvuci fals"), ("P49", "Da"), ("P49a", "Svuda"), STARE_ZICE],
    [("P40", "Ne drzim ritam"), ("P401", "Ne"), ("P402", 90), ("P47b", 4)],
])
def test_sve_grane_problema(koraci):
    prodji_modul("M4", OPIS + koraci)


@pytest.mark.parametrize("opis, predlog", [
    ("\u017dica mi stalno ZUJI", "Zujanje ili prigusen zvuk"),
    ("boli me zglob", "Bol u prstima ili ruci"),
    ("ne mogu da menjam akorde", "Tesko menjam akorde"),
    ("akord ne zvu\u010di \u010disto", "Barre ne zvuci cisto"),
    ("gitara je fal\u0161", "Gitara zvuci fals"),
    ("ispadam iz ritma", "Ne drzim ritam"),
    ("hocu da sviram bolje", None),
    ("", None),
])
def test_opis_predlaze_glavni_problem(opis, predlog):
    tok = prodji(udji_u_modul("M4"), [("P40a", opis), ("P40b", 5)])
    assert tok.trenutno()["odgovor"] == predlog


def test_predlog_se_racuna_iznova_posle_povratka():
    tok = prodji(udji_u_modul("M4"), [("P40a", "zica zuji"), ("P40b", 5)])
    tok.sacuvaj_nacrt(tok.trenutno()["odgovor"])  # predlog nije menjan
    tok.nazad()
    tok.nazad()
    prodji(tok, [("P40a", "boli me ruka"), ("P40b", 5)])
    assert tok.trenutno()["odgovor"] == "Bol u prstima ili ruci"


def test_broj_zica_se_slaze_sa_prethodnim_odgovorom():
    zujanje = OPIS + [("P40", "Zujanje ili prigusen zvuk")]
    tok = prodji(udji_u_modul("M4"), zujanje + [("P41", "Vise zica")])
    assert "najmanje 2" in tok.dalje(["Zica 6 (E)"])
    prodji(tok, [("P41a", ["Zica 6 (E)", "Zica 5 (A)"])])

    # Povratak na P41: dve zapamcene zice vise ne vaze za jednu zicu.
    tok.nazad()
    tok.nazad()
    prodji(tok, [("P41", "Jedna zica")])
    assert tok.trenutno()["odgovor"] == []
    assert "najvise 1" in tok.dalje(["Zica 6 (E)", "Zica 5 (A)"])
    prodji(tok, [("P41a", ["Zica 6 (E)"])])
    assert tok.trenutno()["id"] == "P42"


def test_provera_unosa():
    tok = prodji(udji_u_modul("M4"), OPIS + [
        ("P40", "Bol u prstima ili ruci"), ("P44", 20), ("P45", "Da"),
        ("P45a", ["Zglob", "Rame"]),
    ])
    for pogresno in ("", "tri", "-1", "2.5"):
        assert tok.dalje(pogresno) != ""
    assert tok.dalje("12") == ""

    tok = prodji(udji_u_modul("M4"), OPIS + [("P40", "Tesko menjam akorde")])
    assert tok.dalje(["C", "C"]) != ""

    tok = prodji(udji_u_modul("M4"), OPIS + [
        ("P40", "Zujanje ili prigusen zvuk"), ("P41", "Vise zica"),
        ("P41a", ["Zica 6 (E)", "Zica 5 (A)"]), ("P43", "Samo na odredenim"),
    ])
    assert "am7" in tok.dalje(["F", "am7"])
