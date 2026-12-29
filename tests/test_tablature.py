"""Tabulature: ispis, obrasci i transpozicija (poglavlja 6.13 i 9.5)."""

import pytest

from fingering import generisi_prstorede, procitaj_zice
from music import procitaj_akord
from tablature import (
    BAS_AKORD, OBRASCI, PREBIRANJE, STRUM, akord_kao_dogadaj, generisi_tab,
    ima_prazne_zice, ispisi_tab, izaberi_prstorede, pragovi, primeni_obrazac,
    procitaj_tab, ton_po_ton, transponuj_tab,
)

C_DUR = procitaj_zice("x 3 2 0 1 0")


def test_prebiranje_c_dura_kao_u_poglavlju_9_5():
    """TC12: osam dogadaja, A3 D2 G0 B1 e0 B1 G0 D2."""
    takt = primeni_obrazac(C_DUR, OBRASCI[PREBIRANJE, "4/4"])
    assert takt == [{5: 3}, {4: 2}, {3: 0}, {2: 1}, {1: 0}, {2: 1}, {3: 0}, {4: 2}]
    assert ispisi_tab([takt], ["C"]) == "\n".join([
        "  C",
        "e|--------0-------|",
        "B|------1---1-----|",
        "G|----0-------0---|",
        "D|--2-----------2-|",
        "A|3---------------|",
        "E|----------------|",
    ])


def test_vertikalni_i_horizontalni_zapis():
    assert akord_kao_dogadaj(C_DUR) == {5: 3, 4: 2, 3: 0, 2: 1, 1: 0}
    assert ton_po_ton(C_DUR) == [{5: 3}, {4: 2}, {3: 0}, {2: 1}, {1: 0}]


def test_dvocifreni_pragovi_se_ne_lepe():
    tab = ispisi_tab([[{6: 10}, {6: 12}, {6: 9}]])
    assert tab.splitlines()[-1] == "E|10-12-9-|"


@pytest.mark.parametrize("obrazac, takt", list(OBRASCI))
def test_ispis_pa_citanje_daje_isto(obrazac, takt):
    akordi = [procitaj_akord(a) for a in ("Am", "F", "C", "G", "D", "Bm")]
    prstoredi = izaberi_prstorede(akordi)
    taktovi = generisi_tab(prstoredi, obrazac, takt, ponavljanja=2)
    assert len(taktovi) == 12
    tekst = ispisi_tab(taktovi, ["Am", "F", "C", "G", "D", "Bm"] * 2)
    assert procitaj_tab(tekst) == (taktovi, ["Am", "F", "C", "G", "D", "Bm"] * 2)
    for blok in tekst.split("\n\n"):
        assert len({len(linija) for linija in blok.split("\n")[1:]}) == 1


def test_bas_je_najdublja_zica():
    for naziv, zica in (("G", 6), ("A", 5), ("D", 4)):
        hvat = generisi_prstorede(procitaj_akord(naziv))[0].zice
        takt = primeni_obrazac(hvat, OBRASCI[BAS_AKORD, "3/4"])
        assert list(takt[0]) == [zica]
        assert takt[1] == takt[2] == akord_kao_dogadaj(hvat)


def test_transpozicija_tabulature():
    """TC13: svi pragovi se povecavaju za isti broj."""
    taktovi = generisi_tab([generisi_prstorede(procitaj_akord("C"))[0]], STRUM, "4/4")
    assert ima_prazne_zice(taktovi)
    vise = transponuj_tab(taktovi, 2)
    assert pragovi(vise) == [prag + 2 for prag in pragovi(taktovi)]
    assert transponuj_tab(taktovi, -1) is None      # prazna zica nema prag ispod
    assert transponuj_tab([[{1: 12}]], 4) is None   # iznad 15. praga
    assert transponuj_tab([[{1: 12}]], 3) == [[{1: 15}]]


def test_sledeci_prstored_je_blizu_prethodnog():
    c, g = izaberi_prstorede([procitaj_akord("C"), procitaj_akord("G")])
    assert (c.zapis(), g.zapis()) == ("x 3 2 0 1 0", "3 2 0 0 0 3")
