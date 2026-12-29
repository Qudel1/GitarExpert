"""Izlaz modula M2: ime akorda, tonovi, intervali, prstoredi (4.4, 6.4)."""

from common import svi_odgovori
from fingering import generisi_prstorede, opisi_prstored, procitaj_zice
from identifier import druga_imena, identifikuj, ime_intervala
from music import (
    SA_BEMOLIMA, STANDARDNI_STIM, TIPOVI, TONOVI, TONOVI_ZA_IZBOR,
    UOBICAJENA_IMENA, Akord, ime_akorda, imena_u_tonalitetu, klasa,
    najdublji_ton, odsvirane_note, procitaj_akord, tonovi_akorda,
)
from output import (
    dijagrami, izlaz, kako, napomena, pasus, podnaslov, stavke, tabulatura,
    za_levoruke,
)
from tablature import akord_kao_dogadaj, ispisi_tab

NAJVISE_IMENA = 4


def prstoredi_za(baza, akord, stim):
    """Za standardni stim prstoredi su u bazi, a za druge se racunaju."""
    if stim == STANDARDNI_STIM:
        return baza.prstoredi(akord)
    return list(generisi_prstorede(akord, stim, 4)) or list(
        generisi_prstorede(Akord(akord.osnova, akord.tip), stim, 4))


def izvedi(baza, odgovori):
    if "P27" in odgovori:
        return _po_nazivu(baza, odgovori)
    return _po_tonovima(baza, odgovori)


def _u_polozaju(baza, akord, odgovori):
    """Prstoredi za svaki polozaj izabran u P26 (redom, bez ponavljanja).
    Vraca (parovi za dijagrame, napomene o polozajima kojih nema)."""
    stim = odgovori["P20a"]
    moguci = prstoredi_za(baza, akord, stim)
    ime = ime_akorda(akord, _imena_tonova(odgovori))
    izabrani, nema = [], []
    for polozaj in svi_odgovori(odgovori, "P26"):
        prihvata = {
            "Otvoreni oblik": lambda p: 0 in p.zice,
            "Barre oblik": lambda p: p.barre,
        }.get(polozaj, lambda p: True)
        prstored = next(
            (p for p in moguci if prihvata(p) and p not in izabrani), None)
        if prstored:
            izabrani.append(prstored)
        elif polozaj == "Bilo koji":
            nema.append("Nema vise prstoreda osim onih koji su vec prikazani.")
        else:
            nema.append(f"{polozaj} za {ime} ne postoji medu prstoredima.")
    return [(ime, p) for p in izabrani], nema


def _imena_tonova(odgovori):
    """Krstovi ili bemoli prema P24 (ili prema tonalitetu iz P23a)."""
    izbor = odgovori.get("P24")
    if izbor == "Krstovi":
        return TONOVI
    if izbor == "Bemoli":
        return SA_BEMOLIMA
    if "P23a" in odgovori:
        return imena_u_tonalitetu(odgovori["P23a"])
    return UOBICAJENA_IMENA


def _u_notama(akord, imena):
    """Imena tonova u kojima akord ima ispravan notni zapis."""
    imena = list(imena)
    for ton in tonovi_akorda(imena[akord.osnova], akord.tip):
        imena[klasa(ton)] = ton
    return imena


def _ocena(odgovori, tezina):
    if "P28" not in odgovori:
        return None
    return pasus(f"Vasa ocena tezine je {odgovori['P28']} od 10, a sistemska "
                 f"{tezina} od 5.")


# --------------------------------------------------------------------------
# Korisnik je uneo pragove ili tonove
# --------------------------------------------------------------------------
def _po_tonovima(baza, odgovori):
    stim = odgovori["P20a"]
    unet = None
    if "P21" in odgovori:
        klase = {nota % 12 for nota in odsvirane_note(odgovori["P21"], stim)}
        bas = klasa(najdublji_ton(odgovori["P21"], stim))
        unet = opisi_prstored(procitaj_zice(odgovori["P21"]))
    else:
        klase = {TONOVI_ZA_IZBOR.index(ton) for ton in odgovori["P25"]}
        bas = TONOVI_ZA_IZBOR.index(odgovori["P25a"])
    imena = _imena_tonova(odgovori)
    # Tonovi se nabrajaju od basa navise.
    nazivi_tonova = [imena[k] for k in sorted(klase, key=lambda k: (k - bas) % 12)]
    if len(klase) == 1:
        return izlaz(
            f"Ton {imena[bas]}",
            [pasus("Sve odsvirane zice daju isti ton, pa ovo nije akord."),
             _uneti_dijagram(unet, imena[bas], odgovori)],
            akord=None, tonovi=nazivi_tonova)

    kandidati = identifikuj(
        klase, bas, baza.formule(), odgovori.get("P23a"),
        namerno=odgovori.get("P22a") == "Da")
    if len(klase) == 2 and (not kandidati or kandidati[0].akord.tip != "5"):
        gornji = next(iter(klase - {bas}))
        naziv = ime_intervala(bas, gornji)
        return izlaz(
            f"Interval: {naziv} ({' - '.join(nazivi_tonova)})",
            [pasus("Dva razlicita tona cine interval. Za akord su potrebna "
                   "najmanje tri, osim za power chord (osnova i kvinta)."),
             _uneti_dijagram(unet, " - ".join(nazivi_tonova), odgovori)],
            akord=None, tonovi=nazivi_tonova, interval=naziv)
    if not kandidati:
        return izlaz(
            "Akord nije prepoznat",
            [pasus(f"Tonovi su {', '.join(nazivi_tonova)}, a bas je {imena[bas]}. "
                   f"Ovoj kombinaciji ne odgovara nijedan od {len(TIPOVI)} tipova "
                   "akorda iz baze."),
             _uneti_dijagram(unet, "Uneti hvat", odgovori)],
            akord=None, tonovi=nazivi_tonova)

    najbolji = kandidati[0]
    akord = najbolji.akord
    if odgovori.get("P24") not in ("Krstovi", "Bemoli"):
        # Automatski: tonovi se pisu kao u notama, pa je E7 = E G# B D.
        # Za power chord iz dva tona P24 se i ne postavlja.
        imena = _u_notama(akord, imena)
        nazivi_tonova = [imena[k] for k in map(klasa, nazivi_tonova)]
    ime = ime_akorda(akord, imena)
    druga = [ime_akorda(a, imena) for a in druga_imena(kandidati)][:NAJVISE_IMENA]
    blokovi = _opis_akorda(baza, akord, nazivi_tonova)
    if najbolji.fale:
        fali = ", ".join(imena[(akord.osnova + i) % 12] for i in sorted(najbolji.fale))
        blokovi.append(napomena(f"U potpunom akordu {ime} postoji jos i {fali}."))
    if najbolji.visak:
        visak = ", ".join(imena[(akord.osnova + i) % 12] for i in sorted(najbolji.visak))
        blokovi.append(napomena(f"Ton {visak} ne pripada ovom akordu."))
    if druga:
        blokovi.append(pasus(f"Druga imena za iste tonove: {', '.join(druga)}."))

    parovi, nema = _u_polozaju(baza, akord, odgovori)
    if "P21" in odgovori and unet is None:
        nema.insert(0, "Uneti hvat ne moze da se odsvira sa 4 prsta i rasponom "
                       "do 4 praga, pa nema ocenu tezine.")
    elif unet:
        blokovi.append(pasus(f"Tezina unetog hvata je {unet.tezina} od 5."))
    # Isti prstored se ne crta dva puta.
    parovi = [par for par in parovi if par[1] != unet]
    if unet:
        parovi.insert(0, (f"{ime} (vas hvat)", unet))
    tezina = (unet or (parovi[0][1] if parovi else None))
    blokovi += [napomena(tekst) for tekst in nema]
    if parovi:
        blokovi += [podnaslov("Prstoredi"), dijagrami(parovi, za_levoruke(odgovori))]
    if tezina:
        blokovi.append(_ocena(odgovori, tezina.tezina))
    blokovi.append(kako(
        [f"Uneti tonovi: {', '.join(nazivi_tonova)}; bas: {imena[bas]}."]
        + [f"{ime_akorda(k.akord, imena)}: {k.skor} bodova"
           for k in kandidati[:NAJVISE_IMENA]]
        + ["Bodovi: 10 po zajednickom tonu, -6 (ili -3 ako je namerno "
           "izostavljen) po tonu koji fali, -8 po tonu viska, 5 ako je osnova u "
           "basu, 3 ako akord pripada tonalitetu."]))
    return izlaz(
        f"Akord: {ime}", blokovi, akord=ime, tonovi=nazivi_tonova,
        druga_imena=druga, tezina=tezina.tezina if tezina else None,
        prstoredi=[p.zapis() for _, p in parovi])


def _uneti_dijagram(unet, ime, odgovori):
    return dijagrami([(ime, unet)], za_levoruke(odgovori)) if unet else None


def _opis_akorda(baza, akord, tonovi):
    tip = baza.tip_akorda(akord.tip)
    if akord.bas is None:
        bas = "Bas je osnovni ton (osnovni polozaj)."
    else:
        bas = "Bas nije osnovni ton, pa je ovo inverzija ili akord sa drugim basom."
    return [
        pasus(f"{tip['opis']}, karakter: {tip['karakter']}. {bas}"),
        stavke([
            f"Tonovi: {', '.join(tonovi)}",
            f"Formula: {TIPOVI[akord.tip][0].replace(' ', ' - ')}",
            "Polutonovi od osnove: " + ", ".join(
                str(i) for i in baza.formule()[akord.tip][0]),
        ]),
    ]


# --------------------------------------------------------------------------
# Korisnik je ukucao naziv
# --------------------------------------------------------------------------
def _po_nazivu(baza, odgovori):
    naziv = odgovori["P27"]
    akord = procitaj_akord(naziv)
    zeli = odgovori["P27a"]
    osnova = naziv.partition("/")[0].removesuffix(akord.tip)
    tonovi = tonovi_akorda(osnova, akord.tip)
    if akord.bas is not None and akord.bas not in {klasa(t) for t in tonovi}:
        tonovi.insert(0, naziv.partition("/")[2])
    tip = baza.tip_akorda(akord.tip)
    moguci = prstoredi_za(baza, akord, odgovori["P20a"])
    blokovi = [pasus(f"{tip['opis']}, karakter: {tip['karakter']}.")]
    redovi = []
    if "Tonovi" in zeli:
        redovi.append(f"Tonovi: {', '.join(tonovi)}")
    if "Intervali" in zeli:
        polutonovi = ", ".join(map(str, baza.formule()[akord.tip][0]))
        redovi.append(f"Formula: {TIPOVI[akord.tip][0].replace(' ', ' - ')} "
                      f"(polutonovi od osnove: {polutonovi})")
    if "Tezina" in zeli:
        redovi += [f"Tezina prstoreda {p.zapis()}: {p.tezina} od 5"
                   for p in moguci[:2]]
    if redovi:
        blokovi.append(stavke(redovi))
    parovi, nema = _u_polozaju(baza, akord, odgovori)
    # Ime je onako kako ga je korisnik ukucao (Db ostaje Db).
    parovi = [(naziv, p) for _, p in parovi]
    blokovi += [napomena(tekst) for tekst in nema]
    if parovi:
        blokovi += [podnaslov("Prstoredi"), dijagrami(parovi, za_levoruke(odgovori))]
        blokovi.append(_ocena(odgovori, parovi[0][1].tezina))
    if "Tabulatura" in zeli:
        zice = (parovi[0][1] if parovi else moguci[0]).zice
        blokovi += [
            podnaslov("Tabulatura"),
            tabulatura(ispisi_tab(
                [[akord_kao_dogadaj(zice)]], [naziv], odgovori["P20a"])),
        ]
    return izlaz(
        f"Akord: {naziv}", blokovi, akord=naziv, tonovi=tonovi,
        prstoredi=[p.zapis() for _, p in parovi],
        tezina=(parovi[0][1] if parovi else moguci[0]).tezina)
