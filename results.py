"""Izlaz modula: za svaki modul poziva njegov fajl results_m*.py."""

import results_m1
import results_m2
import results_m3
import results_m4
import results_m5
import results_m6

IZVODACI = {
    "M1": results_m1.izvedi, "M2": results_m2.izvedi, "M3": results_m3.izvedi,
    "M4": results_m4.izvedi, "M5": results_m5.izvedi, "M6": results_m6.izvedi,
}


def izvedi(baza, modul, odgovori):
    """odgovori su svi odgovori koji trenutno vaze, iz svih zavrsenih modula."""
    return IZVODACI[modul](baza, odgovori)
