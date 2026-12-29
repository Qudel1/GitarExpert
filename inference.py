"""
Masina zakljucivanja: radna memorija, faktori izvesnosti i ulancavanje unapred
i unazad (dokumentacija 6.1, 6.2, 6.3 i 6.11). Ne zna nista o muzici.

Pravilo je recnik: id, naziv, uslovi, zakljucak, cf, prioritet, objasnjenje.
"""

from operator import eq, ge, gt, le, lt, ne
from typing import NamedTuple

POREDENJA = {
    "==": eq, "!=": ne, ">": gt, "<": lt, ">=": ge, "<=": le,
    "in": lambda vrednost, spisak: vrednost in spisak,
    "contains": lambda spisak, clan: clan in spisak,
    "any": lambda spisak, clanovi: bool(set(spisak) & set(clanovi)),
}


def kombinuj_cf(prvi, drugi):
    """Dva pravila sa istim zakljuckom (poglavlje 6.3)."""
    if prvi >= 0 and drugi >= 0:
        return prvi + drugi * (1 - prvi)
    if prvi < 0 and drugi < 0:
        return prvi + drugi * (1 + prvi)
    return (prvi + drugi) / (1 - min(abs(prvi), abs(drugi)))


class Cinjenica(NamedTuple):
    vrednost: object
    cf: float


class Aktiviranje(NamedTuple):
    """Zapis u tragu objasnjenja: koje pravilo je primenjeno i zasto."""

    pravilo: str
    objasnjenje: str
    cinjenice: dict
    cf: float
    izvori: tuple = ()  # odakle su cinjenice, ako ih nije uneo korisnik


class Akcija(NamedTuple):
    podaci: dict
    pravilo: str
    cf: float


class RadnaMemorija:
    def __init__(self):
        self.cinjenice = {}
        self.redosled = []  # nazivi, od najstarije do najnovije
        self.izvori = {}  # naziv -> opisi izvora, za objasnjenje

    def dodaj(self, naziv, vrednost, cf=1.0, izvor=None):
        """Upisuje cinjenicu. Ista vrednost iz drugog izvora pojacava
        izvesnost, a drugacija ne menja ono sto je vec zakljuceno."""
        if izvor:
            self.izvori.setdefault(naziv, []).append(izvor)
        stara = self.cinjenice.get(naziv)
        if stara is None:
            self.cinjenice[naziv] = Cinjenica(vrednost, cf)
            self.redosled.append(naziv)
        elif stara.vrednost == vrednost:
            self.cinjenice[naziv] = Cinjenica(vrednost, kombinuj_cf(stara.cf, cf))

    def vrednost(self, naziv, inace=None):
        cinjenica = self.cinjenice.get(naziv)
        return inace if cinjenica is None else cinjenica.vrednost

    def __contains__(self, naziv):
        return naziv in self.cinjenice


def ispunjen(uslov, memorija):
    cinjenica = memorija.cinjenice.get(uslov["fact"])
    return cinjenica is not None and POREDENJA[uslov["op"]](
        cinjenica.vrednost, uslov["value"])


class MasinaZakljucivanja:
    def __init__(self, pravila):
        self.pravila = pravila
        self.trag = []

    # ----------------------------------------------------------------------
    # Ulancavanje unapred (M1 i M5)
    # ----------------------------------------------------------------------
    def unapred(self, memorija):
        """Primenjuje pravila dok ima novih. Akcije "set" menjaju radnu
        memoriju, a sve ostale se vracaju onome ko je pozvao masinu."""
        akcije = []
        aktivirana = set()
        while True:
            konflikt = [
                pravilo for pravilo in self.pravila
                if pravilo["id"] not in aktivirana
                and all(ispunjen(uslov, memorija) for uslov in pravilo["uslovi"])
            ]
            if not konflikt:
                return akcije
            pravilo = max(konflikt, key=lambda p: self._prednost(p, memorija))
            aktivirana.add(pravilo["id"])
            cf = pravilo["cf"] * self._zabelezi(pravilo, memorija)
            for zakljucak in pravilo["zakljucak"]:
                if zakljucak["action"] == "set":
                    self._postavi(zakljucak, memorija, cf)
                else:
                    akcije.append(Akcija(zakljucak, pravilo["id"], cf))

    @staticmethod
    def _prednost(pravilo, memorija):
        """Resavanje konflikta: prioritet, pa specificnost, pa novina."""
        novina = max(memorija.redosled.index(u["fact"]) for u in pravilo["uslovi"])
        return pravilo["prioritet"], len(pravilo["uslovi"]), novina

    @staticmethod
    def _postavi(zakljucak, memorija, cf):
        if "by" in zakljucak:
            vrednost = zakljucak["values"][memorija.vrednost(zakljucak["by"])]
        else:
            vrednost = zakljucak["value"]
        memorija.dodaj(zakljucak["fact"], vrednost, cf)

    def _zabelezi(self, pravilo, memorija):
        """Upisuje aktiviranje u trag i vraca CF premise (najmanji od uslova)."""
        upotrebljene = {
            uslov["fact"]: memorija.vrednost(uslov["fact"])
            for uslov in pravilo["uslovi"]
        }
        premisa = min(memorija.cinjenice[naziv].cf for naziv in upotrebljene)
        self.trag.append(Aktiviranje(
            pravilo["id"], pravilo["objasnjenje"], upotrebljene,
            pravilo["cf"] * premisa, tuple(
                izvor for naziv in upotrebljene
                for izvor in memorija.izvori.get(naziv, []))))
        return premisa

    # ----------------------------------------------------------------------
    # Ulancavanje unazad (M4)
    # ----------------------------------------------------------------------
    def dokazi(self, cilj, memorija):
        """Pokusava da dokaze cilj, npr. {"action": "advice", "id": 1}, i vraca
        njegov CF (0 ako ne moze). Uslove koje korisnik nije naveo pokusava
        da izvede drugim pravilima."""
        ukupno = 0.0
        for pravilo in self.pravila:
            if not any(self._vodi_do(z, cilj) for z in pravilo["zakljucak"]):
                continue
            for uslov in pravilo["uslovi"]:
                self._izvedi(uslov, memorija)
            if all(ispunjen(uslov, memorija) for uslov in pravilo["uslovi"]):
                premisa = self._zabelezi(pravilo, memorija)
                ukupno = kombinuj_cf(ukupno, pravilo["cf"] * premisa)
        return ukupno

    @staticmethod
    def _vodi_do(zakljucak, cilj):
        return all(zakljucak.get(kljuc) == v for kljuc, v in cilj.items())

    def _izvedi(self, uslov, memorija):
        naziv, vrednost = uslov["fact"], uslov["value"]
        if naziv in memorija:
            return
        cf = self.dokazi(
            {"action": "set", "fact": naziv, "value": vrednost}, memorija)
        if cf:
            memorija.dodaj(naziv, vrednost, cf)

    def objasnjenja(self):
        """HOW: svako primenjeno pravilo jednom, redom kojim je primenjeno."""
        redovi = {
            a.pravilo: f"[{a.pravilo}] {a.objasnjenje}"
                       + (f": {', '.join(a.izvori)}" if a.izvori else "")
                       + f" (izvesnost {a.cf:.2f})"
            for a in self.trag
        }
        return list(redovi.values())
