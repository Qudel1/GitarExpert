"""
Pocetni podaci baze: sabloni progresija i biblioteka tabulatura.

Tabulature su jednostavne vezbe, rifovi i pratnje napravljeni za ovaj program,
a ne tude pesme. Ovde su zapisane kao akordi i obrazac, ili kao niz tonova
"zica-prag", a tekst tabulature se iz toga ispisuje pri punjenju baze.
"""

from seed_rules import BLUES, DZEZ, FOLK, KLASICNA, METAL, POP
from tablature import BAS_AKORD, PREBIRANJE, STRUM

VEDRO, TUZNO, NAPETO, NOSTALGICNO, ENERGICNO = (
    "Vedro", "Tuzno", "Napeto", "Nostalgicno", "Energicno")

DVANAEST = "I7-I7-I7-I7-IV7-IV7-I7-I7-V7-IV7-I7-V7"
DVANAEST_BRZA = "I7-IV7-I7-I7-IV7-IV7-I7-I7-V7-IV7-I7-V7"
OSAM = "I7-V7-IV7-IV7-I7-V7-I7-V7"
U_MOLU = "i-i-i-i-iv-iv-i-i-v-iv-i-v"
# Odgovor na P3b -> sabloni koji dolaze u obzir.
BLUES_FORME = {
    "12-taktni (I-IV-V)": [DVANAEST],
    "8-taktni": [OSAM],
    "Blues u molu (i-iv-v)": [U_MOLU],
    "Shuffle ritam": [DVANAEST, DVANAEST_BRZA],
}

# (rimski brojevi, mod, zanrovi, raspolozenja, tezina sablona 1-5)
SABLONI = [
    # Tri akorda
    ("I-IV-V", "dur", [POP, FOLK, METAL, KLASICNA], [VEDRO, ENERGICNO], 1),
    ("I-V-IV", "dur", [POP, FOLK, METAL], [ENERGICNO], 1),
    ("vi-IV-V", "dur", [POP, KLASICNA], [TUZNO, NAPETO], 2),
    ("iim7-V7-Imaj7", "dur", [DZEZ], [VEDRO, NOSTALGICNO], 3),
    ("i-VI-VII", "mol", [POP, METAL], [ENERGICNO, NAPETO], 2),
    ("i-iv-V", "mol", [FOLK, KLASICNA], [TUZNO, NAPETO], 3),
    ("i-VII-VI", "mol", [POP, FOLK, METAL], [NOSTALGICNO, TUZNO], 2),
    ("iim7b5-V7-im7", "mol", [DZEZ], [TUZNO, NAPETO], 4),
    # Cetiri akorda
    ("I-V-vi-IV", "dur", [POP, METAL], [VEDRO, ENERGICNO], 2),
    ("vi-IV-I-V", "dur", [POP, FOLK], [TUZNO], 2),
    ("I-vi-IV-V", "dur", [POP], [NOSTALGICNO], 2),
    ("I-IV-I-V", "dur", [FOLK, POP], [VEDRO], 1),
    ("vi-V-IV-I", "dur", [POP, FOLK], [NOSTALGICNO], 2),
    ("I-iii-IV-V", "dur", [POP, KLASICNA], [NOSTALGICNO, VEDRO], 3),
    ("Imaj7-vim7-iim7-V7", "dur", [DZEZ], [VEDRO, NOSTALGICNO], 4),
    ("i-VI-III-VII", "mol", [POP, METAL, FOLK], [TUZNO, ENERGICNO], 2),
    ("i-iv-VII-III", "mol", [KLASICNA, FOLK], [NOSTALGICNO], 3),
    ("i-VII-VI-V", "mol", [KLASICNA, METAL], [NAPETO], 3),
    ("i-VII-VI-VII", "mol", [POP, METAL, FOLK], [ENERGICNO], 2),
    ("im7-ivm7-iim7b5-V7", "mol", [DZEZ], [TUZNO, NAPETO], 4),
    # Pet akorda
    ("I-V-vi-IV-V", "dur", [POP, FOLK, METAL, KLASICNA], [VEDRO, ENERGICNO], 2),
    ("Imaj7-vim7-iim7-V7-Imaj7", "dur", [DZEZ], [VEDRO, NOSTALGICNO], 4),
    ("i-VI-III-VII-i", "mol", [POP, FOLK, METAL, KLASICNA], [TUZNO, ENERGICNO], 2),
    ("im7-ivm7-iim7b5-V7-im7", "mol", [DZEZ], [TUZNO, NAPETO], 4),
    # Sest akorda
    ("I-V-vi-iii-IV-V", "dur", [POP, FOLK, METAL, KLASICNA],
     [NOSTALGICNO, VEDRO], 3),
    ("Imaj7-IVmaj7-iiim7-vim7-iim7-V7", "dur", [DZEZ], [VEDRO, NOSTALGICNO], 4),
    ("i-VII-III-VI-iv-V", "mol", [POP, FOLK, METAL, KLASICNA], [TUZNO, NAPETO], 3),
    ("im7-VImaj7-ivm7-iim7b5-V7-im7", "mol", [DZEZ], [TUZNO, NAPETO], 5),
    # Sedam akorda
    ("I-V-vi-iii-IV-I-V", "dur", [POP, FOLK, METAL, KLASICNA],
     [NOSTALGICNO, VEDRO], 3),
    ("Imaj7-IVmaj7-iiim7-vim7-iim7-V7-Imaj7", "dur", [DZEZ],
     [VEDRO, NOSTALGICNO], 4),
    ("i-VII-VI-III-iv-i-V", "mol", [POP, FOLK, METAL, KLASICNA], [TUZNO, NAPETO], 3),
    ("im7-ivm7-VII7-IIImaj7-VImaj7-iim7b5-V7", "mol", [DZEZ],
     [TUZNO, NOSTALGICNO], 5),
    # Osam akorda
    ("I-V-vi-iii-IV-I-IV-V", "dur", [POP, FOLK, METAL, KLASICNA],
     [NOSTALGICNO, VEDRO], 3),
    ("Imaj7-vim7-iim7-V7-iiim7-vim7-iim7-V7", "dur", [DZEZ],
     [VEDRO, NOSTALGICNO], 4),
    ("i-V-i-VII-III-VII-i-V", "mol", [POP, FOLK, METAL, KLASICNA],
     [TUZNO, NOSTALGICNO], 3),
    ("im7-ivm7-VII7-IIImaj7-VImaj7-iim7b5-V7-im7", "mol", [DZEZ],
     [TUZNO, NOSTALGICNO], 5),
    # Blues forme (broj taktova je stalan)
    (DVANAEST, "dur", [BLUES], [ENERGICNO], 2),
    (DVANAEST_BRZA, "dur", [BLUES], [ENERGICNO], 3),
    (OSAM, "dur", [BLUES], [NOSTALGICNO], 2),
    (U_MOLU, "mol", [BLUES], [TUZNO], 2),
]

VEZBA, PESMA, RIFF, SOLO = "Vezba", "Pesma", "Riff", "Solo"
IZVOR = "GitarExpert, sopstvena vezba"
BLUES_U_A = "A7 A7 A7 A7 D7 D7 A7 A7 E7 D7 A7 E7"
BLUES_U_E = "E7 E7 E7 E7 A7 A7 E7 E7 B7 A7 E7 B7"
BLUES_A_MOL = "Am Am Am Am Dm Dm Am Am Em Dm Am Em"

# (naziv, tip, zanr, tonalitet, tezina 1-10, bpm, takt, akordi, sadrzaj)
# sadrzaj je obrazac sviranja akorda ili lista taktova sa tonovima "zica-prag".
# Kod vezbi sa tonovima akordi su pratnja uz koju se sviraju.
TABULATURE = [
    # Prelazi izmedu akorda
    ("Prelaz Em - Am", VEZBA, FOLK, "E mol", 1, 60, "4/4", "Em Am Em Am", STRUM),
    ("Prelaz G - C", VEZBA, FOLK, "G dur", 3, 60, "4/4", "G C G C", STRUM),
    ("Prelaz D - A", VEZBA, POP, "D dur", 2, 65, "4/4", "D A D A", STRUM),
    ("Prelaz C - Am", VEZBA, POP, "C dur", 2, 65, "4/4", "C Am C Am", STRUM),
    ("Prelaz G - D", VEZBA, FOLK, "G dur", 3, 65, "4/4", "G D G D", STRUM),
    ("Prelaz E - A", VEZBA, POP, "E dur", 1, 70, "4/4", "E A E A", STRUM),
    ("Prelaz Am - F", VEZBA, POP, "A mol", 5, 60, "4/4", "Am F Am F", STRUM),
    ("Prelaz C - F - G", VEZBA, POP, "C dur", 6, 60, "4/4", "C F G C", STRUM),
    ("Prelaz Bm - G - A", VEZBA, POP, "B mol", 6, 65, "4/4", "Bm G A Bm", STRUM),
    ("Prelaz Dm - A7", VEZBA, KLASICNA, "D mol", 3, 60, "4/4", "Dm A7 Dm A7", STRUM),
    ("Prelaz D7 - G - C", VEZBA, FOLK, "G dur", 3, 70, "4/4", "D7 G C G", STRUM),
    ("Prelaz E7 - Am - Dm", VEZBA, KLASICNA, "A mol", 2, 60, "4/4",
     "E7 Am Dm Am", STRUM),
    ("Barre vezba F - Bb - C", VEZBA, POP, "F dur", 8, 60, "4/4",
     "F Bb C F", STRUM),
    ("Barre vezba F#m - Bm - E", VEZBA, POP, "A dur", 8, 60, "4/4",
     "F#m Bm E F#m", STRUM),
    ("Prelaz Cmaj7 - Am7", VEZBA, DZEZ, "C dur", 3, 70, "4/4",
     "Cmaj7 Am7 Cmaj7 Am7", STRUM),
    ("ii-V-I u C duru", VEZBA, DZEZ, "C dur", 6, 80, "4/4",
     "Dm7 G7 Cmaj7 Cmaj7", STRUM),
    ("ii-V-I u G duru", VEZBA, DZEZ, "G dur", 6, 80, "4/4",
     "Am7 D7 Gmaj7 Gmaj7", STRUM),
    ("ii-V-i u A molu", VEZBA, DZEZ, "A mol", 7, 75, "4/4",
     "Bm7b5 E7 Am7 Am7", STRUM),
    # Prebiranje
    ("Prebiranje Em G D A", VEZBA, FOLK, "D dur", 4, 70, "4/4",
     "Em G D A", PREBIRANJE),
    ("Prebiranje Am F C G", VEZBA, KLASICNA, "A mol", 6, 70, "4/4",
     "Am F C G", PREBIRANJE),
    ("Prebiranje C Am Dm G7", VEZBA, KLASICNA, "C dur", 4, 70, "4/4",
     "C Am Dm G7", PREBIRANJE),
    ("Prebiranje u 6/8: Am Dm E", VEZBA, KLASICNA, "A mol", 4, 80, "6/8",
     "Am Dm E Am", PREBIRANJE),
    ("Prebiranje u 3/4: G Em C D", VEZBA, FOLK, "G dur", 4, 80, "3/4",
     "G Em C D", PREBIRANJE),
    ("Prebiranje Dsus2 D Dsus4", VEZBA, POP, "D dur", 3, 75, "4/4",
     "Dsus2 D Dsus4 D", PREBIRANJE),
    ("Prebiranje Asus2 A Asus4", VEZBA, POP, "A dur", 2, 75, "4/4",
     "Asus2 A Asus4 A", PREBIRANJE),
    ("Prebiranje Cadd9 G Em D", VEZBA, POP, "G dur", 4, 75, "4/4",
     "Cadd9 G Em D", PREBIRANJE),
    # Lestvice
    ("Lestvica C dur", VEZBA, KLASICNA, "C dur", 3, 60, "4/4", "C F G",
     ["5-3 4-0 4-2 4-3 3-0 3-2 2-0 2-1", "2-1 2-0 3-2 3-0 4-3 4-2 4-0 5-3"]),
    ("Lestvica G dur", VEZBA, KLASICNA, "G dur", 3, 60, "4/4", "G C D",
     ["6-3 5-0 5-2 5-3 4-0 4-2 4-4 3-0", "3-0 4-4 4-2 4-0 5-3 5-2 5-0 6-3"]),
    ("Lestvica A mol", VEZBA, KLASICNA, "A mol", 3, 60, "4/4", "Am Dm Em",
     ["5-0 5-2 5-3 4-0 4-2 4-3 3-0 3-2", "3-2 3-0 4-3 4-2 4-0 5-3 5-2 5-0"]),
    ("Pentatonika A mol", VEZBA, BLUES, "A mol", 4, 70, "3/4", "Am Dm Em",
     ["6-5 6-8 5-5 5-7 4-5 4-7", "3-5 3-7 2-5 2-8 1-5 1-8"]),

    # Pratnje
    ("Pratnja u G duru", PESMA, FOLK, "G dur", 3, 90, "4/4", "G C D G", BAS_AKORD),
    ("Pratnja u C duru", PESMA, FOLK, "C dur", 6, 90, "4/4", "C F G C", BAS_AKORD),
    ("Pratnja u D duru", PESMA, FOLK, "D dur", 3, 95, "4/4", "D G A D", BAS_AKORD),
    ("Valcer u G duru", PESMA, FOLK, "G dur", 3, 100, "3/4", "G C D7 G", BAS_AKORD),
    ("Valcer u A molu", PESMA, KLASICNA, "A mol", 3, 100, "3/4",
     "Am Dm E Am", BAS_AKORD),
    ("Balada u E molu", PESMA, POP, "E mol", 4, 70, "4/4", "Em D C D", PREBIRANJE),
    ("Balada u A molu", PESMA, POP, "A mol", 6, 70, "4/4", "Am G F E", PREBIRANJE),
    ("Vedra pesma u D duru", PESMA, POP, "D dur", 5, 110, "4/4", "D A Bm G", STRUM),
    ("Vedra pesma u G duru", PESMA, POP, "G dur", 3, 110, "4/4", "G D Em C", STRUM),
    ("Setna pesma u C duru", PESMA, POP, "C dur", 5, 80, "4/4", "C Am F G", STRUM),
    ("Uspavanka u E molu", PESMA, KLASICNA, "E mol", 4, 60, "6/8",
     "Em Am D G", PREBIRANJE),
    ("Dzez pratnja u C duru", PESMA, DZEZ, "C dur", 5, 90, "4/4",
     "Cmaj7 Am7 Dm7 G7", STRUM),
    ("Blues pratnja u A", PESMA, BLUES, "A dur", 3, 90, "4/4", BLUES_U_A, STRUM),
    ("Blues pratnja u E", PESMA, BLUES, "E dur", 4, 90, "4/4", BLUES_U_E, STRUM),
    ("Blues pratnja u A molu", PESMA, BLUES, "A mol", 3, 75, "4/4",
     BLUES_A_MOL, STRUM),

    # Rifovi
    ("Riff na zici E", RIFF, METAL, "E mol", 2, 100, "4/4", "E5 G5 A5",
     ["6-0 6-0 6-3 6-0 6-5 6-0 6-3 6-2", "6-0 6-0 6-3 6-0 6-5 6-3 6-2 6-0"]),
    ("Riff u E molu", RIFF, POP, "E mol", 3, 95, "4/4", "Em G Am",
     ["6-0 6-3 5-0 5-2 4-0 5-2 5-0 6-3", "6-0 6-3 5-0 5-2 5-0 6-3 6-0 6-0"]),
    ("Riff u A molu", RIFF, POP, "A mol", 3, 95, "4/4", "Am C Dm",
     ["5-0 5-3 4-0 4-2 3-0 4-2 4-0 5-3", "5-0 5-3 4-0 4-2 4-0 5-3 5-0 5-0"]),
    ("Power chord riff E G A", RIFF, METAL, "E mol", 3, 110, "4/4",
     "E5 G5 A5 G5", STRUM),
    ("Power chord riff A C D", RIFF, METAL, "A mol", 4, 110, "4/4",
     "A5 C5 D5 C5", STRUM),
    ("Power chord riff D F G", RIFF, METAL, "D mol", 4, 110, "4/4",
     "D5 F5 G5 F5", STRUM),
    ("Bugi riff u A", RIFF, BLUES, "A dur", 3, 100, "4/4", "A7 D7 E7",
     ["5-0+4-2 5-0+4-2 5-0+4-4 5-0+4-4 5-0+4-2 5-0+4-2 5-0+4-4 5-0+4-4"] * 2),
    ("Bugi riff u E", RIFF, BLUES, "E dur", 3, 100, "4/4", "E7 A7 B7",
     ["6-0+5-2 6-0+5-2 6-0+5-4 6-0+5-4 6-0+5-2 6-0+5-2 6-0+5-4 6-0+5-4"] * 2),
    ("Hodajuci bas u C duru", RIFF, DZEZ, "C dur", 4, 100, "4/4", "Cmaj7 Am7 G7",
     ["5-3 4-2 3-0 3-2", "3-0 4-3 4-2 4-0"]),
    ("Bas linija u G duru", RIFF, FOLK, "G dur", 2, 90, "4/4", "G C D",
     ["6-3 5-0 5-2 5-3 4-0 5-3 5-2 5-0", "6-3 5-2 4-0 5-2 6-3 5-2 5-0 6-3"]),

    # Sola
    ("Solo u A molu", SOLO, POP, "A mol", 6, 80, "4/4", "Am Dm Em",
     ["1-5 2-8 2-5 3-7 3-5 3-7 2-5 2-8", "1-8 1-5 2-8 2-5 3-7 3-5 4-7 4-7"]),
    ("Solo u E molu", SOLO, METAL, "E mol", 5, 90, "4/4", "Em Am D",
     ["1-0 2-3 2-0 3-2 3-0 3-2 2-0 2-3", "1-3 1-0 2-3 2-0 3-2 3-0 4-2 4-2"]),
    ("Blues solo u A", SOLO, BLUES, "A mol", 6, 80, "4/4", "Am Dm Em",
     ["1-5 2-8 2-5 3-8 3-7 3-5 4-7 4-7", "2-5 3-8 3-7 3-5 4-7 4-5 4-7 4-7"]),
    ("Dzez solo u C duru", SOLO, DZEZ, "C dur", 5, 90, "4/4", "Cmaj7 Dm7 G7",
     ["5-3 4-2 3-0 2-0 2-1 2-0 3-0 4-2", "4-0 4-3 3-2 2-1 2-0 3-0 4-3 4-2"]),
    ("Melodija u G duru", SOLO, FOLK, "G dur", 4, 85, "4/4", "G C D",
     ["3-0 2-0 2-3 1-0 1-2 1-0 2-3 2-0", "2-1 2-0 3-2 3-0 4-4 3-2 3-0 3-0"]),
]

NASLOVI = [red[0] for red in TABULATURE]


def procitaj_tonove(takt):
    """'5-0+4-2 6-3' -> [{5: 0, 4: 2}, {6: 3}]"""
    return [
        {int(zica): int(prag) for zica, prag in
         (ton.split("-") for ton in dogadaj.split("+"))}
        for dogadaj in takt.split()
    ]
