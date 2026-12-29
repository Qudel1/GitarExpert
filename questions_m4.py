"""Modul M4: dijagnostika problema (dokumentacija, poglavlje 4.6)."""

import re

from common import DA_NE, KRAJ, bez_kvacica
from music import AKORDI
from validation import provera_celog_broja, provera_liste_akorda, provera_razlicitih

ZUJANJE = "Zujanje ili prigusen zvuk"
BOL = "Bol u prstima ili ruci"
PRELAZI = "Tesko menjam akorde"
BARRE = "Barre ne zvuci cisto"
STIM = "Gitara zvuci fals"
RITAM = "Ne drzim ritam"

JEDNA_ZICA = "Jedna zica"
VISE_ZICA = "Vise zica"
ZICE = ["Zica 6 (E)", "Zica 5 (A)", "Zica 4 (D)", "Zica 3 (G)", "Zica 2 (B)",
        "Zica 1 (e)"]

# Kljucne reci iz opisa problema (P40a) i problem koji se zbog njih predlaze.
KLJUCNE_RECI = [
    (r"barre|ne zvuci cisto", BARRE),
    (r"zuj|prigus", ZUJANJE),
    (r"\bbol(i|e|ovi|ova)?\b", BOL),
    (r"menja|prelaz", PRELAZI),
    (r"\bfal[si]|\bstim|nastim|rastim", STIM),
    (r"ritam|ritm|metronom", RITAM),
]


def predlozen_problem(odgovori):
    """Predlog odgovora na P40 prema opisu iz P40a; korisnik ga potvrduje."""
    opis = bez_kvacica(odgovori.get("P40a", ""))
    for sablon, problem in KLJUCNE_RECI:
        if re.search(sablon, opis):
            return problem
    return None


PITANJA_M4 = {
    "P40a": {
        "tip": "text",
        "tekst": "Opisite problem svojim recima (opciono).",
        "zasto": "Prema kljucnim recima se unapred predlaze glavni problem.",
        "sledece": "P40b",
    },
    "P40b": {
        "tip": "slider",
        "tekst": "Koliko vas problem ometa?",
        "zasto": "Kod ocene 8 ili vise dobro je potraziti i nastavnika.",
        "min": 1,
        "max": 10,
        "sledece": "P40",
    },
    "P40": {
        "tip": "radio",
        "tekst": "Sta je glavni problem?",
        "zasto": "Svaki problem ima svoja dalja pitanja.",
        "opcije": [ZUJANJE, BOL, PRELAZI, BARRE, STIM, RITAM],
        "podrazumevano": predlozen_problem,
        "sledece": lambda a, o: {
            ZUJANJE: "P41", BOL: "P44", PRELAZI: "P46",
            BARRE: "P48", STIM: "P49", RITAM: "P401",
        }[a],
    },

    # Grana: zujanje
    "P41": {
        "tip": "radio",
        "tekst": "Da li je problem na jednoj zici ili na vise?",
        "zasto": "Kod vise zica prst cesto dodiruje susednu zicu.",
        "opcije": [JEDNA_ZICA, VISE_ZICA],
        "sledece": "P41a",
    },
    "P41a": {
        "tip": "checkbox",
        "tekst": "Koje zice zuje ili su prigusene?",
        "zasto": "Od zice zavisi koji prst i koji hvat treba proveriti.",
        "opcije": ZICE,
        # Broj oznacenih zica mora da se slaze sa odgovorom na P41.
        "min_izbora": lambda o: 1 if o["P41"] == JEDNA_ZICA else 2,
        "max_izbora": lambda o: 1 if o["P41"] == JEDNA_ZICA else None,
        "sledece": lambda a, o: "P42" if len(a) == 1 else "P43",
        "ciljevi": "P42,P43",
    },
    "P42": {
        "tip": "radio",
        "tekst": "Pritiskate li zicu neposredno uz prag?",
        "zasto": "Pritisak daleko od praga je najcesci uzrok zujanja (R13).",
        "opcije": DA_NE,
        "sledece": "P42a",
    },
    "P42a": {
        "tip": "radio",
        "tekst": "Kojim prstom pritiskate tu zicu?",
        "zasto": "Mali prst je najslabiji i cesto trazi posebnu vezbu.",
        "opcije": ["Kaziprst", "Srednji", "Domali", "Mali"],
        "sledece": "P43",
    },
    "P43": {
        "tip": "radio",
        "tekst": "Javlja li se problem na svim akordima?",
        "zasto": "Ako se javlja svuda, uzrok su verovatnije zice ili gitara.",
        "opcije": ["Na svim akordima", "Samo na odredenim"],
        "sledece": lambda a, o: "P43b" if a == "Na svim akordima" else "P43a",
    },
    "P43a": {
        "tip": "checkbox",
        "tekst": "Na kojim akordima?",
        "zasto": "Po akordima se vidi koji hvat pravi problem.",
        "opcije": AKORDI,
        "dopuna": "Drugi akordi (npr. Am7 Dsus4)",
        "provera": provera_liste_akorda,
        "sledece": "P43b",
    },
    "P43b": {
        "tip": "radio",
        "tekst": "Kada ste poslednji put menjali zice?",
        "zasto": "Stare zice zuje, zvuce tupo i tesko drze stim.",
        "opcije": [
            "Pre manje od mesec dana",
            "Pre 1-6 meseci",
            "Pre vise od 6 meseci",
            "Nikada ili ne znam",
        ],
        "sledece": KRAJ,
    },

    # Grana: bol
    "P44": {
        "tip": "slider",
        "tekst": "Koliko minuta vezbate u komadu?",
        "zasto": "Sesije duze od 30 minuta bez pauze cesto izazivaju bol (R14).",
        "min": 5,
        "max": 120,
        "jedinica": "min",
        "sledece": "P45",
    },
    "P45": {
        "tip": "radio",
        "tekst": "Boli li i kada ne svirate?",
        "zasto": "Bol u mirovanju je znak da treba prekinuti vezbanje.",
        "opcije": DA_NE,
        "sledece": "P45a",
    },
    "P45a": {
        "tip": "checkbox",
        "tekst": "Gde je bol?",
        "zasto": "Bol u vrhovima prstiju je uobicajen, a u zglobu nije.",
        "opcije": ["Vrhovi prstiju", "Zglob", "Podlaktica", "Rame"],
        "sledece": "P45b",
    },
    "P45b": {
        "tip": "text",
        "tekst": "Koliko dana bol traje?",
        "zasto": "Bol koji traje duze od 3 dana ne treba zanemariti.",
        "obavezno": True,
        "provera": provera_celog_broja,
        "sledece": KRAJ,
    },

    # Grana: prelazi izmedu akorda
    "P46": {
        "tip": "combo_grupa",
        "tekst": "Koji par akorda pravi problem?",
        "zasto": "Od para akorda zavisi koliko se prsti pomeraju.",
        "stavke": [("Iz akorda", AKORDI), ("U akord", AKORDI)],
        "provera": provera_razlicitih,
        "sledece": "P47",
    },
    "P47": {
        "tip": "radio",
        "tekst": "Imaju li akordi zajednicki prst (sidro)?",
        "zasto": "Prst koji ostaje na mestu olaksava prelaz.",
        "opcije": DA_NE,
        "sledece": "P47a",
    },
    "P47a": {
        "tip": "slider",
        "tekst": "Koliko brzo ih menjate?",
        "zasto": "Od brzine zavisi od kog tempa treba poceti vezbu.",
        "min": 1,
        "max": 10,
        "sledece": "P47b",
    },
    "P47b": {
        "tip": "slider",
        "tekst": "Koliko dana nedeljno vezbate?",
        "zasto": "Kratko i cesto vezbanje daje bolji rezultat od retkog.",
        "min": 0,
        "max": 7,
        "sledece": KRAJ,
    },

    # Grana: barre
    "P48": {
        "tip": "radio",
        "tekst": "Zvuce li svi tonovi barre akorda?",
        "zasto": "Razlikuje se problem jednog prsta od problema celog hvata.",
        "opcije": ["Neki ne zvuce", "Nijedan ne zvuci cisto"],
        "sledece": "P48a",
    },
    "P48a": {
        "tip": "checkbox",
        "tekst": "Koje zice ne zvuce?",
        "zasto": "Po zicama se vidi koji deo kaziprsta ne pritiska dovoljno.",
        "opcije": ZICE,
        "sledece": "P48b",
    },
    "P48b": {
        "tip": "slider",
        "tekst": "Na kom pragu je barre?",
        "zasto": "Barre je najtezi na prvim pragovima, blizu glave gitare.",
        "min": 1,
        "max": 12,
        "sledece": KRAJ,
    },

    # Grana: stim i intonacija
    "P49": {
        "tip": "radio",
        "tekst": "Da li je problem na svim zicama?",
        "zasto": "Jedna losa zica se menja, a problem na svima je do gitare.",
        "opcije": DA_NE,
        "sledece": "P49a",
    },
    "P49a": {
        "tip": "radio",
        "tekst": "Na kojim pragovima je problem?",
        "zasto": "Greska na visokim pragovima ukazuje na losu intonaciju.",
        "opcije": ["Niski pragovi", "Visoki pragovi", "Svuda"],
        "sledece": "P43b",
    },

    # Grana: ritam
    "P401": {
        "tip": "radio",
        "tekst": "Svirate li uz metronom?",
        "zasto": "Metronom je osnovna pomoc za stabilan ritam.",
        "opcije": DA_NE,
        "sledece": "P402",
    },
    "P402": {
        "tip": "slider",
        "tekst": "Pri kom tempu nastaju greske?",
        "zasto": "Vezba pocinje sporije od tempa na kome nastaju greske.",
        "min": 40,
        "max": 200,
        "jedinica": "bpm",
        "sledece": "P47b",
    },
}

M4 = {
    "naziv": "M4 \u00b7 Dijagnostika problema",
    "opcija": "Imam problem pri sviranju",
    "prvo": "P40a",
    "najduze": 10,
    "pitanja": PITANJA_M4,
}
