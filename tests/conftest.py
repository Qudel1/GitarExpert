"""Testovi izgleda rade bez pravog prozora na ekranu."""

import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
