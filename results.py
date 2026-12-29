"""Izlaz modula: za svaki modul poziva njegov fajl results_m*.py."""

import results_m1
import results_m2
import results_m3
import results_m4
import results_m5
import results_m6
from questions import MODULI

IZVODACI = {
    "M1": results_m1.izvedi, "M2": results_m2.izvedi, "M3": results_m3.izvedi,
    "M4": results_m4.izvedi, "M5": results_m5.izvedi, "M6": results_m6.izvedi,
}


def izvedi(baza, modul, odgovori):
    """odgovori su svi odgovori koji trenutno vaze, iz svih zavrsenih modula."""
    return IZVODACI[modul](baza, odgovori)


def izlazi_sesije(baza, sesija):
    """[(naziv modula, izlaz)] za sacuvanu sesiju, kao na zavrsnom ekranu.

    Prikaz se cuva zajedno sa sesijom. Sesije sacuvane pre nego sto je uvedena
    istorija imaju samo odgovore, pa se njihov prikaz racuna iz tih odgovora."""
    svi_odgovori = {
        kljuc: odgovor for odgovori in sesija["cinjenice"].values()
        for kljuc, odgovor in odgovori.items()}
    izlazi = []
    for modul in sesija["moduli"]:
        rezultat = sesija["rezultat"][modul]
        if "blokovi" not in rezultat:
            rezultat = izvedi(baza, modul, svi_odgovori)
        izlazi.append((MODULI[modul]["naziv"], rezultat))
    return izlazi
