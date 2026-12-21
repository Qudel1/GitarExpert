"""
GitarExpert - ekspertni sistem za akorde za gitaru (demo: pocetni ekrani).

Ceo program radi u jednom prozoru. Prozor se moze menjati po velicini,
a elementi se rasporeduju pomocu layout-a (QVBoxLayout, QHBoxLayout), pa
ostaju lepo poravnati pri svakoj velicini.

Ekrani (QStackedWidget, uvek je vidljiv samo jedan):
    0 - dobrodoslica
    1 - pitanja (isti ekran se koristi za sva pitanja)
    2 - pregled odgovora
"""

import os
import sys

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont, QPixmap
from PyQt6.QtWidgets import (
    QApplication, QButtonGroup, QCheckBox, QComboBox, QHBoxLayout, QLabel,
    QLineEdit, QMainWindow, QMessageBox, QProgressBar, QPushButton,
    QRadioButton, QSizePolicy, QSlider, QStackedWidget, QVBoxLayout, QWidget,
)

from questions import KRAJ, PITANJA

FOLDER = os.path.dirname(os.path.abspath(__file__))
LOGO = os.path.join(FOLDER, "assets", "logo.jpg")

STIL = """
QMainWindow, QWidget#ekran { background: white; }
QLabel { color: #1a1a1a; }
QLabel#naslov { font-size: 40px; font-weight: bold; }
QLabel#podnaslov { font-size: 16px; color: #555; }
QLabel#modul { font-size: 13px; color: #555; }
QLabel#pitanje { font-size: 24px; font-weight: bold; }
QLabel#zasto { font-size: 13px; color: #444; background: #f1f1f1;
               border-radius: 6px; padding: 8px; }
QLabel#greska { font-size: 13px; color: #b00020; }
QLabel#podnozje { font-size: 12px; color: #666; }
QPushButton { font-size: 15px; padding: 9px 22px; border: 1px solid #1a1a1a;
              border-radius: 6px; background: white; color: #1a1a1a; }
QPushButton:hover { background: #ececec; }
QPushButton#glavno { background: #1a1a1a; color: white; font-size: 18px;
                     padding: 12px 40px; }
QPushButton#glavno:hover { background: #3a3a3a; }
QPushButton#link { border: none; color: #1558b0; padding: 2px 0;
                   font-size: 13px; text-align: left; }
QRadioButton, QCheckBox { font-size: 17px; padding: 5px 0; color: #1a1a1a; }
QComboBox, QLineEdit { font-size: 16px; padding: 6px; }
QProgressBar { border: 1px solid #999; border-radius: 4px; height: 10px;
               text-align: center; }
QProgressBar::chunk { background: #1a1a1a; }
"""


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


# --------------------------------------------------------------------------
# Ekran 0: dobrodoslica
# --------------------------------------------------------------------------
class DobrodoslicaEkran(QWidget):
    def __init__(self, na_start):
        super().__init__()
        self.setObjectName("ekran")

        naslov = QLabel("GitarExpert")
        naslov.setObjectName("naslov")
        naslov.setAlignment(Qt.AlignmentFlag.AlignCenter)

        podnaslov = QLabel(
            "Ekspertni sistem za izbor, identifikaciju i ucenje akorda za gitaru"
        )
        podnaslov.setObjectName("podnaslov")
        podnaslov.setAlignment(Qt.AlignmentFlag.AlignCenter)
        podnaslov.setWordWrap(True)

        dugme = QPushButton("Zapocni")
        dugme.setObjectName("glavno")
        dugme.setCursor(Qt.CursorShape.PointingHandCursor)
        dugme.clicked.connect(na_start)

        podnozje = QLabel(
            "Predmet: Ekspertni sistemi  ·  Student: Lazar Stojkovic, 086/2024\n"
            "Predmetni nastavnik: dr Ivan Petrovic  ·  Asistent: Predrag Damjanovic"
        )
        podnozje.setObjectName("podnozje")
        podnozje.setAlignment(Qt.AlignmentFlag.AlignCenter)

        kolona = QVBoxLayout()
        kolona.addWidget(LogoLabel(LOGO), 3)
        kolona.addStretch(1)
        kolona.addWidget(naslov)
        kolona.addWidget(podnaslov)
        kolona.addStretch(1)
        kolona.addWidget(dugme, 0, Qt.AlignmentFlag.AlignCenter)
        kolona.addStretch(2)
        kolona.addWidget(podnozje)

        okvir = QWidget()
        okvir.setLayout(kolona)
        okvir.setObjectName("ekran")

        glavni = QVBoxLayout(self)
        glavni.setContentsMargins(30, 24, 30, 24)
        glavni.addLayout(centriraj(okvir))


# --------------------------------------------------------------------------
# Ekran 1: pitanja
# --------------------------------------------------------------------------
class PitanjaEkran(QWidget):
    """Jedan ekran koji prikazuje bilo koje pitanje iz questions.py."""

    def __init__(self, na_dalje, na_nazad):
        super().__init__()
        self.setObjectName("ekran")
        self.pitanje = None
        self.unos = None  # trenutni widget za unos odgovora

        self.modul = QLabel()
        self.modul.setObjectName("modul")

        self.napredak = QProgressBar()
        self.napredak.setMaximum(100)
        self.napredak.setTextVisible(False)
        self.napredak.setFixedHeight(10)

        self.tekst = QLabel()
        self.tekst.setObjectName("pitanje")
        self.tekst.setWordWrap(True)

        self.zasto_dugme = QPushButton("Zasto pitamo?")
        self.zasto_dugme.setObjectName("link")
        self.zasto_dugme.setCursor(Qt.CursorShape.PointingHandCursor)
        self.zasto_dugme.clicked.connect(self.prikazi_zasto)
        self.zasto = QLabel()
        self.zasto.setObjectName("zasto")
        self.zasto.setWordWrap(True)
        self.zasto.hide()

        # Prostor za unos odgovora; menja se u zavisnosti od tipa pitanja.
        self.prostor = QVBoxLayout()

        self.greska = QLabel()
        self.greska.setObjectName("greska")

        self.nazad = QPushButton("Nazad")
        self.nazad.clicked.connect(na_nazad)
        self.dalje = QPushButton("Dalje")
        self.dalje.setObjectName("glavno")
        self.dalje.clicked.connect(na_dalje)

        dugmad = QHBoxLayout()
        dugmad.addWidget(self.nazad)
        dugmad.addStretch(1)
        dugmad.addWidget(self.dalje)

        kolona = QVBoxLayout()
        kolona.addWidget(self.modul)
        kolona.addWidget(self.napredak)
        kolona.addSpacing(24)
        kolona.addWidget(self.tekst)
        kolona.addWidget(self.zasto_dugme, 0, Qt.AlignmentFlag.AlignLeft)
        kolona.addWidget(self.zasto)
        kolona.addSpacing(10)
        kolona.addLayout(self.prostor)
        kolona.addWidget(self.greska)
        kolona.addStretch(1)
        kolona.addLayout(dugmad)

        okvir = QWidget()
        okvir.setLayout(kolona)
        okvir.setObjectName("ekran")

        glavni = QVBoxLayout(self)
        glavni.setContentsMargins(30, 24, 30, 24)
        glavni.addLayout(centriraj(okvir))

    def prikazi_zasto(self):
        self.zasto.setVisible(not self.zasto.isVisible())

    def prikazi(self, pid, odgovor, procenat, ima_nazad):
        """Prikazuje pitanje pid; odgovor je ranije dat odgovor (ili None)."""
        p = PITANJA[pid]
        self.pitanje = p
        self.modul.setText(f"{p['modul']}   ·   {pid}")
        self.napredak.setValue(procenat)
        self.tekst.setText(p["tekst"])
        self.zasto.setText(p["zasto"])
        self.zasto.hide()
        self.greska.setText("")
        self.nazad.setVisible(ima_nazad)
        self.napravi_unos(p, odgovor)

    def obrisi_layout(self, layout):
        """Uklanja sve iz layout-a, ukljucujuci ugnjezdene layout-e.
        Widget se odmah sklanja sa ekrana (setParent(None)), a ne tek kasnije."""
        while layout.count():
            stavka = layout.takeAt(0)
            widget = stavka.widget()
            if widget is not None:
                widget.hide()
                widget.setParent(None)
                widget.deleteLater()
            elif stavka.layout() is not None:
                self.obrisi_layout(stavka.layout())

    def napravi_unos(self, p, odgovor):
        self.obrisi_layout(self.prostor)

        tip = p["tip"]
        if tip == "radio":
            self.unos = QButtonGroup(self)
            for opcija in p["opcije"]:
                dugme = QRadioButton(opcija)
                dugme.setChecked(opcija == odgovor)
                self.unos.addButton(dugme)
                self.prostor.addWidget(dugme)

        elif tip == "checkbox":
            self.unos = []
            for opcija in p["opcije"]:
                polje = QCheckBox(opcija)
                polje.setChecked(bool(odgovor) and opcija in odgovor)
                polje.toggled.connect(self.proveri_izbor)
                self.unos.append(polje)
                self.prostor.addWidget(polje)

        elif tip == "slider":
            self.unos = QSlider(Qt.Orientation.Horizontal)
            self.unos.setRange(p["min"], p["max"])
            self.unos.setValue(odgovor if odgovor is not None else (p["min"] + p["max"]) // 2)
            self.unos.setTickPosition(QSlider.TickPosition.TicksBelow)
            self.unos.setTickInterval(1)
            self.vrednost = QLabel()
            self.vrednost.setStyleSheet("font-size: 22px; font-weight: bold;")
            self.vrednost.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self.unos.valueChanged.connect(lambda v: self.vrednost.setText(str(v)))
            self.vrednost.setText(str(self.unos.value()))
            granice = QHBoxLayout()
            granice.addWidget(QLabel(str(p["min"])))
            granice.addStretch(1)
            granice.addWidget(QLabel(str(p["max"])))
            self.prostor.addWidget(self.vrednost)
            self.prostor.addWidget(self.unos)
            self.prostor.addLayout(granice)

        elif tip == "combo":
            self.unos = QComboBox()
            self.unos.addItems(p["opcije"])
            if odgovor in p["opcije"]:
                self.unos.setCurrentText(odgovor)
            self.prostor.addWidget(self.unos)

        elif tip == "text":
            self.unos = QLineEdit()
            self.unos.setPlaceholderText("Upisite ovde (mozete ostaviti prazno)")
            self.unos.setText(odgovor or "")
            self.prostor.addWidget(self.unos)

    def proveri_izbor(self):
        """Ogranicava broj oznacenih polja (npr. najvise 2 raspolozenja),
        a 'Nista od navedenog' iskljucuje sve ostalo."""
        izabrano = [p for p in self.unos if p.isChecked()]
        ogranicenje = self.pitanje.get("max_izbora")
        posiljalac = self.sender()
        if posiljalac.isChecked() and posiljalac.text() == "Nista od navedenog":
            for p in self.unos:
                if p is not posiljalac:
                    p.blockSignals(True)
                    p.setChecked(False)
                    p.blockSignals(False)
        elif posiljalac.isChecked():
            for p in self.unos:
                if p.text() == "Nista od navedenog":
                    p.blockSignals(True)
                    p.setChecked(False)
                    p.blockSignals(False)
        if ogranicenje and len(izabrano) > ogranicenje:
            posiljalac.blockSignals(True)
            posiljalac.setChecked(False)
            posiljalac.blockSignals(False)
            self.greska.setText(f"Mozete oznaciti najvise {ogranicenje}.")
        else:
            self.greska.setText("")

    def uzmi_odgovor(self):
        """Vraca odgovor korisnika, ili None ako odgovor nije dat."""
        tip = self.pitanje["tip"]
        if tip == "radio":
            dugme = self.unos.checkedButton()
            return dugme.text() if dugme else None
        if tip == "checkbox":
            izabrano = [p.text() for p in self.unos if p.isChecked()]
            return izabrano if izabrano else None
        if tip == "slider":
            return self.unos.value()
        if tip == "combo":
            return self.unos.currentText()
        if tip == "text":
            return self.unos.text().strip()
        return None


# --------------------------------------------------------------------------
# Ekran 2: pregled odgovora
# --------------------------------------------------------------------------
class PregledEkran(QWidget):
    def __init__(self, na_nazad, na_ispocetka):
        super().__init__()
        self.setObjectName("ekran")

        naslov = QLabel("Prikupljeni odgovori")
        naslov.setObjectName("pitanje")

        self.lista = QLabel()
        self.lista.setWordWrap(True)
        self.lista.setTextFormat(Qt.TextFormat.RichText)
        self.lista.setStyleSheet("font-size: 16px;")
        self.lista.setAlignment(Qt.AlignmentFlag.AlignTop)

        napomena = QLabel(
            "U sledecoj fazi ovi odgovori postaju cinjenice u radnoj memoriji, "
            "a masina zakljucivanja iz njih izvodi preporuku progresija."
        )
        napomena.setObjectName("zasto")
        napomena.setWordWrap(True)

        nazad = QPushButton("Nazad")
        nazad.clicked.connect(na_nazad)
        ispocetka = QPushButton("Pocni ispocetka")
        ispocetka.setObjectName("glavno")
        ispocetka.clicked.connect(na_ispocetka)
        dugmad = QHBoxLayout()
        dugmad.addWidget(nazad)
        dugmad.addStretch(1)
        dugmad.addWidget(ispocetka)

        kolona = QVBoxLayout()
        kolona.addWidget(naslov)
        kolona.addSpacing(10)
        kolona.addWidget(self.lista, 1)
        kolona.addWidget(napomena)
        kolona.addSpacing(10)
        kolona.addLayout(dugmad)

        okvir = QWidget()
        okvir.setLayout(kolona)
        okvir.setObjectName("ekran")

        glavni = QVBoxLayout(self)
        glavni.setContentsMargins(30, 24, 30, 24)
        glavni.addLayout(centriraj(okvir))

    def prikazi(self, odgovori):
        redovi = []
        for pid, odgovor in odgovori.items():
            if isinstance(odgovor, list):
                odgovor = ", ".join(odgovor)
            if odgovor in ("", None):
                odgovor = "(bez odgovora)"
            redovi.append(
                f"<p><b>{pid}</b> · {PITANJA[pid]['tekst']}<br>"
                f"&nbsp;&nbsp;&nbsp;→ {odgovor}</p>"
            )
        self.lista.setText("".join(redovi))


# --------------------------------------------------------------------------
# Glavni prozor: upravlja tokom pitanja
# --------------------------------------------------------------------------
class GlavniProzor(QMainWindow):
    UKUPNO_PITANJA = 8  # okvirni broj za traku napretka

    def __init__(self):
        super().__init__()
        self.setWindowTitle("GitarExpert")
        self.resize(1000, 720)
        self.setMinimumSize(520, 460)

        self.odgovori = {}   # pid -> odgovor
        self.putanja = []    # redosled pitanja koja su postavljena (za Nazad)

        self.dobrodoslica = DobrodoslicaEkran(self.start)
        self.pitanja = PitanjaEkran(self.dalje, self.nazad)
        self.pregled = PregledEkran(self.nazad_sa_pregleda, self.start)

        self.ekrani = QStackedWidget()
        self.ekrani.addWidget(self.dobrodoslica)
        self.ekrani.addWidget(self.pitanja)
        self.ekrani.addWidget(self.pregled)
        self.setCentralWidget(self.ekrani)

    def start(self):
        """Pocinje novu sesiju od pitanja P0."""
        self.odgovori = {}
        self.putanja = []
        self.prikazi_pitanje("P0")

    def prikazi_pitanje(self, pid):
        self.putanja.append(pid)
        procenat = min(95, int(100 * (len(self.putanja) - 1) / self.UKUPNO_PITANJA))
        self.pitanja.prikazi(pid, self.odgovori.get(pid), procenat, True)
        self.ekrani.setCurrentWidget(self.pitanja)

    def dalje(self):
        pid = self.putanja[-1]
        p = PITANJA[pid]
        odgovor = self.pitanja.uzmi_odgovor()

        # Radio i checkbox moraju imati odgovor; tekst moze ostati prazan.
        if odgovor is None and p["tip"] in ("radio", "checkbox"):
            self.pitanja.greska.setText("Izaberite odgovor da biste nastavili.")
            return

        # U ovoj demo verziji radi samo prvi modul (M1).
        if pid == "P0" and not odgovor.startswith("Zelim akorde"):
            QMessageBox.information(
                self, "GitarExpert",
                "Ovaj modul jos nije u demo verziji.\n"
                "Izaberite prvu opciju (preporuka akorda i progresija).",
            )
            return

        self.odgovori[pid] = odgovor
        sledece = p["sledece"](odgovor)
        if sledece == KRAJ:
            self.pregled.prikazi(
                {k: v for k, v in self.odgovori.items() if k != "P0"}
            )
            self.ekrani.setCurrentWidget(self.pregled)
        else:
            self.prikazi_pitanje(sledece)

    def nazad(self):
        """Vraca na prethodno pitanje (ili na dobrodoslicu sa prvog)."""
        self.putanja.pop()  # trenutno pitanje; njegov odgovor ostaje sacuvan
        if not self.putanja:
            self.ekrani.setCurrentWidget(self.dobrodoslica)
            return
        prethodno = self.putanja.pop()
        self.prikazi_pitanje(prethodno)

    def nazad_sa_pregleda(self):
        """Sa pregleda se vraca na poslednje postavljeno pitanje."""
        poslednje = self.putanja.pop()
        self.prikazi_pitanje(poslednje)


def main():
    app = QApplication(sys.argv)
    app.setStyleSheet(STIL)
    app.setFont(QFont("Segoe UI", 10))
    prozor = GlavniProzor()
    prozor.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
