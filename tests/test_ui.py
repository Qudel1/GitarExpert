"""Prolaz kroz module klikom na prave kontrole u prozoru."""

import random

import pytest
from PyQt6.QtCore import QTimer
from PyQt6.QtWidgets import QApplication, QMessageBox

from flow import IZBOR, KRAJ_MODULA, MODUL, POCETAK
from helpers import nasumican_odgovor
from main import GlavniProzor
from questions import OPCIJA_ZA_MODUL
from screens import podesi_izgled


@pytest.fixture(scope="session")
def aplikacija():
    app = QApplication.instance() or QApplication([])
    podesi_izgled(app)
    return app


@pytest.fixture
def prozor(aplikacija):
    prozor = GlavniProzor()
    prozor.show()
    yield prozor
    prozor.close()
    prozor.deleteLater()
    aplikacija.processEvents()


def unesi(prozor, odgovor):
    """Postavlja odgovor kroz kontrole, kao sto bi to uradio korisnik."""
    unos = prozor.pitanja.unos
    tip = prozor.tok.trenutno()["tip"]
    if tip == "radio":
        next(d for d in unos.grupa.buttons() if d.text() == odgovor).click()
    elif tip == "checkbox":
        for polje in unos.polja:
            if polje.isChecked() and polje.text() not in odgovor:
                polje.click()
        for polje in unos.polja:
            if polje.text() in odgovor and not polje.isChecked():
                polje.click()
    elif tip == "combo":
        unos.lista.setCurrentText(odgovor)
    elif tip == "combo_grupa":
        for lista, vrednost in zip(unos.liste, odgovor):
            lista.setCurrentText(vrednost)
    elif tip == "slider":
        unos.klizac.setValue(odgovor)
    elif tip == "slider_grupa":
        for ime, vrednost in odgovor.items():
            unos.klizaci[ime].setValue(vrednost)
    else:
        unos.polje.setText(odgovor)
    assert prozor.pitanja.odgovor() == odgovor


def udji(prozor, modul):
    prozor.dobrodoslica.dugme.click()
    odgovori(prozor, OPCIJA_ZA_MODUL[modul])


def odgovori(prozor, *niz):
    for odgovor in niz:
        unesi(prozor, odgovor)
        prozor.pitanja.dalje.click()
        assert prozor.pitanja.greska.text() == ""


@pytest.mark.parametrize("modul", list(OPCIJA_ZA_MODUL))
@pytest.mark.parametrize("seme", range(6))
def test_ceo_modul_kroz_prozor_i_nazad(prozor, modul, seme):
    rng = random.Random(seme)
    udji(prozor, modul)
    predeno = []
    while prozor.tok.mesto == MODUL:
        pitanje = prozor.tok.trenutno()
        assert prozor.pitanja.tekst.text() == pitanje["tekst"]
        odgovor = nasumican_odgovor(pitanje, rng)
        predeno.append((pitanje["id"], odgovor))
        odgovori(prozor, odgovor)

    assert prozor.tok.mesto == KRAJ_MODULA
    assert prozor.pitanja.poruka.text() == "Modul zavrsen"
    assert prozor.pitanja.poruka.isVisible()

    for pid, odgovor in reversed(predeno):
        prozor.pitanja.nazad.click()
        assert prozor.pitanja.modul.text().endswith(pid)
        assert prozor.pitanja.odgovor() == odgovor
    prozor.pitanja.nazad.click()
    assert prozor.tok.mesto == IZBOR
    prozor.pitanja.nazad.click()
    assert prozor.ekrani.currentWidget() is prozor.dobrodoslica


def test_obavezan_odgovor_i_najvise_dva(prozor):
    udji(prozor, "M1")
    prozor.pitanja.dalje.click()
    assert "Izaberite odgovor" in prozor.pitanja.greska.text()
    assert prozor.tok.trenutno()["id"] == "P1"

    odgovori(prozor, "Ne znam", 5, ["Bend"], "Elektricna", "Pop / rok", "")
    polja = prozor.pitanja.unos.polja
    for polje in polja[:3]:
        polje.click()
    assert [p.isChecked() for p in polja] == [True, True, False, False, False]
    assert "najvise 2" in prozor.pitanja.greska.text()


def test_nista_od_navedenog_iskljucuje_ostalo(prozor):
    udji(prozor, "M1")
    odgovori(prozor, "Ne znam", 5)
    polja = {p.text(): p for p in prozor.pitanja.unos.polja}
    polja["Bend"].click()
    polja["Prebiranje"].click()
    polja["Nista od navedenog"].click()
    assert prozor.pitanja.odgovor() == ["Nista od navedenog"]
    polja["Bend"].click()
    assert prozor.pitanja.odgovor() == ["Bend"]


def test_drugi_akordi_iz_teksta(prozor):
    udji(prozor, "M4")
    odgovori(prozor, "", 5, "Zujanje ili prigusen zvuk", "Vise zica",
             ["Zica 6 (E)", "Zica 5 (A)"], "Samo na odredenim")
    unos = prozor.pitanja.unos
    unos.polja[0].click()
    unos.dopuna.setText("Dsus4, x7")
    prozor.pitanja.dalje.click()
    assert "x7" in prozor.pitanja.greska.text()
    unos.dopuna.setText("Dsus4, C")
    prozor.pitanja.dalje.click()
    prozor.pitanja.nazad.click()
    assert prozor.pitanja.odgovor() == ["C", "Dsus4"]
    assert prozor.pitanja.unos.dopuna.text() == "Dsus4"


def test_dugme_preskoci_se_vidi_samo_kad_sme(prozor):
    udji(prozor, "M6")
    odgovori(prozor, "Da pronadem tabulaturu (pesma, riff, vezba)",
             "Po nazivu ili izvodacu", "romanza")
    assert not prozor.pitanja.preskoci.isVisible()
    odgovori(prozor, "Romanza - narodna")
    assert prozor.pitanja.preskoci.isVisible()
    prozor.pitanja.preskoci.click()
    assert prozor.tok.trenutno()["id"] == "P67"
    assert not prozor.pitanja.preskoci.isVisible()


def test_zasto_se_otvara_i_zatvara(prozor):
    udji(prozor, "M1")
    assert not prozor.pitanja.zasto.isVisible()
    prozor.pitanja.zasto_dugme.click()
    assert prozor.pitanja.zasto.isVisible()
    prozor.pitanja.zasto_dugme.click()
    assert not prozor.pitanja.zasto.isVisible()


@pytest.mark.parametrize("dugme, obrisano", [("Obrisi sve", True), ("Otkazi", False)])
def test_restart_trazi_potvrdu(prozor, dugme, obrisano):
    udji(prozor, "M5")
    odgovori(prozor, "Barre akordi")

    def klikni():
        dijalog = prozor.findChild(QMessageBox)
        next(d for d in dijalog.buttons() if d.text() == dugme).click()

    QTimer.singleShot(0, klikni)
    prozor.pitanja.restart.click()
    if obrisano:
        assert prozor.tok.mesto == POCETAK
        assert prozor.tok.odgovori == {}
        assert prozor.ekrani.currentWidget() is prozor.dobrodoslica
    else:
        assert prozor.tok.trenutno()["id"] == "P51"
        assert prozor.tok.odgovori["M5"] == {"P50": "Barre akordi"}


def test_prozor_moze_da_se_menja_po_velicini(prozor, aplikacija):
    udji(prozor, "M1")
    for sirina, visina in ((520, 460), (1600, 900)):
        prozor.resize(sirina, visina)
        aplikacija.processEvents()
        assert (prozor.width(), prozor.height()) == (sirina, visina)
        for dugme in (prozor.pitanja.nazad, prozor.pitanja.dalje, prozor.pitanja.restart):
            ugao = dugme.mapTo(prozor, dugme.rect().bottomRight())
            assert prozor.rect().contains(ugao)
