"""Prstoredi, tezina akorda i prelazi (poglavlja 6.5, 6.6 i 6.7)."""

import pytest

from fingering import (
    generisi_prstorede, opisi_prstored, procitaj_zice, prosecna_udaljenost,
    udaljenost, zajednicka_mesta,
)
from music import (
    STANDARDNI_STIM, STIMOVI, TIPOVI, Akord, ime_akorda, klase_akorda,
    opcioni_intervali, procitaj_akord,
)

SVI_AKORDI = [Akord(osnova, tip) for osnova in range(12) for tip in TIPOVI]


def prstoredi(naziv, stim=STANDARDNI_STIM):
    return [p.zapis() for p in generisi_prstorede(procitaj_akord(naziv), stim)]


def prstored(zapis):
    return opisi_prstored(procitaj_zice(zapis))


# Hvatovi iz svake pesmarice; algoritam ih dobija racunanjem.
@pytest.mark.parametrize("naziv, zapis", [
    ("C", "x 3 2 0 1 0"), ("G", "3 2 0 0 0 3"), ("D", "x x 0 2 3 2"),
    ("E", "0 2 2 1 0 0"), ("A", "x 0 2 2 2 0"), ("Em", "0 2 2 0 0 0"),
    ("Am", "x 0 2 2 1 0"), ("Dm", "x x 0 2 3 1"), ("F", "1 3 3 2 1 1"),
    ("E7", "0 2 0 1 0 0"), ("A7", "x 0 2 0 2 0"), ("D7", "x x 0 2 1 2"),
    ("G7", "3 2 0 0 0 1"), ("C7", "x 3 2 3 1 0"), ("B7", "x 2 1 2 0 2"),
    ("Am7", "x 0 2 0 1 0"), ("Dm7", "x x 0 2 1 1"), ("Em7", "0 2 0 0 0 0"),
    ("Cmaj7", "x 3 2 0 0 0"), ("Gmaj7", "3 2 0 0 0 2"), ("Cadd9", "x 3 2 0 3 0"),
    ("Asus2", "x 0 2 2 0 0"), ("Asus4", "x 0 2 2 3 0"), ("Dsus4", "x x 0 2 3 3"),
    ("A5", "x 0 2 2 x x"), ("Adim", "x 0 1 2 1 x"), ("E5", "0 2 2 x x x"), ("G5", "3 5 5 x x x"),
])
def test_poznati_hvat_je_prvi_izbor(naziv, zapis):
    assert prstoredi(naziv)[0] == zapis


# Dur i mol bez uobicajenog otvorenog hvata: na prvom mestu je barre.
@pytest.mark.parametrize("osnova, tip", [
    (osnova, tip) for osnova in range(12) for tip in ("", "m")
    if ime_akorda(Akord(osnova, tip)) not in ("C", "D", "E", "G", "A", "Am", "Dm", "Em")
])
def test_ostali_durski_i_molski_akordi_su_barre_oblici(osnova, tip):
    """Barre hvat je otvoreni oblik E, Em, A ili Am pomeren po vratu."""
    prvi = generisi_prstorede(Akord(osnova, tip))[0]
    assert prvi.barre
    pomak = min(prag for prag in prvi.zice if prag is not None)
    oblik = tuple(None if prag is None else prag - pomak for prag in prvi.zice)
    otvoreni = {"": ("0 2 2 1 0 0", "x 0 2 2 2 0"), "m": ("0 2 2 0 0 0", "x 0 2 2 1 0")}
    assert oblik in [procitaj_zice(zapis) for zapis in otvoreni[tip]]


@pytest.mark.parametrize("naziv, zapis", [
    ("Bm", "x 2 0 4 3 2"), ("Bb", "x 1 0 3 3 1"), ("Cm", "x 3 1 0 1 3"),
    ("C#m", "x 4 2 1 2 0"), ("Gm", "3 1 0 0 3 3"), ("Eb", "x x 1 3 4 3"),
    ("F", "x x 3 5 6 5"),
])
def test_drugi_izbor_je_poznat_hvat_bez_barrea(naziv, zapis):
    assert prstoredi(naziv)[1] == zapis


@pytest.mark.parametrize("tip", ["", "m"])
def test_dur_i_mol_nemaju_istu_visinu_na_dve_zice(tip):
    otvorene = [midi for _, midi in STIMOVI[STANDARDNI_STIM]]
    for osnova in range(12):
        for p in generisi_prstorede(Akord(osnova, tip)):
            note = [m + prag for m, prag in zip(otvorene, p.zice) if prag is not None]
            assert len(note) == len(set(note)), p.zapis()


@pytest.mark.parametrize("naziv, zapis", [
    ("Bm", "x 2 4 4 3 2"), ("Bb", "x 1 3 3 3 1"), ("B", "x 2 4 4 4 2"),
    ("F#m", "2 4 4 2 2 2"), ("Gm", "3 5 5 3 3 3"), ("Cm", "x 3 5 5 4 3"),
    ("Fm", "1 3 3 1 1 1"), ("C", "x 3 5 5 5 3"), ("A", "5 7 7 6 5 5"),
    ("E", "x 7 9 9 9 7"),
])
def test_poznati_barre_hvat(naziv, zapis):
    barre = [p for p in generisi_prstorede(procitaj_akord(naziv)) if p.barre]
    assert [p.zapis() for p in barre] == [zapis]


@pytest.mark.parametrize("akord", SVI_AKORDI, ids=lambda a: f"{a.osnova}{a.tip}")
def test_svaki_prstored_je_muzicki_i_fizicki_ispravan(akord):
    otvorene = [midi for _, midi in STIMOVI[STANDARDNI_STIM]]
    prstoredi_akorda = generisi_prstorede(akord)
    assert len({p.zice for p in prstoredi_akorda}) == 2
    for p in prstoredi_akorda:
        note = [m + prag for m, prag in zip(otvorene, p.zice) if prag is not None]
        tonovi = {nota % 12 for nota in note}
        opcioni = {(akord.osnova + i) % 12 for i in opcioni_intervali(akord.tip)}
        assert tonovi <= klase_akorda(akord)
        assert klase_akorda(akord) - opcioni <= tonovi
        assert min(note) % 12 == akord.osnova
        assert p.raspon <= 4
        assert 1 <= p.tezina <= 5
        # Prsti 1-4, svaki na jednoj zici, osim kaziprsta kod barre hvata.
        for prst in range(1, 5):
            pragovi = [prag for prag, x in zip(p.zice, p.prsti) if x == prst]
            assert len(pragovi) <= 1 or (prst == 1 and p.barre)
            assert len(set(pragovi)) <= 1
        assert all(bool(prst) == bool(prag) for prst, prag in zip(p.prsti, p.zice))


@pytest.mark.parametrize("naziv, zapis, tezina", [
    ("Em", "0 2 2 0 0 0", 1), ("Am", "x 0 2 2 1 0", 1), ("C", "x 3 2 0 1 0", 2),
    ("G", "3 2 0 0 0 3", 2), ("D", "x x 0 2 3 2", 2), ("F", "1 3 3 2 1 1", 4),
    ("B7", "x 2 1 2 0 2", 3), ("Bm", "x 2 4 4 3 2", 4),
])
def test_kalibracija_tezine_iz_dokumentacije(naziv, zapis, tezina):
    assert prstored(zapis).tezina == tezina, naziv


@pytest.mark.parametrize("zapis, prsti, barre", [
    ("x 3 2 0 1 0", (0, 3, 2, 0, 1, 0), False),
    ("x 0 2 2 1 0", (0, 0, 2, 3, 1, 0), False),   # okvir Am iz poglavlja 3.3
    ("x x 0 2 3 2", (0, 0, 0, 1, 3, 2), False),
    ("1 3 3 2 1 1", (1, 3, 4, 2, 1, 1), True),
    ("x 2 4 4 3 2", (0, 1, 3, 4, 2, 1), True),
    ("0 0 0 0 0 0", (0,) * 6, False),
])
def test_raspored_prstiju(zapis, prsti, barre):
    assert (prstored(zapis).prsti, prstored(zapis).barre) == (prsti, barre)


def test_nesvirljiv_hvat():
    assert prstored("1 2 3 4 5 6") is None
    assert prstored("1 0 3 2 1 1") is None  # barre preko prazne zice


def test_drugi_stimovi_i_akord_sa_basom():
    # Drop D: power chord je jedan prag preko tri najdublje zice.
    assert prstoredi("D5", "Drop D (DADGBE)")[0] == "0 0 0 x x x"
    # Open G: prazne zice vec daju G dur.
    assert generisi_prstorede(Akord(7), "Open G (DGDGBD)")[0].zapis() == "x 0 0 0 0 0"
    assert prstoredi("C/E")[0] == "x x 2 0 1 0"


def test_udaljenost_prelaza():
    c, am, em, g = (prstored(z) for z in (
        "x 3 2 0 1 0", "x 0 2 2 1 0", "0 2 2 0 0 0", "3 2 0 0 0 3"))
    assert udaljenost(c, c) == 0
    assert udaljenost(c, am) == udaljenost(am, c)
    # C i Am imaju dva zajednicka prsta, pa su blizi nego C i G.
    assert zajednicka_mesta(c, am) == [(4, 2), (2, 1)]
    assert udaljenost(c, am) < udaljenost(c, g)
    assert prosecna_udaljenost([c]) == 0
    assert prosecna_udaljenost([c, am, em]) == pytest.approx(
        (udaljenost(c, am) + udaljenost(am, em) + udaljenost(em, c)) / 3)
