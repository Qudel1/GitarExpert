"""Testovi izgleda rade bez pravog prozora na ekranu, a svi testovi koriste
bazu u privremenom folderu (ne onu pored main.py)."""

import os

import pytest

from database import Baza

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")


@pytest.fixture(scope="session")
def baza(tmp_path_factory):
    baza = Baza(str(tmp_path_factory.mktemp("baza") / "gitarexpert.db"))
    yield baza
    baza.zatvori()
