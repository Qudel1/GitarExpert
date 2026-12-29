"""
GitarExpert - ekspertni sistem za akorde za gitaru.

Ceo program radi u jednom prozoru koji se moze menjati po velicini. Ovaj fajl
samo povezuje izgled (screens.py, controls.py, output_view.py) sa logikom toka
(flow.py), izlazom modula (results.py) i bazom (database.py).

Ekrani (QStackedWidget, uvek je vidljiv samo jedan):
    dobrodoslica - pocetni ekran
    pitanja      - isti ekran se koristi za P0, sva pitanja modula, P99 i P101
    izlaz        - rezultat zavrsenog modula
"""

import sys

from PyQt6.QtWidgets import QApplication, QMainWindow, QMessageBox, QStackedWidget

from database import Baza, GreskaBaze
from flow import IZLAZ, POCETAK, Tok
from results import izvedi
from screens import DobrodoslicaEkran, IzlazEkran, PitanjaEkran, podesi_izgled


class GlavniProzor(QMainWindow):
    def __init__(self, baza):
        super().__init__()
        self.baza = baza
        self.setWindowTitle("GitarExpert")
        self.resize(1000, 720)
        self.setMinimumSize(520, 460)

        self.tok = Tok(self.izvedi, self.sacuvaj)
        self.dobrodoslica = DobrodoslicaEkran(self.zapocni)
        self.pitanja = PitanjaEkran(
            self.dalje, self.nazad, self.preskoci, self.restartuj)
        self.izlaz = IzlazEkran(self.dalje, self.nazad, self.restartuj)

        self.ekrani = QStackedWidget()
        self.ekrani.addWidget(self.dobrodoslica)
        self.ekrani.addWidget(self.pitanja)
        self.ekrani.addWidget(self.izlaz)
        self.setCentralWidget(self.ekrani)

    def osvezi(self):
        """Prikazuje ekran koji odgovara trenutnom mestu u toku."""
        if self.tok.mesto == POCETAK:
            self.dobrodoslica.prikazi(self.tok.obavestenje)
            self.ekrani.setCurrentWidget(self.dobrodoslica)
        elif self.tok.mesto == IZLAZ:
            self.izlaz.prikazi(self.tok.trenutno())
            self.ekrani.setCurrentWidget(self.izlaz)
        else:
            self.pitanja.prikazi(self.tok.trenutno())
            self.ekrani.setCurrentWidget(self.pitanja)

    def izvedi(self, modul, odgovori):
        return izvedi(self.baza, modul, odgovori)

    def sacuvaj(self, zapisi):
        """Upisuje sesiju u bazu. Vraca poruku o gresci ili ''."""
        try:
            self.baza.sacuvaj_sesiju(zapisi)
        except GreskaBaze as greska:
            return str(greska)
        return ""

    def zapocni(self):
        self.tok.zapocni()
        self.osvezi()

    def dalje(self):
        if self.tok.mesto == IZLAZ:
            greska = self.tok.dalje()
        else:
            greska = self.tok.dalje(self.pitanja.odgovor())
        if greska:
            self.pitanja.prikazi_gresku(greska)
        else:
            self.osvezi()

    def nazad(self):
        if self.tok.mesto != IZLAZ:
            self.tok.sacuvaj_nacrt(self.pitanja.odgovor())
        self.tok.nazad()
        self.osvezi()

    def preskoci(self):
        self.tok.preskoci()
        self.osvezi()

    def restartuj(self):
        if self.potvrdi_restart():
            self.tok.restartuj()
            self.osvezi()

    def potvrdi_restart(self):
        """Pita korisnika da li zaista zeli da obrise sve odgovore."""
        prozor = QMessageBox(self)
        prozor.setWindowTitle("Restartuj sve")
        prozor.setIcon(QMessageBox.Icon.Question)
        prozor.setText(
            "Obrisati sve odgovore svih modula i vratiti se na pocetni ekran?")
        obrisi = prozor.addButton("Obrisi sve", QMessageBox.ButtonRole.AcceptRole)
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
