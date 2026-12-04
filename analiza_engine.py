import os
import re
import io
import math
import sqlite3
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Any, Optional

from PIL import Image, ImageOps, ImageEnhance
import pytesseract
from pypdf import PdfReader
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from dotenv import load_dotenv

load_dotenv()

from referentne_vrednosti import referentne_vrednosti
from ishrana import ishrana
from alternativna_medicina import alternativna_medicina
from prirodni_proizvodi import prirodni_proizvodi

DB_PATH = os.path.join(os.path.dirname(__file__), "natural_remedies.db")

# ---------------------------------------------------------
# 1. KATALOG PROIZVODA BAŠTA PRIRODE / SMBK SA DIREKTNIM LINKOVIMA
# ---------------------------------------------------------
SMBK_KATALOG = [
    {
        "id": "brezin-sok",
        "naziv": "Brezin sok (100% prirodni sok breze, 5L)",
        "cena": "4.500 RSD",
        "kljucne_rec": ["brez", "bubre", "urin", "mokrać", "mokrac", "detoks", "zglob", "reuma", "tečnost", "otok", "egfr", "kreatinin", "urea"],
        "indikacija": "Prirodna podrška detoksikaciji organizma, funkciji bubrega i urinarnog trakta, izbacivanju viška tečnosti i opštoj vitalnosti.",
        "upotreba": "Pije se svež ili blago rashlađen (2–3 dl dnevno u kurativnom ciklusu od 20 dana).",
        "link": "https://www.smbk.rs/prodavnica/",
        "oznaka": "Bašta prirode • smbk.rs"
    },
    {
        "id": "tinktura-sikavice",
        "naziv": "Tinktura semena sikavice (100 ml)",
        "cena": "2.000 RSD",
        "kljucne_rec": ["ast", "alt", "ggt", "bilirubin", "jetr", "holesterol", "ldl", "triglicerid", "masnoć", "de ritis", "lipid"],
        "indikacija": "Ciljana biljna podrška za regeneraciju i zaštitu ćelija jetre, žučnih puteva i regulaciju masnoća u krvi.",
        "upotreba": "20–30 kapi razblaženo u malo vode ili čaja 2–3 puta dnevno pre obroka.",
        "link": "https://www.smbk.rs/prodavnica/",
        "oznaka": "Bašta prirode • smbk.rs"
    },
    {
        "id": "tinktura-veselke",
        "naziv": "Tinktura gljive Veselka (Phallus impudicus)",
        "cena": "4.800 RSD",
        "kljucne_rec": ["imunit", "crp", "leukocit", "sedimentacij", "upal", "vitalnost", "oporavak", "zglob", "kardio"],
        "indikacija": "Prirodni preparat za snažno jačanje imuniteta, smirivanje zapaljenskih procesa, podršku krvnim sudovima i oporavak.",
        "upotreba": "Koristi se po 1 kafena kašičica 1–2 puta dnevno pre jela uz redovan unos vode.",
        "link": "https://www.smbk.rs/prodavnica/",
        "oznaka": "Bašta prirode • smbk.rs"
    },
    {
        "id": "smbk-asortiman",
        "naziv": "SMBK prirodni preparati i kućna rešenja",
        "cena": "Po izboru",
        "kljucne_rec": ["glukoz", "šećer", "gvožđ", "hemoglobin", "pritisak", "energij", "zdravlj"],
        "indikacija": "Kompletna ponuda prirodnih preparata i praktičnih uređaja iz radionice Bašta prirode / SMBK.",
        "upotreba": "Pogledajte sve proizvode na www.smbk.rs ili pozovite 063/252-441 za savet.",
        "link": "https://www.smbk.rs",
        "oznaka": "SMBK • www.smbk.rs"
    }
]

PAKETI_KURE = {
    "jetra_masnoce": {
        "naziv": "Paket za regeneraciju jetre i regulaciju masnoća (30 dana)",
        "sastav": "Tinktura semena sikavice + Brezin sok 5L",
        "opis": "Sinergijska kombinacija silimarina iz sikavice i prirodnog soka breze za dubinsko čišćenje jetre i snižavanje triglicerida i LDL holesterola.",
        "promo_kod": "ZDRAVLJE10",
        "link": "https://www.smbk.rs/prodavnica/"
    },
    "imunitet_detoks": {
        "naziv": "Paket za imunitet, otpornost i detoksikaciju (30 dana)",
        "sastav": "Tinktura gljive Veselka + Brezin sok 5L",
        "opis": "Kompletna prirodna podrška kod povišenih zapaljenskih markera, pada energije i oporavka organizma.",
        "promo_kod": "ZDRAVLJE10",
        "link": "https://www.smbk.rs/prodavnica/"
    }
}

# ---------------------------------------------------------
# 2. RECEPTI I 7-DNEVNI JELOVNICI PO OBLASTIMA
# ---------------------------------------------------------
RECEPTI_PO_OBLASTIMA = {
    "jetra": (
        "**Recept – Čajna mešavina za podršku jetri i žuči:** Pomešati jednake delove ploda sikavice (blago izgnječenog), "
        "korena maslačka i lista artičoke. Jednu supenu kašiku mešavine preliti sa 2,5 dl ključale vode, poklopiti i ostaviti "
        "da odstoji 15–20 minuta. Procediti i piti mlako 2 puta dnevno (ujutru na prazan stomak i uveče)."
    ),
    "bubrezi_urin": (
        "**Recept – Biljni čaj za urinarni trakt i izbacivanje tečnosti:** Pomešati list breze, kukuruznu svilu i list "
        "brusnice (ili uve) u odnosu 2:1:1. Dve kašike mešavine preliti sa 4 dl vrele vode, ostaviti 15 minuta poklopljeno, "
        "procediti i piti tokom dana u manjim gutljajima (uz dovoljan unos čiste vode)."
    ),
    "krv_gvozdje": (
        "**Recept – Tonik za krvnu sliku i prirodni napitak sa vitaminom C:** Jednu kašičicu suvog lista koprive preliti "
        "sa 2 dl vrele vode, ostaviti 10 minuta i procediti. Po želji dodati sok od pola limuna ili sveže ceđeni sok od cvekle "
        "i šargarepe radi bolje iskoristivosti gvožđa iz ishrane."
    ),
    "secer_lipidi": (
        "**Recept – Napitak sa cimetom i biljna podrška metabolizmu:** Pola kašičice cejlonskog cimeta i 1 kašičicu "
        "mlevenog lanenog semena umešati u čašu mlake vode ili jogurta uz obrok, a između obroka piti čaj od lista duda "
        "ili koprive (uz kontrolu glukoze i lipida)."
    ),
    "imunitet_upale": (
        "**Recept – Imuno čaj od šipurka, koprive i đumbira:** U 3 dl ključale vode staviti 1 kašiku zdrobljenog šipurka "
        "i 2 kolutića svežeg đumbira, kuvati 5 minuta, skloniti sa vatre, dodati 1 kašičicu koprive i ostaviti još 10 minuta. "
        "Procediti i piti toplo."
    )
}

JELOVNICI_7_DANA = {
    "jetra_lipidi": {
        "naslov": "7-dnevni jelovnik za rasterećenje jetre i snižavanje masnoća",
        "dani": [
            ("Ponedeljak", "Ovsene pahuljice sa lanenim semenom i jabukom", "Čorba od povrća, grilovani file oslića i blitva sa belim lukom", "Mladi nemasni sir, integralni dvopek i salata od rukole"),
            ("Utorak", "Omlet od belanaca sa spanaćem i parče ražanog hleba", "Ćureće belo meso na žaru, kuvana brokula i šargarepa", "Potaž od bundeve i šaka sirovih oraha"),
            ("Sreda", "Kefir sa čia semenom i bobičastim voćem", "Pasulj prebranac (bez zaprške) i kupus salata sa maslinovim uljem", "Pečena cvekla sa limunom i parče mladog sira"),
            ("Četvrtak", "Palenta sa kiselim mlekom (1% m.m.)", "Dinstana piletina sa tikvicama i kinoom, zelena salata", "Tunjevina u sopstvenom soku sa paradajzom i crnim lukom"),
            ("Petak", "Integralni tost sa humusom i krastavcem", "Skuša pečena u rerni sa ruzmarinom i krompir salata sa blitvom", "Čaša surutke i pečena jabuka sa cimetom"),
            ("Subota", "Proso kuvano u vodi sa rendanom kruškom i cimetom", "Grašak sa šargarepom i pilećim fileom, cvekla salata", "Salata od leblebija, krastavca, peršuna i limunovog soka"),
            ("Nedelja", "Kuvano jaje, paradajz, masline i parče heljdinog hleba", "Teleća čorba bez zaprške, bareno povrće i grilovana pastrmka", "Kiselo mleko sa kašičicom mlevenog lana")
        ],
        "lista_kupovina": [
            "Riba (oslić, skuša, pastrmka), belo pileće/ćureće meso",
            "Povrće: blitva, spanać, brokula, tikvice, cvekla, kupus, šargarepa, beli luk",
            "Žitarice i mahunarke: ovsene pahuljice, ražani/heljdin hleb, proso, kinoa, pasulj, leblebije",
            "Zdrave masti i dodaci: hladno ceđeno maslinovo ulje, laneno seme, orasi, limun, cimet, surutka"
        ]
    },
    "krv_gvozdje": {
        "naslov": "7-dnevni jelovnik za popravljanje krvne slike i gvožđa",
        "dani": [
            ("Ponedeljak", "Jaja na oko, integralni hleb i sveža paprika (vitamin C)", "Dinstana junetina sa šargarepom, spanać i salata od cvekle", "Humus na integralnom hlebu i ceđena pomorandža"),
            ("Utorak", "Ovsena kaša sa kakaom, suvim grožđem i semenkama bundeve", "Sočivo varivo sa belim lukom i kupus salata sa limunom", "Salata od tunjevine, rukole i čeri paradajza"),
            ("Sreda", "Namaz od avokada i kuvanog jajeta na ražanom hlebu", "Pileća džigerica na žaru sa blitvom i limunom", "Smuti od cvekle, šargarepe, jabuke i limuna"),
            ("Četvrtak", "Heljdina pita sa spanaćem i čaša kefira (odvojeno od glavnog obroka sa gvožđem)", "Ćuretina sa prosom i brokulom na pari", "Sardina sa crnim lukom i integralnim hlebom"),
            ("Petak", "Proso sa suvim kajsijama, bademima i kivijem", "Pasulj sa suvim mesom (nemasnim) i salata od kiselog kupusa", "Salata od kuvanih jaja, spanaća i semenki suncokreta"),
            ("Subota", "Omlet sa pečurkama i peršunom, svež paradajz", "Juneći gulaš sa integralnom testeninom i cvekla salata", "Pečena bundeva sa orasima i cimetom"),
            ("Nedelja", "Integralni sendvič sa ćurećim prsima, rukolom i paprikom", "Losos ili pastrmka sa keljom i belim lukom", "Kuvano žito sa orasima i limunovom koricom")
        ],
        "lista_kupovina": [
            "Meso i riba: junetina, pileća džigerica, ćuretina, sardina, pastrmka",
            "Biljni izvori gvožđa: spanać, blitva, kelj, sočivo, pasulj, cvekla, semenke bundeve, kakao",
            "Izvori vitamina C za apsorpciju: limun, pomorandža, kivi, sveža paprika, kiseli kupus"
        ]
    },
    "opsti_balans": {
        "naslov": "7-dnevni mediteransko-prirodni jelovnik za energiju i ravnotežu",
        "dani": [
            ("Ponedeljak", "Ovsena kaša sa orasima, lanom i jabukom", "Pileća supa sa povrćem, pečena piletina i mešana salata", "Mladi sir, paradajz i parče integralnog hleba"),
            ("Utorak", "Dva kuvana jaja, avokado ili masline i ražani hleb", "Pastrmka na žaru, blitva sa krompirom i belim lukom", "Kefir sa kašičicom čia semenki"),
            ("Sreda", "Palenta sa kiselim mlekom", "Varivo od boranije sa šargarepom i salata od kupusa", "Tunjevina salata sa kukuruzom i rukolom"),
            ("Četvrtak", "Integralni tost sa kikiriki puterom (bez šećera) i bananom", "Ćureći medaljoni sa tikvicama i kinoom", "Potaž od brokule i šaka badema"),
            ("Petak", "Proso sa rendanom jabukom i cimetom", "Oslić iz rerne sa limunom i salata od cvekle", "Humus sa štapićima šargarepe i krastavca"),
            ("Subota", "Omlet sa povrćem (paprika, tikvica, spanać)", "Dinstana teletina sa graškom i zelena salata", "Kiselo mleko i integralni dvopek"),
            ("Nedelja", "Heljdine palačinke sa mladim sirom", "Domaća čorba, pečeno belo meso i grilovano povrće", "Voćna salata od sezonskog voća i oraha")
        ],
        "lista_kupovina": [
            "Sveže sezonsko povrće i salate (zelena, kupus, cvekla, brokula, tikvice)",
            "Kvalitetni proteini: riba, piletina, ćuretina, jaja, mladi sir, kefir",
            "Integralne žitarice, orašasti plodovi, semenke i hladno ceđeno maslinovo ulje"
        ]
    }
}

# ---------------------------------------------------------
# 3. BAZA INTERAKCIJA LEKOVA I BILJNIH PREPARATA
# ---------------------------------------------------------
INTERAKCIJE_LEKOVA = [
    {
        "lek_kljucne": ["farfarin", "varfarin", "sintrom", "aspirin", "cardiopirin", "plavix", "klopidogrel", "eliquis", "xarelto", "razređivanje", "antikoagulan"],
        "upozorenje": (
            "**Oprez kod lekova za razređivanje krvi (antikoagulansi/antiagregaciona terapija):** "
            "Biljke i dodaci poput belog luka u velikim dozama, đumbira, ginka, kurkume i kantariona mogu pojačati dejstvo "
            "lekova protiv zgrušavanja krvi. Obavezno se posavetujte sa lekarom pre uvođenja koncentrisanih tinktura."
        )
    },
    {
        "lek_kljucne": ["pritisak", "enalapril", "ramipril", "amlodipin", "bisoprolol", "losartan", "diuretik", "furosemid", "lasix", "hidrohlortiazid"],
        "upozorenje": (
            "**Oprez kod terapije za krvni pritisak i diuretika:** "
            "Prirodni diuretici (list breze, brezin sok, rastavić, kukuruzna svila) podstiču izbacivanje tečnosti i mogu dodatno "
            "sniziti pritisak ili uticati na nivo kalijuma. Pratite krvni pritisak i pravite razmak od najmanje 2 sata između leka i biljnih preparata."
        )
    },
    {
        "lek_kljucne": ["metformin", "gluformin", "siofor", "glimepirid", "insulin", "šećer", "dijabetes"],
        "upozorenje": (
            "**Oprez kod lekova za šećer (antidijabetici / insulin):** "
            "Cimet, list duda, piskavica i čičoka mogu dodatno sniziti nivo glukoze u krvi. Redovno merite jutarnji i dnevni šećer "
            "kako ne bi došlo do hipoglikemije."
        )
    },
    {
        "lek_kljucne": ["statin", "atorvastatin", "rosuvastatin", "simvastatin", "sortis", "roswera", "masnoće"],
        "upozorenje": (
            "**Napomena uz lekove za masnoće (statine):** "
            "Izbegavajte grejpfrut i koncentrisani kantarion jer utiču na jetrene enzime (CYP3A4) koji razgrađuju statine. "
            "Sikavica (silimarin) se često koristi kao podrška jetri, ali uz konsultaciju sa lekarom i razmak od 2 sata."
        )
    },
    {
        "lek_kljucne": ["euthyrox", "letrox", "tiroksin", "štitna", "stitna"],
        "upozorenje": (
            "**Važno pravilo za terapiju štitne žlezde (levotiroksin):** "
            "Lek se uzima ujutru na prazan stomak sa vodom, a svi biljni čajevi, tinkture, sokovi, gvožđe i kalcijum moraju se "
            "uzimati najmanje 3–4 sata kasnije kako ne bi smanjili apsorpciju leka."
        )
    }
]

# ---------------------------------------------------------
# 4. SIMPTOM-CHECKER (KADA KORISNIK NEMA LABORATORIJSKI NALAZ)
# ---------------------------------------------------------
SIMPTOMI_VODIC = {
    "Hroničan umor, malaksalost i pospanost": {
        "analize": ["Kompletna krvna slika (KKS)", "Gvožđe i Feritin", "Vitamin D i Vitamin B12", "TSH, FT3, FT4 (štitna žlezda)", "Glukoza"],
        "savet": "Čest uzrok umora je skriveni manjak gvožđa (nizak feritin), nedostatak vitamina D ili usporena štitna žlezda.",
        "proizvod_id": "brezin-sok"
    },
    "Težina ispod desnog rebarnog luka, nadutost i masna hrana": {
        "analize": ["AST, ALT, GGT", "Ukupni i direktni bilirubin", "Holesterol, HDL, LDL, Trigliceridi", "Ultrazvuk abdomena"],
        "savet": "Ukazuje na opterećenje jetre i žučnih puteva. Smanjite prženu hranu, šećer i alkohol.",
        "proizvod_id": "tinktura-sikavice"
    },
    "Otok nogu, učestalo ili otežano mokrenje, pesak u bubrezima": {
        "analize": ["Kompletan pregled urina sa sedimentom", "Urea i Kreatinin", "Mokraćna kiselina", "Natrijum i Kalijum"],
        "savet": "Pojačajte unos čiste vode i biljnih napitaka za drenažu urinarnog trakta.",
        "proizvod_id": "brezin-sok"
    },
    "Pad imuniteta, česte prehlade i spor oporavak": {
        "analize": ["KKS sa leukocitarnom formulom", "CRP i Sedimentacija", "Vitamin D", "Cink i Gvožđe"],
        "savet": "Fokusirajte se na obnovu crevne flore, san, antioksidanse i prirodne imunomodulatore.",
        "proizvod_id": "tinktura-veselke"
    },
    "Bolovi i ukočenost u zglobovima i mišićima": {
        "analize": ["Mokraćna kiselina", "CRP i Sedimentacija", "Reuma faktor (RF)", "Vitamin D i Kalcijum"],
        "savet": "Proverite mokraćnu kiselinu (giht) i zapaljenske markere, smanjite crveno meso i suhomesnato.",
        "proizvod_id": "tinktura-veselke"
    }
}

KATEGORIJE_PARAMETARA = {
    "🩸 Kompletna krvna slika (KKS)": [
        "eritrociti", "hemoglobin", "hematokrit", "mcv", "mch", "mchc", "rdw",
        "leukociti", "neutrofili", "limfociti", "monociti", "eozinofili", "bazofili",
        "trombociti", "mpv", "sedimentacija"
    ],
    "🧪 Biohemija, šećer i lipidi": [
        "glukoza", "hba1c", "insulin", "holesterol", "hdl", "ldl", "trigliceridi",
        "ukupni proteini", "albumin", "crp", "fibrinogen", "gvožđe", "gvozdje", "feritin", "tibc", "uibc"
    ],
    "🫀 Jetra, bubrezi i pankreas": [
        "ast", "alt", "ggt", "alkalna fosfataza", "ukupni bilirubin", "direktni bilirubin",
        "urea", "kreatinin", "mokraćna kiselina", "mokracna kiselina", "amilaza", "lipaza", "ldh", "ck"
    ],
    "⚡ Elektroliti, vitamini i hormoni": [
        "natrijum", "kalijum", "hloridi", "kalcijum", "magnezijum", "fosfor", "cink",
        "vitamin d", "vitamin b12", "folna kiselina", "tsh", "ft3", "ft4"
    ],
    "💧 Analiza mokraće (Urin)": [
        "specifična težina", "specificna tezina", "ph urina", "proteini u urinu", "glukoza u urinu",
        "ketoni u urinu", "bilirubin u urinu", "urobilinogen", "nitriti u urinu",
        "leukociti u urinu", "eritrociti u urinu", "bakterije u urinu", "sluz u urinu", "kristali u urinu", "urin"
    ]
}

SINONIMI_PARAMETARA = {
    "rbc": "Eritrociti", "eritrociti": "Eritrociti", "ery": "Eritrociti",
    "hgb": "Hemoglobin", "hb": "Hemoglobin", "hemoglobin": "Hemoglobin",
    "hct": "Hematokrit", "hematokrit": "Hematokrit",
    "mcv": "MCV", "mch": "MCH", "mchc": "MCHC", "rdw": "RDW",
    "wbc": "Leukociti", "leukociti": "Leukociti", "leu": "Leukociti",
    "plt": "Trombociti", "trombociti": "Trombociti", "tr": "Trombociti",
    "se": "Sedimentacija", "sedimentacija": "Sedimentacija", "esr": "Sedimentacija",
    "glu": "Glukoza", "glukoza": "Glukoza", "secer": "Glukoza", "šećer": "Glukoza",
    "hba1c": "HbA1c", "chol": "Holesterol", "holesterol": "Holesterol",
    "hdl": "HDL", "ldl": "LDL", "tg": "Trigliceridi", "trigliceridi": "Trigliceridi",
    "fe": "Gvožđe", "gvozdje": "Gvožđe", "gvožđe": "Gvožđe", "feritin": "Feritin",
    "crp": "CRP", "ast": "AST", "alt": "ALT", "ggt": "GGT",
    "alp": "Alkalna fosfataza", "urea": "Urea", "kreatinin": "Kreatinin",
    "mokraćna kiselina": "Mokraćna kiselina", "natrijum": "Natrijum",
    "kalijum": "Kalijum", "kalcijum": "Kalijum", "magnezijum": "Magnezijum",
    "vitamin d": "Vitamin D", "vitamin b12": "Vitamin B12",
    "tsh": "TSH", "ft3": "FT3", "ft4": "FT4"
}


def _bezbedan_float(vrednost: Any) -> Optional[float]:
    if isinstance(vrednost, (int, float)) and not isinstance(vrednost, bool):
        return float(vrednost)
    if isinstance(vrednost, str):
        m = re.search(r"-?\d+(?:[.,]\d+)?", vrednost.strip())
        if m:
            try:
                return float(m.group(0).replace(",", "."))
            except ValueError:
                return None
    return None


def _kratak_naziv(param: str) -> str:
    cist = str(param).strip().strip('"').strip("'")
    if len(cist) <= 45:
        return cist
    prvi_deo = re.split(r'[:("]', cist)[0].strip()
    return prvi_deo[:45] if prvi_deo else cist[:45]


def grupisi_sve_parametre() -> Dict[str, List[str]]:
    svi_kljucevi = list(referentne_vrednosti.keys())
    rezultat = {kat: [] for kat in KATEGORIJE_PARAMETARA}
    ostali = []

    for param in svi_kljucevi:
        p_low = str(param).lower()
        dodat = False
        for kat, kljucne_reci in KATEGORIJE_PARAMETARA.items():
            if any(kw in p_low for kw in kljucne_reci):
                rezultat[kat].append(param)
                dodat = True
                break
        if not dodat:
            ostali.append(param)

    if ostali:
        rezultat["📋 Ostali laboratorijski parametri"] = ostali

    return {k: v for k, v in rezultat.items() if v}


def dohvati_opseg(parametar: str, pol: str) -> Optional[Tuple[float, float, str]]:
    if parametar not in referentne_vrednosti:
        return None

    podatak = referentne_vrednosti[parametar]
    pol_norm = "muškarac" if pol.lower() in ["muškarac", "muskarac", "male", "m"] else "žena"

    if isinstance(podatak, dict):
        opseg = None
        for kljuc in [pol_norm, "muškarac", "muskarac", "male", "žena", "female", "min"]:
            if kljuc in podatak:
                opseg = podatak[kljuc] if kljuc != "min" else podatak
                break
        if opseg is None and podatak:
            prvi_kljuc = next(iter(podatak))
            opseg = podatak[prvi_kljuc]

        if isinstance(opseg, dict):
            min_v = _bezbedan_float(opseg.get("min", opseg.get("donja")))
            max_v = _bezbedan_float(opseg.get("max", opseg.get("gornja")))
            jed = str(opseg.get("jedinica", podatak.get("jedinica", "")))
            if min_v is not None and max_v is not None:
                return (min_v, max_v, jed)
        elif isinstance(opseg, (list, tuple)) and len(opseg) >= 2:
            min_v = _bezbedan_float(opseg[0])
            max_v = _bezbedan_float(opseg[1])
            jed = str(opseg[2]) if len(opseg) > 2 else str(podatak.get("jedinica", ""))
            if min_v is not None and max_v is not None:
                return (min_v, max_v, jed)

    elif isinstance(podatak, (list, tuple)) and len(podatak) >= 2:
        min_v = _bezbedan_float(podatak[0])
        max_v = _bezbedan_float(podatak[1])
        jed = str(podatak[2]) if len(podatak) > 2 else ""
        if min_v is not None and max_v is not None:
            return (min_v, max_v, jed)

    return None


def obradi_sliku_za_ocr(image: Image.Image) -> Image.Image:
    gray = ImageOps.grayscale(image)
    enhancer = ImageEnhance.Contrast(gray)
    return enhancer.enhance(2.0)


def ekstraktuj_tekst_iz_fajla(file_bytes: bytes, filename: str) -> str:
    ext = os.path.splitext(filename)[1].lower()
    tekst = ""

    if ext == ".pdf":
        reader = PdfReader(io.BytesIO(file_bytes))
        for page in reader.pages:
            page_text = page.extract_text()
            if page_text:
                tekst += page_text + "\n"

        if len(tekst.strip()) < 30:
            try:
                from pdf2image import convert_from_bytes
                slike = convert_from_bytes(file_bytes, dpi=250)
                for img in slike:
                    obradjena = obradi_sliku_za_ocr(img)
                    tekst += pytesseract.image_to_string(obradjena, lang="srp+eng") + "\n"
            except Exception as e:
                tekst += f"\n[Napomena: Skenirani PDF zahteva poppler/tesseract: {e}]"
    else:
        img = Image.open(io.BytesIO(file_bytes))
        obradjena = obradi_sliku_za_ocr(img)
        try:
            tekst = pytesseract.image_to_string(obradjena, lang="srp+eng")
        except Exception:
            tekst = pytesseract.image_to_string(obradjena)

    return tekst


def parsiraj_parametre_iz_teksta(tekst: str) -> Dict[str, float]:
    pronadjeni: Dict[str, float] = {}
    linije = tekst.splitlines()

    mapa_naziva: Dict[str, str] = {}
    for k in referentne_vrednosti.keys():
        mapa_naziva[_kratak_naziv(k).lower()] = k
    for sin, kanonski in SINONIMI_PARAMETARA.items():
        for k in referentne_vrednosti.keys():
            if kanonski.lower() in str(k).lower():
                mapa_naziva[sin.lower()] = k
                break

    sortirani_nazivi = sorted(mapa_naziva.keys(), key=len, reverse=True)

    for linija in linije:
        linija_clean = linija.strip()
        if not linija_clean:
            continue
        linija_lower = linija_clean.lower()

        for kljuc in sortirani_nazivi:
            pattern = r"(?<![a-zčćžšđ])" + re.escape(kljuc) + r"(?![a-zčćžšđ])"
            match = re.search(pattern, linija_lower)
            if match:
                ostatak = linija_clean[match.end():]
                broj_match = re.search(r"[:=\s\*HLhl↑↓]*([0-9]+(?:[.,][0-9]+)?)", ostatak)
                if broj_match:
                    val = _bezbedan_float(broj_match.group(1))
                    if val is not None:
                        kanonski_naziv = mapa_naziva[kljuc]
                        if kanonski_naziv not in pronadjeni:
                            pronadjeni[kanonski_naziv] = val
                        break

    return pronadjeni


# ---------------------------------------------------------
# 5. KALKULATORI ZDRAVSTVENIH INDEKSA IZ UNETIH PARAMETARA
# ---------------------------------------------------------
def izracunaj_zdravstvene_indekse(
    uneseni_parametri: Dict[str, float],
    pol: str,
    godine: int,
    visina_cm: float = 0.0,
    tezina_kg: float = 0.0
) -> List[Dict[str, str]]:
    """Računa kliničke odnose i indekse iz postojećih parametara."""
    mapa: Dict[str, float] = {}
    for k, v in uneseni_parametri.items():
        mapa[_kratak_naziv(k).lower()] = v

    def nadji_val(kljucne: List[str]) -> Optional[float]:
        for k, v in mapa.items():
            if any(kw in k for kw in kljucne):
                return v
        return None

    indeksi = []

    # 1. BMI (Indeks telesne mase) i dnevni unos vode
    if visina_cm > 100 and tezina_kg > 25:
        visina_m = visina_cm / 100.0
        bmi = round(tezina_kg / (visina_m ** 2), 1)
        if bmi < 18.5:
            procena_bmi = "⬇️ Pothranjenost"
        elif bmi < 25.0:
            procena_bmi = "✅ Idealna telesna masa"
        elif bmi < 30.0:
            procena_bmi = "⚠️ Prekomerna telesna masa"
        else:
            procena_bmi = "⬆️ Gojaznost"
        indeksi.append({
            "Indeks": "BMI (Indeks telesne mase)",
            "Vrednost": f"{bmi} kg/m²",
            "Referentno": "18.5 – 24.9 kg/m²",
            "Tumačenje": f"{procena_bmi} (Preporučen unos vode: ~{round(tezina_kg * 0.033, 1)} L/dan)"
        })

    # 2. Trigliceridi / HDL odnos (marker insulinske rezistencije i kardio rizika)
    tg = nadji_val(["triglicerid"])
    hdl = nadji_val(["hdl"])
    if tg and hdl and hdl > 0:
        odnos_tg_hdl = round(tg / hdl, 2)
        if odnos_tg_hdl < 0.87:
            t_tg = "✅ Optimalan (nizak rizik od insulinske rezistencije)"
        elif odnos_tg_hdl <= 1.74:
            t_tg = "⚠️ Umeren rizik (pratiti unos prostih šećera)"
        else:
            t_tg = "⬆️ Povišen rizik (moguća insulinska rezistencija i metaboličko opterećenje)"
        indeksi.append({
            "Indeks": "Odnos Trigliceridi / HDL",
            "Vrednost": str(odnos_tg_hdl),
            "Referentno": "< 0.87 (optimalno)",
            "Tumačenje": t_tg
        })

    # 3. Ukupni holesterol / HDL indeks (Aterogeni indeks)
    chol = nadji_val(["holesterol"])
    if chol and hdl and hdl > 0 and chol > hdl:
        odnos_chol_hdl = round(chol / hdl, 2)
        if odnos_chol_hdl < 3.5:
            t_ch = "✅ Odličan kardiovaskularni profil"
        elif odnos_chol_hdl <= 5.0:
            t_ch = "⚠️ Graničan rizik za krvne sudove"
        else:
            t_ch = "⬆️ Povišen aterogeni rizik (potrebna korekcija ishrane)"
        indeksi.append({
            "Indeks": "Indeks Ukupni Holesterol / HDL",
            "Vrednost": str(odnos_chol_hdl),
            "Referentno": "< 3.5 (optimalno)",
            "Tumačenje": t_ch
        })

    # 4. De Ritisov odnos (AST / ALT)
    ast = nadji_val(["ast"])
    alt = nadji_val(["alt"])
    if ast and alt and alt > 0:
        de_ritis = round(ast / alt, 2)
        if 0.8 <= de_ritis <= 1.2:
            t_dr = "✅ Uravnotežen odnos jetrenih enzima"
        elif de_ritis < 0.8:
            t_dr = "ℹ️ Češće kod masne jetre ili metaboličkog opterećenja"
        else:
            t_dr = "⚠️ Povišen odnos AST/ALT (savetuje se konsultacija sa lekarom i podrška jetri)"
        indeksi.append({
            "Indeks": "De Ritisov odnos (AST / ALT)",
            "Vrednost": str(de_ritis),
            "Referentno": "0.80 – 1.20",
            "Tumačenje": t_dr
        })

    # 5. eGFR (CKD-EPI 2021 procena jačine glomerularne filtracije bubrega)
    kreatinin = nadji_val(["kreatinin"])
    if kreatinin and kreatinin > 0 and godine > 0:
        # Pretpostavka: u Srbiji se kreatinin najčešće izražava u µmol/L (ako je > 15, konvertujemo u mg/dL deljenjem sa 88.4)
        scr_mg = kreatinin / 88.4 if kreatinin > 15 else kreatinin
        is_female = pol.lower() in ["žena", "zena", "female", "f"]
        kappa = 0.7 if is_female else 0.9
        alpha = -0.241 if is_female else -0.302
        sex_mult = 1.012 if is_female else 1.0
        egfr = 142 * (min(scr_mg / kappa, 1.0) ** alpha) * (max(scr_mg / kappa, 1.0) ** -1.200) * (0.9938 ** godine) * sex_mult
        egfr_val = round(egfr, 1)
        if egfr_val >= 90:
            t_egfr = "✅ Normalna filtraciona funkcija bubrega"
        elif egfr_val >= 60:
            t_egfr = "ℹ️ Blago snižena filtracija (pratiti hidrataciju i pritisak)"
        else:
            t_egfr = "⬆️ Snižena bubrežna filtracija (obavezan pregled nefrologa)"
        indeksi.append({
            "Indeks": "eGFR (Procena funkcije bubrega)",
            "Vrednost": f"{egfr_val} mL/min/1.73m²",
            "Referentno": "≥ 90 mL/min/1.73m²",
            "Tumačenje": t_egfr
        })

    return indeksi


# ---------------------------------------------------------
# 6. UPOREDNA ANALIZA STAROG I NOVOG NALAZA
# ---------------------------------------------------------
def uporedi_dva_nalaza(
    stari_parametri: Dict[str, float],
    novi_parametri: Dict[str, float],
    pol: str
) -> List[Dict[str, Any]]:
    """Poredi vrednosti pre i posle terapije/kure i procenjuje trend."""
    stari_mapa = {_kratak_naziv(k): (k, v) for k, v in stari_parametri.items()}
    novi_mapa = {_kratak_naziv(k): (k, v) for k, v in novi_parametri.items()}

    zajednicki = [k for k in novi_mapa.keys() if k in stari_mapa]
    poredjenje = []

    for kratak in zajednicki:
        orig_k, v_novi = novi_mapa[kratak]
        _, v_stari = stari_mapa[kratak]
        razlika = round(v_novi - v_stari, 2)
        procenat = round(((v_novi - v_stari) / v_stari) * 100, 1) if v_stari != 0 else 0.0

        opseg = dohvati_opseg(orig_k, pol)
        trend = "➡️ Bez promene"
        if opseg:
            min_v, max_v, jed = opseg
            sredina = (min_v + max_v) / 2.0
            stara_udaljenost = abs(v_stari - sredina)
            nova_udaljenost = abs(v_novi - sredina)
            if min_v <= v_novi <= max_v and not (min_v <= v_stari <= max_v):
                trend = "✅ Normalizovano!"
            elif nova_udaljenost < stara_udaljenost:
                trend = "📈 Poboljšanje (bliže normali)"
            elif nova_udaljenost > stara_udaljenost:
                trend = "⚠️ Odstupanje se povećalo"
        else:
            jed = ""
            if razlika > 0:
                trend = f"⬆️ Porast (+{procenat}%)"
            elif razlika < 0:
                trend = f"⬇️ Pad ({procenat}%)"

        poredjenje.append({
            "Parametar": kratak,
            "Stari nalaz": v_stari,
            "Novi nalaz": v_novi,
            "Promena": f"{razlika:+.2f} ({procenat:+.1f}%)",
            "Jedinica": jed,
            "Procena trenda": trend
        })

    return poredjenje


# ---------------------------------------------------------
# 7. PRETRAGA BAZA, INTERAKCIJA, JELOVNIKA I PROIZVODA
# ---------------------------------------------------------
def dohvati_preporuke_iz_sqlite(kljucne_reci: List[str]) -> List[Dict[str, str]]:
    if not os.path.exists(DB_PATH) or not kljucne_reci:
        return []

    rezultati = []
    vidjeno = set()

    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
        tabele = [r[0] for r in cursor.fetchall()]

        for tabela in tabele:
            cursor.execute(f"PRAGMA table_info({tabela});")
            kolone = [c[1] for c in cursor.fetchall()]
            if not kolone:
                continue

            cursor.execute(f"SELECT * FROM {tabela};")
            redovi = cursor.fetchall()
            for red in redovi:
                tekst_reda = " ".join(str(x) for x in red if x is not None).lower()
                if any(kw.lower() in tekst_reda for kw in kljucne_reci):
                    kljuc_duplikata = tekst_reda[:120]
                    if kljuc_duplikata not in vidjeno:
                        vidjeno.add(kljuc_duplikata)
                        rezultati.append({
                            "izvor": tabela,
                            "sadrzaj": " | ".join(str(x) for x in red if x is not None)
                        })
        conn.close()
    except Exception:
        pass

    return rezultati[:15]


def pretrazi_recnik_znanja(recnik: Dict[str, Any], parametar: str, status: str) -> List[str]:
    pronadjeno = []
    p_low = _kratak_naziv(parametar).lower()
    s_low = status.lower()

    for kljuc, vrednost in recnik.items():
        k_low = str(kljuc).lower()
        if p_low in k_low or k_low in p_low:
            if isinstance(vrednost, dict):
                for sub_k, sub_v in vrednost.items():
                    sub_k_low = str(sub_k).lower()
                    if (s_low == "povišeno" and any(w in sub_k_low for w in ["visok", "poviš", "povis", "high"])) or \
                       (s_low == "sniženo" and any(w in sub_k_low for w in ["nizak", "sniž", "sniz", "low", "manjak"])):
                        if isinstance(sub_v, list):
                            pronadjeno.extend([str(x) for x in sub_v])
                        else:
                            pronadjeno.append(str(sub_v))
                if not pronadjeno:
                    for sub_v in vrednost.values():
                        if isinstance(sub_v, list):
                            pronadjeno.extend([str(x) for x in sub_v])
                        else:
                            pronadjeno.append(str(sub_v))
            elif isinstance(vrednost, list):
                pronadjeno.extend([str(x) for x in vrednost])
            else:
                pronadjeno.append(str(vrednost))

    jedinstveno = []
    for item in pronadjeno:
        if item not in jedinstveno:
            jedinstveno.append(item)
    return jedinstveno


def proveri_interakcije_lekova(tekst_terapije: str) -> List[str]:
    """Proverava da li korisnik u polju simptomi/terapija pominje lekove koji imaju interakcije sa biljem."""
    if not tekst_terapije:
        return []
    t_low = tekst_terapije.lower()
    upozorenja = []
    for stavka in INTERAKCIJE_LEKOVA:
        if any(kw in t_low for kw in stavka["lek_kljucne"]):
            upozorenja.append(stavka["upozorenje"])
    return upozorenja


def izdvoji_recepte_jelovnik_i_proizvode(
    odstupanja: List[Dict[str, Any]],
    simptomi: str
) -> Tuple[List[str], Dict[str, Any], List[Dict[str, str]], Optional[Dict[str, str]]]:
    kontekst = " ".join(
        [o["Parametar"] for o in odstupanja] + [o["status_kod"] for o in odstupanja] + [simptomi or ""]
    ).lower()

    recepti = []
    if any(k in kontekst for k in ["ast", "alt", "ggt", "bilirubin", "jetr", "holesterol", "ldl", "triglicerid"]):
        recepti.append(RECEPTI_PO_OBLASTIMA["jetra"])
    if any(k in kontekst for k in ["urea", "kreatinin", "mokraćna", "urin", "bubre", "otok"]):
        recepti.append(RECEPTI_PO_OBLASTIMA["bubrezi_urin"])
    if any(k in kontekst for k in ["gvožđ", "hemoglobin", "eritrocit", "feritin", "anemij", "umor"]):
        recepti.append(RECEPTI_PO_OBLASTIMA["krv_gvozdje"])
    if any(k in kontekst for k in ["glukoz", "hba1c", "insulin", "šećer", "holesterol", "triglicerid"]):
        recepti.append(RECEPTI_PO_OBLASTIMA["secer_lipidi"])
    if any(k in kontekst for k in ["crp", "leukocit", "sedimentacij", "imunit", "upal"]):
        recepti.append(RECEPTI_PO_OBLASTIMA["imunitet_upale"])

    if not recepti and odstupanja:
        recepti.append(RECEPTI_PO_OBLASTIMA["imunitet_upale"])

    # Odabir 7-dnevnog jelovnika
    if any(k in kontekst for k in ["ast", "alt", "ggt", "bilirubin", "jetr", "holesterol", "ldl", "triglicerid"]):
        jelovnik = JELOVNICI_7_DANA["jetra_lipidi"]
    elif any(k in kontekst for k in ["gvožđ", "hemoglobin", "eritrocit", "feritin", "anemij"]):
        jelovnik = JELOVNICI_7_DANA["krv_gvozdje"]
    else:
        jelovnik = JELOVNICI_7_DANA["opsti_balans"]

    # Odabir preporučenih proizvoda
    preporuceni_smbk = []
    for stavka in SMBK_KATALOG[:3]:
        if any(kw in kontekst for kw in stavka["kljucne_rec"]):
            preporuceni_smbk.append(stavka)
    if not preporuceni_smbk:
        preporuceni_smbk = SMBK_KATALOG[:3]

    # Odabir kombinovanog paketa (kure za 30 dana)
    paket = None
    if any(k in kontekst for k in ["ast", "alt", "ggt", "bilirubin", "jetr", "holesterol", "ldl", "triglicerid"]):
        paket = PAKETI_KURE["jetra_masnoce"]
    elif any(k in kontekst for k in ["crp", "leukocit", "sedimentacij", "imunit", "upal", "bubre", "urin"]):
        paket = PAKETI_KURE["imunitet_detoks"]
    elif odstupanja:
        paket = PAKETI_KURE["imunitet_detoks"]

    return recepti, jelovnik, preporuceni_smbk, paket


def analiziraj_nalaz(
    uneseni_parametri: Dict[str, float],
    pol: str,
    godine: int,
    simptomi: str = "",
    visina_cm: float = 0.0,
    tezina_kg: float = 0.0
) -> Dict[str, Any]:
    svi_rezultati = []
    odstupanja = []
    preporuke_ishrana = []
    preporuke_alternativa = []
    preporuke_proizvodi = []
    kljucne_reci_za_db = []

    for param, vrednost in uneseni_parametri.items():
        kratak = _kratak_naziv(param)
        opseg = dohvati_opseg(param, pol)
        if not opseg:
            svi_rezultati.append({
                "Parametar": kratak,
                "Vrednost": vrednost,
                "Ref. opseg": "Nema podatka",
                "Jedinica": "",
                "Status": "ℹ️ Bez ref. opsega"
            })
            continue

        min_v, max_v, jed = opseg
        if vrednost < min_v:
            status_kod = "sniženo"
            status_prikaz = "⬇️ SNIŽENO"
        elif vrednost > max_v:
            status_kod = "povišeno"
            status_prikaz = "⬆️ POVIŠENO"
        else:
            status_kod = "normalno"
            status_prikaz = "✅ U granicama"

        red = {
            "Parametar": kratak,
            "Vrednost": vrednost,
            "Ref. opseg": f"{min_v} - {max_v}",
            "Jedinica": jed,
            "Status": status_prikaz,
            "status_kod": status_kod
        }
        svi_rezultati.append(red)

        if status_kod in ["sniženo", "povišeno"]:
            odstupanja.append(red)
            kljucne_reci_za_db.append(kratak)

            for item in pretrazi_recnik_znanja(ishrana, param, status_kod):
                if item not in preporuke_ishrana:
                    preporuke_ishrana.append(f"**{kratak} ({status_kod}):** {item}")

            for item in pretrazi_recnik_znanja(alternativna_medicina, param, status_kod):
                if item not in preporuke_alternativa:
                    preporuke_alternativa.append(f"**{kratak} ({status_kod}):** {item}")

            for item in pretrazi_recnik_znanja(prirodni_proizvodi, param, status_kod):
                if item not in preporuke_proizvodi:
                    preporuke_proizvodi.append(f"**{kratak} ({status_kod}):** {item}")

    sqlite_dodaci = dohvati_preporuke_iz_sqlite(kljucne_reci_za_db)
    indeksi = izracunaj_zdravstvene_indekse(uneseni_parametri, pol, godine, visina_cm, tezina_kg)
    upozorenja_lekovi = proveri_interakcije_lekova(simptomi)
    recepti_bilje, jelovnik_7_dana, preporuceni_smbk, paket_kura = izdvoji_recepte_jelovnik_i_proizvode(odstupanja, simptomi)
    ai_tumacenje = generisi_ai_tumacenje(odstupanja, svi_rezultati, pol, godine, simptomi)
    datum_kontrole = (datetime.now() + timedelta(days=35)).strftime("%d.%m.%Y.")

    return {
        "svi_rezultati": svi_rezultati,
        "odstupanja": odstupanja,
        "indeksi": indeksi,
        "upozorenja_lekovi": upozorenja_lekovi,
        "ishrana": preporuke_ishrana,
        "jelovnik_7_dana": jelovnik_7_dana,
        "alternativa": preporuke_alternativa,
        "recepti_bilje": recepti_bilje,
        "proizvodi": preporuke_proizvodi,
        "preporuceni_smbk": preporuceni_smbk,
        "paket_kura": paket_kura,
        "katalog_smbk": SMBK_KATALOG,
        "sqlite_dodaci": sqlite_dodaci,
        "ai_tumacenje": ai_tumacenje,
        "datum_kontrole": datum_kontrole
    }


def generisi_ai_tumacenje(
    odstupanja: List[Dict[str, Any]],
    svi_rezultati: List[Dict[str, Any]],
    pol: str,
    godine: int,
    simptomi: str
) -> str:
    if not svi_rezultati:
        return "Niste uneli nijedan laboratorijski parametar za analizu."

    if not odstupanja:
        return (
            "### 🌟 Odličan nalaz!\n"
            "Svi uneti laboratorijski parametri nalaze se u referentnim granicama za vaš pol i uzrast. "
            "Preporučuje se održavanje dosadašnjih zdravih navika, redovna hidratacija, umerena fizička aktivnost "
            "i preventivna kontrola krvne slike i urina jednom godišnje."
        )

    api_key = os.getenv("OPENAI_API_KEY", "").strip()
    opis_odstupanja = "\n".join(
        f"- {o['Parametar']}: {o['Vrednost']} {o['Jedinica']} (referentno: {o['Ref. opseg']}) -> {o['status_kod'].upper()}"
        for o in odstupanja
    )

    if api_key and api_key.startswith("sk-"):
        try:
            from openai import OpenAI
            client = OpenAI(api_key=api_key)
            prompt = (
                f"Ti si stručni konsultant za integrativnu medicinu, kliničku biohemiju i fitoterapiju.\n"
                f"Pacijent: pol={pol}, godine={godine}, simptomi/terapija='{simptomi or 'nije navedeno'}'.\n"
                f"Odstupanja u laboratorijskom nalazu:\n{opis_odstupanja}\n\n"
                f"Napiši jasno, stručno i empatično tumačenje na srpskom jeziku podeljeno u 4 celine:\n"
                f"1. **Šta ovi rezultati znače u praksi**.\n"
                f"2. **Mogući uzroci odstupanja**.\n"
                f"3. **Konkretan plan akcije i lečenja**.\n"
                f"4. **Prirodna podrška i životne navike**."
            )
            response = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.4,
                max_tokens=1100
            )
            return response.choices[0].message.content
        except Exception:
            pass

    blokovi = ["### 🧠 Stručna procena i tumačenje odstupanja\n"]
    imena = {o["Parametar"].lower(): o["status_kod"] for o in odstupanja}

    if any(k in imena for k in ["gvožđe", "hemoglobin", "eritrociti", "feritin"]):
        blokovi.append(
            "**1. Krvna slika i status gvožđa:** Primećeno je odstupanje parametara povezanih sa prenosom kiseonika i rezervama gvožđa. "
            "Preporučuje se provera feritina, TIBC/UIBC i vitamina B12, uz ishranu bogatu gvožđem (kopriva, cvekla, spanać) uz vitamin C."
        )

    if any(k in imena for k in ["glukoza", "hba1c", "insulin"]):
        blokovi.append(
            "**2. Metabolizam šećera:** Odstupanje glukoze ili HbA1c zahteva smanjenje prostih šećera i belog brašna, šetnju nakon obroka "
            "i biljke za regulaciju glikemije (cimet, list duda, piskavica), uz konsultaciju sa lekarom."
        )

    if any(k in imena for k in ["holesterol", "ldl", "hdl", "trigliceridi"]):
        blokovi.append(
            "**3. Lipidni status:** Poremećaj masnoća u krvi zahteva izbacivanje trans-masti i pržene hrane, više omega-3 masnih kiselina, "
            "beli luk, laneno seme i preparate na bazi artičoke ili sikavice."
        )

    if any(k in imena for k in ["ast", "alt", "ggt", "ukupni bilirubin"]):
        blokovi.append(
            "**4. Funkcija jetre i žučnih puteva:** Povišeni jetreni enzimi ukazuju na opterećenje jetre; izbacite alkohol i tešku hranu, "
            "a razmotrite sikavicu (silimarin), maslačak i surutku uz ultrazvuk abdomena."
        )

    if any(k in imena for k in ["urea", "kreatinin", "mokraćna kiselina"]) or any("urin" in k for k in imena):
        blokovi.append(
            "**5. Bubrezi i urinarni trakt:** Odstupanja zahtevaju pojačan unos vode, smanjenje soli i purina (kod povišene mokraćne kiseline), "
            "kao i biljne čajeve i prirodni sok breze (brezin sok)."
        )

    if any(k in imena for k in ["crp", "leukociti", "sedimentacija"]):
        blokovi.append(
            "**6. Zapaljenski markeri:** Povišeni leukociti, CRP ili sedimentacija ukazuju na upalni proces; potreban je lekarski pregled "
            "i prirodna podrška imunitetu (npr. tinktura veselke)."
        )

    if len(blokovi) == 1:
        blokovi.append(
            "Uočena su odstupanja od referentnih vrednosti. Preporučuje se ponavljanje analize uz ciljanu ishranu i prirodne preparate."
        )

    blokovi.append(
        "\n**📋 Predlog sledećih koraka:**\n"
        "- Konsultujte izabranog lekara radi kliničke procene.\n"
        "- Primenjujte predloženu ishranu, biljne recepte i prirodne preparate uz praćenje nalaza."
    )

    return "\n\n".join(blokovi)


def generisi_pdf_izvestaj(
    ime_pacijenta: str,
    pol: str,
    godine: int,
    rezultat_analize: Dict[str, Any]
) -> bytes:
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=36, leftMargin=36, topMargin=36, bottomMargin=36)
    styles = getSampleStyleSheet()

    font_name = "Helvetica"
    for candidate in [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "C:\\Windows\\Fonts\\arial.ttf",
        "DejaVuSans.ttf"
    ]:
        if os.path.exists(candidate):
            try:
                pdfmetrics.registerFont(TTFont("CustomSR", candidate))
                font_name = "CustomSR"
                break
            except Exception:
                pass

    title_style = ParagraphStyle("TitleSR", parent=styles["Heading1"], fontName=font_name, fontSize=16, textColor=colors.HexColor("#1B5E20"))
    h2_style = ParagraphStyle("H2SR", parent=styles["Heading2"], fontName=font_name, fontSize=12, textColor=colors.HexColor("#2E7D32"), spaceBefore=10)
    body_style = ParagraphStyle("BodySR", parent=styles["Normal"], fontName=font_name, fontSize=9.5, leading=13)

    story = []
    datum = datetime.now().strftime("%d.%m.%Y. %H:%M")

    story.append(Paragraph("ANALIZA ZDRAVLJA – Kompletni laboratorijski i holistički izveštaj", title_style))
    story.append(Spacer(1, 6))
    story.append(Paragraph(
        f"<b>Korisnik:</b> {ime_pacijenta or 'Anonimni korisnik'} | <b>Pol:</b> {pol} | <b>Godine:</b> {godine} | "
        f"<b>Datum:</b> {datum} | <b>Predlog kontrole:</b> {rezultat_analize.get('datum_kontrole', '')}",
        body_style
    ))
    story.append(Spacer(1, 12))

    story.append(Paragraph("1. Pregled unetih laboratorijskih parametara", h2_style))
    tabela_podaci = [["Parametar", "Vrednost", "Ref. opseg", "Jedinica", "Status"]]
    for r in rezultat_analize["svi_rezultati"]:
        status_clean = r["Status"].replace("✅ ", "").replace("⬆️ ", "").replace("⬇️ ", "").replace("ℹ️ ", "")
        tabela_podaci.append([
            str(r["Parametar"]),
            str(r["Vrednost"]),
            str(r["Ref. opseg"]),
            str(r["Jedinica"]),
            status_clean
        ])

    t = Table(tabela_podaci, colWidths=[150, 65, 95, 70, 110])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#2E7D32")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, -1), font_name),
        ("FONTSIZE", (0, 0), (-1, -1), 8.5),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.whitesmoke, colors.white]),
        ("PADDING", (0, 0), (-1, -1), 5),
    ]))
    story.append(t)
    story.append(Spacer(1, 10))

    if rezultat_analize.get("indeksi"):
        story.append(Paragraph("2. Izračunati klinički i zdravstveni indeksi", h2_style))
        for idx_item in rezultat_analize["indeksi"]:
            clean_t = idx_item["Tumačenje"].replace("✅ ", "").replace("⚠️ ", "").replace("⬆️ ", "").replace("⬇️ ", "").replace("ℹ️ ", "")
            story.append(Paragraph(f"• <b>{idx_item['Indeks']}:</b> {idx_item['Vrednost']} (ref: {idx_item['Referentno']}) – {clean_t}", body_style))
        story.append(Spacer(1, 8))

    if rezultat_analize.get("upozorenja_lekovi"):
        story.append(Paragraph("Važna upozorenja o interakcijama sa terapijom", h2_style))
        for up in rezultat_analize["upozorenja_lekovi"]:
            story.append(Paragraph("• " + up.replace("**", ""), body_style))
        story.append(Spacer(1, 8))

    story.append(Paragraph("3. Stručno tumačenje i predlog akcije", h2_style))
    clean_ai = rezultat_analize["ai_tumacenje"].replace("### ", "").replace("**", "")
    for paragraf in clean_ai.split("\n\n"):
        if paragraf.strip():
            story.append(Paragraph(paragraf.replace("\n", "<br/>"), body_style))
            story.append(Spacer(1, 6))

    if rezultat_analize["ishrana"]:
        story.append(Paragraph("4. Preporuke za ishranu", h2_style))
        for item in rezultat_analize["ishrana"]:
            story.append(Paragraph("• " + item.replace("**", ""), body_style))

    jelovnik = rezultat_analize.get("jelovnik_7_dana")
    if jelovnik:
        story.append(Paragraph(f"5. {jelovnik['naslov']}", h2_style))
        j_tabela = [["Dan", "Doručak", "Ručak", "Večera"]]
        for dan, dor, ruc, vec in jelovnik["dani"]:
            j_tabela.append([dan, dor, ruc, vec])
        jt = Table(j_tabela, colWidths=[65, 140, 150, 135])
        jt.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#388E3C")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, -1), font_name),
            ("FONTSIZE", (0, 0), (-1, -1), 7.5),
            ("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.whitesmoke, colors.white]),
            ("PADDING", (0, 0), (-1, -1), 4),
        ]))
        story.append(jt)
        story.append(Spacer(1, 8))

    if rezultat_analize.get("recepti_bilje") or rezultat_analize["alternativa"]:
        story.append(Paragraph("6. Lekovito bilje i recepti", h2_style))
        for item in rezultat_analize.get("recepti_bilje", []):
            story.append(Paragraph("• " + item.replace("**", ""), body_style))
        for item in rezultat_analize["alternativa"]:
            story.append(Paragraph("• " + item.replace("**", ""), body_style))

    if rezultat_analize.get("preporuceni_smbk"):
        story.append(Paragraph("7. Preporučeni prirodni proizvodi – Bašta prirode / SMBK", h2_style))
        for p in rezultat_analize["preporuceni_smbk"]:
            story.append(Paragraph(f"• <b>{p['naziv']}</b> ({p['cena']}): {p['indikacija']} – {p['link']}", body_style))
        paket = rezultat_analize.get("paket_kura")
        if paket:
            story.append(Spacer(1, 4))
            story.append(Paragraph(
                f"<b>Preporučena kura (30 dana):</b> {paket['naziv']} ({paket['sastav']}) – Promo kod: <b>{paket['promo_kod']}</b>",
                body_style
            ))

    story.append(Spacer(1, 14))
    story.append(Paragraph(
        "<b>Bašta prirode / SMBK</b> | Web: www.smbk.rs | Tel: 063/252-441 | Email: draganipriroda@gmail.com<br/>"
        "<i>Napomena: Ovaj izveštaj je informativnog i edukativnog karaktera i ne zamenjuje pregled lekara niti zvaničnu medicinsku dijagnozu.</i>",
        body_style
    ))

    doc.build(story)
    pdf_bytes = buffer.getvalue()
    buffer.close()
    return pdf_bytes
