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

# Učitavanje .env fajla ako postoji
load_dotenv()

# Uvoz postojećih baza znanja
from referentne_vrednosti import referentne_vrednosti
from ishrana import ishrana
from alternativna_medicina import alternativna_medicina
from prirodni_proizvodi import prirodni_proizvodi

DB_PATH = os.path.join(os.path.dirname(__file__), "natural_remedies.db")


# ---------------------------------------------------------
# 1. KATEGORIZACIJA PARAMETARA ZA PREGLEDAN WEB UNOS
# ---------------------------------------------------------
KATEGORIJE_PARAMETARA = {
    "🩸 Kompletna krvna slika (KKS)": [
        "Eritrociti", "Hemoglobin", "Hematokrit", "MCV", "MCH", "MCHC", "RDW",
        "Leukociti", "Neutrofili", "Limfociti", "Monociti", "Eozinofili", "Bazofili",
        "Trombociti", "MPV", "Sedimentacija"
    ],
    "🧪 Biohemija, šećer i lipidi": [
        "Glukoza", "HbA1c", "Insulin", "Holesterol", "HDL", "LDL", "Trigliceridi",
        "Ukupni proteini", "Albumin", "CRP", "Fibrinogen", "Gvožđe", "Feritin", "TIBC", "UIBC"
    ],
    "🫀 Jetra, bubrezi i pankreas": [
        "AST", "ALT", "GGT", "Alkalna fosfataza", "Ukupni bilirubin", "Direktni bilirubin",
        "Urea", "Kreatinin", "Mokraćna kiselina", "Amilaza", "Lipaza", "LDH", "CK"
    ],
    "⚡ Elektroliti, vitamini i hormoni": [
        "Natrijum", "Kalijum", "Hloridi", "Kalcijum", "Magnezijum", "Fosfor", "Cink",
        "Vitamin D", "Vitamin B12", "Folna kiselina", "TSH", "FT3", "FT4"
    ],
    "💧 Analiza mokraće (Urin)": [
        "Specifična težina urina", "pH urina", "Proteini u urinu", "Glukoza u urinu",
        "Ketoni u urinu", "Bilirubin u urinu", "Urobilinogen", "Nitriti u urinu",
        "Leukociti u urinu", "Eritrociti u urinu", "Bakterije u urinu", "Sluz u urinu", "Kristali u urinu"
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
    "hba1c": "HbA1c", "glikozilirani hemoglobin": "HbA1c",
    "chol": "Holesterol", "holesterol": "Holesterol", "ukupni holesterol": "Holesterol",
    "hdl": "HDL", "hdl holesterol": "HDL",
    "ldl": "LDL", "ldl holesterol": "LDL",
    "tg": "Trigliceridi", "trig": "Trigliceridi", "trigliceridi": "Trigliceridi",
    "fe": "Gvožđe", "gvozdje": "Gvožđe", "gvožđe": "Gvožđe", "sideremija": "Gvožđe",
    "ferritin": "Feritin", "feritin": "Feritin",
    "crp": "CRP", "c-reaktivni protein": "CRP",
    "ast": "AST", "sgot": "AST",
    "alt": "ALT", "sgpt": "ALT",
    "ggt": "GGT", "gama gt": "GGT",
    "alp": "Alkalna fosfataza", "alkalna fosfataza": "Alkalna fosfataza",
    "bil": "Ukupni bilirubin", "bilirubin ukupni": "Ukupni bilirubin", "ukupni bilirubin": "Ukupni bilirubin",
    "urea": "Urea",
    "crea": "Kreatinin", "kreatinin": "Kreatinin",
    "ua": "Mokraćna kiselina", "acidum uricum": "Mokraćna kiselina", "mokracna kiselina": "Mokraćna kiselina",
    "na": "Natrijum", "natrijum": "Natrijum",
    "k": "Kalijum", "kalijum": "Kalijum",
    "ca": "Kalcijum", "kalcijum": "Kalcijum",
    "mg": "Magnezijum", "magnezijum": "Magnezijum",
    "vit d": "Vitamin D", "vitamin d": "Vitamin D", "25-oh vitamin d": "Vitamin D",
    "vit b12": "Vitamin B12", "vitamin b12": "Vitamin B12",
    "tsh": "TSH", "ft3": "FT3", "ft4": "FT4",
    "ph": "pH urina", "specifična težina": "Specifična težina urina", "specificna tezina": "Specifična težina urina"
}


def grupisi_sve_parametre() -> Dict[str, List[str]]:
    """Spaja sve parametre iz referentne_vrednosti.py u uredne kategorije."""
    svi_kljucevi = list(referentne_vrednosti.keys())
    rezultat = {kat: [] for kat in KATEGORIJE_PARAMETARA}
    ostali = []

    for param in svi_kljucevi:
        dodat = False
        for kat, lista in KATEGORIJE_PARAMETARA.items():
            if any(p.lower() == param.lower() for p in lista):
                rezultat[kat].append(param)
                dodat = True
                break
        if not dodat:
            ostali.append(param)

    if ostali:
        rezultat["📋 Ostali laboratorijski parametri"] = ostali

    return {k: v for k, v in rezultat.items() if v}


# ---------------------------------------------------------
# 2. ČITANJE REFERENTNIH VREDNOSTI (ISPRAVLJEN BUG SA POLOM)
# ---------------------------------------------------------
def dohvati_opseg(parametar: str, pol: str) -> Optional[Tuple[float, float, str]]:
    """Vraća (min_val, max_val, jedinica) za dati parametar i pol ('muškarac' ili 'žena')."""
    if parametar not in referentne_vrednosti:
        return None

    podatak = referentne_vrednosti[parametar]
    pol_norm = "muškarac" if pol.lower() in ["muškarac", "muskarac", "male", "m"] else "žena"

    if isinstance(podatak, dict):
        if pol_norm in podatak:
            opseg = podatak[pol_norm]
        elif "male" in podatak and pol_norm == "muškarac":
            opseg = podatak["male"]
        elif "female" in podatak and pol_norm == "žena":
            opseg = podatak["female"]
        elif "min" in podatak and "max" in podatak:
            opseg = podatak
        else:
            prvi_kljuc = next(iter(podatak))
            opseg = podatak[prvi_kljuc] if isinstance(podatak[prvi_kljuc], dict) else podatak

        if isinstance(opseg, dict):
            min_v = opseg.get("min", opseg.get("donja", 0.0))
            max_v = opseg.get("max", opseg.get("gornja", 999999.0))
            jed = opseg.get("jedinica", podatak.get("jedinica", ""))
            return (float(min_v), float(max_v), str(jed))
        elif isinstance(opseg, (list, tuple)) and len(opseg) >= 2:
            jed = podatak.get("jedinica", "")
            return (float(opseg[0]), float(opseg[1]), str(jed))

    elif isinstance(podatak, (list, tuple)) and len(podatak) >= 2:
        jed = podatak[2] if len(podatak) > 2 else ""
        return (float(podatak[0]), float(podatak[1]), str(jed))

    return None


# ---------------------------------------------------------
# 3. OCR I PDF EKSTRAKCIJA LABORATORIJSKIH NALAZA
# ---------------------------------------------------------
def obradi_sliku_za_ocr(image: Image.Image) -> Image.Image:
    """Poboljšava kontrast i oštrinu slike pre OCR prepoznavanja."""
    gray = ImageOps.grayscale(image)
    enhancer = ImageEnhance.Contrast(gray)
    gray = enhancer.enhance(2.0)
    return gray


def ekstraktuj_tekst_iz_fajla(file_bytes: bytes, filename: str) -> str:
    """Izvlači sirovi tekst iz PDF dokumenta ili fotografije nalaza."""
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
    """Pametno prepoznaje nazive parametara i njihove numeričke vrednosti iz teksta nalaza."""
    pronadjeni: Dict[str, float] = {}
    linije = tekst.splitlines()

    mapa_naziva: Dict[str, str] = {}
    for k in referentne_vrednosti.keys():
        mapa_naziva[k.lower()] = k
    for sin, kanonski in SINONIMI_PARAMETARA.items():
        if kanonski in referentne_vrednosti:
            mapa_naziva[sin.lower()] = kanonski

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
                    raw_num = broj_match.group(1).replace(",", ".")
                    try:
                        val = float(raw_num)
                        kanonski_naziv = mapa_naziva[kljuc]
                        if kanonski_naziv not in pronadjeni:
                            pronadjeni[kanonski_naziv] = val
                        break
                    except ValueError:
                        continue

    return pronadjeni


# ---------------------------------------------------------
# 4. POVEZIVANJE SA SQLITE BAZOM I PRIRODNIM PREPORUKAMA
# ---------------------------------------------------------
def dohvati_preporuke_iz_sqlite(kljucne_reci: List[str]) -> List[Dict[str, str]]:
    """Pretražuje natural_remedies.db bez duplikata."""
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
    """Fleksibilno izvlači preporuke iz ishrana.py, alternativna_medicina.py i prirodni_proizvodi.py."""
    pronadjeno = []
    p_low = parametar.lower()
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


# ---------------------------------------------------------
# 5. GLAVNA ANALIZA REZULTATA I AI TUMAČENJE
# ---------------------------------------------------------
def analiziraj_nalaz(
    uneseni_parametri: Dict[str, float],
    pol: str,
    godine: int,
    simptomi: str = ""
) -> Dict[str, Any]:
    """Sprovodi kompletnu procenu parametara, izdvaja odstupanja i povezuje preporuke."""
    svi_rezultati = []
    odstupanja = []
    preporuke_ishrana = []
    preporuke_alternativa = []
    preporuke_proizvodi = []
    kljucne_reci_za_db = []

    for param, vrednost in uneseni_parametri.items():
        opseg = dohvati_opseg(param, pol)
        if not opseg:
            svi_rezultati.append({
                "Parametar": param,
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
            "Parametar": param,
            "Vrednost": vrednost,
            "Ref. opseg": f"{min_v} - {max_v}",
            "Jedinica": jed,
            "Status": status_prikaz,
            "status_kod": status_kod
        }
        svi_rezultati.append(red)

        if status_kod in ["sniženo", "povišeno"]:
            odstupanja.append(red)
            kljucne_reci_za_db.append(param)

            for item in pretrazi_recnik_znanja(ishrana, param, status_kod):
                if item not in preporuke_ishrana:
                    preporuke_ishrana.append(f"**{param} ({status_kod}):** {item}")

            for item in pretrazi_recnik_znanja(alternativna_medicina, param, status_kod):
                if item not in preporuke_alternativa:
                    preporuke_alternativa.append(f"**{param} ({status_kod}):** {item}")

            for item in pretrazi_recnik_znanja(prirodni_proizvodi, param, status_kod):
                if item not in preporuke_proizvodi:
                    preporuke_proizvodi.append(f"**{param} ({status_kod}):** {item}")

    sqlite_dodaci = dohvati_preporuke_iz_sqlite(kljucne_reci_za_db)
    ai_tumacenje = generisi_ai_tumacenje(odstupanja, svi_rezultati, pol, godine, simptomi)

    return {
        "svi_rezultati": svi_rezultati,
        "odstupanja": odstupanja,
        "ishrana": preporuke_ishrana,
        "alternativa": preporuke_alternativa,
        "proizvodi": preporuke_proizvodi,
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
    """Generiše detaljno medicinsko-holističko tumačenje i plan akcije."""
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
                f"1. **Šta ovi rezultati znače u praksi** (poveži parametre ako čine celinu).\n"
                f"2. **Mogući uzroci odstupanja**.\n"
                f"3. **Konkretan plan akcije i lečenja** (kada se javiti lekaru, koje dodatne analize uraditi).\n"
                f"4. **Prirodna podrška i životne navike** (ishrana, čajevi, biljni preparati)."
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
            "Ovo često ukazuje na sideropenijsku anemiju ili iscrpljene depoe feritina. Preporučuje se provera feritina, TIBC/UIBC i vitamina B12, "
            "uz ishranu bogatu gvožđem (kopriva, cvekla, spanać, džigerica) u kombinaciji sa vitaminom C radi bolje apsorpcije."
        )

    if any(k in imena for k in ["glukoza", "hba1c", "insulin"]):
        blokovi.append(
            "**2. Metabolizam šećera:** Odstupanje glukoze ili HbA1c zahteva pažnju. Kod povišenih vrednosti savetuje se smanjenje prostih šećera "
            "i belog brašna, uvođenje šetnje od 30 minuta nakon obroka i korišćenje biljaka koje regulišu glikemiju (cimet, list duda, piskavica, čičoka). "
            "Obavezno uraditi OGTT test ili konsultovati endokrinologa."
        )

    if any(k in imena for k in ["holesterol", "ldl", "hdl", "trigliceridi"]):
        blokovi.append(
            "**3. Lipidni status (masnoće u krvi):** Poremećaj odnosa dobrog (HDL) i lošeg (LDL) holesterola ili triglicerida povećava rizik za krvne sudove. "
            "Preporučuje se izbacivanje trans-masti i pržene hrane, povećanje unosa omega-3 masnih kiselina, belog luka, lanenog semena i preparata na bazi artičoke ili sikavice."
        )

    if any(k in imena for k in ["ast", "alt", "ggt", "ukupni bilirubin"]):
        blokovi.append(
            "**4. Funkcija jetre i žučnih puteva:** Povišeni jetreni enzimi ukazuju na opterećenje ili regeneraciju ćelija jetre (masna jetra, lekovi, ishrana). "
            "Ključno je izbaciti alkohol, gazirane napitke i tešku hranu, a uvesti silimarin (sikavica), maslačak i surutku, uz ultrazvuk abdomena."
        )

    if any(k in imena for k in ["urea", "kreatinin", "mokraćna kiselina"]) or any("urin" in k for k in imena):
        blokovi.append(
            "**5. Bubrezi i urinarni trakt:** Odstupanja u bubrežnim parametrima ili urinu zahtevaju pojačan unos čiste vode (2–2.5L dnevno), "
            "smanjenje unosa soli i crvenog mesa (posebno kod povišene mokraćne kiseline), kao i biljne čajeve (uva, brusnica, kukuruzna svila, breza)."
        )

    if any(k in imena for k in ["crp", "leukociti", "sedimentacija"]):
        blokovi.append(
            "**6. Zapaljenski markeri:** Povišeni leukociti, CRP ili sedimentacija ukazuju na akutni ili hronični upalni proces u organizmu "
            "(bakterijska ili virusna infekcija). Neophodan je pregled lekara radi utvrđivanja žarišta upale."
        )

    if len(blokovi) == 1:
        blokovi.append(
            "Uočena su pojedinačna odstupanja od referentnih vrednosti. Preporučuje se ponavljanje analize za 2–4 nedelje uz primenu "
            "ciljane ishrane i prirodnih preparata navedenih u nastavku izveštaja."
        )

    blokovi.append(
        "\n**📋 Predlog sledećih koraka:**\n"
        "- Ponesite ovaj izveštaj izabranom lekaru radi kliničkog pregleda.\n"
        "- Primenjujte predloženi režim ishrane i prirodne preparate u trajanju od 30 dana.\n"
        "- Ponovite ciljane laboratorijske analize nakon sprovedene terapije radi praćenja napretka."
    )

    return "\n\n".join(blokovi)


# ---------------------------------------------------------
# 6. GENERISANJE PROFESIONALNOG PDF IZVEŠTAJA
# ---------------------------------------------------------
def generisi_pdf_izvestaj(
    ime_pacijenta: str,
    pol: str,
    godine: int,
    rezultat_analize: Dict[str, Any]
) -> bytes:
    """Kreira PDF dokument spreman za preuzimanje sa veb stranice."""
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

    if rezultat_analize["alternativa"] or rezultat_analize["proizvodi"]:
        story.append(Paragraph("4. Prirodna medicina i biljni preparati", h2_style))
        for item in (rezultat_analize["alternativa"] + rezultat_analize["proizvodi"]):
            story.append(Paragraph("• " + item.replace("**", ""), body_style))

    story.append(Spacer(1, 14))
    story.append(Paragraph(
        "<i>Napomena: Ovaj izveštaj je informativnog i edukativnog karaktera i ne zamenjuje pregled lekara niti zvaničnu medicinsku dijagnozu.</i>",
        body_style
    ))

    doc.build(story)
    pdf_bytes = buffer.getvalue()
    buffer.close()
    return pdf_bytes
