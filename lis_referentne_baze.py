from typing import Dict, Tuple, Optional, List

# Tačni nazivi parametara, jedinice mere i referentni opsezi sa LIS nalaza (OB Jagodina)
# Format vrednosti: (min_val, max_val, jedinica, kategorija, napomena)
LIS_PARAMETRI_REF: Dict[str, Tuple[Optional[float], Optional[float], str, str, str]] = {
    # ---------------- HEMATOLOGIJA (K - Krv) ----------------
    "Leukociti": (4.0, 10.0, "10^9/L", "Hematologija", ""),
    "Neutrofili %": (44.0, 72.0, "%", "Hematologija", ""),
    "Limfociti %": (20.0, 46.0, "%", "Hematologija", ""),
    "Monociti %": (2.0, 12.0, "%", "Hematologija", ""),
    "Eozinofili %": (0.0, 7.0, "%", "Hematologija", ""),
    "Bazofili %": (0.0, 1.8, "%", "Hematologija", ""),
    "Neutrofili #": (2.06, 6.50, "10^9/L", "Hematologija", ""),
    "Limfociti #": (1.20, 5.00, "10^9/L", "Hematologija", ""),
    "Monociti #": (0.10, 0.95, "10^9/L", "Hematologija", ""),
    "Eozinofili #": (0.00, 0.50, "10^9/L", "Hematologija", ""),
    "Bazofili #": (0.000, 0.200, "10^9/L", "Hematologija", ""),
    "Eritrociti": (3.80, 5.10, "10^12/L", "Hematologija", ""),
    "Hemoglobin": (120.0, 157.0, "g/L", "Hematologija", ""),
    "Hematokrit": (0.35, 0.47, "L/L", "Hematologija", ""),
    "MCV": (80.0, 97.0, "fL", "Hematologija", ""),
    "MCH": (26.0, 33.5, "pg", "Hematologija", ""),
    "MCHC": (310.0, 360.0, "g/L", "Hematologija", ""),
    "Trombociti": (140.0, 400.0, "10^9/L", "Hematologija", ""),
    "MPV": (6.9, 10.6, "fL", "Hematologija", ""),

    # ---------------- BIOHEMIJA (S - Serum) ----------------
    "Glukoza": (4.1, 5.9, "mmol/L", "Biohemija", ""),
    "Urea": (2.5, 7.7, "mmol/L", "Biohemija", ""),
    "Kreatinin": (43.0, 88.0, "umol/L", "Biohemija", ""),
    "Mokracna kiselina": (155.0, 387.0, "umol/L", "Biohemija", "Na nalazu: Mokraćna kiselina"),
    "Bilirubin ukupni": (3.0, 21.0, "umol/L", "Biohemija", ""),
    "Ukupni proteini": (64.0, 82.0, "g/L", "Biohemija", ""),
    "Albumin": (34.0, 52.0, "g/L", "Biohemija", ""),
    "Natrijum": (136.0, 146.0, "mmol/L", "Biohemija", ""),
    "Kalijum": (3.5, 5.1, "mmol/L", "Biohemija", ""),
    "Hloridi": (98.0, 109.0, "mmol/L", "Biohemija", ""),
    "Gvozdje": (9.0, 30.4, "umol/L", "Biohemija", "Na nalazu: Gvožđe"),
    "AST": (0.0, 40.0, "U/L", "Biohemija", ""),
    "ALT": (0.0, 55.0, "U/L", "Biohemija", ""),
    "LDH": (35.0, 248.0, "U/L", "Biohemija", ""),
    "CRP": (None, 6.0, "mg/L", "Biohemija", "Na nalazu referentna vrednost: < 6.0 mg/L"),

    # ---------------- HEMIJSKI PREGLED URINA (U - Urin) ----------------
    "Urin pH": (4.7, 7.8, "", "Hemijski pregled urina", "Na nalazu: pH"),
    "Specificna tezina urina": (1.003, 1.040, "", "Hemijski pregled urina", "Na nalazu: Specifična težina"),
    "Proteini u urinu": (None, 0.1, "g/L", "Hemijski pregled urina", "Na nalazu: Proteini (< 0.1 g/L, Neg)"),
    "Urobilinogen": (0.0, 17.0, "umol/L", "Hemijski pregled urina", ""),
    "Bilirubin u urinu": (0.0, 17.0, "", "Hemijski pregled urina", "Na nalazu: Bilirubin (0 - 17, Neg)"),
    "Askorbinska kiselina u urinu": (0.0, 6.0, "", "Hemijski pregled urina", "Na nalazu: Askorbinska kiselina (0 - 6)"),

    # ---------------- SEDIMENT URINA (U - Urin) ----------------
    "Sediment Eritrociti": (0.0, 17.0, "Ery/uL", "Sediment urina", "Na nalazu: Eritrociti (0 - 17 Ery/uL)"),
    "Sediment Leukociti": (0.0, 28.0, "Leu/uL", "Sediment urina", "Na nalazu: Leukociti (0 - 28 Leu/uL)"),
    "Skvamozne ep. celije": (0.0, 28.0, "", "Sediment urina", "Na nalazu: Skvamozne ep. ćelije (0 - 28)"),
    "Sluz": (0.0, 28.0, "", "Sediment urina", "Na nalazu: Sluz (0 - 28)"),
    "Bakterije": (0.0, 20.0, "", "Sediment urina", "Na nalazu: Bakterije (0 - 20)"),
    "Kristali Ca oksalata": (0.0, 17.0, "", "Sediment urina", "Na nalazu: Kristali Ca oksalata (0 - 17)"),
}

LIS_KVALITATIVNI_URIN: Dict[str, str] = {
    "Glukoza (urin)": "Negativan",
    "Ketoni - Aceton": "Negativan / +- (zavisi od uzorka)",
    "Nitriti": "Negativan (-)",
    "Hemoglobin (urin)": "Negativan (-)",
    "Leukocitna esteraza": "Negativan (-)",
}

LIS_ALIASI: Dict[str, str] = {
    "mokraćna kiselina": "Mokracna kiselina",
    "mokracna kiselina": "Mokracna kiselina",
    "gvožđe": "Gvozdje",
    "gvozdje": "Gvozdje",
    "fe": "Gvozdje",
    "ph": "Urin pH",
    "specifična težina": "Specificna tezina urina",
    "specificna tezina": "Specificna tezina urina",
    "proteini": "Proteini u urinu",
    "askorbinska kiselina": "Askorbinska kiselina u urinu",
    "skvamozne ep. ćelije": "Skvamozne ep. celije",
    "skvamozne ep. celije": "Skvamozne ep. celije",
    "kristali ca oksalata": "Kristali Ca oksalata",
}


def normalizuj_naziv_parametra(naziv: str) -> str:
    if not naziv:
        return naziv
    cist = naziv.strip()
    if cist in LIS_PARAMETRI_REF:
        return cist
    low = cist.lower()
    if low in LIS_ALIASI:
        return LIS_ALIASI[low]
    for k in LIS_PARAMETRI_REF:
        if k.lower() == low:
            return k
    return cist


def dohvati_lis_opseg(naziv: str) -> Optional[Tuple[Optional[float], Optional[float], str, str, str]]:
    kanon = normalizuj_naziv_parametra(naziv)
    return LIS_PARAMETRI_REF.get(kanon)


def grupisi_lis_parametre() -> Dict[str, List[str]]:
    grupe: Dict[str, List[str]] = {}
    for naziv, (_, _, _, kat, _) in LIS_PARAMETRI_REF.items():
        grupe.setdefault(kat, []).append(naziv)
    return grupe


def formatiraj_ref_tekst(naziv: str) -> str:
    podaci = dohvati_lis_opseg(naziv)
    if not podaci:
        return "Ref: -"
    min_v, max_v, jed, _, _ = podaci
    jed_str = f" {jed}".strip()
    if min_v is not None and max_v is not None:
        return f"Ref: {min_v} - {max_v}{(' ' + jed_str) if jed_str else ''}"
    if min_v is None and max_v is not None:
        return f"Ref: < {max_v}{(' ' + jed_str) if jed_str else ''}"
    if min_v is not None and max_v is None:
        return f"Ref: > {min_v}{(' ' + jed_str) if jed_str else ''}"
    return "Ref: -"


def oceni_lis_vrednost(naziv: str, vrednost: float) -> str:
    podaci = dohvati_lis_opseg(naziv)
    if not podaci:
        return "Nepoznat opseg"
    min_v, max_v, _, _, _ = podaci
    if min_v is not None and vrednost < min_v:
        return "Ispod referentnog opsega (L)"
    if max_v is not None and vrednost > max_v:
        return "Iznad referentnog opsega (H)"
    return "U referentnom opsegu"
