"""
Kontrole za unos odgovora, po jedna klasa za svaki tip pitanja.

Svaka kontrola u konstruktoru dobija pripremljeno pitanje (Tok.trenutno),
prikazuje pitanje["odgovor"], a metoda odgovor() vraca trenutni unos u obliku
opisanom u validation.py. Signal poruka javlja gresku jos tokom unosa.
"""

from functools import partial

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtWidgets import (
    QAbstractItemView, QButtonGroup, QCheckBox, QComboBox, QCompleter,
    QGridLayout, QHBoxLayout, QLabel, QLineEdit, QListWidget, QRadioButton,
    QSlider, QVBoxLayout, QWidget,
)

from music import razdvoji_akorde


class Lista(QComboBox):
    """Padajuca lista kojoj tockic misa ne menja vrednost dok se ekran
    pomera gore-dole."""

    def __init__(self, opcije, izabrano):
        super().__init__()
        self.setPlaceholderText("Izaberite...")
        self.addItems(opcije)
        self.setCurrentIndex(-1 if izabrano is None else opcije.index(izabrano))

    def wheelEvent(self, event):
        event.ignore()

    def vrednost(self):
        return self.currentText() if self.currentIndex() >= 0 else None


class Klizac(QSlider):
    def __init__(self, najmanje, najvise, vrednost):
        super().__init__(Qt.Orientation.Horizontal)
        self.setRange(najmanje, najvise)
        self.setValue(vrednost)
        self.setTickPosition(QSlider.TickPosition.TicksBelow)
        self.setTickInterval(max(1, (najvise - najmanje) // 12))

    def wheelEvent(self, event):
        event.ignore()


class Unos(QWidget):
    """Zajednicka osnova za sve kontrole."""

    poruka = pyqtSignal(str)

    def __init__(self):
        super().__init__()
        self.setObjectName("unos")

    def odgovor(self):
        raise NotImplementedError


class RadioUnos(Unos):
    def __init__(self, pitanje):
        super().__init__()
        self.opcije = pitanje["opcije"]
        self.grupa = QButtonGroup(self)
        onemogucene = pitanje.get("onemogucene", {})
        kolona = QVBoxLayout(self)
        for i, opcija in enumerate(self.opcije):
            razlog = onemogucene.get(opcija)
            dugme = QRadioButton(f"{opcija} ({razlog})" if razlog else opcija)
            dugme.setEnabled(not razlog)
            dugme.setChecked(opcija == pitanje["odgovor"])
            self.grupa.addButton(dugme, i)
            kolona.addWidget(dugme)
        kolona.addStretch(1)

    def odgovor(self):
        izabrano = self.grupa.checkedId()  # -1 kada nista nije izabrano
        return self.opcije[izabrano] if izabrano >= 0 else None


class CheckboxUnos(Unos):
    """Polja za potvrdu; duge liste (akordi, tonovi) idu u vise kolona."""

    NAJVISE_U_JEDNOJ_KOLONI = 8
    BROJ_KOLONA = 4

    def __init__(self, pitanje):
        super().__init__()
        self.najvise = pitanje.get("max_izbora")
        self.iskljucive = pitanje.get("iskljucive", [])
        opcije = pitanje["opcije"]
        odgovor = pitanje["odgovor"]
        kolona = QVBoxLayout(self)

        self.polja = []
        mreza = QGridLayout()
        broj_kolona = (
            self.BROJ_KOLONA if len(opcije) > self.NAJVISE_U_JEDNOJ_KOLONI else 1
        )
        for i, opcija in enumerate(opcije):
            polje = QCheckBox(opcija)
            polje.setChecked(opcija in odgovor)
            polje.toggled.connect(partial(self.promena, polje))
            self.polja.append(polje)
            # Iskljuciva opcija u mrezi dobija ceo red, jer ima duzi natpis.
            sirina = broj_kolona if opcija in self.iskljucive else 1
            mreza.addWidget(polje, i // broj_kolona, i % broj_kolona, 1, sirina)
        kolona.addLayout(mreza)

        self.dopuna = None
        if pitanje.get("dopuna"):
            self.dopuna = QLineEdit()
            self.dopuna.setText(" ".join(a for a in odgovor if a not in opcije))
            kolona.addSpacing(8)
            kolona.addWidget(QLabel(pitanje["dopuna"]))
            kolona.addWidget(self.dopuna)
        kolona.addStretch(1)

    def promena(self, polje, oznaceno):
        """Ogranicava broj oznacenih polja, a iskljuciva opcija (npr. 'Nista
        od navedenog') ne moze da stoji zajedno sa ostalima."""
        self.poruka.emit("")
        if not oznaceno:
            return
        iskljucivo = polje.text() in self.iskljucive
        for drugo in self.polja:
            if drugo is not polje and (
                iskljucivo or drugo.text() in self.iskljucive
            ):
                drugo.setChecked(False)
        if self.najvise and len(self.oznacena()) > self.najvise:
            polje.setChecked(False)
            self.poruka.emit(f"Mozete oznaciti najvise {self.najvise}.")

    def oznacena(self):
        return [polje.text() for polje in self.polja if polje.isChecked()]

    def odgovor(self):
        izabrano = self.oznacena()
        if self.dopuna is not None:
            for akord in razdvoji_akorde(self.dopuna.text()):
                if akord not in izabrano:
                    izabrano.append(akord)
        return izabrano


class ComboUnos(Unos):
    def __init__(self, pitanje):
        super().__init__()
        self.lista = Lista(pitanje["opcije"], pitanje["odgovor"])
        kolona = QVBoxLayout(self)
        kolona.addWidget(self.lista)
        kolona.addStretch(1)

    def odgovor(self):
        return self.lista.vrednost()


class ComboGrupaUnos(Unos):
    """Vise padajucih lista: zice, par akorda, opseg glasa."""

    def __init__(self, pitanje):
        super().__init__()
        self.liste = []
        mreza = QGridLayout(self)
        mreza.setColumnStretch(1, 1)
        mreza.setHorizontalSpacing(16)
        for red, ((natpis, opcije), izabrano) in enumerate(
            zip(pitanje["stavke"], pitanje["odgovor"])
        ):
            lista = Lista(opcije, izabrano)
            self.liste.append(lista)
            mreza.addWidget(oznaka_stavke(natpis), red, 0)
            mreza.addWidget(lista, red, 1)
        mreza.setRowStretch(len(self.liste), 1)

    def odgovor(self):
        return [lista.vrednost() for lista in self.liste]


class RangUnos(Unos):
    """Rangiranje: jedna lista cije se stavke prevlace. Redosled u listi je
    odgovor, a na vrhu je najvaznija stavka."""

    UPUTSTVO = "Prevucite stavke, najvaznija neka bude na vrhu"

    def __init__(self, pitanje):
        super().__init__()
        self.lista = QListWidget()
        self.lista.setObjectName("rang")
        self.lista.setDragDropMode(QAbstractItemView.DragDropMode.InternalMove)
        self.lista.setDefaultDropAction(Qt.DropAction.MoveAction)
        self.lista.setSelectionMode(
            QAbstractItemView.SelectionMode.SingleSelection)
        self.lista.addItems(pitanje["odgovor"])
        for red in range(self.lista.count()):
            # Stavka se pusta izmedu drugih stavki, a ne preko neke od njih
            # (inace bi je Qt pregazio).
            stavka = self.lista.item(red)
            stavka.setFlags(stavka.flags() & ~Qt.ItemFlag.ItemIsDropEnabled)
        self.lista.setCurrentRow(0)
        self.lista.setCursor(Qt.CursorShape.OpenHandCursor)

        uputstvo = oznaka_stavke(self.UPUTSTVO)
        uputstvo.setWordWrap(True)
        kolona = QVBoxLayout(self)
        kolona.addWidget(uputstvo)
        kolona.addWidget(self.lista)
        kolona.addStretch(1)

    def showEvent(self, event):
        """Visina se racuna tek kada je stil primenjen, da se vide sve stavke."""
        super().showEvent(event)
        visina = sum(
            self.lista.sizeHintForRow(red) for red in range(self.lista.count()))
        self.lista.setFixedHeight(visina + 2 * self.lista.frameWidth() + 4)

    def odgovor(self):
        return [self.lista.item(red).text() for red in range(self.lista.count())]


class SliderUnos(Unos):
    def __init__(self, pitanje):
        super().__init__()
        najmanje, najvise = pitanje["min"], pitanje["max"]
        self.jedinica = pitanje.get("jedinica", "")
        self.sa_znakom = najmanje < 0
        self.klizac = Klizac(najmanje, najvise, pitanje["odgovor"])
        self.vrednost = QLabel()
        self.vrednost.setObjectName("vrednost")
        self.vrednost.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.klizac.valueChanged.connect(self.osvezi)
        self.osvezi(self.klizac.value())

        granice = QHBoxLayout()
        granice.addWidget(QLabel(self.zapis(najmanje)))
        granice.addStretch(1)
        granice.addWidget(QLabel(self.zapis(najvise)))

        kolona = QVBoxLayout(self)
        kolona.addWidget(self.vrednost)
        kolona.addWidget(self.klizac)
        kolona.addLayout(granice)
        kolona.addStretch(1)

    def zapis(self, vrednost):
        return f"{vrednost:+d}" if self.sa_znakom and vrednost else str(vrednost)

    def osvezi(self, vrednost):
        self.vrednost.setText(f"{self.zapis(vrednost)} {self.jedinica}".strip())

    def odgovor(self):
        return self.klizac.value()


class SliderGrupaUnos(Unos):
    """Po jedan klizac za svaku stavku (npr. ocena za svaki akord)."""

    def __init__(self, pitanje):
        super().__init__()
        self.klizaci = {}
        mreza = QGridLayout(self)
        mreza.setColumnStretch(1, 1)
        mreza.setHorizontalSpacing(16)
        for red, (ime, ocena) in enumerate(pitanje["odgovor"].items()):
            klizac = Klizac(pitanje["min"], pitanje["max"], ocena)
            vrednost = oznaka_stavke(str(ocena))
            vrednost.setMinimumWidth(28)
            vrednost.setAlignment(Qt.AlignmentFlag.AlignRight)
            klizac.valueChanged.connect(vrednost.setNum)
            self.klizaci[ime] = klizac
            mreza.addWidget(oznaka_stavke(ime), red, 0)
            mreza.addWidget(klizac, red, 1)
            mreza.addWidget(vrednost, red, 2)
        mreza.setRowStretch(len(self.klizaci), 1)

    def odgovor(self):
        return {ime: klizac.value() for ime, klizac in self.klizaci.items()}


class DopunaZarezom(QCompleter):
    """Dopunjava samo poslednje ime u tekstu 'Nirvana, Green Day'."""

    def splitPath(self, tekst):
        return [tekst.split(",")[-1].strip()]

    def pathFromIndex(self, indeks):
        ranija = [ime.strip() for ime in self.widget().text().split(",")[:-1]]
        return ", ".join(ranija + [super().pathFromIndex(indeks)])


class TekstUnos(Unos):
    def __init__(self, pitanje):
        super().__init__()
        self.polje = QLineEdit()
        self.polje.setPlaceholderText(
            "Upisite ovde" if pitanje.get("obavezno")
            else "Upisite ovde (mozete ostaviti prazno)"
        )
        self.polje.setText(pitanje["odgovor"])
        if pitanje.get("predlozi"):
            vrsta = DopunaZarezom if pitanje.get("predlozi_zarezom") else QCompleter
            dopunjavac = vrsta(pitanje["predlozi"], self)
            dopunjavac.setCaseSensitivity(Qt.CaseSensitivity.CaseInsensitive)
            dopunjavac.setFilterMode(Qt.MatchFlag.MatchContains)
            self.polje.setCompleter(dopunjavac)
        kolona = QVBoxLayout(self)
        kolona.addWidget(self.polje)
        # Sta program zna o unetom tekstu; menja se dok korisnik kuca.
        self.opis = QLabel()
        self.opis.setObjectName("opis")
        self.opis.setWordWrap(True)
        self.opis.setTextFormat(Qt.TextFormat.PlainText)
        self.opisi = pitanje.get("opis")
        self.polje.textChanged.connect(self.prikazi_opis)
        self.prikazi_opis()
        kolona.addWidget(self.opis)
        kolona.addStretch(1)

    def prikazi_opis(self):
        tekst = self.opisi(self.polje.text()) if self.opisi else ""
        self.opis.setText(tekst)
        self.opis.setVisible(bool(tekst))

    def odgovor(self):
        return self.polje.text().strip()


def oznaka_stavke(tekst):
    natpis = QLabel(tekst)
    natpis.setObjectName("stavka")
    return natpis


KONTROLE = {
    "radio": RadioUnos,
    "checkbox": CheckboxUnos,
    "combo": ComboUnos,
    "combo_grupa": ComboGrupaUnos,
    "rang": RangUnos,
    "slider": SliderUnos,
    "slider_grupa": SliderGrupaUnos,
    "text": TekstUnos,
}


def napravi_unos(pitanje):
    return KONTROLE[pitanje["tip"]](pitanje)
