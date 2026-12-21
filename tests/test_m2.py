"""Modul M2: sve grane iz poglavlja 4.4 dokumentacije."""

import pytest

from helpers import ocekivani_prelazi, prodji, prodji_modul, svi_prelazi, udji_u_modul
from music import STANDARDNI_STIM

GRANANJE = {
    "P20": "P20a", "P20a": "P21 P25 P27",
    "P21": "P22 KRAJ", "P22": "P22a", "P22a": "P23",
    "P23": "P23a P24", "P23a": "P24", "P24": "P26",
    "P25": "P25a", "P25a": "P23",
    "P27": "P27a", "P27a": "P26 KRAJ",
    # P26 vodi pravo na P28 tek kada su sva tri polozaja vec izabrana.
    "P26": "P29 P28", "P29": "P26 P28", "P28": "KRAJ",
}

NA_VRATU = [("P20", "Pozicije prstiju na vratu"), ("P20a", STANDARDNI_STIM)]
TONOVI = [("P20", "Izbor tonova"), ("P20a", "DADGAD")]
NAZIV = [("P20", "Ukucacu naziv akorda"), ("P20a", STANDARDNI_STIM)]
C_DUR = ["X", "3", "2", "0", "1", "0"]


def test_sve_grane_kao_u_dokumentaciji():
    assert svi_prelazi("M2") == ocekivani_prelazi(GRANANJE)


def test_unos_na_vratu():
    tok = prodji_modul("M2", NA_VRATU + [
        ("P21", C_DUR), ("P22a", "Ne"), ("P23", "Da"), ("P23a", "C dur"),
        ("P24", "Krstovi"), ("P26", "Otvoreni oblik"), ("P29", "Ne"), ("P28", 3),
    ])
    assert tok.odgovori["M2"]["P22"] == "C"  # bas je izracunat automatski


@pytest.mark.parametrize("pragovi", [
    ["X", "3", "X", "X", "X", "X"],   # jedan ton
    ["0", "X", "2", "X", "X", "0"],   # isti ton u vise oktava
    ["X", "0", "2", "2", "X", "X"],   # A5, power chord (TC6)
])
def test_jedan_ton_ili_interval_zavrsava_modul(pragovi):
    prodji_modul("M2", NA_VRATU + [("P21", pragovi)])


def test_stim_utice_na_broj_tonova():
    pragovi = ["0", "0", "0", "X", "X", "X"]
    prodji_modul("M2", [NA_VRATU[0], ("P20a", "Drop D (DADGBE)"), ("P21", pragovi)])
    tok = prodji(udji_u_modul("M2"), NA_VRATU + [("P21", pragovi)])
    assert tok.trenutno()["id"] == "P22a"


def test_izbor_tonova_nudi_bas_medu_izabranim():
    tok = prodji(udji_u_modul("M2"), TONOVI + [("P25", ["C", "E", "G"])])
    assert tok.trenutno()["opcije"] == ["C", "E", "G"]
    prodji(tok, [
        ("P25a", "E"), ("P23", "Ne"), ("P24", "Bemoli"), ("P26", "Bilo koji"),
        ("P29", "Ne"), ("P28", 10),
    ])
    assert tok.mesto == "KRAJ_MODULA"


def test_naziv_bez_prstoreda_zavrsava_modul():
    prodji_modul("M2", NAZIV + [("P27", "Am7"), ("P27a", ["Tonovi", "Tezina"])])


def test_petlja_prstoreda_nudi_samo_druge_polozaje():
    tok = prodji(udji_u_modul("M2"), NAZIV + [
        ("P27", "F#m"), ("P27a", ["Prstored"]), ("P26", "Barre oblik"), ("P29", "Da"),
    ])
    assert tok.trenutno()["opcije"] == ["Otvoreni oblik", "Bilo koji"]
    prodji(tok, [("P26", "Bilo koji"), ("P29", "Da")])
    assert tok.trenutno()["opcije"] == ["Otvoreni oblik"]
    prodji(tok, [("P26", "Otvoreni oblik"), ("P28", 5)])
    assert tok.mesto == "KRAJ_MODULA"
    assert [tok.odgovori["M2"][k] for k in ("P26", "P26#2", "P26#3")] == [
        "Barre oblik", "Bilo koji", "Otvoreni oblik"]


def test_nazad_kroz_petlju_prstoreda():
    tok = prodji(udji_u_modul("M2"), NAZIV + [
        ("P27", "C"), ("P27a", ["Prstored"]), ("P26", "Barre oblik"), ("P29", "Da"),
        ("P26", "Bilo koji"),
    ])
    tok.nazad()
    assert tok.trenutno()["odgovor"] == "Bilo koji"
    tok.nazad()
    assert (tok.trenutno()["id"], tok.trenutno()["odgovor"]) == ("P29", "Da")
    tok.nazad()
    assert tok.trenutno()["odgovor"] == "Barre oblik"
    # Zamena prvog polozaja: drugi vise ne sme da ostane isti kao prvi.
    prodji(tok, [("P26", "Bilo koji"), ("P29", "Da")])
    assert tok.trenutno()["opcije"] == ["Otvoreni oblik", "Barre oblik"]
    assert tok.trenutno()["odgovor"] is None


def test_nazad_preskace_automatsko_pitanje():
    tok = prodji(udji_u_modul("M2"), NA_VRATU + [("P21", C_DUR)])
    assert tok.trenutno()["id"] == "P22a"
    tok.nazad()
    assert (tok.trenutno()["id"], tok.trenutno()["odgovor"]) == ("P21", C_DUR)
    prodji(tok, [("P21", ["0", "3", "2", "0", "1", "0"]), ("P22a", "Ne")])
    assert tok.odgovori["M2"]["P22"] == "E"  # bas je ponovo izracunat


def test_provera_unosa():
    tok = prodji(udji_u_modul("M2"), NA_VRATU)
    assert tok.dalje(["X"] * 6) != ""

    tok = prodji(udji_u_modul("M2"), NAZIV)
    assert tok.dalje("") == "Ovo polje je obavezno."
    assert "Am7" in tok.dalje("am7")
    assert "Bm" in tok.dalje("Hm")
    assert "nije prepoznat" in tok.dalje("???")
    assert tok.trenutno()["id"] == "P27"
