"""Modul M1: sve grane iz poglavlja 4.3 dokumentacije."""

import pytest

from helpers import ocekivani_prelazi, prodji, prodji_modul, svi_prelazi, udji_u_modul
from questions_m1 import PRIORITETI, nivo

GRANANJE = {
    "P1": "P1a", "P1a": "P1b", "P1b": "P2",
    "P2": "P2a P3", "P2a": "P3",
    "P3": "P3a P3b P3c P3d",
    "P3a": "P4", "P3b": "P5", "P3c": "P5", "P3d": "P5",
    "P4": "P4a", "P4a": "P5",
    "P5": "P5a P5b", "P5a": "P6 P6a", "P5b": "P5c P6 P6a", "P5c": "P6 P6a",
    "P6": "P6a", "P6a": "P6b", "P6b": "P6c", "P6c": "P7",
    "P7": "P7a P7b", "P7a": "P7b", "P7b": "P8 P9",
    "P8": "P9", "P9": "P10", "P10": "P10a KRAJ", "P10a": "KRAJ",
}

SREDNJI_NIVO = [
    ("P1", "Od 6 meseci do 2 godine"), ("P1a", 6), ("P1b", ["Prebiranje"]),
]
POCETNIK = [("P1", "Manje od 6 meseci"), ("P1a", 2), ("P1b", ["Nista od navedenog"])]
ELEKTRICNA = [("P2", "Elektricna")]
AKUSTICNA = [("P2", "Akusticna"), ("P2a", "Celicne")]
TONALITET = [("P5", "Da"), ("P5a", "G dur")]
SAKA = [
    ("P6a", "Mala (raspon do 3 praga)"), ("P6b", 3), ("P6c", ["Nista od navedenog"]),
]
KRATKA = [("P7", "4 akorda"), ("P7b", 100)]
BEZ_RITMA = [("P9", PRIORITETI), ("P10", "Ne")]


def test_sve_grane_kao_u_dokumentaciji():
    assert svi_prelazi("M1") == ocekivani_prelazi(GRANANJE)


@pytest.mark.parametrize("zanr", ["Pop / rok", "Folk / country", "Klasicna / fingerstyle"])
def test_zanrovi_sa_raspolozenjem(zanr):
    prodji_modul("M1", SREDNJI_NIVO + AKUSTICNA + [
        ("P3", zanr), ("P3a", ""), ("P4", ["Tuzno", "Nostalgicno"]), ("P4a", 4),
        ("P5", "Ne"), ("P5b", "Srednji"), ("P5c", 5), ("P6", "Ne"),
    ] + SAKA + [
        ("P7", "5-8 akorda"), ("P7a", 6), ("P7b", 120), ("P8", ["Samo trozvuci"]),
        ("P9", PRIORITETI), ("P10", "Da"), ("P10a", "Prebiranje"),
    ])


def test_blues_grana():
    prodji_modul("M1", SREDNJI_NIVO + ELEKTRICNA + [
        ("P3", "Blues"), ("P3b", "Shuffle ritam"),
        ("P5", "Ne"), ("P5b", "Ne pevam"), ("P6", "Delimicno"),
    ] + SAKA + KRATKA + [("P8", ["maj7", "add9"])] + BEZ_RITMA)


def test_dzez_grana_preskace_p8():
    prodji_modul("M1", SREDNJI_NIVO + ELEKTRICNA + [("P3", "Dzez"), ("P3c", 9)]
                 + TONALITET + [("P6", "Da")] + SAKA + KRATKA + BEZ_RITMA)


def test_metal_grana_preskace_p8():
    prodji_modul("M1", SREDNJI_NIVO + ELEKTRICNA
                 + [("P3", "Metal / punk"), ("P3d", "Spusten stim (Drop D)")]
                 + TONALITET + [("P6", "Da")] + SAKA + KRATKA + BEZ_RITMA)


@pytest.mark.parametrize("tonalitet", [
    [("P5", "Da"), ("P5a", "A mol")],
    [("P5", "Ne"), ("P5b", "Ne pevam")],
    [("P5", "Ne"), ("P5b", "Visok"), ("P5c", 8)],
])
def test_barre_iz_p1b_preskace_p6(tonalitet):
    prodji_modul("M1", [
        ("P1", "Vise od 2 godine"), ("P1a", 9), ("P1b", ["Barre akordi", "Bend"]),
    ] + ELEKTRICNA + [("P3", "Blues"), ("P3b", "8-taktni")]
        + tonalitet + SAKA + KRATKA + [("P8", ["Ne znam"])] + BEZ_RITMA)


@pytest.mark.parametrize("zanr, dodatno, ima_p8", [
    ("Pop / rok", [("P3a", ""), ("P4", ["Vedro"]), ("P4a", 5)], True),
    ("Folk / country", [("P3a", ""), ("P4", ["Vedro"]), ("P4a", 5)], True),
    ("Klasicna / fingerstyle", [("P3a", ""), ("P4", ["Vedro"]), ("P4a", 5)], False),
    ("Blues", [("P3b", "8-taktni")], False),
])
def test_p8_za_pocetnika_samo_kod_popa_i_folka(zanr, dodatno, ima_p8):
    tok = prodji(udji_u_modul("M1"), POCETNIK + ELEKTRICNA + [("P3", zanr)]
                 + dodatno + TONALITET + [("P6", "Ne")] + SAKA + KRATKA)
    assert tok.trenutno()["id"] == ("P8" if ima_p8 else "P9")


@pytest.mark.parametrize("p1, p1a, p1b, ocekivano", [
    ("Manje od 6 meseci", 8, ["Bend"], 1),          # TC16: vazi niza vrednost
    ("Vise od 2 godine", 2, ["Bend"], 1),
    ("Vise od 2 godine", 7, ["Bend"], 2),
    ("Od 6 meseci do 2 godine", 10, ["Bend"], 2),
    ("Vise od 2 godine", 8, ["Bend"], 3),
    ("Vise od 2 godine", 10, ["Nista od navedenog"], 1),
    ("Ne znam", 10, ["Bend"], 1),
])
def test_nivo(p1, p1a, p1b, ocekivano):
    assert nivo({"P1": p1, "P1a": p1a, "P1b": p1b}) == ocekivano


def test_nivo_nepoznat_bez_modula_m1():
    assert nivo({}) is None


def test_provera_unosa():
    tok = udji_u_modul("M1")
    assert tok.dalje(None) != ""
    assert tok.trenutno()["id"] == "P1"

    prodji(tok, SREDNJI_NIVO[:2])
    assert tok.dalje([]) != ""

    prodji(tok, SREDNJI_NIVO[2:] + AKUSTICNA + [("P3", "Pop / rok"), ("P3a", "")])
    assert "najvise 2" in tok.dalje(["Vedro", "Tuzno", "Napeto"])
    assert tok.trenutno()["id"] == "P4"

    prodji(tok, [("P4", ["Vedro"]), ("P4a", 1)] + TONALITET + [("P6", "Da")]
           + SAKA + KRATKA + [("P8", ["add9"])])
    assert "tacno jednom" in tok.dalje([PRIORITETI[0]] * 4)
    assert "tacno jednom" in tok.dalje(PRIORITETI[:3])
    assert tok.dalje(PRIORITETI[::-1]) == ""
