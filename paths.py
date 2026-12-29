"""Putanje do fajlova programa, pri razvoju i u zapakovanoj aplikaciji."""

import os
import sys


def putanja_do(*delovi, upisiva=False):
    """Pri razvoju je sve pored main.py. U zapakovanoj aplikaciji (sys.frozen)
    resursi su tamo gde ih stavi PyInstaller, a fajlovi koje program menja
    (upisiva=True) u %LOCALAPPDATA%, jer instalacioni folder nije upisiv."""
    if not getattr(sys, "frozen", False):
        osnova = os.path.dirname(os.path.abspath(__file__))
    elif upisiva:
        osnova = os.path.join(os.environ["LOCALAPPDATA"], "GitarExpert")
    else:
        osnova = getattr(sys, "_MEIPASS", os.path.dirname(sys.executable))
    return os.path.join(osnova, *delovi)
