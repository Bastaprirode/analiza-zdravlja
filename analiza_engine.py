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
        tekst = pytesseract.image_to_string(img, lang="srp+eng")
        if tekst and tekst.strip():
            return tekst
    except Exception:
        pass
    return ""


def _izvuci_broj_iz_ostatka(ostatak: str) -> Optional[float]:
    # Ignorišemo oznake poput "10^9/L", "10^12/L" ispred broja ako su deo jedinice
    ociscen = re.sub(r"\b10\s*\^\s*\d+\s*/\s*[lL]\b", " ", ostatak)
    brojevi = re.findall(r"(?<!\w)[-+]?\d+[.,]\d+|(?<!\w)[-+]?\d+(?!\w)", ociscen)
    for b in brojevi:
        try:
            val = float(b.replace(",", "."))
            # Preskačemo očigledne eksponente tipa 9, 12 kada se nalaze neposredno uz 10^
            if val >= 0.0:
                return val
        except ValueError:
            continue
    return None


def parsiraj_parametre_iz_teksta(tekst: str) -> Dict[str, float]:
    """Parsira parove naziv-vrednost iz teksta (uključujući i slučaj kada je vrednost u narednom redu)."""
    rezultati: Dict[str, float] = {}
    if not tekst:
        return rezultati

    kandidati = list(LIS_PARAMETRI_REF.keys()) + [
        "Mokraćna kiselina",
        "Gvožđe",
        "Specifična težina",
        "Skvamozne ep. ćelije",
    ]
    kandidati_sorted = sorted(kandidati, key=len, reverse=True)

    linije = [l.strip() for l in tekst.splitlines() if l.strip()]
    for i, lin in enumerate(linije):
        lin_low = lin.lower()
        for kand in kandidati_sorted:
            k_low = kand.lower()
            if re.search(rf"(?<![a-zčćžšđ0-9]){re.escape(k_low)}(?![a-zčćžšđ0-9])", lin_low):
                idx = lin_low.find(k_low)
                ostatak = lin[idx + len(kand):]
                val = _izvuci_broj_iz_ostatka(ostatak)
                # Ako u istoj liniji nema broja, proveri sledeći red (često kod OCR tabela)
                if val is None and i + 1 < len(linije):
                    val = _izvuci_broj_iz_ostatka(linije[i + 1])
                if val is not None:
                    kanon = normalizuj_naziv_parametra(kand)
                    rezultati[kanon] = float(val)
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
