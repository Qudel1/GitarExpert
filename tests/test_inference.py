"""Masina zakljucivanja i cinjenice (poglavlja 6.1, 6.2, 6.3 i 6.10)."""

import pytest

from facts import napravi_memoriju, nivo_ocene
from inference import MasinaZakljucivanja, RadnaMemorija, kombinuj_cf


@pytest.mark.parametrize("prvi, drugi, ocekivano", [
    (0.6, 0.5, 0.8),            # TC11
    (-0.6, -0.5, -0.8),
    (0.6, -0.5, 0.1 / 0.5),
    (0.7, 0, 0.7),
])
def test_kombinovanje_cf(prvi, drugi, ocekivano):
    assert kombinuj_cf(prvi, drugi) == pytest.approx(ocekivano)
    assert kombinuj_cf(drugi, prvi) == pytest.approx(ocekivano)


def pravilo(oznaka, uslovi, zakljucak, cf=1.0, prioritet=50):
    return {
        "id": oznaka, "naziv": oznaka, "objasnjenje": f"razlog {oznaka}", "cf": cf,
        "prioritet": prioritet, "zakljucak": zakljucak,
        "uslovi": [{"fact": f, "op": op, "value": v} for f, op, v in uslovi],
    }


def postavi(cinjenica, vrednost):
    return {"action": "set", "fact": cinjenica, "value": vrednost}


def memorija(**cinjenice):
    m = RadnaMemorija()
    for naziv, (vrednost, cf) in cinjenice.items():
        m.dodaj(naziv, vrednost, cf)
    return m


def test_ulancavanje_unapred_i_cf_premise():
    m = memorija(a=(1, 0.5), b=(7, 0.8))
    masina = MasinaZakljucivanja([
        pravilo("C", [("c", "==", "da")], [{"action": "advice", "id": 3}], cf=0.5),
        pravilo("AB", [("a", "==", 1), ("b", ">", 5)], [postavi("c", "da")], cf=0.9),
    ])
    akcije = masina.unapred(m)
    # Premisa je min(0.5, 0.8), a zatim se CF mnozi kroz oba pravila.
    assert m.cinjenice["c"].cf == pytest.approx(0.45)
    assert [(a.pravilo, a.cf) for a in akcije] == [("C", pytest.approx(0.225))]
    assert [a.pravilo for a in masina.trag] == ["AB", "C"]


def test_resavanje_konflikta():
    m = memorija(stara=(1, 1), nova=(1, 1))
    masina = MasinaZakljucivanja([
        pravilo("staro", [("stara", "==", 1)], [postavi("x", 1)]),
        pravilo("novo", [("nova", "==", 1)], [postavi("x", 2)]),
        pravilo("oba", [("stara", "==", 1), ("nova", "==", 1)], [postavi("x", 3)]),
        pravilo("vazno", [("stara", "==", 1)], [postavi("x", 4)], prioritet=100),
    ])
    masina.unapred(m)
    assert [a.pravilo for a in masina.trag] == ["vazno", "oba", "novo", "staro"]
    assert m.vrednost("x") == 4  # prvi zakljucak ostaje


def test_ulancavanje_unazad_izvodi_potciljeve():
    pravila = [
        pravilo("S1", [("bol", "==", "da")], [postavi("ozbiljno", "Da")], cf=0.6),
        pravilo("S2", [("dana", ">", 3)], [postavi("ozbiljno", "Da")], cf=0.5),
        pravilo("K", [("ozbiljno", "==", "Da")], [{"action": "advice", "id": 9}]),
    ]
    cilj = {"action": "advice", "id": 9}
    m = memorija(bol=("da", 1), dana=(5, 1))
    assert MasinaZakljucivanja(pravila).dokazi(cilj, m) == pytest.approx(0.8)
    assert MasinaZakljucivanja(pravila).dokazi(cilj, memorija(dana=(2, 1))) == 0


@pytest.mark.parametrize("ocena, ocekivano", [
    (1, ("nisko", 1.0)), (3, ("nisko", 0.8)), (4, ("srednje", 1.0)),
    (7, ("srednje", 1.0)), (8, ("visoko", 0.8)), (10, ("visoko", 1.0)),
])
def test_klizac_postaje_nivo(ocena, ocekivano):
    assert nivo_ocene(ocena) == ocekivano


def test_odgovori_postaju_cinjenice():
    m = napravi_memoriju({
        "P1": "Ne znam", "P1a": 9, "P1b": ["Bend"], "P2": "Klasicna",
        "P2a": "Ne znam", "P5b": "Srednji", "P5c": 9, "P6": "Delimicno",
        "P6a": "Velika (raspon do 5 pragova)", "P6b": 2, "P7": "5-8 akorda",
        "P7a": 7, "P10": "Da", "P10a": "Bez preferencije",
    })
    assert m.cinjenice["nivo"] == (1, 0.5)
    assert m.cinjenice["zice"] == ("Najlonske", 0.5)
    assert m.vrednost("glas") == "visok"      # srednji glas, ali lako peva visoko
    assert m.vrednost("barre") == "delimicno"
    assert m.vrednost("saka") == "mala"       # manja vrednost iz P6a i P6b
    assert m.vrednost("broj_akorda") == 7
    assert "ritam" not in m


@pytest.mark.parametrize("p1b, p6, barre", [
    (["Barre akordi"], None, "da"), (["Bend"], "Ne", "ne"), (["Bend"], "Da", "da"),
])
def test_barre_iz_p1b_ili_p6(p1b, p6, barre):
    odgovori = {"P1b": p1b} | ({"P6": p6} if p6 else {})
    assert napravi_memoriju(odgovori).vrednost("barre") == barre
