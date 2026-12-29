"""
Muzicka teorija: tonovi, tonaliteti, stimovi, tipovi akorda i transpozicija.

Tonovi se racunaju kao visinske klase 0-11 (C=0, C#=1, ... B=11), a zice i
note za pevanje kao MIDI brojevi (dokumentacija, poglavlje 3.1).
"""

import difflib
import re
from typing import NamedTuple

TONOVI = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]

TONOVI_ZA_IZBOR = [
    "C", "C# / Db", "D", "D# / Eb", "E", "F",
    "F# / Gb", "G", "G# / Ab", "A", "A# / Bb", "B",
]

TONALITETI = [
    f"{ton} dur"
    for ton in ("C", "Db", "D", "Eb", "E", "F", "F#", "G", "Ab", "A", "Bb", "B")
] + [
    f"{ton} mol"
    for ton in ("C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "Bb", "B")
]

# Note za opseg glasa, od najnize (C2) do najvise (C6).
NOTE = [f"{ton}{oktava}" for oktava in range(2, 6) for ton in TONOVI] + ["C6"]

# Akordi koji se nude u listama (poznati akordi, problemi, prelazi).
AKORDI = [
    "C", "D", "E", "F", "G", "A", "B", "Bb",
    "Am", "Bm", "Cm", "Dm", "Em", "Fm", "Gm", "F#m",
    "A7", "B7", "C7", "D7", "E7", "G7", "Cadd9", "Fmaj7",
]

# Stim: zice od najdublje (6) do najvise (1), ton i MIDI broj otvorene zice.
STANDARDNI_STIM = "Standardni (EADGBE)"
STIMOVI = {
    STANDARDNI_STIM: [
        ("E", 40), ("A", 45), ("D", 50), ("G", 55), ("B", 59), ("E", 64)],
    "Drop D (DADGBE)": [
        ("D", 38), ("A", 45), ("D", 50), ("G", 55), ("B", 59), ("E", 64)],
    "DADGAD": [
        ("D", 38), ("A", 45), ("D", 50), ("G", 55), ("A", 57), ("D", 62)],
    "Pola tona nize": [
        ("Eb", 39), ("Ab", 44), ("Db", 49), ("Gb", 54), ("Bb", 58), ("Eb", 63)],
    "Open G (DGDGBD)": [
        ("D", 38), ("G", 43), ("D", 50), ("G", 55), ("B", 59), ("D", 62)],
}

UTISANA = "X"
PRAGOVI = [UTISANA] + [str(prag) for prag in range(16)]

# Tip akorda: stepeni durske lestvice od kojih je sastavljen, stepeni koji smeju
# da se izostave (poglavlje 6.4), opis i karakter. Intervali se iz ovoga racunaju.
TIPOVI = {
    "": ("1 3 5", "", "Durski trozvuk", "vedar, stabilan"),
    "m": ("1 b3 5", "", "Molski trozvuk", "tuzan, ozbiljan"),
    "7": ("1 3 5 b7", "5", "Dominantni septakord",
          "bluzerski, vuce na razresenje"),
    "maj7": ("1 3 5 7", "5", "Veliki septakord", "topao, dzezi"),
    "m7": ("1 b3 5 b7", "5", "Mali septakord", "opusten, melanholican"),
    "dim": ("1 b3 b5", "", "Umanjeni trozvuk", "napet"),
    "aug": ("1 3 #5", "", "Prekomerni trozvuk", "lebdeci, nestabilan"),
    "sus2": ("1 2 5", "", "Suspendovani sa sekundom", "otvoren, neutralan"),
    "sus4": ("1 4 5", "", "Suspendovani sa kvartom", "ocekivanje, napetost"),
    "5": ("1 5", "", "Power chord", "agresivan, rok i metal"),
    "6": ("1 3 5 6", "", "Durski sa sekstom", "vedar, starinski"),
    "m6": ("1 b3 5 6", "", "Molski sa sekstom", "setan, dzezi"),
    "9": ("1 3 5 b7 9", "5", "Dominantni nonakord", "pun, bluzerski"),
    "add9": ("1 3 5 9", "5", "Durski sa dodatom nonom", "svetao, moderan"),
    "m9": ("1 b3 5 b7 9", "5", "Mali nonakord", "mek, setan"),
    "maj9": ("1 3 5 7 9", "5", "Veliki nonakord", "topao, prozracan"),
    "dim7": ("1 b3 b5 bb7", "", "Umanjeni septakord", "veoma napet"),
    "m7b5": ("1 b3 b5 b7", "", "Poluumanjeni septakord", "napet, setan"),
    "7sus4": ("1 4 5 b7", "5", "Dominantni sa kvartom", "ocekivanje"),
    "11": ("1 3 5 b7 9 11", "3 5", "Dominantni undecimakord",
           "gust, lebdeci"),
}
TIPOVI_AKORDA = list(TIPOVI)
OSNOVE = ["C", "C#", "Db", "D", "D#", "Eb", "E", "F", "F#", "Gb", "G", "G#",
          "Ab", "A", "A#", "Bb", "B"]
NAZIVI_AKORDA = [osnova + tip for osnova in OSNOVE for tip in TIPOVI_AKORDA]
_SKUP_NAZIVA = set(NAZIVI_AKORDA)


# --------------------------------------------------------------------------
# Vrat gitare
# --------------------------------------------------------------------------
def zice_za_unos(stim=STANDARDNI_STIM):
    """Stavke za unos praga po zici: (natpis, ponudene vrednosti)."""
    return [
        (f"Zica {6 - i} ({ton})", PRAGOVI)
        for i, (ton, _) in enumerate(STIMOVI[stim])
    ]


def odsvirane_note(pragovi, stim):
    """MIDI brojevi svih zica koje se sviraju (X se preskace)."""
    return [
        midi + int(prag)
        for prag, (_, midi) in zip(pragovi, STIMOVI[stim])
        if prag != UTISANA
    ]


def broj_razlicitih_tonova(pragovi, stim):
    return len({nota % 12 for nota in odsvirane_note(pragovi, stim)})


def najdublji_ton(pragovi, stim):
    return TONOVI[min(odsvirane_note(pragovi, stim)) % 12]


# --------------------------------------------------------------------------
# Nazivi akorda
# --------------------------------------------------------------------------
def ispravan_akord(naziv):
    """Prihvata npr. Am7, F#m, Cadd9 i akord sa basom (C/E)."""
    akord, kosa_crta, bas = naziv.partition("/")
    return akord in _SKUP_NAZIVA and (not kosa_crta or bas in OSNOVE)


def predlog_akorda(naziv):
    """Najslicniji ispravan naziv akorda, ili prazan tekst."""
    pokusaj = naziv.strip().replace(" ", "")
    pokusaj = pokusaj[:1].upper() + pokusaj[1:]
    if pokusaj.startswith("H"):  # kod nas se ton B cesto pise kao H
        pokusaj = "B" + pokusaj[1:]
    for staro, novo in (("mol", "m"), ("min", "m"), ("dur", ""), ("M7", "maj7")):
        pokusaj = pokusaj.replace(staro, novo)
    if ispravan_akord(pokusaj):
        return pokusaj
    slicni = difflib.get_close_matches(pokusaj, NAZIVI_AKORDA, n=1)
    return slicni[0] if slicni else ""


def razdvoji_akorde(tekst):
    """'Am F, C - G' -> ['Am', 'F', 'C', 'G']"""
    return [deo for deo in re.split(r"[\s,;|\-\u2013]+", tekst) if deo]


# --------------------------------------------------------------------------
# Akord kao vrednost
# --------------------------------------------------------------------------
LESTVICE = {"dur": (0, 2, 4, 5, 7, 9, 11), "mol": (0, 2, 3, 5, 7, 8, 10)}
SA_BEMOLIMA = ["C", "Db", "D", "Eb", "E", "F", "Gb", "G", "Ab", "A", "Bb", "B"]
# Imena akorda u bazi, onako kako se najcesce pisu.
UOBICAJENA_IMENA = ["C", "C#", "D", "Eb", "E", "F", "F#", "G", "Ab", "A", "Bb", "B"]


class Akord(NamedTuple):
    """Akord bez obzira na to kako je zapisan (C# i Db su isti akord)."""

    osnova: int
    tip: str = ""
    bas: int | None = None  # samo kada najdublji ton nije osnova (C/E)


def klasa(ton):
    """Visinska klasa tona: C -> 0, Bb -> 10, E# -> 5."""
    pomak = ton.count("#") - ton.count("b")
    return (TONOVI.index(ton[0]) + pomak) % 12


def procitaj_akord(naziv):
    """'F#m7' -> Akord(6, 'm7'), 'C/E' -> Akord(0, '', 4)"""
    if not ispravan_akord(naziv):
        raise ValueError(f"nepoznat akord: {naziv}")
    akord, _, bas = naziv.partition("/")
    duzina = 2 if akord[1:2] in ("#", "b") else 1
    osnova = klasa(akord[:duzina])
    bas = klasa(bas) if bas else osnova
    return Akord(osnova, akord[duzina:], None if bas == osnova else bas)


def stepen_u_polutonove(stepen):
    """'b7' -> 10, '9' -> 14"""
    broj = int(stepen.lstrip("#b"))
    oktava, mesto = divmod(broj - 1, 7)
    pomak = stepen.count("#") - stepen.count("b")
    return LESTVICE["dur"][mesto] + 12 * oktava + pomak


def intervali(tip):
    """Intervali od osnovnog tona u polutonovima, npr. maj7 -> (0, 4, 7, 11)."""
    return tuple(stepen_u_polutonove(s) for s in TIPOVI[tip][0].split())


def opcioni_intervali(tip):
    return tuple(stepen_u_polutonove(s) % 12 for s in TIPOVI[tip][1].split())


def klase_akorda(akord):
    """Skup visinskih klasa od kojih je akord sastavljen (sa basom)."""
    klase = {(akord.osnova + i) % 12 for i in intervali(akord.tip)}
    return klase if akord.bas is None else klase | {akord.bas}


def transponuj(akord, polutonova):
    bas = akord.bas
    return Akord(
        (akord.osnova + polutonova) % 12, akord.tip,
        None if bas is None else (bas + polutonova) % 12,
    )


def ime_tona(ton, bemoli=False):
    return (SA_BEMOLIMA if bemoli else TONOVI)[ton]


def ime_akorda(akord, imena=None):
    """Ispisuje akord. imena je spisak imena tonova (TONOVI ili SA_BEMOLIMA)."""
    imena = imena or UOBICAJENA_IMENA
    naziv = imena[akord.osnova] + akord.tip
    return naziv if akord.bas is None else f"{naziv}/{imena[akord.bas]}"


def tonovi_akorda(osnova, tip):
    """Imena tonova pisana kao u notama: ('C', '') -> ['C', 'E', 'G'].
    Svaki stepen dobija svoje slovo, pa je Cm7 = C Eb G Bb, a ne C D# G A#.
    Dvostruki predznaci se zamenjuju jednostavnijim imenom."""
    slova = "CDEFGAB"
    imena = []
    for stepen in TIPOVI[tip][0].split():
        broj = int(stepen.lstrip("#b"))
        slovo = slova[(slova.index(osnova[0]) + broj - 1) % 7]
        ton = (klasa(osnova) + stepen_u_polutonove(stepen)) % 12
        razlika = (ton - klasa(slovo) + 6) % 12 - 6
        if abs(razlika) > 1:
            imena.append(ime_tona(ton, bemoli=razlika < 0))
        else:
            imena.append(slovo + {-1: "b", 0: "", 1: "#"}[razlika])
    return imena


# --------------------------------------------------------------------------
# Tonaliteti
# --------------------------------------------------------------------------
TONALITETI_SA_BEMOLIMA = {
    "F dur", "Bb dur", "Eb dur", "Ab dur", "Db dur",
    "D mol", "G mol", "C mol", "F mol", "Bb mol",
}


def procitaj_tonalitet(tonalitet):
    """'Bb dur' -> (10, 'dur')"""
    ton, mod = tonalitet.split()
    return klasa(ton), mod


def ime_tonaliteta(tonika, mod):
    return next(t for t in TONALITETI if procitaj_tonalitet(t) == (tonika % 12, mod))


def imena_u_tonalitetu(tonalitet):
    """Tonaliteti sa bemolima pisu bemole, ostali krstove (poglavlje 6.9)."""
    return SA_BEMOLIMA if tonalitet in TONALITETI_SA_BEMOLIMA else TONOVI


def osnovni_trozvuk(tip):
    """Trozvuk na kome je tip zasnovan: maj9 -> dur, m7 -> mol, m7b5 -> dim."""
    prvi_stepeni = TIPOVI[tip][0].split()[:3]
    for trozvuk in ("", "m", "dim", "aug"):
        if TIPOVI[trozvuk][0].split() == prvi_stepeni:
            return trozvuk
    return tip


def dijatonski_trozvuci(tonalitet):
    """Skup (osnova, tip trozvuka) koji pripadaju tonalitetu. U molu je
    dozvoljen i durski peti stepen (poglavlje 3.1: v ili V)."""
    tonika, mod = procitaj_tonalitet(tonalitet)
    lestvica = [(tonika + s) % 12 for s in LESTVICE[mod]]
    trozvuci = set()
    for i, ton in enumerate(lestvica):
        terca = (lestvica[(i + 2) % 7] - ton) % 12
        kvinta = (lestvica[(i + 4) % 7] - ton) % 12
        trozvuci.add((ton, {(4, 7): "", (3, 7): "m", (3, 6): "dim"}[terca, kvinta]))
    if mod == "mol":
        trozvuci.add(((tonika + 7) % 12, ""))
    return trozvuci


def je_dijatonski(akord, tonalitet):
    trozvuk = osnovni_trozvuk(akord.tip)
    dozvoljeni = dijatonski_trozvuci(tonalitet)
    if trozvuk in ("", "m", "dim", "aug"):
        return (akord.osnova, trozvuk) in dozvoljeni
    # Power chord i suspendovani nemaju tercu, pa se gledaju samo tonovi.
    tonika, mod = procitaj_tonalitet(tonalitet)
    lestvica = {(tonika + s) % 12 for s in LESTVICE[mod]}
    return klase_akorda(akord) <= lestvica


def proceni_tonalitet(akordi):
    """Tonalitet u koji se uklapa najvise akorda. Kada ih je vise (C dur i
    A mol imaju iste akorde), presuduje prvi, pa poslednji akord."""
    def ocena(tonalitet):
        tonika, mod = procitaj_tonalitet(tonalitet)
        suprotan = "m" if mod == "dur" else ""
        je_tonika = [
            a.osnova == tonika and osnovni_trozvuk(a.tip) not in (suprotan, "dim", "aug")
            for a in akordi
        ]
        return (
            sum(je_dijatonski(a, tonalitet) for a in akordi),
            je_tonika[0], je_tonika[-1], any(je_tonika),
        )
    return max(TONALITETI, key=ocena)
