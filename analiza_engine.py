import io
import re
from datetime import datetime, timedelta
from typing import Dict, Any, List, Tuple, Optional

from tumacenja_parametara import dohvati_detaljno_tumacenje
from lis_referentne_baze import (
    LIS_PARAMETRI_REF,
    LIS_KVALITATIVNI_URIN,
    normalizuj_naziv_parametra,
    dohvati_lis_opseg,
    grupisi_lis_parametre,
    formatiraj_ref_tekst,
    oceni_lis_vrednost,
)

SMBK_KATALOG: List[Dict[str, str]] = [
    {
        "id": "brezin_sok",
        "naziv": "Brezin sok (5L)",
        "oznaka": "100% prirodni sok breze",
        "cena": "4.500 RSD",
        "indikacija": "Podrška detoksikaciji, bubrezima, urinarnom traktu, izlučivanju viška tečnosti i opštoj vitalnosti.",
        "upotreba": "Preporučuje se svakodnevna umerena konzumacija prema uputstvu uz nalaz.",
        "link": "https://www.smbk.rs/shop/",
    },
    {
        "id": "tinktura_veselka",
        "naziv": "Tinktura gljive Veselka",
        "oznaka": "Biljni ekstrakt",
        "cena": "na upit / smbk.rs",
        "indikacija": "Prirodna podrška imunološkom sistemu, otpornosti organizma i opštem stanju.",
        "upotreba": "Uzima se u kapima razmućeno u malo vode ili čaja prema uputstvu.",
        "link": "https://www.smbk.rs/shop/",
    },
    {
        "id": "tinktura_sikavica",
        "naziv": "Tinktura semena sikavice (100 ml)",
        "oznaka": "Silimarin / podrška jetri",
        "cena": "na upit / smbk.rs",
        "indikacija": "Tradicionalna biljna podrška zdravlju i regeneraciji jetre, žuči i varenju.",
        "upotreba": "Koristi se u kapima pre obroka uz konsultaciju sa stručnim licem.",
        "link": "https://www.smbk.rs/shop/",
    },
]

SIMPTOMI_VODIC: Dict[str, Dict[str, Any]] = {
    "Umor, malaksalost i pad energije": {
        "savet": "Kod hroničnog umora korisno je proveriti kompletnu krvnu sliku (eritrociti, hemoglobin, hematokrit, MCV, MCH, MCHC), glukozu, parametre jetre i osnovne elektrolite.",
        "analize": ["Hemoglobin", "Eritrociti", "Hematokrit", "Glukoza", "Gvozdje", "AST", "ALT"],
        "proizvod_id": "tinktura_veselka",
    },
    "Zadržavanje tečnosti, urinarni trakt i opterećenje bubrega": {
        "savet": "Za praćenje bubrežne funkcije i urinarnog sistema proveravaju se urea, kreatinin, elektroliti, kao i hemijski pregled i sediment urina.",
        "analize": ["Urea", "Kreatinin", "Natrijum", "Kalijum", "Urin pH", "Specificna tezina urina", "Proteini u urinu", "Sediment Leukociti", "Sediment Eritrociti"],
        "proizvod_id": "brezin_sok",
    },
    "Težina u stomaku, varenje i podrška jetri": {
        "savet": "Kod tegoba sa varenjem i opterećenjem jetre prate se transaminaze, bilirubin, proteini, albumin, LDH i CRP.",
        "analize": ["AST", "ALT", "LDH", "Bilirubin ukupni", "Ukupni proteini", "Albumin", "CRP"],
        "proizvod_id": "tinktura_sikavica",
    },
}


def grupisi_sve_parametre() -> Dict[str, List[str]]:
    return grupisi_lis_parametre()


def dohvati_opseg(param: str, pol: str = "Muškarac") -> Optional[Tuple[Optional[float], Optional[float], str]]:
    podaci = dohvati_lis_opseg(param)
    if not podaci:
        return None
    min_v, max_v, jed, _, _ = podaci
    return (min_v, max_v, jed)


def _pripremi_sliku_za_ocr(img):
    """Blaga priprema slike (grayscale + autocontrast) bez agresivnog izoštravanja koje kvari slova."""
    from PIL import Image, ImageOps  # type: ignore
    img = ImageOps.exif_transpose(img)
    gray = ImageOps.grayscale(img)
    w, h = gray.size
    if w < 1600:
        scale = 1800.0 / max(w, 1)
        gray = gray.resize((int(w * scale), int(h * scale)), Image.Resampling.LANCZOS)
    gray = ImageOps.autocontrast(gray, cutoff=1)
    return gray


def _izvuci_redove_sa_koordinatama(img) -> List[str]:
    """
    Koristi pytesseract image_to_data da rekonstruiše redove po Y-koordinati (sa tolerancijom nagiba papira),
    što sprečava mešanje susednih redova na fotografijama sa telefona.
    """
    import pytesseract  # type: ignore
    data = pytesseract.image_to_data(img, lang="srp+eng", config="--oem 3 --psm 6", output_type=pytesseract.Output.DICT)
    n = len(data.get("text", []))
    reci = []
    for i in range(n):
        txt = (data["text"][i] or "").strip()
        if not txt:
            continue
        conf = float(data["conf"][i]) if str(data["conf"][i]).replace("-", "").isdigit() else 0.0
        if conf < 15 and len(txt) > 1 and not any(c.isdigit() for c in txt):
            continue
        x = int(data["left"][i])
        y = int(data["top"][i])
        w = int(data["width"][i])
        h = int(data["height"][i])
        reci.append({"text": txt, "x": x, "y": y, "yc": y + h / 2.0, "h": h, "w": w})

    if not reci:
        return []

    # Sortiramo po vertikalnom centru (yc), zatim po X
    reci.sort(key=lambda r: (r["yc"], r["x"]))
    prosecna_visina = sum(r["h"] for r in reci) / max(len(reci), 1)
    prag_y = max(10.0, prosecna_visina * 0.62)

    redovi_reci: List[List[Dict[str, Any]]] = []
    for r in reci:
        smesten = False
        for red in redovi_reci:
            yc_reda = sum(item["yc"] for item in red) / len(red)
            if abs(r["yc"] - yc_reda) <= prag_y:
                red.append(r)
                smesten = True
                break
        if not smesten:
            redovi_reci.append([r])

    redovi_reci.sort(key=lambda red: sum(item["yc"] for item in red) / len(red))
    linije_out: List[str] = []
    for red in redovi_reci:
        red.sort(key=lambda item: item["x"])
        linije_out.append(" ".join(item["text"] for item in red))
    return linije_out


def ekstraktuj_tekst_iz_fajla(file_bytes: bytes, filename: str) -> str:
    fname_low = (filename or "").lower()
    if fname_low.endswith(".pdf"):
        try:
            import pypdf  # type: ignore
            reader = pypdf.PdfReader(io.BytesIO(file_bytes))
            tekst = "\n".join((page.extract_text() or "") for page in reader.pages).strip()
            if tekst:
                return tekst
        except Exception:
            pass
    try:
        from PIL import Image, ImageOps  # type: ignore
        import pytesseract  # type: ignore
        img = ImageOps.exif_transpose(Image.open(io.BytesIO(file_bytes)))

        # Prolaz 1: rekonstrukcija redova po Y-koordinatama na blago obrađenoj slici
        pripremljena = _pripremi_sliku_za_ocr(img)
        redovi_1 = _izvuci_redove_sa_koordinatama(pripremljena)

        # Prolaz 2: rekonstrukcija redova na originalnoj slici (čuva sitne detalje ako kontrast nešto obriše)
        redovi_2 = _izvuci_redove_sa_koordinatama(img)

        kombinovano = []
        if redovi_1:
            kombinovano.append("=== OCR_PASS_1 ===")
            kombinovano.extend(redovi_1)
        if redovi_2:
            kombinovano.append("=== OCR_PASS_2 ===")
            kombinovano.extend(redovi_2)

        if kombinovano:
            return "\n".join(kombinovano)

        tekst_fallback = pytesseract.image_to_string(img, lang="srp+eng")
        if tekst_fallback and tekst_fallback.strip():
            return tekst_fallback
    except Exception:
        pass
    return ""


def _koriguj_izgubljenu_decimalnu_tacku(kanon_param: str, val: float, izvorni_token: str) -> float:
    """
    Ako je OCR na fotografiji progutao decimalnu tačku (npr. '215' umesto '21.5' za Limfociti %,
    '95' umesto '9.5' za Leukociti, '103' umesto '1.03' za Specifičnu težinu urina),
    vraća vrednost u realan LIS opseg i zaokružuje na najviše 2 decimale.
    """
    if "." in izvorni_token or "," in izvorni_token:
        return round(val, 2)

    lis_info = dohvati_lis_opseg(kanon_param)
    if not lis_info:
        return round(val, 2)
    min_v, max_v, _, _, _ = lis_info

    if kanon_param == "Specificna tezina urina":
        if 100 <= val <= 106:
            return round(val / 100.0, 2)
        if 1000 <= val <= 1060:
            return round(val / 1000.0, 2)
        return round(val, 2)

    if kanon_param == "Bazofili #":
        if val > 0.25:
            for div in (1000.0, 100.0, 10.0):
                cand = round(val / div, 2)
                if 0.01 <= cand <= 0.25:
                    return cand
        return round(val, 2)

    celobrojni_parametri = {
        "Hemoglobin",
        "MCHC",
        "Trombociti",
        "Kreatinin",
        "Mokracna kiselina",
        "Ukupni proteini",
        "Albumin",
        "Natrijum",
        "Hloridi",
        "AST",
        "ALT",
        "LDH",
        "Sediment Eritrociti",
        "Sediment Leukociti",
        "Skvamozne ep. celije",
        "Sluz",
        "Bakterije",
        "Kristali Ca oksalata",
    }
    if kanon_param in celobrojni_parametri:
        return round(val, 2)

    gornja = max_v if max_v is not None else 10.0
    donja = min_v if min_v is not None else 0.0
    if donja * 0.5 <= val <= gornja * 1.35:
        return round(val, 2)

    for div in (10.0, 100.0):
        cand = round(val / div, 2)
        if donja * 0.4 <= cand <= gornja * 1.4:
            return cand

    return round(val, 2)


def _je_fizioloski_validno(kanon_param: str, val: float) -> bool:
    """Proverava da li je očitana vrednost uopšte moguća za dati parametar (sprečava datume poput 25.09 za pH)."""
    if val <= 0.0:
        return False
    granice_razuma = {
        "Leukociti": (0.5, 100.0),
        "Neutrofili %": (1.0, 99.0),
        "Limfociti %": (1.0, 99.0),
        "Monociti %": (0.1, 50.0),
        "Eozinofili %": (0.01, 50.0),
        "Bazofili %": (0.01, 20.0),
        "Neutrofili #": (0.05, 80.0),
        "Limfociti #": (0.05, 50.0),
        "Monociti #": (0.01, 15.0),
        "Eozinofili #": (0.01, 15.0),
        "Bazofili #": (0.01, 5.0),
        "Eritrociti": (1.0, 10.0),
        "Hemoglobin": (30.0, 250.0),
        "Hematokrit": (0.10, 0.80),
        "MCV": (40.0, 150.0),
        "MCH": (10.0, 50.0),
        "MCHC": (200.0, 450.0),
        "Trombociti": (10.0, 1500.0),
        "MPV": (3.0, 20.0),
        "Glukoza": (1.0, 50.0),
        "Urea": (0.5, 60.0),
        "Kreatinin": (10.0, 1500.0),
        "Mokracna kiselina": (30.0, 1200.0),
        "Bilirubin ukupni": (0.5, 500.0),
        "Ukupni proteini": (20.0, 130.0),
        "Albumin": (10.0, 80.0),
        "Natrijum": (100.0, 180.0),
        "Kalijum": (1.5, 9.0),
        "Hloridi": (60.0, 140.0),
        "Gvozdje": (1.0, 80.0),
        "AST": (1.0, 2000.0),
        "ALT": (1.0, 2000.0),
        "LDH": (20.0, 3000.0),
        "CRP": (0.01, 500.0),
        "Urin pH": (4.0, 9.5),
        "Specificna tezina urina": (1.000, 1.050),
        "Urobilinogen": (0.01, 200.0),
        "Askorbinska kiselina u urinu": (0.01, 100.0),
        "Sediment Eritrociti": (0.0, 500.0),
        "Sediment Leukociti": (0.0, 500.0),
        "Skvamozne ep. celije": (0.0, 500.0),
        "Sluz": (0.0, 500.0),
        "Bakterije": (0.0, 500.0),
        "Kristali Ca oksalata": (0.0, 500.0),
    }
    if kanon_param in granice_razuma:
        lo, hi = granice_razuma[kanon_param]
        return lo <= val <= hi
    return True


def _izvuci_rezultat_iz_linije(ostatak: str) -> Optional[Tuple[float, str]]:
    """Izvlači kolonu 'Rezultat' (prvi validan broj posle naziva parametra, pre referentnog opsega)."""
    ociscen = re.sub(r"\b\d{1,2}\.\d{1,2}\.\d{2,4}\.?\b", " ", ostatak)
    ociscen = re.sub(r"\b10\s*\^\s*\d+\s*/\s*[lL]\b", " ", ociscen)
    m_ref = re.search(r"(?:\b\d+(?:[.,]\d+)?\s*[-–]\s*\d+(?:[.,]\d+)?\b|<\s*\d+(?:[.,]\d+)?)", ociscen)
    if m_ref and m_ref.start() > 0:
        prefiks = ociscen[:m_ref.start()].strip()
        if prefiks:
            ociscen = prefiks

    if re.search(r"\b(neg|negativan|pozitivan|poz)\b", ociscen, flags=re.IGNORECASE):
        return None

    tokeni = re.findall(r"(?<![a-zA-Z0-9_])[-+]?\d+[.,]\d+|(?<![a-zA-Z0-9_])[-+]?\d+(?![a-zA-Z0-9_])", ociscen)
    for tok in tokeni:
        try:
            val = float(tok.replace(",", "."))
            if val >= 0.0:
                return (val, tok)
        except ValueError:
            continue
    return None


def _normalizuj_liniju_za_naziv(lin: str) -> str:
    """Normalizuje dijakritike i OCR zamene slova radi pouzdanog uparivanja."""
    s = lin.lower()
    repl = {"č": "c", "ć": "c", "ž": "z", "š": "s", "đ": "dj"}
    for k, v in repl.items():
        s = s.replace(k, v)
    s = re.sub(r"(?<=[a-z])0(?=[a-z])", "o", s)
    return s


def _poklopi_naziv_fuzzy(tekst_naziva: str, kandidat_alias: str) -> bool:
    """Proverava tačno ili približno (fuzzy) poklapanje naziva parametra na OCR tekstu."""
    from difflib import SequenceMatcher
    t = _normalizuj_liniju_za_naziv(tekst_naziva).strip()
    a = _normalizuj_liniju_za_naziv(kandidat_alias).strip()
    if not t or not a:
        return False
    if a in t:
        return True
    # Poredimo i samo slovni deo (bez % i #) sa pragom 0.78 za duže reči (>= 5 slova)
    t_alpha = re.sub(r"[^a-z\s.]", "", t).strip()
    a_alpha = re.sub(r"[^a-z\s.]", "", a).strip()
    if len(a_alpha) >= 5 and len(t_alpha) >= 4:
        ratio = SequenceMatcher(None, t_alpha, a_alpha).ratio()
        if ratio >= 0.78:
            return True
    return False


def parsiraj_parametre_iz_teksta(tekst: str) -> Dict[str, float]:
    """
    Parsira parove naziv-vrednost iz teksta sa praćenjem aktivne sekcije,
    fuzzy prepoznavanjem naziva i korekcijom decimala.
    """
    rezultati: Dict[str, float] = {}
    if not tekst:
        return rezultati

    aktivna_sekcija = "Hematologija"

    sekcijski_kandidati: Dict[str, List[Tuple[str, str]]] = {
        "Hematologija": [
            ("Leukociti", "Leukociti"),
            ("Neutrofili %", "Neutrofili %"),
            ("Limfociti %", "Limfociti %"),
            ("Monociti %", "Monociti %"),
            ("Eozinofili %", "Eozinofili %"),
            ("Bazofili %", "Bazofili %"),
            ("Neutrofili #", "Neutrofili #"),
            ("Limfociti #", "Limfociti #"),
            ("Monociti #", "Monociti #"),
            ("Eozinofili #", "Eozinofili #"),
            ("Bazofili #", "Bazofili #"),
            ("Eritrociti", "Eritrociti"),
            ("Hemoglobin", "Hemoglobin"),
            ("Hematokrit", "Hematokrit"),
            ("MCV", "MCV"),
            ("MCHC", "MCHC"),
            ("MCH", "MCH"),
            ("Trombociti", "Trombociti"),
            ("MPV", "MPV"),
        ],
        "Biohemija": [
            ("Glukoza", "Glukoza"),
            ("Urea", "Urea"),
            ("Kreatinin", "Kreatinin"),
            ("Mokracna kiselina", "Mokracna kiselina"),
            ("Bilirubin ukupni", "Bilirubin ukupni"),
            ("Ukupni proteini", "Ukupni proteini"),
            ("Albumin", "Albumin"),
            ("Natrijum", "Natrijum"),
            ("Kalijum", "Kalijum"),
            ("Hloridi", "Hloridi"),
            ("Gvozdje", "Gvozdje"),
            ("AST", "AST"),
            ("ALT", "ALT"),
            ("LDH", "LDH"),
            ("CRP", "CRP"),
        ],
        "Hemijski pregled urina": [
            ("Specificna tezina", "Specificna tezina urina"),
            ("Urobilinogen", "Urobilinogen"),
            ("Askorbinska kiselina", "Askorbinska kiselina u urinu"),
            ("Proteini", "Proteini u urinu"),
            ("Bilirubin", "Bilirubin u urinu"),
            ("pH", "Urin pH"),
        ],
        "Sediment urina": [
            ("Skvamozne ep. celije", "Skvamozne ep. celije"),
            ("Kristali Ca oksalata", "Kristali Ca oksalata"),
            ("Eritrociti", "Sediment Eritrociti"),
            ("Leukociti", "Sediment Leukociti"),
            ("Bakterije", "Bakterije"),
            ("Sluz", "Sluz"),
        ],
    }

    # Mapa leukocitarne formule bez oznake (% ili #) za slučaj da OCR proguta znak % ili #
    leuko_bez_znaka = {
        "neutrofili": ("Neutrofili %", "Neutrofili #"),
        "limfociti": ("Limfociti %", "Limfociti #"),
        "monociti": ("Monociti %", "Monociti #"),
        "eozinofili": ("Eozinofili %", "Eozinofili #"),
        "bazofili": ("Bazofili %", "Bazofili #"),
    }

    linije = [l.strip() for l in tekst.splitlines() if l.strip()]
    for lin in linije:
        lin_norm = _normalizuj_liniju_za_naziv(lin)

        # Reset sekcije na početku novog prolaza
        if "=== ocr_pass_" in lin_norm or lin.startswith("--- "):
            aktivna_sekcija = "Hematologija"
            continue

        # Ignorišemo zaglavlja i potpisne linije izveštaja
        if any(skip in lin_norm for skip in [
            "mr ph", "biohemicar", "pr. datum", "vreme verifikacije",
            "licni broj", "lbo:", "dnevni br", "ext. id", "odeljenje:",
            "uputna dijagnoza", "lekar:", "izvestaj laboratorijskih"
        ]):
            continue

        # Detekcija promene sekcije na LIS izveštaju
        if "sediment" in lin_norm:
            aktivna_sekcija = "Sediment urina"
            continue
        if "hemijski" in lin_norm or ("urin" in lin_norm and "pregled" in lin_norm):
            aktivna_sekcija = "Hemijski pregled urina"
            continue
        if "biohem" in lin_norm:
            aktivna_sekcija = "Biohemija"
            continue
        if "hematolog" in lin_norm:
            aktivna_sekcija = "Hematologija"
            continue

        # Prepoznavanje sekcije i na osnovu karakterističnog referentnog raspona u liniji
        if re.search(r"4[.,]7\s*[-–]\s*7[.,]8", lin_norm):
            aktivna_sekcija = "Hemijski pregled urina"
        elif re.search(r"1[.,]003\s*[-–]\s*1[.,]04", lin_norm):
            aktivna_sekcija = "Hemijski pregled urina"
        elif re.search(r"0\s*[-–]\s*28\b", lin_norm):
            aktivna_sekcija = "Sediment urina"

        # Odvajamo levi tekstualni deo (naziv parametra, pre prvog broja rezultata) radi fuzzy provere
        m_prvi_broj = re.search(r"\b\d+(?:[.,]\d+)?\b", lin)
        levo_od_broja = lin[:m_prvi_broj.start()].strip() if m_prvi_broj else lin
        # Uklanjamo početni prefiks kolone ("K ", "S ", "U ")
        levo_bez_prefiksa = re.sub(r"^[ksuKSU]\s+", "", levo_od_broja).strip()
        ostatak_posle_naziva = lin[m_prvi_broj.start():] if m_prvi_broj else ""

        kandidati = list(sekcijski_kandidati.get(aktivna_sekcija, []))
        if aktivna_sekcija in ("Hematologija", "Biohemija"):
            druga = "Biohemija" if aktivna_sekcija == "Hematologija" else "Hematologija"
            kandidati.extend(sekcijski_kandidati[druga])

        pronadjen_kanon: Optional[str] = None

        # 1) Posebna provera za leukocitarnu formulu (% vs #) čak i kad OCR proguta % ili #
        levo_alpha = re.sub(r"[^a-z]", "", _normalizuj_liniju_za_naziv(levo_bez_prefiksa))
        for baza_naziv, (kanon_pct, kanon_hash) in leuko_bez_znaka.items():
            from difflib import SequenceMatcher
            if baza_naziv in levo_alpha or SequenceMatcher(None, levo_alpha, baza_naziv).ratio() >= 0.80:
                if "%" in levo_bez_prefiksa or "%" in lin:
                    pronadjen_kanon = kanon_pct
                elif "#" in levo_bez_prefiksa or "10^9" in lin_norm or "109" in lin_norm:
                    pronadjen_kanon = kanon_hash
                else:
                    # Ako nema ni % ni #, prvo ide % (ako još nije upisan), a drugi put #
                    pronadjen_kanon = kanon_pct if kanon_pct not in rezultati else kanon_hash
                break

        # 2) Standardno + fuzzy prepoznavanje ostalih parametara u aktivnoj sekciji
        if pronadjen_kanon is None:
            for alias, kanon in kandidati:
                if kanon in ("Neutrofili %", "Limfociti %", "Monociti %", "Eozinofili %", "Bazofili %",
                             "Neutrofili #", "Limfociti #", "Monociti #", "Eozinofili #", "Bazofili #"):
                    continue
                if kanon == "Urin pH":
                    m_ph = re.search(r"(?<![a-z])p\.?\s*h(?![a-z])", _normalizuj_liniju_za_naziv(levo_bez_prefiksa))
                    if m_ph:
                        pronadjen_kanon = "Urin pH"
                        break
                    continue
                if _poklopi_naziv_fuzzy(levo_bez_prefiksa, alias):
                    pronadjen_kanon = kanon
                    break

        if pronadjen_kanon is not None and ostatak_posle_naziva:
            pronadjen_broj = _izvuci_rezultat_iz_linije(ostatak_posle_naziva)
            if pronadjen_broj is not None:
                raw_val, tok = pronadjen_broj
                korigovana_val = round(_koriguj_izgubljenu_decimalnu_tacku(pronadjen_kanon, raw_val, tok), 2)
                if _je_fizioloski_validno(pronadjen_kanon, korigovana_val):
                    # Ako parametar još nije upisan, upisujemo ga odmah (Prolaz 1 ima prioritet)
                    if pronadjen_kanon not in rezultati:
                        rezultati[pronadjen_kanon] = korigovana_val

    return rezultati


def analiziraj_nalaz(
    uneseni_parametri: Dict[str, float],
    pol: str = "Muškarac",
    godine: int = 45,
    simptomi: str = "",
    visina_cm: float = 0.0,
    tezina_kg: float = 0.0,
) -> Dict[str, Any]:
    svi_rezultati: List[Dict[str, Any]] = []
    odstupanja: List[Dict[str, Any]] = []

    for param_raw, val in uneseni_parametri.items():
        kanon = normalizuj_naziv_parametra(param_raw)
        lis_info = dohvati_lis_opseg(kanon)
        if not lis_info:
            continue
        min_v, max_v, jed, kat, _ = lis_info
        status = oceni_lis_vrednost(kanon, float(val))
        ref_str = formatiraj_ref_tekst(kanon).replace("Ref: ", "")

        stavka = {
            "parametar": kanon,
            "kategorija": kat,
            "vrednost": round(float(val), 2),
            "jedinica": jed,
            "referentni_opseg": ref_str,
            "min": min_v,
            "max": max_v,
            "status": status,
        }
        svi_rezultati.append(stavka)
        if status != "U referentnom opsegu":
            odstupanja.append(stavka)

    indeksi: List[Dict[str, Any]] = []
    if visina_cm > 0 and tezina_kg > 0:
        bmi = tezina_kg / ((visina_cm / 100.0) ** 2)
        indeksi.append({
            "Indeks": "BMI (Indeks telesne mase)",
            "Vrednost": round(bmi, 1),
            "Referentni opseg": "18.5 - 24.9",
            "Napomena": "Izračunato na osnovu visine i težine",
        })

    upozorenja_lekovi: List[str] = []
    simp_low = (simptomi or "").lower()
    if any(k in simp_low for k in ["aspirin", "antikoag", "varfarin", "klpidogrel", "klopidogrel"]):
        upozorenja_lekovi.append("Navedena je terapija koja utiče na zgrušavanje/krvarenje – svaku promenu ili uvođenje preparata uskladite sa lekarom.")
    if any(k in simp_low for k in ["metformin", "insulin", "glukofaž", "glukofaz"]):
        upozorenja_lekovi.append("Navedena je terapija za regulaciju šećera – redovno pratite glikemiju i konsultujte lekara.")

    if not odstupanja:
        tumacenje = (
            f"**Zaključak prema LIS referentnim vrednostima:** Svi analizirani parametri ({len(svi_rezultati)}) "
            f"nalaze se u okviru referentnih opsega prikazanih na laboratorijskom nalazu."
        )
    else:
        opis_odst = ", ".join(f"{o['parametar']} ({o['vrednost']} {o['jedinica']} – {o['status']})" for o in odstupanja)
        tumacenje = (
            f"**Zaključak prema LIS referentnim vrednostima:** Od {len(svi_rezultati)} analiziranih parametara, "
            f"odstupanja su uočena kod sledećih parametara: {opis_odst}. "
            f"Nalaz je informativnog karaktera i potrebno ga je sagledati zajedno sa lekarom i kliničkom slikom."
        )

    ishrana: List[str] = []
    recepti_bilje: List[str] = []
    alternativa: List[str] = []
    preporuceni_smbk: List[Dict[str, str]] = [SMBK_KATALOG[0], SMBK_KATALOG[1]]

    for o in odstupanja:
        p = o["parametar"]
        if p in ("Hemoglobin", "Eritrociti", "Hematokrit", "Gvozdje"):
            ishrana.append("Uključiti namirnice bogate gvožđem i vitaminom C radi bolje apsorpcije, uz izbegavanje kafe i čaja neposredno uz obrok.")
            recepti_bilje.append("Blagi čaj od koprive ili šipurka kao dopuna ishrani, uz proveru statusa gvožđa i krvne slike.")
        elif p in ("Glukoza",):
            ishrana.append("Fokus na obroke sa nižim glikemijskim indeksom, više vlakana, povrća i kvalitetnih proteina uz redovne obroke.")
        elif p in ("AST", "ALT", "LDH", "Bilirubin ukupni"):
            ishrana.append("Smanjiti prženu i tešku masnu hranu i alkohol; prednost dati kuvanom povrću, žitaricama i umerenim porcijama.")
            alternativa.append("Semenu sikavice se tradicionalno pridaje uloga podrške funkciji jetre.")
            if SMBK_KATALOG[2] not in preporuceni_smbk:
                preporuceni_smbk.append(SMBK_KATALOG[2])
        elif p in ("Urea", "Kreatinin", "Urin pH", "Specificna tezina urina", "Proteini u urinu", "Sediment Leukociti", "Sediment Eritrociti", "Kristali Ca oksalata"):
            ishrana.append("Obezbediti ravnomeran unos tečnosti tokom dana i prilagoditi unos soli prema savetu lekara.")
            recepti_bilje.append("Biljni čajevi za urinarni komfor (npr. kukuruzna svila ili brezin list) uz konsultaciju sa lekarom.")

    jelovnik_7_dana = {
        "naslov": "7-dnevni okvirni jelovnik (prilagođen raznovrsnoj ishrani)",
        "dani": [
            ["Dan 1", "Ovsena kaša sa semenkama i bobičastim voćem", "Čorba od povrća, piletina ili riba, zelena salata", "Potaž od tikvica i mladog sira"],
            ["Dan 2", "Integralni tost, kuvano jaje i krastavac", "Dinstana ćuretina, integralni pirinač, kupus salata", "Grilovano povrće i komad belog mesa"],
            ["Dan 3", "Jogurt ili kefir sa chia semenkama i jabukom", "Pastrmka ili oslić, bareni krompir i blitva", "Supa od povrća i salata sa maslinovim uljem"],
            ["Dan 4", "Projara od heljde i kiselog mleka", "Juneći ili ćureći gulaš sa povrćem, zelena salata", "Omlet sa spanaćem i paradajzom"],
            ["Dan 5", "Kaša od prosa sa cimetom i kruškom", "Pečena piletina, boranija i kupus salata", "Riblja čorba ili tunjevina sa svežim povrćem"],
            ["Dan 6", "Kajgana sa pečurkama i integralnim hlebom", "Varivo od sočiva ili pasulja uz salatu", "Potaž od bundeve i mladi sir"],
            ["Dan 7", "Palačinke od integralnog brašna sa voćem", "Dinstano meso sa povrćem i salatom", "Lagana večera: kiselo mleko i povrće"],
        ],
        "lista_kupovina": [
            "Povrće: tikvice, spanać, blitva, kupus, šargarepa, krastavac, paradajz, paprika, luk",
            "Žitarice i mahunarke: ovsene pahuljice, heljda, proso, integralni pirinač, sočivo",
            "Proteini i mlečno: jaja, riba, živinsko meso, jogurt, kefir, mladi sir",
            "Dodaci: hladno ceđeno ulje, semenke, sveže voće i začinsko bilje",
        ],
    }

    datum_kontrole = (datetime.now() + timedelta(days=30)).strftime("%d.%m.%Y.")

    detaljna_tumacenja = []
    for o in odstupanja:
        dt = dohvati_detaljno_tumacenje(o["parametar"])
        smer = "SNIŽENO (Ispod referentnog opsega)" if "Ispod" in o["status"] else "POVIŠENO (Iznad referentnog opsega)"
        detaljna_tumacenja.append({
            "parametar": o["parametar"],
            "vrednost": o["vrednost"],
            "jedinica": o["jedinica"],
            "referentni_opseg": o["referentni_opseg"],
            "smer": smer,
            "sta_je": dt["sta_je"],
            "znacenje_smera": dt["nisko"] if "Ispod" in o["status"] else dt["visoko"],
            "uzroci": dt["uzroci"],
            "resavanje": dt["resavanje"],
        })

    return {
        "svi_rezultati": svi_rezultati,
        "odstupanja": odstupanja,
        "detaljna_tumacenja": detaljna_tumacenja,
        "indeksi": indeksi,
        "upozorenja_lekovi": upozorenja_lekovi,
        "ai_tumacenje": tumacenje,
        "ishrana": ishrana,
        "jelovnik_7_dana": jelovnik_7_dana,
        "recepti_bilje": recepti_bilje,
        "alternativa": alternativa,
        "preporuceni_smbk": preporuceni_smbk,
        "paket_kura": {
            "naziv": "Kompletna prirodna podrška",
            "sastav": "Brezin sok (5L) + Tinktura gljive Veselka + Tinktura sikavice",
            "opis": "Kombinacija prirodnih preparata iz ponude Bašta prirode / SMBK uz korigovanu ishranu.",
            "promo_kod": "ZDRAVLJE2026",
            "link": "https://www.smbk.rs/shop/",
        },
        "proizvodi": [],
        "sqlite_dodaci": [],
        "datum_kontrole": datum_kontrole,
    }


def uporedi_dva_nalaza(
    p_stari: Dict[str, float],
    p_novi: Dict[str, float],
    pol: str = "Muškarac",
) -> List[Dict[str, Any]]:
    zajednicki = [k for k in p_novi.keys() if k in p_stari]
    redovi: List[Dict[str, Any]] = []
    for k in zajednicki:
        v1 = float(p_stari[k])
        v2 = float(p_novi[k])
        razlika = round(v2 - v1, 2)
        promena_pct = f"{round(((v2 - v1) / v1) * 100, 1)}%" if v1 != 0 else "-"
        lis_info = dohvati_lis_opseg(k)
        redovi.append({
            "Parametar": k,
            "Stari nalaz": v1,
            "Novi nalaz": v2,
            "Promena": razlika,
            "Promena (%)": promena_pct,
            "Referentni opseg": formatiraj_ref_tekst(k).replace("Ref: ", ""),
            "Jedinica": lis_info[2] if lis_info else "",
            "Novi status": oceni_lis_vrednost(k, v2),
        })
    return redovi


def generisi_pdf_izvestaj(
    ime_pacijenta: str,
    pol: str,
    godine: int,
    rezultat_analize: Dict[str, Any],
) -> bytes:
    linije: List[str] = [
        "ANALIZA ZDRAVLJA - IZVEŠTAJ (LIS REFERENTNE VREDNOSTI)",
        f"Ime i prezime: {ime_pacijenta or 'Nije navedeno'}",
        f"Pol: {pol} | Godine: {godine}",
        f"Predloženi datum kontrole: {rezultat_analize.get('datum_kontrole', '-')}",
        "-" * 60,
        rezultat_analize.get("ai_tumacenje", "").replace("**", ""),
        "-" * 60,
        "PREGLED PARAMETARA:",
    ]
    for r in rezultat_analize.get("svi_rezultati", []):
        linije.append(
            f"- {r['parametar']}: {r['vrednost']} {r['jedinica']} (Ref: {r['referentni_opseg']}) -> {r['status']}"
        )
    if rezultat_analize.get("detaljna_tumacenja"):
        linije.append("-" * 60)
        linije.append("DETALJNO TUMAČENJE ODSTUPANJA:")
        for dt in rezultat_analize["detaljna_tumacenja"]:
            linije.append(f"* {dt['parametar']} ({dt['vrednost']} {dt['jedinica']}) - {dt['smer']}")
            linije.append(f"  Sta znaci: {dt['znacenje_smera']}")
            linije.append(f"  Moguci uzroci: {dt['uzroci']}")
            linije.append(f"  Nacin resavanja: {dt['resavanje']}")

    sadrzaj = "\n".join(linije).encode("utf-8")
    try:
        from fpdf import FPDF  # type: ignore
        pdf = FPDF()
        pdf.add_page()
        pdf.set_auto_page_break(auto=True, margin=15)
        pdf.set_font("Helvetica", size=10)
        for l in linije:
            safe_l = l.encode("latin-1", "replace").decode("latin-1")
            pdf.multi_cell(0, 6, safe_l)
        out = pdf.output(dest="S")
        if isinstance(out, (bytes, bytearray)):
            return bytes(out)
        return str(out).encode("latin-1", "replace")
    except Exception:
        return sadrzaj
