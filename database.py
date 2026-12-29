"""
SQLite baza znanja: fajl gitarexpert.db (dokumentacija 7.3 i 7.5). Pri razvoju je
pored main.py, a u instaliranoj aplikaciji u %LOCALAPPDATA% (vidi paths.py).

Pri prvom pokretanju fajl ne postoji, pa se tabele naprave i popune: akordi i
prstoredi se racunaju algoritmima, a pravila, saveti, sabloni, tabulature i
recnik pojmova dolaze iz fajlova seed_*.py. Izvodaci i osobine se citaju iz CSV
fajlova u folderu data. Samo ovaj modul zna za SQL i za fajlove.
"""

import csv
import json
import os
import sqlite3
from datetime import datetime
from itertools import groupby

from artists import OSOBINE, ZANR_APLIKACIJE, Izvodac, imenik
from facts import DIREKTNE, OCENE
from fingering import Prstored, generisi_prstorede, procitaj_zice
from music import (
    TIPOVI, Akord, ime_akorda, intervali, opcioni_intervali, procitaj_akord,
)
from paths import putanja_do
from questions import (
    DRUGI_MODUL, ISTI_MODUL, MODUL_ZA_OPCIJU, MODULI, P0, P99, P101, ZAVRSI,
)
from seed_glossary import POJMOVI, razvij
from seed_music import IZVOR, SABLONI, TABULATURE, procitaj_tonove
from seed_rules import PRAVILA, SAVETI
from tablature import generisi_tab, ispisi_tab, izaberi_prstorede

PUTANJA = putanja_do("gitarexpert.db", upisiva=True)
PODACI = putanja_do("data")
# Verzija 1: sessions ima jedan red po modulu. Verzija 2: jedan red po sesiji.
# Verzija 3: dodata je tabela glossary. Verzija 4: dodate su tabele artists,
# genre_traits i artist_traits.
VERZIJA = 4
NAJVISE_REDOVA = 12  # duze liste opcija ne dobijaju red po opciji u answers

SEMA = """
CREATE TABLE chord_types (
    id INTEGER PRIMARY KEY, simbol TEXT NOT NULL UNIQUE, intervali TEXT NOT NULL,
    opcioni_tonovi TEXT NOT NULL, opis TEXT NOT NULL, karakter TEXT NOT NULL);
CREATE TABLE chords (
    id INTEGER PRIMARY KEY, osnova INTEGER NOT NULL,
    tip_id INTEGER NOT NULL REFERENCES chord_types(id),
    naziv TEXT NOT NULL UNIQUE, UNIQUE (osnova, tip_id));
CREATE TABLE fingerings (
    id INTEGER PRIMARY KEY, chord_id INTEGER NOT NULL REFERENCES chords(id),
    zice TEXT NOT NULL, prsti TEXT NOT NULL, barre INTEGER NOT NULL,
    raspon INTEGER NOT NULL, tezina INTEGER NOT NULL, stim TEXT NOT NULL,
    UNIQUE (chord_id, zice));
CREATE TABLE progression_templates (
    id INTEGER PRIMARY KEY, rimski_brojevi TEXT NOT NULL UNIQUE, mod TEXT NOT NULL,
    zanrovi TEXT NOT NULL, raspolozenja TEXT NOT NULL,
    tezina_sablona INTEGER NOT NULL);
CREATE TABLE rules (
    id TEXT PRIMARY KEY, naziv TEXT NOT NULL, uslovi TEXT NOT NULL,
    zakljucak TEXT NOT NULL, cf REAL NOT NULL, prioritet INTEGER NOT NULL,
    objasnjenje TEXT NOT NULL);
CREATE TABLE questions (
    id TEXT PRIMARY KEY, tekst TEXT NOT NULL, razlog TEXT NOT NULL,
    tip_odgovora TEXT NOT NULL, opcije TEXT, min_max TEXT,
    uslov_pojavljivanja TEXT NOT NULL, modul TEXT NOT NULL);
CREATE TABLE answers (
    id INTEGER PRIMARY KEY, question_id TEXT NOT NULL REFERENCES questions(id),
    oznaka TEXT NOT NULL UNIQUE, vrednost TEXT NOT NULL,
    sledece_pitanje TEXT NOT NULL, efekti TEXT NOT NULL);
CREATE TABLE advice (
    id INTEGER PRIMARY KEY, simptom TEXT NOT NULL, savet TEXT NOT NULL,
    vezba TEXT NOT NULL);
CREATE TABLE sessions (
    id INTEGER PRIMARY KEY, vreme TEXT NOT NULL, moduli TEXT NOT NULL,
    cinjenice TEXT NOT NULL, rezultat TEXT NOT NULL);
CREATE TABLE tabs (
    id INTEGER PRIMARY KEY, naziv TEXT NOT NULL UNIQUE, tip TEXT NOT NULL,
    zanr TEXT NOT NULL, tonalitet TEXT NOT NULL, stim TEXT NOT NULL,
    tezina INTEGER NOT NULL, bpm INTEGER NOT NULL, takt TEXT NOT NULL,
    izvor TEXT NOT NULL, tab_text TEXT NOT NULL);
CREATE TABLE tab_chords (
    tab_id INTEGER NOT NULL REFERENCES tabs(id),
    chord_id INTEGER NOT NULL REFERENCES chords(id),
    redni_broj INTEGER NOT NULL, PRIMARY KEY (tab_id, redni_broj));
CREATE TABLE glossary (
    id INTEGER PRIMARY KEY, pojam TEXT NOT NULL UNIQUE,
    objasnjenje TEXT NOT NULL, oblici TEXT NOT NULL);
CREATE TABLE artists (
    izvodjac TEXT PRIMARY KEY, zanr TEXT NOT NULL,
    zanr_aplikacije TEXT NOT NULL);
CREATE TABLE genre_traits (
    zanr TEXT NOT NULL, osobina TEXT NOT NULL,
    cf REAL NOT NULL CHECK (cf > 0 AND cf <= 1), PRIMARY KEY (zanr, osobina));
CREATE TABLE artist_traits (
    izvodjac TEXT NOT NULL REFERENCES artists(izvodjac), osobina TEXT NOT NULL,
    cf REAL NOT NULL CHECK (cf > 0 AND cf <= 1), PRIMARY KEY (izvodjac, osobina));
CREATE INDEX idx_fingerings_chord ON fingerings(chord_id, tezina);
CREATE INDEX idx_tab_chords_chord ON tab_chords(chord_id);
"""
TABELE = [
    "chord_types", "chords", "fingerings", "progression_templates", "rules",
    "questions", "answers", "advice", "tabs", "tab_chords", "glossary",
    "artists", "genre_traits", "artist_traits", "sessions",
]


class GreskaBaze(Exception):
    """Baza ne moze da se napravi, otvori ili upise."""


def u_json(vrednost):
    return json.dumps(vrednost, ensure_ascii=False)


DODAJ_SESIJU = (
    "INSERT INTO sessions (vreme, moduli, cinjenice, rezultat) VALUES (?, ?, ?, ?)")


def red_sesije(vreme, zapisi):
    """Jedan red za celu sesiju. zapisi su (modul, odgovori, rezultat)."""
    return (
        vreme, u_json([modul for modul, _, _ in zapisi]),
        u_json({modul: odgovori for modul, odgovori, _ in zapisi}),
        u_json({modul: rezultat for modul, _, rezultat in zapisi}))


# --------------------------------------------------------------------------
# Punjenje baze
# --------------------------------------------------------------------------
def napuni(veza):
    _napuni_akorde(veza)
    veza.executemany(
        "INSERT INTO progression_templates VALUES (?, ?, ?, ?, ?, ?)",
        [(i, rimski, mod, u_json(zanrovi), u_json(raspolozenja), tezina)
         for i, (rimski, mod, zanrovi, raspolozenja, tezina)
         in enumerate(SABLONI, start=1)])
    veza.executemany(
        "INSERT INTO rules VALUES (?, ?, ?, ?, ?, ?, ?)",
        [(f"R{i}", naziv, u_json(uslovi), u_json(zakljucak), cf, prioritet, razlog)
         for i, (naziv, uslovi, zakljucak, cf, prioritet, razlog)
         in enumerate(PRAVILA, start=1)])
    veza.executemany(
        "INSERT INTO advice VALUES (?, ?, ?, ?)",
        [(i, *red) for i, red in enumerate(SAVETI, start=1)])
    veza.executemany(
        "INSERT INTO glossary VALUES (?, ?, ?, ?)",
        [(i, pojam, objasnjenje, u_json(razvij(oblici)))
         for i, (pojam, objasnjenje, oblici) in enumerate(POJMOVI, start=1)])
    _napuni_pitanja(veza)
    _napuni_tabulature(veza)
    _napuni_izvodace(veza)


def ucitaj_csv(ime, *kolone):
    """Redovi CSV fajla iz foldera data, bez zaglavlja."""
    with open(os.path.join(PODACI, ime), encoding="utf-8-sig", newline="") as fajl:
        zaglavlje, *redovi = [red for red in csv.reader(fajl) if red]
    if zaglavlje != list(kolone) or any(len(r) != len(kolone) for r in redovi):
        raise ValueError(f"{ime} mora da ima kolone {', '.join(kolone)}")
    return redovi


def proveri_poznate(ime, vrednosti, poznate):
    """Gresku u fajlu bolje je prijaviti nego precutati."""
    nepoznate = sorted(set(vrednosti) - set(poznate))
    if nepoznate:
        raise ValueError(f"{ime} sadrzi nepoznato: {', '.join(nepoznate)}")


def _napuni_izvodace(veza):
    izvodaci = ucitaj_csv("izvodjaci.csv", "izvodjac", "zanr")
    zanra = ucitaj_csv("genre_traits.csv", "zanr", "osobina", "cf")
    svoje = ucitaj_csv("artist_traits.csv", "izvodjac", "osobina", "cf")
    proveri_poznate("izvodjaci.csv", [red[1] for red in izvodaci], ZANR_APLIKACIJE)
    proveri_poznate("genre_traits.csv", [red[0] for red in zanra], ZANR_APLIKACIJE)
    proveri_poznate("genre_traits.csv", [red[1] for red in zanra], OSOBINE)
    proveri_poznate("artist_traits.csv", [red[0] for red in svoje],
                    [red[0] for red in izvodaci])
    proveri_poznate("artist_traits.csv", [red[1] for red in svoje], OSOBINE)
    veza.executemany(
        "INSERT INTO artists VALUES (?, ?, ?)",
        [(naziv, zanr, ZANR_APLIKACIJE[zanr]) for naziv, zanr in izvodaci])
    veza.executemany(
        "INSERT INTO genre_traits VALUES (?, ?, ?)",
        [(zanr, osobina, float(cf)) for zanr, osobina, cf in zanra])
    veza.executemany(
        "INSERT INTO artist_traits VALUES (?, ?, ?)",
        [(naziv, osobina, float(cf)) for naziv, osobina, cf in svoje])


def _napuni_akorde(veza):
    for tip_id, (simbol, (_, _, opis, karakter)) in enumerate(TIPOVI.items(), 1):
        veza.execute(
            "INSERT INTO chord_types VALUES (?, ?, ?, ?, ?, ?)",
            (tip_id, simbol, u_json(intervali(simbol)),
             u_json(opcioni_intervali(simbol)), opis, karakter))
        for osnova in range(12):
            akord = Akord(osnova, simbol)
            chord_id = veza.execute(
                "INSERT INTO chords (osnova, tip_id, naziv) VALUES (?, ?, ?)",
                (osnova, tip_id, ime_akorda(akord))).lastrowid
            veza.executemany(
                "INSERT INTO fingerings (chord_id, zice, prsti, barre, raspon, "
                "tezina, stim) VALUES (?, ?, ?, ?, ?, ?, 'EADGBE')",
                [(chord_id, p.zapis(), " ".join(map(str, p.prsti)), int(p.barre),
                  p.raspon, p.tezina) for p in generisi_prstorede(akord)])


def sva_pitanja():
    """(oznaka pitanja, modul, definicija) za sva pitanja u programu."""
    yield "P0", "sesija", P0
    for modul, podaci in MODULI.items():
        for pid, pitanje in podaci["pitanja"].items():
            yield pid, modul, pitanje
    yield "P99", "sesija", P99
    yield "P101", "sesija", P101


def odgovori_i_ciljevi(pid, pitanje):
    """Parovi (odgovor, moguca sledeca pitanja). Pitanje bez stalnih opcija
    ima jedan red koji vazi za svaki ispravan odgovor, a dugacke liste (akordi,
    tonaliteti) po jedan red za svaki pravac u kome vode."""
    opcije = pitanje.get("opcije")
    if pitanje["tip"] in ("radio", "checkbox", "combo") and isinstance(opcije, list):
        parovi = [(opcija, _ciljevi(pid, pitanje, opcija)) for opcija in opcije]
        if len(parovi) <= NAJVISE_REDOVA:
            return parovi
        po_ciljevima = {}
        for opcija, ciljevi in parovi:
            po_ciljevima.setdefault(ciljevi, []).append(opcija)
        return [
            (grupa[0] if len(grupa) == 1 else "bilo koja stavka sa liste", ciljevi)
            for ciljevi, grupa in po_ciljevima.items()
        ]
    if "min" in pitanje:
        opis = f"{pitanje['min']} do {pitanje['max']}"
    else:
        opis = {"rang": "redosled stavki", "auto": "racuna sistem"}.get(
            pitanje["tip"], "bilo koji ispravan unos")
    return [(opis, _ciljevi(pid, pitanje, None))]


def _ciljevi(pid, pitanje, opcija):
    if pid == "P0":
        return MODULI[MODUL_ZA_OPCIJU[opcija]]["prvo"]
    if pid == "P99":
        return {DRUGI_MODUL: "P0", ISTI_MODUL: "prvo pitanje modula",
                ZAVRSI: "P101"}[opcija]
    if pid == "P101":
        return "KRAJ"
    ciljevi = pitanje.get("ciljevi", pitanje["sledece"])
    if isinstance(ciljevi, str):
        return ciljevi
    if "ciljevi" in pitanje:
        return ciljevi(opcija)
    return ciljevi([opcija] if pitanje["tip"] == "checkbox" else opcija, {})


def _napuni_pitanja(veza):
    uslovi = {}
    redovi = []
    for pid, _, pitanje in sva_pitanja():
        parovi = odgovori_i_ciljevi(pid, pitanje)
        grana_se = len({cilj for _, cilj in parovi}) > 1
        cinjenica = DIREKTNE.get(pid) or OCENE.get(pid)
        for i, (odgovor, ciljevi) in enumerate(parovi, start=1):
            efekti = {cinjenica: odgovor} if cinjenica else {}
            redovi.append((pid, f"{pid[1:]}.{i}", odgovor, ciljevi, u_json(efekti)))
            for cilj in ciljevi.split(","):
                uslov = f"{pid} = {odgovor}" if grana_se else f"posle {pid}"
                uslovi.setdefault(cilj, []).append(uslov)
    for pid, modul, pitanje in sva_pitanja():
        tekst = pitanje["tekst"]
        opcije = pitanje.get("opcije")
        veza.execute(
            "INSERT INTO questions VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (pid, tekst({}) if callable(tekst) else tekst,
             pitanje.get("zasto", "Sistem sam racuna odgovor."), pitanje["tip"],
             u_json(opcije) if isinstance(opcije, list) else None,
             f"{pitanje['min']}-{pitanje['max']}" if "min" in pitanje else None,
             "; ".join(dict.fromkeys(uslovi.get(pid, ["uvek"]))), modul))
    veza.executemany(
        "INSERT INTO answers (question_id, oznaka, vrednost, sledece_pitanje, "
        "efekti) VALUES (?, ?, ?, ?, ?)", redovi)


def _napuni_tabulature(veza):
    id_akorda = {
        (osnova, tip): chord_id for chord_id, osnova, tip in veza.execute(
            "SELECT c.id, c.osnova, t.simbol FROM chords c "
            "JOIN chord_types t ON t.id = c.tip_id")
    }
    for tab_id, red in enumerate(TABULATURE, start=1):
        naziv, tip, zanr, tonalitet, tezina, bpm, takt, akordi, sadrzaj = red
        nazivi = akordi.split()
        lista = [procitaj_akord(a) for a in nazivi]
        if isinstance(sadrzaj, str):
            tekst = ispisi_tab(
                generisi_tab(izaberi_prstorede(lista), sadrzaj, takt), nazivi)
        else:
            tekst = ispisi_tab([procitaj_tonove(t) for t in sadrzaj])
        veza.execute(
            "INSERT INTO tabs VALUES (?, ?, ?, ?, ?, 'EADGBE', ?, ?, ?, ?, ?)",
            (tab_id, naziv, tip, zanr, tonalitet, tezina, bpm, takt, IZVOR, tekst))
        veza.executemany(
            "INSERT INTO tab_chords VALUES (?, ?, ?)",
            [(tab_id, id_akorda[akord.osnova, akord.tip], i)
             for i, akord in enumerate(dict.fromkeys(lista), start=1)])


def napravi_bazu(putanja, sesije=()):
    """Bazu pravi pod privremenim imenom, pa je tek gotovu stavlja na mesto.
    Ako se program prekine usred posla, ne ostaje poluprazan fajl. sesije su
    redovi (vreme, moduli, cinjenice, rezultat) preneti iz starije baze."""
    os.makedirs(os.path.dirname(os.path.abspath(putanja)), exist_ok=True)
    privremena = f"{putanja}.novo"
    if os.path.exists(privremena):
        os.remove(privremena)
    veza = sqlite3.connect(privremena)
    try:
        veza.executescript(SEMA)
        napuni(veza)
        veza.executemany(DODAJ_SESIJU, sesije)
        veza.execute(f"PRAGMA user_version = {VERZIJA}")
        veza.commit()
    finally:
        veza.close()
    os.replace(privremena, putanja)


def procitaj_verziju(putanja):
    veza = sqlite3.connect(putanja)
    try:
        return veza.execute("PRAGMA user_version").fetchone()[0]
    finally:
        veza.close()


def nadogradi_bazu(putanja):
    """Iz starije verzije u trenutnu. Znanje se pravi iznova iz seed podataka, a
    sacuvane sesije se prenose. Stari fajl se menja tek kada je novi gotov."""
    kolona = "modul" if procitaj_verziju(putanja) == 1 else "moduli"
    veza = sqlite3.connect(putanja)
    try:
        sesije = veza.execute(
            f"SELECT vreme, {kolona}, cinjenice, rezultat FROM sessions "
            "ORDER BY id").fetchall()
    finally:
        veza.close()
    napravi_bazu(putanja, spoji_module(sesije) if kolona == "modul" else sesije)


def spoji_module(redovi):
    """Redovi iz verzije 1 upisani u istom trenutku su moduli jedne sesije, pa
    postaju jedan red."""
    return [
        red_sesije(vreme, [
            (modul, json.loads(cinjenice), json.loads(rezultat))
            for _, modul, cinjenice, rezultat in grupa])
        for vreme, grupa in groupby(redovi, key=lambda red: red[0])
    ]


# --------------------------------------------------------------------------
# Upiti
# --------------------------------------------------------------------------
class Baza:
    def __init__(self, putanja=PUTANJA):
        try:
            if not os.path.exists(putanja):
                napravi_bazu(putanja)
            elif 1 <= procitaj_verziju(putanja) < VERZIJA:
                nadogradi_bazu(putanja)
            verzija = procitaj_verziju(putanja)
        except (sqlite3.Error, OSError, ValueError) as greska:
            raise GreskaBaze(
                f"Baza {putanja} ne moze da se otvori: {greska}") from greska
        if verzija != VERZIJA:
            raise GreskaBaze(
                f"Fajl {putanja} nije ispravna GitarExpert baza. Obrisite ga ili "
                "premestite, pa ponovo pokrenite program da napravi novu.")
        self.veza = sqlite3.connect(putanja)
        self.veza.row_factory = sqlite3.Row
        imenik.napuni(self.izvodaci())

    def zatvori(self):
        self.veza.close()

    def broj_zapisa(self):
        return {
            tabela: self.veza.execute(f"SELECT COUNT(*) FROM {tabela}").fetchone()[0]
            for tabela in TABELE
        }

    # Akordi i prstoredi --------------------------------------------------
    def formule(self):
        """{simbol: (intervali, opcioni tonovi)}"""
        return {
            red["simbol"]: (json.loads(red["intervali"]),
                            json.loads(red["opcioni_tonovi"]))
            for red in self.veza.execute("SELECT * FROM chord_types ORDER BY id")
        }

    def tip_akorda(self, simbol):
        return dict(self.veza.execute(
            "SELECT * FROM chord_types WHERE simbol = ?", (simbol,)).fetchone())

    def prstoredi(self, akord):
        """Prstoredi iz baze, prvo najbolji. Akord sa posebnim basom (C/E) nije
        u bazi, pa se njegov prstored racuna istim algoritmom."""
        if akord.bas is not None:
            return list(generisi_prstorede(akord)) or self.prstoredi(
                Akord(akord.osnova, akord.tip))
        return [self._prstored(red) for red in self.veza.execute(
            "SELECT f.* FROM fingerings f JOIN chords c ON c.id = f.chord_id "
            "JOIN chord_types t ON t.id = c.tip_id "
            "WHERE c.osnova = ? AND t.simbol = ? ORDER BY f.id", akord[:2])]

    def dozvoljeni_prstoredi(self, max_tezina=5, barre=True, max_raspon=4,
                             max_prsti=4):
        """{(osnova, tip): prstored} za akorde koji zadovoljavaju ogranicenja
        sesije (upit za M1 iz poglavlja 7.5). Uzima se uobicajeni prstored, a
        drugi samo ako prvi ne prolazi ogranicenja."""
        dozvoljeni = {}
        for red in self.veza.execute(
            "SELECT c.osnova, t.simbol, f.* FROM fingerings f "
            "JOIN chords c ON c.id = f.chord_id "
            "JOIN chord_types t ON t.id = c.tip_id "
            "WHERE f.tezina <= ? AND f.barre <= ? AND f.raspon <= ? "
            "ORDER BY f.id", (max_tezina, int(barre), max_raspon),
        ):
            prstored = self._prstored(red)
            if prstored.broj_prstiju <= max_prsti:
                dozvoljeni.setdefault((red["osnova"], red["simbol"]), prstored)
        return dozvoljeni

    @staticmethod
    def _prstored(red):
        return Prstored(
            procitaj_zice(red["zice"]), tuple(map(int, red["prsti"].split())),
            bool(red["barre"]), red["raspon"], red["tezina"])

    # Pravila, saveti i sabloni -------------------------------------------
    def pravila(self):
        return [
            {**dict(red), "uslovi": json.loads(red["uslovi"]),
             "zakljucak": json.loads(red["zakljucak"])}
            for red in self.veza.execute("SELECT * FROM rules ORDER BY rowid")
        ]

    def saveti(self):
        """{id: savet}"""
        return {red["id"]: dict(red) for red in self.veza.execute("SELECT * FROM advice")}

    def sabloni(self):
        return [
            {**dict(red), "zanrovi": json.loads(red["zanrovi"]),
             "raspolozenja": json.loads(red["raspolozenja"])}
            for red in self.veza.execute(
                "SELECT * FROM progression_templates ORDER BY id")
        ]

    def recnik(self):
        """Pojmovi po abecedi, sa objasnjenjem i oblicima za prepoznavanje."""
        return [
            {**dict(red), "oblici": json.loads(red["oblici"])}
            for red in self.veza.execute(
                "SELECT * FROM glossary ORDER BY pojam COLLATE NOCASE")
        ]

    # Izvodaci ------------------------------------------------------------
    def izvodaci(self):
        """Izvodaci po abecedi. Osobine izvodaca prepisuju osobine zanra: ko ima
        bar jednu svoju, od zanra ne preuzima nijednu."""
        zanra, svoje = {}, {}
        for zanr, osobina, cf in self.veza.execute(
                "SELECT zanr, osobina, cf FROM genre_traits ORDER BY rowid"):
            zanra.setdefault(zanr, {})[osobina] = cf
        for naziv, osobina, cf in self.veza.execute(
                "SELECT izvodjac, osobina, cf FROM artist_traits ORDER BY rowid"):
            svoje.setdefault(naziv, {})[osobina] = cf
        return [
            Izvodac(naziv, zanr_aplikacije, zanr,
                    svoje.get(naziv) or zanra.get(zanr, {}), naziv in svoje)
            for naziv, zanr, zanr_aplikacije in self.veza.execute(
                "SELECT izvodjac, zanr, zanr_aplikacije FROM artists "
                "ORDER BY izvodjac COLLATE NOCASE")
        ]

    # Tabulature ----------------------------------------------------------
    def tabulature(self):
        """Sve tabulature, a uz svaku i njeni akordi (Akord) po redu."""
        akordi = {}
        for red in self.veza.execute(
            "SELECT tc.tab_id, c.osnova, t.simbol FROM tab_chords tc "
            "JOIN chords c ON c.id = tc.chord_id "
            "JOIN chord_types t ON t.id = c.tip_id ORDER BY tc.tab_id, tc.redni_broj"
        ):
            akordi.setdefault(red["tab_id"], []).append(
                Akord(red["osnova"], red["simbol"]))
        return [
            {**dict(red), "akordi": akordi[red["id"]]}
            for red in self.veza.execute("SELECT * FROM tabs ORDER BY id")
        ]

    def tabulature_sa_akordima(self, poznati):
        """Nazivi tabulatura ciji su svi akordi medu poznatima (upit za M6 iz
        poglavlja 7.5)."""
        uslov = " OR ".join(["(c.osnova = ? AND t.simbol = ?)"] * len(poznati)) or "0"
        parametri = [deo for akord in poznati for deo in akord[:2]]
        return [red["naziv"] for red in self.veza.execute(
            "SELECT naziv FROM tabs WHERE NOT EXISTS ("
            " SELECT 1 FROM tab_chords tc JOIN chords c ON c.id = tc.chord_id"
            " JOIN chord_types t ON t.id = c.tip_id"
            f" WHERE tc.tab_id = tabs.id AND NOT ({uslov})) ORDER BY tezina, id",
            parametri)]

    # Sesije --------------------------------------------------------------
    def sacuvaj_sesiju(self, zapisi, id_sesije=None):
        """Upisuje celu sesiju u jedan red i vraca njegov id. zapisi su (modul,
        odgovori, rezultat) za svaki zavrsen modul. Ako je id_sesije zadat,
        menja se taj red (sesija je nastavljena posle cuvanja)."""
        vreme = datetime.now().isoformat(sep=" ", timespec="seconds")
        red = red_sesije(vreme, zapisi)
        try:
            with self.veza:
                if id_sesije is not None:
                    izmena = self.veza.execute(
                        "UPDATE sessions SET vreme = ?, moduli = ?, cinjenice = ?, "
                        "rezultat = ? WHERE id = ?", (*red, id_sesije))
                    if izmena.rowcount:
                        return id_sesije
                return self.veza.execute(DODAJ_SESIJU, red).lastrowid
        except sqlite3.Error as greska:
            raise GreskaBaze(f"Rezultat nije sacuvan: {greska}") from greska

    def sesije(self):
        """Sacuvane sesije, najnovije prve. cinjenice i rezultat su recnici
        {modul: ...}."""
        return [
            {**dict(red), "moduli": json.loads(red["moduli"]),
             "cinjenice": json.loads(red["cinjenice"]),
             "rezultat": json.loads(red["rezultat"])}
            for red in self.veza.execute(
                "SELECT * FROM sessions ORDER BY vreme DESC, id DESC")
        ]

    def obrisi_sesiju(self, id_sesije):
        try:
            with self.veza:
                self.veza.execute("DELETE FROM sessions WHERE id = ?", (id_sesije,))
        except sqlite3.Error as greska:
            raise GreskaBaze(f"Sesija nije obrisana: {greska}") from greska
