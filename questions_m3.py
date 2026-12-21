"""Modul M3: transpozicija i kapo (dokumentacija, poglavlje 4.5)."""

from common import DA, DA_NE, KRAJ
from music import NOTE, TONALITETI
from validation import provera_opsega_glasa, provera_progresije

ZBOG_GLASA = "Pesma je previsoka ili preniska za moj glas"
LAKSI_AKORDI = "Zelim lakse akorde"
TACAN_TONALITET = "Zelim tacno odreden tonalitet"

PITANJA_M3 = {
    "P30": {
        "tip": "text",
        "tekst": "Unesite akorde pesme (npr. Am F C G).",
        "zasto": "Ovi akordi se prebacuju u drugi tonalitet.",
        "obavezno": True,
        "provera": provera_progresije,
        "sledece": "P30a",
    },
    "P30a": {
        "tip": "radio",
        "tekst": "Znate li originalni tonalitet?",
        "zasto": "Ako ga ne znate, odreduje se iz unetih akorda.",
        "opcije": DA_NE,
        "sledece": lambda a, o: "P30b" if a == DA else "P31",
    },
    "P30b": {
        "tip": "combo",
        "tekst": "Izaberite originalni tonalitet.",
        "zasto": "Od originalnog tonaliteta se racuna pomak.",
        "opcije": TONALITETI,
        "sledece": "P31",
    },
    "P31": {
        "tip": "radio",
        "tekst": "Sta je cilj transpozicije?",
        "zasto": "Od cilja zavisi da li se trazi visina, lakoca ili tonalitet.",
        "opcije": [ZBOG_GLASA, LAKSI_AKORDI, TACAN_TONALITET],
        "sledece": lambda a, o: {
            ZBOG_GLASA: "P32a", LAKSI_AKORDI: "P35", TACAN_TONALITET: "P34",
        }[a],
    },
    "P32a": {
        "tip": "radio",
        "tekst": "Pevate li pesmu?",
        "zasto": "Ako pevate, pomak moze da se izracuna iz vaseg opsega glasa.",
        "opcije": DA_NE,
        "sledece": lambda a, o: "P32b" if a == DA else "P32",
    },
    "P32b": {
        "tip": "combo_grupa",
        "tekst": "Koju najnizu i najvisu notu pevate?",
        "zasto": "Pesma treba da stane u vas opseg glasa.",
        "stavke": [("Najniza nota", NOTE), ("Najvisa nota", NOTE)],
        "provera": provera_opsega_glasa,
        "sledece": "P33",
    },
    "P32": {
        "tip": "slider",
        "tekst": "Za koliko polutonova?",
        "zasto": "Negativna vrednost spusta pesmu, a pozitivna je podize.",
        "min": -6,
        "max": 6,
        "sledece": "P33",
    },
    "P35": {
        "tip": "checkbox",
        "tekst": "Koje oblike akorda zelite da izbegnete?",
        "zasto": "Trazi se tonalitet u kome tih oblika ima sto manje.",
        "opcije": [
            "Barre (F, Bm)", "Sirok raspon", "Cetiri prsta", "Utisane zice",
        ],
        "sledece": "P36",
    },
    "P36": {
        "tip": "slider",
        "tekst": "Koliko vam je vazno da zadrzite originalnu visinu?",
        "zasto": "10 dozvoljava pomak od najvise 1 polutona, a 1 nema "
                 "ogranicenja.",
        "min": 1,
        "max": 10,
        "sledece": "P33",
    },
    "P34": {
        "tip": "combo",
        "tekst": "Izaberite ciljni tonalitet.",
        "zasto": "Pomak je razlika izmedu originalnog i ciljnog tonaliteta.",
        "opcije": TONALITETI,
        "sledece": "P33",
    },
    "P33": {
        "tip": "radio",
        "tekst": "Imate li kapo?",
        "zasto": "Kapo omogucava lakse oblike akorda u istom tonalitetu.",
        "opcije": DA_NE,
        "sledece": lambda a, o: "P33a" if a == DA else "P37",
    },
    "P33a": {
        "tip": "slider",
        "tekst": "Do kog praga vam je udobno da stavite kapo?",
        "zasto": "Pozicije kapoa iznad ovog praga se ne razmatraju.",
        "min": 0,
        "max": 7,
        "jedinica": "prag",
        "sledece": "P37",
    },
    "P37": {
        "tip": "radio",
        "tekst": "Kako zelite rezultat?",
        "zasto": "Od izbora zavisi oblik u kome se akordi prikazuju.",
        "opcije": ["Samo akordi", "Akordi sa dijagramima", "Tabulatura"],
        "sledece": KRAJ,
    },
}

M3 = {
    "naziv": "M3 \u00b7 Transpozicija i kapo",
    "opcija": "Treba mi pesma u drugom tonalitetu ili kapo",
    "prvo": "P30",
    "najduze": 9,
    "pitanja": PITANJA_M3,
}
