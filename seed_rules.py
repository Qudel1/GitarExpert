"""
Pocetni podaci baze znanja: pravila R1-R69 i saveti za dijagnostiku (M4).

Pravila R1-R14 su iz tabele 3 dokumentacije, a ostala su dopisana po istom
obrascu. Zapis uslova i zakljucaka je JSON format iz poglavlja 7.3.

Akcije u zakljucku pravila:
    limit          - gornja granica (tezina, raspon, novih_nedeljno)
    exclude_chords - izbacuje akorde koji odgovaraju filteru
    penalize       - dodaje na tezinu akorda koji odgovaraju filteru
    prefer         - daje prednost akordima, tipovima, oblicima ili sablonima
    chord_type     - pretvara akorde u drugi tip
    color          - dodaje boju akordima (npr. dominantni pre razresenja)
    weight         - menja uticaj nekog dela ocene
    set            - upisuje novu cinjenicu
    advice         - savet iz tabele advice
"""

from common import DA
from questions_m4 import BARRE, BOL, PRELAZI, RITAM, STIM, ZICE, ZUJANJE

POP, FOLK, BLUES, DZEZ, METAL, KLASICNA = (
    "Pop / rok", "Folk / country", "Blues", "Dzez", "Metal / punk",
    "Klasicna / fingerstyle",
)
OTVORENI_SA_DISTORZIJOM = "Otvoreni akordi sa distorzijom"


def ako(cinjenica, op, vrednost):
    return {"fact": cinjenica, "op": op, "value": vrednost}


def sablon(polje, vrednost):
    return {"action": "prefer", "template": {polje: vrednost}}


def oblik(naziv):
    """Prednost akordima odredenog oblika: power, open, barre ili seventh."""
    return {"action": "prefer", "form": naziv}


def savet(broj):
    return {"action": "advice", "id": broj}


def postavi(cinjenica, vrednost):
    return {"action": "set", "fact": cinjenica, "value": vrednost}


# (naziv, uslovi, zakljucak, cf, prioritet, objasnjenje); R1 je prvo pravilo.
PRAVILA = [
    # R1-R12: iz tabele 3 (modul M1)
    ("Pocetnik: laki akordi",
     [ako("nivo", "==", 1)],
     [{"action": "limit", "what": "tezina", "max": 2}],
     1.0, 100, "pocetnik ste, pa je najveca tezina akorda 2"),
    ("Pocetnik bez barre hvata",
     [ako("nivo", "==", 1), ako("barre", "==", "ne")],
     [{"action": "exclude_chords", "filter": {"barre": True}}],
     1.0, 100, "pocetnici bez barre hvata dobijaju samo prstorede bez barre"),
    ("Folk: otvoreni akordi",
     [ako("zanr", "==", FOLK)],
     [{"action": "prefer", "chords": ["G", "C", "D", "Em", "Am"]}],
     0.8, 50, "folk i country se sviraju otvorenim akordima"),
    ("Metal i punk: power chord",
     [ako("zanr", "==", METAL), ako("zvuk", "!=", OTVORENI_SA_DISTORZIJOM)],
     [{"action": "chord_type", "types": {"": "5", "m": "5"}},
      {"action": "prefer", "types": ["5"]}],
     0.9, 50, "metal i punk se oslanjaju na power chord"),
    ("Blues: dominantni septakordi",
     [ako("zanr", "==", BLUES)],
     [{"action": "prefer", "types": ["7", "m"]}, sablon("zanr", BLUES)],
     0.9, 50, "blues koristi svoje forme i dominantne septakorde"),
    ("Dzez: septakordi i ii-V-I",
     [ako("zanr", "==", DZEZ)],
     [{"action": "prefer", "types": ["maj7", "m7", "7", "m7b5"]},
      sablon("zanr", DZEZ)],
     0.85, 50, "dzez koristi maj7, m7 i 7 u kretanju ii-V-I"),
    ("Tuzno raspolozenje",
     [ako("raspolozenje", "contains", "Tuzno")],
     [{"action": "prefer", "types": ["m"]}, sablon("raspolozenje", "Tuzno")],
     0.7, 50, "tuzno raspolozenje trazi molske akorde i kretanje vi-IV-I-V"),
    ("Vedro raspolozenje",
     [ako("raspolozenje", "contains", "Vedro")],
     [{"action": "prefer", "types": [""]}, sablon("raspolozenje", "Vedro")],
     0.7, 50, "vedro raspolozenje trazi durske akorde i kretanje I-IV-V"),
    ("Napeto raspolozenje",
     [ako("raspolozenje", "contains", "Napeto")],
     [{"action": "color", "name": "Dominantni septakord"},
      sablon("raspolozenje", "Napeto")],
     0.6, 50, "napetost daje dominantni septakord pre razresenja"),
    ("Mala saka",
     [ako("saka", "==", "mala")],
     [{"action": "limit", "what": "raspon", "max": 3}],
     0.8, 90, "saka je mala, pa raspon ne prelazi 3 praga"),
    ("Klasicna gitara",
     [ako("gitara", "==", "Klasicna")],
     [{"action": "penalize", "filter": {"types": ["5"]}, "amount": 1},
      {"action": "penalize", "filter": {"barre": True}, "amount": 1}],
     0.6, 60, "klasicna gitara ima siri vrat, pa su barre i power chord tezi"),
    ("Tonalitet prema glasu",
     [ako("glas", "in", ["nizak", "srednji", "visok", "ne peva"])],
     [{"action": "set", "fact": "tonaliteti", "by": "glas", "values": {
         "nizak": ["C dur", "D dur", "E dur", "A dur",
                   "C mol", "D mol", "E mol", "A mol"],
         "srednji": ["G dur", "A mol"],
         "visok": ["G dur", "A dur", "B dur", "D dur",
                   "G mol", "A mol", "B mol", "D mol"],
         "ne peva": ["C dur", "G dur", "A mol", "E mol"],
     }}],
     0.5, 80, "tonalitet se bira prema opsegu glasa"),
    # R13-R14: iz tabele 3 (modul M4)
    ("Prst je daleko od praga",
     [ako("problem", "==", ZUJANJE), ako("broj_zica", "==", "Jedna zica"),
      ako("uz_prag", "==", "Ne")],
     [savet(1)], 0.85, 50, "zuji jedna zica, a prst nije uz prag"),
    ("Predugo vezbanje u komadu",
     [ako("problem", "==", BOL), ako("minuta_u_komadu", ">", 30)],
     [savet(2)], 0.8, 50, "vezbate duze od 30 minuta bez pauze"),

    # R15-R28: dopuna za M1
    ("Srednji nivo",
     [ako("nivo", "==", 2)],
     [{"action": "limit", "what": "tezina", "max": 4}],
     1.0, 100, "na srednjem nivou najteza ocena 5 se izostavlja"),
    ("Bez barre hvata",
     [ako("barre", "==", "ne")],
     [{"action": "exclude_chords", "filter": {"barre": True}}],
     1.0, 95, "ne svirate barre, pa su takvi hvatovi iskljuceni"),
    ("Barre delimicno",
     [ako("barre", "==", "delimicno")],
     [{"action": "penalize", "filter": {"barre": True}, "amount": 1}],
     1.0, 70, "barre svirate delimicno, pa takvi akordi vaze kao tezi"),
    ("Celicne zice kod pocetnika",
     [ako("nivo", "==", 1), ako("zice", "==", "Celicne")],
     [{"action": "penalize", "filter": {"min_raspon": 2}, "amount": 0.5}],
     0.6, 60, "celicne zice pocetniku otezavaju siroke hvatove"),
    ("Brz tempo",
     [ako("tempo", ">", 120)],
     [{"action": "weight", "what": "prelaz", "factor": 1.5}],
     0.7, 60, "iznad 120 bpm laki prelazi su vazniji"),
    ("Nostalgicno raspolozenje",
     [ako("raspolozenje", "contains", "Nostalgicno")],
     [sablon("raspolozenje", "Nostalgicno")],
     0.6, 50, "progresija je oznacena kao nostalgicna"),
    ("Energicno raspolozenje",
     [ako("raspolozenje", "contains", "Energicno")],
     [sablon("raspolozenje", "Energicno")],
     0.6, 50, "progresija je oznacena kao energicna"),
    ("Mirna pesma",
     [ako("energija", "==", "nisko")],
     [postavi("ritam", "Prebiranje")],
     0.7, 50, "mirne pesme se prebiraju"),
    ("Pesma puna energije",
     [ako("energija", "==", "visoko")],
     [postavi("ritam", "4/4 strum"), sablon("raspolozenje", "Energicno")],
     0.7, 50, "energicne pesme se sviraju strumom"),
    ("Pop i rok sabloni",
     [ako("zanr", "==", POP)], [sablon("zanr", POP)],
     0.8, 50, "progresija je uobicajena u popu i roku"),
    ("Folk sabloni",
     [ako("zanr", "==", FOLK)], [sablon("zanr", FOLK)],
     0.5, 50, "progresija je uobicajena u folku"),
    ("Klasicna i fingerstyle",
     [ako("zanr", "==", KLASICNA)],
     [sablon("zanr", KLASICNA), postavi("ritam", "Prebiranje")],
     0.8, 55, "fingerstyle se svira prebiranjem"),
    ("Dzez: jednostavna harmonija",
     [ako("zanr", "==", DZEZ), ako("slozenost", "==", "nisko")],
     [{"action": "chord_type",
       "types": {"maj7": "", "m7": "m", "m7b5": "dim"}}],
     0.8, 60, "za jednostavnu harmoniju ostaju samo dominantni septakordi"),
    ("Dzez: slozena harmonija",
     [ako("zanr", "==", DZEZ), ako("slozenost", "==", "visoko")],
     [{"action": "chord_type",
       "types": {"7": "9", "maj7": "maj9", "m7": "m9"}}],
     0.7, 60, "za slozenu harmoniju septakordi se prosiruju nonom"),

    # R29-R56: dopuna za M4
    ("Prst je uz prag, a zica zuji",
     [ako("problem", "==", ZUJANJE), ako("uz_prag", "==", "Da")],
     [savet(3)], 0.6, 50, "prst je na dobrom mestu, pa ostaje jacina i ugao"),
    ("Slab mali prst",
     [ako("problem", "==", ZUJANJE), ako("prst", "==", "Mali")],
     [savet(4)], 0.7, 50, "zicu pritiskate malim prstom"),
    ("Prst dodiruje susednu zicu",
     [ako("problem", "==", ZUJANJE), ako("broj_zica", "==", "Vise zica")],
     [savet(5)], 0.75, 50, "problem je na vise zica istovremeno"),
    ("Zujanje na svim akordima",
     [ako("problem", "==", ZUJANJE), ako("akordi", "==", "Na svim akordima")],
     [savet(6)], 0.6, 50, "problem se javlja na svim akordima"),
    ("Zujanje na nekim akordima",
     [ako("problem", "==", ZUJANJE), ako("akordi", "==", "Samo na odredenim")],
     [savet(7)], 0.7, 50, "problem se javlja samo na nekim akordima"),
    ("Stare zice",
     [ako("problem", "in", [ZUJANJE, STIM]),
      ako("starost_zica", "in", ["Pre vise od 6 meseci", "Nikada ili ne znam"])],
     [savet(8), savet(9)], 0.8, 50, "zice nisu menjane duze od 6 meseci"),
    ("Bol u mirovanju",
     [ako("problem", "==", BOL), ako("bol_u_mirovanju", "==", "Da")],
     [postavi("ozbiljan_bol", "Da")], 0.95, 80, "boli i kada ne svirate"),
    ("Bol u zglobu ili podlaktici",
     [ako("problem", "==", BOL), ako("mesto_bola", "any", ["Zglob", "Podlaktica"])],
     [postavi("ozbiljan_bol", "Da")], 0.9, 80, "bol je u zglobu ili podlaktici"),
    ("Bol traje duze od 3 dana",
     [ako("problem", "==", BOL), ako("dana_bola", ">", 3)],
     [postavi("ozbiljan_bol", "Da")], 0.85, 80, "bol traje duze od 3 dana"),
    ("Ozbiljan bol",
     [ako("ozbiljan_bol", "==", "Da")],
     [savet(10), savet(11)], 1.0, 90, "znaci bola su ozbiljni"),
    ("Savijen zglob",
     [ako("problem", "==", BOL), ako("mesto_bola", "contains", "Zglob")],
     [savet(12)], 0.6, 40, "boli zglob"),
    ("Napeto rame",
     [ako("problem", "==", BOL), ako("mesto_bola", "contains", "Rame")],
     [savet(13)], 0.6, 40, "boli rame"),
    ("Privikavanje vrhova prstiju",
     [ako("problem", "==", BOL), ako("mesto_bola", "==", ["Vrhovi prstiju"]),
      ako("bol_u_mirovanju", "==", "Ne"), ako("dana_bola", "<=", 3)],
     [savet(14)], 0.85, 50, "bole samo vrhovi prstiju i to kratko"),
    ("Zajednicki prst postoji",
     [ako("problem", "==", PRELAZI), ako("sidro", "==", "Da")],
     [savet(15)], 0.8, 50, "akordi imaju zajednicki prst"),
    ("Nema zajednickog prsta",
     [ako("problem", "==", PRELAZI), ako("sidro", "==", "Ne")],
     [savet(16)], 0.75, 50, "akordi nemaju zajednicki prst"),
    ("Spora promena akorda",
     [ako("problem", "==", PRELAZI), ako("brzina", "in", ["nisko", "srednje"])],
     [savet(17)], 0.8, 50, "akorde jos ne menjate brzo"),
    ("Retko vezbanje",
     [ako("problem", "in", [PRELAZI, RITAM]), ako("dana_vezbanja", "<", 4)],
     [savet(18)], 0.7, 50, "vezbate manje od 4 dana nedeljno"),
    ("Barre: neki tonovi ne zvuce",
     [ako("problem", "==", BARRE), ako("barre_zvuk", "==", "Neki ne zvuce")],
     [savet(19)], 0.8, 50, "ne zvuce samo neke zice"),
    ("Barre: nijedan ton ne zvuci cisto",
     [ako("problem", "==", BARRE),
      ako("barre_zvuk", "==", "Nijedan ne zvuci cisto")],
     [savet(20)], 0.8, 50, "ceo hvat ne zvuci cisto"),
    ("Barre blizu glave vrata",
     [ako("problem", "==", BARRE), ako("barre_prag", "<=", 3)],
     [savet(21)], 0.75, 45, "barre je na prva tri praga, gde je najtezi"),
    ("Barre: najvise zice ne zvuce",
     [ako("problem", "==", BARRE), ako("barre_zice", "any", ZICE[4:])],
     [savet(22)], 0.6, 45, "ne zvuce zice 1 ili 2"),
    ("Fals svuda",
     [ako("problem", "==", STIM), ako("stim_sve_zice", "==", "Da"),
      ako("stim_pragovi", "==", "Svuda")],
     [savet(23)], 0.8, 50, "gitara je fals na svim zicama i pragovima"),
    ("Fals na visokim pragovima",
     [ako("problem", "==", STIM), ako("stim_pragovi", "==", "Visoki pragovi")],
     [savet(24)], 0.8, 50, "greska na visokim pragovima znaci losu intonaciju"),
    ("Fals na niskim pragovima",
     [ako("problem", "==", STIM), ako("stim_pragovi", "==", "Niski pragovi")],
     [savet(25)], 0.7, 50, "na niskim pragovima ton najcesce kvari prejak pritisak"),
    ("Fals samo neke zice",
     [ako("problem", "==", STIM), ako("stim_sve_zice", "==", "Ne")],
     [savet(26)], 0.7, 50, "problem nije na svim zicama"),
    ("Bez metronoma",
     [ako("problem", "==", RITAM), ako("metronom", "==", "Ne")],
     [savet(27)], 0.85, 50, "ne svirate uz metronom"),
    ("Tempo na kome nastaju greske",
     [ako("problem", "==", RITAM)],
     [savet(28)], 0.85, 45, "poznat je tempo na kome gresite"),
    ("Problem mnogo ometa",
     [ako("ometanje", ">=", 8)],
     [savet(29)], 0.8, 30, "ocenili ste da vas problem mnogo ometa"),

    # R57-R60: plan ucenja (M5)
    ("Lagan plan",
     [ako("intenzitet", "==", "nisko")], [postavi("novih_nedeljno", 1)],
     1.0, 60, "za lagan plan uci se jedan nov akord nedeljno"),
    ("Umeren plan",
     [ako("intenzitet", "==", "srednje")], [postavi("novih_nedeljno", 2)],
     1.0, 60, "za umeren plan uce se dva nova akorda nedeljno"),
    ("Intenzivan plan",
     [ako("intenzitet", "==", "visoko")], [postavi("novih_nedeljno", 3)],
     1.0, 60, "za intenzivan plan uce se tri nova akorda nedeljno"),
    ("Malo vremena dnevno",
     [ako("minuta_dnevno", "<", 15)],
     [{"action": "limit", "what": "novih_nedeljno", "max": 1}],
     1.0, 100, "uz manje od 15 minuta dnevno staje jedan nov akord nedeljno"),

    # R61: dopuna za M1, vazi i za otvorene akorde sa distorzijom (P3d)
    ("Metal i punk sabloni",
     [ako("zanr", "==", METAL)], [sablon("zanr", METAL)],
     0.6, 50, "progresija je uobicajena u metalu i punku"),

    # R62-R69: osobine izvodaca iz P3a (M1). CF osobine je CF premise, pa jaca
    # osobina jace podize preporuku. Ostali uslovi cuvaju ogranicenja korisnika.
    ("Uzor: power akordi",
     [ako("power_akordi", "==", DA), ako("gitara", "!=", "Klasicna")],
     [oblik("power")], 0.9, 40, "uzor koristi power akorde"),
    ("Uzor: otvoreni akordi",
     [ako("otvoreni_akordi", "==", DA)],
     [oblik("open")], 0.8, 40, "uzor koristi otvorene akorde"),
    ("Uzor: barre akordi",
     [ako("barre_akordi", "==", DA), ako("nivo", ">=", 2), ako("barre", "==", "da"),
      ako("gitara", "!=", "Klasicna")],
     [oblik("barre")], 0.7, 40, "uzor koristi barre akorde, a vi ih svirate"),
    ("Uzor: septakordi",
     [ako("septakordi", "==", DA)],
     [oblik("seventh")], 0.8, 40, "uzor koristi septakorde"),
    ("Uzor: distorzija",
     [ako("distorzija", "==", DA), ako("gitara", "==", "Elektricna")],
     [{"action": "prefer", "types": ["5"]}],
     0.6, 40, "uz distorziju najcistije zvuce power akordi"),
    ("Uzor: prebiranje",
     [ako("prebiranje", "==", DA)],
     [oblik("open"), postavi("ritam", "Prebiranje")],
     0.5, 40, "uzor prebira, a pri tome lepo zvone otvorene zice"),
    ("Uzor: brz tempo",
     [ako("brz_tempo", "==", DA), ako("tempo", "<=", 120)],
     [{"action": "weight", "what": "prelaz", "factor": 1.5}],
     0.7, 40, "uzor svira brzo, pa su laki prelazi vazniji"),
    ("Uzor: spor tempo",
     [ako("spor_tempo", "==", DA), ako("tempo", "<=", 120)],
     [{"action": "weight", "what": "prelaz", "factor": 0.75}],
     0.7, 40, "uzor svira sporo, pa ima vremena i za teze prelaze"),
]

# Savet kada nijedno pravilo nije dovoljno sigurno.
OPSTI_SAVET = 30

# (simptom, savet, vezba); redni broj je id u tabeli advice.
SAVETI = [
    ("Zuji jedna zica, prst je daleko od praga",
     "Pritisnite zicu neposredno uz prag, sa strane blize glavi vrata.",
     "Pritisnite samo tu zicu i trzajte je dok pomerate prst ka pragu. "
     "Zapamtite mesto na kome je ton cist uz najmanji pritisak."),
    ("Bol posle dugog vezbanja u komadu",
     "Podelite vezbanje na krace delove sa pauzama.",
     "Vezbajte 10 do 15 minuta, pa napravite pauzu od 5 minuta u kojoj "
     "opustite i protresete sake."),
    ("Zuji zica iako je prst uz prag",
     "Pritisnite vrhom prsta i malo jace, sa poslednjim zglobom savijenim.",
     "Pustajte pritisak dok ton ne zazuji, pa ga vratite tek toliko da opet "
     "bude cist. Ponovite 10 puta."),
    ("Mali prst ne pritiska dovoljno",
     "Mali prst je najslabiji, pa mu treba posebna vezba snage i samostalnosti.",
     "Na jednoj zici svirajte pragove 5-6-7-8 prstima 1-2-3-4, polako, a "
     "prethodne prste ostavite na zici."),
    ("Zvuk je prigusen na vise zica",
     "Prst verovatno dodiruje susednu zicu. Podignite zglobove prstiju da "
     "padaju uspravno na zice.",
     "Postavite akord i trzajte zicu po zicu. Kada neka ne zvuci, pomerite "
     "samo prst koji je dodiruje."),
    ("Zujanje na svim akordima",
     "Kada zuji svuda, uzrok moze da bude gitara: visina zica, vrat ili "
     "pragovi. Odnesite je na pregled kod majstora.",
     "Odsvirajte svaku praznu zicu, pa svaki prag do dvanaestog, i zapisite "
     "gde zuji. To pomaze majstoru."),
    ("Zujanje samo na nekim akordima",
     "Problem je u hvatu, a ne u gitari. Proverite prst po prst bas u tim "
     "akordima.",
     "Postavite akord, odsvirajte ga ton po ton, ispravite prst koji zuji, "
     "sklonite ruku i ponovite 10 puta."),
    ("Stare zice",
     "Zamenite zice. Stare zice zuje, zvuce tupo i tesko drze stim.",
     "Posle zamene nekoliko puta blago istegnite svaku zicu i ponovo je "
     "nastimujte."),
    ("Odrzavanje zica",
     "Posle sviranja obrisite zice suvom krpom, da duze traju.",
     "Zapisite datum zamene zica, da biste znali kada je vreme za sledecu."),
    ("Ozbiljan bol",
     "Prekinite vezbanje i konsultujte lekara ili fizioterapeuta.",
     "Bez vezbi dok strucna osoba ne kaze da smete da nastavite."),
    ("Povratak posle bola",
     "Kada vam odobre sviranje, vratite se postepeno, a ne odmah na staro "
     "trajanje.",
     "Pocnite sa po 5 minuta dnevno i lakim akordima, pa dodajte po nekoliko "
     "minuta ako nema bola."),
    ("Bol u zglobu",
     "Drzite zglob leve sake sto ravnije, a palac iza sredine vrata.",
     "Pred ogledalom proverite ugao zgloba u svakom akordu koji svirate."),
    ("Bol u ramenu",
     "Sedite uspravno i spustite ramena. Podesite kais ili naslon za nogu, "
     "tako da gitaru ne drzite rukama.",
     "Na svakih 10 minuta podignite ramena, zadrzite 5 sekundi i opustite ih."),
    ("Bole samo vrhovi prstiju",
     "To je uobicajeno privikavanje koze na zice. Vreme vezbanja povecavajte "
     "postepeno.",
     "Vezbajte cesce, a krace: po 10 minuta dva puta dnevno."),
    ("Prelaz sa zajednickim prstom",
     "Prst koji je zajednicki ostavite na zici. On je sidro oko kog se "
     "pomeraju ostali.",
     "Menjajte ta dva akorda bez trzanja, pazeci da se sidro ne podigne. "
     "Zatim dodajte po jedan trzaj na svaki akord."),
    ("Prelaz bez zajednickog prsta",
     "Pomerajte sve prste istovremeno i oblikujte sledeci akord jos u vazduhu.",
     "Postavite akord, podignite prste za centimetar, pa ih spustite zajedno. "
     "Kada to ide sigurno, spustajte ih u drugi akord."),
    ("Spora promena akorda",
     "Vezbajte uz metronom i ubrzavajte tek kada je prelaz cist.",
     "Pocnite na 60 bpm sa promenom na svaka 4 udarca. Kada 4 puta zaredom "
     "ne pogresite, dodajte 5 bpm."),
    ("Retko vezbanje",
     "Kratko i cesto vezbanje daje bolji rezultat od retkog i dugog.",
     "Odredite 10 minuta u isto vreme, bar 5 dana nedeljno."),
    ("Barre: neke zice ne zvuce",
     "Okrenite kaziprst blago na ivicu, ka palcu, i drzite ga uz sam prag.",
     "Postavite samo kaziprst preko svih zica i trzajte ih jednu po jednu. "
     "Pomerajte prst dok sve ne zazvuce."),
    ("Barre: ceo hvat ne zvuci",
     "Palac drzite na sredini zadnje strane vrata, a snagu uzmite iz tezine "
     "ruke, a ne iz stiska.",
     "Vezbajte polubarre: kaziprst preko zica 1 i 2, zatim preko 3, pa tek "
     "onda preko svih 6."),
    ("Barre na prvim pragovima",
     "Barre je najtezi blizu glave vrata. Ucite ga na sredini vrata, pa ga "
     "spustajte.",
     "Svirajte isti oblik na 5. pragu. Kada zazvuci cisto, pomerajte ga za po "
     "jedan prag nadole."),
    ("Barre: zice 1 i 2 ne zvuce",
     "Donji deo kaziprsta ne pritiska dovoljno. Priblizite lakat telu, da se "
     "prst blago zarotira.",
     "Pritisnite kaziprstom samo zice 1 i 2 i trzajte ih dok obe ne zazvuce."),
    ("Gitara je fals svuda",
     "Prvo nastimujte gitaru stimerom. Ako se brzo rastimuje, proverite "
     "masinice i zamenite zice.",
     "Stimujte svaku zicu od nizeg tona ka visem, pa proverite jos jednom od "
     "pocetka."),
    ("Fals na visokim pragovima",
     "To je znak lose intonacije. Majstor treba da podesi duzinu zica na "
     "kobilici.",
     "Uporedite stimerom ton prazne zice i ton na 12. pragu. Treba da bude "
     "isti ton za oktavu visi."),
    ("Fals na niskim pragovima",
     "Prejak pritisak zateze zicu i podize ton. Pritiskajte lakse, tik uz prag.",
     "Uz ukljucen stimer smanjujte pritisak dok ton ne bude tacan i cist."),
    ("Fals samo neke zice",
     "Zamenite te zice i proverite njihove masinice.",
     "Nastimujte zicu, odsvirajte je jako 10 puta i opet proverite stimerom. "
     "Ako je pala, problem je u zici ili masinici."),
    ("Sviranje bez metronoma",
     "Uvedite metronom u svako vezbanje.",
     "Tapkajte nogom uz metronom na 60 bpm, zatim dodajte po jedan trzaj na "
     "svaki udarac."),
    ("Greske na odredenom tempu",
     "Vezbajte sporije od tempa na kome nastaju greske, pa postepeno "
     "ubrzavajte.",
     "Pocnite na nizem tempu. Posle 4 cista ponavljanja dodajte 5 bpm."),
    ("Problem mnogo ometa sviranje",
     "Potrazite nastavnika gitare. Nekoliko casova brzo otkriva gresku koju "
     "je tesko videti sam.",
     "Snimite telefonom levu ruku dok svirate i ponesite snimak na cas."),
    ("Uzrok nije jasan",
     "Iz odgovora se ne vidi siguran uzrok. Pokazite problem nastavniku ili "
     "iskusnijem gitaristi.",
     "Svirajte veoma polako i zapisite tacno kada se problem javlja."),
]
