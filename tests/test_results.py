"""Izlazi modula: primeri iz poglavlja 9 i 10 dokumentacije i sve grane."""

import itertools
import json
import random
import time

import pytest

from capo import najbolji_polozaj, opisi_polozaj
from flow import Tok
from helpers import nasumican_prolaz, prodji, udji_u_modul
from identifier import druga_imena, identifikuj
from music import ime_akorda, procitaj_akord
from output_view import PRIKAZ
from questions_m1 import PRIORITETI
from questions_m5 import NIJEDAN
from results import izvedi

STIM = "Standardni (EADGBE)"
TRAZENJE = "Da pronadem tabulaturu (pesma, riff, vezba)"
GENERISANJE = "Da dobijem tabulaturu za akord ili progresiju"


def izlaz(baza, modul, koraci):
    """Prolazi modul kroz tok i vraca ceo izlaz."""
    tok = Tok(lambda m, odgovori: izvedi(baza, m, odgovori))
    prodji(udji_u_modul(modul, tok), koraci)
    assert tok.trenutno()["id"] == "P99"
    return tok.izlazi[modul]


def podaci(baza, modul, koraci):
    return izlaz(baza, modul, koraci)["podaci"]


def tekst(rezultat):
    return json.dumps(rezultat["blokovi"])


# --------------------------------------------------------------------------
# M1
# --------------------------------------------------------------------------
def m1(**izmene):
    """Primer 9.1: pocetnik, folk, tuzno, srednji glas, bez barre hvata."""
    osnovno = {
        "P1": "Manje od 6 meseci", "P1a": 2, "P1b": ["Nista od navedenog"],
        "P2": "Akusticna", "P2a": "Celicne", "P3": "Folk / country", "P3a": "",
        "P4": ["Tuzno"], "P4a": 5, "P5": "Ne", "P5a": None, "P5b": "Srednji", "P5c": 5,
        "P6": "Ne", "P6a": "Mala (raspon do 3 praga)", "P6b": 5,
        "P6c": ["Nista od navedenog"], "P7": "4 akorda", "P7b": 100,
        "P8": ["Samo trozvuci"], "P9": PRIORITETI, "P10": "Ne",
    }
    osnovno.update(izmene)
    return [(pid, a) for pid, a in osnovno.items() if a is not None]


def m1_iskusan(zanr, **izmene):
    osnovno = {
        "P1": "Vise od 2 godine", "P1a": 9, "P1b": ["Barre akordi"],
        "P2": "Elektricna", "P3": zanr,
    }
    osnovno.update({k: a for k, a in izmene.items() if k in ("P3b", "P3c", "P3d")})
    osnovno.update({
        "P5": "Da", "P5a": izmene.get("P5a", "A dur"),
        "P6a": "Velika (raspon do 5 pragova)", "P6b": 9,
        "P6c": ["Nista od navedenog"], "P7": "4 akorda", "P7b": 100,
    })
    if zanr == "Blues":
        osnovno["P8"] = ["Ne znam"]
    osnovno.update({"P9": PRIORITETI, "P10": "Ne"})
    return list(osnovno.items())


def test_m1_primer_iz_dokumentacije(baza):
    p = podaci(baza, "M1", m1())
    prva = p["progresije"][0]
    assert prva["akordi"] == ["Em", "C", "G", "D"]
    assert prva["rimski"] == "vi-IV-I-V"
    assert prva["tonalitet"] == "G dur"
    assert prva["prosecna_tezina"] == 1.75
    assert prva["cf"] >= 0.8
    assert ["Em", "D", "C", "G"] in [x["akordi"] for x in p["progresije"]]
    assert any("Am - F - C - G" in red and "barre" in red for red in p["odbacene"])
    assert {"R1", "R2", "R3", "R7", "R10", "R12"} <= set(p["pravila"])
    assert not p["opusteno"]
    assert p["alternativa"]["tonalitet"] not in ("G dur", "A mol")


def test_m1_pocetniku_se_ne_nudi_f(baza):
    """TC10: pocetnik bez barre hvata, trazen tonalitet u kome je F."""
    p = podaci(baza, "M1", m1(P5="Da", P5a="C dur", P5b=None, P5c=None))
    assert p["progresije"]
    for progresija in p["progresije"] + [p["alternativa"]]:
        assert "F" not in progresija["akordi"]


def test_m1_opustanje_se_javlja_korisniku(baza):
    rezultat = izlaz(baza, "M1", m1(P5="Da", P5a="F# dur", P5b=None, P5c=None))
    assert rezultat["podaci"]["opusteno"]
    assert "popustio" in tekst(rezultat)


def test_m1_barre_se_ne_ukljucuje_kada_boli_ruka(baza):
    p = podaci(baza, "M1", m1(
        P5="Da", P5a="F# dur", P5b=None, P5c=None,
        P6c=["Izbegavati barre zbog bola u ruci"]))
    assert "ukljuceni su i barre hvatovi" not in p["opusteno"]
    for progresija in p["progresije"]:
        for zapis in progresija["prstoredi"]:
            assert baza_barre(baza, zapis) is False


def baza_barre(baza, zapis):
    red = baza.veza.execute(
        "SELECT barre FROM fingerings WHERE zice = ?", (zapis,)).fetchone()
    return bool(red[0])


def test_m1_rang_menja_preporuku(baza):
    """Isti odgovori, a drugi redosled u P9: kada je lakoca na vrhu, prolazi i
    progresija koja ponavlja akord A, a kada je na vrhu raznovrsnost, ne."""
    def akordi(rang):
        p = podaci(baza, "M1", m1(
            P1="Vise od 2 godine", P1a=9, P1b=["Bend"], P3="Pop / rok", P5="Da",
            P5a="A dur", P5b=None, P5c=None, P6="Da",
            P6a="Velika (raspon do 5 pragova)", P6b=9, P9=rang))
        return [progresija["akordi"] for progresija in p["progresije"]]

    ponavlja_a = ["A", "D", "A", "E"]
    assert ponavlja_a in akordi(PRIORITETI)
    assert ponavlja_a not in akordi(PRIORITETI[::-1])


def test_m1_vise_raspolozenja_pojacava_izvesnost(baza):
    """TC18: oba raspolozenja ulaze u zakljucivanje."""
    p = podaci(baza, "M1", m1(P4=["Tuzno", "Nostalgicno"]))
    assert {"R7", "R20"} <= set(p["pravila"])


def test_m1_odgovor_ne_znam_smanjuje_izvesnost(baza):
    p = podaci(baza, "M1", m1(P1="Ne znam"))
    assert all(x["cf"] <= 0.5 for x in p["progresije"])


@pytest.mark.parametrize("dodatno, akordi", [
    ({"P3b": "12-taktni (I-IV-V)"},
     "A7 A7 A7 A7 D7 D7 A7 A7 E7 D7 A7 E7"),
    ({"P3b": "Blues u molu (i-iv-v)"},
     "Am Am Am Am Dm Dm Am Am Em Dm Am Em"),
    ({"P3b": "8-taktni"}, "A7 E7 D7 D7 A7 E7 A7 E7"),
])
def test_m1_blues_forme(baza, dodatno, akordi):
    p = podaci(baza, "M1", m1_iskusan("Blues", **dodatno))
    assert p["progresije"][0]["akordi"] == akordi.split()


def test_m1_dzez_metal_i_drop_d(baza):
    dzez = podaci(baza, "M1", m1_iskusan("Dzez", P3c=5, P5a="C dur"))
    assert dzez["progresije"][0]["akordi"] == ["Cmaj7", "Am7", "Dm7", "G7"]
    metal = podaci(baza, "M1", m1_iskusan(
        "Metal / punk", P3d="Power chord progresije"))
    assert all(a.endswith("5") for x in metal["progresije"] for a in x["akordi"])
    drop_d = podaci(baza, "M1", m1_iskusan(
        "Metal / punk", P3d="Spusten stim (Drop D)", P5a="D mol"))
    assert drop_d["progresije"][0]["prstoredi"][0] == "0 0 0 x x x"
    otvoreni = podaci(baza, "M1", m1_iskusan(
        "Metal / punk", P3d="Otvoreni akordi sa distorzijom"))
    assert not any(a.endswith("5") for a in otvoreni["progresije"][0]["akordi"])


# --------------------------------------------------------------------------
# M2
# --------------------------------------------------------------------------
def m2_pragovi(zapis, tonalitet=None, ime="Automatski prema tonalitetu"):
    koraci = [("P20", "Pozicije prstiju na vratu"), ("P20a", STIM),
              ("P21", zapis.upper().split())]
    if tonalitet is not False:
        koraci += [("P22a", "Ne"), ("P23", "Da" if tonalitet else "Ne")]
        koraci += [("P23a", tonalitet)] if tonalitet else []
        koraci += [("P24", ime), ("P26", "Bilo koji"), ("P29", "Ne"), ("P28", 4)]
    return koraci


@pytest.mark.parametrize("zapis, akord, tonovi", [
    ("x 3 2 0 1 0", "C", "C E G"), ("3 2 0 0 0 3", "G", "G B D"),
    ("x 0 2 2 1 0", "Am", "A C E"), ("0 2 0 1 0 0", "E7", "E G# B D"),
    ("1 3 3 2 1 1", "F", "F A C"), ("0 3 2 0 1 0", "C/E", "E G C"),
    # TC6 u dokumentaciji ovo zove A5, ali prazna zica B daje sekundu.
    ("x 0 2 2 0 x", "Asus2", "A B E"),
    ("x 0 2 0 1 0", "Am7", "A C E G"), ("x 3 2 0 0 0", "Cmaj7", "C E G B"),
])
def test_m2_primeri_iz_tabele_11(baza, zapis, akord, tonovi):
    p = podaci(baza, "M2", m2_pragovi(zapis))
    assert (p["akord"], p["tonovi"]) == (akord, tonovi.split())


def test_m2_power_chord_interval_i_jedan_ton(baza):
    assert podaci(baza, "M2", m2_pragovi("x 0 2 2 x x", False))["akord"] == "A5"
    p = podaci(baza, "M2", m2_pragovi("x 3 2 x x x", False))
    assert (p["akord"], p["interval"]) == (None, "velika terca")
    p = podaci(baza, "M2", m2_pragovi("x x x x 1 x", False))
    assert (p["akord"], p["tonovi"]) == (None, ["C"])


def test_m2_dva_tona_su_uvek_power_chord_ili_interval(baza):
    """P22-P29 se tada ne postavljaju, pa izlaz ne sme da racuna na njih."""
    for prva, druga in itertools.combinations(range(6), 2):
        for pragovi in itertools.product("0135", repeat=2):
            zice = ["X"] * 6
            zice[prva], zice[druga] = pragovi
            p = izvedi(baza, "M2", {
                "P20": "Pozicije prstiju na vratu", "P20a": STIM, "P21": zice,
            })["podaci"]
            if len(p["tonovi"]) == 2:
                assert ("5" in (p["akord"] or "")) != ("interval" in p)


def test_m2_nepoznata_kombinacija_se_ne_izmislja(baza):
    rezultat = izlaz(baza, "M2", m2_pragovi("1 2 3 4 5 6"))
    assert rezultat["naslov"] == "Akord nije prepoznat"
    assert rezultat["podaci"]["akord"] is None


def test_m2_tonalitet_i_druga_imena(baza):
    formule = baza.formule()
    klase, bas = {9, 0, 4, 7}, 9  # A C E G
    assert ime_akorda(identifikuj(klase, bas, formule)[0].akord) == "Am7"
    druga = [ime_akorda(a) for a in druga_imena(identifikuj(klase, bas, formule))]
    assert "C6/A" in druga
    assert ime_akorda(identifikuj(klase, 0, formule)[0].akord) == "C6"


def test_m2_krstovi_i_bemoli(baza):
    zapis = "x 6 8 8 8 6"
    for izbor, akord in (("Krstovi", "D#"), ("Bemoli", "Eb")):
        assert podaci(baza, "M2", m2_pragovi(zapis, ime=izbor))["akord"] == akord
    assert podaci(baza, "M2", m2_pragovi(zapis, "Bb dur"))["akord"] == "Eb"


def test_m2_po_nazivu_i_dva_polozaja(baza):
    koraci = [("P20", "Ukucacu naziv akorda"), ("P20a", STIM), ("P27", "Bm"),
              ("P27a", ["Tonovi", "Prstored", "Tabulatura"]),
              ("P26", "Barre oblik"), ("P29", "Da"), ("P26", "Otvoreni oblik"),
              ("P29", "Ne"), ("P28", 8)]
    p = podaci(baza, "M2", koraci)
    assert p["tonovi"] == ["B", "D", "F#"]
    assert p["prstoredi"][0] == "x 2 4 4 3 2"
    assert len(p["prstoredi"]) == 2


# --------------------------------------------------------------------------
# M3
# --------------------------------------------------------------------------
GLAS = "Pesma je previsoka ili preniska za moj glas"


def m3(pomak, kapo=None, akordi="Am F C G"):
    return [("P30", akordi), ("P30a", "Ne"), ("P31", GLAS), ("P32a", "Ne"),
            ("P32", pomak), ("P33", "Ne" if kapo is None else "Da")] + (
        [] if kapo is None else [("P33a", kapo)]) + [("P37", "Samo akordi")]


def test_m3_tc7_transpozicija(baza):
    assert podaci(baza, "M3", m3(2))["akordi"] == ["Bm", "G", "D", "A"]


def test_m3_tc8_kapo(baza):
    p = podaci(baza, "M3", m3(-2, kapo=7))
    assert p["akordi"] == ["Gm", "Eb", "Bb", "F"]
    assert (p["kapo"], p["oblici"]) == (3, ["Em", "C", "G", "D"])
    assert p["tezina_bez_kapoa"] >= 14 and p["tezina_posle"] == 7


def test_m3_kapo_postuje_najvisi_prag(baza):
    assert podaci(baza, "M3", m3(-2, kapo=2))["kapo"] <= 2
    assert podaci(baza, "M3", m3(-2, kapo=0))["kapo"] == 0


@pytest.mark.parametrize("vaznost, najvise", [(10, 1), (1, 6), (5, 4)])
def test_m3_laksi_akordi(baza, vaznost, najvise):
    p = podaci(baza, "M3", [
        ("P30", "F Bb C"), ("P30a", "Da"), ("P30b", "F dur"),
        ("P31", "Zelim lakse akorde"), ("P35", ["Barre (F, Bm)"]),
        ("P36", vaznost), ("P33", "Ne"), ("P37", "Akordi sa dijagramima")])
    assert abs(p["pomak"]) <= najvise
    assert p["tezina_posle"] <= p["tezina_pre"]


@pytest.mark.parametrize("cilj, novi, akordi", [
    ("G dur", "G dur", ["G", "C", "D"]),
    ("D mol", "F dur", ["F", "Bb", "C"]),  # dur ne moze da postane mol
])
def test_m3_tacan_tonalitet(baza, cilj, novi, akordi):
    p = podaci(baza, "M3", [
        ("P30", "C F G"), ("P30a", "Da"), ("P30b", "C dur"),
        ("P31", "Zelim tacno odreden tonalitet"), ("P34", cilj), ("P33", "Ne"),
        ("P37", "Tabulatura")])
    assert (p["novi_tonalitet"], p["akordi"]) == (novi, akordi)


def test_kapo_menja_oblike_a_ne_zvuk(baza):
    akordi = [procitaj_akord(a) for a in ("F", "Bb", "C7")]
    najbolji = najbolji_polozaj(akordi, [0], 7, baza.prstoredi)
    bez = opisi_polozaj(akordi, 0, 0, baza.prstoredi)
    assert najbolji.cena < bez.cena
    for original, oblik in zip(akordi, najbolji.oblici):
        assert (oblik.osnova + najbolji.kapo) % 12 == original.osnova
        assert oblik.tip == original.tip


# --------------------------------------------------------------------------
# M4
# --------------------------------------------------------------------------
def test_m4_primer_iz_dokumentacije(baza):
    p = podaci(baza, "M4", [
        ("P40a", ""), ("P40b", 5), ("P40", "Zujanje ili prigusen zvuk"),
        ("P41", "Jedna zica"), ("P41a", ["Zica 5 (A)"]), ("P42", "Ne"),
        ("P42a", "Kaziprst"), ("P43", "Na svim akordima"),
        ("P43b", "Pre 1-6 meseci")])
    assert (p["saveti"][0]["id"], p["saveti"][0]["cf"]) == (1, 0.85)
    assert "uz prag" in p["saveti"][0]["savet"]
    assert "R13" in p["pravila"]


def bol(minuta, u_miru, mesta, dana, ometa=5):
    return [("P40a", ""), ("P40b", ometa), ("P40", "Bol u prstima ili ruci"),
            ("P44", minuta), ("P45", u_miru), ("P45a", mesta), ("P45b", dana)]


@pytest.mark.parametrize("koraci, lekar", [
    (bol(60, "Da", ["Zglob"], "5"), True),
    (bol(10, "Ne", ["Vrhovi prstiju"], "4"), True),
    (bol(10, "Ne", ["Podlaktica"], "1"), True),
    (bol(10, "Ne", ["Vrhovi prstiju"], "2"), False),
    (bol(60, "Ne", ["Rame"], "0"), False),
])
def test_m4_ozbiljan_bol_vodi_kod_lekara(baza, koraci, lekar):
    p = podaci(baza, "M4", koraci)
    assert p["lekar"] is lekar
    if lekar:
        # Uz ozbiljan bol se ne daju vezbe.
        assert "lekara" in p["saveti"][0]["savet"]
        assert {s["id"] for s in p["saveti"]} <= {10, 11, 29}


def test_m4_ocena_8_dodaje_nastavnika(baza):
    assert podaci(baza, "M4", bol(10, "Ne", ["Rame"], "1", ometa=8))["nastavnik"]
    assert not podaci(baza, "M4", bol(10, "Ne", ["Rame"], "1", ometa=7))["nastavnik"]


def test_m4_prelaz_poredi_odgovor_sa_hvatovima(baza):
    rezultat = izlaz(baza, "M4", [
        ("P40a", ""), ("P40b", 3), ("P40", "Tesko menjam akorde"),
        ("P46", ["C", "Am"]), ("P47", "Ne"), ("P47a", 2), ("P47b", 6)])
    assert "Zajednicko mesto: zica 4, prag 2; zica 2, prag 1" in tekst(rezultat)


# --------------------------------------------------------------------------
# M5
# --------------------------------------------------------------------------
def m5(cilj=(("P50", "Prvih 5 akorda"),), minuta=30, intenzitet=5, znam=None):
    znanje = [("P52", list(znam)), ("P52a", znam)] if znam else [("P52", [NIJEDAN])]
    return [*cilj, ("P51", minuta), ("P51a", ["Ponedeljak", "Petak"]), *znanje,
            ("P54", ["Pesme"]), ("P55", intenzitet)]


def novi(p):
    return [nedelja["novi"] for nedelja in p["nedelje"]]


def test_m5_primer_iz_dokumentacije(baza):
    assert novi(podaci(baza, "M5", m5())) == [["Em", "Am"], ["D", "C"], ["G"]]


@pytest.mark.parametrize("minuta, intenzitet, nedeljno", [
    (30, 2, 1), (30, 5, 2), (30, 9, 3), (10, 9, 1),
])
def test_m5_broj_novih_akorda(baza, minuta, intenzitet, nedeljno):
    p = podaci(baza, "M5", m5(minuta=minuta, intenzitet=intenzitet))
    assert p["novih_nedeljno"] == nedeljno
    assert all(len(grupa) <= nedeljno for grupa in novi(p))


def test_m5_poznati_se_preskacu_a_slabi_ponavljaju(baza):
    p = podaci(baza, "M5", m5(znam={"Em": 9, "C": 3, "G": 6}))
    assert novi(p) == [["Am", "D"]]
    assert p["preskoceni"] == ["Em", "G"]
    assert p["ponavljanje"] == p["nedelje"][0]["ponavljanje"] == ["C"]


def test_m5_tabulature_imaju_samo_naucene_akorde(baza):
    p = podaci(baza, "M5", m5())
    po_nazivu = {t["naziv"]: t for t in baza.tabulature()}
    naucene = set()
    for nedelja in p["nedelje"]:
        naucene |= {procitaj_akord(a) for a in nedelja["novi"]}
        assert nedelja["tabulature"]
        for naziv in nedelja["tabulature"]:
            assert set(po_nazivu[naziv]["akordi"]) <= naucene


def test_m5_pesma_iz_biblioteke_i_nepoznata(baza):
    rezultat = izlaz(baza, "M5", m5([
        ("P50", "Pesma koju zelim"), ("P53", "Valcer u G duru, Nepoznata")]))
    akordi = {a for grupa in novi(rezultat["podaci"]) for a in grupa}
    assert akordi == {"G", "C", "D7"}
    assert "U biblioteci nema: Nepoznata" in tekst(rezultat)


def test_m5_nastup_staje_u_rok(baza):
    p = podaci(baza, "M5", m5([
        ("P50", "Nastup ili bend za odredeni datum"), ("P50b", 3)]))
    assert len(p["nedelje"]) <= 3


def test_m5_raspored_dana_ima_tacan_zbir(baza):
    for minuta in (5, 20, 61, 120):
        rezultat = izlaz(baza, "M5", m5(minuta=minuta))
        dan = next(b for b in rezultat["blokovi"] if b["vrsta"] == "tabela")
        assert sum(int(red[1]) for red in dan["redovi"]) == minuta


# --------------------------------------------------------------------------
# M6
# --------------------------------------------------------------------------
KRAJ_M6 = [("P67", "Ne"), ("P68", ["Prikazi"]), ("P69", 5)]


def test_m6_tc12_prebiranje_c_dura(baza):
    p = podaci(baza, "M6", [
        ("P60", GENERISANJE), ("P65", "C"), ("P65a", "Prebiranje"),
        ("P65b", "4/4"), ("P65c", 80), ("P65d", 1)] + KRAJ_M6)
    assert p["tab"] == (
        "  C\n"
        "e|--------0-------|\n"
        "B|------1---1-----|\n"
        "G|----0-------0---|\n"
        "D|--2-----------2-|\n"
        "A|3---------------|\n"
        "E|----------------|")


def test_m6_tc14_samo_poznati_akordi(baza):
    poznati = ["Em", "C", "G", "D"]
    p = podaci(baza, "M6", [
        ("P60", TRAZENJE), ("P61", "Prema akordima koje znam"), ("P63", poznati),
        ("P64", 3), ("P64a", ["Pesma", "Vezba"]), ("P64b", "Folk / country")]
        + KRAJ_M6)
    po_nazivu = {t["naziv"]: t for t in baza.tabulature()}
    dozvoljeni = {procitaj_akord(a) for a in poznati}
    for naziv in [p["naziv"], *p["slicne"]]:
        assert set(po_nazivu[naziv]["akordi"]) <= dozvoljeni
    assert po_nazivu[p["naziv"]]["zanr"] == "Folk / country"


def test_m6_akordi_koji_nedostaju(baza):
    rezultat = izlaz(baza, "M6", [
        ("P60", TRAZENJE), ("P61", "Prema akordima koje znam"), ("P63", ["Cm"]),
        ("P64", 3), ("P64a", ["Solo"]), ("P64b", "Blues")] + KRAJ_M6)
    assert "Akordi koji vam nedostaju" in tekst(rezultat)


def test_m6_naslov_i_preskakanje_filtera(baza):
    tok = Tok(lambda m, o: izvedi(baza, m, o))
    prodji(udji_u_modul("M6", tok), [
        ("P60", TRAZENJE), ("P61", "Po nazivu ili izvodacu"), ("P62", "lestvica"),
        ("P62a", "Lestvica C dur")])
    tok.preskoci()
    prodji(tok, [("P67", "Da"), ("P67a", 2), ("P68", ["Izvezi u TXT"]), ("P69", 3)])
    rezultat = tok.izlazi["M6"]
    p = rezultat["podaci"]
    # TC13: svi pragovi za 2 visi i ponudena varijanta sa kapoom.
    assert (p["naziv"], p["tonalitet"], p["kapo"]) == ("Lestvica C dur", "D dur", 2)
    assert "A|5---" in p["tab"]
    assert "Jos nije podrzano: Izvezi u TXT" in tekst(rezultat)


def test_m6_transpozicija_van_vrata(baza):
    generisana = podaci(baza, "M6", [
        ("P60", GENERISANJE), ("P65", "Em C"),
        ("P65a", "Strum (vertikalna tabulatura)"), ("P65b", "3/4 (valcer)"),
        ("P65c", 80), ("P65d", 2), ("P67", "Da"), ("P67a", -1),
        ("P68", ["Prikazi"]), ("P69", 5)])
    assert generisana["pomak"] == -1  # izabrani su novi hvatovi
    hvat = izlaz(baza, "M6", [
        ("P60", "Da pretvorim svoj prstored u tabulaturu"),
        ("P66", ["X", "3", "2", "0", "1", "0"]), ("P66a", "Vertikalno (akord)"),
        ("P67", "Da"), ("P67a", -1), ("P68", ["Prikazi"]), ("P69", 5)])
    assert hvat["podaci"]["pomak"] == 0
    assert "nije moguca u ovoj poziciji" in tekst(hvat)


# --------------------------------------------------------------------------
# Svi moduli, sve grane
# --------------------------------------------------------------------------
@pytest.mark.parametrize("modul", ["M1", "M2", "M3", "M4", "M5", "M6"])
def test_svaki_prolaz_daje_ispravan_izlaz(baza, modul):
    rng = random.Random(f"izlaz {modul}")
    najduze = 0
    for _ in range(300):
        tok = nasumican_prolaz(modul, rng)
        pocetak = time.perf_counter()
        rezultat = izvedi(baza, modul, tok.memorija())
        najduze = max(najduze, time.perf_counter() - pocetak)
        assert rezultat["naslov"]
        assert all(blok["vrsta"] in PRIKAZ for blok in rezultat["blokovi"])
        json.dumps(rezultat["podaci"])  # moze da se upise u sessions
        svi_tekstovi = tekst(rezultat)
        assert "None" not in svi_tekstovi and "\\u" not in svi_tekstovi
        if modul == "M1":
            assert rezultat["podaci"]["progresije"]
        if modul == "M4":
            assert rezultat["podaci"]["saveti"]
    # Odgovor treba da bude trenutan; granica je siroka zbog sporih racunara.
    assert najduze < 1


def test_izlaz_koristi_odgovore_iz_drugih_modula(baza):
    """Zelja za levoruke dijagrame iz M1 vazi i u modulu M3."""
    odgovori = dict(m3(2)) | {"P37": "Akordi sa dijagramima"}
    for zelja, levoruki in (([], False), (["Levoruki prikaz dijagrama"], True)):
        rezultat = izvedi(baza, "M3", odgovori | {"P6c": zelja})
        dijagrami = next(b for b in rezultat["blokovi"] if b["vrsta"] == "dijagrami")
        assert dijagrami["levoruki"] is levoruki


def test_levoruki_dijagrami_vaze_i_za_ranije_zavrsen_modul(baza):
    """Rezultati se prikazuju zajedno, pa zelja iz M1 menja i vec gotov M3."""
    tok = Tok(lambda m, o: izvedi(baza, m, o))
    prodji(udji_u_modul("M3", tok), m3(2)[:-1] + [("P37", "Akordi sa dijagramima")])

    def levoruki():
        return {blok["levoruki"] for blok in tok.izlazi["M3"]["blokovi"]
                if blok["vrsta"] == "dijagrami"}

    assert levoruki() == {False}
    tok.dalje("Drugi modul")
    prodji(udji_u_modul("M1", tok), m1(P6c=["Levoruki prikaz dijagrama"]))
    assert levoruki() == {True}
