"""Modul M2: identifikacija akorda (dokumentacija, poglavlje 4.4)."""

from common import DA, DA_NE, KRAJ, NE, NE_ZNAM, svi_odgovori
from music import (
    NAZIVI_AKORDA, STANDARDNI_STIM, STIMOVI, TONALITETI, TONOVI_ZA_IZBOR, UTISANA,
    broj_razlicitih_tonova, najdublji_ton, zice_za_unos,
)
from validation import provera_akorda, provera_pragova

NA_VRATU = "Pozicije prstiju na vratu"
IZBOR_TONOVA = "Izbor tonova"
PO_NAZIVU = "Ukucacu naziv akorda"
PRSTORED = "Prstored"
POLOZAJI = ["Otvoreni oblik", "Barre oblik", "Bilo koji"]


def preostali_polozaji(odgovori):
    """Polozaji koji jos nisu izabrani (P29 vraca na P26 sa drugim)."""
    izabrani = svi_odgovori(odgovori, "P26")
    return [polozaj for polozaj in POLOZAJI if polozaj not in izabrani]


def tekst_polozaja(odgovori):
    if svi_odgovori(odgovori, "P26"):
        return "U kom polozaju zelite sledeci prstored?"
    return "U kom polozaju zelite prstored?"


def posle_unosa_pragova(pragovi, odgovori):
    """Jedan ton ili interval (power chord) odmah vode na izlaz iz modula."""
    if broj_razlicitih_tonova(pragovi, odgovori["P20a"]) < 3:
        return KRAJ
    return "P22"


PITANJA_M2 = {
    "P20": {
        "tip": "radio",
        "tekst": "Kako zelite da unesete akord?",
        "zasto": "Od nacina unosa zavisi koje pitanje sledi.",
        "opcije": [NA_VRATU, IZBOR_TONOVA, PO_NAZIVU],
        "sledece": "P20a",
    },
    "P20a": {
        "tip": "combo",
        "tekst": "Koji stim koristite?",
        "zasto": "Isti prag daje drugi ton kada je zica drugacije nastimovana.",
        "opcije": list(STIMOVI),
        "podrazumevano": STANDARDNI_STIM,
        "sledece": lambda a, o: {
            NA_VRATU: "P21", IZBOR_TONOVA: "P25", PO_NAZIVU: "P27",
        }[o["P20"]],
        "ciljevi": "P21,P25,P27",
    },
    "P21": {
        "tip": "combo_grupa",
        "tekst": "Za svaku zicu (6 do 1) unesite prag (0-15) ili X.",
        "zasto": "Iz pragova se racunaju tonovi akorda. X znaci da se zica ne "
                 "svira, a 0 da je otvorena.",
        "stavke": lambda o: zice_za_unos(o["P20a"]),
        "podrazumevano": [UTISANA] * 6,
        "provera": provera_pragova,
        "sledece": posle_unosa_pragova,
        "ciljevi": "P22,KRAJ",
    },
    "P22": {
        # Dokumentacija: automatsko pitanje, bas se racuna iz unetih pragova.
        "tip": "auto",
        "tekst": "Koji je najdublji ton (bas)?",
        "racun": lambda o: najdublji_ton(o["P21"], o["P20a"]),
        "sledece": "P22a",
    },
    "P22a": {
        "tip": "radio",
        "tekst": "Da li je neki ton namerno izostavljen (npr. kvinta)?",
        "zasto": "Ako jeste, ton koji nedostaje manje utice na izbor naziva.",
        "opcije": [DA, NE, NE_ZNAM],
        "sledece": "P23",
    },
    "P23": {
        "tip": "radio",
        "tekst": "Isti tonovi mogu imati vise imena (npr. Am7 = C6). "
                 "Znate li tonalitet pesme?",
        "zasto": "Tonalitet pomaze da se izabere najverovatnije ime akorda.",
        "opcije": DA_NE,
        "sledece": lambda a, o: "P23a" if a == DA else "P24",
    },
    "P23a": {
        "tip": "combo",
        "tekst": "Izaberite tonalitet.",
        "zasto": "Prednost ima ime akorda koje pripada tom tonalitetu.",
        "opcije": TONALITETI,
        "sledece": "P24",
    },
    "P24": {
        "tip": "radio",
        "tekst": "Krstovi ili bemoli?",
        "zasto": "Isti ton moze da se napise na dva nacina, npr. C# i Db.",
        "opcije": ["Krstovi", "Bemoli", "Automatski prema tonalitetu"],
        "sledece": "P26",
    },
    "P25": {
        "tip": "checkbox",
        "tekst": "Oznacite tonove akorda.",
        "zasto": "Naziv akorda se odreduje iz skupa tonova koji ga cine.",
        "opcije": TONOVI_ZA_IZBOR,
        "sledece": "P25a",
    },
    "P25a": {
        "tip": "combo",
        "tekst": "Koji ton je najdublji (bas)?",
        "zasto": "Ako bas nije osnovni ton, rec je o inverziji (npr. C/E).",
        "opcije": lambda o: o["P25"],
        "sledece": "P23",
    },
    "P27": {
        "tip": "text",
        "tekst": "Ukucajte naziv akorda (npr. Am7, F#m, Cadd9).",
        "zasto": "Iz naziva se odreduju osnovni ton i tip akorda.",
        "obavezno": True,
        "predlozi": NAZIVI_AKORDA,
        "provera": provera_akorda,
        "sledece": "P27a",
    },
    "P27a": {
        "tip": "checkbox",
        "tekst": "Sta zelite da vidite?",
        "zasto": "Pitanje o polozaju se postavlja samo ako zelite prstored.",
        "opcije": ["Tonovi", "Intervali", PRSTORED, "Tezina", "Tabulatura"],
        "sledece": lambda a, o: "P26" if PRSTORED in a else KRAJ,
    },
    "P26": {
        "tip": "radio",
        "tekst": tekst_polozaja,
        "zasto": "Isti akord moze da se odsvira na vise mesta na vratu.",
        "opcije": preostali_polozaji,
        # Kada su svi polozaji izabrani, nema vise sta da se ponudi u P29.
        "sledece": lambda a, o: "P29" if preostali_polozaji(o) else "P28",
        "ciljevi": "P29,P28",
    },
    "P29": {
        "tip": "radio",
        "tekst": "Zelite li jos jedan prstored za isti akord (visi polozaj)?",
        "zasto": "Drugi polozaj je koristan za lakse prelaze i drugaciji zvuk.",
        "opcije": DA_NE,
        "sledece": lambda a, o: "P26" if a == DA else "P28",
    },
    "P28": {
        "tip": "slider",
        "tekst": "Koliko vam je ovaj akord tezak?",
        "zasto": "Vasa ocena pomaze da se tezina akorda bolje proceni.",
        "min": 1,
        "max": 10,
        "sledece": KRAJ,
    },
}

M2 = {
    "naziv": "M2 \u00b7 Identifikacija akorda",
    "opcija": "Sviram akord, a ne znam kako se zove",
    "prvo": "P20",
    "najduze": 13,
    "pitanja": PITANJA_M2,
}
