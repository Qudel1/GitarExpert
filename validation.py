"""
Provera odgovora i pocetne vrednosti kontrola. Ne zavisi od izgleda.

Oblik odgovora po tipu pitanja:
    radio, combo  - tekst izabrane opcije (None ako nista nije izabrano)
    checkbox      - lista oznacenih opcija
    combo_grupa   - lista vrednosti, po jedna za svaku padajucu listu
    rang          - lista svih stavki, od najvaznije ka najmanje vaznoj
    slider        - ceo broj
    slider_grupa  - recnik {naziv: ceo broj}
    text          - tekst

Provere koje vracaju tekst vracaju poruku o gresci, a prazan tekst kada je
odgovor ispravan.
"""

from music import (
    NOTE, UTISANA, ispravan_akord, predlog_akorda, razdvoji_akorde,
)


def sredina(pitanje):
    return (pitanje["min"] + pitanje["max"]) // 2


def uskladi(pitanje, odgovor):
    """Vraca zapamcen odgovor ako jos vazi za pitanje, inace None.
    Ponudene opcije zavise od ranijih odgovora, pa posle povratka i izmene
    stari odgovor mozda vise ne postoji medu opcijama."""
    if odgovor is None:
        return None
    tip = pitanje["tip"]
    if tip in ("radio", "combo"):
        return odgovor if odgovor in pitanje["opcije"] else None
    if tip == "checkbox":
        if not pitanje.get("dopuna"):
            odgovor = [a for a in odgovor if a in pitanje["opcije"]]
        najvise = pitanje.get("max_izbora")
        return None if najvise and len(odgovor) > najvise else odgovor
    if tip == "combo_grupa":
        stavke = pitanje["stavke"]
        if len(odgovor) != len(stavke):
            return None
        return [a if a in opcije else None
                for a, (_, opcije) in zip(odgovor, stavke)]
    if tip == "rang":
        return odgovor if sorted(odgovor) == sorted(pitanje["opcije"]) else None
    if tip == "slider":
        return odgovor if pitanje["min"] <= odgovor <= pitanje["max"] else None
    return odgovor


def pocetna_vrednost(pitanje, zapamceno):
    """Vrednost koju kontrola prikazuje: zapamcen odgovor, zatim
    podrazumevana vrednost pitanja, a na kraju prazan unos."""
    vrednost = uskladi(pitanje, zapamceno)
    if vrednost is None:
        vrednost = uskladi(pitanje, pitanje.get("podrazumevano"))

    tip = pitanje["tip"]
    if tip == "slider_grupa":
        poznato = vrednost or {}
        return {ime: poznato.get(ime, sredina(pitanje))
                for ime in pitanje["stavke"]}
    if vrednost is not None:
        return vrednost
    if tip == "checkbox":
        return []
    if tip == "combo_grupa":
        return [None] * len(pitanje["stavke"])
    if tip == "rang":
        return list(pitanje["opcije"])
    if tip == "slider":
        return sredina(pitanje)
    if tip == "text":
        return ""
    return None


def proveri(pitanje, odgovor):
    """Proverava odgovor na pitanje i vraca poruku o gresci ili ''."""
    tip = pitanje["tip"]
    if tip in ("radio", "combo"):
        if odgovor not in pitanje["opcije"]:
            return "Izaberite odgovor da biste nastavili."
        if odgovor in pitanje.get("onemogucene", {}):
            return f"Ova opcija nije dostupna: {pitanje['onemogucene'][odgovor]}."
    elif tip == "checkbox":
        najmanje = pitanje.get("min_izbora", 1)
        najvise = pitanje.get("max_izbora")
        if not odgovor:
            return "Izaberite odgovor da biste nastavili."
        if len(odgovor) < najmanje:
            return f"Oznacite najmanje {najmanje}."
        if najvise and len(odgovor) > najvise:
            return f"Mozete oznaciti najvise {najvise}."
    elif tip == "combo_grupa":
        if None in odgovor:
            return "Izaberite vrednost u svakoj listi."
    elif tip == "rang":
        if sorted(odgovor) != sorted(pitanje["opcije"]):
            return "Svaka stavka mora da bude na listi tacno jednom."
    elif tip == "slider":
        if not pitanje["min"] <= odgovor <= pitanje["max"]:
            return f"Vrednost mora biti od {pitanje['min']} do {pitanje['max']}."
    elif tip == "text" and not odgovor:
        return "Ovo polje je obavezno." if pitanje.get("obavezno") else ""

    dodatna = pitanje.get("provera")
    return dodatna(odgovor) if dodatna else ""


# --------------------------------------------------------------------------
# Dodatne provere (polje "provera" u pitanjima)
# --------------------------------------------------------------------------
def provera_akorda(naziv):
    if ispravan_akord(naziv):
        return ""
    predlog = predlog_akorda(naziv)
    poruka = f"Akord '{naziv}' nije prepoznat."
    return f"{poruka} Da li ste mislili {predlog}?" if predlog else poruka


def provera_liste_akorda(nazivi):
    for naziv in nazivi:
        greska = provera_akorda(naziv)
        if greska:
            return greska
    return ""


def provera_progresije(tekst):
    nazivi = razdvoji_akorde(tekst)
    return provera_liste_akorda(nazivi) if nazivi else "Unesite bar jedan akord."


def provera_razlicitih(vrednosti):
    if len(set(vrednosti)) < len(vrednosti):
        return "Svaka vrednost sme da se izabere samo jednom."
    return ""


def provera_pragova(pragovi):
    if all(prag == UTISANA for prag in pragovi):
        return "Unesite prag bar za jednu zicu."
    return ""


def provera_opsega_glasa(note):
    najniza, najvisa = note
    if NOTE.index(najniza) >= NOTE.index(najvisa):
        return "Najvisa nota mora biti visa od najnize."
    return ""


def provera_celog_broja(tekst):
    if tekst.isascii() and tekst.isdigit():
        return ""
    return "Unesite ceo broj (0 ili vise)."


def provera_najvise_pet_naziva(tekst):
    nazivi = [naziv for naziv in tekst.split(",") if naziv.strip()]
    if not nazivi:
        return "Unesite bar jedan naziv."
    if len(nazivi) > 5:
        return "Mozete uneti najvise 5 naziva, odvojenih zarezom."
    return ""
