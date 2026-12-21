"""
GitarExpert - ekspertni sistem za akorde za gitaru.

Ceo program radi u jednom prozoru koji se moze menjati po velicini. Ovaj fajl
samo povezuje izgled (screens.py, controls.py) sa logikom toka (flow.py).

Ekrani (QStackedWidget, uvek je vidljiv samo jedan):
    dobrodoslica - pocetni ekran
    pitanja      - isti ekran se koristi za P0, sva pitanja modula i P99
"""

import sys

from PyQt6.QtWidgets import QApplication, QMainWindow, QMessageBox, QStackedWidget

from flow import POCETAK, Tok
from screens import DobrodoslicaEkran, PitanjaEkran, podesi_izgled


class GlavniProzor(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("GitarExpert")
        self.resize(1000, 720)
        self.setMinimumSize(520, 460)

        self.tok = Tok()
        self.dobrodoslica = DobrodoslicaEkran(self.zapocni)
        self.pitanja = PitanjaEkran(
            self.dalje, self.nazad, self.preskoci, self.restartuj)

        self.ekrani = QStackedWidget()
        self.ekrani.addWidget(self.dobrodoslica)
        self.ekrani.addWidget(self.pitanja)
        self.setCentralWidget(self.ekrani)

    def osvezi(self):
        """Prikazuje ekran koji odgovara trenutnom mestu u toku."""
        if self.tok.mesto == POCETAK:
            self.ekrani.setCurrentWidget(self.dobrodoslica)
        else:
            self.pitanja.prikazi(self.tok.trenutno())
            self.ekrani.setCurrentWidget(self.pitanja)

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
    prozor = GlavniProzor()
    prozor.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
