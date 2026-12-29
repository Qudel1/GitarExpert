"""Testovi izgleda rade bez pravog prozora na ekranu, a svi testovi koriste
bazu u privremenom folderu (ne onu pored main.py)."""

import os

import pytest
from PyQt6.QtWidgets import QApplication

from database import Baza
from main import GlavniProzor
from screens import podesi_izgled

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
# Platforma offscreen ne nalazi sama fontove, pa bi sirina teksta bila pogresna.
FONTOVI = "C:/Windows/Fonts"
if os.path.isdir(FONTOVI):
    os.environ.setdefault("QT_QPA_FONTDIR", FONTOVI)


@pytest.fixture(scope="session")
def baza(tmp_path_factory):
    baza = Baza(str(tmp_path_factory.mktemp("baza") / "gitarexpert.db"))
    yield baza
    baza.zatvori()


@pytest.fixture(scope="session")
def aplikacija():
    app = QApplication.instance() or QApplication([])
    podesi_izgled(app)
    return app


@pytest.fixture
def prozor(aplikacija, baza):
    prozor = GlavniProzor(baza)
    prozor.show()
    yield prozor
    prozor.close()
    prozor.deleteLater()
    aplikacija.processEvents()
