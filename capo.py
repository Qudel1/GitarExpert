"""Transpozicija progresije i izbor kapoa (dokumentacija 6.9)."""

from typing import NamedTuple

from music import transponuj

KAZNA_BARRE = 2
KAZNA_PO_PRAGU = 0.3
KAZNA_IZBEGNUT = 2

# Odgovor na P35 -> da li prstored ima taj oblik.
OBLICI = {
    "Barre (F, Bm)": lambda p: p.barre,
    "Sirok raspon": lambda p: p.raspon >= 3,
    "Cetiri prsta": lambda p: p.broj_prstiju >= 4,
    "Utisane zice": lambda p: None in p.zice,
}


class Polozaj(NamedTuple):
    pomak: int       # za koliko polutonova se menja visina pesme
    kapo: int        # prag na kome je kapo (0 = bez njega)
    oblici: tuple    # akordi koji se sviraju uz kapo
    prstoredi: tuple
    tezina: int      # zbir tezina razlicitih oblika
    barre: int       # broj barre oblika
    cena: float


def opisi_polozaj(akordi, pomak, kapo, ponudi, izbegavaj=()):
    """Kako se progresija svira kada zvuci za pomak vise, uz kapo na tom pragu.
    ponudi(akord) vraca prstorede, prvo uobicajeni. Drugi dolazi u obzir samo
    ako korisnik neke oblike zeli da izbegne."""
    oblici = tuple(transponuj(akord, pomak - kapo) for akord in akordi)

    def cena(p):
        izbegnuto = sum(OBLICI[ime](p) for ime in izbegavaj)
        return p.tezina + KAZNA_BARRE * p.barre + KAZNA_IZBEGNUT * izbegnuto

    izbor = {
        oblik: min(ponudi(oblik), key=cena) if izbegavaj else ponudi(oblik)[0]
        for oblik in oblici
    }
    return Polozaj(
        pomak, kapo, oblici, tuple(izbor[oblik] for oblik in oblici),
        sum(p.tezina for p in izbor.values()),
        sum(p.barre for p in izbor.values()),
        sum(map(cena, izbor.values())) + KAZNA_PO_PRAGU * kapo,
    )


def najbolji_polozaj(akordi, pomaci, najvisi_kapo, ponudi, izbegavaj=()):
    """Najjeftiniji polozaj za date pomake i kapo od 0 do najvisi_kapo. Kod
    iste cene prednost ima manji pomak, pa nizi kapo."""
    return min(
        (opisi_polozaj(akordi, pomak, kapo, ponudi, izbegavaj)
         for pomak in pomaci for kapo in range(najvisi_kapo + 1)),
        key=lambda p: (round(p.cena, 2), abs(p.pomak), p.kapo),
    )


def najkraci_pomak(polutonova):
    """Pomak u opsegu -5 do 6: umesto 10 navise ide 2 nanize."""
    return (polutonova + 5) % 12 - 5
