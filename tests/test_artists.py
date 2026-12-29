"""Izvodaci: CSV fajlovi, prepoznavanje, uticaj na M1 i pretraga u M6."""

import csv
import json
from pathlib import Path

import pytest
from PyQt6.QtCore import Qt
from PyQt6.QtTest import QTest

import database
from artists import OSOBINE, ZANR_APLIKACIJE, imenik, kljuc_imena, spoji_osobine
from common import ZANROVI
from database import Baza, GreskaBaze
from facts import napravi_memoriju
from flow import Tok
from helpers import prodji, udji_u_modul
from questions import OPCIJA_ZA_MODUL
from questions_m6 import pronadi_naslove
from results import izvedi
from test_results import KRAJ_M6, TRAZENJE, izlaz, m1, podaci, tekst

PODACI = Path(database.PODACI)
POP, METAL = "Pop / rok", "Metal / punk"


@pytest.fixture(autouse=True)
def _baza_puni_imenik(baza):
    """Imenik se puni kada se baza otvori."""


def csv_redovi(ime):
    with open(PODACI / ime, encoding="utf-8-sig", newline="") as fajl:
        return [tuple(red) for red in csv.reader(fajl)][1:]


def upit(baza, sql):
    return [tuple(red) for red in baza.veza.execute(sql)]


# --------------------------------------------------------------------------
# Fajlovi i tabele
# --------------------------------------------------------------------------
def test_tabele_su_iste_kao_fajlovi_u_projektu(baza):
    """Bez ijednog dodatog, izostavljenog ili promenjenog podatka."""
    assert PODACI == Path(database.__file__).resolve().parent / "data"
    assert sorted(upit(baza, "SELECT izvodjac, zanr FROM artists")) == sorted(
        csv_redovi("izvodjaci.csv"))
    for tabela, prva in (("genre_traits", "zanr"), ("artist_traits", "izvodjac")):
        assert sorted(upit(baza, f"SELECT {prva}, osobina, cf FROM {tabela}")) == sorted(
            (a, osobina, float(cf)) for a, osobina, cf in csv_redovi(f"{tabela}.csv"))


def test_zanrovi_su_preslikani_na_postojece(baza):
    parovi = set(upit(baza, "SELECT DISTINCT zanr, zanr_aplikacije FROM artists"))
    assert parovi == set(ZANR_APLIKACIJE.items())
    assert {zanr for _, zanr in parovi} <= set(ZANROVI)


@pytest.mark.parametrize("fajl, red, poruka", [
    ("izvodjaci.csv", "Novi,opera", "opera"),
    ("genre_traits.csv", "rok,nepoznata,0.5", "nepoznata"),
    ("genre_traits.csv", "rok,brz_tempo,1.5", "CHECK"),
    ("artist_traits.csv", "Niko,distorzija,0.5", "Niko"),
    ("artist_traits.csv", "Nirvana,distorzija", "kolone"),
])
def test_greska_u_fajlu_se_prijavljuje(tmp_path, monkeypatch, fajl, red, poruka):
    for ime in ("izvodjaci.csv", "genre_traits.csv", "artist_traits.csv"):
        sadrzaj = (PODACI / ime).read_text(encoding="utf-8")
        (tmp_path / ime).write_text(
            sadrzaj + (f"{red}\n" if ime == fajl else ""), encoding="utf-8")
    monkeypatch.setattr(database, "PODACI", str(tmp_path))
    with pytest.raises(GreskaBaze, match=poruka):
        Baza(str(tmp_path / "gitarexpert.db"))
    assert not (tmp_path / "gitarexpert.db").exists()


# --------------------------------------------------------------------------
# Prepoznavanje i osobine
# --------------------------------------------------------------------------
@pytest.mark.parametrize("tekst_unosa, nazivi", [
    ("Nirvana", ["Nirvana"]), ("  nirvana ", ["Nirvana"]),
    ("beatles", ["The Beatles"]), ("acdc", ["AC/DC"]), ("bb king", ["B.B. King"]),
    ("Nirvana, green day,Nirvana", ["Nirvana", "Green Day"]),
    ("Nirvana, Neko nepoznat", ["Nirvana"]), ("Nirv", []), ("", []), (" , ", []),
])
def test_prepoznavanje_izvodaca(tekst_unosa, nazivi):
    assert [i.naziv for i in imenik.prepoznaj(tekst_unosa)] == nazivi


def test_svako_ime_je_jednoznacno():
    kljucevi = [kljuc_imena(naziv) for naziv in imenik.nazivi]
    assert len(set(kljucevi)) == len(kljucevi) == 350 and all(kljucevi)
    assert not [n for n in imenik.nazivi if "," in n or pronadi_naslove(n)]


def test_osobine_izvodaca_prepisuju_osobine_zanra():
    beatles, pearl_jam = imenik.prepoznaj("The Beatles, Pearl Jam")
    assert beatles.zanr_iz_fajla == pearl_jam.zanr_iz_fajla == "rok"
    assert beatles.osobine == {"otvoreni_akordi": 0.8, "septakordi": 0.5}
    assert pearl_jam.osobine == {
        "power_akordi": 0.5, "otvoreni_akordi": 0.7, "barre_akordi": 0.5,
        "septakordi": 0.3, "distorzija": 0.5}
    assert (beatles.svoje, pearl_jam.svoje) == (True, False)


def test_osobine_su_cinjenice_sa_kombinovanim_cf():
    odgovori = dict(m1(P3=POP, P3a="Nirvana, Foo Fighters"))
    memorija = napravi_memoriju(odgovori)
    cf = {o: memorija.cinjenice[o].cf for o in OSOBINE if o in memorija}
    # 0.9 + 0.8 * (1 - 0.9) = 0.98 (poglavlje 6.3)
    assert cf == pytest.approx(
        {"power_akordi": 0.98, "distorzija": 0.98, "barre_akordi": 0.6})
    assert cf == pytest.approx(spoji_osobine(imenik.prepoznaj(odgovori["P3a"])))


# --------------------------------------------------------------------------
# M1
# --------------------------------------------------------------------------
def pocetnik(izvodac, **izmene):
    """Pocetnik bez barre hvata, elektricna gitara, pop / rok."""
    return m1(**{"P2": "Elektricna", "P2a": None, "P3": POP, "P3a": izvodac,
                 "P8": ["Ne znam"], **izmene})


def iskusan(izvodac, **izmene):
    return pocetnik(izvodac, **{
        "P1": "Vise od 2 godine", "P1a": 9, "P1b": ["Barre akordi"], "P6": None,
        "P6a": "Velika (raspon do 5 pragova)", "P6b": 9, **izmene})


def tipovi(rezultat_podaci):
    return {procitan.lstrip("ABCDEFG#b") for progresija in rezultat_podaci["progresije"]
            for procitan in progresija["akordi"]}


def test_nirvana_i_pocetnik_bez_barre(baza):
    rezultat = izlaz(baza, "M1", pocetnik("Nirvana"))
    p = rezultat["podaci"]
    assert len(p["progresije"]) == 3 and not p["opusteno"]
    assert tipovi(p) == {"5"}  # svi akordi su power akordi
    for blok in rezultat["blokovi"]:
        if blok["vrsta"] == "dijagrami":
            assert not any(akord["barre"] for akord in blok["akordi"])
    assert {"R1", "R2", "R62", "R66"} <= set(p["pravila"])
    # Objasnjenje navodi izvodaca i osobinu uz same akorde i u HOW delu.
    prva = p["progresije"][0]["akordi"]
    redovi = [r for b in rezultat["blokovi"] if b["vrsta"] == "stavke"
              for r in b["redovi"]]
    assert any(r.startswith(", ".join(prva)) and "Nirvana (power akordi" in r
               for r in redovi)
    kako = rezultat["blokovi"][-1]["redovi"]
    assert any(r.startswith("[R62]") and "Nirvana (power akordi, izvesnost 0.90)" in r
               and r.endswith("(izvesnost 0.81)") for r in kako)


def test_osobina_podize_cf_istih_akorda(baza):
    """Isti akordi i isti ostali odgovori: uz uzor je izvesnost veca."""
    def po_rimskom(izvodac):
        return {(x["rimski"], tuple(x["akordi"])): x["cf"]
                for x in podaci(baza, "M1", pocetnik(izvodac))["progresije"]}

    bez, sa = po_rimskom(""), po_rimskom("Oasis")
    zajednicke = bez.keys() & sa.keys()
    assert zajednicke
    assert all(sa[kljuc] > bez[kljuc] for kljuc in zajednicke)


def test_jaca_osobina_jace_podize_cf(baza):
    def cf(izvodac):
        return podaci(baza, "M1", pocetnik(izvodac, P4=["Napeto"]))["progresije"][0]["cf"]

    assert cf("") < cf("Pearl Jam") < cf("Oasis")  # otvoreni akordi: 0, 0.7, 0.85


def test_klasicna_gitara_ne_dobija_power_akorde(baza):
    rezultat = izlaz(baza, "M1", pocetnik("Nirvana", P2="Klasicna", P2a="Najlonske"))
    assert "5" not in tipovi(rezultat["podaci"])
    assert not {"R62", "R64", "R66"} & set(rezultat["podaci"]["pravila"])
    assert "power akordi ne utice na preporuku, jer ne odgovara" in tekst(rezultat)


@pytest.mark.parametrize("izmene, ocekivano", [
    ({}, True), ({"P1b": ["Bend"], "P6": "Delimicno"}, False),
    ({"P1b": ["Bend"], "P6": "Ne"}, False), ({"P1a": 2}, False),
    ({"P2": "Klasicna", "P2a": "Najlonske"}, False),
])
def test_barre_osobina_trazi_nivo_barre_i_gitaru(baza, izmene, ocekivano):
    p = podaci(baza, "M1", iskusan("Foo Fighters", **izmene))
    assert ("R64" in p["pravila"]) is ocekivano


@pytest.mark.parametrize("gitara", ["Elektricna", "Klasicna"])
def test_nijedan_izvodac_ne_krsi_ogranicenja_pocetnika(baza, gitara):
    """Svi izvodaci sa svojim osobinama i po jedan za svaki zanr bez njih."""
    preuzete = {i.zanr_iz_fajla: i.naziv for i in imenik.prepoznaj(
        ",".join(imenik.nazivi)) if not i.svoje}
    imena = [i.naziv for i in imenik.prepoznaj(",".join(imenik.nazivi)) if i.svoje]
    assert (len(imena), len(preuzete)) == (50, 7)
    zica = {"P2a": "Najlonske"} if gitara == "Klasicna" else {}
    for ime in imena + list(preuzete.values()):
        p = izvedi(baza, "M1", dict(pocetnik(ime, P2=gitara, **zica)))["podaci"]
        assert p["progresije"], ime
        assert not any("barre" in razlog for razlog in p["opusteno"]), ime
        for zapis in (z for x in p["progresije"] for z in x["prstoredi"]):
            red = baza.veza.execute(
                "SELECT barre, tezina, raspon FROM fingerings WHERE zice = ?",
                (zapis,)).fetchone()
            assert not red["barre"], ime
            assert p["opusteno"] or (red["tezina"] <= 2 and red["raspon"] <= 3), ime


@pytest.mark.parametrize("izvodac", ["Nirvana", "John Mayer"])
@pytest.mark.parametrize("tonalitet", [
    "C dur", "D mol", "F dur", "G mol", "Bb dur", "B dur"])
def test_uzor_u_tezim_tonalitetima(baza, izvodac, tonalitet):
    """Kada ni akordi po uzoru ne mogu svi da se odsviraju, sablon se odbija."""
    p = podaci(baza, "M1", pocetnik(
        izvodac, P5="Da", P5a=tonalitet, P5b=None, P5c=None))
    assert not any("barre" in razlog for razlog in p["opusteno"])
    for x in p["progresije"]:
        assert len(x["prstoredi"]) == len(x["akordi"]) and all(x["prstoredi"])


def test_izbor_iz_p8_je_vazniji_od_uzora(baza):
    rezultat = izlaz(baza, "M1", pocetnik("Nirvana", P8=["Samo trozvuci"]))
    assert tipovi(rezultat["podaci"]) <= {"", "m"}
    assert "[P8] vrste akorda ste izabrali sami" in tekst(rezultat)


def test_septakordi_po_uzoru_ostaju_u_lestvici(baza):
    p = podaci(baza, "M1", iskusan("John Mayer", P5="Da", P5a="G dur", P5b=None,
                                   P5c=None))
    akordi = {a for x in p["progresije"] for a in x["akordi"]}
    assert akordi <= {"Gmaj7", "Am7", "Bm7", "Cmaj7", "D7", "Em7"}
    assert "R65" in p["pravila"]


@pytest.mark.parametrize("izvodac, zanr, pravilo", [
    ("Metallica", METAL, "R4"), ("Ramones", METAL, "R4"),
    ("B.B. King", "Blues", "R5"), ("Joe Pass", "Dzez", "R6"),
    ("Bob Dylan", "Folk / country", "R3"), ("Taylor Swift", POP, "R24"),
])
def test_zanr_se_popunjava_prema_izvodacu(baza, izvodac, zanr, pravilo):
    # P8 se kod dzeza i metala preskace, kao kada je zanr izabran u P3.
    bez_p8 = {"P8": None} if zanr not in (POP, "Folk / country") else {}
    rezultat = izlaz(baza, "M1", pocetnik(izvodac, **bez_p8))
    p = rezultat["podaci"]
    assert (p["zanr"], p["uzori"]) == (zanr, [izvodac])
    assert pravilo in p["pravila"] and p["progresije"]
    assert ("Zanr je popunjen prema uzoru" in tekst(rezultat)) is (zanr != POP)


def test_izabran_zanr_ostaje_ako_odgovara_bar_jednom_izvodacu(baza):
    p = podaci(baza, "M1", pocetnik("Metallica, Nirvana"))
    assert (p["zanr"], p["uzori"]) == (POP, ["Metallica", "Nirvana"])


def test_prebiranje_menja_ritam_samo_kada_ga_korisnik_nije_izabrao(baza):
    def ritam(izbor):
        return podaci(baza, "M1", pocetnik(
            "Tommy Emmanuel", P10="Da", P10a=izbor))["ritam"]

    assert ritam("Bez preferencije") == "Prebiranje"
    assert ritam("6/8") == "6/8"


def test_nepoznat_izvodac_ne_menja_preporuku(baza):
    bez = izlaz(baza, "M1", pocetnik(""))
    sa = izlaz(baza, "M1", pocetnik("Neki izvodac"))
    assert sa["podaci"] == bez["podaci"]
    assert sa["blokovi"][:-1] == bez["blokovi"][:-1]
    assert "Neki izvodac" in json.dumps(sa["blokovi"][-1])


# --------------------------------------------------------------------------
# M6
# --------------------------------------------------------------------------
def do_filtera(tok, izvodac, tezina=4, vrsta=("Vezba", "Pesma", "Riff")):
    return prodji(udji_u_modul("M6", tok), [
        ("P60", TRAZENJE), ("P61", "Po nazivu ili izvodacu"), ("P62", izvodac),
        ("P64", tezina), ("P64a", list(vrsta))])


@pytest.mark.parametrize("izvodac, zanr, osobina", [
    ("Metallica", METAL, "power"), ("Nirvana", POP, "power"),
    ("Nick Drake", "Folk / country", "prebiranje"), ("Joe Pass", "Dzez", "sept"),
    ("Muddy Waters", "Blues", "sept"),
])
def test_m6_trazi_po_izvodacu(baza, izvodac, zanr, osobina):
    tok = do_filtera(Tok(lambda m, o: izvedi(baza, m, o)), izvodac)
    assert (tok.trenutno()["id"], tok.trenutno()["odgovor"]) == ("P64b", zanr)
    prodji(tok, [("P64b", zanr)] + KRAJ_M6)
    rezultat = tok.izlazi["M6"]
    tab = next(t for t in baza.tabulature()
               if t["naziv"] == rezultat["podaci"]["naziv"])
    assert {
        "power": all(a.tip == "5" for a in tab["akordi"]),
        "sept": all("7" in a.tip for a in tab["akordi"]),
        "prebiranje": tab["naziv"].startswith("Prebiranje"),
    }[osobina]
    assert rezultat["podaci"]["uzori"] == [izvodac]
    assert f"Po uzoru na {izvodac} (" in tekst(rezultat)
    assert "a ne pesme izvodaca" in tekst(rezultat)


def test_m6_naslov_i_nepoznat_unos_rade_kao_ranije(baza):
    tok = prodji(udji_u_modul("M6"), [
        ("P60", TRAZENJE), ("P61", "Po nazivu ili izvodacu"), ("P62", "valcer")])
    assert tok.trenutno()["id"] == "P62a"
    tok = do_filtera(Tok(lambda m, o: izvedi(baza, m, o)), "nema takve pesme")
    prodji(tok, [("P64b", POP)] + KRAJ_M6)
    assert "nema naslova" in tekst(tok.izlazi["M6"])
    assert tok.izlazi["M6"]["podaci"]["uzori"] == []


# --------------------------------------------------------------------------
# Prozor
# --------------------------------------------------------------------------
def otvori_p3a(prozor):
    prozor.zapocni()
    prozor.tok.dalje(OPCIJA_ZA_MODUL["M1"])
    prodji(prozor.tok, pocetnik("")[:5])
    prozor.osvezi()
    assert prozor.tok.trenutno()["id"] == "P3a"
    return prozor.pitanja.unos


def test_p3a_nudi_izvodace_i_prikazuje_osobine(prozor, aplikacija):
    unos = otvori_p3a(prozor)
    dopuna = unos.polje.completer()
    assert dopuna.model().rowCount() == 350
    assert not unos.opis.isVisible()
    prozor.activateWindow()  # lista predloga se otvara samo polju sa fokusom
    unos.polje.setFocus()
    aplikacija.processEvents()
    QTest.keyClicks(unos.polje, "nirv")
    assert dopuna.popup().isVisible()
    assert dopuna.completionCount() == 1
    QTest.keyClick(dopuna.popup(), Qt.Key.Key_Down)
    QTest.keyClick(dopuna.popup(), Qt.Key.Key_Return)
    assert prozor.pitanja.odgovor() == "Nirvana"
    assert unos.opis.isVisible()
    assert unos.opis.text() == (
        "Nirvana: zanr Pop / rok; osobine: power akordi (0.90), distorzija (0.90)")
    # Drugo ime se dopunjava posle zareza, a prvo ostaje.
    QTest.keyClicks(unos.polje, ", green d")
    QTest.keyClick(dopuna.popup(), Qt.Key.Key_Down)
    QTest.keyClick(dopuna.popup(), Qt.Key.Key_Return)
    assert prozor.pitanja.odgovor() == "Nirvana, Green Day"
    assert unos.opis.text().count("\n") == 1
    prozor.pitanja.dalje.click()
    assert prozor.tok.trenutno()["id"] == "P4"


def test_p62_nudi_naslove_i_izvodace(prozor):
    prozor.zapocni()
    prozor.tok.dalje(OPCIJA_ZA_MODUL["M6"])
    prodji(prozor.tok, [("P60", TRAZENJE), ("P61", "Po nazivu ili izvodacu")])
    prozor.osvezi()
    dopuna = prozor.pitanja.unos.polje.completer()
    assert dopuna.model().rowCount() == 60 + 350
    for unos in ("Valcer u G", "Metallica"):
        dopuna.setCompletionPrefix(unos)
        assert dopuna.completionCount() == 1
