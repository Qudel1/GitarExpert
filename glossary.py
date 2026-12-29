"""Recnik pojmova: pretraga i fusnote uz pitanja. Bez ijedne linije o izgledu."""

import re

from common import bez_kvacica


class Recnik:
    def __init__(self, pojmovi):
        """pojmovi su redovi tabele glossary: recnici sa poljima pojam,
        objasnjenje i oblici (reci po kojima se pojam prepoznaje u tekstu)."""
        self.pojmovi = pojmovi
        self._pojam_za_oblik = {
            oblik: red for red in pojmovi for oblik in red["oblici"]}
        # Duzi oblici idu prvi, da "power chord" ili "sus akord" budu jedan pojam.
        oblici = sorted(self._pojam_za_oblik, key=len, reverse=True)
        self._izraz = re.compile(rf"\b({'|'.join(map(re.escape, oblici))})\b")

    def trazi(self, upit):
        """Pojmovi za upit: prvo tacan pojam, zatim oni kojima neka rec u nazivu
        ili obliku tako pocinje, a na kraju oni koji ga samo sadrze."""
        upit = " ".join(bez_kvacica(upit).split())

        def mesto(red):
            if upit in red["oblici"]:
                return 0
            if any(f" {upit}" in f" {oblik}" for oblik in red["oblici"]):
                return 1
            sve = [*red["oblici"], red["objasnjenje"].lower()]
            return 2 if any(upit in tekst for tekst in sve) else None

        nadeni = [(mesto(red), red) for red in self.pojmovi]
        return [red for m, red in sorted(
            (par for par in nadeni if par[0] is not None), key=lambda par: par[0])]

    def u_tekstu(self, tekst):
        """Pojmovi koji se pominju u tekstu, svaki jednom, redom pojavljivanja."""
        nadeni = {}
        for oblik in self._izraz.findall(bez_kvacica(tekst)):
            red = self._pojam_za_oblik[oblik]
            nadeni.setdefault(red["pojam"], red)
        return list(nadeni.values())

    def fusnote(self, tekst):
        """'* prag: Metalna precka ...', po jedan red za svaki pojam iz teksta."""
        return "\n".join(
            f"* {red['pojam']}: {red['objasnjenje']}" for red in self.u_tekstu(tekst))
