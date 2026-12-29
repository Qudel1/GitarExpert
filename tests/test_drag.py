"""Pravo prevlacenje misem u listi za rangiranje.

Platforma "offscreen", na kojoj rade ostali testovi izgleda, ne podrzava drag
and drop. Zato se ovaj fajl pokrece kao poseban proces na platformi "minimal",
koja takode ne otvara prozor na ekranu.
"""

import json
import os
import subprocess
import sys
from pathlib import Path

FOLDER = Path(__file__).resolve().parent.parent
# (red sa kog se vuce, red na koji se pusta, iznad njega?, ocekivani redosled)
PREVLACENJA = [
    (3, 0, True, [3, 0, 1, 2]),
    (0, 2, False, [1, 2, 0, 3]),
    (0, 3, False, [1, 2, 3, 0]),
    (1, 1, True, [0, 1, 2, 3]),
]


def test_prevlacenje_menja_redosled_i_ne_gubi_stavke():
    proces = subprocess.run(
        [sys.executable, __file__], capture_output=True, text=True, timeout=60,
        env={**os.environ, "QT_QPA_PLATFORM": "minimal"})
    assert proces.returncode == 0, proces.stderr
    assert json.loads(proces.stdout) == [ocekivano for *_, ocekivano in PREVLACENJA]


def prevuci(app, lista, sa, na, iznad):
    from PyQt6.QtCore import QEvent, QPoint, QPointF, Qt, QTimer
    from PyQt6.QtGui import QMouseEvent
    from PyQt6.QtTest import QTest

    prozor = lista.window().windowHandle()
    levi, nijedan = Qt.MouseButton.LeftButton, Qt.MouseButton.NoButton

    def tacka(red, y):
        polje = lista.visualItemRect(lista.item(red))
        return lista.viewport().mapTo(
            lista.window(), QPoint(polje.center().x(), y(polje)))

    def posalji(vrsta, mesto, dugme, pritisnuta):
        app.postEvent(prozor, QMouseEvent(
            vrsta, QPointF(mesto), QPointF(prozor.mapToGlobal(mesto)), dugme,
            pritisnuta, Qt.KeyboardModifier.NoModifier))

    pocetak = tacka(sa, lambda polje: polje.center().y())
    kraj = tacka(na, lambda polje: polje.top() + 2 if iznad else polje.bottom() - 2)
    # Dok prevlacenje traje, Qt ceka u svojoj petlji. Zato se nastavak pokreta i
    # pustanje dugmeta zakazuju unapred.
    for cekanje, mesto in ((200, kraj), (300, kraj + QPoint(1, 0))):
        QTimer.singleShot(cekanje, lambda m=mesto: posalji(
            QEvent.Type.MouseMove, m, nijedan, levi))
    QTimer.singleShot(400, lambda: posalji(
        QEvent.Type.MouseButtonRelease, kraj, levi, nijedan))
    QTest.mousePress(prozor, levi, Qt.KeyboardModifier.NoModifier, pocetak)
    QTest.mouseMove(prozor, pocetak + QPoint(0, 15))
    QTest.qWait(50)
    QTest.mouseMove(prozor, pocetak + QPoint(0, 30))
    QTest.qWait(700)


def main():
    sys.path.insert(0, str(FOLDER))
    from PyQt6.QtWidgets import QApplication

    from controls import RangUnos
    from questions_m1 import PRIORITETI

    app = QApplication([])
    rezultati = []
    for sa, na, iznad, _ in PREVLACENJA:
        unos = RangUnos({"opcije": PRIORITETI, "odgovor": PRIORITETI})
        unos.resize(500, 400)
        unos.show()
        app.processEvents()
        prevuci(app, unos.lista, sa, na, iznad)
        rezultati.append([PRIORITETI.index(stavka) for stavka in unos.odgovor()])
        unos.close()
    print(json.dumps(rezultati))


if __name__ == "__main__":
    main()
