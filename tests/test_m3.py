"""Modul M3: sve grane iz poglavlja 4.5 dokumentacije."""

import pytest

from helpers import ocekivani_prelazi, prodji, prodji_modul, svi_prelazi, udji_u_modul

GRANANJE = {
    "P30": "P30a", "P30a": "P30b P31", "P30b": "P31",
    "P31": "P32a P35 P34",
    "P32a": "P32b P32", "P32b": "P33", "P32": "P33",
    "P35": "P36", "P36": "P33",
    "P34": "P33",
    "P33": "P33a P37", "P33a": "P37", "P37": "KRAJ",
}

POCETAK = [("P30", "Am F C G"), ("P30a", "Ne")]
SA_TONALITETOM = [("P30", "Am, F, C, G"), ("P30a", "Da"), ("P30b", "A mol")]
GLAS = ("P31", "Pesma je previsoka ili preniska za moj glas")
KAPO = [("P33", "Da"), ("P33a", 5), ("P37", "Tabulatura")]
BEZ_KAPOA = [("P33", "Ne"), ("P37", "Samo akordi")]


def test_sve_grane_kao_u_dokumentaciji():
    assert svi_prelazi("M3") == ocekivani_prelazi(GRANANJE)


@pytest.mark.parametrize("pocetak", [POCETAK, SA_TONALITETOM])
@pytest.mark.parametrize("cilj", [
    [GLAS, ("P32a", "Da"), ("P32b", ["A2", "E4"])],
    [GLAS, ("P32a", "Ne"), ("P32", -2)],
    [("P31", "Zelim lakse akorde"), ("P35", ["Barre (F, Bm)"]), ("P36", 10)],
    [("P31", "Zelim tacno odreden tonalitet"), ("P34", "G dur")],
])
@pytest.mark.parametrize("kraj", [KAPO, BEZ_KAPOA])
def test_sve_putanje(pocetak, cilj, kraj):
    prodji_modul("M3", pocetak + cilj + kraj)


def test_provera_akorda_i_opsega():
    tok = udji_u_modul("M3")
    assert tok.dalje("") == "Ovo polje je obavezno."
    assert tok.dalje(" , ") != ""
    assert "Xyz" in tok.dalje("Am Xyz G")
    prodji(tok, [("P30", "Am-F-C-G"), ("P30a", "Ne"), GLAS, ("P32a", "Da")])
    assert "u svakoj listi" in tok.dalje(["A2", None])
    assert "visa od najnize" in tok.dalje(["E4", "A2"])
    assert "visa od najnize" in tok.dalje(["E4", "E4"])
    assert tok.dalje(["B2", "C3"]) == ""
