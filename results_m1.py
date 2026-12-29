"""Izlaz modula M1: 1-3 progresije sa prstoredima i objasnjenjem (4.3, 6.8)."""

from facts import napravi_memoriju
from inference import MasinaZakljucivanja
from music import ime_akorda, imena_u_tonalitetu, procitaj_tonalitet
from output import (
    broj, dijagrami, izlaz, kako, napomena, pasus, podnaslov, stavke, za_levoruke,
)
from progressions import DROP_D, Trazilica, Zelje, susedni_tonaliteti
from questions_m1 import PITANJA_M1
from seed_rules import BLUES

NAJVISE_PROGRESIJA = 3
RITMOVI = {
    "4/4 strum": "4/4: dole, dole-gore, gore, dole-gore",
    "3/4 valcer": "3/4: bas, akord, akord",
    "6/8": "6/8: jak udarac na 1 i na 4, izmedu njih po dva laka",
    "Prebiranje": "prebiranje osminki od najdublje zice ka najvisoj i nazad",
    "Shuffle ritam": "shuffle: druga osmina kasni, kao dugo-kratko, dugo-kratko",
}


def izvedi(baza, odgovori):
    memorija = napravi_memoriju(odgovori, PITANJA_M1)
    masina = MasinaZakljucivanja(baza.pravila())
    akcije = masina.unapred(memorija)
    zelje = Zelje(memorija, akcije)
    trazilica = Trazilica(baza, zelje)
    if "tonalitet" in memorija:
        tonaliteti = [memorija.vrednost("tonalitet")]
    else:
        tonaliteti = memorija.vrednost("tonaliteti")

    progresije, odbijene, opusteno = [], {}, []
    for ogranicenja, opusteno in zelje.opustanja():
        progresije, nove_odbijene = trazilica.trazi(tonaliteti, ogranicenja)
        odbijene = odbijene or nove_odbijene
        if progresije:
            break
    # Svaki sablon se prikazuje jednom, u tonalitetu u kome je najbolji.
    po_sablonu = {}
    for progresija in progresije:
        po_sablonu.setdefault(progresija.rimski, progresija)
    najbolje = list(po_sablonu.values())[:NAJVISE_PROGRESIJA]

    levoruki = za_levoruke(odgovori)
    blokovi = []
    if not najbolje:
        blokovi.append(napomena(
            "Nijedna progresija ne moze da se odsvira uz ogranicenja koja ste "
            "naveli. Pogledajte predlog u drugom tonalitetu."))
    elif opusteno:
        blokovi.append(napomena(
            "Nijedna progresija ne ispunjava sva ogranicenja, pa je sistem "
            f"popustio: {', '.join(opusteno)}."))
    if memorija.vrednost("zanr") == BLUES:
        blokovi.append(napomena(
            f"Forma {memorija.vrednost('forma')} ima stalan broj taktova, pa broj "
            "akorda iz pitanja P7 ne utice na nju. Svaki akord traje jedan takt."))
    if zelje.stim == DROP_D:
        blokovi.append(napomena(
            "Prstoredi su za stim Drop D: zicu 6 spustite sa E na D."))
    for mesto, progresija in enumerate(najbolje, start=1):
        blokovi += _prikazi(mesto, progresija, levoruki)
    blokovi += _ritam(memorija, odgovori)
    alternativa = _alternativa(trazilica, zelje, najbolje, tonaliteti)
    if alternativa:
        blokovi += _prikazi_alternativu(*alternativa, levoruki)
    odbacene = _odbacene(trazilica, zelje, odbijene)
    if odbacene:
        blokovi += [podnaslov("Odbacene progresije"), stavke(odbacene)]
    blokovi.append(kako(masina.objasnjenja() + _odgovori_bez_pravila(zelje)))

    return izlaz(
        "Preporucene progresije", blokovi,
        progresije=[_podaci(p) for p in najbolje],
        opusteno=opusteno if najbolje else [],
        odbacene=odbacene,
        alternativa=_podaci(alternativa[0]) if alternativa else None,
        ritam=memorija.vrednost("ritam"),
        pravila=[a.pravilo for a in masina.trag],
    )


def _podaci(progresija):
    return {
        "akordi": progresija.imena(), "rimski": progresija.rimski,
        "tonalitet": progresija.tonalitet, "cf": round(progresija.cf, 2),
        "prosecna_tezina": round(progresija.prosecna_tezina, 2),
        "prstoredi": [p.zapis() for p in progresija.prstoredi],
    }


def _prikazi(mesto, progresija, levoruki):
    imena = progresija.imena()
    rimski = progresija.rimski.replace("-", " - ")
    return [
        podnaslov(f"{mesto}. {' - '.join(imena)}"),
        pasus(
            f"{progresija.tonalitet}, {rimski}. "
            + (f"Preporuka {progresija.cf:.0%}, prosecna" if progresija.cf
               else "Nijedna vasa zelja je ne izdvaja. Prosecna")
            + f" tezina {broj(progresija.prosecna_tezina)} od 5."),
        dijagrami(zip(imena, progresija.prstoredi), levoruki),
    ]


def _ritam(memorija, odgovori):
    if odgovori["P10"] != "Da":
        return []
    ritam = memorija.vrednost("ritam", "4/4 strum")
    if memorija.vrednost("forma") == "Shuffle ritam":
        ritam = "Shuffle ritam"
    return [
        podnaslov("Ritmicki predlog"),
        pasus(f"{RITMOVI[ritam].capitalize()}. Tempo oko {odgovori['P7b']} bpm."),
    ]


def _alternativa(trazilica, zelje, najbolje, tonaliteti):
    """Najbolja progresija u najblizem drugom tonalitetu koji postuje sva
    ogranicenja. Vraca (progresija, polazni tonalitet, udaljenost)."""
    polazni = najbolje[0].tonalitet if najbolje else tonaliteti[0]
    for tonalitet, udaljenost in susedni_tonaliteti(polazni):
        nadene, _ = trazilica.trazi([tonalitet], zelje.ogranicenja)
        if nadene:
            return nadene[0], polazni, udaljenost
    return None


def _prikazi_alternativu(progresija, polazni, udaljenost, levoruki):
    """Uz alternativu ide i kapo sa kojim ona zvuci u polaznom tonalitetu."""
    imena = progresija.imena()
    kapo = (procitaj_tonalitet(polazni)[0]
            - procitaj_tonalitet(progresija.tonalitet)[0]) % 12
    opis = "susednom" if udaljenost == 1 else "najblizem svirljivom"
    dodatak = f" Sa kapoom na {kapo}. pragu zvuci u tonalitetu {polazni}."
    return [
        podnaslov(f"Alternativa u {opis} tonalitetu: {' - '.join(imena)}"),
        pasus(f"{progresija.tonalitet}, prosecna tezina "
              f"{broj(progresija.prosecna_tezina)} od 5."
              + (dodatak if kapo <= 7 else "")),
        dijagrami(zip(imena, progresija.prstoredi), levoruki),
    ]


def _odbacene(trazilica, zelje, odbijene):
    redovi = []
    for (_, tonalitet), (akordi, los) in list(odbijene.items())[:3]:
        imena = imena_u_tonalitetu(tonalitet)
        razlog = trazilica.zasto_ne(los, zelje.ogranicenja)
        nazivi = " - ".join(ime_akorda(a, imena) for a in dict.fromkeys(akordi))
        redovi.append(f"{nazivi} ({tonalitet}): {ime_akorda(los, imena)} {razlog}")
    return redovi


def _odgovori_bez_pravila(zelje):
    """Zelje koje se primenjuju direktno, bez pravila iz baze."""
    redovi = []
    if zelje.barre_zbog_bola:
        redovi.append("[P6c] izbegavate barre zbog bola u ruci")
    if zelje.ogranicenja.max_prsti == 3:
        redovi.append("[P6c] najvise 3 prsta po akordu")
    if zelje.forma:
        redovi.append(f"[P3b] izabrana forma je {zelje.forma}")
    redovi.append(
        "[P9] redosled vaznosti: " + ", ".join(
            sorted(zelje.vaznost, key=zelje.vaznost.get, reverse=True)).lower())
    return redovi
