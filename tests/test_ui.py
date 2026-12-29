"""Prolaz kroz module klikom na prave kontrole u prozoru."""

import random

import pytest
from PyQt6.QtCore import QModelIndex, Qt, QTimer
from PyQt6.QtWidgets import QAbstractItemView, QApplication, QLabel, QMessageBox

from database import GreskaBaze
from flow import CUVANJE, IZBOR, IZLAZ, KRAJ_MODULA, MODUL, POCETAK
from helpers import nasumican_odgovor
from main import GlavniProzor
from output_view import DijagramAkorda, Dijagrami, Kako
from questions import OPCIJA_ZA_MODUL
from questions_m1 import PRIORITETI
from screens import podesi_izgled


@pytest.fixture(scope="session")
def aplikacija():
    app = QApplication.instance() or QApplication([])
    podesi_izgled(app)
    return app


@pytest.fixture
def prozor(aplikacija, baza):
    prozor = GlavniProzor(baza)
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
    elif tip == "rang":
        for red, stavka in enumerate(odgovor):
            trenutni = prozor.pitanja.odgovor().index(stavka)
            if trenutni != red:  # isto sto uradi prevlacenje navise
                prazan = QModelIndex()
                assert unos.lista.model().moveRow(prazan, trenutni, prazan, red)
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

    # Izlaz modula, pa P99 i nazad.
    assert prozor.tok.mesto == IZLAZ
    assert prozor.ekrani.currentWidget() is prozor.izlaz
    assert prozor.izlaz.naslov.text() == prozor.tok.izlazi[modul]["naslov"]
    assert prozor.izlaz.sadrzaj.kontrole
    prozor.izlaz.dalje.click()
    assert prozor.tok.mesto == KRAJ_MODULA
    assert prozor.ekrani.currentWidget() is prozor.pitanja
    assert prozor.pitanja.poruka.text() == "Modul zavrsen"
    assert prozor.pitanja.poruka.isVisible()

    prozor.pitanja.nazad.click()
    assert prozor.ekrani.currentWidget() is prozor.izlaz
    prozor.izlaz.nazad.click()
    for i, (pid, odgovor) in enumerate(reversed(predeno)):
        if i:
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
             "Po nazivu ili izvodacu", "lestvica")
    assert not prozor.pitanja.preskoci.isVisible()
    odgovori(prozor, "Lestvica G dur")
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


# --------------------------------------------------------------------------
# Rangiranje prevlacenjem (P9)
# --------------------------------------------------------------------------
def do_ranga(prozor):
    udji(prozor, "M1")
    odgovori(prozor, "Vise od 2 godine", 9, ["Barre akordi"], "Elektricna", "Dzez",
             5, "Da", "G dur", "Srednja (raspon do 4 praga)", 5,
             ["Nista od navedenog"], "4 akorda", 100)
    assert prozor.tok.trenutno()["id"] == "P9"


def test_rang_lista_je_podesena_za_prevlacenje(prozor):
    do_ranga(prozor)
    lista = prozor.pitanja.unos.lista
    assert lista.dragDropMode() == QAbstractItemView.DragDropMode.InternalMove
    assert lista.defaultDropAction() == Qt.DropAction.MoveAction
    assert lista.selectedItems() == [lista.item(0)]
    assert prozor.pitanja.odgovor() == PRIORITETI
    natpisi = [n.text() for n in prozor.pitanja.unos.findChildren(QLabel)]
    assert "Prevucite stavke, najvaznija neka bude na vrhu" in natpisi
    # Sve stavke se vide bez klizaca u samoj listi.
    assert lista.verticalScrollBar().maximum() == 0


def test_nazad_vraca_poredjan_redosled(prozor):
    do_ranga(prozor)
    poredano = [PRIORITETI[i] for i in (2, 0, 3, 1)]
    unesi(prozor, poredano)
    prozor.pitanja.nazad.click()          # bez Dalje: pamti se i nacrt
    prozor.pitanja.dalje.click()
    assert prozor.pitanja.odgovor() == poredano
    odgovori(prozor, poredano)
    assert prozor.tok.odgovori["M1"]["P9"] == poredano
    prozor.pitanja.nazad.click()
    assert prozor.pitanja.odgovor() == poredano


# --------------------------------------------------------------------------
# Izlaz i cuvanje
# --------------------------------------------------------------------------
def do_izlaza_m3(prozor):
    udji(prozor, "M3")
    odgovori(prozor, "Am F C G", "Ne", "Zelim tacno odreden tonalitet", "G mol", "Da")
    prozor.pitanja.unos.klizac.setValue(7)
    odgovori(prozor, 7, "Akordi sa dijagramima")
    assert prozor.tok.mesto == IZLAZ


def test_izlaz_prikazuje_blokove(prozor):
    do_izlaza_m3(prozor)
    tekstovi = " ".join(
        n.text() for n in prozor.izlaz.sadrzaj.findChildren(QLabel))
    assert "Stavite kapo na 3. prag i svirajte Em - C - G - D." in tekstovi
    dijagrami = prozor.izlaz.sadrzaj.findChildren(DijagramAkorda)
    assert [d.akord["ime"] for d in dijagrami] == ["Em", "C", "G", "D"]
    kako = prozor.izlaz.sadrzaj.findChild(Kako)
    assert not kako.tekst.isVisible()
    kako.dugme.click()
    assert kako.tekst.isVisible()


def test_dijagram_za_levoruke_je_ogledalo(aplikacija):
    akord = {"ime": "C", "zice": [None, 3, 2, 0, 1, 0], "prsti": [0, 3, 2, 0, 1, 0],
             "barre": False}
    desni, levi = DijagramAkorda(akord), DijagramAkorda(akord, levoruki=True)
    assert desni.x_zice(0) == levi.x_zice(5) < levi.x_zice(0)
    assert not levi.grab().isNull()
    visoko = {**akord, "zice": [None, 10, 12, 12, 12, 10]}
    assert DijagramAkorda(visoko).pocetni_prag == 10


def test_dijagrami_prelaze_u_novi_red(prozor, aplikacija):
    do_izlaza_m3(prozor)
    dijagrami = prozor.izlaz.sadrzaj.findChild(Dijagrami)
    visine = []
    for sirina in (1000, 520):
        prozor.resize(sirina, 720)
        aplikacija.processEvents()
        aplikacija.processEvents()
        visine.append(dijagrami.height())
        for dijagram in dijagrami.dijagrami:
            assert dijagrami.rect().contains(dijagram.geometry())
    assert visine[0] < visine[1]


def test_cuvanje_sesije_kroz_prozor(prozor):
    pre = len(prozor.baza.sesije())
    do_izlaza_m3(prozor)
    prozor.izlaz.dalje.click()
    odgovori(prozor, "Ne, zavrsi")
    assert prozor.tok.mesto == CUVANJE
    odgovori(prozor, "Da")
    assert prozor.ekrani.currentWidget() is prozor.dobrodoslica
    assert prozor.dobrodoslica.obavestenje.text() == "Rezultat je sacuvan."
    sesije = prozor.baza.sesije()
    assert len(sesije) == pre + 1
    assert sesije[-1]["modul"] == "M3"
    assert sesije[-1]["cinjenice"]["P30"] == "Am F C G"
    assert sesije[-1]["rezultat"]["oblici"] == ["Em", "C", "G", "D"]


def test_greska_pri_cuvanju_se_prikazuje(prozor, monkeypatch):
    def pokvareno(_):
        raise GreskaBaze("Rezultat nije sacuvan: disk je pun")

    do_izlaza_m3(prozor)
    prozor.izlaz.dalje.click()
    odgovori(prozor, "Ne, zavrsi")
    monkeypatch.setattr(prozor.baza, "sacuvaj_sesiju", pokvareno)
    unesi(prozor, "Da")
    prozor.pitanja.dalje.click()
    assert "disk je pun" in prozor.pitanja.greska.text()
    assert prozor.tok.mesto == CUVANJE
