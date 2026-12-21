"""
Pitanja sistema i grananje.

Svako pitanje je jedan recnik (dict) sa poljima:
    id      - oznaka pitanja (P0, P1, P1a, ...) kao u dokumentaciji
    modul   - kom modulu pripada
    tip     - vrsta unosa: radio, slider, checkbox, combo, text
    tekst   - tekst pitanja
    zasto   - objasnjenje "Zasto pitamo?" (WHY)
    opcije  - ponudeni odgovori (za radio, checkbox, combo)
    min/max - granice klizaca
    sledece - funkcija koja na osnovu odgovora vraca oznaku sledeceg
              pitanja (ili KRAJ kada nema vise pitanja)

Grananje je zapisano kao podatak, pa se kasnije lako prebacuje u SQLite
tabele questions i answers (poglavlje 7.3 dokumentacije).
"""

KRAJ = "KRAJ"

PITANJA = {
    "P0": {
        "modul": "Pocetak",
        "tip": "radio",
        "tekst": "Sta zelite da uradite?",
        "zasto": "Od ovog izbora zavisi koji modul sistema se pokrece.",
        "opcije": [
            "Zelim akorde za svoju pesmu ili stil",
            "Sviram akord, a ne znam kako se zove",
            "Treba mi pesma u drugom tonalitetu ili kapo",
            "Imam problem pri sviranju",
            "Zelim plan ucenja",
            "Trazim ili zelim tabulaturu",
        ],
        # Samo prvi modul (M1) je za sada u demo verziji.
        "sledece": lambda a: "P1",
    },
    "P1": {
        "modul": "M1 · Preporuka akorda i progresija",
        "tip": "radio",
        "tekst": "Koliko dugo svirate gitaru?",
        "zasto": "Pocetnicima se preporucuju laksi akordi (pravilo R1).",
        "opcije": [
            "Manje od 6 meseci",
            "Od 6 meseci do 2 godine",
            "Vise od 2 godine",
            "Ne znam",
        ],
        "sledece": lambda a: "P1a",
    },
    "P1a": {
        "modul": "M1 · Preporuka akorda i progresija",
        "tip": "slider",
        "tekst": "Kako ocenjujete svoje znanje sviranja?",
        "zasto": "Ocena se poredi sa prethodnim odgovorom, a uzima se niza vrednost.",
        "min": 1,
        "max": 10,
        "sledece": lambda a: "P1b",
    },
    "P1b": {
        "modul": "M1 · Preporuka akorda i progresija",
        "tip": "checkbox",
        "tekst": "Koje tehnike vec znate?",
        "zasto": "Ako znate barre akorde, oni se mogu ukljuciti u preporuku.",
        "opcije": [
            "Barre akordi",
            "Prebiranje",
            "Power chord",
            "Hammer-on / pull-off",
            "Bend",
            "Palm mute",
            "Nista od navedenog",
        ],
        "sledece": lambda a: "P2",
    },
    "P2": {
        "modul": "M1 · Preporuka akorda i progresija",
        "tip": "radio",
        "tekst": "Na kakvoj gitari svirate?",
        "zasto": "Klasicna gitara ima najlonske zice i siri vrat (pravilo R11).",
        "opcije": ["Akusticna", "Elektricna", "Klasicna"],
        "sledece": lambda a: "P3",
    },
    "P3": {
        "modul": "M1 · Preporuka akorda i progresija",
        "tip": "radio",
        "tekst": "Koji zanr zelite?",
        "zasto": "Zanr odreduje vrstu akorda i dalja pitanja.",
        "opcije": [
            "Pop / rok",
            "Folk / country",
            "Blues",
            "Dzez",
            "Metal / punk",
            "Klasicna / fingerstyle",
        ],
        # Ovde se tok grana: blues, dzez i metal imaju svoje potpitanje.
        "sledece": lambda a: {
            "Blues": "P3b",
            "Dzez": "P3c",
            "Metal / punk": "P3d",
        }.get(a, "P3a"),
    },
    "P3a": {
        "modul": "M1 · Preporuka akorda i progresija",
        "tip": "text",
        "tekst": "Navedite izvodaca ili pesmu po kojoj se ugledate (opciono).",
        "zasto": "Ako je pesma u bazi, sistem sam popunjava zanr i tonalitet.",
        "sledece": lambda a: "P4",
    },
    "P3b": {
        "modul": "M1 · Preporuka akorda i progresija",
        "tip": "combo",
        "tekst": "Koju formu bluesa zelite?",
        "zasto": "Blues ima fiksne forme, pa se one biraju umesto slobodne progresije.",
        "opcije": [
            "12-taktni (I–IV–V)",
            "8-taktni",
            "Blues u molu (i–iv–v)",
            "Shuffle ritam",
        ],
        "sledece": lambda a: "P4",
    },
    "P3c": {
        "modul": "M1 · Preporuka akorda i progresija",
        "tip": "slider",
        "tekst": "Koliko slozenu harmoniju zelite?",
        "zasto": "Nize vrednosti znace samo septakorde, vise vrednosti prosireni akordi.",
        "min": 1,
        "max": 10,
        "sledece": lambda a: "P4",
    },
    "P3d": {
        "modul": "M1 · Preporuka akorda i progresija",
        "tip": "radio",
        "tekst": "Kakav zvuk trazite?",
        "zasto": "Za metal i punk se prvenstveno koriste power chord progresije (R4).",
        "opcije": [
            "Power chord progresije",
            "Otvoreni akordi sa distorzijom",
            "Spusten stim (Drop D)",
        ],
        "sledece": lambda a: "P4",
    },
    "P4": {
        "modul": "M1 · Preporuka akorda i progresija",
        "tip": "checkbox",
        "tekst": "Kakvo raspolozenje zelite? (najvise dva)",
        "zasto": "Raspolozenje utice na izbor molskih ili durskih akorda (R7, R8, R9).",
        "opcije": ["Vedro", "Tuzno", "Napeto", "Nostalgicno", "Energicno"],
        "max_izbora": 2,
        "sledece": lambda a: "P4a",
    },
    "P4a": {
        "modul": "M1 · Preporuka akorda i progresija",
        "tip": "slider",
        "tekst": "Koliko energije treba pesmi?",
        "zasto": "Mirne pesme se prebiraju, a energicne sviraju strumom.",
        "min": 1,
        "max": 10,
        "sledece": lambda a: KRAJ,
    },
}
