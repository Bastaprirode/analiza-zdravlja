import os
from typing import Dict, List, Any, Optional

PROGRAMI_VEZBI: Dict[str, Dict[str, Any]] = {
    "Diskus hernija (lumbalni / donji deo leđa)": {
        "kljucne_reci": ["diskus", "hernija", "protruzija", "ekstruzija", "l4", "l5", "s1", "krsta", "lumbal"],
        "opis": (
            "Program usmeren na rasterećenje međupršljenskih diskusa, smirivanje zaštitnog spazma mišića "
            "i postepeno jačanje dubokih stabilizatora trupa bez naglog savijanja i rotacija pod opterećenjem."
        ),
        "opsta_napomena": (
            "Vežbe se izvode sporo i kontrolisano. Blago istezanje ili zatezanje mišića je dozvoljeno, "
            "ali oštar bol ili širenje bola niz nogu (periferizacija) je znak da tu vežbu odmah prekinete."
        ),
        "izbegavati": [
            "Naglo savijanje unapred sa zaobljenim leđima (naročito ujutru u prvih sat vremena nakon ustajanja)",
            "Podizanje tereta iz pretklona i nagle rotacije trupa",
            "Trbušnjake sa podizanjem celog trupa i dizanje obe ispružene noge istovremeno"
        ],
        "crvene_zastavice": (
            "Hitno se obratite lekaru ako primetite naglu slabost u stopalu ili nozi (otežano podizanje prstiju ili pete), "
            "utrnulost u preponama/sedalnom delu ili poremećaj kontrole mokrenja i stolice."
        ),
        "vezbe": [
            {
                "naziv": "Položaj 90/90 za rasterećenje lumbalne kičme",
                "faza": "Akutna / smirujuća faza",
                "doziranje": "1–2 puta dnevno po 3–5 minuta mirnog dijafragmalnog disanja",
                "uputstvo": (
                    "Lezite na leđa na prostirku, a potkolenice oslonite na stolicu ili kauč tako da kukovi i kolena "
                    "budu pod uglom od oko 90°. Opustite ramena i dišite polako u donji deo rebara."
                ),
                "ilustracija": "assets/vezbe/90_90_decompression.png"
            },
            {
                "naziv": "Klizanje petom na leđima (Heel Slides)",
                "faza": "Akutna / smirujuća faza",
                "doziranje": "2 serije × 8 sporih ponavljanja po nozi",
                "uputstvo": (
                    "Lezite na leđa sa blago savijenim kolenima. Jednu petu polako klizite po podlozi ka sebi do granice "
                    "prijatnosti bez bola u leđima ili nozi, pa je lagano vratite u početni položaj."
                ),
                "ilustracija": "assets/vezbe/heel_slides.png"
            },
            {
                "naziv": "Stabilizacija trupa – Bird-Dog (četvoronoške)",
                "faza": "Faza stabilizacije",
                "doziranje": "2–3 serije × 6 ponavljanja po strani (zadržaj 4–5 sekundi)",
                "uputstvo": (
                    "Postavite se u četvoronožni položaj sa šakama ispod ramena i kolenima ispod kukova. Zategnite blago stomak, "
                    "zadržite kičmu mirnom i ispružite suprotnu ruku i nogu u visini trupa bez uvijanja donjeg dela leđa."
                ),
                "ilustracija": "assets/vezbe/bird_dog.png"
            }
        ]
    },
    "Stenoza spinalnog kanala (suženje kičmenog kanala)": {
        "kljucne_reci": ["stenoza", "suženje kanala", "spinalni kanal", "neurogena klaudikacija"],
        "opis": (
            "Kod spinalne stenoze tegobe se najčešće javljaju pri dužem stajanju i hodu, a popuštaju pri sedanju "
            "ili blagom naginjanju unapred. Vežbe su fokusirane na blago otvaranje lumbalnog segmenta, pokretljivost kukova i stabilnost."
        ),
        "opsta_napomena": (
            "Izbegavajte dugotrajno naginjanje unazad (hiperekstenziju) ako izaziva trnjenje ili težinu u nogama. "
            "Pravite kratke pauze pri hodu čim se javi zamor u listovima ili butinama."
        ),
        "izbegavati": [
            "Duboka savijanja kičme unazad i dugo stajanje u mestu",
            "Nagle skokove i udarna opterećenja kičmenog stuba"
        ],
        "crvene_zastavice": (
            "Potreban je lekarski pregled ukoliko se skraćuje distanca koju možete da prepešačite bez pauze, "
            "ili ako se pojavi izražena slabost i nestabilnost u nogama."
        ),
        "vezbe": [
            {
                "naziv": "Privlačenje jednog kolena ka grudima na leđima",
                "faza": "Rasterećenje i pokretljivost",
                "doziranje": "2 serije × 6 ponavljanja po nozi (zadržaj 5–10 sekundi)",
                "uputstvo": (
                    "Lezite na leđa sa savijenim kolenima. Obuhvatite jedno koleno rukama i nežno ga privucite ka grudima "
                    "uz lagani izdah, dok donji deo leđa ostaje opušten na podlozi."
                ),
                "ilustracija": "assets/vezbe/knee_to_chest.png"
            },
            {
                "naziv": "Blagi nagib karlice na leđima (Pelvic Tilt)",
                "faza": "Kontrola karlice i trupa",
                "doziranje": "2–3 serije × 10 sporih ponavljanja",
                "uputstvo": (
                    "Lezite na leđa sa savijenim kolenima i stopalima na podu. Uz lagani izdah nežno priljubite donji deo leđa "
                    "uz podlogu blagim zatezanjem donjeg stomaka, zadržite 3 sekunde i opustite."
                ),
                "ilustracija": "assets/vezbe/pelvic_tilt.png"
            },
            {
                "naziv": "Podizanje karlice – Glute Bridge",
                "faza": "Jačanje sedalnih mišića i kukova",
                "doziranje": "2–3 serije × 8–10 ponavljanja",
                "uputstvo": (
                    "Iz ležećeg položaja sa savijenim kolenima stisnite sedalne mišiće i podignite kukove samo do ravne linije "
                    "(bez preteranog uvijanja donjih leđa), zadržite 2 sekunde i polako spustite."
                ),
                "ilustracija": "assets/vezbe/glute_bridge.png"
            }
        ]
    },
    "Išijas (išijalgija / iritacija sedalnog nerva)": {
        "kljucne_reci": ["išijas", "isijas", "išijalgija", "isijalgija", "nerv", "niz nogu", "piriformis"],
        "opis": (
            "Program za smirivanje iritacije duž sedalnog nerva (bol, peckanje ili trnjenje od sedalnog dela niz nogu) "
            "kroz rasterećenje lumbalnog dela, opuštanje dubokih mišića kuka i kontrolisanu aktivaciju."
        ),
        "opsta_napomena": (
            "Ne forsirajte agresivno istezanje zadnje lože sa ispruženom nogom u akutnoj fazi jer snažno istezanje nerva "
            "može pojačati upalu i bol narednog dana."
        ),
        "izbegavati": [
            "Forsirano dodirivanje prstiju na nogama sa ispruženim kolenima",
            "Dugotrajno sedenje na tvrdoj podlozi bez pauze na svakih 30–40 minuta"
        ],
        "crvene_zastavice": (
            "Odmah potražite lekarsku pomoć ako se javi slabost stopala, nagli gubitak snage u nozi ili utrnulost u preponama."
        ),
        "vezbe": [
            {
                "naziv": "Položaj 90/90 sa osloncem potkolenica",
                "faza": "Smirivanje bola",
                "doziranje": "2 puta dnevno po 4–5 minuta",
                "uputstvo": (
                    "Oslonite potkolenice na stolicu pod uglom od 90° u kukovima i kolenima. Opustite gluteuse i donja leđa "
                    "i dišite polako i duboko."
                ),
                "ilustracija": "assets/vezbe/90_90_decompression.png"
            },
            {
                "naziv": "Nežno privlačenje kolena ka grudima",
                "faza": "Rasterećenje",
                "doziranje": "2 serije × 6 ponavljanja po nozi",
                "uputstvo": (
                    "Polako privucite koleno jedne noge ka grudima do tačke prijatnog rasterećenja, bez trzaja i bez pojačavanja "
                    "bola niz nogu."
                ),
                "ilustracija": "assets/vezbe/knee_to_chest.png"
            },
            {
                "naziv": "Blagi nagib karlice (Pelvic Tilt)",
                "faza": "Blaga aktivacija",
                "doziranje": "2 serije × 10 ponavljanja",
                "uputstvo": (
                    "Na leđima sa savijenim kolenima lagano pritisnite donji deo leđa ka podlozi uz izdah i opustite uz udah."
                ),
                "ilustracija": "assets/vezbe/pelvic_tilt.png"
            }
        ]
    },
    "Vratni deo kičme (cervikalni sindrom i ukočenost)": {
        "kljucne_reci": ["vrat", "cervikal", "potiljak", "ramena", "trnjenje ruke"],
        "opis": (
            "Vežbe za smanjenje napetosti u vratu i ramenom pojasu, korekciju položaja glave pri radu za računarom "
            "i jačanje dubokih fleksora vrata."
        ),
        "opsta_napomena": (
            "Svi pokreti vrata moraju biti spori, malog obima i bez kruženja glavom unazad."
        ),
        "izbegavati": [
            "Brzo kruženje glavom i naglo zabacivanje vrata unazad",
            "Dugotrajan rad sa glavom pognutom unapred iznad telefona ili laptopa"
        ],
        "crvene_zastavice": (
            "Posetite lekara ako se jave vrtoglavica, trnjenje ili slabost u šakama/rukama, ili jak bol nakon povrede."
        ),
        "vezbe": [
            {
                "naziv": "Uvlačenje brade u sedećem položaju (Chin Tuck)",
                "faza": "Korekcija posture i rasterećenje",
                "doziranje": "3 serije × 8 ponavljanja (zadržaj 3–4 sekunde)",
                "uputstvo": (
                    "Sedite uspravno, pogled usmerite pravo napred i blago povucite glavu i bradu horizontalno unazad "
                    "(kao da pravite blagi podbradak), bez spuštanja brade na grudi."
                ),
                "ilustracija": "assets/vezbe/chin_tuck.png"
            }
        ]
    },
    "Kukovi, kolena i opšta pokretljivost zglobova": {
        "kljucne_reci": ["kuk", "koleno", "zglob", "artroza", "ukočenost", "koksartroza", "gonartroza"],
        "opis": (
            "Program niskog opterećenja za očuvanje obima pokreta u kukovima i kolenima i jačanje mišića koji štite zglobove."
        ),
        "opsta_napomena": (
            "Vežbajte u opsegu pokreta koji ne izaziva oštar bol u samom zglobu niti otok narednog dana."
        ),
        "izbegavati": [
            "Duboke čučnjeve pod opterećenjem i nagle promene pravca",
            "Vežbanje kroz jak bol ili preko akutno otečenog zgloba"
        ],
        "crvene_zastavice": (
            "Ako je zglob naglo otečen, crven, topao ili blokiran, obavezno se javite lekaru pre početka vežbanja."
        ),
        "vezbe": [
            {
                "naziv": "Podizanje karlice – Glute Bridge",
                "faza": "Jačanje kukova i zadnje lože",
                "doziranje": "3 serije × 10 ponavljanja",
                "uputstvo": (
                    "Lezite na leđa sa savijenim kolenima i stopalima u širini kukova. Podignite kukove uz aktivaciju sedalnih mišića "
                    "i polako ih spustite na podlogu."
                ),
                "ilustracija": "assets/vezbe/glute_bridge.png"
            },
            {
                "naziv": "Klizanje petom na leđima (Heel Slides)",
                "faza": "Pokretljivost kolena i kuka",
                "doziranje": "2 serije × 10 ponavljanja po nozi",
                "uputstvo": (
                    "Lagano savijajte i opružajte koleno klizanjem pete po podlozi bez naglih pokreta."
                ),
                "ilustracija": "assets/vezbe/heel_slides.png"
            }
        ]
    }
}


def predlozi_program_po_simptomima(tekst_simptoma: str) -> str:
    kljucevi = list(PROGRAMI_VEZBI.keys())
    if not tekst_simptoma:
        return kljucevi[0]
    t_low = tekst_simptoma.lower()
    for naziv, podaci in PROGRAMI_VEZBI.items():
        if any(kw in t_low for kw in podaci.get("kljucne_reci", [])):
            return naziv
    return kljucevi[0]


def dohvati_program_vezbi(naziv_programa: str) -> Optional[Dict[str, Any]]:
    return PROGRAMI_VEZBI.get(naziv_programa)
