"""Prolaz kroz module klikom na prave kontrole u prozoru."""

import random

import pytest
from PyQt6.QtCore import QModelIndex, Qt, QTimer
from PyQt6.QtWidgets import QAbstractItemView, QLabel, QMessageBox

from database import GreskaBaze
from flow import IZBOR, KRAJ_MODULA, MODUL, POCETAK, ZAVRSNI
from helpers import nasumican_odgovor, nasumican_prolaz
from output_view import DijagramAkorda, Dijagrami, Kako
from questions import MODULI, OPCIJA_ZA_MODUL
from questions_m1 import PRIORITETI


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

    # Posle modula ide samo P99, bez rezultata i bez dugmeta Nazad.
    assert prozor.tok.mesto == KRAJ_MODULA
    assert prozor.ekrani.currentWidget() is prozor.pitanja
    assert prozor.pitanja.poruka.text() == "Modul zavrsen"
    assert prozor.pitanja.poruka.isVisible()
    assert not prozor.pitanja.nazad.isVisible()

    # Ista putanja ponovo, pa Nazad od poslednjeg pitanja do pocetka.
    odgovori(prozor, "Ponovi isti modul")
    for pid, odgovor in predeno[:-1]:
        assert prozor.pitanja.modul.text().endswith(pid)
        odgovori(prozor, odgovor)
    assert prozor.pitanja.nazad.isVisible()
    for pid, odgovor in reversed(predeno[:-1]):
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
# P0 i P99
# --------------------------------------------------------------------------
def zavrsi_m2(prozor, akord="Em"):
    odgovori(prozor, "Ukucacu naziv akorda", "Standardni (EADGBE)", akord, ["Tonovi"])
    assert prozor.tok.mesto == KRAJ_MODULA


def dugmad(prozor):
    """{natpis: da li moze da se izabere} za radio dugmad na ekranu."""
    return {d.text(): d.isEnabled() for d in prozor.pitanja.unos.grupa.buttons()}


def test_zavrsen_modul_je_siv_na_p0(prozor):
    udji(prozor, "M2")
    zavrsi_m2(prozor)
    assert all(dugmad(prozor).values())
    odgovori(prozor, "Drugi modul")
    stanje = dugmad(prozor)
    assert stanje.pop(f"{OPCIJA_ZA_MODUL['M2']} (zavrseno)") is False
    assert stanje == {
        opcija: True for modul, opcija in OPCIJA_ZA_MODUL.items() if modul != "M2"}
    # Klik na sivo dugme ne bira nista.
    prozor.pitanja.unos.grupa.buttons()[1].click()
    prozor.pitanja.dalje.click()
    assert prozor.tok.mesto == IZBOR
    assert "Izaberite odgovor" in prozor.pitanja.greska.text()


def test_drugi_modul_je_siv_kada_su_svi_zavrseni(prozor):
    prozor.dobrodoslica.dugme.click()
    for modul in MODULI:
        if prozor.tok.mesto == KRAJ_MODULA:
            prozor.tok.dalje("Drugi modul")
        nasumican_prolaz(modul, random.Random(4), tok=prozor.tok)
    prozor.osvezi()
    assert dugmad(prozor) == {
        "Drugi modul (svi moduli su zavrseni)": False,
        "Ponovi isti modul": True, "Kraj, prikazi rezultate": True}
    odgovori(prozor, "Kraj, prikazi rezultate")
    assert [s.modul.text() for s in prozor.zavrsni.rezultati.sekcije] == [
        modul["naziv"] for modul in MODULI.values()]


# --------------------------------------------------------------------------
# Zavrsni ekran i cuvanje
# --------------------------------------------------------------------------
def do_rezultata(prozor, i_m2=False):
    """Prolazi M3 (i M2 posle njega) i otvara zavrsni ekran."""
    udji(prozor, "M3")
    odgovori(prozor, "Am F C G", "Ne", "Zelim tacno odreden tonalitet", "G mol", "Da")
    prozor.pitanja.unos.klizac.setValue(7)
    odgovori(prozor, 7, "Akordi sa dijagramima")
    if i_m2:
        odgovori(prozor, "Drugi modul", OPCIJA_ZA_MODUL["M2"])
        zavrsi_m2(prozor)
    odgovori(prozor, "Kraj, prikazi rezultate")
    assert prozor.tok.mesto == ZAVRSNI
    assert prozor.ekrani.currentWidget() is prozor.zavrsni


def test_zavrsni_ekran_ima_sekcije_redom(prozor, aplikacija):
    do_rezultata(prozor, i_m2=True)
    zavrsni = prozor.zavrsni
    sekcije = zavrsni.rezultati.sekcije
    assert [s.modul.text() for s in sekcije] == [
        MODULI["M2"]["naziv"], MODULI["M3"]["naziv"]]
    assert [s.naslov.text() for s in sekcije] == ["Akord: Em", "Transpozicija i kapo"]
    aplikacija.processEvents()
    assert sekcije[0].y() + sekcije[0].height() <= sekcije[1].y()
    assert zavrsni.oblast.verticalScrollBar().maximum() > 0
    assert zavrsni.pitanje.text() == "Zelite li da sacuvamo rezultat?"
    # P101 i dugmad su uvek na ekranu, a ne na dnu liste.
    for dugme in (zavrsni.da, zavrsni.ne, zavrsni.nazad, zavrsni.pocetak):
        assert dugme.isVisible() and dugme.isEnabled()
    zavrsni.nazad.click()
    assert prozor.tok.mesto == KRAJ_MODULA
    assert prozor.ekrani.currentWidget() is prozor.pitanja


def test_rezultat_modula_prikazuje_blokove(prozor):
    do_rezultata(prozor)
    sadrzaj = prozor.zavrsni.rezultati
    tekstovi = " ".join(n.text() for n in sadrzaj.findChildren(QLabel))
    assert "Stavite kapo na 3. prag i svirajte Em - C - G - D." in tekstovi
    dijagrami = sadrzaj.findChildren(DijagramAkorda)
    assert [d.akord["ime"] for d in dijagrami] == ["Em", "C", "G", "D"]
    kako = sadrzaj.findChild(Kako)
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
    do_rezultata(prozor)
    dijagrami = prozor.zavrsni.rezultati.findChild(Dijagrami)
    visine = []
    for sirina in (1000, 520):
        prozor.resize(sirina, 720)
        aplikacija.processEvents()
        aplikacija.processEvents()
        visine.append(dijagrami.height())
        for dijagram in dijagrami.dijagrami:
            assert dijagrami.rect().contains(dijagram.geometry())
    assert visine[0] < visine[1]


def test_zavrsni_ekran_u_najmanjem_prozoru(prozor, aplikacija):
    do_rezultata(prozor, i_m2=True)
    prozor.zavrsni.da.click()
    prozor.resize(520, 460)
    aplikacija.processEvents()
    assert (prozor.width(), prozor.height()) == (520, 460)
    for dugme in (prozor.zavrsni.ne, prozor.zavrsni.nazad, prozor.zavrsni.pocetak):
        assert prozor.rect().contains(dugme.mapTo(prozor, dugme.rect().bottomRight()))
    assert prozor.zavrsni.oblast.height() > 100


def test_cuvanje_je_jedan_red_za_sve_module(prozor):
    pre = len(prozor.baza.sesije())
    do_rezultata(prozor, i_m2=True)
    prozor.zavrsni.da.click()
    # Rezultati ostaju na ekranu, a sacuvano se ne cuva dva puta.
    assert prozor.ekrani.currentWidget() is prozor.zavrsni
    assert prozor.zavrsni.poruka.text() == "Rezultat je sacuvan."
    assert prozor.zavrsni.poruka.isVisible()
    assert not prozor.zavrsni.da.isEnabled() and not prozor.zavrsni.ne.isEnabled()
    sesije = prozor.baza.sesije()
    assert len(sesije) == pre + 1
    nova = max(sesije, key=lambda sesija: sesija["id"])
    assert nova["moduli"] == ["M2", "M3"]
    assert nova["cinjenice"]["M3"]["P30"] == "Am F C G"
    assert nova["rezultat"]["M3"]["oblici"] == ["Em", "C", "G", "D"]
    assert nova["rezultat"]["M2"]["akord"] == "Em"


def test_ne_na_p101_ne_upisuje_nista(prozor):
    pre = len(prozor.baza.sesije())
    do_rezultata(prozor)
    prozor.zavrsni.ne.click()
    assert prozor.zavrsni.poruka.text() == "Rezultat nije sacuvan."
    assert prozor.zavrsni.da.isEnabled()
    assert len(prozor.baza.sesije()) == pre


def test_greska_pri_cuvanju_se_prikazuje(prozor, monkeypatch):
    def pokvareno(*_):
        raise GreskaBaze("Rezultat nije sacuvan: disk je pun")

    do_rezultata(prozor)
    monkeypatch.setattr(prozor.baza, "sacuvaj_sesiju", pokvareno)
    prozor.zavrsni.da.click()
    assert "disk je pun" in prozor.zavrsni.greska.text()
    assert prozor.zavrsni.greska.isVisible() and prozor.zavrsni.da.isEnabled()
    monkeypatch.undo()
    prozor.zavrsni.da.click()
    assert not prozor.zavrsni.greska.isVisible()
    assert prozor.zavrsni.poruka.isVisible()


@pytest.mark.parametrize("odgovor, potvrda", [
    ("Da", None), ("Ne", None), (None, True), (None, False),
])
def test_pocni_ispocetka(prozor, monkeypatch, odgovor, potvrda):
    """Potvrda se trazi samo ako korisnik nije odgovorio na P101."""
    pitano = []
    monkeypatch.setattr(
        prozor, "potvrdi_restart", lambda: pitano.append(1) or potvrda)
    do_rezultata(prozor)
    if odgovor:
        {"Da": prozor.zavrsni.da, "Ne": prozor.zavrsni.ne}[odgovor].click()
    prozor.zavrsni.pocetak.click()
    assert len(pitano) == (odgovor is None)
    if potvrda is False:
        assert prozor.ekrani.currentWidget() is prozor.zavrsni
        return
    assert prozor.ekrani.currentWidget() is prozor.dobrodoslica
    assert prozor.tok.odgovori == {} and prozor.tok.izlazi == {}
    prozor.dobrodoslica.dugme.click()
    assert all(dugmad(prozor).values()) and len(dugmad(prozor)) == 6
