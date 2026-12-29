"""Izgled aplikacije: stil, pocetni ekran, ekran za pitanja i zavrsni ekran."""

from PyQt6.QtCore import QRect, Qt
from PyQt6.QtGui import QFont, QIcon, QPixmap
from PyQt6.QtWidgets import (
    QAbstractItemView, QFrame, QHBoxLayout, QHeaderView, QLabel, QProgressBar,
    QPushButton, QScrollArea, QSizePolicy, QTableWidget, QTableWidgetItem,
    QVBoxLayout, QWidget,
)

from common import DA, NE
from controls import napravi_unos
from output_view import SviRezultati
from paths import putanja_do

LOGO = putanja_do("assets", "logo.jpg")
ZNAK = (0, 0, 440, 262)  # deo logotipa bez natpisa; isti je i u GitarExpert.spec

# Prazan prostor oko teksta u tabeli: razmaci iz stila i ivice celije.
RAZMAK_CELIJE = 30
RAZMAK_REDA = 16

STIL = """
QMainWindow, QDialog, QWidget#ekran, QWidget#unos, QScrollArea {
    background: white; }
QLabel { color: #1a1a1a; }
QLabel#naslov { font-size: 40px; font-weight: bold; }
QLabel#podnaslov { font-size: 16px; color: #555; }
QLabel#modul { font-size: 13px; color: #555; }
QLabel#poruka { font-size: 18px; font-weight: bold; color: #1b7a3d; }
QLabel#pitanje { font-size: 24px; font-weight: bold; }
QLabel#zasto { font-size: 13px; color: #444; background: #f1f1f1;
               border-radius: 6px; padding: 8px; }
QLabel#fusnota { font-size: 12px; color: #666; }
QLabel#opis { font-size: 14px; color: #1b7a3d; padding-top: 6px; }
QLabel#greska { font-size: 13px; color: #b00020; }
QLabel#podnozje { font-size: 12px; color: #666; }
QLabel#vrednost { font-size: 22px; font-weight: bold; }
QLabel#stavka { font-size: 16px; }
QPushButton { font-size: 15px; padding: 9px 22px; border: 1px solid #1a1a1a;
              border-radius: 6px; background: white; color: #1a1a1a; }
QPushButton:hover { background: #ececec; }
QPushButton:disabled { color: #8a8a8a; border-color: #ccc; }
QPushButton#glavno { background: #1a1a1a; color: white; font-size: 18px;
                     padding: 12px 40px; }
QPushButton#glavno:hover { background: #3a3a3a; }
QPushButton#malo { font-size: 13px; padding: 5px 8px; border-color: #999; }
QPushButton#link { border: none; color: #1558b0; padding: 2px 0;
                   font-size: 13px; text-align: left; }
QRadioButton, QCheckBox { font-size: 17px; padding: 5px 0; color: #1a1a1a; }
QRadioButton:disabled { color: #8a8a8a; }
QComboBox, QLineEdit { font-size: 16px; padding: 6px; }
QListWidget#rang { font-size: 16px; border: 1px solid #999;
                   border-radius: 6px; background: white; }
QListWidget#rang::item { padding: 10px 12px; color: #1a1a1a;
                         border-bottom: 1px solid #e2e2e2; }
QListWidget#rang::item:hover { background: #ececec; }
QListWidget#rang::item:selected { background: #1a1a1a; color: white; }
QTableWidget { font-size: 15px; border: 1px solid #999; background: white;
               color: #1a1a1a; }
QTableWidget::item { padding: 7px 10px; border-bottom: 1px solid #e2e2e2; }
QTableWidget::item:selected { background: #1a1a1a; color: white; }
QHeaderView::section { font-size: 13px; font-weight: bold; color: #555;
                       background: #f1f1f1; border: none; padding: 7px 10px; }
QLabel#sacuvano { font-size: 15px; font-weight: bold; color: #1b7a3d; }
QLabel#izlaz_modul { font-size: 14px; font-weight: bold; color: #1558b0;
                     border-top: 2px solid #1a1a1a; padding-top: 10px; }
QLabel#izlaz_naslov { font-size: 22px; font-weight: bold; }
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
    app.setWindowIcon(QIcon(QPixmap(LOGO).copy(*ZNAK)))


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


class Tabela(QTableWidget):
    """Tabela samo za citanje. Poslednja kolona uzima preostalu sirinu, a dug
    tekst se prelama. izbor znaci da korisnik moze da izabere jedan red."""

    def __init__(self, zaglavlja, izbor=True):
        super().__init__(0, len(zaglavlja))
        self.setHorizontalHeaderLabels(zaglavlja)
        self.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.setSelectionMode(
            QAbstractItemView.SelectionMode.SingleSelection if izbor
            else QAbstractItemView.SelectionMode.NoSelection)
        self.setFocusPolicy(
            Qt.FocusPolicy.StrongFocus if izbor else Qt.FocusPolicy.NoFocus)
        self.setTabKeyNavigation(False)
        self.setShowGrid(False)
        self.setVerticalScrollMode(QAbstractItemView.ScrollMode.ScrollPerPixel)
        self.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.verticalHeader().hide()
        zaglavlje = self.horizontalHeader()
        zaglavlje.setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)
        zaglavlje.setStretchLastSection(True)
        zaglavlje.setHighlightSections(False)
        zaglavlje.setSectionsClickable(False)
        zaglavlje.setDefaultAlignment(Qt.AlignmentFlag.AlignLeft)

    def popuni(self, redovi):
        self.setRowCount(len(redovi))
        for i, red in enumerate(redovi):
            for j, tekst in enumerate(red):
                self.setItem(i, j, QTableWidgetItem(tekst))
        self.podesi_visine()
        self.scrollToTop()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.podesi_visine()  # u novoj sirini se tekst drugacije prelama

    def podesi_visine(self):
        """Visina reda prema prelomljenom tekstu. Ugradeno podesavanje (resize to
        contents) ne racuna razmake iz stila, pa bi se kraj teksta sekao."""
        self.ensurePolished()
        for i in range(self.rowCount()):
            self.setRowHeight(i, RAZMAK_REDA + max(
                self.fontMetrics().boundingRect(
                    QRect(0, 0, self.columnWidth(j) - RAZMAK_CELIJE, 10000),
                    Qt.TextFlag.TextWordWrap, self.item(i, j).text()).height()
                for j in range(self.columnCount())))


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
    def __init__(self, na_start, na_istoriju, na_recnik):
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

        self.istorija = QPushButton("Istorija sesija")
        self.istorija.clicked.connect(na_istoriju)
        self.recnik = QPushButton("Recnik")
        self.recnik.clicked.connect(na_recnik)
        ostalo = QHBoxLayout()
        ostalo.addStretch(1)
        ostalo.addWidget(self.istorija)
        ostalo.addWidget(self.recnik)
        ostalo.addStretch(1)

        podnozje = natpis(
            "podnozje",
            "Predmet: Ekspertni sistemi  \u00b7  Student: Lazar Stojkovic, 086/2024\n"
            "Predmetni nastavnik: dr Ivan Petrovic  \u00b7  "
            "Asistent: Predrag Damjanovic",
        )
        podnozje.setAlignment(Qt.AlignmentFlag.AlignCenter)

        kolona.addWidget(LogoLabel(LOGO), 3)
        kolona.addStretch(1)
        kolona.addWidget(naslov)
        kolona.addWidget(podnaslov)
        kolona.addStretch(1)
        kolona.addWidget(self.dugme, 0, Qt.AlignmentFlag.AlignCenter)
        kolona.addSpacing(6)
        kolona.addLayout(ostalo)
        kolona.addStretch(2)
        kolona.addWidget(podnozje)


class PitanjaEkran(Ekran):
    """Jedan ekran koji prikazuje bilo koje pitanje koje mu preda Tok."""

    def __init__(self, na_dalje, na_nazad, na_preskoci, na_restart,
                 na_recnik):
        kolona = QVBoxLayout()
        super().__init__(kolona)
        self.unos = None  # trenutna kontrola za odgovor

        self.modul = natpis("modul")
        self.recnik = QPushButton("Recnik")
        self.recnik.setObjectName("malo")
        self.recnik.clicked.connect(na_recnik)
        self.restart = QPushButton("Restartuj sve")
        self.restart.setObjectName("malo")
        self.restart.clicked.connect(na_restart)
        zaglavlje = QHBoxLayout()
        zaglavlje.addWidget(self.modul, 1)
        zaglavlje.addWidget(self.recnik)
        zaglavlje.addWidget(self.restart)

        self.napredak = QProgressBar()
        self.napredak.setMaximum(100)
        self.napredak.setTextVisible(False)
        self.napredak.setFixedHeight(10)

        self.poruka = natpis("poruka")
        self.tekst = natpis("pitanje", prelom=True)
        self.fusnota = natpis("fusnota", prelom=True)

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
        kolona.addWidget(self.fusnota)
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

    def prikazi(self, pitanje, fusnote=""):
        """fusnote su objasnjenja pojmova iz recnika koji su u tekstu pitanja."""
        self.modul.setText(f"{pitanje['naslov']}   \u00b7   {pitanje['id']}")
        self.napredak.setValue(pitanje["procenat"])
        self.poruka.setText(pitanje["poruka"])
        self.poruka.setVisible(bool(pitanje["poruka"]))
        self.tekst.setText(pitanje["tekst"])
        self.fusnota.setText(fusnote)
        self.fusnota.setVisible(bool(fusnote))
        self.zasto.setText(pitanje["zasto"])
        self.zasto.hide()
        self.prikazi_gresku("")
        self.preskoci.setVisible(pitanje["moze_preskok"])
        self.nazad.setVisible(pitanje["moze_nazad"])
        self.unos = napravi_unos(pitanje)
        self.unos.poruka.connect(self.prikazi_gresku)
        self.oblast.setWidget(self.unos)  # stara kontrola se pri tom brise

    def odgovor(self):
        return self.unos.odgovor()


class RezultatiEkran(Ekran):
    """Osnova za zavrsni ekran i za sacuvanu sesiju: rezultati svih modula."""

    def __init__(self):
        self.kolona = QVBoxLayout()
        super().__init__(self.kolona)
        self.zaglavlje = natpis("modul")
        self.naslov = natpis("pitanje", "Rezultati")
        self.oblast = QScrollArea()
        self.oblast.setWidgetResizable(True)
        self.oblast.setFrameShape(QFrame.Shape.NoFrame)
        self.kolona.addWidget(self.zaglavlje)
        self.kolona.addWidget(self.naslov)
        self.kolona.addWidget(self.oblast, 1)

    def prikazi_izlaze(self, izlazi):
        self.rezultati = SviRezultati(izlazi)
        self.oblast.setWidget(self.rezultati)  # stari sadrzaj se pri tom brise
        self.oblast.verticalScrollBar().setValue(0)


class ZavrsniEkran(RezultatiEkran):
    """Rezultati svih zavrsenih modula, a na dnu pitanje P101."""

    def __init__(self, na_odgovor, na_nazad, na_pocetak):
        """na_odgovor dobija odgovor na P101 (Da ili Ne)."""
        super().__init__()
        self.pitanje = natpis("stavka", prelom=True)
        self.da = QPushButton(DA)
        self.da.clicked.connect(lambda: na_odgovor(DA))
        self.ne = QPushButton(NE)
        self.ne.clicked.connect(lambda: na_odgovor(NE))
        cuvanje = QHBoxLayout()
        cuvanje.addWidget(self.pitanje, 1)
        cuvanje.addWidget(self.da)
        cuvanje.addWidget(self.ne)
        self.poruka = natpis("sacuvano")
        self.greska = natpis("greska", prelom=True)

        self.nazad = QPushButton("Nazad")
        self.nazad.clicked.connect(na_nazad)
        self.pocetak = QPushButton("Pocni ispocetka")
        self.pocetak.setObjectName("glavno")
        self.pocetak.clicked.connect(na_pocetak)
        dugmad = QHBoxLayout()
        dugmad.addWidget(self.nazad)
        dugmad.addStretch(1)
        dugmad.addWidget(self.pocetak)

        self.kolona.addSpacing(6)
        self.kolona.addLayout(cuvanje)
        self.kolona.addWidget(self.poruka)
        self.kolona.addWidget(self.greska)
        self.kolona.addLayout(dugmad)

    def prikazi(self, stanje):
        self.zaglavlje.setText(f"{stanje['naslov']}   \u00b7   {stanje['id']}")
        self.pitanje.setText(stanje["tekst"])
        self.prikazi_izlaze(stanje["izlazi"])
        self.prikazi_cuvanje(stanje["odgovor"])

    def prikazi_cuvanje(self, odgovor, greska=""):
        """Menja samo deo sa pitanjem P101, da rezultati ostanu gde su bili."""
        self.da.setEnabled(odgovor != DA)
        self.ne.setEnabled(odgovor is None)
        self.poruka.setText({
            DA: "Rezultat je sacuvan.", NE: "Rezultat nije sacuvan.",
        }.get(odgovor, ""))
        self.poruka.setVisible(odgovor is not None and not greska)
        self.greska.setText(greska)
        self.greska.setVisible(bool(greska))
