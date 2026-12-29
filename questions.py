"""
Zajednicka pitanja (P0, P99 i P101) i spisak svih modula.

Pitanja modula su u fajlovima questions_m1.py ... questions_m6.py. Svako
pitanje je recnik (dict) sa poljima:
    tip       - radio, checkbox, combo, combo_grupa, rang, slider,
                slider_grupa, text ili auto (sistem sam odgovara)
    tekst     - tekst pitanja
    zasto     - objasnjenje "Zasto pitamo?" (WHY)
    opcije    - ponudeni odgovori (radio, checkbox, combo) ili stavke koje se
                poredaju prevlacenjem (rang)
    stavke    - delovi grupe (combo_grupa, slider_grupa)
    min / max - granice klizaca, jedinica je opcioni natpis uz vrednost
    sledece   - oznaka sledeceg pitanja (ili KRAJ), ili funkcija (a, o) koja
                je racuna: a je dati odgovor, o su svi vazeci odgovori

Neobavezna polja: podrazumevano, obavezno, provera, predlozi, dopuna,
min_izbora, max_izbora, iskljucive (opcije koje iskljucuju sve ostale),
onemogucene (recnik {opcija: razlog}, takve opcije su sive),
predlozi_zarezom (predlozi se nude za svako ime posle zareza),
opis (funkcija (tekst) ciji se rezultat prikazuje ispod polja za tekst),
preskok (funkcija (o) koja vraca cilj dugmeta Preskoci ili None) i ciljevi
(moguca sledeca pitanja, kada zavise i od ranijih odgovora; upisuju se u bazu).
"""

from common import DA_NE
from questions_m1 import M1
from questions_m2 import M2
from questions_m3 import M3
from questions_m4 import M4
from questions_m5 import M5
from questions_m6 import M6

MODULI = {"M1": M1, "M2": M2, "M3": M3, "M4": M4, "M5": M5, "M6": M6}

OPCIJA_ZA_MODUL = {oznaka: modul["opcija"] for oznaka, modul in MODULI.items()}
MODUL_ZA_OPCIJU = {opcija: oznaka for oznaka, opcija in OPCIJA_ZA_MODUL.items()}

DRUGI_MODUL = "Drugi modul"
ISTI_MODUL = "Ponovi isti modul"
ZAVRSI = "Kraj, prikazi rezultate"

P0 = {
    "tip": "radio",
    "tekst": "Sta zelite da uradite?",
    "zasto": "Od ovog izbora zavisi koji modul sistema se pokrece.",
    "opcije": list(MODUL_ZA_OPCIJU),
}

P99 = {
    "tip": "radio",
    "tekst": "Zelite li jos nesto?",
    "zasto": "Mozete da predete na modul koji jos niste zavrsili ili da isti "
             "modul ponovite od pocetka. Ponavljanje brise stare odgovore i "
             "rezultat tog modula. Rezultati svih zavrsenih modula se prikazuju "
             "zajedno, na kraju.",
    "opcije": [DRUGI_MODUL, ISTI_MODUL, ZAVRSI],
}

P101 = {
    "tip": "radio",
    "tekst": "Zelite li da sacuvamo rezultat?",
    "zasto": "Odgovori i rezultati svih zavrsenih modula upisuju se u bazu na "
             "ovom racunaru, kao jedna sesija.",
    "opcije": DA_NE,
}
