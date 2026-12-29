"""
Blokovi od kojih se sastavlja izlaz modula, bez ijedne linije o izgledu.

Izlaz je recnik: naslov, blokovi (ono sto se prikazuje) i podaci (rezultat u
obliku pogodnom za testove i za tabelu sessions). Ekran u screens.py zna da
prikaze svaku vrstu bloka.
"""


def izlaz(naslov, blokovi, **podaci):
    return {
        "naslov": naslov,
        "blokovi": [blok for blok in blokovi if blok],
        "podaci": podaci,
    }


def podnaslov(tekst):
    return {"vrsta": "podnaslov", "tekst": tekst}


def pasus(tekst):
    return {"vrsta": "pasus", "tekst": tekst} if tekst else None


def napomena(tekst):
    """Istaknuto obavestenje, npr. sta je sistem morao da zanemari."""
    return {"vrsta": "napomena", "tekst": tekst} if tekst else None


def stavke(redovi):
    return {"vrsta": "stavke", "redovi": list(redovi)} if redovi else None


def tabela(zaglavlje, redovi):
    return {"vrsta": "tabela", "zaglavlje": zaglavlje, "redovi": redovi}


def tabulatura(tekst):
    return {"vrsta": "tabulatura", "tekst": tekst}


def dijagrami(parovi, levoruki=False):
    """parovi su (ime akorda, Prstored); isti hvat se crta samo jednom."""
    return {
        "vrsta": "dijagrami",
        "levoruki": levoruki,
        "akordi": [
            {"ime": ime, "zice": list(p.zice), "prsti": list(p.prsti),
             "barre": p.barre}
            for ime, p in dict.fromkeys(parovi)
        ],
    }


def kako(redovi):
    """HOW: objasnjenje koje se otvara dugmetom 'Kako je dobijeno?'."""
    return {"vrsta": "kako", "redovi": list(redovi)} if redovi else None


def za_levoruke(odgovori):
    """Zelja iz P6c vazi za dijagrame u svim modulima."""
    return "Levoruki prikaz dijagrama" in odgovori.get("P6c", [])


def polutona(koliko):
    """1 -> '1 poluton', 2 -> '2 polutona', 5 -> '5 polutonova'"""
    return f"{koliko} " + (
        "poluton" if koliko == 1 else "polutona" if koliko < 5 else "polutonova")


def broj(vrednost):
    """1.75 -> '1.75', 2.0 -> '2'"""
    return f"{vrednost:.2f}".rstrip("0").rstrip(".")
