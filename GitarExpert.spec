# PyInstaller: pravi dist/GitarExpert/GitarExpert.exe. Pokrece se iz build.bat.
import os

LOGO = os.path.join(SPECPATH, "assets", "logo.jpg")
IKONA = os.path.join(SPECPATH, "build", "logo.ico")

if os.path.exists(LOGO):
    from PIL import Image, ImageOps

    # Natpis se u maloj ikoni ne bi video, pa se uzima samo znak levo od njega.
    os.makedirs(os.path.dirname(IKONA), exist_ok=True)
    znak = Image.open(LOGO).crop((0, 0, 440, 262))
    ImageOps.pad(znak, (256, 256), color="white").save(IKONA)
else:
    IKONA = "NONE"

analiza = Analysis(
    ["main.py"],
    datas=[("assets", "assets"), ("data", "data")],
)
exe = EXE(
    PYZ(analiza.pure),
    analiza.scripts,
    exclude_binaries=True,  # one-folder: biblioteke su pored exe fajla
    name="GitarExpert",
    console=False,
    icon=IKONA,
)
COLLECT(exe, analiza.binaries, analiza.datas, name="GitarExpert")
