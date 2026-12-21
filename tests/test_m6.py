"""Modul M6: sve grane iz poglavlja 4.8 dokumentacije."""

import pytest

from helpers import ocekivani_prelazi, prodji, prodji_modul, svi_prelazi, udji_u_modul
from questions_m1 import PRIORITETI

GRANANJE = {
    "P60": "P61 P65 P66",
    "P61": "P62 P63 P64",
    "P62": "P62a P64", "P62a": "P64", "P63": "P64",
    "P64": "P64a P67",  # na P67 samo dugmetom Preskoci, posle P62a
    "P64a": "P64b", "P64b": "P67",
    "P65": "P65a", "P65a": "P65b", "P65b": "P65c", "P65c": "P65d", "P65d": "P67",
    "P66": "P66a", "P66a": "P67",
    "P67": "P67a P68", "P67a": "P68", "P68": "P69", "P69": "KRAJ",
}

TRAZENJE = ("P60", "Da pronadem tabulaturu (pesma, riff, vezba)")
PO_NAZIVU = [TRAZENJE, ("P61", "Po nazivu ili izvodacu")]
FILTERI = [("P64", 4), ("P64a", ["Pesma"]), ("P64b", "Blues")]


def test_sve_grane_kao_u_dokumentaciji():
    assert svi_prelazi("M6") == ocekivani_prelazi(GRANANJE)


@pytest.mark.parametrize("pocetak", [
    PO_NAZIVU + [("P62", "GREENSLEEVES"), ("P62a", "Greensleeves - narodna")] + FILTERI,
    PO_NAZIVU + [("P62", "nema takve pesme")] + FILTERI,
    [TRAZENJE, ("P61", "Prema akordima koje znam"), ("P63", ["Em", "C"])] + FILTERI,
    [TRAZENJE, ("P61", "Prema zanru i tezini")] + FILTERI,
    [("P60", "Da dobijem tabulaturu za akord ili progresiju"), ("P65", "Em C G D"),
     ("P65a", "Prebiranje"), ("P65b", "6/8"), ("P65c", 160), ("P65d", 8)],
    [("P60", "Da pretvorim svoj prstored u tabulaturu"),
     ("P66", ["X", "3", "2", "0", "1", "0"]), ("P66a", "Vertikalno (akord)")],
])
@pytest.mark.parametrize("transpozicija", [
    [("P67", "Da"), ("P67a", 2)],
    [("P67", "Ne")],
])
def test_sve_putanje(pocetak, transpozicija):
    prodji_modul("M6", pocetak + transpozicija + [("P68", ["Prikazi"]), ("P69", 7)])


def test_preskakanje_filtera_samo_posle_izabranog_naslova():
    tok = prodji(udji_u_modul("M6"), PO_NAZIVU + [("P62", "narodna")])
    assert len(tok.trenutno()["opcije"]) > 1
    prodji(tok, [("P62a", "Romanza - narodna")])
    assert tok.trenutno()["moze_preskok"]
    tok.preskoci()
    assert tok.trenutno()["id"] == "P67"

    # Nazad do P61 i druga grana: stari izbor naslova vise ne vazi.
    for _ in range(4):
        tok.nazad()
    prodji(tok, [("P61", "Prema zanru i tezini")])
    assert tok.trenutno()["id"] == "P64"
    assert not tok.trenutno()["moze_preskok"]
    tok.preskoci()
    assert tok.trenutno()["id"] == "P64"


def test_tezina_i_zanr_iz_m1_su_predlozeni():
    do_filtera = [TRAZENJE, ("P61", "Prema zanru i tezini")]
    tok = prodji(udji_u_modul("M6"), do_filtera)
    assert tok.trenutno()["odgovor"] == 5  # M1 nije raden: sredina klizaca
    prodji(tok, [("P64", 5), ("P64a", ["Solo"])])
    assert tok.trenutno()["odgovor"] is None

    tok = prodji_modul("M1", [
        ("P1", "Manje od 6 meseci"), ("P1a", 2), ("P1b", ["Prebiranje"]),
        ("P2", "Elektricna"), ("P3", "Blues"), ("P3b", "8-taktni"),
        ("P5", "Da"), ("P5a", "E dur"), ("P6", "Ne"),
        ("P6a", "Mala (raspon do 3 praga)"), ("P6b", 3),
        ("P6c", ["Nista od navedenog"]), ("P7", "3 akorda"), ("P7b", 90),
        ("P9", PRIORITETI), ("P10", "Ne"),
    ])
    tok.dalje("Da, drugi modul")
    prodji(udji_u_modul("M6", tok), do_filtera)
    assert tok.trenutno()["odgovor"] == 2
    prodji(tok, [("P64", 2), ("P64a", ["Solo"])])
    assert tok.trenutno()["odgovor"] == "Blues"


def test_provera_unosa():
    tok = prodji(udji_u_modul("M6"), PO_NAZIVU)
    assert tok.dalje("") != ""

    tok = prodji(udji_u_modul("M6"), [("P60", "Da pretvorim svoj prstored u tabulaturu")])
    assert tok.dalje(["X"] * 6) != ""

    tok = prodji(udji_u_modul("M6"), [
        ("P60", "Da dobijem tabulaturu za akord ili progresiju")])
    assert "Em" in tok.dalje("em C G")
