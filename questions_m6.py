"""Modul M6: biblioteka i generator tabulatura (dokumentacija, poglavlje 4.8)."""

from artists import imenik, zanr
from common import DA, DA_NE, KRAJ, ZANROVI, bez_kvacica
from music import AKORDI, UTISANA, zice_za_unos
from questions_m1 import nivo
from seed_music import NASLOVI
from validation import provera_pragova, provera_progresije

PRONADI = "Da pronadem tabulaturu (pesma, riff, vezba)"
GENERISI = "Da dobijem tabulaturu za akord ili progresiju"
PRETVORI = "Da pretvorim svoj prstored u tabulaturu"

PO_NAZIVU = "Po nazivu ili izvodacu"
PO_AKORDIMA = "Prema akordima koje znam"
PO_ZANRU = "Prema zanru i tezini"


def pronadi_naslove(trazeno):
    """Naslovi iz biblioteke tabulatura koji sadrze uneti tekst."""
    trazeno = bez_kvacica(trazeno.strip())
    return [naslov for naslov in NASLOVI if trazeno in bez_kvacica(naslov)]


def posle_naziva(trazeno, odgovori):
    """Za izvodaca se trazi po stilu, jer su u biblioteci sopstvene vezbe."""
    if imenik.prepoznaj(trazeno) or not pronadi_naslove(trazeno):
        return "P64"
    return "P62a"


def zanr_za_filter(odgovori):
    """Zanr izvodaca iz P62, a ako ga nema, zanr iz modula M1."""
    uzori = imenik.prepoznaj(odgovori.get("P62", ""))
    return uzori[0].zanr if uzori else zanr(odgovori)


def tezina_prema_nivou(odgovori):
    """Podrazumevana tezina prema nivou iz M1, ako je taj modul zavrsen."""
    return {1: 2, 2: 5, 3: 9}.get(nivo(odgovori))


PITANJA_M6 = {
    "P60": {
        "tip": "radio",
        "tekst": "Sta zelite da uradite?",
        "zasto": "Od izbora zavisi da li se tabulatura trazi ili pravi.",
        "opcije": [PRONADI, GENERISI, PRETVORI],
        "sledece": lambda a, o: {
            PRONADI: "P61", GENERISI: "P65", PRETVORI: "P66",
        }[a],
    },

    # Grana: trazenje
    "P61": {
        "tip": "radio",
        "tekst": "Kako zelite da trazite?",
        "zasto": "Svaki nacin pretrage trazi druge podatke.",
        "opcije": [PO_NAZIVU, PO_AKORDIMA, PO_ZANRU],
        "sledece": lambda a, o: {
            PO_NAZIVU: "P62", PO_AKORDIMA: "P63", PO_ZANRU: "P64",
        }[a],
    },
    "P62": {
        "tip": "text",
        "tekst": "Unesite naziv ili izvodaca.",
        "zasto": "Za izvodaca se trazi tabulatura u tom stilu, prema zanru i "
                 "osobinama. Ako nema ni naslova ni izvodaca, trazi se po tezini "
                 "i zanru.",
        "obavezno": True,
        "predlozi": lambda o: NASLOVI + imenik.nazivi,
        "opis": imenik.opisi,
        "sledece": posle_naziva,
        "ciljevi": "P62a,P64",
    },
    "P62a": {
        "tip": "radio",
        "tekst": "Izaberite medu ponudenim rezultatima.",
        "zasto": "Vise tabulatura moze da odgovara unetom tekstu.",
        "opcije": lambda o: pronadi_naslove(o["P62"]),
        "sledece": "P64",
    },
    "P63": {
        "tip": "checkbox",
        "tekst": "Oznacite akorde koje znate.",
        "zasto": "Traze se tabulature koje sadrze samo te akorde.",
        "opcije": AKORDI,
        "sledece": "P64",
    },
    "P64": {
        "tip": "slider",
        "tekst": "Koliko tesku tabulaturu zelite?",
        "zasto": "Ako je nivo sviranja poznat iz modula M1, tezina je vec "
                 "predlozena.",
        "min": 1,
        "max": 10,
        "podrazumevano": tezina_prema_nivou,
        # Kada je tabulatura vec izabrana po nazivu, filteri mogu da se preskoce.
        "preskok": lambda o: "P67" if "P62a" in o else None,
        "sledece": "P64a",
    },
    "P64a": {
        "tip": "checkbox",
        "tekst": "Koju vrstu?",
        "zasto": "Suzava izbor na vrstu tabulature koja vam treba.",
        "opcije": ["Pesma", "Riff", "Vezba", "Solo"],
        "sledece": "P64b",
    },
    "P64b": {
        "tip": "combo",
        "tekst": "Koji zanr?",
        "zasto": "Predlozen je zanr izvodaca iz P62 ili zanr iz modula M1.",
        "opcije": ZANROVI,
        "podrazumevano": zanr_za_filter,
        "sledece": "P67",
    },

    # Grana: generisanje
    "P65": {
        "tip": "text",
        "tekst": "Unesite akord ili progresiju (npr. Em C G D).",
        "zasto": "Za ove akorde se pravi tabulatura.",
        "obavezno": True,
        "provera": provera_progresije,
        "sledece": "P65a",
    },
    "P65a": {
        "tip": "radio",
        "tekst": "Koji obrazac sviranja?",
        "zasto": "Obrazac odreduje raspored tonova u tabulaturi.",
        "opcije": [
            "Strum (vertikalna tabulatura)", "Prebiranje", "Bas + akord (folk)",
        ],
        "sledece": "P65b",
    },
    "P65b": {
        "tip": "radio",
        "tekst": "Koji takt?",
        "zasto": "Takt odreduje broj udaraca u jednom taktu tabulature.",
        "opcije": ["4/4", "3/4 (valcer)", "6/8"],
        "sledece": "P65c",
    },
    "P65c": {
        "tip": "slider",
        "tekst": "Koji tempo?",
        "zasto": "Tempo se upisuje uz tabulaturu.",
        "min": 50,
        "max": 160,
        "jedinica": "bpm",
        "sledece": "P65d",
    },
    "P65d": {
        "tip": "slider",
        "tekst": "Koliko puta se progresija ponavlja?",
        "zasto": "Odreduje duzinu tabulature.",
        "min": 1,
        "max": 8,
        "sledece": "P67",
    },

    # Grana: pretvaranje prstoreda
    "P66": {
        "tip": "combo_grupa",
        "tekst": "Unesite prag po zici.",
        "zasto": "Iz pragova se pravi tabulatura. X znaci da se zica ne svira, "
                 "a 0 da je otvorena.",
        "stavke": zice_za_unos(),
        "podrazumevano": [UTISANA] * 6,
        "provera": provera_pragova,
        "sledece": "P66a",
    },
    "P66a": {
        "tip": "radio",
        "tekst": "Koji format?",
        "zasto": "Isti hvat moze da se zapise kao akord ili kao prebiranje.",
        "opcije": [
            "Vertikalno (akord)", "Horizontalno (prebiranje od najdublje zice)",
        ],
        "sledece": "P67",
    },

    # Zajednicki zavrsetak
    "P67": {
        "tip": "radio",
        "tekst": "Zelite li da transponujete tabulaturu?",
        "zasto": "Tabulatura moze da se prebaci u drugi tonalitet.",
        "opcije": DA_NE,
        "sledece": lambda a, o: "P67a" if a == DA else "P68",
    },
    "P67a": {
        "tip": "slider",
        "tekst": "Za koliko polutonova?",
        "zasto": "Negativna vrednost spusta, a pozitivna podize tabulaturu.",
        "min": -6,
        "max": 6,
        "sledece": "P68",
    },
    "P68": {
        "tip": "checkbox",
        "tekst": "Sta da uradim sa rezultatom?",
        "zasto": "Mozete da izaberete vise od jedne mogucnosti.",
        "opcije": ["Prikazi", "Izvezi u TXT", "Izvezi u PDF", "Dodaj u omiljene"],
        "sledece": "P69",
    },
    "P69": {
        "tip": "slider",
        "tekst": "Ocenite tezinu tabulature.",
        "zasto": "Vasa ocena pomaze da se tezina bolje proceni.",
        "min": 1,
        "max": 10,
        "sledece": KRAJ,
    },
}

M6 = {
    "naziv": "M6 \u00b7 Biblioteka i generator tabulatura",
    "opcija": "Trazim ili zelim tabulaturu",
    "prvo": "P60",
    "najduze": 11,
    "pitanja": PITANJA_M6,
}
