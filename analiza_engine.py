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
    """Povećava rezoluciju, kontrast i oštrinu pre OCR-a kako se ne bi gubila decimalna tačka."""
    from PIL import Image, ImageOps, ImageEnhance, ImageFilter  # type: ignore
    gray = ImageOps.grayscale(img)
    w, h = gray.size
    if w < 1800:
        scale = max(2.0, 2200.0 / max(w, 1))
        gray = gray.resize((int(w * scale), int(h * scale)), Image.Resampling.LANCZOS)
    gray = ImageOps.autocontrast(gray, cutoff=1)
    gray = ImageEnhance.Contrast(gray).enhance(1.8)
    gray = gray.filter(ImageFilter.SHARPEN)
    return gray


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
        from PIL import Image  # type: ignore
        import pytesseract  # type: ignore
        img = Image.open(io.BytesIO(file_bytes))
        pripremljena = _pripremi_sliku_za_ocr(img)
        tekst = pytesseract.image_to_string(pripremljena, lang="srp+eng", config="--oem 3 --psm 6")
        if tekst and tekst.strip():
            return tekst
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
    proverava da li token već ima tačku/zarez; ako nema, vraća vrednost u realan LIS opseg.
    """
    if "." in izvorni_token or "," in izvorni_token:
        return val

    lis_info = dohvati_lis_opseg(kanon_param)
    if not lis_info:
        return val
    min_v, max_v, _, _, _ = lis_info

    # Posebni parametri sa preciznim formatom na LIS nalazu:
    if kanon_param == "Specificna tezina urina":
        # Na nalazu je uvek 1.003 - 1.040; ako OCR pročita 103 ili 1030 -> 1.03 / 1.030
        if 100 <= val <= 106:
            return round(val / 100.0, 3)
        if 1000 <= val <= 1060:
            return round(val / 1000.0, 3)
        return val

    if kanon_param == "Bazofili #":
        # Format 0.000 - 0.200; ako OCR pročita 0060 ili 60 -> 0.060
        if val >= 1.0:
            for div in (1000.0, 100.0, 10.0):
                cand = round(val / div, 3)
                if 0.0 <= cand <= 0.5:
                    return cand
        return val

    # Parametri koji su po prirodi celi brojevi na LIS nalazu (ne delimo ih ako su u realnim granicama):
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
        return val

    # Ako je vrednost već u referentnom opsegu (ili blizu njega), ne diramo je
    gornja = max_v if max_v is not None else 10.0
    donja = min_v if min_v is not None else 0.0
    if donja * 0.5 <= val <= gornja * 1.35:
        return val

    # Ako je očigledno 10x ili 100x veće zbog izgubljene decimalne tačke (npr. 215 -> 21.5, 672 -> 67.2, 36 -> 0.36, 06 -> 0.6)
    for div in (10.0, 100.0):
        cand = round(val / div, 3)
        if donja * 0.4 <= cand <= gornja * 1.4:
            return cand

    return val


def _izvuci_rezultat_iz_linije(ostatak: str) -> Optional[Tuple[float, str]]:
    """Izvlači kolonu 'Rezultat' (prvi validan broj posle naziva parametra, pre referentnog opsega)."""
    # Uklanjamo eksponente u jedinicama (npr. 10^9/L, 10^12/L) ako bi se pojavili
    ociscen = re.sub(r"\b10\s*\^\s*\d+\s*/\s*[lL]\b", " ", ostatak)
    # Ako postoji referentni opseg oblika "20.0 - 46.0" ili "4.0-10.0", uzimamo deo PRE njega
    m_ref = re.search(r"\b\d+(?:[.,]\d+)?\s*[-–]\s*\d+(?:[.,]\d+)?\b", ociscen)
    if m_ref and m_ref.start() > 0:
        prefiks = ociscen[:m_ref.start()].strip()
        if prefiks:
            ociscen = prefiks

    tokeni = re.findall(r"(?<![a-zA-Z0-9_])[-+]?\d+[.,]\d+|(?<![a-zA-Z0-9_])[-+]?\d+(?![a-zA-Z0-9_])", ociscen)
    for tok in tokeni:
        try:
            val = float(tok.replace(",", "."))
            if val >= 0.0:
                return (val, tok)
        except ValueError:
            continue
    return None


def parsiraj_parametre_iz_teksta(tekst: str) -> Dict[str, float]:
    """
    Parsira parove naziv-vrednost iz teksta sa praćenjem aktivne sekcije
    (Hematologija, Biohemija, Hemijski pregled urina, Sediment urina) i korekcijom decimala.
    """
    rezultati: Dict[str, float] = {}
    if not tekst:
        return rezultati

    aktivna_sekcija = "Hematologija"

    # Mapiranje naziva po sekcijama da se ne pomešaju npr. Eritrociti/Leukociti u krvi i u sedimentu urina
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
            ("MCH", "MCH"),
            ("MCHC", "MCHC"),
            ("Trombociti", "Trombociti"),
            ("MPV", "MPV"),
        ],
        "Biohemija": [
            ("Glukoza", "Glukoza"),
            ("Urea", "Urea"),
            ("Kreatinin", "Kreatinin"),
            ("Mokraćna kiselina", "Mokracna kiselina"),
            ("Mokracna kiselina", "Mokracna kiselina"),
            ("Bilirubin ukupni", "Bilirubin ukupni"),
            ("Ukupni proteini", "Ukupni proteini"),
            ("Albumin", "Albumin"),
            ("Natrijum", "Natrijum"),
            ("Kalijum", "Kalijum"),
            ("Hloridi", "Hloridi"),
            ("Gvožđe", "Gvozdje"),
            ("Gvozdje", "Gvozdje"),
            ("AST", "AST"),
            ("ALT", "ALT"),
            ("LDH", "LDH"),
            ("CRP", "CRP"),
        ],
        "Hemijski pregled urina": [
            ("Specifična težina", "Specificna tezina urina"),
            ("Specificna tezina", "Specificna tezina urina"),
            ("Urobilinogen", "Urobilinogen"),
            ("Askorbinska kiselina", "Askorbinska kiselina u urinu"),
            ("Proteini", "Proteini u urinu"),
            ("Bilirubin", "Bilirubin u urinu"),
            ("pH", "Urin pH"),
        ],
        "Sediment urina": [
            ("Skvamozne ep. ćelije", "Skvamozne ep. celije"),
            ("Skvamozne ep. celije", "Skvamozne ep. celije"),
            ("Kristali Ca oksalata", "Kristali Ca oksalata"),
            ("Eritrociti", "Sediment Eritrociti"),
            ("Leukociti", "Sediment Leukociti"),
            ("Bakterije", "Bakterije"),
            ("Sluz", "Sluz"),
        ],
    }

    linije = [l.strip() for l in tekst.splitlines() if l.strip()]
    for i, lin in enumerate(linije):
        lin_low = lin.lower()

        # Detekcija promene sekcije na LIS izveštaju
        if "sediment urina" in lin_low:
            aktivna_sekcija = "Sediment urina"
            continue
        if "hemijski pregled urina" in lin_low:
            aktivna_sekcija = "Hemijski pregled urina"
            continue
        if "biohemija" in lin_low:
            aktivna_sekcija = "Biohemija"
            continue
        if "hematologija" in lin_low:
            aktivna_sekcija = "Hematologija"
            continue

        # Redosled pretrage: prvo aktivna sekcija, pa ostale sekcije (osim ako je reč o preklapajućim imenima)
        kandidati = sekcijski_kandidati.get(aktivna_sekcija, [])
        for sek_naziv, lista_k in sekcijski_kandidati.items():
            if sek_naziv != aktivna_sekcija:
                for alias, kanon in lista_k:
                    if kanon not in ("Eritrociti", "Leukociti", "Sediment Eritrociti", "Sediment Leukociti", "Glukoza", "Proteini u urinu", "Bilirubin u urinu"):
                        kandidati = kandidati + [(alias, kanon)]

        for alias, kanon in kandidati:
            a_low = alias.lower()
            if re.search(rf"(?<![a-zčćžšđ0-9]){re.escape(a_low)}(?![a-zčćžšđ0-9])", lin_low):
                idx = lin_low.find(a_low)
                ostatak = lin[idx + len(alias):]
                pronadjen = _izvuci_rezultat_iz_linije(ostatak)
                if pronadjen is None and i + 1 < len(linije):
                    pronadjen = _izvuci_rezultat_iz_linije(linije[i + 1])
                if pronadjen is not None:
                    raw_val, tok = pronadjen
                    korigovana_val = _koriguj_izgubljenu_decimalnu_tacku(kanon, raw_val, tok)
                    rezultati[kanon] = float(korigovana_val)
                break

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
            "vrednost": float(val),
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
        razlika = round(v2 - v1, 3)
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
