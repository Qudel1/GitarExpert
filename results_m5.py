"""Izlaz modula M5: plan ucenja po nedeljama (4.7)."""

from facts import napravi_memoriju
from fingering import udaljenost
from inference import MasinaZakljucivanja
from music import ime_akorda, procitaj_akord
from output import (
    dijagrami, izlaz, kako, napomena, pasus, podnaslov, stavke, tabela,
    za_levoruke,
)
from questions_m5 import NASTUP, NIJEDAN, PESMA, PITANJA_M5, TEORIJA
from questions_m6 import pronadi_naslove

PRVIH_PET = ["Em", "Am", "D", "C", "G"]
BARRE = ["F", "F#m", "Bm", "Bb", "B", "Cm"]
# Akordi za teoriju prema nivou iz P50a, i sta se na njima uci.
TEORIJSKI = {
    "nisko": (["C", "G", "Am", "Em", "Dm", "F"],
              "trozvuci C dura: I, V, vi, iii, ii i IV stepen"),
    "srednje": (["A7", "D7", "E7", "G7", "Am7", "Cmaj7"],
                "septakordi: dominantni (7), mali (m7) i veliki (maj7)"),
    "visoko": (["Dm7", "G7", "Cmaj7", "Bm7b5", "E7", "Am7"],
               "kretanja ii-V-I u C duru i ii-V-i u A molu"),
}
DOVOLJNO_ZNA = 6
POCETNI_TEMPO = 60


def izvedi(baza, odgovori):
    memorija = napravi_memoriju(odgovori, PITANJA_M5)
    masina = MasinaZakljucivanja(baza.pravila())
    akcije = masina.unapred(memorija)
    po_nedelji = min(
        [memorija.vrednost("novih_nedeljno")]
        + [a.podaci["max"] for a in akcije
           if a.podaci["action"] == "limit" and a.podaci["what"] == "novih_nedeljno"])

    akordi, napomene = _akordi_za_cilj(baza, odgovori, memorija)
    ocene = odgovori.get("P52a", {})
    znam = [a for a in odgovori["P52"] if a != NIJEDAN and ocene[a] >= DOVOLJNO_ZNA]
    slabi = [a for a in ocene if ocene[a] < DOVOLJNO_ZNA]
    novi = [a for a in akordi if a not in znam and a not in slabi]
    trajanje = odgovori.get("P50b")
    if trajanje:
        # Poslednja nedelja pred nastup je za ponavljanje celog programa.
        staje = max(1, trajanje - 1) * po_nedelji
        if len(novi) > staje:
            napomene.append(
                f"Do nastupa (nedelja: {trajanje}) ne stizu svi akordi. "
                f"Izabrano ih je {staje} od {len(novi)}, a izostavljeni su: "
                f"{', '.join(novi[staje:])}.")
            novi = novi[:staje]
    if not novi:
        napomene.append("Sve akorde za ovaj cilj vec poznajete, pa je plan "
                        "ponavljanje i sviranje.")

    nedelje = _nedelje(baza, novi, znam, slabi, po_nedelji)
    dani = odgovori["P51a"]
    blokovi = [pasus(
        f"Cilj: {odgovori['P50'].lower()}. Vezbate {odgovori['P51']} min dnevno, "
        f"{len(dani)} {'dan' if len(dani) == 1 else 'dana'} nedeljno "
        f"({', '.join(dani).lower()}). Novih akorda nedeljno: {po_nedelji}.")]
    blokovi += [napomena(tekst) for tekst in napomene]
    for i, nedelja in enumerate(nedelje, start=1):
        blokovi += _prikazi_nedelju(i, nedelja)
    if trajanje and trajanje > len(nedelje):
        prva = len(nedelje) + 1
        raspon = f"Nedelja {prva}" if prva == trajanje else (
            f"Nedelje {prva} - {trajanje}")
        blokovi += [podnaslov(raspon), pasus(
            "Bez novih akorda: svirajte ceo program od pocetka do kraja, bez "
            "zaustavljanja kada pogresite.")]
    blokovi += [
        podnaslov("Raspored jednog dana"),
        tabela(["Deo vezbanja", "Minuta"], _dan(odgovori, bool(novi), memorija)),
    ]
    za_crtanje = novi + slabi
    if za_crtanje:
        blokovi += [podnaslov("Akordi iz plana"), dijagrami(
            [(a, _hvat(baza, a)) for a in za_crtanje], za_levoruke(odgovori))]
    blokovi.append(kako(masina.objasnjenja() + [
        f"[P52a] Akordi sa ocenom manjom od {DOVOLJNO_ZNA} se ponavljaju, a ostali "
        "poznati se preskacu.",
        "Prelaz nedelje je najudaljeniji par medu novim i ranije naucenim "
        "akordima (algoritam 6.7).",
        "Predlozene su samo tabulature ciji su svi akordi do tada nauceni.",
    ]))
    return izlaz(
        "Plan ucenja", blokovi, cilj=odgovori["P50"], novih_nedeljno=po_nedelji,
        nedelje=nedelje, preskoceni=[a for a in akordi if a in znam],
        ponavljanje=slabi, pravila=[a.pravilo for a in masina.trag])


def _hvat(baza, naziv):
    return baza.prstoredi(procitaj_akord(naziv))[0]


# --------------------------------------------------------------------------
# Sta treba nauciti
# --------------------------------------------------------------------------
def _akordi_za_cilj(baza, odgovori, memorija):
    """Vraca (akordi redom kojim se uce, napomene)."""
    cilj = odgovori["P50"]
    if cilj == PESMA:
        return _akordi_pesama(baza, odgovori["P53"])
    if cilj == TEORIJA:
        akordi, opis = TEORIJSKI[memorija.vrednost("teorija")]
        return akordi, [f"Teorija uz ove akorde: {opis}."]
    if cilj == NASTUP:
        return _najcesci_akordi(baza), [
            "Za nastup su izabrani akordi koji se najcesce javljaju u biblioteci "
            "tabulatura, od lakseg ka tezem."]
    if cilj == "Barre akordi":
        return BARRE, []
    return PRVIH_PET, []


def _akordi_pesama(baza, tekst):
    tabulature = {t["naziv"]: t for t in baza.tabulature()}
    akordi, nadene, nema = [], [], []
    for naziv in (deo.strip() for deo in tekst.split(",") if deo.strip()):
        naslovi = pronadi_naslove(naziv)
        if not naslovi:
            nema.append(naziv)
            continue
        nadene.append(naslovi[0])
        akordi += [ime_akorda(a) for a in tabulature[naslovi[0]]["akordi"]]
    napomene = []
    if nadene:
        napomene.append(f"Akordi su uzeti iz tabulatura: {', '.join(nadene)}.")
    if nema:
        napomene.append(
            f"U biblioteci nema: {', '.join(nema)}. Sistem ne zna akorde tih "
            "pesama" + ("." if nadene else ", pa plan pocinje od prvih 5 akorda."))
    akordi = _od_lakseg(baza, dict.fromkeys(akordi))
    return akordi or PRVIH_PET, napomene


def _najcesci_akordi(baza, najvise=12):
    ucestalost = {}
    for tabulatura in baza.tabulature():
        for akord in tabulatura["akordi"]:
            ime = ime_akorda(akord)
            ucestalost[ime] = ucestalost.get(ime, 0) + 1
    najcesci = sorted(ucestalost, key=lambda ime: -ucestalost[ime])[:najvise]
    return _od_lakseg(baza, najcesci)


def _od_lakseg(baza, akordi):
    return sorted(akordi, key=lambda ime: _hvat(baza, ime).tezina)


# --------------------------------------------------------------------------
# Nedelje i dan
# --------------------------------------------------------------------------
def _nedelje(baza, novi, znam, slabi, po_nedelji):
    """Novi akordi po nedeljama, uz prelaz i tabulature koje tada mogu da se
    sviraju. Bez novih akorda plan ima jednu nedelju ponavljanja."""
    grupe = [novi[i:i + po_nedelji] for i in range(0, len(novi), po_nedelji)] or [[]]
    nauceni = znam + slabi
    predlozene = set()
    nedelje = []
    for grupa in grupe:
        nauceni = nauceni + grupa
        pesme = _tabulature(baza, nauceni, grupa, predlozene)
        predlozene.update(pesme)
        nedelje.append({
            "novi": grupa,
            "ponavljanje": slabi if grupa == grupe[0] else [],
            "prelaz": _najtezi_prelaz(baza, grupa or nauceni, nauceni),
            "tabulature": pesme,
        })
    return nedelje


def _najtezi_prelaz(baza, novi, nauceni):
    parovi = [(a, b) for b in novi for a in nauceni if a != b]
    if not parovi:
        return None
    return list(max(parovi, key=lambda par: udaljenost(
        _hvat(baza, par[0]), _hvat(baza, par[1]))))


def _tabulature(baza, nauceni, novi, predlozene, najvise=2):
    """Neponovljene tabulature od naucenih akorda, prvo one sa novim akordom."""
    poznati = [procitaj_akord(ime) for ime in nauceni]
    svirljive = set(baza.tabulature_sa_akordima(poznati)) - predlozene
    trazeni = {procitaj_akord(ime) for ime in novi}
    tabulature = [t for t in baza.tabulature() if t["naziv"] in svirljive]
    tabulature.sort(key=lambda t: (-len(trazeni & set(t["akordi"])), t["tezina"]))
    return [t["naziv"] for t in tabulature[:najvise]]


def _prikazi_nedelju(broj, nedelja):
    redovi = []
    if nedelja["novi"]:
        redovi.append(f"Novi akordi: {', '.join(nedelja['novi'])}")
    if nedelja["ponavljanje"]:
        redovi.append(f"Ponavljanje: {', '.join(nedelja['ponavljanje'])}")
    kriterijum = "svaka zica u novom akordu zvuci cisto"
    if nedelja["prelaz"]:
        prelaz = " - ".join(nedelja["prelaz"])
        redovi.append(f"Vezba prelaza: {prelaz}, promena na svaka 4 udarca, od "
                      f"{POCETNI_TEMPO} bpm")
        kriterijum = (f"prelaz {prelaz} ide 4 puta zaredom bez greske na "
                      f"{POCETNI_TEMPO} bpm")
    if nedelja["tabulature"]:
        redovi.append(f"Za sviranje: {', '.join(nedelja['tabulature'])}")
    redovi.append(f"Predite dalje kada {kriterijum}")
    return [podnaslov(f"Nedelja {broj}"), stavke(redovi)]


def _dan(odgovori, ima_novih, memorija):
    """Delovi vezbanja prema nacinu ucenja iz P54, sa zbirom tacno P51."""
    delovi = ["Zagrevanje i stimovanje",
              "Novi akordi, ton po ton" if ima_novih else "Ponavljanje akorda"]
    nazivi = {
        "Pesme": "Tabulatura iz plana",
        "Vezbe prelaza": "Prelaz nedelje uz metronom",
        "Teorija": "Teorija: od kojih tonova su akordi iz plana",
        "Slobodno sviranje": "Slobodno sviranje naucenih akorda",
    }
    delovi += [nazivi[nacin] for nacin in memorija.vrednost("nacin_ucenja")]
    ukupno = odgovori["P51"]
    zagrevanje = max(1, round(ukupno * 0.1))
    ostatak, visak = divmod(ukupno - zagrevanje, len(delovi) - 1)
    minuti = [zagrevanje] + [
        ostatak + (i < visak) for i in range(len(delovi) - 1)]
    return [[deo, str(m)] for deo, m in zip(delovi, minuti) if m]
