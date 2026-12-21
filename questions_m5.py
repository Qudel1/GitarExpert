"""Modul M5: plan ucenja (dokumentacija, poglavlje 4.7)."""

from common import KRAJ
from music import AKORDI
from validation import provera_najvise_pet_naziva

PESMA = "Pesma koju zelim"
TEORIJA = "Teorija akorda i progresija"
NASTUP = "Nastup ili bend za odredeni datum"
NIJEDAN = "Nijedan od navedenih"

PITANJA_M5 = {
    "P50": {
        "tip": "radio",
        "tekst": "Sta je cilj ucenja?",
        "zasto": "Cilj odreduje sadrzaj i redosled plana.",
        "opcije": ["Prvih 5 akorda", PESMA, "Barre akordi", TEORIJA, NASTUP],
        "sledece": lambda a, o: {
            PESMA: "P53", TEORIJA: "P50a", NASTUP: "P50b",
        }.get(a, "P51"),
    },
    "P50a": {
        "tip": "slider",
        "tekst": "Koliko znate muzicku teoriju?",
        "zasto": "Odreduje dubinu teorijskih vezbi u planu.",
        "min": 1,
        "max": 10,
        "sledece": "P51",
    },
    "P50b": {
        "tip": "slider",
        "tekst": "Za koliko nedelja treba da budete spremni?",
        "zasto": "Odreduje trajanje plana.",
        "min": 1,
        "max": 52,
        "sledece": "P51",
    },
    "P53": {
        "tip": "text",
        "tekst": "Koje pesme zelite da naucite? (do 5, odvojite zarezom)",
        "zasto": "Iz pesama se izvode akordi koje treba nauciti.",
        "obavezno": True,
        "provera": provera_najvise_pet_naziva,
        "sledece": "P51",
    },
    "P51": {
        "tip": "slider",
        "tekst": "Koliko minuta dnevno mozete da vezbate?",
        "zasto": "Od vremena zavisi koliko vezbi staje u jedan dan.",
        "min": 5,
        "max": 120,
        "jedinica": "min",
        "sledece": "P51a",
    },
    "P51a": {
        "tip": "checkbox",
        "tekst": "Koje dane vezbate?",
        "zasto": "Plan se rasporeduje na dane kada imate vremena.",
        "opcije": [
            "Ponedeljak", "Utorak", "Sreda", "Cetvrtak", "Petak", "Subota",
            "Nedelja",
        ],
        "sledece": "P52",
    },
    "P52": {
        "tip": "checkbox",
        "tekst": "Koje akorde vec znate?",
        "zasto": "Poznati akordi se ne uce ispocetka.",
        "opcije": AKORDI + [NIJEDAN],
        "iskljucive": [NIJEDAN],
        # Bez poznatih akorda nema sta da se ocenjuje u P52a.
        "sledece": lambda a, o: "P54" if NIJEDAN in a else "P52a",
    },
    "P52a": {
        "tip": "slider_grupa",
        "tekst": "Koliko dobro znate svaki izabrani akord?",
        "zasto": "Akord sa ocenom manjom od 6 ostaje u planu kao ponavljanje.",
        "stavke": lambda o: o["P52"],
        "min": 1,
        "max": 10,
        "sledece": "P54",
    },
    "P54": {
        "tip": "checkbox",
        "tekst": "Kako najvise volite da ucite?",
        "zasto": "Vezbe se biraju prema nacinu ucenja koji vam prija.",
        "opcije": ["Pesme", "Vezbe prelaza", "Teorija", "Slobodno sviranje"],
        "sledece": "P55",
    },
    "P55": {
        "tip": "slider",
        "tekst": "Koliko intenzivan plan zelite?",
        "zasto": "Odreduje koliko se novih akorda uvodi nedeljno.",
        "min": 1,
        "max": 10,
        "sledece": KRAJ,
    },
}

M5 = {
    "naziv": "M5 \u00b7 Plan ucenja",
    "opcija": "Zelim plan ucenja",
    "prvo": "P50",
    "najduze": 8,
    "pitanja": PITANJA_M5,
}
