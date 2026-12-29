"""Pomocne funkcije za testove toka pitanja."""

import random

from common import KRAJ, osnovni_id
from flow import KRAJ_MODULA, MODUL, Tok
from questions import MODULI, OPCIJA_ZA_MODUL
from validation import proveri

# Odgovori za pitanja sa slobodnim tekstom (prazan tekst je dozvoljen samo
# tamo gde je pitanje opciono).
TEKSTOVI = {
    "P3a": ["", "Neki izvodac"],
    "P27": ["Am7", "F#m", "Cadd9", "C/E"],
    "P30": ["Am F C G", "Em"],
    "P40a": ["", "zica mi zuji"],
    "P45b": ["0", "2", "14"],
    "P53": ["Valcer u G duru", "prva, balada, treca"],
    "P62": ["valcer", "nema takve pesme"],
    "P65": ["Em C G D", "C"],
}


def udji_u_modul(modul, tok=None):
    """Tok na prvom pitanju izabranog modula."""
    tok = tok or Tok()
    if tok.mesto != "IZBOR":
        tok.zapocni()
    assert tok.dalje(OPCIJA_ZA_MODUL[modul]) == ""
    return tok


def prodji(tok, koraci):
    """Odgovara redom na pitanja i proverava da se svako zaista pojavilo.
    koraci je lista parova (oznaka pitanja, odgovor)."""
    for pid, odgovor in koraci:
        assert tok.trenutno()["id"] == pid
        assert tok.dalje(odgovor) == "", f"{pid}: {odgovor}"
    return tok


def prodji_modul(modul, koraci, tok=None):
    tok = prodji(udji_u_modul(modul, tok), koraci)
    assert tok.mesto == KRAJ_MODULA
    assert tok.trenutno()["id"] == "P99"
    return tok


def nasumican_odgovor(pitanje, rng):
    """Bira neki ispravan odgovor na pitanje."""
    while True:
        odgovor = _predlozi(pitanje, rng)
        if proveri(pitanje, odgovor) == "":
            return odgovor


def _predlozi(pitanje, rng):
    tip = pitanje["tip"]
    if tip in ("radio", "combo"):
        return rng.choice(pitanje["opcije"])
    if tip == "checkbox":
        iskljucive = pitanje.get("iskljucive", [])
        if iskljucive and rng.random() < 0.3:
            return [rng.choice(iskljucive)]
        obicne = [o for o in pitanje["opcije"] if o not in iskljucive]
        najvise = pitanje.get("max_izbora") or len(obicne)
        izabrane = rng.sample(obicne, rng.randint(1, min(najvise, len(obicne))))
        return [o for o in obicne if o in izabrane]
    if tip == "combo_grupa":
        if pitanje.get("podrazumevano") and rng.random() < 0.3:
            # Malo unetih pragova, da bi se pojavili i jedan i dva tona.
            vrednosti = list(pitanje["podrazumevano"])
            mesto = rng.randrange(len(vrednosti))
            vrednosti[mesto] = rng.choice(pitanje["stavke"][mesto][1])
            return vrednosti
        return [rng.choice(opcije) for _, opcije in pitanje["stavke"]]
    if tip == "rang":
        return rng.sample(pitanje["opcije"], len(pitanje["opcije"]))
    if tip == "slider":
        return rng.choice([
            pitanje["min"], pitanje["max"],
            rng.randint(pitanje["min"], pitanje["max"]),
        ])
    if tip == "slider_grupa":
        return {ime: rng.randint(pitanje["min"], pitanje["max"])
                for ime in pitanje["stavke"]}
    return rng.choice(TEKSTOVI[pitanje["id"]])


def nasumican_prolaz(modul, rng, prelazi=None, tok=None):
    """Prolazi ceo modul nasumicnim odgovorima. U skup prelazi upisuje svaki
    predeni par (pitanje, sledece pitanje)."""
    tok = udji_u_modul(modul, tok)
    for _ in range(60):
        if tok.mesto != MODUL:
            break
        pitanje = tok.trenutno()
        assert pitanje["tekst"] and pitanje["zasto"]
        if pitanje["moze_preskok"] and rng.random() < 0.5:
            tok.preskoci()
        else:
            assert tok.dalje(nasumican_odgovor(pitanje, rng)) == ""
    assert tok.mesto == KRAJ_MODULA, f"modul {modul} se ne zavrsava"
    if prelazi is not None:
        putanja = [osnovni_id(k) for k in tok.istorija] + [KRAJ]
        prelazi.update(zip(putanja, putanja[1:]))
    return tok


def putanja_korisnika(tok, modul):
    """Pitanja iz istorije koja je korisnik video, sa odgovorima. Preskoceno
    pitanje ima odgovor None."""
    return [
        (kljuc, tok.odgovori[modul].get(kljuc)) for kljuc in tok.istorija
        if MODULI[modul]["pitanja"][osnovni_id(kljuc)]["tip"] != "auto"
    ]


def do_poslednjeg_pitanja(modul, putanja):
    """Nov tok koji stoji na poslednjem pitanju putanje i na njega jos nije
    odgovoreno (sa P99 vise nema povratka u modul)."""
    tok = udji_u_modul(modul)
    for _, odgovor in putanja[:-1]:
        if odgovor is None:
            tok.preskoci()
        else:
            assert tok.dalje(odgovor) == ""
    return tok


def svi_prelazi(modul, broj_prolaza=1500):
    """Skup svih prelaza koji se pojave u velikom broju razlicitih prolaza."""
    rng = random.Random(modul)
    prelazi = set()
    for _ in range(broj_prolaza):
        nasumican_prolaz(modul, rng, prelazi)
    return prelazi


def ocekivani_prelazi(tabela):
    """{'P1': 'P1a', 'P2': 'P2a P3'} -> {('P1', 'P1a'), ('P2', 'P2a'), ...}"""
    return {(od, do) for od, ciljevi in tabela.items() for do in ciljevi.split()}
