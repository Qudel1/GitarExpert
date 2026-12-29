"""
Pretvaranje odgovora u cinjenice radne memorije (dokumentacija 6.10).

Odgovor "Ne znam" daje podrazumevanu vrednost sa izvesnoscu 0.5, a ocena 1-10
postaje nisko, srednje ili visoko.
"""

from artists import imenik, zanr
from common import DA, NE_ZNAM, NISTA, osnovni_id
from inference import RadnaMemorija
from questions_m1 import BARRE, nivo

CF_NE_ZNAM = 0.5

# Pitanja ciji odgovor postaje cinjenica bez ikakve obrade.
DIREKTNE = {
    "P1b": "tehnike", "P2": "gitara", "P3": "zanr", "P3b": "forma",
    "P3d": "zvuk", "P4": "raspolozenje", "P5a": "tonalitet",
    "P6c": "podesavanja", "P7b": "tempo", "P8": "boje", "P9": "prioriteti",
    "P40": "problem", "P40b": "ometanje", "P41": "broj_zica", "P42": "uz_prag",
    "P42a": "prst", "P43": "akordi", "P44": "minuta_u_komadu",
    "P45": "bol_u_mirovanju", "P45a": "mesto_bola", "P47": "sidro",
    "P47b": "dana_vezbanja", "P48": "barre_zvuk", "P48a": "barre_zice",
    "P48b": "barre_prag", "P49": "stim_sve_zice", "P49a": "stim_pragovi",
    "P401": "metronom", "P402": "tempo_gresaka", "P50": "cilj",
    "P50b": "nedelja", "P51": "minuta_dnevno", "P51a": "dani",
    "P54": "nacin_ucenja",
}
# Klizaci 1-10 koji se pretvaraju u nisko / srednje / visoko.
OCENE = {
    "P3c": "slozenost", "P4a": "energija", "P47a": "brzina",
    "P50a": "teorija", "P55": "intenzitet",
}
OPSEZI = ["nizak", "srednji", "visok"]
SAKE = ["mala", "srednja", "velika"]
# Kada zanr dolazi od izvodaca iz P3a, pitanja P3b i P3d nisu postavljena.
PODRAZUMEVANO = {
    "Blues": ("forma", "12-taktni (I-IV-V)"),
    "Metal / punk": ("zvuk", "Power chord progresije"),
}


def stepen(ocena):
    """1-3 -> 0 (nisko), 4-7 -> 1 (srednje), 8-10 -> 2 (visoko)"""
    return 0 if ocena <= 3 else 1 if ocena <= 7 else 2


def nivo_ocene(ocena):
    """Vraca (nivo, cf). Za visoke ocene CF je ocena / 10, a niske se gledaju
    kao u ogledalu: 1 je najsigurnije nisko, kao sto je 10 najsigurnije visoko."""
    mesto = stepen(ocena)
    cf = (11 - ocena) / 10 if mesto == 0 else 1.0 if mesto == 1 else ocena / 10
    return ("nisko", "srednje", "visoko")[mesto], cf


def napravi_memoriju(odgovori, pitanja=None):
    """Radna memorija od odgovora koji trenutno vaze. Ako su zadata pitanja
    jednog modula, cinjenice iz drugih modula se ne uzimaju, pa se u objasnjenju
    ne pojavljuju pravila koja sa tim izlazom nemaju veze."""
    if pitanja is not None:
        odgovori = {k: a for k, a in odgovori.items() if osnovni_id(k) in pitanja}
    memorija = RadnaMemorija()
    if nivo(odgovori) is not None:
        nesiguran = odgovori["P1"] == NE_ZNAM
        memorija.dodaj("nivo", nivo(odgovori), CF_NE_ZNAM if nesiguran else 1.0)
    for pid, naziv in DIREKTNE.items():
        if pid in odgovori:
            memorija.dodaj(naziv, zanr(odgovori) if pid == "P3" else odgovori[pid])
    for pid, naziv in OCENE.items():
        if pid in odgovori:
            memorija.dodaj(naziv, *nivo_ocene(odgovori[pid]))

    if "P3" in odgovori:
        _dodaj_uzore(memorija, odgovori)
    if "P2" in odgovori:
        _dodaj_zice(memorija, odgovori)
    if "P5b" in odgovori:
        _dodaj_glas(memorija, odgovori)
    if "P1b" in odgovori:
        zna = BARRE in odgovori["P1b"]
        if zna or "P6" in odgovori:
            memorija.dodaj("barre", "da" if zna else odgovori["P6"].lower())
    if "P6a" in odgovori:
        saka = [s for s in SAKE if odgovori["P6a"].lower().startswith(s)][0]
        # Vazi manji raspon iz pitanja P6a i P6b.
        memorija.dodaj("saka", SAKE[min(SAKE.index(saka), stepen(odgovori["P6b"]))])
    if "P7" in odgovori:
        memorija.dodaj("broj_akorda", odgovori.get("P7a") or int(odgovori["P7"][0]))
    if "P45b" in odgovori:
        memorija.dodaj("dana_bola", int(odgovori["P45b"]))
    if "P43b" in odgovori:
        nesiguran = odgovori["P43b"] == "Nikada ili ne znam"
        memorija.dodaj(
            "starost_zica", odgovori["P43b"], CF_NE_ZNAM if nesiguran else 1.0)
    if odgovori.get("P10") == DA and odgovori["P10a"] != "Bez preferencije":
        memorija.dodaj("ritam", odgovori["P10a"])
    return memorija


def _dodaj_uzore(memorija, odgovori):
    """Osobine izvodaca iz P3a, svaka sa svojim CF. Ako istu osobinu ima vise
    izvodaca, radna memorija kombinuje izvesnosti."""
    for izvodac in imenik.prepoznaj(odgovori.get("P3a", "")):
        for osobina, cf in izvodac.osobine.items():
            memorija.dodaj(osobina, DA, cf, izvodac.izvor(osobina))
    if memorija.vrednost("zanr") in PODRAZUMEVANO:
        naziv, vrednost = PODRAZUMEVANO[memorija.vrednost("zanr")]
        if naziv not in memorija:
            memorija.dodaj(naziv, vrednost, CF_NE_ZNAM)


def _dodaj_zice(memorija, odgovori):
    zice = odgovori.get("P2a", "Celicne")
    if zice == NE_ZNAM:
        uobicajene = "Najlonske" if odgovori["P2"] == "Klasicna" else "Celicne"
        memorija.dodaj("zice", uobicajene, CF_NE_ZNAM)
    else:
        memorija.dodaj("zice", zice)


def _dodaj_glas(memorija, odgovori):
    """P5c pomera izbor ka nizim ili visim tonalitetima (R12)."""
    opseg = odgovori["P5b"].lower()
    if opseg not in OPSEZI:
        memorija.dodaj("glas", "ne peva")
        return
    mesto = OPSEZI.index(opseg) + stepen(odgovori["P5c"]) - 1
    memorija.dodaj("glas", OPSEZI[max(0, min(2, mesto))])


def izabrano(odgovori, pid):
    """Oznacene opcije bez stavke 'Nista od navedenog'."""
    return [opcija for opcija in odgovori.get(pid, []) if opcija != NISTA]
