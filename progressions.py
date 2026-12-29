"""
Izbor i rangiranje progresija (dokumentacija 6.8).

Sabloni iz baze se pretvaraju u akorde trazenog tonaliteta, izbacuju se oni sa
akordima koje korisnik ne moze da odsvira, a ostali se rangiraju po oceni:

    ocena = zbir CF pravila + 3 / (1 + tezina) + 2 / (1 + prelazi)
            + raznovrsnost - 2 * (akordi van lestvice)

Redosled iz P9 daje sabircima tezine 4, 3, 2 i 1 (podeljene sa prosekom 2.5).
"""

import re
from functools import reduce
from typing import NamedTuple

from common import NE_ZNAM
from fingering import generisi_prstorede, prosecna_udaljenost
from inference import kombinuj_cf
from music import (
    LESTVICE, STANDARDNI_STIM, Akord, ime_akorda, ime_tonaliteta,
    imena_u_tonalitetu, je_dijatonski, osnovni_trozvuk, procitaj_akord,
    procitaj_tonalitet,
)
from questions_m1 import PRIORITETI
from seed_music import BLUES_FORME
from seed_rules import BLUES, DZEZ, METAL

DROP_D = "Drop D (DADGBE)"
RIMSKI = ["I", "II", "III", "IV", "V", "VI", "VII"]
RIMSKI_ZAPIS = re.compile(r"(VII|VI|V|IV|III|II|I)(.*)", re.IGNORECASE)
LAKOCA, ZVUK, MENJANJE, RAZNOVRSNOST = PRIORITETI
SEPTAKORDI = ["7", "maj7", "m7", "m7b5", "dim7", "7sus4"]
# Oblici akorda iz pravila za uzore koji se dobijaju promenom tipa trozvuka.
# Durski na dominanti postaje 7, da bi septakord ostao u lestvici.
PRETVARANJE = {
    "power": {"": "5", "m": "5"},
    "seventh": {"": "maj7", "m": "m7", "dim": "m7b5"},
}


# --------------------------------------------------------------------------
# Rimski brojevi
# --------------------------------------------------------------------------
def procitaj_stepen(oznaka):
    """'iim7b5' -> (1, 'm7b5'), 'vi' -> (5, 'm'), 'V7' -> (4, '7')"""
    rimski, tip = RIMSKI_ZAPIS.fullmatch(oznaka).groups()
    if rimski.islower() and not tip:
        tip = "m"
    return RIMSKI.index(rimski.upper()), tip


def pretvori(rimski_brojevi, tonika, mod):
    """Rimski brojevi u akorde: ('vi-IV-I-V', 7, 'dur') -> Em C G D"""
    akordi = []
    for oznaka in rimski_brojevi.split("-"):
        stepen, tip = procitaj_stepen(oznaka)
        akordi.append(Akord((tonika + LESTVICE[mod][stepen]) % 12, tip))
    return akordi


def ima_oblik(oblik, akord, prstored):
    if oblik == "power":
        return akord.tip == "5"
    if oblik == "seventh":
        return akord.tip in SEPTAKORDI
    if oblik == "barre":
        return prstored.barre
    return 0 in prstored.zice and not prstored.barre and akord.tip != "5"


def je_dominanta(stepen, mod):
    return stepen == 4 or (mod == "mol" and stepen == 6)


# --------------------------------------------------------------------------
# Ogranicenja i zelje korisnika
# --------------------------------------------------------------------------
class Ogranicenja(NamedTuple):
    max_tezina: int = 5
    barre: bool = True
    max_raspon: int = 4
    max_prsti: int = 4
    samo_zanr: bool = True


class Zelje:
    """Sve sto je iz radne memorije i pravila potrebno za izbor progresije."""

    def __init__(self, memorija, akcije):
        podesavanja = memorija.vrednost("podesavanja", [])
        self.zanr = memorija.vrednost("zanr")
        self.forma = memorija.vrednost("forma")
        self.broj_akorda = memorija.vrednost("broj_akorda")
        self.stim = (
            DROP_D if memorija.vrednost("zvuk") == "Spusten stim (Drop D)"
            else STANDARDNI_STIM)
        self.barre_zbog_bola = "Izbegavati barre zbog bola u ruci" in podesavanja
        redosled = memorija.vrednost("prioriteti", PRIORITETI)
        self.vaznost = {ime: (4 - i) / 2.5 for i, ime in enumerate(redosled)}
        self.boje = list(memorija.vrednost("boje", []))
        self.novi_tipovi = {}
        self.kazne = []
        self.prednosti = {}  # id pravila -> (cf, spisak kriterijuma)
        self.oblici = {}  # oblik akorda -> cf, iz osobina uzora
        self.faktor_prelaza = 1.0
        # Izvesnost preporuke ne moze da bude veca od izvesnosti nivoa.
        nivo = memorija.cinjenice.get("nivo")
        self.gornji_cf = nivo.cf if nivo else 1.0

        granice = {"tezina": 5, "raspon": 4}
        barre = not self.barre_zbog_bola
        for akcija in akcije:
            podaci = akcija.podaci
            vrsta = podaci["action"]
            if vrsta == "limit":
                granice[podaci["what"]] = min(granice[podaci["what"]], podaci["max"])
            elif vrsta == "exclude_chords":
                barre = False
            elif vrsta == "chord_type":
                self.novi_tipovi = {**podaci["types"], **self.novi_tipovi}
            elif vrsta == "color":
                self.boje.append(podaci["name"])
            elif vrsta == "penalize":
                self.kazne.append((podaci["filter"], podaci["amount"] * akcija.cf))
            elif vrsta == "weight":
                self.faktor_prelaza *= podaci["factor"]
            elif vrsta == "prefer":
                cf, kriterijumi = self.prednosti.setdefault(
                    akcija.pravilo, (akcija.cf, []))
                kriterijumi.append(podaci)
                if "form" in podaci:
                    self.oblici[podaci["form"]] = kombinuj_cf(
                        self.oblici.get(podaci["form"], 0.0), akcija.cf)
        self.ogranicenja = Ogranicenja(
            granice["tezina"], barre, granice["raspon"],
            3 if "Najvise 3 prsta po akordu" in podesavanja else 4)

        # Trozvuci mogu da postanu oblik koji je za uzor najkarakteristicniji.
        # Blues, dzez i metal vec imaju svoje vrste akorda, a ono sto je korisnik
        # sam izabrao u P8 vaznije je od uzora.
        glavni = max(self.oblici, key=self.oblici.get, default=None)
        moze = glavni in PRETVARANJE and self.zanr not in (BLUES, DZEZ, METAL)
        izabrane_boje = [
            b for b in memorija.vrednost("boje", []) if b != NE_ZNAM]
        self.oblik_uzora = glavni if moze and not izabrane_boje else None
        self.zanemaren_oblik = glavni if moze and izabrane_boje else None

    def tezina(self, akord, prstored):
        """Tezina akorda sa kaznama iz pravila (barre delimicno, uske sake...)."""
        dodatak = sum(
            kazna for filter_, kazna in self.kazne
            if (filter_.get("barre") and prstored.barre)
            or akord.tip in filter_.get("types", [])
            or ("min_raspon" in filter_ and prstored.raspon >= filter_["min_raspon"])
        )
        return prstored.tezina + dodatak

    def opustanja(self):
        """Ogranicenja od najstrozih ka najblazim: prvo se odustaje od zelja,
        a tek onda od tvrdih granica (6.8). Vraca (ogranicenja, sta je
        opusteno). Barre se ne ukljucuje ako ga korisnik izbegava zbog bola."""
        trenutno, opusteno = self.ogranicenja, []
        yield trenutno, []
        if self.zanr != BLUES:
            trenutno = trenutno._replace(samo_zanr=False)
            opusteno = opusteno + ["dodate su i progresije iz drugih zanrova"]
            yield trenutno, opusteno
        if trenutno.max_prsti < 4:
            trenutno = trenutno._replace(max_prsti=4)
            opusteno = opusteno + ["dozvoljena su 4 prsta"]
            yield trenutno, opusteno
        if trenutno.max_raspon < 4:
            trenutno = trenutno._replace(max_raspon=4)
            opusteno = opusteno + ["dozvoljen je raspon od 4 praga"]
            yield trenutno, opusteno
        pocetna = trenutno.max_tezina
        for tezina in range(pocetna + 1, 6):
            trenutno = trenutno._replace(max_tezina=tezina)
            yield trenutno, opusteno + [
                f"dozvoljena je tezina akorda {tezina} umesto {pocetna}"]
        if not trenutno.barre and not self.barre_zbog_bola:
            if pocetna < 5:
                opusteno = opusteno + [f"dozvoljena je tezina akorda 5 umesto {pocetna}"]
            yield trenutno._replace(barre=True), opusteno + [
                "ukljuceni su i barre hvatovi"]


# --------------------------------------------------------------------------
# Trazenje progresija
# --------------------------------------------------------------------------
class Progresija(NamedTuple):
    rimski: str
    tonalitet: str
    akordi: tuple
    prstoredi: tuple
    skor: float
    cf: float
    prosecna_tezina: float  # bez kazni iz pravila, one uticu samo na skor
    prelazi: float

    def imena(self):
        imena = imena_u_tonalitetu(self.tonalitet)
        return [ime_akorda(akord, imena) for akord in self.akordi]


class Trazilica:
    def __init__(self, baza, zelje):
        self.baza = baza
        self.zelje = zelje
        self.sabloni = baza.sabloni()

    def dozvoljeni(self, ogranicenja):
        """Funkcija koja za akord vraca prvi dozvoljen prstored ili None."""
        granice = dict(ogranicenja._asdict())
        granice.pop("samo_zanr")
        if self.zelje.stim == STANDARDNI_STIM:
            iz_baze = self.baza.dozvoljeni_prstoredi(**granice)
            return lambda akord: iz_baze.get(akord[:2])

        def za_stim(akord):
            return next((
                p for p in generisi_prstorede(akord, self.zelje.stim)
                if p.tezina <= ogranicenja.max_tezina and p.barre <= ogranicenja.barre
                and p.raspon <= ogranicenja.max_raspon
                and p.broj_prstiju <= ogranicenja.max_prsti
            ), None)
        return za_stim

    def parovi(self, tonaliteti, samo_zanr=True):
        """Sabloni i tonaliteti koji dolaze u obzir. Blues ima stalnu formu,
        pa ne zavisi od broja akorda, a mod odreduje sama forma."""
        zelje = self.zelje
        for sablon in self.sabloni:
            for tonalitet in tonaliteti:
                tonika, mod = procitaj_tonalitet(tonalitet)
                if zelje.zanr == BLUES:
                    if sablon["rimski_brojevi"] in BLUES_FORME[zelje.forma]:
                        yield sablon, ime_tonaliteta(tonika, sablon["mod"])
                elif (
                    sablon["mod"] == mod
                    and sablon["rimski_brojevi"].count("-") + 1 == zelje.broj_akorda
                    and (zelje.zanr in sablon["zanrovi"]
                         or not samo_zanr and sablon["zanrovi"] != [BLUES])
                ):
                    yield sablon, tonalitet

    def trazi(self, tonaliteti, ogranicenja):
        """Vraca (progresije od najbolje, odbijene sa razlogom)."""
        prstored_za = self.dozvoljeni(ogranicenja)
        nadene, odbijene = {}, {}
        for sablon, tonalitet in self.parovi(tonaliteti, ogranicenja.samo_zanr):
            akordi = self.akordi(sablon, tonalitet, prstored_za)
            losi = [akord for akord in akordi if prstored_za(akord) is None]
            if self.zelje.oblik_uzora:
                uzor = self.akordi(
                    sablon, tonalitet, prstored_za, self.zelje.oblik_uzora)
                if all(map(prstored_za, uzor)) and (losi or self.izvesnost(
                        sablon, uzor, prstored_za) > self.izvesnost(
                        sablon, akordi, prstored_za)):
                    akordi, losi = uzor, []
            if losi:
                odbijene.setdefault(
                    (sablon["rimski_brojevi"], tonalitet), (akordi, losi[0]))
                continue
            progresija = self.oceni(sablon, tonalitet, akordi, prstored_za)
            kljuc = progresija.akordi
            if kljuc not in nadene or nadene[kljuc].skor < progresija.skor:
                nadene[kljuc] = progresija
        poredane = sorted(nadene.values(), key=lambda p: -p.skor)
        return poredane, odbijene

    def akordi(self, sablon, tonalitet, prstored_za, oblik=None):
        """Akordi sablona posle pravila za tip (power chord, dzez) i zelja iz P8,
        ili u zadatom obliku uzora. Promena se radi samo ako novi akord moze da
        se odsvira."""
        tonika, mod = procitaj_tonalitet(tonalitet)
        akordi = []
        for oznaka, akord in zip(
            sablon["rimski_brojevi"].split("-"),
            pretvori(sablon["rimski_brojevi"], tonika, mod),
        ):
            tip = self.zelje.novi_tipovi.get(akord.tip, akord.tip)
            if oblik:
                tip = self.u_oblik(tip, oblik, procitaj_stepen(oznaka)[0], mod)
            elif "Samo trozvuci" in self.zelje.boje:
                tip = osnovni_trozvuk(tip)
            elif tip == "":
                tip = self.boja(procitaj_stepen(oznaka)[0], mod)
            novi = Akord(akord.osnova, tip)
            akordi.append(novi if prstored_za(novi) else akord)
        return akordi

    @staticmethod
    def u_oblik(tip, oblik, stepen, mod):
        if oblik == "seventh" and tip == "" and je_dominanta(stepen, mod):
            return "7"
        return PRETVARANJE[oblik].get(tip, tip)

    def boja(self, stepen, mod):
        """Dopuna durskog trozvuka na stepenu na kome je dijatonska."""
        boje = self.zelje.boje
        if je_dominanta(stepen, mod):
            sus, septima = "sus2 / sus4" in boje, "Dominantni septakord" in boje
            if sus or septima:
                return ("7" if septima else "") + ("sus4" if sus else "")
        elif "maj7" in boje:
            return "maj7"
        return "add9" if "add9" in boje else ""

    def podrske(self, sablon, akordi, prstoredi):
        """CF svakog pravila koje daje prednost, srazmerno tome koliko ga
        progresija ispunjava."""
        for cf, kriterijumi in self.zelje.prednosti.values():
            yield cf * sum(
                self.ispunjenost(k, sablon, akordi, prstoredi) for k in kriterijumi
            ) / len(kriterijumi)

    def izvesnost(self, sablon, akordi, prstored_za):
        """Kombinovan CF svih pravila (poglavlje 6.3)."""
        prstoredi = [prstored_za(akord) for akord in akordi]
        return reduce(kombinuj_cf, self.podrske(sablon, akordi, prstoredi), 0.0)

    def oceni(self, sablon, tonalitet, akordi, prstored_za):
        zelje = self.zelje
        prstoredi = tuple(prstored_za(akord) for akord in akordi)
        tezina = sum(map(zelje.tezina, akordi, prstoredi)) / len(akordi)
        prelazi = prosecna_udaljenost(prstoredi)
        razliciti = set(akordi)

        zbir_cf = sum(self.podrske(sablon, akordi, prstoredi))
        cf = self.izvesnost(sablon, akordi, prstored_za)
        van_lestvice = sum(not je_dijatonski(akord, tonalitet) for akord in razliciti)
        skor = (
            zelje.vaznost[ZVUK] * zbir_cf
            + zelje.vaznost[LAKOCA] * 3 / (1 + tezina)
            + zelje.vaznost[MENJANJE] * 2 / (1 + prelazi * zelje.faktor_prelaza)
            + zelje.vaznost[RAZNOVRSNOST] * len(razliciti) / len(akordi)
            - 2 * van_lestvice
        )
        return Progresija(
            sablon["rimski_brojevi"], tonalitet, tuple(akordi), prstoredi, skor,
            min(cf, zelje.gornji_cf),
            sum(p.tezina for p in prstoredi) / len(prstoredi), prelazi)

    @staticmethod
    def ispunjenost(kriterijum, sablon, akordi, prstoredi):
        """Koliko sablon ispunjava zelju iz pravila, od 0 do 1."""
        if "template" in kriterijum:
            trazeni = kriterijum["template"]
            return float(
                trazeni.get("zanr") in sablon["zanrovi"]
                or trazeni.get("raspolozenje") in sablon["raspolozenja"])
        return sum(map(odgovara, [kriterijum] * len(akordi), akordi, prstoredi)
                   ) / len(akordi)

    def zasto_ne(self, akord, ogranicenja):
        """Razlog zbog kog akord ne prolazi ogranicenja."""
        moguci = (
            self.baza.prstoredi(akord) if self.zelje.stim == STANDARDNI_STIM
            else generisi_prstorede(akord, self.zelje.stim))
        najlaksi = min(moguci, key=lambda p: p.tezina)
        if not ogranicenja.barre and moguci[0].barre:
            return "trazi barre hvat"
        if najlaksi.tezina > ogranicenja.max_tezina:
            return (f"ima tezinu {najlaksi.tezina}, a granica je "
                    f"{ogranicenja.max_tezina}")
        return "ne moze da se odsvira uz vasa ogranicenja"


def odgovara(kriterijum, akord, prstored):
    """Da li je akord medu onima kojima pravilo daje prednost."""
    if "form" in kriterijum:
        return ima_oblik(kriterijum["form"], akord, prstored)
    if "types" in kriterijum:
        return akord.tip in kriterijum["types"]
    return akord in [procitaj_akord(naziv) for naziv in kriterijum.get("chords", [])]


def susedni_tonaliteti(tonalitet):
    """Ostali tonaliteti istog moda, od najblizeg u kvintnom krugu."""
    tonika, mod = procitaj_tonalitet(tonalitet)

    def udaljenost(drugi):
        koraci = (drugi - tonika) * 7 % 12
        return min(koraci, 12 - koraci)

    ostale = sorted((t for t in range(12) if t != tonika), key=udaljenost)
    return [(ime_tonaliteta(t, mod), udaljenost(t)) for t in ostale]
