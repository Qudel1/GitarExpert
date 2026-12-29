"""Izlaz modula M6: tabulatura iz biblioteke ili generisana (4.8, 6.13)."""

from artists import imenik, spoji_osobine
from fingering import opisi_prstored, procitaj_zice
from identifier import identifikuj
from inference import kombinuj_cf
from music import (
    SA_BEMOLIMA, STANDARDNI_STIM, TONOVI, ime_akorda, ime_tonaliteta,
    imena_u_tonalitetu, klasa, najdublji_ton, odsvirane_note, proceni_tonalitet,
    procitaj_akord, procitaj_tonalitet, razdvoji_akorde, transponuj,
)
from output import (
    dijagrami, izlaz, kako, napomena, pasus, podnaslov, polutona, stavke,
    tabulatura, za_levoruke,
)
from progressions import ima_oblik
from questions_m6 import GENERISI, PRETVORI
from tablature import (
    akord_kao_dogadaj, generisi_tab, ima_prazne_zice, ispisi_tab,
    izaberi_prstorede, procitaj_tab, ton_po_ton, transponuj_tab,
)

NAJVISE_SLICNIH = 5
# Tempo tabulatura u biblioteci je od 60 do 110 bpm.
BRZO, SPORO = 100, 70
# Kada se trazi po izvodacu, osobine vrede vise od samog zanra (2).
TEZINA_STILA = 3
OBLIK_OSOBINE = {
    "power_akordi": "power", "otvoreni_akordi": "open", "barre_akordi": "barre",
    "septakordi": "seventh",
}


def izvedi(baza, odgovori):
    if odgovori["P60"] == GENERISI:
        return _generisana(baza, odgovori)
    if odgovori["P60"] == PRETVORI:
        return _pretvoren_hvat(baza, odgovori)
    return _iz_biblioteke(baza, odgovori)


# --------------------------------------------------------------------------
# Trazenje u biblioteci
# --------------------------------------------------------------------------
def ispunjava(osobina, tab, prstoredi):
    """Koliko tabulatura ima osobinu izvodaca, od 0 do 1. Distorzija ne moze da
    se vidi iz tabulature, pa ne utice na izbor."""
    if osobina in OBLIK_OSOBINE:
        return sum(
            ima_oblik(OBLIK_OSOBINE[osobina], akord, prstoredi[akord[:2]])
            for akord in tab["akordi"]) / len(tab["akordi"])
    return float({
        "prebiranje": "prebiranje" in tab["naziv"].lower(),
        "brz_tempo": tab["bpm"] >= BRZO, "spor_tempo": tab["bpm"] <= SPORO,
    }.get(osobina, False))


def cf_stila(osobine, tab, prstoredi):
    """Kombinovan CF osobina izvodaca koje tabulatura ima."""
    ukupno = 0.0
    for osobina, cf in osobine.items():
        ukupno = kombinuj_cf(ukupno, cf * ispunjava(osobina, tab, prstoredi))
    return ukupno


def pretrazi(tabulature, poznati=None, tezina=None, vrste=None, zanr=None,
             osobine=None, prstoredi=None):
    """Tabulature od najbolje, kao (skor, pokrivenost, tabulatura):
    5 * pokrivenost + 2 * [zanr] - 0.5 * |tezina - zeljena| + 3 * CF stila"""
    rezultati = []
    for tab in tabulature:
        if vrste and tab["tip"] not in vrste:
            continue
        pokrivenost = 1.0
        if poznati is not None:
            pokrivenost = sum(a in poznati for a in tab["akordi"]) / len(tab["akordi"])
        skor = 5 * pokrivenost + 2 * (tab["zanr"] == zanr)
        if tezina is not None:
            skor -= 0.5 * abs(tab["tezina"] - tezina)
        if osobine:
            skor += TEZINA_STILA * cf_stila(osobine, tab, prstoredi)
        rezultati.append((skor, pokrivenost, tab))
    rezultati.sort(key=lambda r: -r[0])
    if poznati is not None and any(pokriv == 1 for _, pokriv, _ in rezultati):
        # Kada postoje tabulature sa samim poznatim akordima, ostale ne trebaju.
        rezultati = [r for r in rezultati if r[1] == 1]
    return rezultati


def _iz_biblioteke(baza, odgovori):
    sve = baza.tabulature()
    poznati = None
    if "P63" in odgovori:
        poznati = {procitaj_akord(ime) for ime in odgovori["P63"]}
    uzori = imenik.prepoznaj(odgovori.get("P62", "")) if "P62a" not in odgovori else []
    osobine = spoji_osobine(uzori)
    prstoredi = baza.dozvoljeni_prstoredi() if uzori else {}
    rezultati = pretrazi(
        sve, poznati, odgovori.get("P64"), odgovori.get("P64a"),
        odgovori.get("P64b"), osobine, prstoredi)
    blokovi = []
    if "P62a" in odgovori:
        tab = next(t for t in sve if t["naziv"] == odgovori["P62a"])
        rezultati = [r for r in rezultati if r[2] is not tab]
        if "P64" not in odgovori:  # filteri su preskoceni
            rezultati = []
        objasnjenje = ["Tabulatura je izabrana po nazivu."]
    else:
        skor, _, tab = rezultati.pop(0)
        if uzori:
            blokovi.append(napomena(
                "U biblioteci su sopstvene vezbe, a ne pesme izvodaca. Izabrana je "
                "tabulatura najbliza stilu koji ima "
                f"{', '.join(izvodac.naziv for izvodac in uzori)}."))
        elif "P62" in odgovori:
            blokovi.append(napomena(
                f"U biblioteci nema naslova \"{odgovori['P62']}\", pa je tabulatura "
                "izabrana po tezini, vrsti i zanru."))
        objasnjenje = [f"Skor: {skor:.1f}"] + [
            f"Po uzoru na {izvodac.izvor(osobina)}: ima je "
            f"{ispunjava(osobina, tab, prstoredi):.0%} tabulature"
            for izvodac in uzori for osobina in izvodac.osobine
            if ispunjava(osobina, tab, prstoredi)]
    if tab["zanr"] != odgovori.get("P64b", tab["zanr"]) and "P62a" not in odgovori:
        blokovi.append(napomena(
            f"Za zanr {odgovori['P64b']} nema boljeg izbora uz ostale filtere."))
    objasnjenje.append(
        "Skor = 5 * pokrivenost akorda + 2 ako je zanr isti - 0.5 po stepenu "
        "razlike u tezini. Vrsta iz P64a je obavezna."
        + (" Za izvodaca se dodaje 3 * kombinovan CF osobina." if uzori else ""))

    imena = imena_u_tonalitetu(tab["tonalitet"])
    akordi = [ime_akorda(a, imena) for a in tab["akordi"]]
    redovi = [
        f"Vrsta: {tab['tip'].lower()}, zanr: {tab['zanr']}",
        f"Akordi: {', '.join(akordi)}",
        f"Tezina: {tab['tezina']} od 10, tempo: {tab['bpm']} bpm, takt: {tab['takt']}",
        f"Izvor: {tab['izvor']}",
    ]
    if poznati is not None:
        fali = [ime for ime, a in zip(akordi, tab["akordi"]) if a not in poznati]
        redovi.append(
            f"Akordi koji vam nedostaju: {', '.join(fali)}" if fali
            else "Sve akorde iz ove tabulature vec znate.")
    taktovi, natpisi = procitaj_tab(tab["tab_text"])
    blokovi.append(stavke(redovi))
    zajednicko, podaci = _zavrsetak(
        baza, odgovori, taktovi, natpisi, tab["tonalitet"], tab["akordi"])
    blokovi += zajednicko
    slicne = [t for _, _, t in rezultati[:NAJVISE_SLICNIH]]
    if slicne:
        blokovi += [podnaslov("Jos iz biblioteke"), stavke(
            f"{t['naziv']} ({t['tip'].lower()}, {t['zanr']}, tezina {t['tezina']})"
            for t in slicne)]
    blokovi += [_ocena(odgovori, f"{tab['tezina']} od 10"), kako(objasnjenje)]
    return izlaz(
        tab["naziv"], blokovi, izvor="biblioteka", naziv=tab["naziv"],
        slicne=[t["naziv"] for t in slicne],
        uzori=[izvodac.naziv for izvodac in uzori], **podaci)


# --------------------------------------------------------------------------
# Generisanje i pretvaranje
# --------------------------------------------------------------------------
def _generisana(baza, odgovori):
    nazivi = razdvoji_akorde(odgovori["P65"])
    akordi = [procitaj_akord(naziv) for naziv in nazivi]
    prstoredi = izaberi_prstorede(akordi, baza.prstoredi)
    takt = odgovori["P65b"].split()[0]
    taktovi = generisi_tab(prstoredi, odgovori["P65a"], takt, odgovori["P65d"])
    tonalitet = proceni_tonalitet(akordi)
    tezina = sum(p.tezina for p in prstoredi) / len(prstoredi)
    blokovi = [stavke([
        f"Obrazac: {odgovori['P65a']}, takt: {takt}, tempo: {odgovori['P65c']} bpm",
        f"Tonalitet: {tonalitet} (procenjen iz akorda)",
        f"Prosecna tezina akorda: {tezina:.1f} od 5",
    ])]
    zajednicko, podaci = _zavrsetak(
        baza, odgovori, taktovi, nazivi * odgovori["P65d"], tonalitet, akordi)
    blokovi += zajednicko
    blokovi += [
        podnaslov("Prstoredi" + (
            " u originalnoj visini" if odgovori.get("P67a") else "")),
        dijagrami(zip(nazivi, prstoredi), za_levoruke(odgovori)),
        _ocena(odgovori, f"{tezina:.1f} od 5"),
        kako(["Svaki akord traje jedan takt. Posle prvog akorda bira se hvat koji "
              "je najblizi prethodnom (algoritam 6.7).",
              "Obrazac se sklapa od basa (najdublja zica hvata), pojedinacnih "
              "zica i celog akorda."]),
    ]
    return izlaz(f"Tabulatura za {' - '.join(nazivi)}", blokovi,
                 izvor="generisana", **podaci)


def _pretvoren_hvat(baza, odgovori):
    zice = procitaj_zice(odgovori["P66"])
    klase = {n % 12 for n in odsvirane_note(odgovori["P66"], STANDARDNI_STIM)}
    bas = klasa(najdublji_ton(odgovori["P66"], STANDARDNI_STIM))
    kandidati = identifikuj(klase, bas, baza.formule()) if len(klase) > 1 else []
    akord = kandidati[0].akord if kandidati else None
    ime = ime_akorda(akord) if akord else ""
    prstored = opisi_prstored(zice)
    vertikalno = odgovori["P66a"].startswith("Vertikalno")
    taktovi = [[akord_kao_dogadaj(zice)] if vertikalno else ton_po_ton(zice)]
    blokovi = [pasus(f"Ovaj hvat je akord {ime}." if ime
                     else "Ovaj hvat ne odgovara nijednom tipu akorda iz baze.")]
    if prstored is None:
        blokovi.append(napomena("Hvat ne moze da se odsvira sa 4 prsta i rasponom "
                                "do 4 praga."))
    zajednicko, podaci = _zavrsetak(
        baza, odgovori, taktovi, [ime] if ime else [], None,
        [akord] if akord else [])
    blokovi += zajednicko
    if prstored:
        blokovi += [
            dijagrami([(ime or "Uneti hvat", prstored)], za_levoruke(odgovori)),
            _ocena(odgovori, f"{prstored.tezina} od 5"),
        ]
    return izlaz("Tabulatura vaseg hvata", blokovi, izvor="hvat", **podaci)


# --------------------------------------------------------------------------
# Zajednicki zavrsetak: transpozicija i prikaz (P67 - P69)
# --------------------------------------------------------------------------
def _zavrsetak(baza, odgovori, taktovi, natpisi, tonalitet, akordi):
    """Blokovi sa tabulaturom i podaci za izlaz."""
    pomak = odgovori.get("P67a", 0)
    tekst = ispisi_tab(taktovi, natpisi)
    if not pomak:
        naslov = f"Tabulatura ({tonalitet})" if tonalitet else "Tabulatura"
        return (
            [podnaslov(naslov), tabulatura(tekst)] + _nepodrzano(odgovori),
            {"tab": tekst, "tonalitet": tonalitet, "pomak": 0, "kapo": 0})

    novi = None
    imena = SA_BEMOLIMA if pomak < 0 else TONOVI
    if tonalitet:
        tonika, mod = procitaj_tonalitet(tonalitet)
        novi = ime_tonaliteta(tonika + pomak, mod)
        imena = imena_u_tonalitetu(novi)
    novi_natpisi = [
        ime_akorda(transponuj(procitaj_akord(naziv), pomak), imena)
        for naziv in natpisi]
    pomereni = transponuj_tab(taktovi, pomak)
    smer = f"{polutona(abs(pomak))} {'navise' if pomak > 0 else 'nanize'}"
    naslov = f"Transponovano za {smer}" + (f" ({novi})" if novi else "")
    blokovi, kapo, konacan = [], 0, tekst
    if pomereni:
        konacan = ispisi_tab(pomereni, novi_natpisi)
        blokovi += [podnaslov(naslov), tabulatura(konacan)]
        if pomak > 0 and ima_prazne_zice(taktovi):
            kapo = pomak
            blokovi += [
                podnaslov(f"Laksa varijanta: kapo na {pomak}. pragu"),
                pasus("Prazne zice su transpozicijom postale pritisnute. Uz kapo "
                      "svirate iste pragove kao u originalu."),
                tabulatura(tekst),
            ]
    elif natpisi and odgovori["P60"] == GENERISI:
        # Akordi su poznati, pa se za novu visinu biraju novi hvatovi.
        hvatovi = izaberi_prstorede(
            [transponuj(a, pomak) for a in akordi], baza.prstoredi)
        novi_taktovi = generisi_tab(
            hvatovi, odgovori["P65a"], odgovori["P65b"].split()[0], odgovori["P65d"])
        konacan = ispisi_tab(novi_taktovi, novi_natpisi)
        blokovi += [
            podnaslov(naslov),
            pasus("Pomeranje istih hvatova bi izaslo sa vrata (pragovi 0 do 15), "
                  "pa su izabrani novi hvatovi."),
            tabulatura(konacan),
            dijagrami(zip(novi_natpisi, hvatovi), za_levoruke(odgovori)),
        ]
    else:
        poruka = (f"Transpozicija za {smer} nije moguca u ovoj poziciji: neki prag "
                  "bi bio ispod 0 ili iznad 15. Prikazan je original.")
        if akordi:
            prevedeni = [ime_akorda(transponuj(a, pomak), imena) for a in akordi]
            poruka += f" Akordi u novoj visini su: {', '.join(prevedeni)}."
        blokovi += [napomena(poruka), podnaslov("Original"), tabulatura(tekst)]
        novi, pomak = tonalitet, 0
    return blokovi + _nepodrzano(odgovori), {
        "tab": konacan, "tonalitet": novi, "pomak": pomak, "kapo": kapo}


def _nepodrzano(odgovori):
    """Mogucnosti iz P68 koje program jos nema; bolje reci nego precutati."""
    trazeno = [o for o in odgovori["P68"] if o != "Prikazi"]
    if not trazeno:
        return []
    return [napomena(
        f"Jos nije podrzano: {', '.join(trazeno)}. Tabulatura moze da se "
        "oznaci misem i kopira.")]


def _ocena(odgovori, sistemska):
    return pasus(f"Vasa ocena tezine je {odgovori['P69']} od 10, a sistemska "
                 f"{sistemska}.")
