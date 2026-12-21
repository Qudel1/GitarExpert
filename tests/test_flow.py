"""Tok sesije: P0, P99, dugme Nazad, ponavljanje modula i restart."""

import random

import pytest

from common import osnovni_id
from flow import IZBOR, KRAJ_MODULA, MODUL, POCETAK, Tok
from helpers import nasumican_prolaz, prodji, udji_u_modul
from questions import MODULI, OPCIJA_ZA_MODUL

SVI_MODULI = ["M1", "M2", "M3", "M4", "M5", "M6"]
M5_KRAJ = [
    ("P51", 30), ("P51a", ["Petak"]), ("P52", ["C", "Am"]),
    ("P52a", {"C": 8, "Am": 3}), ("P54", ["Pesme"]), ("P55", 4),
]
M5_TEORIJA = [("P50", "Teorija akorda i progresija"), ("P50a", 7)] + M5_KRAJ


def zavrsen(modul="M5", tok=None):
    tok = nasumican_prolaz(modul, random.Random(1), tok=tok)
    assert tok.odgovori[modul]
    return tok


# --------------------------------------------------------------------------
# P0 i P99
# --------------------------------------------------------------------------
@pytest.mark.parametrize("modul, prvo", [
    ("M1", "P1"), ("M2", "P20"), ("M3", "P30"),
    ("M4", "P40a"), ("M5", "P50"), ("M6", "P60"),
])
def test_p0_vodi_u_izabrani_modul(modul, prvo):
    assert udji_u_modul(modul).trenutno()["id"] == prvo


def test_p0_ima_svih_sest_modula_i_trazi_izbor():
    assert list(MODULI) == SVI_MODULI
    tok = Tok()
    tok.zapocni()
    assert len(tok.trenutno()["opcije"]) == 6
    assert tok.dalje(None) != ""
    assert tok.mesto == IZBOR


@pytest.mark.parametrize("modul", SVI_MODULI)
def test_kraj_modula_je_kratka_poruka_i_p99(modul):
    p99 = zavrsen(modul).trenutno()
    assert (p99["id"], p99["poruka"]) == ("P99", "Modul zavrsen")
    assert p99["tekst"] == "Zelite li jos nesto?"
    assert p99["procenat"] == 100


def test_svi_moduli_jedan_za_drugim():
    tok = None
    for modul in SVI_MODULI:
        tok = zavrsen(modul, tok)
        assert tok.dalje("Da, drugi modul") == ""
        assert tok.trenutno()["id"] == "P0"
    assert tok.zavrseni == set(SVI_MODULI)
    assert set(tok.odgovori) == set(SVI_MODULI)


def test_p99_ne_vraca_na_pocetni_ekran():
    tok = zavrsen()
    assert tok.dalje(None) != ""
    assert tok.dalje("Ne, zavrsi") == ""
    assert tok.mesto == POCETAK


# --------------------------------------------------------------------------
# Ponavljanje modula
# --------------------------------------------------------------------------
@pytest.mark.parametrize("modul", SVI_MODULI)
@pytest.mark.parametrize("preko_p0", [True, False])
def test_ponavljanje_brise_samo_taj_modul(modul, preko_p0):
    drugi = "M3" if modul != "M3" else "M4"
    tok = zavrsen(drugi)
    tok.dalje("Da, drugi modul")
    zavrsen(modul, tok)
    stari_drugi = dict(tok.odgovori[drugi])

    if preko_p0:
        tok.dalje("Da, drugi modul")
        tok.dalje(OPCIJA_ZA_MODUL[modul])
    else:
        tok.dalje("Da, isti modul sa drugim podacima")

    assert tok.mesto == MODUL
    assert tok.trenutno()["id"] == MODULI[modul]["prvo"]
    assert tok.odgovori[modul] == {}
    assert tok.odgovori[drugi] == stari_drugi
    # Ponovljeni modul moze opet da se prode do kraja.
    rng = random.Random(2)
    tok.nazad()
    nasumican_prolaz(modul, rng, tok=tok)


def test_ponovljen_modul_krece_sa_praznim_kontrolama():
    tok = prodji(udji_u_modul("M5"), M5_TEORIJA)
    tok.dalje("Da, isti modul sa drugim podacima")
    assert tok.trenutno()["odgovor"] is None
    prodji(tok, M5_TEORIJA[:1])
    assert tok.trenutno()["odgovor"] == 5  # sredina klizaca, a ne staro 7


# --------------------------------------------------------------------------
# Nazad
# --------------------------------------------------------------------------
@pytest.mark.parametrize("modul", SVI_MODULI)
@pytest.mark.parametrize("seme", range(25))
def test_nazad_korak_po_korak_vraca_sve_odgovore(modul, seme):
    tok = nasumican_prolaz(modul, random.Random(seme))
    putanja = [
        (kljuc, tok.odgovori[modul].get(kljuc)) for kljuc in tok.istorija
        if MODULI[modul]["pitanja"][osnovni_id(kljuc)]["tip"] != "auto"
    ]
    pre_povratka = dict(tok.odgovori[modul])

    for kljuc, odgovor in reversed(putanja):
        tok.nazad()
        pitanje = tok.trenutno()
        assert pitanje["id"] == osnovni_id(kljuc)
        if odgovor is not None:  # preskoceno pitanje nema odgovor
            assert pitanje["odgovor"] == odgovor
    tok.nazad()
    assert tok.trenutno()["id"] == "P0"
    assert tok.trenutno()["odgovor"] == OPCIJA_ZA_MODUL[modul]

    # Sa vracenim odgovorima ista putanja moze da se prode samo sa Dalje.
    tok.dalje(tok.trenutno()["odgovor"])
    for kljuc, odgovor in putanja:
        assert tok.trenutno()["id"] == osnovni_id(kljuc)
        if odgovor is None:
            tok.preskoci()
        else:
            assert tok.dalje(tok.trenutno()["odgovor"]) == ""
    assert tok.mesto == KRAJ_MODULA
    assert tok.odgovori[modul] == pre_povratka


def test_nazad_i_promena_grane():
    tok = prodji(udji_u_modul("M5"), M5_TEORIJA[:3])
    for _ in range(3):
        tok.nazad()
    assert tok.trenutno()["odgovor"] == "Teorija akorda i progresija"

    # Drugi cilj vodi u drugu granu, a kasniji odgovori ostaju zapamceni.
    prodji(tok, [("P50", "Nastup ili bend za odredeni datum"), ("P50b", 8)])
    assert (tok.trenutno()["id"], tok.trenutno()["odgovor"]) == ("P51", 30)

    # Povratak u staru granu vraca i njen odgovor.
    tok.nazad()
    tok.nazad()
    prodji(tok, [("P50", "Teorija akorda i progresija")])
    assert (tok.trenutno()["id"], tok.trenutno()["odgovor"]) == ("P50a", 7)


def test_napustena_grana_ne_utice_na_grananje_ni_na_kraj():
    """Barre oznacen pa odznacen u P1b: P6 mora ponovo da se pojavi."""
    pocetak = [("P1", "Vise od 2 godine"), ("P1a", 9)]
    sredina = [
        ("P2", "Elektricna"), ("P3", "Blues"), ("P3b", "8-taktni"),
        ("P5", "Da"), ("P5a", "E dur"),
    ]
    tok = prodji(udji_u_modul("M1"), pocetak + [("P1b", ["Barre akordi"])] + sredina)
    assert tok.trenutno()["id"] == "P6a"
    for _ in range(6):
        tok.nazad()
    prodji(tok, [("P1b", ["Bend"])] + sredina)
    assert tok.trenutno()["id"] == "P6"

    # Odgovori iz napustene grane se brisu kada se modul zavrsi.
    tok = prodji(udji_u_modul("M5"), M5_TEORIJA)
    for _ in range(len(M5_TEORIJA)):
        tok.nazad()
    assert "P50a" in tok.odgovori["M5"]
    prodji(tok, [("P50", "Barre akordi")] + M5_KRAJ)
    assert set(tok.odgovori["M5"]) == {
        "P50", "P51", "P51a", "P52", "P52a", "P54", "P55"}


def test_nacrt_se_pamti_i_bez_dalje():
    tok = prodji(udji_u_modul("M5"), M5_TEORIJA[:1])
    tok.sacuvaj_nacrt(9)
    tok.nazad()
    prodji(tok, M5_TEORIJA[:1])
    assert tok.trenutno()["odgovor"] == 9


def test_nazad_sa_p0_i_p99():
    tok = Tok()
    tok.zapocni()
    tok.nazad()
    assert tok.mesto == POCETAK

    tok = prodji(udji_u_modul("M5"), M5_TEORIJA)
    tok.dalje("Da, drugi modul")
    tok.nazad()
    assert tok.trenutno()["id"] == "P99"
    tok.nazad()
    assert (tok.trenutno()["id"], tok.trenutno()["odgovor"]) == ("P55", 4)


def test_nazad_do_p0_isti_modul_nastavlja_a_drugi_odbacuje():
    tok = prodji(udji_u_modul("M5"), M5_TEORIJA[:1])
    tok.nazad()
    tok.nazad()
    tok.dalje(OPCIJA_ZA_MODUL["M5"])
    assert tok.trenutno()["odgovor"] == "Teorija akorda i progresija"

    tok.nazad()
    tok.dalje(OPCIJA_ZA_MODUL["M3"])
    assert "M5" not in tok.odgovori
    tok.nazad()
    tok.dalje(OPCIJA_ZA_MODUL["M5"])
    assert tok.trenutno()["odgovor"] is None


# --------------------------------------------------------------------------
# Restart i traka napretka
# --------------------------------------------------------------------------
@pytest.mark.parametrize("gde", ["P0", "modul", "P99"])
def test_restart_brise_sve(gde):
    tok = zavrsen("M2", zavrsen_pa_p0("M5"))
    if gde != "P99":
        tok.dalje("Da, drugi modul")
    if gde == "modul":
        prodji(udji_u_modul("M4", tok), [("P40a", "zuji")])

    tok.restartuj()
    assert vars(tok) == vars(Tok())
    assert tok.mesto == POCETAK
    # Posle restarta sve krece ispocetka, bez starih odgovora.
    tok.zapocni()
    assert tok.trenutno()["odgovor"] is None
    udji_u_modul("M5", tok)
    assert tok.trenutno()["odgovor"] is None


def zavrsen_pa_p0(modul):
    tok = zavrsen(modul)
    tok.dalje("Da, drugi modul")
    return tok


@pytest.mark.parametrize("modul", SVI_MODULI)
def test_traka_napretka_samo_raste(modul):
    najduza = 0
    for seme in range(300):
        tok = nasumican_prolaz(modul, random.Random(seme))
        najduza = max(najduza, sum(
            1 for k in tok.istorija
            if MODULI[modul]["pitanja"][osnovni_id(k)]["tip"] != "auto"))
        procenti = [tok.trenutno()["procenat"]]
        while tok.mesto != IZBOR:
            tok.nazad()
            procenti.append(tok.trenutno()["procenat"])
        assert procenti == sorted(procenti, reverse=True)
        assert procenti[0] == 100 and procenti[1] <= 95
    assert najduza <= MODULI[modul]["najduze"]
