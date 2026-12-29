"""Recnik pojmova: sadrzaj, pretraga, fusnote i prozor."""

import pytest
from PyQt6.QtCore import Qt
from PyQt6.QtTest import QTest

from glossary import Recnik
from helpers import prodji
from questions import MODULI, OPCIJA_ZA_MODUL

TRAZENI = [
    "prag", "zica", "tonalitet", "akord", "dur", "mol", "barre", "kapo",
    "tabulatura", "progresija", "stimovanje", "transpozicija", "septakord",
    "sus akord", "power chord", "pickup", "takt", "tempo",
]


@pytest.fixture(scope="module")
def recnik(baza):
    return Recnik(baza.recnik())


def nazivi(pojmovi):
    return [red["pojam"] for red in pojmovi]


# --------------------------------------------------------------------------
# Sadrzaj
# --------------------------------------------------------------------------
def test_recnik_ima_sve_trazene_pojmove(recnik):
    svi = nazivi(recnik.pojmovi)
    assert len(svi) == len(set(svi)) == 47
    assert set(TRAZENI) <= set(svi)
    assert svi == sorted(svi, key=str.lower)


def test_objasnjenja_su_kratka_i_bez_kvacica(recnik):
    for red in recnik.pojmovi:
        tekst = red["objasnjenje"]
        assert tekst.isascii() and red["pojam"].isascii()
        assert 20 <= len(tekst) <= 130, red["pojam"]
        assert tekst[0].isupper() and tekst.endswith("."), red["pojam"]


def test_svaki_oblik_pripada_jednom_pojmu(recnik):
    oblici = [oblik for red in recnik.pojmovi for oblik in red["oblici"]]
    assert len(oblici) == len(set(oblici))
    for red in recnik.pojmovi:
        assert red["pojam"].lower() in red["oblici"]


# --------------------------------------------------------------------------
# Prepoznavanje u tekstu i pretraga
# --------------------------------------------------------------------------
@pytest.mark.parametrize("tekst, ocekivano", [
    ("Na kom pragu je barre?", ["prag", "barre"]),
    ("Prag, pragovi i PRAGOVIMA", ["prag"]),
    ("Unesite prag po zici.", ["prag", "zica"]),
    ("Power chord i sus akord nisu isto sto i akord.",
     ["power chord", "sus akord", "akord"]),
    ("Na zicama i u taktu", ["zica", "takt"]),
    ("Zelite li ritmicki predlog?", ["ritam"]),
    ("\u017dica i \u0161timovanje", ["zica", "stimovanje"]),
    ("Tonika, pragmatican, molim, tempera", []),  # samo cele reci
    ("", []),
])
def test_pojmovi_u_tekstu(recnik, tekst, ocekivano):
    assert nazivi(recnik.u_tekstu(tekst)) == ocekivano


def test_duzi_pojam_ima_prednost():
    """'ton skale' je jedan pojam i kada u recniku postoji i 'ton'."""
    pojmovi = [{"pojam": pojam, "objasnjenje": "", "oblici": [pojam]}
               for pojam in ("ton", "ton skale")]
    assert nazivi(Recnik(pojmovi).u_tekstu("Prvi ton skale")) == ["ton skale"]


def test_fusnota(recnik):
    prag, = [r["objasnjenje"] for r in recnik.pojmovi if r["pojam"] == "prag"]
    kapo, = [r["objasnjenje"] for r in recnik.pojmovi if r["pojam"] == "kapo"]
    assert recnik.fusnote("Do kog praga vam je udobno da stavite kapo?") == (
        f"* prag: {prag}\n* kapo: {kapo}")
    assert recnik.fusnote("Koliko dugo svirate gitaru?") == ""


@pytest.mark.parametrize("upit, prvi", [
    ("prag", "prag"), ("  KAPO ", "kapo"), ("\u017eica", "zica"), ("zic", "zica"),
    ("chord", "power chord"), ("ton", "ton"), ("hvat", "prstored"),
    ("stim", "stimovanje"), ("bpm", "tempo"),
])
def test_pretraga_nalazi_pojam(recnik, upit, prvi):
    assert nazivi(recnik.trazi(upit))[0] == prvi


def test_pretraga_bez_upita_i_bez_rezultata(recnik):
    assert recnik.trazi("") == recnik.trazi("   ") == recnik.pojmovi
    assert recnik.trazi("klavijatura") == []


# --------------------------------------------------------------------------
# Prozor i fusnote na ekranu
# --------------------------------------------------------------------------
def prikazani(prozor):
    tabela = prozor.recnik.tabela
    return [tabela.item(i, 0).text() for i in range(tabela.rowCount())]


def test_fusnota_ispod_pitanja(prozor, recnik):
    pitanja = prozor.pitanja
    prozor.dobrodoslica.dugme.click()
    prozor.tok.dalje(OPCIJA_ZA_MODUL["M4"])
    prodji(prozor.tok, [
        ("P40a", "Zuji"), ("P40b", 5),
        ("P40", MODULI["M4"]["pitanja"]["P40"]["opcije"][0])])
    prozor.osvezi()
    tekst = prozor.tok.trenutno()["tekst"]
    assert "zic" in tekst  # P41: Da li je problem na jednoj zici ili na vise?
    assert pitanja.fusnota.isVisible()
    assert pitanja.fusnota.text() == recnik.fusnote(tekst)
    assert pitanja.fusnota.text().startswith("* zica: ")
    assert pitanja.tekst.y() < pitanja.fusnota.y() < pitanja.oblast.y()
    # Pitanje bez pojmova nema ni fusnotu.
    prozor.nazad()
    assert recnik.fusnote(prozor.tok.trenutno()["tekst"]) == ""
    assert not pitanja.fusnota.isVisible()


def test_zaglavlje_staje_u_najmanji_prozor(prozor, aplikacija):
    """Najduzi naziv modula, dugme Recnik i dugme Restartuj sve u jednom redu."""
    prozor.dobrodoslica.dugme.click()
    prozor.resize(520, 460)
    for modul in MODULI.values():
        for pid in modul["pitanja"]:
            prozor.pitanja.modul.setText(f"{modul['naziv']}   \u00b7   {pid}")
            for _ in range(3):
                aplikacija.processEvents()
            assert prozor.pitanja.minimumSizeHint().width() <= 520, pid


def test_recnik_se_otvara_sa_oba_ekrana(prozor):
    assert not prozor.recnik.isVisible()
    prozor.dobrodoslica.recnik.click()
    assert prozor.recnik.isVisible() and not prozor.recnik.isModal()
    assert len(prikazani(prozor)) == 47
    prozor.recnik.zatvori.click()
    assert not prozor.recnik.isVisible()

    prozor.dobrodoslica.dugme.click()
    prozor.pitanja.unos.grupa.buttons()[2].click()
    prozor.pitanja.recnik.click()
    assert prozor.recnik.isVisible()
    # Izabrani odgovor ostaje, i moze da se nastavi dok je recnik otvoren.
    assert prozor.pitanja.odgovor() == OPCIJA_ZA_MODUL["M3"]
    prozor.pitanja.dalje.click()
    assert prozor.tok.modul == "M3" and prozor.recnik.isVisible()


def test_pretraga_u_prozoru(prozor):
    prozor.dobrodoslica.recnik.click()
    recnik = prozor.recnik
    QTest.keyClicks(recnik.pretraga, "kapo")
    assert prikazani(prozor)[0] == "kapo"
    assert "gitara zvuci vise" in recnik.tabela.item(0, 1).text()
    QTest.keyClick(recnik.pretraga, Qt.Key.Key_Return)
    assert recnik.isVisible()  # Enter ne zatvara prozor
    recnik.pretraga.setText("xyz")
    assert recnik.prazno.isVisible() and not recnik.tabela.isVisible()
    recnik.zatvori.click()
    prozor.dobrodoslica.recnik.click()  # sledeci put krece od svih pojmova
    assert recnik.pretraga.text() == "" and len(prikazani(prozor)) == 47


@pytest.mark.parametrize("sirina", [360, 640, 1100])
def test_objasnjenja_se_ne_seku(prozor, aplikacija, sirina):
    prozor.dobrodoslica.recnik.click()
    prozor.recnik.resize(sirina, 500)
    aplikacija.processEvents()
    tabela = prozor.recnik.tabela
    red_teksta = tabela.fontMetrics().lineSpacing()
    for i in range(tabela.rowCount()):
        sirina_teksta = tabela.fontMetrics().horizontalAdvance(tabela.item(i, 1).text())
        najmanje_redova = -(-sirina_teksta // (tabela.columnWidth(1) - 26))
        assert tabela.rowHeight(i) >= najmanje_redova * red_teksta + 14
