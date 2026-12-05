from datetime import datetime
import os
import pandas as pd
import streamlit as st

from lis_referentne_baze import (
    LIS_PARAMETRI_REF,
    LIS_KVALITATIVNI_URIN,
    normalizuj_naziv_parametra,
    dohvati_lis_opseg,
    grupisi_lis_parametre,
    formatiraj_ref_tekst,
    oceni_lis_vrednost,
)
from analiza_engine import (
    ekstraktuj_tekst_iz_fajla,
    parsiraj_parametre_iz_teksta,
    analiziraj_nalaz,
    uporedi_dva_nalaza,
    generisi_pdf_izvestaj,
    SMBK_KATALOG,
    SIMPTOMI_VODIC,
)
from informativne_smernice_baza import (
    PROSIRENE_SMERNICE_OBLASTI,
    odaberi_relevantne_smernice,
)

try:
    from vezbe_lokomotorni import (
        PROGRAMI_VEZBI,
        predlozi_program_po_simptomima,
        dohvati_program_vezbi,
    )
except Exception:
    PROGRAMI_VEZBI = {}

    def predlozi_program_po_simptomima(_simptomi: str):
        return None

    def dohvati_program_vezbi(_naziv: str):
        return None


try:
    from pro_nalozi import (
        PAKETI_PRO,
        dohvati_aktivni_nalog,
        status_pristupa_naloga,
        potrosi_jedan_pristup_za_analizu,
        prikazi_pro_nalog_i_pakete_ui,
        ucitaj_bazu_naloga,
        sacuvaj_bazu_naloga,
        kreiraj_nalog_ustanove,
        dodeli_paket_nalogu,
        dodeli_prilagodjeni_pristup,
        promeni_status_pristupa_korisnika,
        obrisi_nalog_korisnika,
        odobri_zahtev_za_uplatu,
        odbij_zahtev_za_uplatu,
        eksportuj_bazu_json,
        importuj_bazu_json,
        sacuvaj_logo_naloga,
        dohvati_logo_naloga,
        sacuvaj_posetu_i_analizu_pacijentu,
        pretrazi_pacijente_naloga,
        dohvati_pacijenta_naloga,
    )
except Exception:
    PAKETI_PRO = {
        "pojedinacna": {"naziv": "Pojedinačna analiza"},
        "mesecni": {"naziv": "Mesečni paket"},
        "godisnji": {"naziv": "Godišnji paket"},
    }

    def dohvati_aktivni_nalog():
        return {
            "email": "lokalni@ordinacija.rs",
            "naziv_ustanove": "Lokalna ustanova",
            "status_pristupa": "approved",
            "krediti": 999999,
            "ukupno_analiza": 0,
        }

    def status_pristupa_naloga(nalog):
        if not nalog:
            return {"aktivan": False, "opis": "Nema aktivnog naloga.", "pretplata_do_str": "-"}
        return {"aktivan": True, "opis": "Aktivan lokalni pristup", "pretplata_do_str": "-"}

    def potrosi_jedan_pristup_za_analizu(_email: str):
        return True, "Analiza evidentirana."

    def prikazi_pro_nalog_i_pakete_ui():
        return {}

    def ucitaj_bazu_naloga():
        return {"nalozi": {}, "zahtevi_uplata": []}

    def sacuvaj_bazu_naloga(_baza):
        return None

    def kreiraj_nalog_ustanove(**_kwargs):
        return False, "Modul pro_nalozi nije dostupan."

    def dodeli_paket_nalogu(_email: str, _paket: str, napomena: str = ""):
        return False, "Modul pro_nalozi nije dostupan."

    def dodeli_prilagodjeni_pristup(**_kwargs):
        return False, "Modul pro_nalozi nije dostupan."

    def promeni_status_pristupa_korisnika(_email: str, _status: str, napomena: str = ""):
        return False, "Modul pro_nalozi nije dostupan."

    def obrisi_nalog_korisnika(_email: str):
        return False, "Modul pro_nalozi nije dostupan."

    def odobri_zahtev_za_uplatu(_zahtev_id: str, napomena: str = ""):
        return False, "Modul pro_nalozi nije dostupan."

    def odbij_zahtev_za_uplatu(_zahtev_id: str, napomena: str = ""):
        return False, "Modul pro_nalozi nije dostupan."

    def eksportuj_bazu_json():
        return '{"nalozi": {}, "zahtevi_uplata": []}'

    def importuj_bazu_json(_s: str, zameni_postojece: bool = False):
        return False, "Modul pro_nalozi nije dostupan."

    def sacuvaj_logo_naloga(_email: str, _logo_bytes):
        return None

    def dohvati_logo_naloga(_email: str):
        return None

    def sacuvaj_posetu_i_analizu_pacijentu(**_kwargs):
        return False, "Modul pro_nalozi nije dostupan."

    def pretrazi_pacijente_naloga(_email: str, _upit: str = ""):
        return []

    def dohvati_pacijenta_naloga(_email: str, _pac_id: str):
        return None


st.set_page_config(
    page_title="ANALIZA ZDRAVLJA PRO – Sistem za laboratorije i ordinacije",
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
    .main-header {
        background: linear-gradient(90deg, #1B5E20 0%, #388E3C 100%);
        padding: 1.4rem 1.8rem;
        border-radius: 12px;
        color: white;
        margin-bottom: 1.2rem;
    }
    .main-header h1 {
        margin: 0;
        font-size: 1.9rem;
    }
    .main-header p {
        margin: 0.3rem 0 0 0;
        opacity: 0.94;
        font-size: 1rem;
    }
    .metric-card {
        background-color: #F1F8E9;
        border-left: 5px solid #2E7D32;
        padding: 1rem 1.2rem;
        border-radius: 8px;
        margin-bottom: 0.8rem;
        color: #1B2A1E;
    }
    .warning-card {
        background-color: #FFF8E1;
        border-left: 5px solid #F57C00;
        padding: 0.9rem 1.2rem;
        border-radius: 8px;
        margin-bottom: 0.8rem;
        color: #3E2723;
    }
    .danger-card {
        background-color: #FFEBEE;
        border-left: 5px solid #C62828;
        padding: 0.9rem 1.2rem;
        border-radius: 8px;
        margin-bottom: 0.8rem;
        color: #4E1111;
    }
    .promo-banner {
        background: linear-gradient(135deg, #E8F5E9 0%, #F1F8E9 100%);
        border: 1px solid #81C784;
        border-left: 6px solid #1B5E20;
        border-radius: 12px;
        padding: 1.3rem 1.5rem;
        margin-top: 1.5rem;
        margin-bottom: 1rem;
        color: #1B2A1E;
    }
    .product-box {
        background-color: #FFFFFF;
        border: 1px solid #C8E6C9;
        border-radius: 10px;
        padding: 1rem;
        height: 100%;
        color: #1B2A1E;
    }
    .paket-box {
        background-color: #E8F5E9;
        border: 2px dashed #2E7D32;
        border-radius: 10px;
        padding: 1rem 1.2rem;
        margin-top: 1rem;
        color: #1B2A1E;
    }
</style>
""", unsafe_allow_html=True)

if "ocr_vrednosti" not in st.session_state:
    st.session_state["ocr_vrednosti"] = {}
if "ocr_sirovi_tekst" not in st.session_state:
    st.session_state["ocr_sirovi_tekst"] = ""
if "pristup_otkljucan" not in st.session_state:
    st.session_state["pristup_otkljucan"] = False
if "istorija_analiza" not in st.session_state:
    st.session_state["istorija_analiza"] = []
if "admin_ulogovan" not in st.session_state:
    st.session_state["admin_ulogovan"] = False
if "ucitani_nalog_email" not in st.session_state:
    st.session_state["ucitani_nalog_email"] = ""
if "izabrani_pacijent_id" not in st.session_state:
    st.session_state["izabrani_pacijent_id"] = ""
if "poslednji_rezultat_analize" not in st.session_state:
    st.session_state["poslednji_rezultat_analize"] = None


def _dohvati_admin_lozinku() -> str:
    try:
        for klj in ("ADMIN_LOZINKA", "PRO_ADMIN_PIN"):
            if klj in st.secrets and str(st.secrets[klj]).strip():
                return str(st.secrets[klj]).strip()
    except Exception:
        pass
    return ""





def _gemini_ocr_iz_slike(file_bytes: bytes, filename: str, lis_nazivi: list) -> dict:
    """
    Poziva Gemini Vision REST API radi kompletnog i preciznog OCR očitanja
    svih redova laboratorijskog nalaza (hematologija, biohemija, urin itd.) i vraća
    {"tekst": "...", "parametri": {...}}.
    """
    api_key = ""
    try:
        for k_s in ("GEMINI_API_KEY", "GOOGLE_API_KEY"):
            if k_s in st.secrets and str(st.secrets[k_s]).strip():
                api_key = str(st.secrets[k_s]).strip()
                break
    except Exception:
        pass
    if not api_key:
        api_key = os.environ.get("GEMINI_API_KEY", "").strip() or os.environ.get("GOOGLE_API_KEY", "").strip()
    if not api_key:
        return {"tekst": "", "parametri": {}}

    ext = (filename or "").lower().rsplit(".", 1)[-1] if "." in (filename or "") else "jpg"
    mime_map = {
        "jpg": "image/jpeg",
        "jpeg": "image/jpeg",
        "png": "image/png",
        "webp": "image/webp",
        "pdf": "application/pdf",
    }
    mime_type = mime_map.get(ext, "image/jpeg")

    import base64 as _b64
    import json as _json
    import requests as _req

    b64_data = _b64.b64encode(file_bytes).decode("ascii")
    lista_str = ", ".join(str(x) for x in (lis_nazivi or []))
    prompt_txt = (
        "Ti si vrhunski medicinski OCR i laboratorijski asistent. Pažljivo pregledaj ceo dokument/sliku "
        "od vrha do dna i očitaj SVE laboratorijske parametre i njihove tačne numeričke vrednosti "
        "(kolona Rezultat / Vrednost, ignoriši referentne opsege i oznake L/H/niske/visoke osim kao pomoć pri čitanju decimale). "
        "Ne preskači nijedan redak iz hematologije, biohemije, koagulacije, hormona, elektrolita ili urina! "
        "Posebno pazi na decimale (npr. 9.5, 67.2, 6.37, 0.060, 3.81, 115, 0.36, 94.1, 3.7, 135, 18.6) i razlikuj % od # (apsolutni broj). "
        f"Kada je moguće, koristi tačne nazive iz ovog LIS spiska: [{lista_str}]. "
        "Takođe u polje 'tekst' prepiši sve očitane stavke red po red (Parametar: Vrednost). "
        "Odgovori ISKLJUČIVO validnim JSON objektom oblika:\n"
        '{"tekst": "Parametar 1: 9.5\nParametar 2: 115", "parametri": {"NazivParametra": 12.34}}'
    )

    payload = {
        "contents": [
            {
                "parts": [
                    {"text": prompt_txt},
                    {"inline_data": {"mime_type": mime_type, "data": b64_data}},
                ]
            }
        ],
        "generationConfig": {
            "temperature": 0.0,
            "responseMimeType": "application/json",
            "maxOutputTokens": 4096,
        },
    }

    for model_name in ("gemini-2.5-flash", "gemini-2.0-flash"):
        try:
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent?key={api_key}"
            resp = _req.post(url, json=payload, timeout=45)
            if resp.status_code != 200:
                continue
            data = resp.json()
            cands = data.get("candidates") or []
            if not cands:
                continue
            parts = ((cands[0].get("content") or {}).get("parts")) or []
            raw_txt = "".join(str(p.get("text", "")) for p in parts if isinstance(p, dict)).strip()
            if raw_txt.startswith("```"):
                raw_txt = raw_txt.strip("`").replace("json", "", 1).strip()
            parsed = _json.loads(raw_txt)
            if isinstance(parsed, dict):
                out_p = {}
                for k_p, v_p in (parsed.get("parametri") or {}).items():
                    try:
                        fv = float(str(v_p).replace(",", ".").strip())
                        if fv > 0:
                            kanon_naziv = normalizuj_naziv_parametra(str(k_p))
                            # Čuvamo 3 decimale ako je vrednost mala (npr. 0.060), inače 2 decimale
                            out_p[kanon_naziv] = round(fv, 3) if fv < 0.1 else round(fv, 2)
                    except Exception:
                        pass
                if out_p:
                    return {
                        "tekst": str(parsed.get("tekst") or "").strip(),
                        "parametri": out_p,
                    }
        except Exception:
            continue
    return {"tekst": "", "parametri": {}}


def _pripremi_tabelu_parametara_za_pdf(uneseni_params: dict, rezultat_dict: dict) -> list:
    redovi = []
    for p_naziv, p_val in (uneseni_params or {}).items():
        lis_info = dohvati_lis_opseg(p_naziv)
        ref_str = formatiraj_ref_tekst(p_naziv).replace("Ref: ", "")
        jed_str = lis_info[2] if lis_info and len(lis_info) > 2 else ""
        status_str = oceni_lis_vrednost(p_naziv, p_val)
        je_odstupanje = bool(status_str and status_str != "U referentnom opsegu")
        redovi.append({
            "parametar": p_naziv,
            "vrednost": f"{float(p_val):.2f}".rstrip("0").rstrip("."),
            "referentni_opseg": ref_str,
            "jedinica": jed_str,
            "status": status_str,
            "odstupanje": je_odstupanje,
        })
    return redovi


def _pdf_safe_str(txt: str) -> str:
    # ReportLab standardni Helvetica/Times fontovi koriste WinAnsiEncoding (latin-1),
    # dok DejaVuSans ako postoji na sistemu podržava pun UTF-8 (č, ć, š, ž, đ).
    return str(txt or "")


def _registruj_unicode_font() -> tuple:
    import os
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont

    kandidati = [
        ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "DejaVuSans"),
        ("/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf", "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf", "LiberationSans"),
        ("C:/Windows/Fonts/arial.ttf", "C:/Windows/Fonts/arialbd.ttf", "ArialCustom"),
    ]
    for reg_p, bold_p, fname in kandidati:
        if os.path.exists(reg_p) and os.path.exists(bold_p):
            try:
                if fname not in pdfmetrics.getRegisteredFontNames():
                    pdfmetrics.registerFont(TTFont(fname, reg_p))
                    pdfmetrics.registerFont(TTFont(f"{fname}-Bold", bold_p))
                return fname, f"{fname}-Bold", True
            except Exception:
                pass
    return "Helvetica", "Helvetica-Bold", False


def _pripremi_tekst_za_font(txt: str, ima_unicode: bool) -> str:
    s = str(txt or "")
    if not ima_unicode:
        repl = {
            "č": "c", "ć": "c", "š": "s", "ž": "z", "đ": "dj",
            "Č": "C", "Ć": "C", "Š": "S", "Ž": "Z", "Đ": "Dj",
            "–": "-", "—": "-", "…": "...", "“": '"', "”": '"', "’": "'",
        }
        for k, v in repl.items():
            s = s.replace(k, v)
        s = s.encode("latin-1", errors="replace").decode("latin-1")
    # Escape HTML znakova za ReportLab Paragraph
    s = s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    return s


def _generisi_pravi_pdf_sa_tabelom(
    ime_pacijenta: str,
    pol: str,
    godine: int,
    rezultat_analize: dict,
    tabela_parametara: list,
    simptomi: str = "",
    visina_cm=None,
    tezina_kg=None,
    podaci_ustanove: dict = None,
    napomena_lekara: str = "",
    dijagnoza: str = "",
    nalaz_misljenje: str = "",
    terapija_lekovi: str = "",
    opcije_izvestaja: dict = None,
) -> bytes:
    import io
    from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image
    from reportlab.lib.pagesizes import A4
    from reportlab.lib import colors
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_RIGHT

    opcije = opcije_izvestaja or {
        "samo_odstupanja": True,
        "kljucni_parametri": True,
        "indeksi": True,
        "ai_tumacenje": True,
        "detaljna_tumacenja": True,
        "ishrana_saveti": True,
        "jelovnik_7_dana": False,
        "bilje_i_preporuke": True,
        "suplementi_smernice": False,
    }

    font_reg, font_bold, ima_unicode = _registruj_unicode_font()
    T = lambda x: _pripremi_tekst_za_font(x, ima_unicode)

    ust = podaci_ustanove or {}
    naziv_u = (ust.get("naziv") or "ANALIZA ZDRAVLJA PRO").strip()
    adresa_u = (ust.get("adresa") or "").strip()
    tel_u = (ust.get("telefon") or "").strip()
    logo_bytes = ust.get("logo_bytes")

    buf = io.BytesIO()
    doc = SimpleDocTemplate(
        buf,
        pagesize=A4,
        leftMargin=34,
        rightMargin=34,
        topMargin=30,
        bottomMargin=32,
        title=f"Laboratorijski izvestaj - {ime_pacijenta or 'Pacijent'}",
    )
    avail_w = A4[0] - 68  # ~527 pt

    st_header_title = ParagraphStyle(
        "HeaderTitle",
        fontName=font_bold,
        fontSize=14,
        leading=17,
        textColor=colors.white,
    )
    st_header_sub = ParagraphStyle(
        "HeaderSub",
        fontName=font_reg,
        fontSize=8.5,
        leading=11,
        textColor=colors.HexColor("#E8F5E9"),
    )
    st_section = ParagraphStyle(
        "SectionTitle",
        fontName=font_bold,
        fontSize=11,
        leading=14,
        textColor=colors.HexColor("#1B5E20"),
        spaceBefore=8,
        spaceAfter=4,
    )
    st_body = ParagraphStyle(
        "BodyTextCustom",
        fontName=font_reg,
        fontSize=9,
        leading=12.5,
        textColor=colors.HexColor("#1E2421"),
    )
    st_body_bold = ParagraphStyle(
        "BodyBoldCustom",
        fontName=font_bold,
        fontSize=9,
        leading=12.5,
        textColor=colors.HexColor("#1B2A1E"),
    )
    st_small = ParagraphStyle(
        "SmallCustom",
        fontName=font_reg,
        fontSize=8,
        leading=10.5,
        textColor=colors.HexColor("#37474F"),
    )
    st_tbl_hdr = ParagraphStyle(
        "TblHdr",
        fontName=font_bold,
        fontSize=8.5,
        leading=10.5,
        textColor=colors.white,
    )
    st_tbl_cell = ParagraphStyle(
        "TblCell",
        fontName=font_reg,
        fontSize=8.3,
        leading=10.5,
        textColor=colors.HexColor("#1B2420"),
    )
    st_tbl_cell_red = ParagraphStyle(
        "TblCellRed",
        fontName=font_bold,
        fontSize=8.3,
        leading=10.5,
        textColor=colors.HexColor("#B71C1C"),
    )

    story = []

    # 1. ZAGLAVLJE USTANOVE (sa logom ako postoji)
    sub_parts = []
    if adresa_u:
        sub_parts.append(f"Adresa: {adresa_u}")
    if tel_u:
        sub_parts.append(f"Tel: {tel_u}")
    sub_parts.append(f"Datum izveštaja: {datetime.now().strftime('%d.%m.%Y. %H:%M')}")
    header_left = [
        Paragraph(T(naziv_u), st_header_title),
        Spacer(1, 2),
        Paragraph(T(" | ".join(sub_parts)), st_header_sub),
    ]

    if logo_bytes:
        try:
            img_obj = Image(io.BytesIO(logo_bytes))
            img_obj._restrictSize(78, 42)
            hdr_tbl = Table([[header_left, img_obj]], colWidths=[avail_w - 92, 92])
            hdr_tbl.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#1B5E20")),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("ALIGN", (1, 0), (1, 0), "RIGHT"),
                ("LEFTPADDING", (0, 0), (-1, -1), 10),
                ("RIGHTPADDING", (0, 0), (-1, -1), 10),
                ("TOPPADDING", (0, 0), (-1, -1), 8),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
            ]))
        except Exception:
            hdr_tbl = Table([[header_left]], colWidths=[avail_w])
            hdr_tbl.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#1B5E20")),
                ("LEFTPADDING", (0, 0), (-1, -1), 10),
                ("RIGHTPADDING", (0, 0), (-1, -1), 10),
                ("TOPPADDING", (0, 0), (-1, -1), 8),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
            ]))
    else:
        hdr_tbl = Table([[header_left]], colWidths=[avail_w])
        hdr_tbl.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#1B5E20")),
            ("LEFTPADDING", (0, 0), (-1, -1), 10),
            ("RIGHTPADDING", (0, 0), (-1, -1), 10),
            ("TOPPADDING", (0, 0), (-1, -1), 8),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
        ]))

    story.append(hdr_tbl)
    story.append(Spacer(1, 8))

    # 2. PODACI O PACIJENTU I SAŽETAK STATUSA
    pac_info_1 = f"<b>Pacijent:</b> {T(ime_pacijenta or 'Nije navedeno')} &nbsp;&nbsp;|&nbsp;&nbsp; <b>Pol:</b> {T(pol)} &nbsp;&nbsp;|&nbsp;&nbsp; <b>Godine:</b> {int(godine)}"
    if visina_cm:
        pac_info_1 += f" &nbsp;&nbsp;|&nbsp;&nbsp; <b>Visina:</b> {visina_cm} cm"
    if tezina_kg:
        pac_info_1 += f" &nbsp;&nbsp;|&nbsp;&nbsp; <b>Težina:</b> {tezina_kg} kg"
        if visina_cm and float(visina_cm) > 0:
            bmi_v = float(tezina_kg) / ((float(visina_cm) / 100.0) ** 2)
            pac_info_1 += f" (BMI: {bmi_v:.1f})"

    pac_rows = [[Paragraph(pac_info_1, st_body)]]
    if (simptomi or "").strip():
        pac_rows.append([Paragraph(f"<b>Tegobe / terapija:</b> {T(simptomi.strip())}", st_small)])

    odst_sve = [r for r in (tabela_parametara or []) if r.get("odstupanje")]
    kontrola_str = str((rezultat_analize or {}).get("datum_kontrole", "-")).strip()
    pac_rows.append([
        Paragraph(
            f"<b>Ukupno analizirano parametara:</b> {len(tabela_parametara or [])} &nbsp;&nbsp;|&nbsp;&nbsp; "
            f"<font color='#B71C1C'><b>Odstupanja od referentnih vrednosti: {len(odst_sve)}</b></font> &nbsp;&nbsp;|&nbsp;&nbsp; "
            f"<b>Predložena kontrola:</b> {T(kontrola_str)}",
            st_small,
        )
    ])

    pac_tbl = Table(pac_rows, colWidths=[avail_w])
    pac_tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#F1F8E9")),
        ("BOX", (0, 0), (-1, -1), 0.7, colors.HexColor("#A5D6A7")),
        ("INNERGRID", (0, 0), (-1, -1), 0.3, colors.HexColor("#DCEDC8")),
        ("LEFTPADDING", (0, 0), (-1, -1), 9),
        ("RIGHTPADDING", (0, 0), (-1, -1), 9),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]))
    story.append(pac_tbl)
    story.append(Spacer(1, 8))

    # 3. KLINIČKI IZVEŠTAJ ORDINACIJE / LABORATORIJE (Dijagnoza, Nalaz i mišljenje, Terapija i lekovi, Napomena)
    klinicki_blokovi = []
    if (dijagnoza or "").strip():
        dg_html = "<br/>".join(T(lin) for lin in str(dijagnoza).strip().splitlines() if lin.strip())
        klinicki_blokovi.append([Paragraph(f"<b>Dijagnoza (MKB / opis):</b> {dg_html}", st_body)])
    if (nalaz_misljenje or "").strip():
        nm_html = "<br/>".join(T(lin) for lin in str(nalaz_misljenje).strip().splitlines() if lin.strip())
        klinicki_blokovi.append([Paragraph(f"<b>Nalaz i mišljenje lekara / specijaliste:</b><br/>{nm_html}", st_body)])
    if (terapija_lekovi or "").strip():
        th_html = "<br/>".join(T(lin) for lin in str(terapija_lekovi).strip().splitlines() if lin.strip())
        klinicki_blokovi.append([Paragraph(f"<b>Data terapija i lekovi:</b><br/>{th_html}", st_body)])
    if (napomena_lekara or "").strip():
        nap_html = "<br/>".join(T(lin) for lin in str(napomena_lekara).strip().splitlines() if lin.strip())
        klinicki_blokovi.append([Paragraph(f"<b>Dodatna napomena lekara / laboranta:</b><br/>{nap_html}", st_body)])

    if klinicki_blokovi:
        nap_tbl = Table(klinicki_blokovi, colWidths=[avail_w])
        nap_tbl.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#FFFDE7")),
            ("BOX", (0, 0), (-1, -1), 0.8, colors.HexColor("#FBC02D")),
            ("INNERGRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#FFF59D")),
            ("LEFTPADDING", (0, 0), (-1, -1), 9),
            ("RIGHTPADDING", (0, 0), (-1, -1), 9),
            ("TOPPADDING", (0, 0), (-1, -1), 5),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ]))
        story.append(nap_tbl)
        story.append(Spacer(1, 8))

    # 4. TABELA LABORATORIJSKIH PARAMETARA (samo odstupanja ili svi parametri po izboru lekara)
    samo_odst = bool(opcije.get("samo_odstupanja", True))
    redovi_za_tabelu = odst_sve if samo_odst else list(tabela_parametara or [])

    naslov_tab = (
        "1. Parametri sa odstupanjem od referentnih vrednosti"
        if samo_odst
        else "1. Kompletni laboratorijski parametri i referentne vrednosti"
    )
    story.append(Paragraph(T(naslov_tab), st_section))

    if not redovi_za_tabelu:
        if samo_odst and tabela_parametara:
            story.append(Paragraph(T("Svi analizirani parametri su u referentnom opsegu (nema odstupanja)."), st_body))
        else:
            story.append(Paragraph(T("Nema unetih laboratorijskih parametara."), st_body))
    else:
        col_w = [165, 62, 118, 52, avail_w - (165 + 62 + 118 + 52)]
        tbl_data = [[
            Paragraph(T("Parametar"), st_tbl_hdr),
            Paragraph(T("Vrednost"), st_tbl_hdr),
            Paragraph(T("Referentni opseg"), st_tbl_hdr),
            Paragraph(T("Jedinica"), st_tbl_hdr),
            Paragraph(T("Status"), st_tbl_hdr),
        ]]
        row_styles = [
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1B5E20")),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("GRID", (0, 0), (-1, -1), 0.45, colors.HexColor("#CFD8DC")),
            ("LEFTPADDING", (0, 0), (-1, -1), 6),
            ("RIGHTPADDING", (0, 0), (-1, -1), 6),
            ("TOPPADDING", (0, 0), (-1, -1), 5),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ]

        for idx_r, r in enumerate(redovi_za_tabelu, start=1):
            je_odst = bool(r.get("odstupanje"))
            cell_st = st_tbl_cell_red if je_odst else st_tbl_cell
            status_txt = f"ODSTUPANJE: {r.get('status', '')}" if je_odst else str(r.get("status", "U referentnom opsegu"))
            tbl_data.append([
                Paragraph(T(r.get("parametar", "")), cell_st),
                Paragraph(T(r.get("vrednost", "")), cell_st),
                Paragraph(T(r.get("referentni_opseg", "")), cell_st),
                Paragraph(T(r.get("jedinica", "")), cell_st),
                Paragraph(T(status_txt), cell_st),
            ])
            if je_odst:
                row_styles.append(("BACKGROUND", (0, idx_r), (-1, idx_r), colors.HexColor("#FFEBEE")))
            elif idx_r % 2 == 0:
                row_styles.append(("BACKGROUND", (0, idx_r), (-1, idx_r), colors.HexColor("#FAFAFA")))

        param_tbl = Table(tbl_data, colWidths=col_w, repeatRows=1)
        param_tbl.setStyle(TableStyle(row_styles))
        story.append(param_tbl)

    # 5. IZRAČUNATI ZDRAVSTVENI I KLINIČKI INDEKSI
    indeksi_lista = (rezultat_analize or {}).get("indeksi") or []
    if opcije.get("indeksi", True) and indeksi_lista:
        story.append(Spacer(1, 6))
        story.append(Paragraph(T("2. Izračunati zdravstveni i klinički indeksi"), st_section))
        kljucevi_ind = list(indeksi_lista[0].keys())
        w_ind = [avail_w / len(kljucevi_ind)] * len(kljucevi_ind)
        ind_data = [[Paragraph(T(k), st_tbl_hdr) for k in kljucevi_ind]]
        for item_i in indeksi_lista:
            ind_data.append([Paragraph(T(str(item_i.get(k, ""))), st_tbl_cell) for k in kljucevi_ind])
        ind_tbl = Table(ind_data, colWidths=w_ind, repeatRows=1)
        ind_tbl.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#2E7D32")),
            ("GRID", (0, 0), (-1, -1), 0.45, colors.HexColor("#CFD8DC")),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("LEFTPADDING", (0, 0), (-1, -1), 6),
            ("RIGHTPADDING", (0, 0), (-1, -1), 6),
            ("TOPPADDING", (0, 0), (-1, -1), 4),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ]))
        story.append(ind_tbl)

    # 6. STRUČNO TUMAČENJE I KORELACIONI UVIDI
    ai_tum = str((rezultat_analize or {}).get("ai_tumacenje", "")).strip()
    korelacije = (rezultat_analize or {}).get("korelacije") or []
    if opcije.get("ai_tumacenje", True) and (ai_tum or korelacije):
        story.append(Spacer(1, 6))
        story.append(Paragraph(T("3. Stručna procena nalaza i povezani uvidi"), st_section))
        if ai_tum:
            cist_tum = ai_tum.replace("### ", "").replace("## ", "").replace("**", "")
            for pasus in cist_tum.splitlines():
                p_s = pasus.strip()
                if p_s:
                    story.append(Paragraph(T(p_s), st_body))
                    story.append(Spacer(1, 2))
        if korelacije:
            for kor in korelacije:
                story.append(
                    Paragraph(
                        f"• <b>{T(kor.get('obrazac', ''))}</b> ({T(kor.get('parametri', ''))}): {T(kor.get('objasnjenje', ''))}",
                        st_body,
                    )
                )
                story.append(Spacer(1, 2))

    # 7. DETALJNO OBJAŠNJENJE ODSTUPAJUĆIH PARAMETARA
    detaljna = (rezultat_analize or {}).get("detaljna_tumacenja") or []
    if opcije.get("detaljna_tumacenja", True) and detaljna:
        story.append(Spacer(1, 6))
        story.append(Paragraph(T("4. Detaljno objašnjenje odstupajućih parametara"), st_section))
        for dt in detaljna:
            naslov_dt = (
                f"<font color='#B71C1C'><b>{T(dt.get('parametar', ''))}: {T(dt.get('vrednost', ''))} {T(dt.get('jedinica', ''))} "
                f"(Ref: {T(dt.get('referentni_opseg', ''))}) — {T(dt.get('smer', ''))}</b></font>"
            )
            dt_box = Table(
                [
                    [Paragraph(naslov_dt, st_body)],
                    [Paragraph(f"<b>Značenje:</b> {T(dt.get('znacenje_smera', ''))}", st_small)],
                    [Paragraph(f"<b>Mogući uzroci:</b> {T(dt.get('uzroci', ''))}", st_small)],
                    [Paragraph(f"<b>Preporuke i rešavanje:</b> {T(dt.get('resavanje', ''))}", st_small)],
                ],
                colWidths=[avail_w],
            )
            dt_box.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#FFF8F8")),
                ("BOX", (0, 0), (-1, -1), 0.6, colors.HexColor("#EF9A9A")),
                ("LEFTPADDING", (0, 0), (-1, -1), 8),
                ("RIGHTPADDING", (0, 0), (-1, -1), 8),
                ("TOPPADDING", (0, 0), (-1, -1), 4),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
            ]))
            story.append(dt_box)
            story.append(Spacer(1, 5))

    # 8. PREPORUKE ZA ISHRANU I TERAPIJSKE NAPOMENE
    ishrana_lista = (rezultat_analize or {}).get("ishrana") or []
    upoz_lek = (rezultat_analize or {}).get("upozorenja_lekovi") or []
    if opcije.get("ishrana_saveti", True) and (ishrana_lista or upoz_lek):
        story.append(Spacer(1, 6))
        story.append(Paragraph(T("5. Preporuke za ishranu i životne navike"), st_section))
        for up in upoz_lek:
            story.append(Paragraph(f"<font color='#E65100'><b>Napomena uz terapiju:</b></font> {T(up)}", st_body))
            story.append(Spacer(1, 2))
        for stavka in ishrana_lista:
            story.append(Paragraph(f"• {T(stavka)}", st_body))
            story.append(Spacer(1, 2))

    # 9. 7-DNEVNI JELOVNIK (ako ga lekar uključi)
    jelovnik = (rezultat_analize or {}).get("jelovnik_7_dana")
    if opcije.get("jelovnik_7_dana", False) and isinstance(jelovnik, dict) and jelovnik.get("dani"):
        story.append(Spacer(1, 6))
        story.append(Paragraph(T(f"6. {jelovnik.get('naslov', '7-dnevni plan ishrane')}"), st_section))
        j_data = [[
            Paragraph(T("Dan"), st_tbl_hdr),
            Paragraph(T("Doručak"), st_tbl_hdr),
            Paragraph(T("Ručak"), st_tbl_hdr),
            Paragraph(T("Večera"), st_tbl_hdr),
        ]]
        for red_j in jelovnik["dani"]:
            j_data.append([Paragraph(T(str(c)), st_small) for c in red_j[:4]])
        j_tbl = Table(j_data, colWidths=[68, (avail_w - 68) / 3, (avail_w - 68) / 3, (avail_w - 68) / 3], repeatRows=1)
        j_tbl.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#2E7D32")),
            ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#CFD8DC")),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("LEFTPADDING", (0, 0), (-1, -1), 5),
            ("RIGHTPADDING", (0, 0), (-1, -1), 5),
            ("TOPPADDING", (0, 0), (-1, -1), 4),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ]))
        story.append(j_tbl)

    # 10. LEKOVITO BILJE I PRIRODNA PODRŠKA
    recepti_b = (rezultat_analize or {}).get("recepti_bilje") or []
    alt_b = (rezultat_analize or {}).get("alternativa") or []
    smbk_p = (rezultat_analize or {}).get("preporuceni_smbk") or []
    if opcije.get("bilje_i_preporuke", True) and (recepti_b or alt_b or smbk_p):
        story.append(Spacer(1, 6))
        story.append(Paragraph(T("7. Fitoterapija i prirodna podrška"), st_section))
        for rb in recepti_b:
            story.append(Paragraph(f"• {T(rb)}", st_body))
            story.append(Spacer(1, 2))
        for ab in alt_b:
            story.append(Paragraph(f"• {T(ab)}", st_body))
            story.append(Spacer(1, 2))
        for pr in smbk_p:
            story.append(
                Paragraph(
                    f"• <b>{T(pr.get('naziv', ''))}</b> — {T(pr.get('indikacija', ''))} (<i>Primena:</i> {T(pr.get('upotreba', ''))})",
                    st_body,
                )
            )
            story.append(Spacer(1, 2))

    # 11. INFORMATIVNE SMERNICE ZA SUPLEMENTE I GRUPE LEKOVA (opciono)
    sup_lek = (rezultat_analize or {}).get("suplementi_i_lekovi")
    if opcije.get("suplementi_smernice", False) and isinstance(sup_lek, dict) and sup_lek.get("oblasti"):
        story.append(Spacer(1, 6))
        story.append(Paragraph(T("8. Informativne smernice: suplementi i terapijski pravci"), st_section))
        for obl in sup_lek["oblasti"]:
            story.append(Paragraph(f"<b>{T(obl.get('oblast', ''))}</b>", st_body))
            for su in obl.get("suplementi", []):
                story.append(Paragraph(f"  - Suplement: {T(su)}", st_small))
            for gl in obl.get("grupe_lekova", []):
                story.append(Paragraph(f"  - Terapijski pravac: {T(gl)}", st_small))
            story.append(Spacer(1, 2))

    story.append(Spacer(1, 10))
    story.append(
        Paragraph(
            T("Napomena: Ovaj izveštaj je informativno-edukativnog karaktera i služi kao stručna podrška uz pregled lekara."),
            st_small,
        )
    )

    doc.build(story)
    return buf.getvalue()


def stilizuj_red_odstupanja(row):
    status = str(row.get("Status", row.get("Novi status", "")))
    if status and status != "U referentnom opsegu":
        return ["background-color: #FFEBEE; color: #B71C1C; font-weight: 700;"] * len(row)
    return [""] * len(row)


st.markdown("""
<div class="main-header">
    <h1>🏥 ANALIZA ZDRAVLJA PRO – Platforma za laboratorije i lekarske ordinacije</h1>
    <p>Stručna laboratorijska procena (LIS referentne vrednosti), brendirani PDF izveštaji sa logom i kontaktom ustanove, napomene lekara/laboranta, zdravstveni indeksi, uporedni pregled nalaza i plan preporuka.</p>
</div>
""", unsafe_allow_html=True)

ustanova_iz_naloga = prikazi_pro_nalog_i_pakete_ui() or {}
akt_email_za_profil = str(ustanova_iz_naloga.get("email") or "").strip().lower()
if akt_email_za_profil and st.session_state.get("ucitani_nalog_email") != akt_email_za_profil:
    st.session_state["ucitani_nalog_email"] = akt_email_za_profil
    st.session_state["pro_naziv_ustanove"] = ustanova_iz_naloga.get("naziv", "")
    st.session_state["pro_adresa_ustanove"] = ustanova_iz_naloga.get("adresa", "")
    st.session_state["pro_telefon_ustanove"] = ustanova_iz_naloga.get("telefon", "")
    sacuvani_logo = dohvati_logo_naloga(akt_email_za_profil)
    st.session_state["sacuvani_logo_bytes"] = sacuvani_logo
    st.session_state["izabrani_pacijent_id"] = ""
elif not akt_email_za_profil:
    st.session_state["ucitani_nalog_email"] = ""
    st.session_state["sacuvani_logo_bytes"] = None
st.divider()

with st.sidebar:
    with st.expander("🏥 Podaci o laboratoriji / ordinaciji (za PDF)", expanded=True):
        naziv_ustanove = st.text_input(
            "Naziv laboratorije / ordinacije:",
            value=ustanova_iz_naloga.get("naziv", ""),
            placeholder="Npr. Poliklinika / Lab Vita",
            key="pro_naziv_ustanove",
        )
        adresa_ustanove = st.text_input(
            "Adresa:",
            value=ustanova_iz_naloga.get("adresa", ""),
            placeholder="Npr. Kneza Miloša 14, Jagodina",
            key="pro_adresa_ustanove",
        )
        telefon_ustanove = st.text_input(
            "Kontakt telefon:",
            value=ustanova_iz_naloga.get("telefon", ""),
            placeholder="Npr. 035/123-456 ili 063/123-456",
            key="pro_telefon_ustanove",
        )
        logo_fajl = st.file_uploader(
            "Logo laboratorije / ordinacije (PNG, JPG):",
            type=["png", "jpg", "jpeg"],
            key="pro_logo_upload",
        )

    for k_kl in ("ucitana_dijagnoza_pacijenta", "ucitani_nalaz_misljenje_pacijenta", "ucitana_terapija_pacijenta", "ucitana_napomena_pacijenta"):
        if k_kl not in st.session_state:
            st.session_state[k_kl] = ""

    with st.expander("🩺 Lekarski izveštaj: Dijagnoza, Nalaz i Terapija", expanded=True):
        dijagnoza_lekara = st.text_input(
            "Dijagnoza (MKB-10 šifra i naziv):",
            value=st.session_state.get("ucitana_dijagnoza_pacijenta", ""),
            placeholder="Npr. E11 - Diabetes mellitus tip 2 / D50 - Sideropenijska anemija",
            key=f"pro_dijagnoza_lekara_{st.session_state.get('izabrani_pacijent_id', 'default')}",
        )
        nalaz_misljenje_lekara = st.text_area(
            "Nalaz i mišljenje lekara / specijaliste:",
            value=st.session_state.get("ucitani_nalaz_misljenje_pacijenta", ""),
            placeholder="Objektivni nalaz, kliničko mišljenje, preporučene dodatne pretrage...",
            height=95,
            key=f"pro_nalaz_misljenje_lekara_{st.session_state.get('izabrani_pacijent_id', 'default')}",
        )
        terapija_lekovi_lekara = st.text_area(
            "Spisak date terapije i lekova (doziranje):",
            value=st.session_state.get("ucitana_terapija_pacijenta", ""),
            placeholder="Npr. 1. Gluformin 1000 mg 2x1 uz obrok\n2. Heferol 350 mg 1x1 ujutru pre jela...",
            height=95,
            key=f"pro_terapija_lekovi_lekara_{st.session_state.get('izabrani_pacijent_id', 'default')}",
        )
        napomena_lekara = st.text_area(
            "Dodatna napomena lekara / laboranta:",
            value=st.session_state.get("ucitana_napomena_pacijenta", ""),
            placeholder="Kontrola za 4 nedelje, režim ishrane, upozorenja...",
            height=75,
            key=f"pro_napomena_lekara_{st.session_state.get('izabrani_pacijent_id', 'default')}",
        )
        if akt_email_za_profil:
            if st.button("💾 Sačuvaj dijagnozu, nalaz i terapiju u karton", use_container_width=True, key="btn_sacuvaj_lekarski_karton"):
                ok_lk, msg_lk = sacuvaj_posetu_i_analizu_pacijentu(
                    email=akt_email_za_profil,
                    ime_pacijenta=st.session_state.get("pac_ime_input", ""),
                    pol=st.session_state.get("pac_pol_radio", "Muškarac"),
                    godine=int(st.session_state.get("pac_godine_input", 45) or 45),
                    visina_cm=float(st.session_state.get("pac_visina_input", 0.0) or 0.0),
                    tezina_kg=float(st.session_state.get("pac_tezina_input", 0.0) or 0.0),
                    simptomi=st.session_state.get("pac_simptomi_input", ""),
                    napomena_lekara=napomena_lekara,
                    dijagnoza=dijagnoza_lekara,
                    nalaz_misljenje=nalaz_misljenje_lekara,
                    terapija_lekovi=terapija_lekovi_lekara,
                    parametri=st.session_state.get("ocr_vrednosti") or None,
                    rezultat_analize=None,
                    tip_zapisa="lekarski_pregled",
                )
                if ok_lk:
                    st.success(msg_lk)
                else:
                    st.error(msg_lk)

    if akt_email_za_profil and st.session_state.get("sacuvani_logo_bytes"):
        st.image(st.session_state["sacuvani_logo_bytes"], caption="Sačuvani logo ustanove", width=150)

    st.divider()
    st.header("👤 Podaci o pacijentu")

    if akt_email_za_profil:
        with st.expander("🔎 Baza pacijenata ustanove (pretraga i istorija)", expanded=True):
            upit_pac = st.text_input(
                "Pretraži pacijenta po imenu, tegobama ili napomeni:",
                placeholder="Npr. Marko, anemija, dijabetes...",
                key="pretraga_pacijenta_input",
            )
            pronadjeni_pac = pretrazi_pacijente_naloga(akt_email_za_profil, upit_pac)
            if pronadjeni_pac:
                opcije_ids = [""] + [p["id"] for p in pronadjeni_pac]
                mapa_opisa = {"": "-- Izaberite pacijenta iz baze --"}
                for p_item in pronadjeni_pac:
                    mapa_opisa[p_item["id"]] = (
                        f"{p_item.get('ime')} ({p_item.get('pol')}, {p_item.get('godine')} god.) — "
                        f"poseta: {p_item.get('poslednja_poseta', '-')}, analiza: {len(p_item.get('analize', []))}"
                    )
                trenutni_sel = st.session_state.get("izabrani_pacijent_id", "")
                if trenutni_sel not in opcije_ids:
                    trenutni_sel = ""
                izabrani_id = st.selectbox(
                    "Pronađeni pacijenti:",
                    options=opcije_ids,
                    index=opcije_ids.index(trenutni_sel),
                    format_func=lambda k: mapa_opisa.get(k, k),
                    key="sb_izabrani_pacijent",
                )
                if izabrani_id and izabrani_id != st.session_state.get("izabrani_pacijent_id"):
                    st.session_state["izabrani_pacijent_id"] = izabrani_id
                    p_sel = dohvati_pacijenta_naloga(akt_email_za_profil, izabrani_id)
                    if p_sel:
                        st.session_state["pac_ime_input"] = str(p_sel.get("ime", ""))
                        st.session_state["pac_pol_radio"] = p_sel.get("pol", "Muškarac") if p_sel.get("pol", "Muškarac") in ["Muškarac", "Žena"] else "Muškarac"
                        st.session_state["pac_godine_input"] = int(p_sel.get("godine", 45) or 45)
                        st.session_state["pac_visina_input"] = float(p_sel.get("visina_cm", 0.0) or 0.0)
                        st.session_state["pac_tezina_input"] = float(p_sel.get("tezina_kg", 0.0) or 0.0)
                        st.session_state["pac_simptomi_input"] = str(p_sel.get("simptomi", ""))
                        st.session_state["ucitana_dijagnoza_pacijenta"] = str(p_sel.get("poslednja_dijagnoza", ""))
                        st.session_state["ucitani_nalaz_misljenje_pacijenta"] = str(p_sel.get("poslednji_nalaz_misljenje", ""))
                        st.session_state["ucitana_terapija_pacijenta"] = str(p_sel.get("poslednja_terapija_lekovi", ""))
                        st.session_state["ucitana_napomena_pacijenta"] = str(p_sel.get("poslednja_napomena", ""))
                        poslednja_an = (p_sel.get("analize") or [{}])[0]
                        if isinstance(poslednja_an, dict) and poslednja_an.get("parametri"):
                            st.session_state["ocr_vrednosti"] = dict(poslednja_an["parametri"])
                            for k_st in list(st.session_state.keys()):
                                if k_st.startswith("param_"):
                                    del st.session_state[k_st]
                            for p_k_a, p_v_a in poslednja_an["parametri"].items():
                                st.session_state[f"param_{p_k_a}"] = float(p_v_a)
                        st.rerun()
                elif not izabrani_id and st.session_state.get("izabrani_pacijent_id"):
                    st.session_state["izabrani_pacijent_id"] = ""

                aktivni_pac_obj = dohvati_pacijenta_naloga(akt_email_za_profil, st.session_state.get("izabrani_pacijent_id", ""))
                if aktivni_pac_obj:
                    st.markdown(f"**📋 Posete ({len(aktivni_pac_obj.get('posete', []))}) i prethodne analize ({len(aktivni_pac_obj.get('analize', []))})**")
                    for idx_pos, pos_item in enumerate(aktivni_pac_obj.get("posete", [])[:5], start=1):
                        with st.expander(f"🩺 Poseta #{idx_pos} — {pos_item.get('datum')}", expanded=(idx_pos == 1)):
                            if pos_item.get("dijagnoza"):
                                st.markdown(f"**Dijagnoza:** {pos_item.get('dijagnoza')}")
                            if pos_item.get("nalaz_misljenje"):
                                st.markdown(f"**Nalaz i mišljenje:** {pos_item.get('nalaz_misljenje')}")
                            if pos_item.get("terapija_lekovi"):
                                st.markdown(f"**Terapija i lekovi:** {pos_item.get('terapija_lekovi')}")
                            if pos_item.get("napomena_lekara"):
                                st.caption(f"Napomena: {pos_item.get('napomena_lekara')}")
                            st.caption(
                                f"Parametara: {pos_item.get('broj_parametara', 0)} | "
                                f"Odstupanja: {pos_item.get('odstupanja_broj', 0)}"
                            )
                    for idx_an, an_item in enumerate(aktivni_pac_obj.get("analize", [])[:5], start=1):
                        with st.expander(f"🧪 Analiza #{idx_an} — {an_item.get('datum')} (odstupanja: {an_item.get('odstupanja_broj', 0)})", expanded=False):
                            st.caption(f"Kontrola: {an_item.get('datum_kontrole', '-')}")
                            if an_item.get("parametri"):
                                st.json(an_item["parametri"])
                            if st.button("Učitaj parametre ove analize", key=f"btn_ucitaj_an_{idx_an}"):
                                st.session_state["ocr_vrednosti"] = dict(an_item["parametri"])
                                for k_st in list(st.session_state.keys()):
                                    if k_st.startswith("param_"):
                                        del st.session_state[k_st]
                                for p_k_a, p_v_a in an_item["parametri"].items():
                                    st.session_state[f"param_{p_k_a}"] = float(p_v_a)
                                st.rerun()
            else:
                st.caption("Još nema sačuvanih pacijenata za ovaj nalog (čuvaju se automatski pri pokretanju analize).")

    ime_korisnika = st.text_input("Ime i prezime (opciono, za PDF)", placeholder="Npr. Marko Marković", key="pac_ime_input")
    pol = st.radio("Pol (obavezno zbog referentnih vrednosti):", ["Muškarac", "Žena"], horizontal=True, key="pac_pol_radio")
    godine = st.number_input("Godine starosti:", min_value=1, max_value=120, value=45, step=1, key="pac_godine_input")

    col_vt1, col_vt2 = st.columns(2)
    with col_vt1:
        visina_cm = st.number_input("Visina (cm):", min_value=0.0, max_value=250.0, value=0.0, step=1.0, key="pac_visina_input")
    with col_vt2:
        tezina_kg = st.number_input("Težina (kg):", min_value=0.0, max_value=300.0, value=0.0, step=0.5, key="pac_tezina_input")

    simptomi = st.text_area(
        "Tegobe, simptomi ili lekovi koje već pijete:",
        placeholder="Npr. umor, diskus hernija, išijas, stenoza, pijem aspirin / metformin...",
        height=105,
        key="pac_simptomi_input",
    )

    st.divider()
    if st.button("🧪 Učitaj probni nalaz (brzi demo test)", use_container_width=True):
        demo_podaci = {
            "Leukociti": 8.4,
            "Eritrociti": 3.95,
            "Hemoglobin": 114.0,
            "Hematokrit": 0.35,
            "MCV": 78.5,
            "Trombociti": 265.0,
            "Glukoza": 6.4,
            "AST": 38.0,
            "ALT": 56.0,
            "Urea": 6.2,
            "Kreatinin": 88.0,
            "Mokracna kiselina": 435.0,
            "CRP": 8.5,
            "Specificna tezina urina": 1.028,
        }
        st.session_state["ocr_vrednosti"] = dict(demo_podaci)
        st.session_state["ocr_sirovi_tekst"] = "DEMO NALAZ: KKS (Hb 114 L, Er 3.95 L, MCV 78.5 L), Glukoza 6.4 H, ALT 56 H, Mokraćna kiselina 435 H, CRP 8.5 H."
        for key in list(st.session_state.keys()):
            if key.startswith("param_"):
                del st.session_state[key]
        for k_d, v_d in demo_podaci.items():
            st.session_state[f"param_{k_d}"] = float(v_d)
        st.rerun()

    if st.button("🗑️ Resetuj sve unete vrednosti", use_container_width=True):
        st.session_state["ocr_vrednosti"] = {}
        st.session_state["ocr_sirovi_tekst"] = ""
        st.session_state["pristup_otkljucan"] = False
        st.session_state["istorija_analiza"] = []
        st.session_state["poslednji_rezultat_analize"] = None
        for key in list(st.session_state.keys()):
            if key.startswith("param_"):
                del st.session_state[key]
        st.rerun()

    st.info(
        "**Medicinska napomena:** Rezultati, vežbe i preporuke služe u edukativne i preventivne svrhe "
        "i ne predstavljaju zvaničnu medicinsku dijagnozu niti zamenu za pregled lekara."
    )

    if akt_email_za_profil:
        st.divider()
        with st.expander("💾 Rezervna kopija i oporavak moje baze (JSON)", expanded=False):
            st.caption(
                "Izvezite sve podatke vaše ustanove (naziv, kontakt, logo, napomene) i kartone svih vaših pacijenata "
                "(dijagnoze, nalazi, terapije i analize). U slučaju problema ili resetovanja sesije, učitajte JSON fajl ovde."
            )
            json_izvoz_naloga = eksportuj_bazu_json(email_naloga=akt_email_za_profil)
            bezbedni_em = akt_email_za_profil.replace("@", "_").replace(".", "_")
            st.download_button(
                label="⬇️ Izvezi moju bazu i pacijente (JSON)",
                data=json_izvoz_naloga,
                file_name=f"baza_{bezbedni_em}_{datetime.now().strftime('%Y%m%d_%H%M')}.json",
                mime="application/json",
                use_container_width=True,
                key="btn_sb_export_moj_json",
            )
            up_moj_json = st.file_uploader(
                "Učitaj / oporavi bazu iz JSON fajla:",
                type=["json"],
                key="sb_upload_moj_json",
            )
            zameni_moj_json = st.checkbox(
                "Potpuno zameni trenutne podatke ovog naloga",
                value=False,
                key="sb_chk_zameni_moj_json",
            )
            if up_moj_json is not None and st.button(
                "⬆️ Učitaj i oporavi bazu",
                type="primary",
                use_container_width=True,
                key="btn_sb_import_moj_json",
            ):
                ok_imp, msg_imp = importuj_bazu_json(
                    up_moj_json.getvalue().decode("utf-8"),
                    zameni_postojece=zameni_moj_json,
                    ciljni_email=akt_email_za_profil,
                )
                if ok_imp:
                    st.session_state["ucitani_nalog_email"] = ""
                    st.session_state["izabrani_pacijent_id"] = ""
                    st.success(msg_imp)
                    st.rerun()
                else:
                    st.error(msg_imp)

rezim_tabs = st.tabs([
    "🧪 1. Analiza laboratorijskog nalaza (LIS)",
    "📈 2. Uporedi stari i novi nalaz",
    "🩺 3. Vodič po simptomima",
    "🦴 4. Plan vežbi (Lokomotorni aparat)",
    "🛡️ 5. Admin meni (Korisnici i pristup)",
])

# =========================================================
# REŽIM 1: GLAVNA ANALIZA LABORATORIJSKOG NALAZA (LIS NAZIVI)
# =========================================================
with rezim_tabs[0]:
    with st.expander("📄 KORAK 1: Automatsko učitavanje nalaza iz PDF-a ili fotografije (OCR)", expanded=True):
        col_up1, col_up2 = st.columns([2, 1])
        with col_up1:
            uploaded_files = st.file_uploader(
                "Otpremite nalaz iz laboratorije – 1 ili više strana (PDF, JPG, JPEG, PNG):",
                type=["pdf", "jpg", "jpeg", "png"],
                accept_multiple_files=True,
                key="glavni_nalaz_upload",
            )
        with col_up2:
            koristi_gemini_ocr = st.checkbox(
                "✨ Koristi Gemini AI OCR za slike/PDF",
                value=True,
                help="Kada je podešen GEMINI_API_KEY u Secrets, Gemini vizuelno očitava sliku nalaza pre učitavanja u parametre.",
                key="chk_koristi_gemini_ocr",
            )
            pokreni_ocr = st.button("🔍 Očitaj parametre iz dokumenta", type="primary", use_container_width=True)

        potpis_uploada = ""
        if uploaded_files:
            potpis_uploada = "|".join(f"{uf.name}:{uf.size}" for uf in uploaded_files)
        auto_okidac = bool(
            uploaded_files
            and koristi_gemini_ocr
            and potpis_uploada
            and st.session_state.get("poslednji_auto_ocr_potpis") != potpis_uploada
        )

        if uploaded_files and (pokreni_ocr or auto_okidac):
            if auto_okidac:
                st.session_state["poslednji_auto_ocr_potpis"] = potpis_uploada
            with st.spinner("Gemini / OCR očitava dokument i usklađuje LIS nazive parametara..."):
                svi_tekstovi = []
                prepoznati = {}
                lis_kljucevi = list(LIS_PARAMETRI_REF.keys()) if isinstance(LIS_PARAMETRI_REF, dict) else []
                for uf in uploaded_files:
                    fb = uf.read()
                    gem_res = {"tekst": "", "parametri": {}}
                    if koristi_gemini_ocr:
                        gem_res = _gemini_ocr_iz_slike(fb, uf.name, lis_kljucevi)
                    if gem_res.get("parametri"):
                        prepoznati.update(gem_res["parametri"])
                        if gem_res.get("tekst"):
                            svi_tekstovi.append(f"--- {uf.name} (Gemini OCR) ---\n{gem_res['tekst']}")
                    else:
                        txt_deo = ekstraktuj_tekst_iz_fajla(fb, uf.name)
                        if txt_deo:
                            svi_tekstovi.append(f"--- {uf.name} ---\n{txt_deo}")
                            sirovi_parsirani = parsiraj_parametre_iz_teksta(txt_deo)
                            for k_raw, v_raw in sirovi_parsirani.items():
                                kanon_k = normalizuj_naziv_parametra(k_raw)
                                prepoznati[kanon_k] = float(v_raw)

                sirovi_tekst = "\n\n".join(svi_tekstovi)
                st.session_state["ocr_sirovi_tekst"] = sirovi_tekst

                st.session_state["ocr_vrednosti"].clear()
                st.session_state["ocr_vrednosti"].update(prepoznati)
                for k_state in list(st.session_state.keys()):
                    if k_state.startswith("param_"):
                        del st.session_state[k_state]
                for p_naziv, p_val in prepoznati.items():
                    st.session_state[f"param_{p_naziv}"] = float(p_val)

                if prepoznati:
                    st.success(f"✅ Uspešno prepoznato i učitano **{len(prepoznati)}** parametara prema LIS nazivima!")
                    st.rerun()
                elif pokreni_ocr:
                    st.warning("⚠️ Nije automatski prepoznat nijedan parametar. Proverite kvalitet slike ili unesite vrednosti ručno u Koraku 2.")

        if st.session_state["ocr_vrednosti"]:
            st.markdown("#### 📋 Prepoznati parametri iz dokumenta (LIS) — provera i brza korekcija")
            st.caption("Ako je OCR pogrešno pročitao decimalu (npr. 103 umesto 1.03), izmenite vrednost direktno u koloni **Očitana vrednost** i kliknite **Primeni korekcije**.")
            ocr_rows = []
            for p_k, p_v in st.session_state["ocr_vrednosti"].items():
                info_p = dohvati_lis_opseg(p_k)
                ocr_rows.append({
                    "Parametar": p_k,
                    "Očitana vrednost": float(p_v),
                    "Referentni opseg": formatiraj_ref_tekst(p_k).replace("Ref: ", ""),
                    "Jedinica": info_p[2] if info_p else "",
                    "Status": oceni_lis_vrednost(p_k, p_v),
                })
            df_ocr = pd.DataFrame(ocr_rows)
            edited_ocr = st.data_editor(
                df_ocr,
                use_container_width=True,
                hide_index=True,
                disabled=["Parametar", "Referentni opseg", "Jedinica", "Status"],
                key="editor_ocr_stavki",
            )
            if st.button("✅ Primeni korekcije iz tabele u polja za analizu", key="btn_primeni_ocr_korekcije"):
                nove_ocr = {}
                for _, row_e in edited_ocr.iterrows():
                    p_ime = str(row_e["Parametar"])
                    nova_v = float(row_e["Očitana vrednost"])
                    if nova_v > 0:
                        nove_ocr[p_ime] = nova_v
                        st.session_state[f"param_{p_ime}"] = nova_v
                    else:
                        st.session_state[f"param_{p_ime}"] = 0.0
                st.session_state["ocr_vrednosti"] = nove_ocr
                st.success("Korekcije su primenjene na polja u Koraku 2!")
                st.rerun()

        if st.session_state["ocr_sirovi_tekst"]:
            with st.expander("Prikaži očitan sirovi tekst sa nalaza"):
                st.text(st.session_state["ocr_sirovi_tekst"])

    if st.session_state.get("ocr_status_poruka"):
        st.success(st.session_state["ocr_status_poruka"])
    st.subheader("🧪 KORAK 2: Unos i provera parametara krvi i urina (LIS standard)")
    st.caption("Nazivi, jedinice i referentni opsezi usklađeni su sa LIS laboratorijskim izveštajem. Ostavite **0.00** za parametre koje niste radili.")

    kategorije = grupisi_lis_parametre()
    tab_nazivi = list(kategorije.keys())
    tabs = st.tabs(tab_nazivi)

    uneseni_parametri = {}

    for tab, kat_naziv in zip(tabs, tab_nazivi):
        with tab:
            lista_parametara = kategorije[kat_naziv]
            cols = st.columns(3)
            for idx, param in enumerate(lista_parametara):
                ref_tekst = formatiraj_ref_tekst(param)
                default_val = float(st.session_state["ocr_vrednosti"].get(param, 0.0))
                with cols[idx % 3]:
                    val = st.number_input(
                        label=f"{param} ({ref_tekst})",
                        min_value=0.0,
                        max_value=100000.0,
                        value=default_val,
                        step=0.01,
                        format="%.2f",
                        key=f"param_{param}",
                    )
                    if val > 0.0:
                        uneseni_parametri[param] = val
                        status_polja = oceni_lis_vrednost(param, val)
                        if status_polja != "U referentnom opsegu":
                            st.markdown(
                                f'<div style="color:#C62828; font-weight:700; font-size:0.86rem; margin-top:-0.55rem; margin-bottom:0.45rem;">'
                                f'🔴 {status_polja}</div>',
                                unsafe_allow_html=True,
                            )

            if kat_naziv == "Hemijski pregled urina":
                with st.expander("ℹ️ Kvalitativni parametri hemijskog pregleda urina sa LIS nalaza"):
                    for k_u, v_u in LIS_KVALITATIVNI_URIN.items():
                        st.markdown(f"- **{k_u}:** {v_u}")

    st.divider()

    _akt_nalog_info = dohvati_aktivni_nalog()
    _st_pristup_info = status_pristupa_naloga(_akt_nalog_info)
    if _st_pristup_info["aktivan"]:
        st.success(f"🔓 **Aktivna licenca ustanove:** {_st_pristup_info['opis']}")
    else:
        st.warning(f"🔒 **Pristup nije aktivan:** {_st_pristup_info['opis']}")

    rezim_ishrane_izbor = st.selectbox(
        "🥗 Željeni režim za 7-dnevni jelovnik i kupovinu:",
        [
            "Standardni (mediteransko-domaći)",
            "Posni / biljni fokus",
            "Jednostavni / ekonomični obroci",
        ],
        key="rezim_ishrane_izbor",
    )

    col_btn1, col_btn2, col_btn3 = st.columns([1, 2, 1])
    with col_btn2:
        analiziraj_btn = st.button("🚀 POKRENI KOMPLETNU ANALIZU ZDRAVLJA", type="primary", use_container_width=True)

    if analiziraj_btn:
        akt_nalog = dohvati_aktivni_nalog()
        st_pristup = status_pristupa_naloga(akt_nalog)
        if not akt_nalog:
            st.error("🔒 Prijavite se ili kreirajte nalog laboratorije/ordinacije na vrhu stranice da biste pokrenuli analizu.")
        elif not st_pristup["aktivan"]:
            st.error("🔒 Nemate aktivan paket ni preostale kredite (500 RSD za 1 analizu, 2.800 RSD mesečno, 24.000 RSD godišnje).")
        elif not uneseni_parametri:
            st.error("❌ Molimo vas da učitate nalaz ili unesete bar jedan laboratorijski parametar veći od 0.")
        else:
            ok_trosak, poruka_trosak = potrosi_jedan_pristup_za_analizu(akt_nalog["email"])
            if not ok_trosak:
                st.error(f"❌ {poruka_trosak}")
                st.stop()
            with st.spinner("Analiziram rezultate prema LIS referentnim opsezima..."):
                rezultat_novi = analiziraj_nalaz(
                    uneseni_parametri=uneseni_parametri,
                    pol=pol,
                    godine=int(godine),
                    simptomi=simptomi,
                    visina_cm=float(visina_cm),
                    tezina_kg=float(tezina_kg),
                    rezim_ishrane=rezim_ishrane_izbor,
                )
                st.session_state["istorija_analiza"].append({
                    "vreme": datetime.now().strftime("%d.%m.%Y %H:%M"),
                    "parametri": dict(uneseni_parametri),
                    "odstupanja_broj": len(rezultat_novi["odstupanja"]),
                })
                if akt_email_za_profil:
                    sacuvaj_posetu_i_analizu_pacijentu(
                        email=akt_email_za_profil,
                        ime_pacijenta=ime_korisnika,
                        pol=pol,
                        godine=int(godine),
                        visina_cm=float(visina_cm),
                        tezina_kg=float(tezina_kg),
                        simptomi=simptomi,
                        napomena_lekara=napomena_lekara,
                        dijagnoza=dijagnoza_lekara,
                        nalaz_misljenje=nalaz_misljenje_lekara,
                        terapija_lekovi=terapija_lekovi_lekara,
                        parametri=uneseni_parametri,
                        rezultat_analize=rezultat_novi,
                        tip_zapisa="analiza_i_pregled",
                    )
                rezultat_novi["suplementi_i_lekovi"] = odaberi_relevantne_smernice(
                    uneseni_parametri=uneseni_parametri,
                    odstupanja=rezultat_novi.get("odstupanja", []),
                    simptomi=simptomi,
                )
                st.session_state["poslednji_rezultat_analize"] = {
                    "rezultat": rezultat_novi,
                    "uneseni_parametri": dict(uneseni_parametri),
                    "poruka_trosak": poruka_trosak,
                }

    sacuvano_stanje = st.session_state.get("poslednji_rezultat_analize")
    if isinstance(sacuvano_stanje, dict) and sacuvano_stanje.get("rezultat"):
        rezultat = sacuvano_stanje["rezultat"]
        analizirani_params = sacuvano_stanje.get("uneseni_parametri") or uneseni_parametri
        if sacuvano_stanje.get("poruka_trosak"):
            st.caption(f"ℹ️ {sacuvano_stanje['poruka_trosak']}")

        st.success(
            f"Analiza završena! Obrađeno **{len(rezultat['svi_rezultati'])}** parametara, "
            f"pronađeno **{len(rezultat['odstupanja'])}** odstupanja. "
            f"Predloženi datum kontrolne analize: **{rezultat['datum_kontrole']}**."
        )

        m1, m2, m3 = st.columns(3)
        m1.metric("Ukupno analizirano", len(rezultat["svi_rezultati"]))
        m2.metric("U referentnim granicama", len(rezultat["svi_rezultati"]) - len(rezultat["odstupanja"]))
        m3.metric("Odstupanja van opsega", len(rezultat["odstupanja"]))

        if rezultat.get("upozorenja_lekovi"):
            for up in rezultat["upozorenja_lekovi"]:
                st.markdown(f'<div class="warning-card">⚠️ {up}</div>', unsafe_allow_html=True)

        st.markdown("### 📊 Pregled svih analiziranih parametara (LIS referentne vrednosti)")
        redovi_prikaza = []
        for p_naziv, p_val in analizirani_params.items():
            lis_info = dohvati_lis_opseg(p_naziv)
            redovi_prikaza.append({
                "Parametar": p_naziv,
                "Vaša vrednost": p_val,
                "Referentni opseg": formatiraj_ref_tekst(p_naziv).replace("Ref: ", ""),
                "Jedinica": lis_info[2] if lis_info else "",
                "Status": oceni_lis_vrednost(p_naziv, p_val),
            })
        df_rez = pd.DataFrame(redovi_prikaza)
        st.dataframe(df_rez.style.apply(stilizuj_red_odstupanja, axis=1), use_container_width=True, hide_index=True)

        if rezultat.get("indeksi"):
            st.markdown("### 🧮 Izračunati zdravstveni i klinički indeksi")
            st.dataframe(pd.DataFrame(rezultat["indeksi"]), use_container_width=True, hide_index=True)

        st.markdown('<div class="metric-card">', unsafe_allow_html=True)
        st.markdown(rezultat["ai_tumacenje"])

        if rezultat.get("korelacije"):
            st.markdown("### 🧩 Povezani korelacioni uvidi („velika slika“)")
            for kor in rezultat["korelacije"]:
                st.info(f"**{kor['obrazac']}** *(Parametri: {kor['parametri']})* — {kor['objasnjenje']}")
        st.markdown('</div>', unsafe_allow_html=True)

        if rezultat.get("detaljna_tumacenja"):
            st.markdown("### 🔍 Detaljno tumačenje odstupajućih parametara (šta znači, uzroci i rešavanje)")
            for dt in rezultat["detaljna_tumacenja"]:
                with st.container(border=True):
                    st.markdown(
                        f'<div style="color:#B71C1C; font-weight:700; font-size:1.12rem; margin-bottom:0.4rem;">'
                        f'🔴 {dt["parametar"]}: {dt["vrednost"]} {dt["jedinica"]} '
                        f'(Ref: {dt["referentni_opseg"]}) — {dt["smer"]}</div>',
                        unsafe_allow_html=True,
                    )
                    st.markdown(f"**Šta predstavlja parametar:** {dt['sta_je']}")
                    st.markdown(f"**Šta znači kada je odstupanje u ovom smeru:** {dt['znacenje_smera']}")
                    st.markdown(f"**Mogući uzroci:** {dt['uzroci']}")
                    st.markdown(f"**Način rešavanja i preporuke:** {dt['resavanje']}")

        st.markdown("### 🌿 Personalizovane preporuke na osnovu vašeg nalaza")
        r_tab1, r_tab2, r_tab3, r_tab4 = st.tabs([
            "🥗 Ishrana i saveti",
            "📅 7-dnevni jelovnik i kupovina",
            "🌱 Lekovito bilje i recepti",
            "🧴 Prirodni proizvodi (Bašta prirode / SMBK)",
        ])

        with r_tab1:
            if rezultat.get("upozorenja_lekovi"):
                for up in rezultat["upozorenja_lekovi"]:
                    st.warning(f"⚠️ **Napomena uz terapiju:** {up}")
            if rezultat["ishrana"]:
                for stavka in rezultat["ishrana"]:
                    st.markdown(f"- {stavka}")
            else:
                st.info("Za unete parametre nema posebnih ograničenja — preporučuje se raznovrsna, prirodna ishrana bogata povrćem, vlaknima i kvalitetnim tečnostima.")

        with r_tab2:
            jelovnik = rezultat.get("jelovnik_7_dana")
            if jelovnik:
                st.markdown(f"#### {jelovnik['naslov']}")
                df_jelovnik = pd.DataFrame(
                    jelovnik["dani"],
                    columns=["Dan", "Doručak", "Ručak", "Večera"],
                )
                st.dataframe(df_jelovnik, use_container_width=True, hide_index=True)
                st.markdown("**🛒 Spisak namirnica za nedeljnu kupovinu:**")
                for nam in jelovnik["lista_kupovina"]:
                    st.markdown(f"- {nam}")

        with r_tab3:
            if rezultat.get("recepti_bilje"):
                st.markdown("#### 🍵 Ciljani recepti i čajne pripreme:")
                for rec in rezultat["recepti_bilje"]:
                    st.markdown(f"- {rec}")
            if rezultat.get("alternativa"):
                st.markdown("#### 🌿 Preporuke iz baze lekovitog bilja:")
                for stavka in rezultat["alternativa"]:
                    st.markdown(f"- {stavka}")
            if not rezultat.get("recepti_bilje") and not rezultat.get("alternativa"):
                st.info("Za unete parametre nisu pronađene posebne fitoterapijske napomene u bazi.")

        with r_tab4:
            if rezultat.get("preporuceni_smbk"):
                st.markdown("#### 🌟 Preporučeni proizvodi iz ponude Bašta prirode / SMBK:")
                p_cols = st.columns(len(rezultat["preporuceni_smbk"]))
                for idx, prod in enumerate(rezultat["preporuceni_smbk"]):
                    with p_cols[idx]:
                        st.markdown(
                            f"""
                            <div class="product-box">
                                <strong>{prod['naziv']}</strong><br/>
                                <small style="color:#2E7D32;">{prod['oznaka']} • <strong>{prod['cena']}</strong></small>
                                <p style="margin-top:0.5rem; font-size:0.9rem;">{prod['indikacija']}</p>
                                <p style="font-size:0.85rem; color:#444;"><em>Primena:</em> {prod['upotreba']}</p>
                                <a href="{prod['link']}" target="_blank" style="display:inline-block; margin-top:0.4rem; padding:0.45rem 0.9rem; background:#2E7D32; color:#fff; text-decoration:none; border-radius:6px; font-size:0.85rem; font-weight:600;">Poruči na smbk.rs →</a>
                            </div>
                            """,
                            unsafe_allow_html=True,
                        )

            paket = rezultat.get("paket_kura")
            if paket:
                st.markdown(
                    f"""
                    <div class="paket-box">
                        <strong>🎁 Preporučena kombinovana kura (30 dana): {paket['naziv']}</strong><br/>
                        <span>Sastav paketa: <strong>{paket['sastav']}</strong></span><br/>
                        <span style="font-size:0.92rem;">{paket['opis']}</span><br/>
                        <span style="display:inline-block; margin-top:0.4rem;">
                            Promo kod za korisnike analize: <strong>{paket['promo_kod']}</strong> &nbsp;|&nbsp;
                            <a href="{paket['link']}" target="_blank"><strong>Otvori prodavnicu smbk.rs →</strong></a>
                        </span>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

            if rezultat["proizvodi"]:
                st.markdown("#### 📦 Dodatne preporuke prirodnih preparata iz baze:")
                for stavka in rezultat["proizvodi"]:
                    st.markdown(f"- {stavka}")

            if rezultat["sqlite_dodaci"]:
                st.markdown("#### 📚 Zapisi iz baze prirodnih lekova:")
                for db_item in rezultat["sqlite_dodaci"]:
                    st.markdown(f"- **{db_item['izvor']}:** {db_item['sadrzaj']}")

        sup_lek_ui = rezultat.get("suplementi_i_lekovi") or odaberi_relevantne_smernice(
            uneseni_parametri=analizirani_params,
            odstupanja=rezultat.get("odstupanja", []),
            simptomi=simptomi,
        )
        if isinstance(sup_lek_ui, dict) and sup_lek_ui.get("oblasti"):
            st.markdown("### 💊 Informativne smernice: dijetetski suplementi i grupe lekova (24 kliničke oblasti)")
            st.warning(f"⚠️ **{sup_lek_ui.get('upozorenje', '')}**")
            prikazi_sve_smernice = st.checkbox(
                f"Prikaži svih {len(PROSIRENE_SMERNICE_OBLASTI)} kliničkih oblasti (inače su prikazane prioritetne za ovaj nalaz/simptome)",
                value=False,
                key="chk_prikazi_sve_smernice_24",
            )
            lista_za_prikaz_smernica = (
                sup_lek_ui.get("sve_oblasti", PROSIRENE_SMERNICE_OBLASTI)
                if prikazi_sve_smernice
                else sup_lek_ui["oblasti"]
            )
            for idx_sm, obl_ui in enumerate(lista_za_prikaz_smernica):
                with st.expander(f"📌 {obl_ui['oblast']}", expanded=(idx_sm == 0 and not prikazi_sve_smernice)):
                    if obl_ui.get("suplementi"):
                        st.markdown("**Dijetetski suplementi i ciljana podrška (informativno):**")
                        for s_u in obl_ui["suplementi"]:
                            st.markdown(f"- {s_u}")
                    if obl_ui.get("grupe_lekova"):
                        st.markdown("**Grupe lekova i terapijski pravci (informativno — uz nadzor lekara):**")
                        for l_u in obl_ui["grupe_lekova"]:
                            st.markdown(f"- {l_u}")
                    if obl_ui.get("napomena"):
                        st.caption(f"Napomena: {obl_ui['napomena']}")

        st.divider()
        if logo_fajl is not None:
            logo_bajtovi = logo_fajl.getvalue()
            if akt_email_za_profil:
                sacuvaj_logo_naloga(akt_email_za_profil, logo_bajtovi)
                st.session_state["sacuvani_logo_bytes"] = logo_bajtovi
        else:
            logo_bajtovi = st.session_state.get("sacuvani_logo_bytes")
        podaci_ustanove_pdf = {
            "naziv": naziv_ustanove,
            "adresa": adresa_ustanove,
            "telefon": telefon_ustanove,
            "logo_bytes": logo_bajtovi,
        }
        st.markdown("#### 🖨️ Podešavanje sadržaja PDF izveštaja (izbor lekara / laboranta)")
        st.caption("Čekirajte ili odčekirajte sekcije ispod — PDF fajl za preuzimanje se automatski prilagođava vašem izboru.")
        pdf_c1, pdf_c2, pdf_c3 = st.columns(3)
        with pdf_c1:
            pdf_samo_odst = st.checkbox(
                "U tabeli prikaži SAMO odstupanja",
                value=True,
                help="Ako je isključeno, u tabeli se prikazuju svi uneti parametri (odstupanja su crvena).",
                key="pdf_opt_samo_odst",
            )
            pdf_indeksi = st.checkbox("Zdravstveni i klinički indeksi", value=True, key="pdf_opt_indeksi")
            pdf_ai_tum = st.checkbox("Stručno tumačenje i korelacije", value=True, key="pdf_opt_ai_tum")
        with pdf_c2:
            pdf_detaljna = st.checkbox("Detaljno objašnjenje odstupanja", value=True, key="pdf_opt_detaljna")
            pdf_ishrana = st.checkbox("Preporuke za ishranu i terapiju", value=True, key="pdf_opt_ishrana")
            pdf_bilje = st.checkbox("Fitoterapija i prirodna podrška", value=True, key="pdf_opt_bilje")
        with pdf_c3:
            pdf_jelovnik = st.checkbox("7-dnevni jelovnik (tabela)", value=False, key="pdf_opt_jelovnik")
            pdf_suplementi = st.checkbox("Smernice za suplemente i lekove", value=False, key="pdf_opt_suplementi")

        opcije_pdf_izbor = {
            "samo_odstupanja": bool(pdf_samo_odst),
            "indeksi": bool(pdf_indeksi),
            "ai_tumacenje": bool(pdf_ai_tum),
            "detaljna_tumacenja": bool(pdf_detaljna),
            "ishrana_saveti": bool(pdf_ishrana),
            "jelovnik_7_dana": bool(pdf_jelovnik),
            "bilje_i_preporuke": bool(pdf_bilje),
            "suplementi_smernice": bool(pdf_suplementi),
        }

        _tabela_pdf = _pripremi_tabelu_parametara_za_pdf(analizirani_params, rezultat)
        _rezultat_za_pdf = dict(rezultat or {})
        _rezultat_za_pdf["tabela_parametara"] = _tabela_pdf
        pdf_bytes = _generisi_pravi_pdf_sa_tabelom(
            ime_pacijenta=ime_korisnika,
            pol=pol,
            godine=int(godine),
            rezultat_analize=_rezultat_za_pdf,
            tabela_parametara=_tabela_pdf,
            simptomi=simptomi,
            visina_cm=float(visina_cm) if visina_cm else None,
            tezina_kg=float(tezina_kg) if tezina_kg else None,
            podaci_ustanove=podaci_ustanove_pdf,
            napomena_lekara=napomena_lekara,
            dijagnoza=dijagnoza_lekara,
            nalaz_misljenje=nalaz_misljenje_lekara,
            terapija_lekovi=terapija_lekovi_lekara,
            opcije_izvestaja=opcije_pdf_izbor,
        )
        opt_sig = "".join("1" if v else "0" for v in opcije_pdf_izbor.values())
        st.download_button(
            label="📥 PREUZMI PRILAGOĐENI PDF IZVEŠTAJ",
            data=pdf_bytes,
            file_name="Analiza_Zdravlja_Izvestaj.pdf",
            mime="application/pdf",
            type="primary",
            use_container_width=True,
            key=f"dl_pdf_izvestaj_{opt_sig}",
        )

        if len(st.session_state.get("istorija_analiza", [])) >= 2:
            with st.expander("📈 Istorija analiza u ovoj sesiji i trend parametara", expanded=False):
                ist_lista = st.session_state["istorija_analiza"]
                svi_klj_ist = sorted({k for z in ist_lista for k in z["parametri"].keys()})
                if svi_klj_ist:
                    izabrani_trend_p = st.selectbox("Izaberite parametar za prikaz trenda:", svi_klj_ist, key="trend_param_sel")
                    trend_podaci = [
                        {"Merenje": f"#{idx_i+1} ({z['vreme']})", izabrani_trend_p: z["parametri"].get(izabrani_trend_p)}
                        for idx_i, z in enumerate(ist_lista)
                        if izabrani_trend_p in z["parametri"]
                    ]
                    if len(trend_podaci) >= 2:
                        df_tr = pd.DataFrame(trend_podaci).set_index("Merenje")
                        st.line_chart(df_tr)

# =========================================================
# REŽIM 2: UPOREDNI PRIKAZ STAROG I NOVOG NALAZA
# =========================================================
with rezim_tabs[1]:
    st.subheader("📈 Uporedite stari i novi laboratorijski nalaz")
    st.write("Otpremite prethodni i novi PDF/sliku nalaza kako biste videli procenat poboljšanja nakon primene ishrane i prirodnih preparata.")

    col_cmp1, col_cmp2 = st.columns(2)
    with col_cmp1:
        stari_fajl = st.file_uploader("1️⃣ Stariji nalaz (pre kure):", type=["pdf", "jpg", "jpeg", "png"], key="stari_nalaz")
    with col_cmp2:
        novi_fajl = st.file_uploader("2️⃣ Noviji nalaz (posle kure):", type=["pdf", "jpg", "jpeg", "png"], key="novi_nalaz")

    if st.button("⚖️ UPOREDI DVA NALAZA", type="primary"):
        if not stari_fajl or not novi_fajl:
            st.warning("Molimo vas da učitate oba fajla (i stari i novi nalaz).")
        else:
            with st.spinner("Očitavam i poredim oba laboratorijska nalaza..."):
                txt_stari = ekstraktuj_tekst_iz_fajla(stari_fajl.read(), stari_fajl.name)
                txt_novi = ekstraktuj_tekst_iz_fajla(novi_fajl.read(), novi_fajl.name)
                p_stari = {normalizuj_naziv_parametra(k): v for k, v in parsiraj_parametre_iz_teksta(txt_stari).items()}
                p_novi = {normalizuj_naziv_parametra(k): v for k, v in parsiraj_parametre_iz_teksta(txt_novi).items()}
                tabela_poredjenja = uporedi_dva_nalaza(p_stari, p_novi, pol)

            if not tabela_poredjenja:
                st.warning("Nije pronađeno dovoljno zajedničkih parametara u oba fajla za automatsko poređenje. Proverite čitljivost dokumenata.")
            else:
                st.success(f"Uspešno upoređeno **{len(tabela_poredjenja)}** zajedničkih parametara!")
                df_cmp = pd.DataFrame(tabela_poredjenja)
                st.dataframe(df_cmp.style.apply(stilizuj_red_odstupanja, axis=1), use_container_width=True, hide_index=True)

# =========================================================
# REŽIM 3: VODIČ PO SIMPTOMIMA (BEZ NALAZA)
# =========================================================
with rezim_tabs[2]:
    st.subheader("🩺 Nemate svež laboratorijski nalaz? Proverite preporuke po simptomima")
    st.write("Izaberite tegobu koju osećate da dobijete tačan spisak analiza koje treba uraditi u laboratoriji i preporuku prirodne podrške.")

    odabrani_simptom = st.selectbox("Izaberite dominantnu tegobu:", list(SIMPTOMI_VODIC.keys()))
    info_s = SIMPTOMI_VODIC[odabrani_simptom]

    st.markdown(f'<div class="metric-card"><strong>Stručna napomena:</strong> {info_s["savet"]}</div>', unsafe_allow_html=True)
    if info_s.get("preporuke_zdravlje"):
        st.markdown(f'<div class="metric-card"><strong>💡 Prilagođene preporuke za zdravlje i svakodnevne navike:</strong><br/>{info_s["preporuke_zdravlje"]}</div>', unsafe_allow_html=True)
    st.markdown("#### 📋 Spisak analiza koje treba tražiti u laboratoriji:")
    for an in info_s["analize"]:
        st.markdown(f"- ✅ **{an}**")

    if any(w in odabrani_simptom.lower() for w in ["zglob", "leđ", "kičm", "ukočen", "grč"]):
        st.info(
            "🦴 **Povezana preporuka za pokret i vežbe:** Za ovu tegobu dostupan je ciljani program vežbi sa ilustracijama "
            "u tabu **🦴 4. Plan vežbi (lokomotorni aparat)** (npr. *Kukovi, kolena i opšta pokretljivost zglobova* ili *Diskus hernija / lumbalni deo leđa*)."
        )

    prod_match = next((p for p in SMBK_KATALOG if p["id"] == info_s["proizvod_id"]), SMBK_KATALOG[0])
    st.markdown("#### 🌿 Preporučena prirodna podrška iz Bašte prirode:")
    st.markdown(
        f"""
        <div class="product-box">
            <strong>{prod_match['naziv']}</strong> ({prod_match['cena']})<br/>
            <p style="margin-top:0.4rem;">{prod_match['indikacija']}</p>
            <p style="font-size:0.88rem; color:#444;"><em>Način upotrebe:</em> {prod_match['upotreba']}</p>
            <a href="{prod_match['link']}" target="_blank" style="display:inline-block; padding:0.45rem 0.9rem; background:#2E7D32; color:#fff; text-decoration:none; border-radius:6px; font-weight:600;">Pogledaj na smbk.rs →</a>
        </div>
        """,
        unsafe_allow_html=True,
    )

# =========================================================
# REŽIM 4: PLAN VEŽBI ZA LOKOMOTORNI APARAT (ILUSTRACIJE)
# =========================================================
with rezim_tabs[3]:
    st.subheader("🦴 Plan vežbi za lokomotorni aparat sa ilustracijama")
    st.write(
        "Izaberite tegobu lokomotornog sistema (kičma, diskus hernija, stenoza spinalnog kanala, išijas, vrat ili zglobovi) "
        "za prikaz ciljanih vežbi sa šematskim ilustracijama, doziranjem i merama opreza."
    )

    lista_programa = list(PROGRAMI_VEZBI.keys())
    if lista_programa:
        predlozeni = predlozi_program_po_simptomima(simptomi)
        default_idx = lista_programa.index(predlozeni) if predlozeni in lista_programa else 0

        odabrani_program = st.selectbox(
            "Izaberite tegobu / regiju:",
            lista_programa,
            index=default_idx,
            key="odabrani_program_vezbi",
        )

        program = dohvati_program_vezbi(odabrani_program)
        if program:
            st.markdown(
                f'<div class="metric-card"><strong>O programu:</strong> {program["opis"]}</div>',
                unsafe_allow_html=True,
            )

            col_warn1, col_warn2 = st.columns(2)
            with col_warn1:
                st.markdown(
                    f'<div class="warning-card"><strong>⚠️ Pravilo izvođenja:</strong> {program["opsta_napomena"]}</div>',
                    unsafe_allow_html=True,
                )
            with col_warn2:
                st.markdown(
                    f'<div class="danger-card"><strong>🚨 Kada hitno kod lekara:</strong> {program["crvene_zastavice"]}</div>',
                    unsafe_allow_html=True,
                )

            with st.expander("🚫 Pokreti i opterećenja koje treba izbegavati", expanded=False):
                for stavka_izb in program.get("izbegavati", []):
                    st.markdown(f"- ❌ {stavka_izb}")

            st.markdown("#### 📋 Preporučene vežbe i ilustracije:")
            for idx_v, vezba in enumerate(program.get("vezbe", []), start=1):
                with st.container(border=True):
                    col_v1, col_v2 = st.columns([1.15, 1.35])
                    with col_v1:
                        img_path = vezba.get("ilustracija", "")
                        if img_path and os.path.exists(img_path):
                            st.image(img_path, use_container_width=True)
                        else:
                            st.info(f"Ilustracija nije pronađena na putanji: `{img_path}`")
                    with col_v2:
                        st.markdown(f"### {idx_v}. {vezba['naziv']}")
                        st.caption(f"Faza: **{vezba['faza']}** | Doziranje: **{vezba['doziranje']}**")
                        st.markdown(f"**Kako se izvodi:** {vezba['uputstvo']}")
    else:
        st.info("Programi vežbi za lokomotorni aparat nisu učitani (proverite `vezbe_lokomotorni.py`).")

    st.markdown("#### 🌿 Dodatna prirodna podrška iz Bašte prirode / SMBK:")
    st.info(
        "Uz ciljane vežbe i rasterećenje, za podršku zglobovima, hrskavici i smirivanje zapaljenskih procesa "
        "pogledajte **Tinkturu gljive Veselka** i **Brezin sok (5L)** na [www.smbk.rs](https://www.smbk.rs)."
    )

# =========================================================
# REŽIM 5: ADMINISTRATIVNI MENI — EVIDENCIJA KORISNIKA I ODOBRAVANJE PRISTUPA
# =========================================================
with rezim_tabs[4]:
    st.subheader("🛡️ Administrativni meni — Evidencija korisnika i odobravanje pristupa")

    if not st.session_state["admin_ulogovan"]:
        with st.form("admin_login_form"):
            adm_pass = st.text_input("Administratorska lozinka / PIN:", type="password")
            adm_submit = st.form_submit_button("Prijavi se u Admin meni", type="primary")
            if adm_submit:
                ispravna_sifra = _dohvati_admin_lozinku()
                if ispravna_sifra and adm_pass == ispravna_sifra:
                    st.session_state["admin_ulogovan"] = True
                    st.success("Uspešno ste prijavljeni kao administrator.")
                    st.rerun()
                else:
                    st.error("Pogrešna administratorska lozinka.")
    else:
        col_top1, col_top2 = st.columns([4, 1])
        with col_top2:
            if st.button("🚪 Odjavi admina", key="btn_admin_logout", use_container_width=True):
                st.session_state["admin_ulogovan"] = False
                st.rerun()

        baza = ucitaj_bazu_naloga() or {"nalozi": {}, "zahtevi_uplata": []}
        baza.setdefault("nalozi", {})
        baza.setdefault("zahtevi_uplata", [])
        svi_nalozi = list(baza["nalozi"].values())
        zahtevi_uplata = baza["zahtevi_uplata"]

        uk_kor = len(svi_nalozi)
        na_cek = sum(1 for n in svi_nalozi if n.get("status_pristupa") == "pending")
        odobreni = sum(1 for n in svi_nalozi if n.get("status_pristupa") == "approved")
        blokirani = sum(1 for n in svi_nalozi if n.get("status_pristupa") == "blocked")
        upl_cek = sum(1 for z in zahtevi_uplata if z.get("status") == "na_cekanju")

        m1, m2, m3, m4, m5 = st.columns(5)
        m1.metric("Ukupno korisnika", uk_kor)
        m2.metric("Na čekanju", na_cek)
        m3.metric("Odobreni", odobreni)
        m4.metric("Blokirani", blokirani)
        m5.metric("Zahtevi uplata", upl_cek)

        if upl_cek > 0:
            st.markdown("#### 💳 Zahtevi za aktivaciju paketa (uplate na čekanju)")
            for idx_z, z in enumerate(zahtevi_uplata):
                if z.get("status") == "na_cekanju":
                    zid = z.get("id", f"z_{idx_z}")
                    zc1, zc2, zc3 = st.columns([3.2, 1, 1])
                    with zc1:
                        st.markdown(
                            f"**`{zid}`** | **{z.get('naziv_ustanove')}** (`{z.get('email')}`) — "
                            f"**{z.get('paket_naziv')}** ({z.get('iznos_rsd')} RSD) | Poziv: `{z.get('poziv_na_broj') or '-'}` | {z.get('vreme')}"
                        )
                    with zc2:
                        if st.button("✅ Odobri uplatu", key=f"adm_odobri_upl_{zid}", type="primary", use_container_width=True):
                            ok_d, msg_d = odobri_zahtev_za_uplatu(zid)
                            if ok_d:
                                st.success(msg_d)
                                st.rerun()
                            else:
                                st.error(msg_d)
                    with zc3:
                        if st.button("❌ Odbij", key=f"adm_odbij_upl_{zid}", use_container_width=True):
                            ok_o, msg_o = odbij_zahtev_za_uplatu(zid)
                            if ok_o:
                                st.warning(msg_o)
                                st.rerun()
                            else:
                                st.error(msg_o)
            st.divider()

        with st.expander("➕ Dodaj novog korisnika / ustanovu ručno", expanded=False):
            with st.form("adm_novi_korisnik_form"):
                nc1, nc2, nc3 = st.columns(3)
                with nc1:
                    n_naziv = st.text_input("Naziv laboratorije / ordinacije*")
                    n_email = st.text_input("E-mail adresa*")
                with nc2:
                    n_loz = st.text_input("Početna lozinka (min. 6 karaktera)*", value="pro12345")
                    n_status = st.selectbox("Status pristupa", ["approved", "pending", "blocked"])
                with nc3:
                    n_paket = st.selectbox(
                        "Početni paket (opciono)",
                        ["none", "pojedinacna", "mesecni", "godisnji"],
                        format_func=lambda k: "Bez paketa (0)" if k == "none" else PAKETI_PRO[k]["naziv"],
                    )
                    n_nap = st.text_input("Napomena")
                if st.form_submit_button("Sačuvaj korisnika", type="primary"):
                    ok_k, msg_k = kreiraj_nalog_ustanove(
                        email=n_email,
                        lozinka=n_loz,
                        naziv_ustanove=n_naziv,
                        status_pristupa=n_status,
                        napomena=n_nap,
                    )
                    if ok_k:
                        if n_paket != "none":
                            dodeli_paket_nalogu(n_email, n_paket)
                        st.success(msg_k)
                        st.rerun()
                    else:
                        st.error(msg_k)

        st.markdown("#### 📋 Evidencija registrovanih korisnika i status pristupa")
        fc1, fc2 = st.columns([1, 2])
        with fc1:
            f_status = st.selectbox(
                "Filter po statusu:",
                ["Svi", "pending (na čekanju)", "approved (odobreni)", "blocked (blokirani)"],
                key="adm_filter_status",
            )
        with fc2:
            f_query = st.text_input("Pretraga (naziv, e-mail, telefon, napomena):", key="adm_search_q").strip().lower()

        filtrirani_nalozi = []
        for n in svi_nalozi:
            st_n = str(n.get("status_pristupa", "pending")).lower()
            if f_status.startswith("pending") and st_n != "pending":
                continue
            if f_status.startswith("approved") and st_n != "approved":
                continue
            if f_status.startswith("blocked") and st_n != "blocked":
                continue
            hay = f"{n.get('naziv_ustanove', '')} {n.get('email', '')} {n.get('telefon', '')} {n.get('napomena', '')}".lower()
            if f_query and f_query not in hay:
                continue
            filtrirani_nalozi.append(n)

        if not filtrirani_nalozi:
            st.info("Nema evidentiranih korisnika za izabrani filter.")
        else:
            redovi_evid = []
            for n in filtrirani_nalozi:
                st_info_n = status_pristupa_naloga(n)
                redovi_evid.append({
                    "Ustanova / Korisnik": n.get("naziv_ustanove", ""),
                    "E-mail": n.get("email", ""),
                    "Telefon": n.get("telefon", ""),
                    "Status odobrenja": n.get("status_pristupa", "pending"),
                    "Aktivan za analize": "DA" if st_info_n.get("aktivan") else "NE",
                    "Paket": n.get("paket_naziv", "-"),
                    "Krediti": int(n.get("krediti", 0) or 0),
                    "Pretplata do": st_info_n.get("pretplata_do_str", "-"),
                    "Urađeno analiza": int(n.get("ukupno_analiza", 0) or 0),
                    "Registrovan": str(n.get("kreiran", ""))[:16].replace("T", " "),
                    "Napomena": n.get("napomena", ""),
                })
            st.dataframe(pd.DataFrame(redovi_evid), use_container_width=True, hide_index=True)

            st.markdown("#### ⚙️ Upravljanje pristupom izabranog korisnika")
            izabrani_email = st.selectbox(
                "Izaberite korisnika iz evidencije:",
                options=[n["email"] for n in filtrirani_nalozi],
                format_func=lambda em: f"{baza['nalozi'][em].get('naziv_ustanove', em)} ({em}) — [{baza['nalozi'][em].get('status_pristupa', 'pending')}]",
                key="adm_sel_korisnik_email",
            )
            sel_nalog = baza["nalozi"].get(izabrani_email)
            if sel_nalog:
                uc1, uc2, uc3, uc4 = st.columns(4)
                with uc1:
                    dodaj_kr = st.number_input("Dodaj kredita (analiza)", min_value=0, max_value=10000, value=0, step=1, key="adm_u_kr")
                with uc2:
                    dodaj_dana = st.number_input("Dodaj dana pretplate", min_value=0, max_value=3650, value=30, step=1, key="adm_u_dana")
                with uc3:
                    brzi_paket = st.selectbox(
                        "Ili dodeli gotov paket",
                        ["none", "pojedinacna", "mesecni", "godisnji"],
                        format_func=lambda k: "Prilagođeno (levo)" if k == "none" else PAKETI_PRO[k]["naziv"],
                        key="adm_u_paket",
                    )
                with uc4:
                    u_napomena = st.text_input("Napomena", value=str(sel_nalog.get("napomena", "")), key="adm_u_nap")

                bc1, bc2, bc3, bc4 = st.columns(4)
                with bc1:
                    if st.button("✅ Odobri i aktiviraj", type="primary", use_container_width=True, key="btn_adm_u_odobri"):
                        if brzi_paket != "none":
                            ok_u, msg_u = dodeli_paket_nalogu(izabrani_email, brzi_paket, napomena=u_napomena)
                        else:
                            ok_u, msg_u = dodeli_prilagodjeni_pristup(
                                email=izabrani_email,
                                novi_status="approved",
                                dodaj_kredite=int(dodaj_kr),
                                dana_pretplate=int(dodaj_dana),
                                napomena=u_napomena,
                            )
                        st.success(msg_u) if ok_u else st.error(msg_u)
                        st.rerun()
                with bc2:
                    if st.button("⏳ Stavi na čekanje", use_container_width=True, key="btn_adm_u_pending"):
                        ok_u, msg_u = promeni_status_pristupa_korisnika(izabrani_email, "pending", napomena=u_napomena)
                        st.info(msg_u) if ok_u else st.error(msg_u)
                        st.rerun()
                with bc3:
                    if st.button("⛔ Blokiraj pristup", use_container_width=True, key="btn_adm_u_block"):
                        ok_u, msg_u = promeni_status_pristupa_korisnika(izabrani_email, "blocked", napomena=u_napomena)
                        st.warning(msg_u) if ok_u else st.error(msg_u)
                        st.rerun()
                with bc4:
                    if st.button("🗑️ Obriši korisnika", use_container_width=True, key="btn_adm_u_del"):
                        ok_u, msg_u = obrisi_nalog_korisnika(izabrani_email)
                        st.warning(msg_u) if ok_u else st.error(msg_u)
                        st.rerun()


        st.markdown("#### 🩺 Pregled sačuvanih dijagnoza, nalaza i terapija pacijenata (JSON / eksterni SQL)")
        svi_zapisi_pac = []
        pac_po_nalogu = baza.get("pacijenti_po_nalogu", {}) or {}
        for em_u, pac_dict in pac_po_nalogu.items():
            if not isinstance(pac_dict, dict):
                continue
            naz_u = baza.get("nalozi", {}).get(em_u, {}).get("naziv_ustanove", em_u)
            for pid, p_obj in pac_dict.items():
                if not isinstance(p_obj, dict):
                    continue
                for pos in p_obj.get("posete", []):
                    svi_zapisi_pac.append({
                        "Datum": pos.get("datum", ""),
                        "Ustanova": naz_u,
                        "Pacijent": p_obj.get("ime", ""),
                        "Pol / God.": f"{p_obj.get('pol', '')}, {p_obj.get('godine', '')}",
                        "Dijagnoza": pos.get("dijagnoza", ""),
                        "Nalaz i mišljenje": pos.get("nalaz_misljenje", ""),
                        "Terapija i lekovi": pos.get("terapija_lekovi", ""),
                        "Napomena": pos.get("napomena_lekara", ""),
                    })
        if svi_zapisi_pac:
            df_pac_zapisi = pd.DataFrame(svi_zapisi_pac)
            st.dataframe(df_pac_zapisi, use_container_width=True, hide_index=True)
            st.download_button(
                label="⬇️ Preuzmi CSV izvoz svih dijagnoza i terapija",
                data=df_pac_zapisi.to_csv(index=False).encode("utf-8-sig"),
                file_name=f"kartoni_pacijenata_terapije_{datetime.now().strftime('%Y%m%d_%H%M')}.csv",
                mime="text/csv",
                key="btn_export_pacijenti_csv",
            )
        else:
            st.info("Još nema sačuvanih lekarskih pregleda, dijagnoza i terapija u kartonima pacijenata.")

        with st.expander("💾 Rezervna kopija baze naloga, pacijenata i uplata (JSON izvoz / uvoz)", expanded=False):
            st.caption(
                "Na Streamlit Cloud-u lokalni JSON fajl može biti resetovan pri ponovnom pokretanju aplikacije. "
                "Preuzmite JSON kopiju baze i po potrebi je ponovo uvezite jednim klikom."
            )
            bc_exp, bc_imp = st.columns(2)
            with bc_exp:
                st.download_button(
                    label="⬇️ Preuzmi JSON kopiju baze",
                    data=eksportuj_bazu_json(),
                    file_name=f"pro_nalozi_baza_{datetime.now().strftime('%Y%m%d_%H%M')}.json",
                    mime="application/json",
                    use_container_width=True,
                    key="btn_export_baza_json",
                )
            with bc_imp:
                up_baza_file = st.file_uploader("Uvezi JSON kopiju baze", type=["json"], key="upload_baza_json")
                zameni_bazu = st.checkbox("Zameni postojeće podatke umesto spajanja", value=False, key="chk_zameni_bazu")
                if up_baza_file is not None and st.button("⬆️ Uvezi bazu iz fajla", key="btn_import_baza_json", use_container_width=True):
                    ok_b, msg_b = importuj_bazu_json(up_baza_file.getvalue().decode("utf-8"), zameni_postojece=zameni_bazu)
                    if ok_b:
                        st.success(msg_b)
                        st.rerun()
                    else:
                        st.error(msg_b)

# ---------------------------------------------------------
# TRAJNI REKLAMNI BLOK ZA PROIZVODE SA SMBK.RS
# ---------------------------------------------------------
st.markdown("""
<div class="promo-banner">
    <h3 style="margin-top:0; color:#1B5E20;">🌿 Prirodni proizvodi – Bašta prirode &amp; SMBK (www.smbk.rs)</h3>
    <p style="margin-bottom:0.8rem;">
        Izaberite proverene prirodne preparate i rešenja direktno iz naše proizvodnje i ponude na <strong>www.smbk.rs</strong>:
    </p>
    <ul style="margin-bottom:0.8rem; line-height:1.6;">
        <li><strong>Brezin sok (5L)</strong> – 100% prirodan sok breze za detoksikaciju, podršku bubrezima i urinarnom traktu.</li>
        <li><strong>Tinktura gljive Veselka</strong> – prirodni preparat za jačanje imuniteta, otpornosti i opšte vitalnosti organizma.</li>
        <li><strong>Tinktura semena sikavice (100 ml)</strong> – tradicionalna biljna podrška zdravlju i regeneraciji jetre i varenju.</li>
        <li><strong>SMBK ponuda</strong> – prirodni preparati i praktični uređaji dostupni na <strong>www.smbk.rs</strong>.</li>
    </ul>
    <p style="margin:0; font-size:0.95rem;">
        🌐 Prodavnica: <a href="https://www.smbk.rs/shop/" target="_blank"><strong>www.smbk.rs/shop</strong></a> &nbsp;|&nbsp;
        📞 Telefon: <strong>063/252-441</strong> &nbsp;|&nbsp;
        ✉️ E-mail: <strong>draganipriroda@gmail.com</strong>
    </p>
</div>
""", unsafe_allow_html=True)
