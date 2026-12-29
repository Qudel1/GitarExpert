"""
Prstoredi: generisanje pretragom sa vracanjem (dokumentacija 6.5), procena
tezine (6.6) i udaljenost prelaza izmedu dva akorda (6.7).

Prstored se zapisuje kao sest pragova od zice 6 (najdublja) do zice 1, a None
znaci da se zica ne svira: C dur je (None, 3, 2, 0, 1, 0).
"""

from functools import lru_cache
from itertools import permutations
from typing import NamedTuple

from music import (
    STANDARDNI_STIM, STIMOVI, UTISANA, klase_akorda, opcioni_intervali,
)

NAJVISI_PRAG = 12
NAJVECI_RASPON = 4
NAJVISE_PRSTIJU = 4

# Tezine iz tabele 6. Sve su kao u dokumentaciji osim prve (0.6 -> 1.2): sa 0.6
# B7 ispada laksi od C, a kalibracija trazi C = 2 i B7 = 3.
W_PRSTI = 1.2
W_RASPON = 0.8
W_BARRE = 2.0
W_UTISANE = 0.3
W_POZICIJA = 0.4
W_PRESKOCENE = 0.5
# Pretvaranje zbira u skalu 1-5, podeseno na iste poznate akorde.
POCETAK_SKALE = 3.5
KORAK_SKALE = 1.35

# Dodaci na cenu pri izboru prstoreda; ne uticu na prikazanu tezinu. Bez njih
# bi pobedivali prazni hvatovi (npr. E dur kao x x 2 1 0 0).
KAZNA_IZOSTAVLJEN_TON = 0.3
KAZNA_NEODSVIRANA_ZICA = 0.5
KAZNA_BEZ_NAJVISE_ZICE = 2.5
KAZNA_SIROK_HVAT = 0.5        # raspon veci od 2 praga
KAZNA_CETIRI_PRSTA = 1.5      # dur i mol: Bb je x 1 3 3 3 1, a ne x 1 0 3 3 1
KAZNA_PRAZNA_U_SREDINI = 0.5  # dur i mol: Cm je x 3 5 5 4 3, a ne x 3 1 0 1 3
KAZNA_ISTI_TON = 3.0          # trozvuci: Bm nije x 2 0 4 0 2 (B dva puta isto)
KAZNA_PRAZNA_UZ_UTISANU = 2.0  # dur i mol: Gm je 3 1 0 0 3 3, a ne 3 1 0 0 x x
KAZNA_POZICIJE = 0.3          # otvoreni oblik treba da bude uz glavu vrata
KAZNA_POZICIJE_BARRE = 0.24   # barre oblik je pomerljiv, pa je visina manje bitna
KAZNA_PRAZNE_ZICE_VISOKO = 3.5
# Sekunda ili kvarta izmedu dva najdublja tona zamagljuje osnovu akorda.
KAZNA_NEJASAN_BAS = {1: 3.0, 2: 3.0, 5: 1.3}


class Prstored(NamedTuple):
    zice: tuple        # pragovi od zice 6 do zice 1, None = ne svira se
    prsti: tuple       # 1-4 (kaziprst - mali), 0 = zica se ne pritiska
    barre: bool
    raspon: int
    tezina: int        # 1 (lako) - 5 (tesko)

    @property
    def broj_prstiju(self):
        return len({prst for prst in self.prsti if prst})

    def zapis(self):
        return zapis_zica(self.zice)


def zapis_zica(zice):
    """(None, 3, 2, 0, 1, 0) -> 'x 3 2 0 1 0'"""
    return " ".join("x" if prag is None else str(prag) for prag in zice)


def procitaj_zice(zapis):
    """Prihvata i zapis iz baze ('x 3 2 0 1 0') i odgovor sa pragovima."""
    delovi = zapis.split() if isinstance(zapis, str) else zapis
    return tuple(None if p in ("x", UTISANA) else int(p) for p in delovi)


# --------------------------------------------------------------------------
# Raspored prstiju i tezina
# --------------------------------------------------------------------------
def rasporedi_prste(zice):
    """Vraca (prsti, barre) ili None ako hvat ne moze da se odsvira.

    Barre se koristi kada ima vise od cetiri pritisnute zice, ili kada su na
    najnizem pragu dve susedne zice, a ostali prsti drze visi prag."""
    pritisnute = [(prag, i) for i, prag in enumerate(zice) if prag]
    if not pritisnute:
        return (0,) * 6, False
    najnizi = min(pritisnute)[0]
    na_najnizem = [i for prag, i in pritisnute if prag == najnizi]
    iznad = sorted((prag, i) for prag, i in pritisnute if prag > najnizi)

    susedne = any(b - a == 1 for a, b in zip(na_najnizem, na_najnizem[1:]))
    barre = len(pritisnute) > NAJVISE_PRSTIJU or (
        len(pritisnute) == NAJVISE_PRSTIJU and susedne and bool(iznad)
    )
    prsti = [0] * 6
    if barre:
        pod_prstom = zice[na_najnizem[0]:na_najnizem[-1] + 1]
        if len(na_najnizem) < 2 or any(not prag for prag in pod_prstom):
            return None
        for i in na_najnizem:
            prsti[i] = 1
        redosled, prethodni = iznad, 1
    else:
        redosled, prethodni = sorted(pritisnute), 0
    if prethodni + len(redosled) > NAJVISE_PRSTIJU:
        return None
    for mesto, (prag, i) in enumerate(redosled):
        # Prst odgovara udaljenosti od najnizeg praga, ali tako da ostane
        # dovoljno prstiju za preostale zice.
        preostalo = len(redosled) - mesto - 1
        prethodni = min(
            max(prethodni + 1, prag - najnizi + 1), NAJVISE_PRSTIJU - preostalo)
        prsti[i] = prethodni
    return tuple(prsti), barre


def raspon_pragova(zice):
    pritisnuti = [prag for prag in zice if prag]
    return max(pritisnuti) - min(pritisnuti) if pritisnuti else 0


def zbir_tezine(zice, prsti, barre):
    """T = w1*prsti + w2*raspon + w3*barre + w4*utisane + w5*pozicija
    + w6*preskocene (poglavlje 6.6)."""
    mesta = [i for i, prag in enumerate(zice) if prag]
    najnizi = min((zice[i] for i in mesta), default=0)
    preskocene = zice[mesta[0]:mesta[-1]].count(0) if mesta else 0
    return (
        W_PRSTI * len({prst for prst in prsti if prst})
        + W_RASPON * raspon_pragova(zice)
        + W_BARRE * barre
        + W_UTISANE * zice.count(None)
        + W_POZICIJA * max(0, najnizi - 5)
        + W_PRESKOCENE * preskocene
    )


def na_skalu(zbir):
    return max(1, min(5, 1 + int((zbir - POCETAK_SKALE) // KORAK_SKALE)))


def opisi_prstored(zice):
    """Prstored sa rasporedom prstiju i tezinom, ili None ako je nesvirljiv."""
    raspored = rasporedi_prste(zice)
    if raspored is None:
        return None
    prsti, barre = raspored
    tezina = na_skalu(zbir_tezine(zice, prsti, barre))
    return Prstored(tuple(zice), prsti, barre, raspon_pragova(zice), tezina)


# --------------------------------------------------------------------------
# Generisanje (pretraga sa vracanjem)
# --------------------------------------------------------------------------
def pretrazi(akord, otvorene, najvisi_prag=NAJVISI_PRAG):
    """Daje sve pragove koji zadovoljavaju ogranicenja iz poglavlja 6.5.
    otvorene su MIDI brojevi praznih zica, od zice 6 do zice 1."""
    klase = klase_akorda(akord)
    bas = akord.osnova if akord.bas is None else akord.bas
    opcioni = {(akord.osnova + i) % 12 for i in opcioni_intervali(akord.tip)}
    obavezni = klase - (opcioni - {bas})
    # Power chord su tri susedne zice (osnova, kvinta i oktava) od zice 6, 5 ili 4.
    power = len(klase) == 2
    najmanje_zica = 3 if power else 4
    moguci = [
        [(prag, (zica + prag) % 12) for prag in range(najvisi_prag + 1)
         if (zica + prag) % 12 in klase]
        for zica in otvorene
    ]

    def rekurzija(zica, tekuci, tonovi, zavrseno):
        if zica == 6:
            note = [z + p for z, p in zip(otvorene, tekuci) if p is not None]
            # Prazna zica ume da zvuci dublje od pritisnute zice ispod nje.
            if (
                len(note) >= najmanje_zica and obavezni <= tonovi
                and min(note) % 12 == bas
                and (not power or [nota - note[0] for nota in note] == [0, 7, 12])
            ):
                yield tuple(tekuci)
            return
        # Zica koja se ne svira sme da bude samo na kraju hvata.
        if not (power and zica == 2 and not tonovi):
            yield from rekurzija(zica + 1, tekuci + [None], tonovi, bool(tonovi))
        if zavrseno or (power and len(tekuci) - tekuci.count(None) == 3):
            return
        for prag, ton in moguci[zica]:
            if not tonovi and ton != bas:
                continue  # najdublji ton mora da bude osnova (ili trazeni bas)
            pritisnuti = [p for p in tekuci if p] + ([prag] if prag else [])
            if pritisnuti:
                najnizi = min(pritisnuti)
                if max(pritisnuti) - najnizi > NAJVECI_RASPON:
                    continue
                if sum(p > najnizi for p in pritisnuti) >= NAJVISE_PRSTIJU:
                    continue
            yield from rekurzija(zica + 1, tekuci + [prag], tonovi | {ton}, False)

    yield from rekurzija(0, [], frozenset(), False)


def cena(akord, otvorene, prstored):
    """Tezina hvata sa dodacima za izostavljene tonove, visok polozaj, zice
    koje se ne sviraju i nejasan bas."""
    zice = prstored.zice
    note = [midi + prag for midi, prag in zip(otvorene, zice) if prag is not None]
    izostavljeno = klase_akorda(akord) - {nota % 12 for nota in note}
    najvisi = max(prag or 0 for prag in zice)
    trozvuk = akord.tip in ("", "m")  # samo dur i mol
    pritisnute = [i for i, prag in enumerate(zice) if prag]
    u_sredini = zice[pritisnute[0]:pritisnute[-1]].count(0) if pritisnute else 0
    ista_visina = len(note) - len(set(note))
    return (
        zbir_tezine(zice, prstored.prsti, prstored.barre)
        + KAZNA_IZOSTAVLJEN_TON * len(izostavljeno)
        + KAZNA_NEODSVIRANA_ZICA * zice.count(None)
        + KAZNA_BEZ_NAJVISE_ZICE * (zice[5] is None)
        + KAZNA_SIROK_HVAT * (prstored.raspon > 2)
        + KAZNA_CETIRI_PRSTA * (
            trozvuk and prstored.broj_prstiju == 4 and not prstored.barre)
        + KAZNA_PRAZNA_U_SREDINI * trozvuk * u_sredini
        + KAZNA_ISTI_TON * ista_visina * (
            len(klase_akorda(akord)) == 3 and not prstored.barre)
        + KAZNA_PRAZNA_UZ_UTISANU * (trozvuk and 0 in zice and zice[5] is None)
        + najvisi * (KAZNA_POZICIJE_BARRE if prstored.barre else KAZNA_POZICIJE)
        + KAZNA_PRAZNE_ZICE_VISOKO * (najvisi > 5 and 0 in zice)
        + KAZNA_NEJASAN_BAS.get(note[1] - note[0], 0)
    )


@lru_cache(maxsize=None)
def generisi_prstorede(akord, stim=STANDARDNI_STIM, najvise=2):
    """Najbolji prstoredi za akord: najbolji otvoreni i najbolji pomerljivi barre
    oblik (bez praznih zica). Ako jednog nema, uzima se sledeci po ceni u nekom
    drugom polozaju."""
    otvorene = [midi for _, midi in STIMOVI[stim]]
    kandidati = []
    for zice in pretrazi(akord, otvorene):
        prstored = opisi_prstored(zice)
        if prstored is None:
            continue
        najnizi = min((prag for prag in zice if prag), default=0)
        kandidati.append((cena(akord, otvorene, prstored), najnizi, prstored))
    kandidati.sort(key=lambda k: (k[0], k[1], k[2].zapis()))

    izabrani = []
    for pomerljiv in (False, True):
        prvi = next((k for k in kandidati
                     if (k[2].barre and 0 not in k[2].zice) == pomerljiv), None)
        if prvi:
            izabrani.append(prvi)
    for kandidat in kandidati:
        if len(izabrani) >= najvise:
            break
        if all(kandidat[1] != drugi[1] for drugi in izabrani):
            izabrani.append(kandidat)
    izabrani.sort(key=lambda k: k[0])
    return tuple(prstored for _, _, prstored in izabrani[:najvise])


# --------------------------------------------------------------------------
# Prelazi izmedu akorda
# --------------------------------------------------------------------------
def polozaji_prstiju(prstored):
    """{prst: (zica, prag)}; barre se racuna kao jedan prst na najdubljoj zici."""
    polozaji = {}
    for i, (prst, prag) in enumerate(zip(prstored.prsti, prstored.zice)):
        if prst and prst not in polozaji:
            polozaji[prst] = (6 - i, prag)
    return polozaji


def zajednicka_mesta(a, b):
    """Mesta (zica, prag) na kojima prst moze da ostane pri prelazu."""
    return sorted(
        set(polozaji_prstiju(a).values()) & set(polozaji_prstiju(b).values()),
        reverse=True,
    )


def udaljenost(a, b):
    """D(A, B) iz poglavlja 6.7. Kada akordi koriste iste prste, svaki prst se
    poredi sa samim sobom. Inace se trazi najbolje pridruzivanje svih prstiju
    (najvise 24 mogucnosti), a prst viska se racuna kao jedan pomak."""
    prvi, drugi = polozaji_prstiju(a), polozaji_prstiju(b)

    def pomak(par):
        (zica1, prag1), (zica2, prag2) = par
        razlika = abs(zica1 - zica2) + abs(prag1 - prag2)
        return razlika if razlika else -1  # bonus za zajednicki prst

    if prvi.keys() == drugi.keys():
        zbir = sum(pomak((prvi[prst], drugi[prst])) for prst in prvi)
    else:
        manji, veci = sorted((list(prvi.values()), list(drugi.values())), key=len)
        zbir = len(veci) - len(manji) + min(
            sum(map(pomak, zip(manji, izbor)))
            for izbor in permutations(veci, len(manji))
        )
    return max(0, zbir)


def prosecna_udaljenost(prstoredi):
    """Prosek svih prelaza u progresiji, sa povratkom na pocetak."""
    if len(prstoredi) < 2:
        return 0.0
    parovi = zip(prstoredi, prstoredi[1:] + prstoredi[:1])
    return sum(udaljenost(a, b) for a, b in parovi) / len(prstoredi)
