"""Tok sesije: P0, P99, dugme Nazad, ponavljanje modula i restart."""

import random

import pytest

from common import osnovni_id
from flow import IZBOR, KRAJ_MODULA, MODUL, POCETAK, ZAVRSNI, Tok
from helpers import (
    do_poslednjeg_pitanja, nasumican_prolaz, prodji, putanja_korisnika,
    udji_u_modul,
)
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


def ponudeni(tok):
    """Moduli koji na P0 mogu da se izaberu."""
    p0 = tok.trenutno()
    assert p0["id"] == "P0"
    return [
        modul for modul, opcija in OPCIJA_ZA_MODUL.items()
        if opcija in p0["opcije"] and opcija not in p0["onemogucene"]
    ]


def test_drugi_modul_ne_nudi_zavrsene_module():
    tok, preostali = None, list(SVI_MODULI)
    for modul in ["M4", "M1", "M6", "M2", "M5"]:
        tok = zavrsen(modul, tok)
        preostali.remove(modul)
        assert tok.trenutno()["onemogucene"] == {}
        assert tok.dalje("Drugi modul") == ""
        assert ponudeni(tok) == preostali
        # Zavrsen modul ne moze da se izabere ni mimo prozora.
        assert "zavrseno" in tok.dalje(OPCIJA_ZA_MODUL[modul])
        assert tok.mesto == IZBOR
    assert preostali == ["M3"]


def svi_zavrseni():
    tok = None
    for modul in SVI_MODULI:
        tok = zavrsen(modul, tok)
        if modul != "M6":
            tok.dalje("Drugi modul")
    assert tok.zavrseni == SVI_MODULI
    assert set(tok.odgovori) == set(SVI_MODULI)
    return tok


def test_kada_su_svi_zavrseni_drugi_modul_je_onemogucen():
    tok = svi_zavrseni()
    assert list(tok.trenutno()["onemogucene"]) == ["Drugi modul"]
    assert tok.nezavrseni() == []
    # Ako se ipak izabere, nema sta da se ponudi, pa se ide na zavrsni ekran.
    assert tok.dalje("Drugi modul") == ""
    assert tok.mesto == ZAVRSNI


def test_p99_ima_tri_opcije_i_trazi_izbor():
    tok = zavrsen()
    assert tok.trenutno()["opcije"] == [
        "Drugi modul", "Ponovi isti modul", "Kraj, prikazi rezultate"]
    assert tok.dalje(None) != ""
    assert tok.mesto == KRAJ_MODULA
    assert tok.dalje("Kraj, prikazi rezultate") == ""
    assert tok.mesto == ZAVRSNI


# --------------------------------------------------------------------------
# Ponavljanje modula
# --------------------------------------------------------------------------
@pytest.mark.parametrize("modul", SVI_MODULI)
def test_ponavljanje_brise_samo_taj_modul(modul):
    drugi = "M3" if modul != "M3" else "M4"
    tok = zavrsen(drugi)
    tok.dalje("Drugi modul")
    zavrsen(modul, tok)
    stari_drugi = dict(tok.odgovori[drugi])
    assert tok.zavrseni == [drugi, modul]

    assert tok.dalje("Ponovi isti modul") == ""
    assert tok.mesto == MODUL
    assert tok.trenutno()["id"] == MODULI[modul]["prvo"]
    assert tok.odgovori[modul] == {}
    assert tok.odgovori[drugi] == stari_drugi
    # Zavrsen je tek kada se ponovo prode do kraja.
    assert tok.zavrseni == [drugi]
    tok.nazad()
    assert modul in ponudeni(tok) and drugi not in ponudeni(tok)
    nasumican_prolaz(modul, random.Random(2), tok=tok)
    assert tok.zavrseni == [drugi, modul]
    assert tok.odgovori[modul]


def test_ponovljen_modul_krece_sa_praznim_kontrolama():
    tok = prodji(udji_u_modul("M5"), M5_TEORIJA)
    tok.dalje("Ponovi isti modul")
    assert tok.trenutno()["odgovor"] is None
    prodji(tok, M5_TEORIJA[:1])
    assert tok.trenutno()["odgovor"] == 5  # sredina klizaca, a ne staro 7


# --------------------------------------------------------------------------
# Nazad
# --------------------------------------------------------------------------
@pytest.mark.parametrize("modul", SVI_MODULI)
@pytest.mark.parametrize("seme", range(25))
def test_nazad_korak_po_korak_vraca_sve_odgovore(modul, seme):
    prvi = nasumican_prolaz(modul, random.Random(seme))
    putanja = putanja_korisnika(prvi, modul)
    tok = do_poslednjeg_pitanja(modul, putanja)
    assert tok.trenutno()["id"] == osnovni_id(putanja[-1][0])

    for kljuc, odgovor in reversed(putanja[:-1]):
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
    for kljuc, odgovor in putanja[:-1]:
        assert tok.trenutno()["id"] == osnovni_id(kljuc)
        if odgovor is None:
            tok.preskoci()
        else:
            assert tok.dalje(tok.trenutno()["odgovor"]) == ""
    if putanja[-1][1] is None:
        tok.preskoci()
    else:
        assert tok.dalje(putanja[-1][1]) == ""
    assert tok.mesto == KRAJ_MODULA
    assert tok.odgovori[modul] == prvi.odgovori[modul]


@pytest.mark.parametrize("modul", SVI_MODULI)
def test_sa_p99_nema_nazad_u_zavrseni_modul(modul):
    tok = zavrsen(modul)
    odgovori = dict(tok.odgovori[modul])
    assert tok.trenutno()["moze_nazad"] is False
    tok.nazad()
    assert tok.mesto == KRAJ_MODULA
    assert (tok.zavrseni, tok.odgovori[modul]) == ([modul], odgovori)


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
    tok = prodji(udji_u_modul("M5"), M5_TEORIJA[:-1])
    for _ in range(len(M5_TEORIJA) - 1):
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
    tok.dalje("Drugi modul")
    tok.nazad()
    assert tok.trenutno()["id"] == "P99"


def test_sa_p0_se_i_posle_odustajanja_stize_do_rezultata():
    """Korisnik zavrsi M5, otvori M3 pa odustane: P99 je opet za M5."""
    tok = prodji(udji_u_modul("M5"), M5_TEORIJA)
    tok.dalje("Drugi modul")
    prodji(udji_u_modul("M3", tok), [("P30", "Em C")])
    for _ in range(3):
        tok.nazad()
    assert (tok.mesto, tok.modul) == (KRAJ_MODULA, "M5")
    assert tok.trenutno()["naslov"] == MODULI["M5"]["naziv"]
    tok.dalje("Kraj, prikazi rezultate")
    assert tok.mesto == ZAVRSNI and tok.zavrseni == ["M5"]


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
@pytest.mark.parametrize("gde", ["P0", "modul", "P99", "P101"])
def test_restart_brise_sve(gde):
    tok = zavrsen("M2", zavrsen_pa_p0("M5"))
    if gde == "P101":
        tok.dalje("Kraj, prikazi rezultate")
    elif gde != "P99":
        tok.dalje("Drugi modul")
    if gde == "modul":
        prodji(udji_u_modul("M4", tok), [("P40a", "zuji")])

    tok.restartuj()
    assert vars(tok) == vars(Tok())
    assert tok.mesto == POCETAK
    # Posle restarta sve krece ispocetka, bez starih odgovora.
    tok.zapocni()
    assert tok.trenutno()["odgovor"] is None
    assert ponudeni(tok) == SVI_MODULI
    udji_u_modul("M5", tok)
    assert tok.trenutno()["odgovor"] is None


def zavrsen_pa_p0(modul):
    tok = zavrsen(modul)
    tok.dalje("Drugi modul")
    return tok


@pytest.mark.parametrize("modul", SVI_MODULI)
def test_traka_napretka_samo_raste(modul):
    najduza = 0
    for seme in range(300):
        zavrsen_tok = nasumican_prolaz(modul, random.Random(seme))
        assert zavrsen_tok.trenutno()["procenat"] == 100
        putanja = putanja_korisnika(zavrsen_tok, modul)
        najduza = max(najduza, len(putanja))
        tok = do_poslednjeg_pitanja(modul, putanja)
        procenti = [tok.trenutno()["procenat"]]
        while tok.mesto != IZBOR:
            tok.nazad()
            procenti.append(tok.trenutno()["procenat"])
        assert procenti == sorted(procenti, reverse=True)
        assert procenti[0] <= 95
    assert najduza <= MODULI[modul]["najduze"]
