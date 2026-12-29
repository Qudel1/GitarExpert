"""
Identifikacija akorda iz skupa tonova (dokumentacija 6.4).

Svaki uneti ton se proba kao osnova, uz svaku formulu iz tabele chord_types.
Kandidat dolazi u obzir ako su tonovi formule sadrzani u unetim tonovima ili
obrnuto, a ocena je:

    10 * zajednicki - 6 * bitni koji fale - 8 * visak
    + 5 (osnova je u basu) + 3 (akord pripada tonalitetu)
"""

from typing import NamedTuple

from music import Akord, je_dijatonski

BODOVI_ZAJEDNICKI = 10
KAZNA_FALI = 6
KAZNA_FALI_NAMERNO = 3  # korisnik je u P22a rekao da je ton izostavljen
KAZNA_VISAK = 8
BONUS_BAS = 5
BONUS_TONALITET = 3
NAJVISE_VISKA = 1  # sa dva strana tona ime vise ne opisuje ono sto se cuje

INTERVALI = [
    "isti ton", "mala sekunda", "velika sekunda", "mala terca", "velika terca",
    "cista kvarta", "tritonus", "cista kvinta", "mala seksta", "velika seksta",
    "mala septima", "velika septima",
]


class Kandidat(NamedTuple):
    akord: Akord
    skor: int
    fale: frozenset   # intervali koji nisu odsvirani, a nisu ni opcioni
    visak: frozenset  # intervali koji ne pripadaju formuli


def identifikuj(klase, bas, formule, tonalitet=None, namerno=False):
    """Kandidati za ime akorda, od najverovatnijeg. klase je skup visinskih
    klasa, a formule {simbol: (intervali, opcioni tonovi)}."""
    kandidati = []
    for osnova in sorted(klase):
        uneti = frozenset((ton - osnova) % 12 for ton in klase)
        for tip, (intervali, opcioni) in formule.items():
            formula = frozenset(i % 12 for i in intervali)
            if not (formula <= uneti or uneti <= formula | set(opcioni)):
                continue
            akord = Akord(osnova, tip, None if bas == osnova else bas)
            fale = formula - uneti - set(opcioni)
            visak = uneti - formula
            if len(visak) > NAJVISE_VISKA:
                continue
            skor = (
                BODOVI_ZAJEDNICKI * len(uneti & formula)
                - (KAZNA_FALI_NAMERNO if namerno else KAZNA_FALI) * len(fale)
                - KAZNA_VISAK * len(visak)
                + BONUS_BAS * (bas == osnova)
                + BONUS_TONALITET * bool(
                    tonalitet and je_dijatonski(Akord(osnova, tip), tonalitet))
            )
            kandidati.append(Kandidat(akord, skor, fale, visak))
    # Kod istog skora prednost ima jednostavniji tip (redosled u tabeli).
    kandidati.sort(key=lambda k: -k.skor)
    return kandidati


def druga_imena(kandidati):
    """Ostali akordi koji imaju tacno iste tonove (Am7 = C6)."""
    return [k.akord for k in kandidati[1:] if not k.fale and not k.visak]


def ime_intervala(donji, gornji):
    return INTERVALI[(gornji - donji) % 12]
