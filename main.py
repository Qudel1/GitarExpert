"""
GitarExpert - ekspertni sistem za akorde za gitaru.

Ceo program radi u jednom prozoru koji se moze menjati po velicini; samo se
recnik otvara u svom prozoru. Ovaj fajl povezuje izgled (screens.py, controls.py,
output_view.py, history_view.py, glossary_view.py) sa logikom toka (flow.py),
izlazom modula (results.py), recnikom (glossary.py) i bazom (database.py).

Ekrani (QStackedWidget, uvek je vidljiv samo jedan):
    dobrodoslica - pocetni ekran
    pitanja      - isti ekran se koristi za P0, sva pitanja modula i P99
    zavrsni      - rezultati svih zavrsenih modula i pitanje P101
    istorija     - lista sacuvanih sesija
    sacuvana     - zavrsni ekran jedne sacuvane sesije, samo za citanje
"""

import sys

from PyQt6.QtWidgets import QApplication, QMainWindow, QMessageBox, QStackedWidget

from database import Baza, GreskaBaze
from flow import POCETAK, ZAVRSNI, Tok
from glossary import Recnik
from glossary_view import RecnikProzor
from history_view import IstorijaEkran, SacuvanaSesijaEkran, lepo_vreme
from results import izlazi_sesije, izvedi
from screens import DobrodoslicaEkran, PitanjaEkran, ZavrsniEkran, podesi_izgled


class GlavniProzor(QMainWindow):
    def __init__(self, baza):
        super().__init__()
        self.baza = baza
        self.setWindowTitle("GitarExpert")
        self.resize(1000, 720)
        self.setMinimumSize(520, 460)

        self.tok = Tok(self.izvedi, self.sacuvaj)
        self.pojmovi = Recnik(baza.recnik())
        self.recnik = RecnikProzor(self.pojmovi, self)
        self.dobrodoslica = DobrodoslicaEkran(
            self.zapocni, self.otvori_istoriju, self.recnik.otvori)
        self.pitanja = PitanjaEkran(
            self.dalje, self.nazad, self.preskoci, self.restartuj,
            self.recnik.otvori)
        self.zavrsni = ZavrsniEkran(
            self.odgovori_na_p101, self.nazad, self.pocni_ispocetka)
        self.istorija = IstorijaEkran(
            self.otvori_sesiju, self.obrisi_sesiju, self.osvezi)
        self.sacuvana = SacuvanaSesijaEkran(
            lambda: self.ekrani.setCurrentWidget(self.istorija))

        self.ekrani = QStackedWidget()
        for ekran in (self.dobrodoslica, self.pitanja, self.zavrsni,
                      self.istorija, self.sacuvana):
            self.ekrani.addWidget(ekran)
        self.setCentralWidget(self.ekrani)

    def osvezi(self):
        """Prikazuje ekran koji odgovara trenutnom mestu u toku."""
        if self.tok.mesto == POCETAK:
            self.ekrani.setCurrentWidget(self.dobrodoslica)
        elif self.tok.mesto == ZAVRSNI:
            self.zavrsni.prikazi(self.tok.trenutno())
            self.ekrani.setCurrentWidget(self.zavrsni)
        else:
            pitanje = self.tok.trenutno()
            self.pitanja.prikazi(pitanje, self.pojmovi.fusnote(pitanje["tekst"]))
            self.ekrani.setCurrentWidget(self.pitanja)

    def izvedi(self, modul, odgovori):
        return izvedi(self.baza, modul, odgovori)

    def sacuvaj(self, zapisi, id_sesije):
        """Upisuje sesiju u bazu. Vraca (id sesije, poruka o gresci ili '')."""
        try:
            return self.baza.sacuvaj_sesiju(zapisi, id_sesije), ""
        except GreskaBaze as greska:
            return id_sesije, str(greska)

    def zapocni(self):
        self.tok.zapocni()
        self.osvezi()

    def dalje(self):
        greska = self.tok.dalje(self.pitanja.odgovor())
        if greska:
            self.pitanja.prikazi_gresku(greska)
        else:
            self.osvezi()

    def nazad(self):
        self.tok.sacuvaj_nacrt(self.pitanja.odgovor())
        self.tok.nazad()
        self.osvezi()

    def preskoci(self):
        self.tok.preskoci()
        self.osvezi()

    def odgovori_na_p101(self, odgovor):
        greska = self.tok.dalje(odgovor)
        self.zavrsni.prikazi_cuvanje(self.tok.cuvanje, greska)

    def pocni_ispocetka(self):
        """Isto sto i Restartuj sve, ali potvrda nije potrebna kada je korisnik
        vec odgovorio da li se rezultat cuva."""
        if self.tok.cuvanje or self.potvrdi_restart():
            self.tok.restartuj()
            self.osvezi()

    def restartuj(self):
        if self.potvrdi_restart():
            self.tok.restartuj()
            self.osvezi()

    # Istorija ------------------------------------------------------------
    # Otvara se samo sa pocetnog ekrana i ne menja tok pitanja.
    def otvori_istoriju(self):
        self.istorija.prikazi(self.baza.sesije())
        self.ekrani.setCurrentWidget(self.istorija)

    def otvori_sesiju(self, sesija):
        self.sacuvana.prikazi(sesija["vreme"], izlazi_sesije(self.baza, sesija))
        self.ekrani.setCurrentWidget(self.sacuvana)

    def obrisi_sesiju(self, sesija):
        if not self.potvrdi_brisanje(sesija):
            return
        try:
            self.baza.obrisi_sesiju(sesija["id"])
        except GreskaBaze as greska:
            self.istorija.prikazi_gresku(str(greska))
        else:
            red = self.istorija.sesije.index(sesija)
            self.istorija.prikazi(self.baza.sesije(), red)

    # Potvrde -------------------------------------------------------------
    def potvrdi_brisanje(self, sesija):
        return self.potvrdi(
            "Brisanje sesije",
            f"Obrisati sesiju od {lepo_vreme(sesija['vreme'])}? Brisanje je trajno.",
            "Obrisi")

    def potvrdi_restart(self):
        return self.potvrdi(
            "Restartuj sve",
            "Obrisati odgovore i rezultate svih modula i vratiti se na pocetni "
            "ekran?", "Obrisi sve")

    def potvrdi(self, naslov, pitanje, dugme):
        """Pita korisnika da li zaista zeli da obrise podatke."""
        prozor = QMessageBox(self)
        prozor.setWindowTitle(naslov)
        prozor.setIcon(QMessageBox.Icon.Question)
        prozor.setText(pitanje)
        obrisi = prozor.addButton(dugme, QMessageBox.ButtonRole.AcceptRole)
        otkazi = prozor.addButton("Otkazi", QMessageBox.ButtonRole.RejectRole)
        prozor.setDefaultButton(otkazi)
        prozor.exec()
        return prozor.clickedButton() is obrisi


def main():
    app = QApplication(sys.argv)
    podesi_izgled(app)
    try:
        baza = Baza()  # pri prvom pokretanju se fajl pravi i popunjava
    except GreskaBaze as greska:
        QMessageBox.critical(None, "GitarExpert", str(greska))
        sys.exit(1)
    prozor = GlavniProzor(baza)
    prozor.show()
    kod = app.exec()
    baza.zatvori()
    sys.exit(kod)


if __name__ == "__main__":
    main()
