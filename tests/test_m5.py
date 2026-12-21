"""Modul M5: sve grane iz poglavlja 4.7 dokumentacije."""

import pytest

from helpers import ocekivani_prelazi, prodji, prodji_modul, svi_prelazi, udji_u_modul

GRANANJE = {
    "P50": "P51 P53 P50a P50b",
    "P50a": "P51", "P50b": "P51", "P53": "P51",
    "P51": "P51a", "P51a": "P52",
    # Dodatak: bez poznatih akorda P52a nema sta da oceni, pa se preskace.
    "P52": "P52a P54",
    "P52a": "P54", "P54": "P55", "P55": "KRAJ",
}

VREME = [("P51", 30), ("P51a", ["Ponedeljak", "Sreda", "Subota"])]
STIL = [("P54", ["Pesme"]), ("P55", 5)]


def test_sve_grane_kao_u_dokumentaciji():
    assert svi_prelazi("M5") == ocekivani_prelazi(GRANANJE)


@pytest.mark.parametrize("cilj", [
    [("P50", "Prvih 5 akorda")],
    [("P50", "Pesma koju zelim"), ("P53", "Greensleeves, Amazing Grace")],
    [("P50", "Barre akordi")],
    [("P50", "Teorija akorda i progresija"), ("P50a", 2)],
    [("P50", "Nastup ili bend za odredeni datum"), ("P50b", 52)],
])
@pytest.mark.parametrize("akordi", [
    [("P52", ["C", "Am"]), ("P52a", {"C": 8, "Am": 4})],
    [("P52", ["Nijedan od navedenih"])],
])
def test_sve_putanje(cilj, akordi):
    prodji_modul("M5", cilj + VREME + akordi + STIL)


def test_ocene_prate_izabrane_akorde():
    tok = prodji(udji_u_modul("M5"), [("P50", "Barre akordi")] + VREME + [
        ("P52", ["C", "Am"]), ("P52a", {"C": 9, "Am": 2}),
    ])
    tok.nazad()
    tok.nazad()
    prodji(tok, [("P52", ["C", "G"])])
    # Ocena za C je zapamcena, Am vise nije u listi, a G je nov.
    assert tok.trenutno()["odgovor"] == {"C": 9, "G": 5}


def test_najvise_pet_pesama():
    tok = prodji(udji_u_modul("M5"), [("P50", "Pesma koju zelim")])
    assert tok.dalje("") != ""
    assert tok.dalje(" , ,") != ""
    assert "najvise 5" in tok.dalje("a, b, c, d, e, f")
    assert tok.dalje("a, b, c, d, e") == ""
