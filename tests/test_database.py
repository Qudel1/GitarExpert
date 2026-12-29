"""Baza: automatsko pravljenje, broj zapisa i ispravnost podataka (7.3, 7.5)."""

import json
import sqlite3

import pytest

import database
from common import KRAJ
from database import Baza, GreskaBaze
from fingering import opisi_prstored
from helpers import svi_prelazi
from inference import POREDENJA
from music import (
    LESTVICE, STANDARDNI_STIM, STIMOVI, Akord, je_dijatonski, klase_akorda,
    procitaj_akord, procitaj_tonalitet,
)
from progressions import pretvori
from questions import MODULI
from seed_music import BLUES_FORME, NASLOVI, TABULATURE
from tablature import NAJVISI_PRAG_TABA, OBRASCI, pragovi, procitaj_tab

# Tabela 9 iz dokumentacije. Pitanja su 111 iz poglavlja 4 i P101 (nema P100 i
# P102), a pravila R61-R69 su dodata.
OCEKIVANO = {
    "chord_types": 20, "chords": 240, "fingerings": 480,
    "progression_templates": 40, "rules": 69, "questions": 112, "advice": 30,
    "tabs": 60, "glossary": 47, "artists": 350, "genre_traits": 33,
    "artist_traits": 94, "sessions": 0,
}


def upit(baza, sql, *parametri):
    return [tuple(red) for red in baza.veza.execute(sql, parametri)]


def test_baza_se_pravi_i_puni_pri_prvom_pokretanju(tmp_path):
    putanja = tmp_path / "gitarexpert.db"
    baza = Baza(str(putanja))
    broj = baza.broj_zapisa()
    baza.zatvori()
    assert putanja.exists()
    assert list(tmp_path.iterdir()) == [putanja]  # bez privremenih fajlova
    assert {t: broj[t] for t in OCEKIVANO} == OCEKIVANO
    assert 270 <= broj["answers"] <= 300
    assert 170 <= broj["tab_chords"] <= 190
    assert sum(broj.values()) >= 1450
    assert database.PUTANJA.endswith("gitarexpert.db")


def test_drugo_pokretanje_koristi_istu_bazu(tmp_path):
    putanja = str(tmp_path / "gitarexpert.db")
    prva = Baza(putanja)
    prva.sacuvaj_sesiju([("M1", {"P1": "Ne znam"}, {"akordi": ["Em"]})])
    prva.zatvori()
    druga = Baza(putanja)
    assert druga.sesije()[0]["cinjenice"] == {"M1": {"P1": "Ne znam"}}
    assert druga.broj_zapisa()["chords"] == 240
    druga.zatvori()


def test_ostatak_prekinutog_pravljenja_ne_smeta(tmp_path):
    (tmp_path / "gitarexpert.db.novo").write_bytes(b"pola baze")
    baza = Baza(str(tmp_path / "gitarexpert.db"))
    assert baza.broj_zapisa()["chords"] == 240
    baza.zatvori()


@pytest.mark.parametrize("sadrzaj", [b"ovo nije baza podataka" * 50, b""])
def test_neispravan_fajl_daje_jasnu_poruku_i_ne_brise_se(tmp_path, sadrzaj):
    putanja = tmp_path / "gitarexpert.db"
    putanja.write_bytes(sadrzaj)
    with pytest.raises(GreskaBaze, match="gitarexpert.db"):
        Baza(str(putanja))
    assert putanja.read_bytes() == sadrzaj


def test_kolone_kao_u_poglavlju_7_3(baza):
    kolone = {
        tabela: {red[1] for red in upit(baza, f"PRAGMA table_info({tabela})")}
        for tabela in database.TABELE
    }
    for tabela, trazene in {
        "chord_types": "id simbol intervali opcioni_tonovi opis karakter",
        "chords": "id osnova tip_id naziv",
        "fingerings": "id chord_id zice prsti barre raspon tezina stim",
        "progression_templates":
            "id rimski_brojevi mod zanrovi raspolozenja tezina_sablona",
        "rules": "id naziv uslovi zakljucak cf prioritet objasnjenje",
        "questions": "id tekst razlog tip_odgovora opcije min_max "
                     "uslov_pojavljivanja modul",
        "answers": "id question_id oznaka vrednost sledece_pitanje efekti",
        "advice": "id simptom savet vezba",
        "sessions": "id vreme moduli cinjenice rezultat",
        "tabs": "id naziv tip zanr tonalitet stim tezina bpm izvor tab_text",
        "tab_chords": "tab_id chord_id redni_broj",
    }.items():
        assert set(trazene.split()) <= kolone[tabela]
    assert upit(baza, "PRAGMA foreign_key_check") == []


# --------------------------------------------------------------------------
# Akordi i prstoredi
# --------------------------------------------------------------------------
@pytest.mark.parametrize("naziv, zice", [
    ("C", "x 3 2 0 1 0"), ("G", "3 2 0 0 0 3"), ("D", "x x 0 2 3 2"),
    ("Em", "0 2 2 0 0 0"), ("Am", "x 0 2 2 1 0"), ("F", "1 3 3 2 1 1"),
    ("Bb", "x 1 3 3 3 1"), ("Gm", "3 5 5 3 3 3"), ("E7", "0 2 0 1 0 0"),
    ("Bm", "x 2 4 4 3 2"), ("Dm7", "x x 0 2 1 1"), ("Cmaj7", "x 3 2 0 0 0"),
])
def test_poznati_hvatovi_su_u_bazi(baza, naziv, zice):
    redovi = upit(baza, "SELECT f.zice FROM fingerings f JOIN chords c "
                        "ON c.id = f.chord_id WHERE c.naziv = ?", naziv)
    assert (zice,) in redovi


def test_c_dur_ima_tonove_c_e_g(baza):
    (osnova, intervali), = upit(
        baza, "SELECT c.osnova, t.intervali FROM chords c JOIN chord_types t "
              "ON t.id = c.tip_id WHERE c.naziv = 'C'")
    assert [(osnova + i) % 12 for i in json.loads(intervali)] == [0, 4, 7]


def test_svaki_prstored_u_bazi_daje_tonove_svog_akorda(baza):
    otvorene = [midi for _, midi in STIMOVI[STANDARDNI_STIM]]
    provereno = 0
    for osnova, tip in upit(baza, "SELECT c.osnova, t.simbol FROM chords c "
                                  "JOIN chord_types t ON t.id = c.tip_id"):
        akord = Akord(osnova, tip)
        for p in baza.prstoredi(akord):
            note = [m + prag for m, prag in zip(otvorene, p.zice) if prag is not None]
            assert {n % 12 for n in note} <= klase_akorda(akord)
            assert min(note) % 12 == osnova
            assert opisi_prstored(p.zice) == p
            provereno += 1
    assert provereno == 480


def test_dozvoljeni_prstoredi_postuju_ogranicenja(baza):
    dozvoljeni = baza.dozvoljeni_prstoredi(max_tezina=2, barre=False, max_raspon=3)
    assert dozvoljeni
    for p in dozvoljeni.values():
        assert p.tezina <= 2 and not p.barre and p.raspon <= 3
    assert (0, "") in dozvoljeni      # C
    assert (5, "") not in dozvoljeni  # F je barre (TC10)


def test_akord_sa_basom_dobija_prstored(baza):
    prvi = baza.prstoredi(procitaj_akord("C/E"))[0]
    najdublja = next(i for i, prag in enumerate(prvi.zice) if prag is not None)
    midi = STIMOVI[STANDARDNI_STIM][najdublja][1] + prvi.zice[najdublja]
    assert midi % 12 == 4


# --------------------------------------------------------------------------
# Pitanja i odgovori
# --------------------------------------------------------------------------
@pytest.mark.parametrize("modul", list(MODULI))
def test_prelazi_u_bazi_su_isti_kao_u_programu(baza, modul):
    u_bazi = {
        (pid, cilj)
        for pid, ciljevi in upit(
            baza, "SELECT question_id, sledece_pitanje FROM answers a JOIN "
                  "questions q ON q.id = a.question_id WHERE q.modul = ?", modul)
        for cilj in ciljevi.split(",")
    }
    # Dugme Preskoci nije odgovor, pa ga nema u tabeli answers.
    assert u_bazi == svi_prelazi(modul) - {("P64", "P67")}


def test_pitanja_imaju_razlog_i_uslov(baza):
    redovi = upit(baza, "SELECT id, tekst, razlog, uslov_pojavljivanja, modul "
                        "FROM questions")
    assert all(all(red) for red in redovi)
    uslovi = {red[0]: red[3] for red in redovi}
    assert uslovi["P3b"] == "P3 = Blues"
    assert uslovi["P0"] == "P99 = Drugi modul"
    for pid, modul in ((r[0], r[4]) for r in redovi):
        assert modul == "sesija" or pid in MODULI[modul]["pitanja"]
    oznake = {red[0] for red in redovi} | {KRAJ, "prvo pitanje modula"}
    for (ciljevi,) in upit(baza, "SELECT sledece_pitanje FROM answers"):
        assert set(ciljevi.split(",")) <= oznake


# --------------------------------------------------------------------------
# Pravila, sabloni i tabulature
# --------------------------------------------------------------------------
def test_pravila_su_ispravno_zapisana(baza):
    pravila = baza.pravila()
    saveti = baza.saveti()
    assert [p["id"] for p in pravila] == [f"R{i}" for i in range(1, 70)]
    upotrebljeni = set()
    for pravilo in pravila:
        assert pravilo["uslovi"] and pravilo["zakljucak"] and pravilo["objasnjenje"]
        assert 0 < pravilo["cf"] <= 1
        assert all(uslov["op"] in POREDENJA for uslov in pravilo["uslovi"])
        for zakljucak in pravilo["zakljucak"]:
            if zakljucak["action"] == "advice":
                upotrebljeni.add(zakljucak["id"])
    # Svaki savet moze da se dobije pravilom, osim opsteg (30).
    assert upotrebljeni == set(saveti) - {30}


def test_sabloni_su_ispravni(baza):
    for sablon in baza.sabloni():
        mod = sablon["mod"]
        akordi = pretvori(sablon["rimski_brojevi"], 0, mod)
        lestvica = set(LESTVICE[mod])
        assert all(akord.osnova in lestvica for akord in akordi)
        if sablon["zanrovi"] != ["Blues"]:
            tonalitet = "C dur" if mod == "dur" else "C mol"
            assert 3 <= len(akordi) <= 8
            assert all(je_dijatonski(akord, tonalitet) for akord in akordi)
    svi = {s["rimski_brojevi"] for s in baza.sabloni()}
    assert all(set(forme) <= svi for forme in BLUES_FORME.values())
    broj_taktova = {
        forma: {rimski.count("-") + 1 for rimski in rimski_brojevi}
        for forma, rimski_brojevi in BLUES_FORME.items()
    }
    assert broj_taktova["12-taktni (I-IV-V)"] == {12}
    assert broj_taktova["8-taktni"] == {8}


@pytest.mark.parametrize("red", TABULATURE, ids=lambda red: red[0])
def test_tabulatura_je_muzicki_ispravna(baza, red):
    naziv, _, _, tonalitet, _, _, takt, akordi, sadrzaj = red
    tab = next(t for t in baza.tabulature() if t["naziv"] == naziv)
    taktovi, natpisi = procitaj_tab(tab["tab_text"])
    assert all(0 <= prag <= NAJVISI_PRAG_TABA for prag in pragovi(taktovi))
    assert set(tab["akordi"]) == {procitaj_akord(a) for a in akordi.split()}
    otvorene = {6 - i: midi for i, (_, midi) in enumerate(STIMOVI[STANDARDNI_STIM])}

    def tonovi(jedan_takt):
        return {(otvorene[z] + p) % 12 for dogadaj in jedan_takt
                for z, p in dogadaj.items()}

    if isinstance(sadrzaj, str):
        # Svaki takt sadrzi samo tonove akorda koji je iznad njega napisan.
        assert natpisi == akordi.split()
        for jedan_takt, natpis in zip(taktovi, natpisi):
            assert len(jedan_takt) == len(OBRASCI[sadrzaj, takt])
            assert tonovi(jedan_takt) <= klase_akorda(procitaj_akord(natpis))
    else:
        # Melodija ostaje u lestvici; blues sme i snizeni peti stepen.
        tonika, mod = procitaj_tonalitet(tonalitet)
        lestvica = {(tonika + s) % 12 for s in LESTVICE[mod]}
        dozvoljeno = lestvica | {(tonika + 6) % 12} if "Blues" in red[2] else lestvica
        assert set().union(*map(tonovi, taktovi)) <= dozvoljeno


def test_naslovi_su_jedinstveni_i_nisu_tude_pesme():
    assert len(set(NASLOVI)) == len(NASLOVI) == 60
    assert {red[1] for red in TABULATURE} == {"Vezba", "Pesma", "Riff", "Solo"}


def test_tabulature_samo_sa_poznatim_akordima(baza):
    poznati = [procitaj_akord(a) for a in ("Em", "C", "G", "D")]  # TC14
    nazivi = baza.tabulature_sa_akordima(poznati)
    ocekivano = {
        t["naziv"] for t in baza.tabulature() if set(t["akordi"]) <= set(poznati)}
    assert set(nazivi) == ocekivano != set()
    assert baza.tabulature_sa_akordima([]) == []


def test_cela_sesija_je_jedan_red(tmp_path):
    baza = Baza(str(tmp_path / "gitarexpert.db"))
    m1 = ("M1", {"P1": "Ne znam"}, {"naslov": "Preporucene progresije"})
    m4 = ("M4", {"P40": "Problem sa stimom"}, {"naslov": "Saveti"})
    prva = baza.sacuvaj_sesiju([m1])
    assert baza.sacuvaj_sesiju([m1, m4], prva) == prva  # nastavljena sesija
    druga = baza.sacuvaj_sesiju([m4])
    assert druga != prva
    sesije = {sesija["id"]: sesija for sesija in baza.sesije()}
    assert {i: s["moduli"] for i, s in sesije.items()} == {
        prva: ["M1", "M4"], druga: ["M4"]}
    assert sesije[prva]["cinjenice"] == {"M1": m1[1], "M4": m4[1]}
    assert sesije[prva]["rezultat"] == {"M1": m1[2], "M4": m4[2]}
    # Ako je red u meduvremenu obrisan, sesija dobija nov.
    baza.veza.execute("DELETE FROM sessions")
    baza.sacuvaj_sesiju([m1], prva)
    assert [s["moduli"] for s in baza.sesije()] == [["M1"]]
    baza.zatvori()


def napravi_verziju_1(putanja, redovi):
    """Baza kakvu je pravila ranija verzija: sessions ima red po modulu."""
    veza = sqlite3.connect(putanja)
    veza.execute("CREATE TABLE sessions (id INTEGER PRIMARY KEY, vreme TEXT, "
                 "modul TEXT, cinjenice TEXT, rezultat TEXT)")
    veza.executemany("INSERT INTO sessions (vreme, modul, cinjenice, rezultat) "
                     "VALUES (?, ?, ?, ?)", redovi)
    veza.execute("PRAGMA user_version = 1")
    veza.commit()
    veza.close()


def test_stara_baza_se_nadograduje_i_cuva_sesije(tmp_path):
    putanja = tmp_path / "gitarexpert.db"
    napravi_verziju_1(putanja, [
        ("2026-12-29 15:51:42", "M1", '{"P1": "Ne znam"}', '{"naslov": "A"}'),
        ("2026-12-29 15:51:42", "M2", '{"P27": "Em"}', '{"naslov": "B"}'),
        ("2026-12-29 18:00:00", "M1", '{"P1": "Vise"}', '{"naslov": "C"}'),
    ])
    baza = Baza(str(putanja))
    assert [(s["vreme"], s["moduli"]) for s in baza.sesije()] == [
        ("2026-12-29 18:00:00", ["M1"]), ("2026-12-29 15:51:42", ["M1", "M2"])]
    assert baza.sesije()[1]["cinjenice"] == {
        "M1": {"P1": "Ne znam"}, "M2": {"P27": "Em"}}
    assert baza.sesije()[1]["rezultat"]["M2"] == {"naslov": "B"}
    assert baza.broj_zapisa()["chords"] == 240
    baza.zatvori()
    ponovo = Baza(str(putanja))  # druga nadogradnja nije potrebna
    assert len(ponovo.sesije()) == 2
    ponovo.zatvori()
    assert list(tmp_path.iterdir()) == [putanja]


def test_verzija_2_dobija_recnik_a_sesije_ostaju_iste(tmp_path):
    putanja = str(tmp_path / "gitarexpert.db")
    baza = Baza(putanja)
    for modul in ("M1", "M4"):
        baza.sacuvaj_sesiju([(modul, {"P1": "Ne znam"}, {"naslov": modul})])
    pre = baza.sesije()
    baza.veza.execute("DROP TABLE glossary")  # tako je izgledala verzija 2
    baza.veza.execute("PRAGMA user_version = 2")
    baza.veza.commit()
    baza.zatvori()
    nova = Baza(putanja)
    assert nova.broj_zapisa()["glossary"] == 47
    assert nova.sesije() == pre
    nova.zatvori()
    assert database.procitaj_verziju(putanja) == database.VERZIJA


def test_verzija_3_dobija_izvodace_a_sesije_ostaju_iste(tmp_path):
    putanja = str(tmp_path / "gitarexpert.db")
    baza = Baza(putanja)
    baza.sacuvaj_sesiju([
        ("M1", {"P1": "Ne znam", "P3a": "Nirvana"}, {"naslov": "A", "blokovi": []}),
        ("M5", {"P50": "Barre akordi"}, {"naslov": "B", "blokovi": []})])
    baza.sacuvaj_sesiju([("M2", {"P27": "Em"}, {"naslov": "C", "blokovi": []})])
    pre = baza.sesije()
    with baza.veza:  # tako je izgledala verzija 3
        for tabela in ("artist_traits", "genre_traits", "artists"):
            baza.veza.execute(f"DROP TABLE {tabela}")
        baza.veza.execute("DELETE FROM rules WHERE rowid > 61")
    baza.veza.execute("PRAGMA user_version = 3")
    baza.zatvori()
    nova = Baza(putanja)
    broj = nova.broj_zapisa()
    assert {t: broj[t] for t in OCEKIVANO} == {**OCEKIVANO, "sessions": 2}
    assert nova.sesije() == pre
    nova.zatvori()
    assert database.procitaj_verziju(putanja) == database.VERZIJA == 4


def test_neuspela_nadogradnja_ne_dira_stari_fajl(tmp_path):
    putanja = tmp_path / "gitarexpert.db"
    napravi_verziju_1(putanja, [("2026-12-29", "M1", "nije json", "{}")])
    pre = putanja.read_bytes()
    with pytest.raises(GreskaBaze, match="gitarexpert.db"):
        Baza(str(putanja))
    assert putanja.read_bytes() == pre


def test_greska_pri_upisu_sesije(tmp_path):
    baza = Baza(str(tmp_path / "gitarexpert.db"))
    baza.veza.execute("DROP TABLE sessions")
    with pytest.raises(GreskaBaze, match="nije sacuvan"):
        baza.sacuvaj_sesiju([("M1", {}, {})])
    baza.zatvori()
    with pytest.raises(sqlite3.ProgrammingError):
        baza.veza.execute("SELECT 1")
