"""
Tabulature (dokumentacija 6.13): ispis, citanje, obrasci sviranja i
transpozicija.

Dogadaj je recnik {zica: prag} sa svim tonovima koji se sviraju u istom
trenutku. Zice su 1 (najvisa, e) do 6 (najdublja, E). Takt je lista dogadaja.
"""

import re

from fingering import generisi_prstorede, udaljenost
from music import STANDARDNI_STIM, STIMOVI

NAJVISI_PRAG_TABA = 15
TAKTOVA_U_REDU = 2

STRUM = "Strum (vertikalna tabulatura)"
PREBIRANJE = "Prebiranje"
BAS_AKORD = "Bas + akord (folk)"

# Korak obrasca: "bas" (najdublja odsvirana zica), broj k (k-ta odsvirana zica
# gledano odozdo) ili "akord" (sve odsvirane zice).
OBRASCI = {
    (STRUM, "4/4"): ["akord"] * 4,
    (STRUM, "3/4"): ["akord"] * 3,
    (STRUM, "6/8"): ["akord"] * 6,
    (PREBIRANJE, "4/4"): ["bas", 2, 3, 4, 5, 4, 3, 2],
    (PREBIRANJE, "3/4"): ["bas", 3, 4, 5, 4, 3],
    (PREBIRANJE, "6/8"): ["bas", 2, 3, 4, 3, 2],
    (BAS_AKORD, "4/4"): ["bas", "akord", "bas", "akord"],
    (BAS_AKORD, "3/4"): ["bas", "akord", "akord"],
    (BAS_AKORD, "6/8"): ["bas", "akord", "akord", "bas", "akord", "akord"],
}


# --------------------------------------------------------------------------
# Od prstoreda do dogadaja
# --------------------------------------------------------------------------
def akord_kao_dogadaj(zice):
    """(None, 3, 2, 0, 1, 0) -> {5: 3, 4: 2, 3: 0, 2: 1, 1: 0}"""
    return {6 - i: prag for i, prag in enumerate(zice) if prag is not None}


def ton_po_ton(zice):
    """Horizontalni zapis: jedan ton po koloni, od najdublje zice."""
    return [{zica: prag} for zica, prag in akord_kao_dogadaj(zice).items()]


def primeni_obrazac(zice, obrazac):
    """Jedan takt: svaki korak obrasca postaje jedan dogadaj."""
    akord = akord_kao_dogadaj(zice)
    odozdo = sorted(akord, reverse=True)
    takt = []
    for korak in obrazac:
        if korak == "akord":
            takt.append(dict(akord))
        else:
            mesto = 0 if korak == "bas" else min(korak, len(odozdo)) - 1
            takt.append({odozdo[mesto]: akord[odozdo[mesto]]})
    return takt


def izaberi_prstorede(akordi, ponudi=generisi_prstorede):
    """Prvi akord dobija najlaksi prstored, a svaki sledeci onaj koji je
    najblizi prethodnom (6.7). ponudi(akord) vraca moguce prstorede."""
    izabrani = []
    for akord in akordi:
        moguci = ponudi(akord)
        if izabrani:
            prethodni = izabrani[-1]
            izabrani.append(min(
                moguci, key=lambda p: (udaljenost(prethodni, p) + p.tezina)))
        else:
            izabrani.append(moguci[0])
    return izabrani


# --------------------------------------------------------------------------
# Ispis i citanje
# --------------------------------------------------------------------------
def _kolone(takt):
    """Kolona po dogadaju, siroka najmanje dva znaka."""
    linije = {zica: "" for zica in range(1, 7)}
    for dogadaj in takt:
        sirina = 1 + max(len(str(prag)) for prag in dogadaj.values())
        for zica in linije:
            linije[zica] += str(dogadaj.get(zica, "")).ljust(sirina, "-")
    return linije


def ispisi_tab(taktovi, natpisi=None, stim=STANDARDNI_STIM, u_redu=TAKTOVA_U_REDU):
    """Tabulatura kao tekst. natpisi su imena akorda, po jedno za svaki takt."""
    # U standardnom stimu najvisa zica se pise malim slovom, kao i inace.
    imena = [ton for ton, _ in STIMOVI[stim]][::-1]
    imena[0] = imena[0].lower() if imena[0] == imena[-1] else imena[0]
    sirina_imena = max(map(len, imena))
    redovi = []
    for pocetak in range(0, len(taktovi), u_redu):
        grupa = [_kolone(takt) for takt in taktovi[pocetak:pocetak + u_redu]]
        blok = []
        if natpisi:
            red = " " * (sirina_imena + 1)
            for kolone, natpis in zip(grupa, natpisi[pocetak:pocetak + u_redu]):
                red += natpis.ljust(len(kolone[1]) + 1)
            blok.append(red.rstrip())
        for zica in range(1, 7):
            ime = imena[zica - 1].ljust(sirina_imena)
            blok.append(f"{ime}|" + "|".join(k[zica] for k in grupa) + "|")
        redovi.append("\n".join(blok))
    return "\n\n".join(redovi)


def procitaj_tab(tekst):
    """Obrnuto od ispisi_tab. Vraca (taktovi, natpisi)."""
    taktovi, natpisi = [], []
    for blok in tekst.split("\n\n"):
        linije = blok.split("\n")
        if len(linije) == 7:
            natpisi += linije.pop(0).split()
        zice = [linija.split("|")[1:-1] for linija in linije]
        for delovi in zip(*zice):
            taktovi.append(_procitaj_takt(delovi))
    return taktovi, natpisi


def _procitaj_takt(delovi):
    po_koloni = {}
    for zica, linija in enumerate(delovi, start=1):
        for broj in re.finditer(r"\d+", linija):
            po_koloni.setdefault(broj.start(), {})[zica] = int(broj.group())
    return [po_koloni[kolona] for kolona in sorted(po_koloni)]


def pragovi(taktovi):
    return [prag for takt in taktovi for dogadaj in takt for prag in dogadaj.values()]


# --------------------------------------------------------------------------
# Generisanje i transpozicija
# --------------------------------------------------------------------------
def generisi_tab(prstoredi, obrazac, takt, ponavljanja=1):
    """Taktovi za progresiju: jedan takt po akordu, u zadatom obrascu."""
    koraci = OBRASCI[obrazac, takt]
    return [primeni_obrazac(p.zice, koraci) for p in prstoredi] * ponavljanja


def transponuj_tab(taktovi, polutonova):
    """Pomera sve pragove, ili vraca None ako bi neki izasao sa vrata."""
    novi = [prag + polutonova for prag in pragovi(taktovi)]
    if min(novi) < 0 or max(novi) > NAJVISI_PRAG_TABA:
        return None
    return [
        [{zica: prag + polutonova for zica, prag in dogadaj.items()}
         for dogadaj in takt]
        for takt in taktovi
    ]


def ima_prazne_zice(taktovi):
    return 0 in pragovi(taktovi)
