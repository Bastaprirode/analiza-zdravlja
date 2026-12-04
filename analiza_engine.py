import os
import re
import io
import sqlite3
from datetime import datetime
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

# Katalog vaših ključnih proizvoda sa smbk.rs radi ciljane preporuke i promocije
SMBK_KATALOG = [
    {
        "naziv": "Brezin sok (prirodni sok breze)",
        "kljucne_rec": ["brez", "bubre", "urin", "mokrać", "detoks", "zglob", "reuma", "tečnost", "otok"],
        "indikacija": "Prirodna podrška detoksikaciji organizma, funkciji bubrega i urinarnog trakta, izbacivanju viška tečnosti i opštoj vitalnosti.",
        "upotreba": "Pije se svež/ohlađen u manjim dnevnim dozama prema preporuci na pakovanju, u okviru kurativnog režima.",
        "link": "https://www.smbk.rs",
        "oznaka": "Bašta prirode • smbk.rs"
    },
    {
        "naziv": "Tinktura sikavice (Silybum marianum)",
        "kljucne_rec": ["ast", "alt", "ggt", "bilirubin", "jetr", "holesterol", "ldl", "triglicerid", "masnoć"],
        "indikacija": "Ciljana biljna podrška za regeneraciju i zaštitu ćelija jetre, žučnih puteva i regulaciju lipidnog profila.",
        "upotreba": "Uzima se razblažena u malo vode ili čaja pre obroka, uz ishranu rasterećenu masnoća i alkohola.",
        "link": "https://www.smbk.rs",
        "oznaka": "Bašta prirode • smbk.rs"
    },
    {
        "naziv": "Tinktura veselke (Phallus impudicus)",
        "kljucne_rec": ["imunit", "crp", "leukocit", "sedimentacij", "upal", "vitalnost", "oporavak", "zglob"],
        "indikacija": "Prirodni biljno-gljivni preparat za jačanje otpornosti organizma, smirivanje zapaljenskih procesa i oporavak.",
        "upotreba": "Koristi se u kapi-režimu prema uputstvu uz redovan unos tečnosti i uravnoteženu ishranu.",
        "link": "https://www.smbk.rs",
        "oznaka": "Bašta prirode • smbk.rs"
    },
    {
        "naziv": "SMBK prirodni preparati i kućna/poljoprivredna rešenja",
        "kljucne_rec": ["glukoz", "šećer", "gvožđ", "hemoglobin", "pritisak", "energij", "zdravlj"],
        "indikacija": "Kompletan asortiman prirodnih preparata i praktičnih rešenja iz radionice SMBK / Bašta prirode.",
        "upotreba": "Pogledajte aktuelnu ponudu direktno na sajtu smbk.rs ili nas kontaktirajte za savet.",
        "link": "https://www.smbk.rs",
        "oznaka": "SMBK • www.smbk.rs"
    }
]

# Dodatni praktični recepti za lekovito bilje i čajeve po oblastima odstupanja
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


def izdvoji_recepte_i_preporucene_proizvode(odstupanja: List[Dict[str, Any]], simptomi: str) -> Tuple[List[str], List[Dict[str, str]]]:
    """Na osnovu odstupanja i simptoma bira recepte od lekovitog bilja i proizvode sa smbk.rs."""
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

    # Odabir preporučenih proizvoda iz SMBK_KATALOG
    preporuceni_smbk = []
    for stavka in SMBK_KATALOG[:3]:
        if any(kw in kontekst for kw in stavka["kljucne_rec"]):
            preporuceni_smbk.append(stavka)

    # Ako nema specifičnog poklapanja, istakni prva tri glavna proizvoda (Brezin sok, Sikavica, Veselka)
    if not preporuceni_smbk:
        preporuceni_smbk = SMBK_KATALOG[:3]

    return recepti, preporuceni_smbk


def analiziraj_nalaz(
    uneseni_parametri: Dict[str, float],
    pol: str,
    godine: int,
    simptomi: str = ""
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
    recepti_bilje, preporuceni_smbk = izdvoji_recepte_i_preporucene_proizvode(odstupanja, simptomi)
    ai_tumacenje = generisi_ai_tumacenje(odstupanja, svi_rezultati, pol, godine, simptomi)

    return {
        "svi_rezultati": svi_rezultati,
        "odstupanja": odstupanja,
        "ishrana": preporuke_ishrana,
        "alternativa": preporuke_alternativa,
        "recepti_bilje": recepti_bilje,
        "proizvodi": preporuke_proizvodi,
        "preporuceni_smbk": preporuceni_smbk,
        "katalog_smbk": SMBK_KATALOG,
        "sqlite_dodaci": sqlite_dodaci,
        "ai_tumacenje": ai_tumacenje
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
                f"Pacijent: pol={pol}, godine={godine}, simptomi='{simptomi or 'nije navedeno'}'.\n"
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

    story.append(Paragraph("ANALIZA ZDRAVLJA – Laboratorijski i holistički izveštaj", title_style))
    story.append(Spacer(1, 6))
    story.append(Paragraph(f"<b>Korisnik:</b> {ime_pacijenta or 'Anonimni korisnik'} | <b>Pol:</b> {pol} | <b>Godine:</b> {godine} | <b>Datum:</b> {datum}", body_style))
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
    story.append(Spacer(1, 12))

    story.append(Paragraph("2. Stručno tumačenje i predlog akcije", h2_style))
    clean_ai = rezultat_analize["ai_tumacenje"].replace("### ", "").replace("**", "")
    for paragraf in clean_ai.split("\n\n"):
        if paragraf.strip():
            story.append(Paragraph(paragraf.replace("\n", "<br/>"), body_style))
            story.append(Spacer(1, 6))

    if rezultat_analize["ishrana"]:
        story.append(Paragraph("3. Preporuke za ishranu", h2_style))
        for item in rezultat_analize["ishrana"]:
            story.append(Paragraph("• " + item.replace("**", ""), body_style))

    if rezultat_analize.get("recepti_bilje") or rezultat_analize["alternativa"]:
        story.append(Paragraph("4. Lekovito bilje i recepti", h2_style))
        for item in rezultat_analize.get("recepti_bilje", []):
            story.append(Paragraph("• " + item.replace("**", ""), body_style))
        for item in rezultat_analize["alternativa"]:
            story.append(Paragraph("• " + item.replace("**", ""), body_style))

    if rezultat_analize["proizvodi"] or rezultat_analize.get("preporuceni_smbk"):
        story.append(Paragraph("5. Prirodni proizvodi – Bašta prirode / SMBK (www.smbk.rs)", h2_style))
        for p in rezultat_analize.get("preporuceni_smbk", []):
            story.append(Paragraph(f"• {p['naziv']}: {p['indikacija']} ({p['link']})", body_style))
        for item in rezultat_analize["proizvodi"]:
            story.append(Paragraph("• " + item.replace("**", ""), body_style))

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
