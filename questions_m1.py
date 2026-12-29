"""Modul M1: preporuka akorda i progresija (dokumentacija, poglavlje 4.3)."""

from artists import imenik, zanr
from common import DA, DA_NE, KRAJ, NE, NE_ZNAM, NISTA, ZANROVI
from music import TONALITETI

BARRE = "Barre akordi"
PRIORITETI = [
    "Lakoca sviranja",
    "Odgovarajuci zvuk",
    "Brzo menjanje akorda",
    "Raznovrsnost",
]


def nivo(odgovori):
    """Nivo sviraca (1-3) iz P1, P1a i P1b. Kada se odgovori ne slazu, uzima
    se nizi. Vraca None ako modul M1 nije raden."""
    if "P1" not in odgovori or "P1a" not in odgovori:
        return None
    if NISTA in odgovori.get("P1b", []):
        return 1
    po_iskustvu = {"Od 6 meseci do 2 godine": 2, "Vise od 2 godine": 3}
    ocena = odgovori["P1a"]
    po_oceni = 1 if ocena <= 3 else 2 if ocena <= 7 else 3
    return min(po_iskustvu.get(odgovori["P1"], 1), po_oceni)


def barre_pitanje(odgovori):
    """P6 se preskace ako je u P1b vec oznaceno da korisnik zna barre."""
    return "P6a" if BARRE in odgovori["P1b"] else "P6"


def posle_tempa(odgovori):
    """P8 se preskace za dzez i metal / punk, a kod pocetnika se postavlja
    samo za pop i folk."""
    izabran = zanr(odgovori)
    if izabran in ("Dzez", "Metal / punk"):
        return "P9"
    if nivo(odgovori) == 1 and izabran not in ("Pop / rok", "Folk / country"):
        return "P9"
    return "P8"


PITANJA_M1 = {
    "P1": {
        "tip": "radio",
        "tekst": "Koliko dugo svirate gitaru?",
        "zasto": "Pocetnicima se preporucuju laksi akordi (pravilo R1).",
        "opcije": [
            "Manje od 6 meseci",
            "Od 6 meseci do 2 godine",
            "Vise od 2 godine",
            NE_ZNAM,
        ],
        "sledece": "P1a",
    },
    "P1a": {
        "tip": "slider",
        "tekst": "Kako ocenjujete svoje znanje sviranja?",
        "zasto": "Ocena se poredi sa prethodnim odgovorom, a uzima se niza "
                 "vrednost.",
        "min": 1,
        "max": 10,
        "sledece": "P1b",
    },
    "P1b": {
        "tip": "checkbox",
        "tekst": "Koje tehnike vec znate?",
        "zasto": "Ako znate barre akorde, oni se mogu ukljuciti u preporuku.",
        "opcije": [
            BARRE,
            "Prebiranje",
            "Power chord",
            "Hammer-on / pull-off",
            "Bend",
            "Palm mute",
            NISTA,
        ],
        "iskljucive": [NISTA],
        "sledece": "P2",
    },
    "P2": {
        "tip": "radio",
        "tekst": "Na kakvoj gitari svirate?",
        "zasto": "Klasicna gitara ima najlonske zice i siri vrat (pravilo R11).",
        "opcije": ["Akusticna", "Elektricna", "Klasicna"],
        # Elektricna gitara uvek ima celicne zice, pa se P2a preskace.
        "sledece": lambda a, o: "P3" if a == "Elektricna" else "P2a",
    },
    "P2a": {
        "tip": "combo",
        "tekst": "Koje zice imate?",
        "zasto": "Celicne zice su pocetnicima teze za siroke hvatove, a "
                 "najlonske su blaze za prste.",
        "opcije": ["Celicne", "Najlonske", NE_ZNAM],
        "sledece": "P3",
    },
    "P3": {
        "tip": "radio",
        "tekst": "Koji zanr zelite?",
        "zasto": "Zanr odreduje vrstu akorda i dalja pitanja.",
        "opcije": ZANROVI,
        "sledece": lambda a, o: {
            "Blues": "P3b",
            "Dzez": "P3c",
            "Metal / punk": "P3d",
        }.get(a, "P3a"),
    },
    "P3a": {
        "tip": "text",
        "tekst": "Navedite izvodaca ili pesmu po kojoj se ugledate (opciono).",
        "zasto": "Zanr se popunjava prema izvodacu, a osobine izvodaca podizu "
                 "izvesnost odgovarajucih akorda. Vise izvodaca odvojite zarezom.",
        "predlozi": lambda o: imenik.nazivi,
        "predlozi_zarezom": True,
        "opis": imenik.opisi,
        "sledece": "P4",
    },
    "P3b": {
        "tip": "radio",
        "tekst": "Koju formu bluesa zelite?",
        "zasto": "Blues ima fiksne forme, pa se one biraju umesto slobodne "
                 "progresije.",
        "opcije": [
            "12-taktni (I-IV-V)",
            "8-taktni",
            "Blues u molu (i-iv-v)",
            "Shuffle ritam",
        ],
        "sledece": "P5",
    },
    "P3c": {
        "tip": "slider",
        "tekst": "Koliko slozenu harmoniju zelite?",
        "zasto": "Nize vrednosti znace samo septakorde, a vise vrednosti "
                 "zamene i prosirene akorde.",
        "min": 1,
        "max": 10,
        "sledece": "P5",
    },
    "P3d": {
        "tip": "radio",
        "tekst": "Kakav zvuk trazite?",
        "zasto": "Za metal i punk se prvenstveno koriste power chord "
                 "progresije (R4).",
        "opcije": [
            "Power chord progresije",
            "Otvoreni akordi sa distorzijom",
            "Spusten stim (Drop D)",
        ],
        "sledece": "P5",
    },
    "P4": {
        "tip": "checkbox",
        "tekst": "Kakvo raspolozenje zelite? (najvise dva)",
        "zasto": "Raspolozenje utice na izbor molskih ili durskih akorda "
                 "(R7, R8, R9).",
        "opcije": ["Vedro", "Tuzno", "Napeto", "Nostalgicno", "Energicno"],
        "max_izbora": 2,
        "sledece": "P4a",
    },
    "P4a": {
        "tip": "slider",
        "tekst": "Koliko energije treba pesmi?",
        "zasto": "Mirne pesme se prebiraju, a energicne sviraju strumom.",
        "min": 1,
        "max": 10,
        "sledece": "P5",
    },
    "P5": {
        "tip": "radio",
        "tekst": "Znate li u kom tonalitetu zelite da svirate?",
        "zasto": "Ako tonalitet nije poznat, bira se prema vasem glasu.",
        "opcije": DA_NE,
        "sledece": lambda a, o: "P5a" if a == DA else "P5b",
    },
    "P5a": {
        "tip": "combo",
        "tekst": "Izaberite tonalitet.",
        "zasto": "Tonalitet odreduje koji akordi ulaze u progresiju.",
        "opcije": TONALITETI,
        "sledece": lambda a, o: barre_pitanje(o),
        "ciljevi": "P6,P6a",
    },
    "P5b": {
        "tip": "radio",
        "tekst": "Koji je vas glasovni opseg?",
        "zasto": "Nizim i visim glasovima odgovaraju razliciti tonaliteti "
                 "(R12).",
        "opcije": ["Nizak", "Srednji", "Visok", "Ne pevam"],
        "sledece": lambda a, o: barre_pitanje(o) if a == "Ne pevam" else "P5c",
        "ciljevi": lambda a: "P6,P6a" if a == "Ne pevam" else "P5c",
    },
    "P5c": {
        "tip": "slider",
        "tekst": "Koliko lako pevate vise tonove?",
        "zasto": "Nize vrednosti pomeraju izbor ka nizim tonalitetima, a vise "
                 "ka visim (R12).",
        "min": 1,
        "max": 10,
        "sledece": lambda a, o: barre_pitanje(o),
        "ciljevi": "P6,P6a",
    },
    "P6": {
        "tip": "radio",
        "tekst": "Mozete li da svirate barre akorde (F, Bm)?",
        "zasto": "Ako ne mozete, akordi sa barre hvatom se iskljucuju (R2).",
        "opcije": [DA, "Delimicno", NE],
        "sledece": "P6a",
    },
    "P6a": {
        "tip": "radio",
        "tekst": "Kolika je vasa saka?",
        "zasto": "Za manju saku se izbegavaju hvatovi sirokog raspona (R10).",
        "opcije": [
            "Mala (raspon do 3 praga)",
            "Srednja (raspon do 4 praga)",
            "Velika (raspon do 5 pragova)",
        ],
        "sledece": "P6b",
    },
    "P6b": {
        "tip": "slider",
        "tekst": "Koliko vam je lako da rasirite prste?",
        "zasto": "Vazi manji raspon iz ovog i prethodnog odgovora.",
        "min": 1,
        "max": 10,
        "sledece": "P6c",
    },
    "P6c": {
        "tip": "checkbox",
        "tekst": "Dodatna podesavanja",
        "zasto": "Prikaz i izbor akorda se prilagodavaju vasim potrebama.",
        "opcije": [
            "Levoruki prikaz dijagrama",
            "Izbegavati barre zbog bola u ruci",
            "Najvise 3 prsta po akordu",
            NISTA,
        ],
        "iskljucive": [NISTA],
        "sledece": "P7",
    },
    "P7": {
        "tip": "radio",
        "tekst": "Koliko akorda zelite u progresiji?",
        "zasto": "Od broja akorda zavisi koje progresije dolaze u obzir.",
        "opcije": ["3 akorda", "4 akorda", "5-8 akorda"],
        "sledece": lambda a, o: "P7a" if a == "5-8 akorda" else "P7b",
    },
    "P7a": {
        "tip": "slider",
        "tekst": "Tacan broj akorda?",
        "zasto": "Duze progresije se sastavljaju od tacno zadatog broja akorda.",
        "min": 5,
        "max": 8,
        "sledece": "P7b",
    },
    "P7b": {
        "tip": "slider",
        "tekst": "Koliki je priblizan tempo pesme?",
        "zasto": "Kod brzih pesama (preko 120 bpm) vazniji su laki prelazi "
                 "izmedu akorda.",
        "min": 60,
        "max": 180,
        "jedinica": "bpm",
        "sledece": lambda a, o: posle_tempa(o),
        "ciljevi": "P8,P9",
    },
    "P8": {
        "tip": "checkbox",
        "tekst": "Koje vrste akorda zelite?",
        "zasto": "Dodatne vrste akorda menjaju boju zvuka progresije.",
        "opcije": [
            "sus2 / sus4",
            "add9",
            "maj7",
            "Dominantni septakord",
            "Samo trozvuci",
            NE_ZNAM,
        ],
        "iskljucive": ["Samo trozvuci", NE_ZNAM],
        "sledece": "P9",
    },
    "P9": {
        "tip": "rang",
        "tekst": "Rangirajte sta vam je najvaznije.",
        "zasto": "Redosled daje tezine 4, 3, 2 i 1 pri oceni progresija.",
        "opcije": PRIORITETI,
        "sledece": "P10",
    },
    "P10": {
        "tip": "radio",
        "tekst": "Zelite li ritmicki predlog?",
        "zasto": "Uz progresiju moze da se predlozi i nacin sviranja.",
        "opcije": DA_NE,
        "sledece": lambda a, o: "P10a" if a == DA else KRAJ,
    },
    "P10a": {
        "tip": "combo",
        "tekst": "Koji ritam?",
        "zasto": "Ritam odreduje obrazac sviranja desne ruke.",
        "opcije": [
            "4/4 strum",
            "3/4 valcer",
            "6/8",
            "Prebiranje",
            "Bez preferencije",
        ],
        "sledece": KRAJ,
    },
}

M1 = {
    "naziv": "M1 \u00b7 Preporuka akorda i progresija",
    "opcija": "Zelim akorde za svoju pesmu ili stil",
    "prvo": "P1",
    "najduze": 23,
    "pitanja": PITANJA_M1,
}
