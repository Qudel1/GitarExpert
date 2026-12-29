"""Izlaz modula M3: transponovana progresija i kapo (4.5, 6.9)."""

from capo import najbolji_polozaj, najkraci_pomak, opisi_polozaj
from music import (
    NOTE, ime_akorda, ime_tonaliteta, imena_u_tonalitetu, proceni_tonalitet,
    procitaj_akord, procitaj_tonalitet, razdvoji_akorde, transponuj,
)
from output import (
    dijagrami, izlaz, kako, napomena, pasus, podnaslov, polutona, tabela,
    tabulatura, za_levoruke,
)
from questions_m3 import LAKSI_AKORDI, TACAN_TONALITET
from tablature import STRUM, generisi_tab, ispisi_tab

NOTA_C2 = 36
SVI_POMACI = range(-5, 7)


def izvedi(baza, odgovori):
    nazivi = razdvoji_akorde(odgovori["P30"])
    akordi = [procitaj_akord(naziv) for naziv in nazivi]
    tonalitet = odgovori.get("P30b") or proceni_tonalitet(akordi)
    izbegavaj = odgovori.get("P35", [])
    najvisi_kapo = odgovori.get("P33a", 0)

    pomaci, razlozi = _pomaci(odgovori, tonalitet)
    pre = opisi_polozaj(akordi, 0, 0, baza.prstoredi, izbegavaj)
    posle = najbolji_polozaj(akordi, pomaci, najvisi_kapo, baza.prstoredi, izbegavaj)
    bez_kapoa = opisi_polozaj(akordi, posle.pomak, 0, baza.prstoredi, izbegavaj)

    tonika, mod = procitaj_tonalitet(tonalitet)
    novi = ime_tonaliteta(tonika + posle.pomak, mod)
    imena_oblika = imena_u_tonalitetu(
        ime_tonaliteta(tonika + posle.pomak - posle.kapo, mod))
    zvuk = [ime_akorda(transponuj(a, posle.pomak), imena_u_tonalitetu(novi))
            for a in akordi]
    oblici = [ime_akorda(oblik, imena_oblika) for oblik in posle.oblici]

    izvor = "vas odgovor" if "P30b" in odgovori else "procenjen iz akorda"
    blokovi = [
        pasus(f"Originalni tonalitet: {tonalitet} ({izvor}). "
              f"Novi tonalitet: {novi} ({_opis_pomaka(posle.pomak)})."),
    ]
    blokovi += [napomena(tekst) for tekst in razlozi]
    if posle.kapo:
        blokovi.append(napomena(
            f"Stavite kapo na {posle.kapo}. prag i svirajte {' - '.join(oblici)}."))
    zaglavlje = ["Original", "Zvuci kao"]
    kolone = [nazivi, zvuk]
    if posle.kapo:
        zaglavlje.append(f"Oblik uz kapo {posle.kapo}")
        kolone.append(oblici)
    blokovi.append(tabela(zaglavlje + ["Tezina"], [
        [*red, f"{p.tezina} od 5{', barre' if p.barre else ''}"]
        for *red, p in zip(*kolone, posle.prstoredi)
    ]))
    blokovi.append(pasus(_poredenje(pre, bez_kapoa, posle)))

    if odgovori["P37"] == "Akordi sa dijagramima":
        blokovi += [podnaslov("Prstoredi"),
                    dijagrami(zip(oblici, posle.prstoredi), za_levoruke(odgovori))]
    elif odgovori["P37"] == "Tabulatura":
        tab = generisi_tab(posle.prstoredi, STRUM, "4/4")
        uz_kapo = f" (pragovi se broje od kapoa na {posle.kapo}. pragu)"
        blokovi += [podnaslov("Tabulatura" + (uz_kapo if posle.kapo else "")),
                    tabulatura(ispisi_tab(tab, oblici))]
    if not najvisi_kapo and posle.barre:
        blokovi += _bez_barre(akordi, posle, tonika, mod, baza.prstoredi)
    blokovi.append(kako([
        "Broj isprobanih kombinacija visine i kapoa: "
        f"{len(pomaci) * (najvisi_kapo + 1)}. Izabrana je ona sa najmanjom cenom.",
        "Cena je zbir tezina razlicitih akorda, 2 po barre obliku, 0.3 po pragu "
        "kapoa i 2 po obliku koji zelite da izbegnete.",
        f"Cena pre: {pre.cena:.1f}, bez kapoa: {bez_kapoa.cena:.1f}, izabrano: "
        f"{posle.cena:.1f}.",
    ]))
    return izlaz(
        "Transpozicija i kapo", blokovi, original=nazivi, tonalitet=tonalitet,
        novi_tonalitet=novi, pomak=posle.pomak, akordi=zvuk, kapo=posle.kapo,
        oblici=oblici, tezina_pre=pre.tezina, tezina_bez_kapoa=bez_kapoa.tezina,
        tezina_posle=posle.tezina)


def _opis_pomaka(pomak):
    if pomak == 0:
        return "visina se ne menja"
    return f"{polutona(abs(pomak))} {'navise' if pomak > 0 else 'nanize'}"


def _pomaci(odgovori, tonalitet):
    """Dozvoljeni pomaci prema cilju iz P31 i objasnjenja za korisnika."""
    tonika, mod = procitaj_tonalitet(tonalitet)
    cilj = odgovori["P31"]
    if cilj == TACAN_TONALITET:
        ciljna, ciljni_mod = procitaj_tonalitet(odgovori["P34"])
        if ciljni_mod == mod:
            return [najkraci_pomak(ciljna - tonika)], []
        # Paralelni tonalitet ima iste tonove: C dur i A mol.
        ciljna += 9 if ciljni_mod == "dur" else 3
        return [najkraci_pomak(ciljna - tonika)], [
            f"Transpozicija ne moze da pretvori {mod} u {ciljni_mod}. Zato je "
            f"uzet {ime_tonaliteta(ciljna, mod)}, koji ima iste tonove kao "
            f"{odgovori['P34']}."]
    if cilj == LAKSI_AKORDI:
        vaznost = odgovori["P36"]
        najvise = najveci_pomak(vaznost)
        # Pomak za 6 navise i 6 nanize daje iste akorde.
        pomaci = [n for n in SVI_POMACI if abs(n) <= najvise]
        return pomaci, [f"Vaznost originalne visine je {vaznost} od 10, pa pomak "
                        f"moze da bude najvise {polutona(najvise)}."]
    if "P32" in odgovori:
        return [odgovori["P32"]], []
    return _pomak_za_glas(odgovori["P32b"], tonika)


def najveci_pomak(vaznost):
    """P36: 10 dozvoljava 1 poluton, a 1 nema ogranicenja (6 je pola oktave)."""
    return round(6 - 5 * (vaznost - 1) / 9)


def _pomak_za_glas(opseg, tonika):
    """Sistem ne zna melodiju, pa uzima da se ona krece u oktavi od tonike
    navise i tu oktavu smesta u sredinu opsega glasa."""
    najniza, najvisa = (NOTA_C2 + NOTE.index(nota) for nota in opseg)
    nova_tonika = (najniza + najvisa) // 2 - 6
    razlozi = [f"Pomak je procenjen iz vaseg opsega ({opseg[0]} do {opseg[1]}), uz "
               "pretpostavku da se melodija krece u jednoj oktavi od tonike "
               "navise. Proverite glasom i po potrebi pomerite za poluton-dva."]
    if najvisa - najniza < 12:
        razlozi.append("Opseg je manji od oktave, pa neke pesme nece moci cele "
                       "da stanu u njega.")
    return [najkraci_pomak(nova_tonika - tonika)], razlozi


def _poredenje(pre, bez_kapoa, posle):
    delovi = [f"Zbir tezina akorda: original {pre.tezina} (barre: {pre.barre})"]
    if posle.kapo:
        delovi.append(f"nova visina bez kapoa {bez_kapoa.tezina} "
                      f"(barre: {bez_kapoa.barre})")
        delovi.append(f"uz kapo {posle.tezina} (barre: {posle.barre})")
    else:
        delovi.append(f"nova visina {posle.tezina} (barre: {posle.barre})")
    return ", ".join(delovi) + "."


def _bez_barre(akordi, posle, tonika, mod, ponudi):
    """Bez kapoa: najblizi tonalitet u kome nema barre oblika."""
    moguci = [p for p in (opisi_polozaj(akordi, n, 0, ponudi) for n in SVI_POMACI)
              if not p.barre]
    if not moguci:
        return []
    najblizi = min(moguci, key=lambda p: (abs(p.pomak - posle.pomak), p.cena))
    novi = ime_tonaliteta(tonika + najblizi.pomak, mod)
    imena = imena_u_tonalitetu(novi)
    akordi_tekst = " - ".join(ime_akorda(a, imena) for a in najblizi.oblici)
    return [napomena(
        f"Bez kapoa ovde ima barre oblika. Najblizi tonalitet bez njih je {novi}: "
        f"{akordi_tekst} ({_opis_pomaka(najblizi.pomak)} od originala).")]
