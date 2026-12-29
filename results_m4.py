"""Izlaz modula M4: saveti dobijeni ulancavanjem unazad (4.6, 6.2)."""

from facts import napravi_memoriju
from fingering import udaljenost, zajednicka_mesta
from inference import MasinaZakljucivanja
from music import procitaj_akord
from output import (
    dijagrami, izlaz, kako, napomena, pasus, podnaslov, stavke, za_levoruke,
)
from questions_m4 import PITANJA_M4, PRELAZI
from seed_rules import OPSTI_SAVET

NAJMANJI_CF = 0.2
NAJVISE_SAVETA = 5
SAVET_LEKAR, SAVET_POSTEPENO = 10, 11
SAVET_NASTAVNIK = 29


def izvedi(baza, odgovori):
    memorija = napravi_memoriju(odgovori, PITANJA_M4)
    masina = MasinaZakljucivanja(baza.pravila())
    saveti = baza.saveti()
    dokazani = {}
    for broj in saveti:
        cf = masina.dokazi({"action": "advice", "id": broj}, memorija)
        if cf >= NAJMANJI_CF:
            dokazani[broj] = cf
    if SAVET_LEKAR in dokazani:
        # Uz ozbiljan bol vezbe ne bi bile dobar savet.
        dokazani = {broj: cf for broj, cf in dokazani.items()
                    if broj in (SAVET_LEKAR, SAVET_POSTEPENO, SAVET_NASTAVNIK)}
    if not dokazani:
        dokazani = {OPSTI_SAVET: 0.5}
    redosled = sorted(dokazani, key=lambda broj: (-dokazani[broj], broj))
    izabrani = redosled[:NAJVISE_SAVETA]

    blokovi = [pasus(f"Problem: {odgovori['P40'].lower()}.")]
    if SAVET_LEKAR in dokazani:
        blokovi.append(napomena(
            "Vasi odgovori ukazuju na ozbiljniji bol. Program ne moze da zameni "
            "pregled kod lekara."))
    for mesto, broj in enumerate(izabrani, start=1):
        savet = saveti[broj]
        blokovi += [
            podnaslov(f"{mesto}. {savet['simptom']}"),
            pasus(savet["savet"]),
            stavke([f"Vezba: {savet['vezba']}",
                    f"Izvesnost saveta: {dokazani[broj]:.0%}"]),
        ]
    blokovi += _dodatak(baza, odgovori)
    blokovi.append(kako(masina.objasnjenja()))
    return izlaz(
        "Saveti za vas problem", blokovi, problem=odgovori["P40"],
        saveti=[{"id": broj, "savet": saveti[broj]["savet"],
                 "vezba": saveti[broj]["vezba"], "cf": round(dokazani[broj], 2)}
                for broj in izabrani],
        lekar=SAVET_LEKAR in dokazani, nastavnik=SAVET_NASTAVNIK in dokazani,
        pravila=list(dict.fromkeys(a.pravilo for a in masina.trag)))


def _dodatak(baza, odgovori):
    """Podaci iz baze akorda koji se odnose na konkretan problem."""
    levoruki = za_levoruke(odgovori)
    if odgovori["P40"] == PRELAZI:
        return _prelaz(baza, odgovori["P46"], odgovori["P47"], levoruki)
    if "P43a" in odgovori:
        akordi = list(dict.fromkeys(odgovori["P43a"]))
        parovi = [(ime, baza.prstoredi(procitaj_akord(ime))[0]) for ime in akordi]
        return [podnaslov("Proverite prste u ovim akordima"),
                dijagrami(parovi, levoruki)]
    if "P402" in odgovori:
        tempo = odgovori["P402"]
        pocetni = max(40, round(tempo * 0.8 / 5) * 5)
        return [podnaslov("Tempo za vezbu"),
                pasus(f"Gresite na {tempo} bpm, pa pocnite na {pocetni} bpm (oko "
                      "80% tog tempa).")]
    return []


def _prelaz(baza, par, odgovor, levoruki):
    """Poredi odgovor o zajednickom prstu sa prstoredima iz baze."""
    prvi, drugi = (baza.prstoredi(procitaj_akord(ime))[0] for ime in par)
    mesta = zajednicka_mesta(prvi, drugi)
    if mesta:
        opis = "Zajednicko mesto: " + "; ".join(
            f"zica {zica}, prag {prag}" for zica, prag in mesta) + "."
        if odgovor == "Ne":
            opis += " Odgovorili ste da ga nema, pa probajte da taj prst ostavite."
    else:
        opis = "Prema ovim hvatovima nijedan prst ne ostaje na istom mestu."
        if odgovor == "Da":
            opis += " Mozda koristite druge hvatove istih akorda."
    return [
        podnaslov(f"Prelaz {par[0]} - {par[1]}"),
        pasus(f"{opis} Udaljenost prelaza je {udaljenost(prvi, drugi)} (vece je "
              "teze)."),
        dijagrami(zip(par, (prvi, drugi)), levoruki),
    ]
