"""Istorija sesija: cuvanje celog prikaza, lista, otvaranje i brisanje."""

import json
import random

import pytest
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtTest import QTest
from PyQt6.QtWidgets import QLabel, QMessageBox, QPushButton

from database import DODAJ_SESIJU, GreskaBaze, red_sesije
from flow import POCETAK, Tok
from helpers import nasumican_prolaz
from history_view import lepo_vreme
from output_view import SviRezultati
from questions import DRUGI_MODUL, MODULI, ZAVRSI
from results import izlazi_sesije, izvedi

LEVI = Qt.MouseButton.LeftButton


@pytest.fixture
def cista(baza):
    """Zajednicka baza bez sesija iz ranijih testova."""
    with baza.veza:
        baza.veza.execute("DELETE FROM sessions")
    return baza


def zavrsi(baza, moduli, seme=1, tok=None):
    """Tok koji je zavrsio date module i stoji na P99."""
    tok = tok or Tok(
        lambda modul, odgovori: izvedi(baza, modul, odgovori),
        lambda zapisi, id_sesije: (baza.sacuvaj_sesiju(zapisi, id_sesije), ""))
    for i, modul in enumerate(moduli):
        if i:
            tok.dalje(DRUGI_MODUL)
        nasumican_prolaz(modul, random.Random(seme), tok=tok)
    return tok


def upisi(baza, vreme, *moduli):
    """Sesija sacuvana u zadato vreme."""
    tok = zavrsi(baza, moduli)
    zapisi = [
        (modul, tok.odgovori[modul],
         {"naslov": tok.izlazi[modul]["naslov"],
          "blokovi": tok.izlazi[modul]["blokovi"], **tok.izlazi[modul]["podaci"]})
        for modul in sorted(moduli)]
    with baza.veza:
        baza.veza.execute(DODAJ_SESIJU, red_sesije(vreme, zapisi))


def tekstovi(widget):
    return [labela.text() for labela in widget.findChildren(QLabel)]


# --------------------------------------------------------------------------
# Baza i sacuvan prikaz
# --------------------------------------------------------------------------
@pytest.mark.parametrize("seme", range(4))
def test_sacuvan_prikaz_je_isti_kao_zavrsni_ekran(aplikacija, cista, seme):
    """Poredi se slika zavrsnog ekrana i slika sesije procitane iz baze."""
    tok = zavrsi(cista, MODULI, seme)
    tok.dalje(ZAVRSI)
    original = tok.trenutno()["izlazi"]
    assert tok.dalje("Da") == ""
    sesija, = cista.sesije()
    # Bez baze: sve sto treba za prikaz mora da bude u sacuvanom redu.
    procitano = izlazi_sesije(None, sesija)

    assert [naziv for naziv, _ in procitano] == [m["naziv"] for m in MODULI.values()]
    slike = []
    for izlazi in (original, procitano):
        prikaz = SviRezultati(izlazi)
        prikaz.resize(860, prikaz.sizeHint().height())
        slike.append(prikaz.grab().toImage())
    assert slike[0] == slike[1]


def test_prikaz_se_cita_iz_baze_a_ne_racuna_ponovo(cista):
    """Sacuvana sesija ostaje ista i ako se pravila kasnije promene."""
    upisi(cista, "2026-12-29 10:00:00", "M3", "M5")
    sesija, = cista.sesije()
    assert [izlaz["blokovi"] for _, izlaz in izlazi_sesije(None, sesija)] == [
        sesija["rezultat"][modul]["blokovi"] for modul in ("M3", "M5")]


def test_sesija_sacuvana_pre_istorije_dobija_prikaz_iz_odgovora(cista):
    tok = zavrsi(cista, MODULI)
    stari = [(modul, tok.odgovori[modul], {"naslov": tok.izlazi[modul]["naslov"]})
             for modul in MODULI]
    cista.sacuvaj_sesiju(stari)
    sesija, = cista.sesije()
    for modul, (_, izlaz) in zip(MODULI, izlazi_sesije(cista, sesija)):
        assert json.dumps(izlaz["blokovi"]) == json.dumps(
            tok.izlazi[modul]["blokovi"])


def test_brisanje_brise_samo_izabranu_sesiju(cista):
    for sat in ("10", "12", "11"):
        upisi(cista, f"2026-12-29 {sat}:00:00", "M3")
    najnovija, srednja, najstarija = cista.sesije()
    assert [s["vreme"][11:13] for s in cista.sesije()] == ["12", "11", "10"]
    znanje = cista.broj_zapisa()
    cista.obrisi_sesiju(srednja["id"])
    assert cista.sesije() == [najnovija, najstarija]
    assert cista.broj_zapisa() == {**znanje, "sessions": 2}


# --------------------------------------------------------------------------
# Ekrani
# --------------------------------------------------------------------------
def redovi(prozor):
    tabela = prozor.istorija.tabela
    return [tuple(tabela.item(i, j).text() for j in range(2))
            for i in range(tabela.rowCount())]


@pytest.fixture
def sa_sesijama(prozor, cista):
    """Otvorena istorija sa tri sesije."""
    upisi(cista, "2026-12-28 09:05:00", "M3")
    upisi(cista, "2026-12-29 18:30:00", "M2")
    upisi(cista, "2026-12-29 15:51:42", "M1", "M4")
    prozor.dobrodoslica.istorija.click()
    return prozor


def test_prazna_istorija(prozor, cista):
    prozor.dobrodoslica.istorija.click()
    istorija = prozor.istorija
    assert prozor.ekrani.currentWidget() is istorija
    assert istorija.prazno.text() == "Nema sacuvanih sesija"
    assert istorija.prazno.isVisible() and not istorija.tabela.isVisible()
    assert not istorija.otvori.isEnabled() and not istorija.obrisi.isEnabled()
    istorija.nazad.click()
    assert prozor.ekrani.currentWidget() is prozor.dobrodoslica


def test_lista_je_od_najnovije(sa_sesijama):
    assert redovi(sa_sesijama) == [
        ("29.12.2026. 18:30", MODULI["M2"]["naziv"]),
        ("29.12.2026. 15:51", f"{MODULI['M1']['naziv']}\n{MODULI['M4']['naziv']}"),
        ("28.12.2026. 09:05", MODULI["M3"]["naziv"])]
    istorija = sa_sesijama.istorija
    assert istorija.tabela.isVisible() and not istorija.prazno.isVisible()
    assert istorija.izabrana()["moduli"] == ["M2"]  # prva je vec izabrana


@pytest.mark.parametrize("dvoklik", [True, False])
def test_otvaranje_sacuvane_sesije(sa_sesijama, dvoklik):
    prozor = sa_sesijama
    if dvoklik:
        tabela = prozor.istorija.tabela
        mesto = tabela.visualItemRect(tabela.item(1, 0)).center()
        QTest.mouseClick(tabela.viewport(), LEVI, pos=mesto)
        QTest.mouseDClick(tabela.viewport(), LEVI, pos=mesto)
    else:
        prozor.istorija.tabela.selectRow(1)
        prozor.istorija.otvori.click()
    sacuvana = prozor.sacuvana
    assert prozor.ekrani.currentWidget() is sacuvana
    assert "29.12.2026. 15:51" in sacuvana.zaglavlje.text()
    assert [s.modul.text() for s in sacuvana.rezultati.sekcije] == [
        MODULI["M1"]["naziv"], MODULI["M4"]["naziv"]]
    # Samo za citanje: nema pitanja P101 ni dugmeta Pocni ispocetka.
    natpisi = {d.text() for d in sacuvana.findChildren(QPushButton)}
    assert "Nazad" in natpisi
    assert not natpisi & {"Da", "Ne", "Pocni ispocetka", "Restartuj sve"}
    assert "Zelite li da sacuvamo rezultat?" not in tekstovi(sacuvana)
    # Gledanje istorije ne menja tok, a Nazad vraca na listu pa na pocetak.
    assert (prozor.tok.mesto, prozor.tok.izlazi) == (POCETAK, {})
    assert len(prozor.baza.sesije()) == 3
    sacuvana.nazad.click()
    assert prozor.ekrani.currentWidget() is prozor.istorija
    assert prozor.istorija.tabela.currentRow() == 1
    prozor.istorija.nazad.click()
    assert prozor.ekrani.currentWidget() is prozor.dobrodoslica


def test_sesija_sacuvana_na_p101_je_u_istoriji(prozor, cista):
    prozor.zapocni()
    zavrsi(cista, ["M6", "M2"], tok=prozor.tok).dalje(ZAVRSI)
    prozor.osvezi()
    na_ekranu = tekstovi(prozor.zavrsni.rezultati)
    prozor.zavrsni.da.click()
    prozor.zavrsni.pocetak.click()
    prozor.dobrodoslica.istorija.click()
    prozor.istorija.otvori.click()
    assert tekstovi(prozor.sacuvana.rezultati) == na_ekranu


@pytest.mark.parametrize("dugme", ["Obrisi", "Otkazi"])
def test_brisanje_trazi_potvrdu(sa_sesijama, dugme):
    prozor, poruke = sa_sesijama, []

    def klikni():
        dijalog = prozor.findChild(QMessageBox)
        poruke.append(dijalog.text())
        next(d for d in dijalog.buttons() if d.text() == dugme).click()

    prozor.istorija.tabela.selectRow(1)
    QTimer.singleShot(0, klikni)
    prozor.istorija.obrisi.click()
    assert "29.12.2026. 15:51" in poruke[0]
    preostale = [s["moduli"] for s in prozor.baza.sesije()]
    if dugme == "Obrisi":
        assert preostale == [["M2"], ["M3"]]
        assert prozor.istorija.izabrana()["moduli"] == ["M3"]  # sledeca u listi
    else:
        assert preostale == [["M2"], ["M1", "M4"], ["M3"]]
    assert len(redovi(prozor)) == len(preostale)
    assert prozor.ekrani.currentWidget() is prozor.istorija


def test_brisanje_poslednje_sesije_prikazuje_prazno_stanje(sa_sesijama, monkeypatch):
    monkeypatch.setattr(sa_sesijama, "potvrdi_brisanje", lambda sesija: True)
    sa_sesijama.istorija.tabela.selectRow(2)
    for preostalo in (2, 1, 0):
        sa_sesijama.istorija.obrisi.click()
        assert len(redovi(sa_sesijama)) == preostalo
    assert sa_sesijama.istorija.prazno.isVisible()
    assert not sa_sesijama.istorija.obrisi.isEnabled()


def test_greska_pri_brisanju_se_prikazuje(sa_sesijama, monkeypatch):
    def pokvareno(_):
        raise GreskaBaze("Sesija nije obrisana: baza je zakljucana")

    monkeypatch.setattr(sa_sesijama, "potvrdi_brisanje", lambda sesija: True)
    monkeypatch.setattr(sa_sesijama.baza, "obrisi_sesiju", pokvareno)
    sa_sesijama.istorija.obrisi.click()
    assert "baza je zakljucana" in sa_sesijama.istorija.greska.text()
    assert sa_sesijama.istorija.greska.isVisible()
    assert len(redovi(sa_sesijama)) == 3


def test_istorija_u_najmanjem_prozoru(sa_sesijama, aplikacija):
    prozor = sa_sesijama
    prozor.resize(520, 460)
    aplikacija.processEvents()
    for dugme in (prozor.istorija.nazad, prozor.istorija.obrisi,
                  prozor.istorija.otvori):
        assert prozor.rect().contains(dugme.mapTo(prozor, dugme.rect().bottomRight()))
    assert prozor.istorija.tabela.height() > 150


def test_lepo_vreme():
    assert lepo_vreme("2026-01-02 03:04:05") == "02.01.2026. 03:04"
