"""Izgled aplikacije: stil, pocetni ekran, ekran za pitanja i ekran sa izlazom."""

import os

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont, QPixmap
from PyQt6.QtWidgets import (
    QFrame, QHBoxLayout, QLabel, QProgressBar, QPushButton, QScrollArea,
    QSizePolicy, QVBoxLayout, QWidget,
)

from controls import napravi_unos
from output_view import SadrzajIzlaza

FOLDER = os.path.dirname(os.path.abspath(__file__))
LOGO = os.path.join(FOLDER, "assets", "logo.jpg")

STIL = """
QMainWindow, QMessageBox, QWidget#ekran, QWidget#unos, QScrollArea {
    background: white; }
QLabel { color: #1a1a1a; }
QLabel#naslov { font-size: 40px; font-weight: bold; }
QLabel#podnaslov { font-size: 16px; color: #555; }
QLabel#modul { font-size: 13px; color: #555; }
QLabel#poruka { font-size: 18px; font-weight: bold; color: #1b7a3d; }
QLabel#pitanje { font-size: 24px; font-weight: bold; }
QLabel#zasto { font-size: 13px; color: #444; background: #f1f1f1;
               border-radius: 6px; padding: 8px; }
QLabel#greska { font-size: 13px; color: #b00020; }
QLabel#podnozje { font-size: 12px; color: #666; }
QLabel#vrednost { font-size: 22px; font-weight: bold; }
QLabel#stavka { font-size: 16px; }
QPushButton { font-size: 15px; padding: 9px 22px; border: 1px solid #1a1a1a;
              border-radius: 6px; background: white; color: #1a1a1a; }
QPushButton:hover { background: #ececec; }
QPushButton#glavno { background: #1a1a1a; color: white; font-size: 18px;
                     padding: 12px 40px; }
QPushButton#glavno:hover { background: #3a3a3a; }
QPushButton#malo { font-size: 13px; padding: 5px 12px; border-color: #999; }
QPushButton#link { border: none; color: #1558b0; padding: 2px 0;
                   font-size: 13px; text-align: left; }
QRadioButton, QCheckBox { font-size: 17px; padding: 5px 0; color: #1a1a1a; }
QComboBox, QLineEdit { font-size: 16px; padding: 6px; }
QListWidget#rang { font-size: 16px; border: 1px solid #999;
                   border-radius: 6px; background: white; }
QListWidget#rang::item { padding: 10px 12px; color: #1a1a1a;
                         border-bottom: 1px solid #e2e2e2; }
QListWidget#rang::item:hover { background: #ececec; }
QListWidget#rang::item:selected { background: #1a1a1a; color: white; }
QLabel#izlaz_naslov { font-size: 24px; font-weight: bold; }
QLabel#izlaz_podnaslov { font-size: 18px; font-weight: bold;
                         padding-top: 12px; }
QLabel#izlaz_pasus { font-size: 15px; }
QLabel#izlaz_napomena { font-size: 14px; background: #fff4d6;
                        border-radius: 6px; padding: 8px; }
QLabel#izlaz_kako { font-size: 13px; color: #444; background: #f1f1f1;
                    border-radius: 6px; padding: 8px; }
QLabel#izlaz_tab { font-family: Consolas, "Courier New", monospace;
                   font-size: 14px; background: #f7f7f7; padding: 10px; }
QLabel#celija_zaglavlja { font-size: 13px; font-weight: bold; color: #555;
                          padding: 4px 8px; }
QLabel#celija { font-size: 15px; padding: 4px 8px;
                border-top: 1px solid #ddd; }
QProgressBar { border: 1px solid #999; border-radius: 4px; height: 10px;
               text-align: center; }
QProgressBar::chunk { background: #1a1a1a; }
"""


def podesi_izgled(app):
    """Stil cele aplikacije. Pozadina je uvek bela, pa se koristi svetla sema
    boja i kada je Windows u tamnom rezimu (inace bi tekst u listama bio beo)."""
    app.styleHints().setColorScheme(Qt.ColorScheme.Light)
    app.setStyleSheet(STIL)
    app.setFont(QFont("Segoe UI", 10))


class LogoLabel(QLabel):
    """Slika koja se pri promeni velicine prozora skalira i cuva razmeru."""

    def __init__(self, putanja, max_sirina=520):
        super().__init__()
        self.original = QPixmap(putanja)
        self.max_sirina = max_sirina
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        # Ignored znaci: labela uzima onoliko mesta koliko joj layout da,
        # a slika se prilagodava u resizeEvent.
        self.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Ignored)
        self.setMinimumHeight(40)

    def resizeEvent(self, event):
        sirina = min(self.width(), self.max_sirina)
        self.setPixmap(self.original.scaled(
            sirina, self.height(),
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation,
        ))
        super().resizeEvent(event)


def centriraj(sadrzaj, max_sirina=860):
    """Stavlja sadrzaj u kolonu sa najvecom sirinom, centriranu u prozoru.
    Na sirokom ekranu sadrzaj ne bude razvucen, na uskom se skuplja."""
    sadrzaj.setMaximumWidth(max_sirina)
    red = QHBoxLayout()
    red.addStretch(1)
    red.addWidget(sadrzaj, 100)
    red.addStretch(1)
    return red


def natpis(ime, tekst="", prelom=False):
    labela = QLabel(tekst)
    labela.setObjectName(ime)
    labela.setWordWrap(prelom)
    return labela


class Ekran(QWidget):
    """Osnova za ekrane: jedna centrirana kolona sa istim marginama."""

    def __init__(self, kolona):
        super().__init__()
        self.setObjectName("ekran")
        okvir = QWidget()
        okvir.setLayout(kolona)
        okvir.setObjectName("ekran")
        glavni = QVBoxLayout(self)
        glavni.setContentsMargins(30, 24, 30, 24)
        glavni.addLayout(centriraj(okvir))


class DobrodoslicaEkran(Ekran):
    def __init__(self, na_start):
        kolona = QVBoxLayout()
        super().__init__(kolona)

        naslov = natpis("naslov", "GitarExpert")
        naslov.setAlignment(Qt.AlignmentFlag.AlignCenter)
        podnaslov = natpis(
            "podnaslov",
            "Ekspertni sistem za izbor, identifikaciju i ucenje akorda za gitaru",
            prelom=True,
        )
        podnaslov.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.dugme = QPushButton("Zapocni")
        self.dugme.setObjectName("glavno")
        self.dugme.setCursor(Qt.CursorShape.PointingHandCursor)
        self.dugme.clicked.connect(na_start)

        podnozje = natpis(
            "podnozje",
            "Predmet: Ekspertni sistemi  \u00b7  Student: Lazar Stojkovic, 086/2024\n"
            "Predmetni nastavnik: dr Ivan Petrovic  \u00b7  "
            "Asistent: Predrag Damjanovic",
        )
        podnozje.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.obavestenje = natpis("poruka")
        self.obavestenje.setAlignment(Qt.AlignmentFlag.AlignCenter)

        kolona.addWidget(self.obavestenje)
        kolona.addWidget(LogoLabel(LOGO), 3)
        kolona.addStretch(1)
        kolona.addWidget(naslov)
        kolona.addWidget(podnaslov)
        kolona.addStretch(1)
        kolona.addWidget(self.dugme, 0, Qt.AlignmentFlag.AlignCenter)
        kolona.addStretch(2)
        kolona.addWidget(podnozje)
        self.prikazi("")

    def prikazi(self, obavestenje):
        self.obavestenje.setText(obavestenje)
        self.obavestenje.setVisible(bool(obavestenje))


class PitanjaEkran(Ekran):
    """Jedan ekran koji prikazuje bilo koje pitanje koje mu preda Tok."""

    def __init__(self, na_dalje, na_nazad, na_preskoci, na_restart):
        kolona = QVBoxLayout()
        super().__init__(kolona)
        self.unos = None  # trenutna kontrola za odgovor

        self.modul = natpis("modul")
        self.restart = QPushButton("Restartuj sve")
        self.restart.setObjectName("malo")
        self.restart.clicked.connect(na_restart)
        zaglavlje = QHBoxLayout()
        zaglavlje.addWidget(self.modul, 1)
        zaglavlje.addWidget(self.restart)

        self.napredak = QProgressBar()
        self.napredak.setMaximum(100)
        self.napredak.setTextVisible(False)
        self.napredak.setFixedHeight(10)

        self.poruka = natpis("poruka")
        self.tekst = natpis("pitanje", prelom=True)

        self.zasto_dugme = QPushButton("Zasto pitamo?")
        self.zasto_dugme.setObjectName("link")
        self.zasto_dugme.setCursor(Qt.CursorShape.PointingHandCursor)
        self.zasto_dugme.clicked.connect(self.prikazi_zasto)
        self.zasto = natpis("zasto", prelom=True)

        # Odgovori su u oblasti koja dobija klizac kada nema dovoljno mesta
        # (npr. lista akorda u malom prozoru).
        self.oblast = QScrollArea()
        self.oblast.setWidgetResizable(True)
        self.oblast.setFrameShape(QFrame.Shape.NoFrame)

        self.greska = natpis("greska", prelom=True)

        self.nazad = QPushButton("Nazad")
        self.nazad.clicked.connect(na_nazad)
        self.preskoci = QPushButton("Preskoci")
        self.preskoci.clicked.connect(na_preskoci)
        self.dalje = QPushButton("Dalje")
        self.dalje.setObjectName("glavno")
        self.dalje.clicked.connect(na_dalje)
        dugmad = QHBoxLayout()
        dugmad.addWidget(self.nazad)
        dugmad.addStretch(1)
        dugmad.addWidget(self.preskoci)
        dugmad.addWidget(self.dalje)

        kolona.addLayout(zaglavlje)
        kolona.addWidget(self.napredak)
        kolona.addSpacing(16)
        kolona.addWidget(self.poruka)
        kolona.addWidget(self.tekst)
        kolona.addWidget(self.zasto_dugme, 0, Qt.AlignmentFlag.AlignLeft)
        kolona.addWidget(self.zasto)
        kolona.addSpacing(6)
        kolona.addWidget(self.oblast, 1)
        kolona.addWidget(self.greska)
        kolona.addLayout(dugmad)

    def prikazi_zasto(self):
        self.zasto.setVisible(self.zasto.isHidden())

    def prikazi_gresku(self, tekst):
        self.greska.setText(tekst)

    def prikazi(self, pitanje):
        self.modul.setText(f"{pitanje['naslov']}   \u00b7   {pitanje['id']}")
        self.napredak.setValue(pitanje["procenat"])
        self.poruka.setText(pitanje["poruka"])
        self.poruka.setVisible(bool(pitanje["poruka"]))
        self.tekst.setText(pitanje["tekst"])
        self.zasto.setText(pitanje["zasto"])
        self.zasto.hide()
        self.prikazi_gresku("")
        self.preskoci.setVisible(pitanje["moze_preskok"])
        self.unos = napravi_unos(pitanje)
        self.unos.poruka.connect(self.prikazi_gresku)
        self.oblast.setWidget(self.unos)  # stara kontrola se pri tom brise

    def odgovor(self):
        return self.unos.odgovor()


class IzlazEkran(Ekran):
    """Rezultat zavrsenog modula. Dugme Dalje vodi na P99."""

    def __init__(self, na_dalje, na_nazad, na_restart):
        kolona = QVBoxLayout()
        super().__init__(kolona)

        self.modul = natpis("modul")
        self.restart = QPushButton("Restartuj sve")
        self.restart.setObjectName("malo")
        self.restart.clicked.connect(na_restart)
        zaglavlje = QHBoxLayout()
        zaglavlje.addWidget(self.modul, 1)
        zaglavlje.addWidget(self.restart)

        self.naslov = natpis("izlaz_naslov", prelom=True)
        self.naslov.setTextFormat(Qt.TextFormat.PlainText)
        self.oblast = QScrollArea()
        self.oblast.setWidgetResizable(True)
        self.oblast.setFrameShape(QFrame.Shape.NoFrame)

        self.nazad = QPushButton("Nazad")
        self.nazad.clicked.connect(na_nazad)
        self.dalje = QPushButton("Dalje")
        self.dalje.setObjectName("glavno")
        self.dalje.clicked.connect(na_dalje)
        dugmad = QHBoxLayout()
        dugmad.addWidget(self.nazad)
        dugmad.addStretch(1)
        dugmad.addWidget(self.dalje)

        kolona.addLayout(zaglavlje)
        kolona.addSpacing(8)
        kolona.addWidget(self.naslov)
        kolona.addWidget(self.oblast, 1)
        kolona.addSpacing(6)
        kolona.addLayout(dugmad)

    def prikazi(self, stanje):
        self.modul.setText(f"{stanje['naslov']}   \u00b7   rezultat")
        self.naslov.setText(stanje["izlaz"]["naslov"])
        self.sadrzaj = SadrzajIzlaza(stanje["izlaz"]["blokovi"])
        self.oblast.setWidget(self.sadrzaj)  # stari sadrzaj se pri tom brise
        self.oblast.verticalScrollBar().setValue(0)
