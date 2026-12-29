"""
Pojmovi za recnik (tabela glossary).

Svaki red je (pojam, objasnjenje, oblici). Oblici su reci po kojima se pojam
prepoznaje u tekstu pitanja: 'zic|a e u i om ama' znaci zica, zice, zicu, zici,
zicom i zicama, a crtica je oblik bez nastavka. Vise grupa se odvaja zarezom.
"""

IMENICA_M = "- a u e i om ima"         # akord, akorda, akordu ...
IMENICA_Z = "a e u i om ama"           # zica, zice, zicu ...
MNOZINA_OV = "i a e ima"               # pragovi, pragova ...

POJMOVI = [
    ("akord", "Najmanje tri razlicita tona koja zvuce zajedno.",
     f"akord|{IMENICA_M}"),
    ("barre", "Hvat kod koga jedan prst, obicno kaziprst, pritiska vise zica na "
              "istom pragu.", "barre|- a"),
    ("bas", "Najdublji ton akorda, ili najdublja deonica u pesmi.",
     "bas|- a u om"),
    ("bemol", "Znak b koji snizava ton za jedan poluton, npr. Bb.",
     f"bemol|{IMENICA_M}"),
    ("bend", "Povlacenje pritisnute zice u stranu, da bi ton postao visi.",
     "bend|- a u om"),
    ("blues", "Zanr cija forma najcesce ima 12 taktova i akorde na prvom, "
              "cetvrtom i petom stepenu lestvice.", "blues|- a u om"),
    ("distorzija", "Namerno izoblicen zvuk elektricne gitare, cest u roku i "
                   "metalu.", f"distorzij|{IMENICA_Z}"),
    ("Drop D", "Stim kod koga je zica 6 spustena sa tona E na D.", "drop d|-"),
    ("dur", "Lestvica ili akord vedrijeg karaktera, sa velikom tercom.",
     "dur|- a u om"),
    ("glasovni opseg", "Raspon od najnizeg do najviseg tona koji mozete da "
                       "otpevate.", "glasovni opseg|-, glasovnog opsega|-"),
    ("harmonija", "Nacin na koji se akordi grade i smenjuju u pesmi.",
     f"harmonij|{IMENICA_Z}"),
    ("interval", "Razmak izmedu dva tona, meri se polutonovima.",
     f"interval|{IMENICA_M}"),
    ("inverzija", "Akord u kome najdublji ton nije osnovni, npr. C/E.",
     f"inverzij|{IMENICA_Z}"),
    ("kapo", "Stezaljka koja pritiska sve zice na izabranom pragu, pa gitara "
             "zvuci vise.", "kapo|- a u om"),
    ("krst", "Znak # koji povisava ton za jedan poluton, npr. F#. Zove se i "
             "povisilica.", f"krst|- a u om, krstov|{MNOZINA_OV}"),
    ("kvinta", "Peti ton od osnovnog, sedam polutonova iznad njega, npr. G iznad "
               "C.", f"kvint|{IMENICA_Z}"),
    ("lestvica", "Niz tonova poredanih po visini, od osnovnog tona do oktave.",
     f"lestvic|{IMENICA_Z}"),
    ("metronom", "Sprava ili aplikacija koja ravnomerno otkucava tempo.",
     f"metronom|{IMENICA_M}"),
    ("mol", "Lestvica ili akord tuznijeg karaktera, sa malom tercom.",
     "mol|- a u om"),
    ("nota", "Znak kojim se zapisuju visina i trajanje tona.",
     f"not|{IMENICA_Z}"),
    ("oktava", "Razmak od 12 polutonova: isti ton, samo visi ili nizi.",
     f"oktav|{IMENICA_Z}"),
    ("osnovni ton", "Ton po kome akord ili lestvica dobija ime, npr. C u akordu "
                    "Cm.", "osnovni ton|-, osnovnog tona|-, osnovnom tonu|-"),
    ("pickup", "Magnet ispod zica elektricne gitare koji njihovo treperenje "
               "pretvara u elektricni signal.", "pickup|- a u om ovi ove ova"),
    ("poluton", "Najmanji razmak izmedu dva tona, na gitari jedan prag.",
     f"poluton|- a u om, polutonov|{MNOZINA_OV}"),
    ("power chord", "Osnovni ton i kvinta bez terce, pa nije ni dur ni mol. Cest "
                    "je u roku i metalu.", "power chord|- a u i e om ovi"),
    ("prag", "Metalna precka na vratu gitare. Na visem pragu zica daje visi ton.",
     f"prag|- a u om, pragov|{MNOZINA_OV}"),
    ("prebiranje", "Sviranje zica jedne po jedne, umesto svih zajedno.",
     "prebiranj|e a u em"),
    ("progresija", "Niz akorda koji se smenjuju odredenim redom, npr. C - G - Am "
                   "- F.", f"progresij|{IMENICA_Z}"),
    ("prstored", "Raspored prstiju po zicama i pragovima za jedan akord. Zove se "
                 "i hvat.",
     f"prstored|{IMENICA_M}, hvat|- a u om, hvatov|{MNOZINA_OV}"),
    ("riff", "Kratka fraza koja se ponavlja i po kojoj se pesma prepoznaje.",
     "riff|- a u om ovi ove ova"),
    ("ritam", "Raspored dugih i kratkih, naglasenih i nenaglasenih udaraca u "
              "vremenu.", "ritam|-, ritm|a u om ovi ova ove, ritmick|i a e u"),
    ("septakord", "Akord od cetiri tona: trozvuk kome je dodata septima, npr. G7 "
                  "ili Am7.", f"septakord|{IMENICA_M}"),
    ("septima", "Sedmi ton od osnovnog. Mala septima je 10, a velika 11 "
                "polutonova iznad njega.", f"septim|{IMENICA_Z}"),
    ("sidro", "Prst koji pri promeni akorda ostaje na istoj zici i pragu.",
     "sidr|o a u om"),
    ("stimovanje", "Podesavanje visine zica. Standardni stim, od zice 6 do zice "
                   "1, je E A D G B E.",
     "stimovanj|e a u em, stim|- a u om ovi ove ova"),
    ("strum", "Prelazak rukom preko vise zica u jednom potezu, nanize ili "
              "navise.", "strum|- a u om"),
    ("sus akord", "Akord u kome je terca zamenjena drugim (sus2) ili cetvrtim "
                  "tonom (sus4).",
     f"sus akord|{IMENICA_M}, sus2|-, sus4|-"),
    ("tabulatura", "Zapis za gitaru: linije su zice, a brojevi pragovi.",
     f"tabulatur|{IMENICA_Z}"),
    ("takt", "Deo pesme sa stalnim brojem udaraca, npr. cetiri u taktu 4/4.",
     f"takt|- a u om, taktov|{MNOZINA_OV}"),
    ("tempo", "Brzina pesme, meri se brojem udaraca u minuti (bpm).",
     "temp|o a u om"),
    ("terca", "Treci ton od osnovnog. Velika terca (4 polutona) daje dur, a mala "
              "(3 polutona) mol.", f"terc|{IMENICA_Z}"),
    ("ton", "Zvuk odredene visine, npr. A ili C#.",
     f"ton|- a u om, tonov|{MNOZINA_OV}"),
    ("tonalitet", "Osnovni ton i lestvica na kojima je pesma zasnovana, npr. G "
                  "dur.", f"tonalitet|{IMENICA_M}"),
    ("transpozicija", "Prebacivanje pesme u drugi tonalitet: svi tonovi se "
                      "pomeraju za isti razmak.",
     f"transpozicij|{IMENICA_Z}, transponova|ti nje nja no, "
     "transponuj|em ete u"),
    ("trozvuk", "Akord od tri tona: osnovni ton, terca i kvinta.",
     "trozvuk|- a u om, trozvu|ci ke cima"),
    ("vrat", "Dugacki deo gitare iznad koga su zategnute zice i na kome su "
             "pragovi.", "vrat|- a u om"),
    ("zica", "Gitara ima sest zica. Zica 1 je najtanja i najvisa, a zica 6 "
             "najdeblja i najdublja.", f"zic|{IMENICA_Z}"),
]


def razvij(oblici):
    """'zic|a e, ton|- a' -> ['zica', 'zice', 'ton', 'tona']"""
    reci = []
    for grupa in oblici.split(", "):
        koren, nastavci = grupa.split("|")
        reci += [koren + nastavak.strip("-") for nastavak in nastavci.split()]
    return reci
