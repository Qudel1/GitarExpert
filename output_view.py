"""Prikaz izlaza modula: po jedna mala kontrola za svaku vrstu bloka iz
output.py, i dijagram akorda (dokumentacija, poglavlje 8)."""

from PyQt6.QtCore import QPointF, QRectF, QSize, Qt
from PyQt6.QtGui import QColor, QFont, QPainter, QPen
from PyQt6.QtWidgets import (
    QGridLayout, QLabel, QPushButton, QSizePolicy, QVBoxLayout, QWidget,
)

BROJ_PRAGOVA = 5


def oznaka(ime, tekst):
    """Tekst koji se prelama. Prikazuje se doslovno, jer u njemu moze da bude i
    ono sto je korisnik ukucao."""
    labela = QLabel(tekst)
    labela.setObjectName(ime)
    labela.setTextFormat(Qt.TextFormat.PlainText)
    labela.setIndent(0)
    labela.setWordWrap(True)
    return labela


# --------------------------------------------------------------------------
# Dijagram akorda
# --------------------------------------------------------------------------
class DijagramAkorda(QWidget):
    """6 zica i 5 pragova, prsti sa brojem, X i O iznad vrata, linija barre
    hvata i broj pocetnog praga kada je hvat visi na vratu."""

    SIRINA, VISINA = 136, 190
    LEVO, GORE = 32, 48            # polozaj mreze u kontroli
    RAZMAK_ZICA, RAZMAK_PRAGOVA = 16, 22
    TACKA = 7.5

    def __init__(self, akord, levoruki=False):
        super().__init__()
        self.akord = akord
        self.levoruki = levoruki
        self.setFixedSize(self.SIRINA, self.VISINA)
        self.zapis = " ".join("x" if p is None else str(p) for p in akord["zice"])
        self.setAccessibleName(f"{akord['ime']}: {self.zapis}")
        pritisnuti = [prag for prag in akord["zice"] if prag]
        najvisi = max(pritisnuti, default=0)
        self.pocetni_prag = 1 if najvisi <= BROJ_PRAGOVA else min(pritisnuti)

    def x_zice(self, mesto):
        """mesto je 0 za zicu 6 (E) do 5 za zicu 1 (e). Levoruki vide ogledalo."""
        if self.levoruki:
            mesto = 5 - mesto
        return self.LEVO + mesto * self.RAZMAK_ZICA

    def mesto_prsta(self, mesto, prag):
        """Prst stoji na sredini polja izmedu dva praga."""
        return QPointF(
            self.x_zice(mesto),
            self.GORE + (prag - self.pocetni_prag + 0.5) * self.RAZMAK_PRAGOVA)

    def paintEvent(self, event):
        crtac = QPainter(self)
        crtac.setRenderHint(QPainter.RenderHint.Antialiasing)
        self._mreza(crtac)
        self._prsti(crtac)
        self._natpisi(crtac)
        crtac.end()

    def _mreza(self, crtac):
        dno = self.GORE + BROJ_PRAGOVA * self.RAZMAK_PRAGOVA
        desno = self.LEVO + 5 * self.RAZMAK_ZICA
        crtac.setPen(QPen(QColor("#8a8a8a"), 1))
        for mesto in range(6):
            x = self.LEVO + mesto * self.RAZMAK_ZICA
            crtac.drawLine(QPointF(x, self.GORE), QPointF(x, dno))
        for prag in range(BROJ_PRAGOVA + 1):
            y = self.GORE + prag * self.RAZMAK_PRAGOVA
            crtac.drawLine(QPointF(self.LEVO, y), QPointF(desno, y))
        if self.pocetni_prag == 1:  # glava vrata
            crtac.setPen(QPen(QColor("#1a1a1a"), 4))
            crtac.drawLine(QPointF(self.LEVO, self.GORE), QPointF(desno, self.GORE))

    def _prsti(self, crtac):
        zice, prsti = self.akord["zice"], self.akord["prsti"]
        crtac.setBrush(QColor("#1a1a1a"))
        if self.akord["barre"]:
            mesta = [i for i, prst in enumerate(prsti) if prst == 1]
            prvi, poslednji = (
                self.mesto_prsta(i, zice[i]) for i in (mesta[0], mesta[-1]))
            crtac.setPen(QPen(QColor("#1a1a1a"), 2 * self.TACKA,
                              cap=Qt.PenCapStyle.RoundCap))
            crtac.drawLine(prvi, poslednji)
        crtac.setFont(self._slova(8, True))
        for mesto, (prag, prst) in enumerate(zip(zice, prsti)):
            if not prag:
                continue
            centar = self.mesto_prsta(mesto, prag)
            crtac.setPen(Qt.PenStyle.NoPen)
            crtac.drawEllipse(centar, self.TACKA, self.TACKA)
            crtac.setPen(QColor("white"))
            crtac.drawText(self._oko(centar, 16), Qt.AlignmentFlag.AlignCenter,
                           str(prst))

    def _natpisi(self, crtac):
        centar = Qt.AlignmentFlag.AlignCenter
        crtac.setPen(QColor("#1a1a1a"))
        crtac.setFont(self._slova(9))
        for mesto, prag in enumerate(self.akord["zice"]):
            if not prag:
                polje = self._oko(QPointF(self.x_zice(mesto), self.GORE - 11), 16)
                crtac.drawText(polje, centar, "X" if prag is None else "O")
        if self.pocetni_prag > 1:
            polje = QRectF(0, self.GORE, self.LEVO - 10, self.RAZMAK_PRAGOVA)
            crtac.drawText(
                polje, Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter,
                str(self.pocetni_prag))
        crtac.drawText(
            QRectF(0, self.VISINA - 26, self.SIRINA, 18), centar, self.zapis)
        crtac.setFont(self._slova(11, True))
        crtac.drawText(QRectF(0, 4, self.SIRINA, 22), centar, self.akord["ime"])

    @staticmethod
    def _oko(tacka, velicina):
        return QRectF(tacka.x() - velicina / 2, tacka.y() - velicina / 2,
                      velicina, velicina)

    @staticmethod
    def _slova(velicina, debela=False):
        font = QFont("Segoe UI", velicina)
        font.setBold(debela)
        return font


class Dijagrami(QWidget):
    """Dijagrami jedan do drugog; u novi red prelaze prema sirini prozora."""

    def __init__(self, akordi, levoruki=False):
        super().__init__()
        self.dijagrami = [DijagramAkorda(akord, levoruki) for akord in akordi]
        for dijagram in self.dijagrami:
            dijagram.setParent(self)
        politika = QSizePolicy(
            QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        politika.setHeightForWidth(True)
        self.setSizePolicy(politika)

    def u_redu(self, sirina):
        return max(1, sirina // DijagramAkorda.SIRINA)

    def heightForWidth(self, sirina):
        redova = -(-len(self.dijagrami) // self.u_redu(sirina))
        return redova * DijagramAkorda.VISINA

    def sizeHint(self):
        sirina = max(self.width(), DijagramAkorda.SIRINA)
        return QSize(sirina, self.heightForWidth(sirina))

    def minimumSizeHint(self):
        return QSize(DijagramAkorda.SIRINA, DijagramAkorda.VISINA)

    def resizeEvent(self, event):
        u_redu = self.u_redu(self.width())
        for i, dijagram in enumerate(self.dijagrami):
            dijagram.move((i % u_redu) * dijagram.SIRINA,
                          (i // u_redu) * dijagram.VISINA)
        super().resizeEvent(event)


# --------------------------------------------------------------------------
# Blokovi
# --------------------------------------------------------------------------
def napravi_stavke(blok):
    return oznaka(
        "izlaz_pasus", "\n".join(f"\u2022  {red}" for red in blok["redovi"]))


def napravi_tabelu(blok):
    okvir = QWidget()
    mreza = QGridLayout(okvir)
    mreza.setContentsMargins(0, 4, 0, 4)
    mreza.setSpacing(0)
    for kolona, naslov in enumerate(blok["zaglavlje"]):
        mreza.addWidget(oznaka("celija_zaglavlja", naslov), 0, kolona)
    for red, vrednosti in enumerate(blok["redovi"], start=1):
        for kolona, vrednost in enumerate(vrednosti):
            mreza.addWidget(oznaka("celija", vrednost), red, kolona)
    return okvir


def napravi_tabulaturu(blok):
    labela = oznaka("izlaz_tab", blok["tekst"])
    labela.setWordWrap(False)
    labela.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
    return labela


class Kako(QWidget):
    """Dugme 'Kako je dobijeno?' koje otvara trag zakljucivanja (HOW)."""

    def __init__(self, blok):
        super().__init__()
        self.dugme = QPushButton("Kako je dobijeno?")
        self.dugme.setObjectName("link")
        self.dugme.setCursor(Qt.CursorShape.PointingHandCursor)
        self.dugme.clicked.connect(self.otvori)
        self.tekst = oznaka("izlaz_kako", "\n".join(blok["redovi"]))
        self.tekst.hide()
        kolona = QVBoxLayout(self)
        kolona.setContentsMargins(0, 8, 0, 0)
        kolona.addWidget(self.dugme, 0, Qt.AlignmentFlag.AlignLeft)
        kolona.addWidget(self.tekst)

    def otvori(self):
        self.tekst.setVisible(self.tekst.isHidden())


PRIKAZ = {
    "podnaslov": lambda blok: oznaka("izlaz_podnaslov", blok["tekst"]),
    "pasus": lambda blok: oznaka("izlaz_pasus", blok["tekst"]),
    "napomena": lambda blok: oznaka("izlaz_napomena", blok["tekst"]),
    "stavke": napravi_stavke,
    "tabela": napravi_tabelu,
    "tabulatura": napravi_tabulaturu,
    "dijagrami": lambda blok: Dijagrami(blok["akordi"], blok["levoruki"]),
    "kako": Kako,
}


class SadrzajIzlaza(QWidget):
    def __init__(self, blokovi):
        super().__init__()
        self.setObjectName("ekran")
        self.kontrole = [PRIKAZ[blok["vrsta"]](blok) for blok in blokovi]
        kolona = QVBoxLayout(self)
        kolona.setContentsMargins(0, 0, 8, 0)
        kolona.setSpacing(8)
        for kontrola in self.kontrole:
            kolona.addWidget(kontrola)
        kolona.addStretch(1)


class Sekcija(QWidget):
    """Rezultat jednog modula: naziv modula, naslov izlaza i blokovi."""

    def __init__(self, modul, izlaz):
        super().__init__()
        self.setObjectName("ekran")
        self.modul = oznaka("izlaz_modul", modul)
        self.naslov = oznaka("izlaz_naslov", izlaz["naslov"])
        self.sadrzaj = SadrzajIzlaza(izlaz["blokovi"])
        kolona = QVBoxLayout(self)
        kolona.setContentsMargins(0, 0, 0, 24)
        kolona.setSpacing(8)
        kolona.addWidget(self.modul)
        kolona.addWidget(self.naslov)
        kolona.addWidget(self.sadrzaj)


class SviRezultati(QWidget):
    """Sekcije svih zavrsenih modula, jedna ispod druge."""

    def __init__(self, izlazi):
        super().__init__()
        self.setObjectName("ekran")
        self.sekcije = [Sekcija(modul, izlaz) for modul, izlaz in izlazi]
        kolona = QVBoxLayout(self)
        kolona.setContentsMargins(0, 0, 0, 0)
        kolona.setSpacing(0)
        for sekcija in self.sekcije:
            kolona.addWidget(sekcija)
        kolona.addStretch(1)
