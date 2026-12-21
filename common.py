"""Zajednicke konstante i pomocne funkcije za pitanja svih modula."""

import unicodedata

KRAJ = "KRAJ"  # oznaka da modul nema vise pitanja

DA = "Da"
NE = "Ne"
DA_NE = [DA, NE]
NE_ZNAM = "Ne znam"
NISTA = "Nista od navedenog"

ZANROVI = [
    "Pop / rok",
    "Folk / country",
    "Blues",
    "Dzez",
    "Metal / punk",
    "Klasicna / fingerstyle",
]


def bez_kvacica(tekst):
    """Vraca tekst malim slovima i bez dijakritickih znakova.
    Koristi se da bi se slobodan unos korisnika lakse poredio."""
    tekst = tekst.lower().replace("\u0111", "d")
    razlozeno = unicodedata.normalize("NFKD", tekst)
    return "".join(znak for znak in razlozeno if not unicodedata.combining(znak))


def osnovni_id(kljuc):
    """Pitanje koje se u istom prolazu ponovi dobija kljuc npr. 'P26#2'.
    Ova funkcija vraca oznaku pitanja bez rednog broja ('P26')."""
    return kljuc.split("#")[0]


def svi_odgovori(odgovori, pid):
    """Svi odgovori na pitanje pid, i kada je postavljeno vise puta."""
    return [a for kljuc, a in odgovori.items() if osnovni_id(kljuc) == pid]
