"""
Upravljac dijaloga: logika toka pitanja, bez ijedne linije o izgledu.

Tok zna gde se korisnik nalazi (mesto), pamti odgovore po modulima i cuva
istoriju pitanja tekuceg modula (stek za dugme Nazad). Sve je samo u memoriji.

Mesta:
    POCETAK - pocetni ekran
    IZBOR   - pitanje P0 (izbor modula)
    MODUL   - pitanja izabranog modula
    KRAJ_MODULA - pitanje P99 posle zavrsenog modula

Odgovori se ne brisu kada se korisnik vrati nazad, da bi mogli da se vrate u
kontrole. Zato grananje ne gleda sve zapamcene odgovore, nego samo one koji su
na trenutnoj putanji (metoda memorija). Tako odgovor iz napustene grane ne moze
da utice na sledeca pitanja.
"""

from common import KRAJ, osnovni_id
from questions import (
    DRUGI_MODUL, ISTI_MODUL, MODULI, MODUL_ZA_OPCIJU, OPCIJA_ZA_MODUL, P0, P99,
)
from validation import pocetna_vrednost, proveri

POCETAK = "POCETAK"
IZBOR = "IZBOR"
MODUL = "MODUL"
KRAJ_MODULA = "KRAJ_MODULA"

# Polja pitanja koja mogu biti funkcija ranijih odgovora.
PROMENLJIVA_POLJA = (
    "tekst", "opcije", "stavke", "min_izbora", "max_izbora", "podrazumevano",
)


class Tok:
    def __init__(self):
        self.mesto = POCETAK
        self.modul = None       # oznaka tekuceg modula (M1 ... M6)
        self.istorija = []      # kljucevi pitanja tekuceg modula, redom
        self.odgovori = {}      # modul -> {kljuc pitanja: odgovor}
        self.zavrseni = set()   # moduli koji su prodeni do kraja
        self.prekinut = None    # modul iz kog se dugmetom Nazad doslo na P0
        self.izbor_iz_p99 = False  # da li se na P0 doslo sa P99

    # ----------------------------------------------------------------------
    # Podaci za prikaz
    # ----------------------------------------------------------------------
    def trenutno(self):
        """Trenutno pitanje, spremno za prikaz (sve vrednosti izracunate)."""
        if self.mesto == IZBOR:
            return self._pripremi(
                P0, "P0", {}, OPCIJA_ZA_MODUL.get(self.prekinut),
                naslov="Pocetak", procenat=0,
            )
        if self.mesto == KRAJ_MODULA:
            return self._pripremi(
                P99, "P99", {}, None,
                naslov=MODULI[self.modul]["naziv"], procenat=100,
                poruka="Modul zavrsen",
            )
        kljuc = self.istorija[-1]
        modul = MODULI[self.modul]
        memorija = self.memorija()
        definicija = self._definicija(kljuc)
        broj_predenih = sum(
            1 for k in self.istorija[:-1] if self._definicija(k)["tip"] != "auto"
        )
        return self._pripremi(
            definicija, osnovni_id(kljuc), memorija,
            self.odgovori[self.modul].get(kljuc),
            naslov=modul["naziv"],
            procenat=min(95, 100 * broj_predenih // modul["najduze"]),
            moze_preskok=self._cilj_preskoka() is not None,
        )

    def memorija(self):
        """Odgovori koji trenutno vaze: iz zavrsenih modula i sa putanje
        tekuceg modula (bez pitanja koje je upravo na ekranu)."""
        vazeci = {}
        for modul in self.zavrseni:
            vazeci.update(self.odgovori[modul])
        if self.mesto == MODUL:
            zapamceno = self.odgovori[self.modul]
            vazeci.update(
                {k: zapamceno[k] for k in self.istorija[:-1] if k in zapamceno}
            )
        return vazeci

    # ----------------------------------------------------------------------
    # Akcije korisnika
    # ----------------------------------------------------------------------
    def zapocni(self):
        """Sa pocetnog ekrana na izbor modula."""
        self.mesto = IZBOR
        self.izbor_iz_p99 = False

    def dalje(self, odgovor):
        """Prihvata odgovor i prelazi dalje. Vraca poruku o gresci ili ''."""
        greska = proveri(self.trenutno(), odgovor)
        if greska:
            return greska
        if self.mesto == IZBOR:
            self._izaberi_modul(MODUL_ZA_OPCIJU[odgovor])
        elif self.mesto == KRAJ_MODULA:
            self._posle_modula(odgovor)
        else:
            kljuc = self.istorija[-1]
            self.odgovori[self.modul][kljuc] = odgovor
            sledece = self._definicija(kljuc)["sledece"]
            if callable(sledece):
                sledece = sledece(odgovor, {**self.memorija(), kljuc: odgovor})
            self._idi_na(sledece)
        return ""

    def preskoci(self):
        """Preskace pitanje koje dokumentacija dozvoljava da se preskoci."""
        cilj = self._cilj_preskoka()
        if cilj is not None:
            self.odgovori[self.modul].pop(self.istorija[-1], None)
            self._idi_na(cilj)

    def sacuvaj_nacrt(self, odgovor):
        """Pamti ono sto je na ekranu i kada korisnik ide nazad bez Dalje.
        Nepromenjena pocetna vrednost se ne pamti, da se podrazumevane
        vrednosti sledeci put izracunaju iznova."""
        if self.mesto == MODUL and odgovor != self.trenutno()["odgovor"]:
            self.odgovori[self.modul][self.istorija[-1]] = odgovor

    def nazad(self):
        """Jedan korak nazad. Odgovori ostaju zapamceni."""
        if self.mesto == IZBOR:
            self.mesto = KRAJ_MODULA if self.izbor_iz_p99 else POCETAK
        elif self.mesto == KRAJ_MODULA:
            self.zavrseni.discard(self.modul)
            self.mesto = MODUL
        elif self.mesto == MODUL:
            self.istorija.pop()
            while self.istorija and self._definicija(self.istorija[-1])["tip"] == "auto":
                self.istorija.pop()
            if not self.istorija:
                self.prekinut = self.modul
                self.mesto = IZBOR

    def restartuj(self):
        """Brise sve odgovore svih modula i vraca na pocetni ekran."""
        self.mesto = POCETAK
        self.modul = None
        self.istorija = []
        self.odgovori = {}
        self.zavrseni = set()
        self.prekinut = None
        self.izbor_iz_p99 = False

    # ----------------------------------------------------------------------
    # Pomocne metode
    # ----------------------------------------------------------------------
    def _definicija(self, kljuc):
        return MODULI[self.modul]["pitanja"][osnovni_id(kljuc)]

    @staticmethod
    def _pripremi(definicija, pid, memorija, zapamceno, **dodatno):
        pitanje = {"id": pid, "poruka": "", "moze_preskok": False, **dodatno}
        for polje, vrednost in definicija.items():
            if polje in PROMENLJIVA_POLJA and callable(vrednost):
                vrednost = vrednost(memorija)
            pitanje[polje] = vrednost
        pitanje["odgovor"] = pocetna_vrednost(pitanje, zapamceno)
        return pitanje

    def _cilj_preskoka(self):
        if self.mesto != MODUL:
            return None
        preskok = self._definicija(self.istorija[-1]).get("preskok")
        return preskok(self.memorija()) if preskok else None

    def _izaberi_modul(self, modul):
        """Izbor na P0. Ako se korisnik samo vratio dugmetom Nazad do P0 i
        bira isti modul, nastavlja sa zapamcenim odgovorima. U svakom drugom
        slucaju modul krece iznova."""
        if modul == self.prekinut:
            self.prekinut = None
            self._otvori(modul)
        else:
            self._kreni_iznova(modul)

    def _kreni_iznova(self, modul):
        self.odgovori.pop(self.prekinut, None)  # napusten, nezavrsen modul
        self.prekinut = None
        self.odgovori[modul] = {}
        self.zavrseni.discard(modul)
        self._otvori(modul)

    def _otvori(self, modul):
        self.modul = modul
        self.istorija = []
        self.izbor_iz_p99 = False
        self.mesto = MODUL
        self._idi_na(MODULI[modul]["prvo"])

    def _idi_na(self, pid):
        """Postavlja sledece pitanje. Automatska pitanja (tip auto) sistem
        sam odgovori i odmah ide dalje, bez prikaza."""
        while pid != KRAJ:
            ponavljanja = sum(1 for k in self.istorija if osnovni_id(k) == pid)
            kljuc = f"{pid}#{ponavljanja + 1}" if ponavljanja else pid
            self.istorija.append(kljuc)
            definicija = self._definicija(kljuc)
            if definicija["tip"] != "auto":
                return
            self.odgovori[self.modul][kljuc] = definicija["racun"](self.memorija())
            pid = definicija["sledece"]
        self._zavrsi_modul()

    def _zavrsi_modul(self):
        """Zadrzava samo odgovore sa predene putanje i prelazi na P99."""
        zapamceno = self.odgovori[self.modul]
        self.odgovori[self.modul] = {
            k: zapamceno[k] for k in self.istorija if k in zapamceno
        }
        self.zavrseni.add(self.modul)
        self.mesto = KRAJ_MODULA

    def _posle_modula(self, odgovor):
        if odgovor == DRUGI_MODUL:
            self.mesto = IZBOR
            self.izbor_iz_p99 = True
        elif odgovor == ISTI_MODUL:
            self._kreni_iznova(self.modul)
        else:
            self.mesto = POCETAK
