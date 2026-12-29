"""Istorija: lista sacuvanih sesija i prikaz jedne sacuvane sesije."""

from datetime import datetime

from PyQt6.QtWidgets import QHBoxLayout, QPushButton, QVBoxLayout

from questions import MODULI
from screens import Ekran, RezultatiEkran, Tabela, natpis


def lepo_vreme(vreme):
    """'2026-12-29 15:51:42' -> '29.12.2026. 15:51'"""
    return datetime.fromisoformat(vreme).strftime("%d.%m.%Y. %H:%M")


class IstorijaEkran(Ekran):
    def __init__(self, na_otvori, na_obrisi, na_nazad):
        """na_otvori i na_obrisi dobijaju izabranu sesiju (red iz baze)."""
        kolona = QVBoxLayout()
        super().__init__(kolona)
        self.sesije = []

        self.prazno = natpis("stavka", "Nema sacuvanih sesija")
        self.tabela = Tabela(["Datum i vreme", "Zavrseni moduli"])
        self.tabela.cellDoubleClicked.connect(
            lambda red, _: na_otvori(self.sesije[red]))
        self.greska = natpis("greska", prelom=True)

        self.nazad = QPushButton("Nazad")
        self.nazad.clicked.connect(na_nazad)
        self.obrisi = QPushButton("Obrisi")
        self.obrisi.clicked.connect(lambda: na_obrisi(self.izabrana()))
        self.otvori = QPushButton("Otvori")
        self.otvori.setObjectName("glavno")
        self.otvori.clicked.connect(lambda: na_otvori(self.izabrana()))
        dugmad = QHBoxLayout()
        dugmad.addWidget(self.nazad)
        dugmad.addStretch(1)
        dugmad.addWidget(self.obrisi)
        dugmad.addWidget(self.otvori)

        kolona.addWidget(natpis("pitanje", "Istorija sesija"))
        kolona.addSpacing(6)
        kolona.addWidget(self.prazno)
        kolona.addWidget(self.tabela, 1)
        kolona.addStretch(0)
        kolona.addWidget(self.greska)
        kolona.addLayout(dugmad)

    def izabrana(self):
        return self.sesije[self.tabela.currentRow()]

    def prikazi(self, sesije, red=0):
        """red je sesija koja je na pocetku izabrana."""
        self.sesije = sesije
        self.tabela.popuni([
            (lepo_vreme(sesija["vreme"]),
             "\n".join(MODULI[modul]["naziv"] for modul in sesija["moduli"]))
            for sesija in sesije])
        if sesije:
            self.tabela.selectRow(min(red, len(sesije) - 1))
        self.prazno.setVisible(not sesije)
        self.tabela.setVisible(bool(sesije))
        self.otvori.setEnabled(bool(sesije))
        self.obrisi.setEnabled(bool(sesije))
        self.prikazi_gresku("")

    def prikazi_gresku(self, tekst):
        self.greska.setText(tekst)
        self.greska.setVisible(bool(tekst))


class SacuvanaSesijaEkran(RezultatiEkran):
    """Zavrsni ekran sacuvane sesije, samo za citanje (bez pitanja P101)."""

    def __init__(self, na_nazad):
        super().__init__()
        self.nazad = QPushButton("Nazad")
        self.nazad.clicked.connect(na_nazad)
        dugmad = QHBoxLayout()
        dugmad.addWidget(self.nazad)
        dugmad.addStretch(1)
        self.kolona.addSpacing(6)
        self.kolona.addLayout(dugmad)

    def prikazi(self, vreme, izlazi):
        self.zaglavlje.setText(f"Sacuvana sesija   \u00b7   {lepo_vreme(vreme)}")
        self.prikazi_izlaze(izlazi)
