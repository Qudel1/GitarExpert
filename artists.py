"""
Izvodaci kao uzor: prepoznavanje imena iz P3a i P62, njihov zanr i osobine.

Podaci su u tabelama artists, genre_traits i artist_traits, a Baza pri
otvaranju njima puni imenik. Ovaj modul ne zna ni za bazu ni za izgled.
"""

import re
from typing import NamedTuple

from common import bez_kvacica
from inference import kombinuj_cf

# Zanrovi iz fajlova i njima odgovarajuci zanrovi aplikacije (common.ZANROVI).
ZANR_APLIKACIJE = {
    "rok": "Pop / rok", "pop": "Pop / rok", "folk": "Folk / country",
    "blues": "Blues", "dzez": "Dzez", "metal": "Metal / punk",
    "punk": "Metal / punk",
}
# Osobina je i naziv cinjenice u radnoj memoriji.
OSOBINE = {
    "power_akordi": "power akordi", "otvoreni_akordi": "otvoreni akordi",
    "barre_akordi": "barre akordi", "septakordi": "septakordi",
    "distorzija": "distorzija", "prebiranje": "prebiranje",
    "brz_tempo": "brz tempo", "spor_tempo": "spor tempo",
}


class Izvodac(NamedTuple):
    naziv: str
    zanr: str           # zanr aplikacije
    zanr_iz_fajla: str
    osobine: dict       # osobina -> cf
    svoje: bool         # False: osobine su preuzete od zanra

    def izvor(self, osobina):
        """'Nirvana (power akordi, izvesnost 0.90)'"""
        zanra = "" if self.svoje else f", osobina zanra {self.zanr_iz_fajla}"
        return (f"{self.naziv} ({OSOBINE[osobina]}{zanra}, "
                f"izvesnost {self.osobine[osobina]:.2f})")


def kljuc_imena(ime):
    """Ime bez razmaka, znakova i pocetnog The: 'The Beatles' i 'beatles',
    'AC/DC' i 'acdc' su isti izvodac."""
    ime = re.sub(r"^\s*the\s+", "", bez_kvacica(ime))
    return "".join(znak for znak in ime if znak.isalnum())


class Imenik:
    def __init__(self):
        self.nazivi = []
        self._po_kljucu = {}

    def napuni(self, izvodaci):
        self.nazivi = [izvodac.naziv for izvodac in izvodaci]
        self._po_kljucu = {kljuc_imena(i.naziv): i for i in izvodaci}

    def prepoznaj(self, tekst):
        """Izvodaci navedeni u tekstu, odvojeni zarezom, svaki jednom."""
        nadeni = (self._po_kljucu.get(kljuc_imena(ime)) for ime in tekst.split(","))
        return list({i.naziv: i for i in nadeni if i}.values())

    def nepoznati(self, tekst):
        imena = (ime.strip() for ime in tekst.split(","))
        return [i for i in imena if i and kljuc_imena(i) not in self._po_kljucu]

    def opisi(self, tekst):
        """Sta je o navedenim izvodacima poznato, po jedan red za svakog."""
        redovi = []
        for izvodac in self.prepoznaj(tekst):
            osobine = ", ".join(
                f"{OSOBINE[o]} ({cf:.2f})" for o, cf in izvodac.osobine.items())
            cije = "osobine" if izvodac.svoje else (
                f"osobine zanra {izvodac.zanr_iz_fajla}")
            redovi.append(
                f"{izvodac.naziv}: zanr {izvodac.zanr}; {cije}: {osobine}")
        return "\n".join(redovi)


imenik = Imenik()


def zanr(odgovori):
    """Zanr za M1: onaj iz P3, ili zanr izvodaca iz P3a ako je drugaciji. Kada
    je navedeno vise izvodaca, izabran zanr ostaje ako odgovara bar jednom."""
    izabran = odgovori.get("P3")
    zanrovi = [i.zanr for i in imenik.prepoznaj(odgovori.get("P3a", ""))]
    return izabran if not zanrovi or izabran in zanrovi else zanrovi[0]


def spoji_osobine(izvodaci):
    """{osobina: cf}; ista osobina vise izvodaca se kombinuje (poglavlje 6.3)."""
    osobine = {}
    for izvodac in izvodaci:
        for osobina, cf in izvodac.osobine.items():
            osobine[osobina] = kombinuj_cf(osobine.get(osobina, 0.0), cf)
    return osobine
