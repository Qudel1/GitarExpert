"""Muzicki podaci i funkcije koje su potrebne za pitanja i proveru unosa."""

import difflib
import re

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

TIPOVI_AKORDA = [
    "", "m", "7", "maj7", "m7", "dim", "aug", "sus2", "sus4", "5", "6", "m6",
    "9", "add9", "m9", "maj9", "dim7", "m7b5", "7sus4", "11",
]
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
