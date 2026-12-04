import io
import os
import re
from datetime import datetime, timedelta
from difflib import SequenceMatcher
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
        "preporuke_zdravlje": "Uvedite redovan ritam spavanja (7–8 sati), laganu jutarnju šetnju na dnevnom svetlu, doručak sa složenim ugljenim hidratima i proteinima i ravnomernu hidraciju tokom dana. Izbegavajte preskakanje obroka i prekomeran kofein u kasnijim satima.",
        "analize": ["Hemoglobin", "Eritrociti", "Hematokrit", "Glukoza", "Gvozdje", "AST", "ALT"],
        "proizvod_id": "tinktura_veselka",
    },
    "Zadržavanje tečnosti, urinarni trakt i opterećenje bubrega": {
        "savet": "Za praćenje bubrežne funkcije i urinarnog sistema proveravaju se urea, kreatinin, elektroliti, kao i hemijski pregled i sediment urina.",
        "preporuke_zdravlje": "Pijte vodu ravnomerno tokom dana (ne odjednom u velikim količinama pred spavanje), smanjite višak kuhinjske soli i prerađene hrane, i ne odlažite pražnjenje bešike. Kod učestalog peckanja ili bolova u donjem delu leđa javite se lekaru.",
        "analize": ["Urea", "Kreatinin", "Natrijum", "Kalijum", "Urin pH", "Specificna tezina urina", "Proteini u urinu", "Sediment Leukociti", "Sediment Eritrociti"],
        "proizvod_id": "brezin_sok",
    },
    "Težina u stomaku, varenje i podrška jetri": {
        "savet": "Kod tegoba sa varenjem i opterećenjem jetre prate se transaminaze, bilirubin, proteini, albumin, LDH i CRP.",
        "preporuke_zdravlje": "Jedite manje, češće i lakše obroke, ograničite prženu, veoma masnu hranu, alkohol i slatke gazirane napitke, a u ishranu uključite povrće, vlakna i gorko/začinsko bilje prema toleranciji. Posle obilnijeg obroka preporučuje se lagana šetnja umesto ležanja.",
        "analize": ["AST", "ALT", "LDH", "Bilirubin ukupni", "Ukupni proteini", "Albumin", "CRP"],
        "proizvod_id": "tinktura_sikavica",
    },
    "Vrtoglavica, nestabilnost i osećaj nesvestice": {
        "savet": "Kod vrtoglavice i nestabilnosti važno je sagledati krvnu sliku, hemoglobin i nivo šećera u krvi, kao i hidraciju i krvni pritisak.",
        "preporuke_zdravlje": "Ustajte polako iz ležećeg ili sedećeg položaja, održavajte stabilan unos tečnosti i redovne obroke kako bi glukoza ostala ujednačena. Pri naglom okretanju glave ili izraženoj vrtoglavici sedite i izbegavajte vožnju i rad na visini dok se tegoba ne proceni.",
        "analize": ["Hemoglobin", "Eritrociti", "Hematokrit", "Glukoza", "Natrijum", "Kalijum"],
        "proizvod_id": "tinktura_veselka",
    },
    "Bledilo kože i sluzokože, zadihanost pri naporu": {
        "savet": "Bledilo i brže zamaranje pri uzbrdici ili stepenicama zahtevaju proveru parametara crvene krvne loze i gvožđa.",
        "preporuke_zdravlje": "Kombinujte namirnice bogate gvožđem sa izvorima vitamina C (paprika, citrusno voće, kupus), dok kafu i crni čaj odvojite bar 1–2 sata od glavnih obroka. Tempo fizičke aktivnosti prilagodite trenutnoj toleranciji i pratite nalaz uz savet lekara.",
        "analize": ["Eritrociti", "Hemoglobin", "Hematokrit", "MCV", "MCH", "MCHC", "Gvozdje"],
        "proizvod_id": "tinktura_veselka",
    },
    "Glavobolja, napetost i umor očiju": {
        "savet": "Kod čestih glavobolja korisno je proveriti osnovnu krvnu sliku, glukozu, elektrolite i zapaljenske markere ako tegobe traju.",
        "preporuke_zdravlje": "Pravite redovne pauze od ekrana (pravilo 20-20-20), proverite osvetljenje radnog mesta, pijte dovoljno vode i obezbedite opuštanje vrata i ramena. Kod iznenadne, izuzetno jake glavobolje ili neuroloških znakova odmah potražite hitnu medicinsku pomoć.",
        "analize": ["Leukociti", "Hemoglobin", "Glukoza", "Natrijum", "CRP"],
        "proizvod_id": "brezin_sok",
    },
    "Pospanost nakon obroka i oscilacije energije": {
        "savet": "Izražena pospanost posle jela povezuje se sa regulacijom glukoze u krvi, sastavom obroka i opštim metaboličkim statusom.",
        "preporuke_zdravlje": "U svaki obrok uključite izvor proteina, zdravih masti i vlakana, a smanjite rafinisane šećere i velika prejedanja odjednom. Kratka šetnja od 10–15 minuta nakon obroka pomaže stabilnijem osećaju energije.",
        "analize": ["Glukoza", "AST", "ALT", "Hemoglobin", "CRP"],
        "proizvod_id": "tinktura_sikavica",
    },
    "Nadutost, gasovi i osećaj prevremenog sitosti": {
        "savet": "Kod nadutosti i sporijeg varenja korisno je proveriti parametre funkcije jetre, osnovnu biohemiju i opšte zapaljenske pokazatelje.",
        "preporuke_zdravlje": "Jedite sporije, dobro žvaćite hranu i pratite koje namirnice vam najčešće izazivaju nadutost (mahunarke, kupus, gazirana pića, zaslađivači). Uvedite redovnu umerenu fizičku aktivnost i izbegavajte kasne obilne večere.",
        "analize": ["AST", "ALT", "Bilirubin ukupni", "Ukupni proteini", "Albumin", "CRP"],
        "proizvod_id": "tinktura_sikavica",
    },
    "Grčevi u mišićima i noćno zatezanje listova": {
        "savet": "Grčevi u mišićima često prate disbalans elektrolita, dehidrataciju ili opterećenje bubrega i metabolizma.",
        "preporuke_zdravlje": "Nadoknađujte tečnost tokom dana, posebno po toplijem vremenu ili fizičkom naporu, i uključite u ishranu namirnice bogate kalijumom i magnezijumom. Pre spavanja uradite blago istezanje listova i održavajte toplotu nogu.",
        "analize": ["Natrijum", "Kalijum", "Hloridi", "Urea", "Kreatinin", "Glukoza"],
        "proizvod_id": "brezin_sok",
    },
    "Osećaj žeđi, suva usta i učestalo mokrenje": {
        "savet": "Pojačana žeđ i učestalo mokrenje zahtevaju proveru glukoze u krvi, bubrežnih parametara, elektrolita i kompletnog nalaza urina.",
        "preporuke_zdravlje": "Smanjite zaslađene napitke i višak soli, pratite dnevni unos tečnosti i zabeležite koliko često i u kojim količinama mokrite. Ukoliko tegobe traju nekoliko dana ili su praćene gubitkom težine, obratite se lekaru.",
        "analize": ["Glukoza", "Urea", "Kreatinin", "Natrijum", "Urin pH", "Specificna tezina urina", "Proteini u urinu"],
        "proizvod_id": "brezin_sok",
    },
    "Peckanje ili učestalo mokrenje i neprijatan miris urina": {
        "savet": "Tegobe pri mokrenju nalažu pregled hemijskog sastava i sedimenta urina (eritrociti, leukociti, bakterije, kristali) uz procenu lekara.",
        "preporuke_zdravlje": "Povećajte unos vode radi prirodnog ispiranja urinarnih puteva, održavajte redovnu higijenu i ne zadržavajte urin. Ako se jave povišena temperatura, jeza ili bol u slabinama, neophodan je hitan lekarski pregled.",
        "analize": ["Urin pH", "Specificna tezina urina", "Proteini u urinu", "Sediment Leukociti", "Sediment Eritrociti", "Bakterije"],
        "proizvod_id": "brezin_sok",
    },
    "Zamućen urin ili talog / kristali u urinu": {
        "savet": "Kod zamućenog urina ili sumnje na kristale i pesak važno je uraditi kompletan pregled i sediment urina, kao i ureu, kreatinin i mokraćnu kiselinu.",
        "preporuke_zdravlje": "Obezbedite ravnomernu hidraciju tokom celog dana, ograničite prekomeran unos namirnica bogatih oksalatima i purinima (iznutrice, koncentrovani bujoni, previše slatkih napitaka) i prilagodite ishranu prema nalazu urina.",
        "analize": ["Urin pH", "Specificna tezina urina", "Sediment Eritrociti", "Sediment Leukociti", "Kristali Ca oksalata", "Mokracna kiselina", "Kreatinin"],
        "proizvod_id": "brezin_sok",
    },
    "Otok zglobova, stopala ili kapaka (zadržavanje vode)": {
        "savet": "Kod otoka mekih tkiva proveravaju se bubrežni parametri, proteini i albumin u krvi, elektroliti, CRP i nalaz urina.",
        "preporuke_zdravlje": "Ograničite unos soli, povremeno podignite noge u sedećem ili ležećem položaju i izbegavajte dugotrajno sedenje ili stajanje bez kretanja. Kod iznenadnog otoka jedne noge, bola ili otežanog disanja odmah se javite lekaru.",
        "analize": ["Kreatinin", "Urea", "Ukupni proteini", "Albumin", "Natrijum", "Kalijum", "CRP", "Proteini u urinu"],
        "proizvod_id": "brezin_sok",
    },
    "Česte prehlade, pad imuniteta i sklonost infekcijama": {
        "savet": "Kod ponavljanih infekcija ili slabijeg oporavka proverava se kompletna krvna slika sa leukocitarnom formulom i CRP.",
        "preporuke_zdravlje": "Prioritet dajte kvalitetnom snu, svakodnevnom boravku na svežem vazduhu i raznovrsnoj ishrani bogatoj povrćem, voćem, proteinima i cinkom. Izbegavajte premorenost i hronični stres, a kod povišene temperature pratite stanje uz savet lekara.",
        "analize": ["Leukociti", "Neutrofili %", "Limfociti %", "Monociti %", "Neutrofili #", "Limfociti #", "CRP"],
        "proizvod_id": "tinktura_veselka",
    },
    "Alergijske reakcije, svrab kože ili kijanje": {
        "savet": "Kod alergijskih manifestacija i kožnih reakcija korisno je proveriti kompletnu krvnu sliku (posebno eozinofile i bazofile) i CRP.",
        "preporuke_zdravlje": "Smanjite izloženost poznatim alergenima (polen, grinje, prašina, dlaka kućnih ljubimaca), redovno provetravajte prostorije i koristite blage, neparfemisane preparate za negu kože. Kod gušenja, otoka usana ili jezika hitno potražite lekarsku pomoć.",
        "analize": ["Leukociti", "Eozinofili %", "Bazofili %", "Eozinofili #", "Bazofili #", "CRP"],
        "proizvod_id": "tinktura_veselka",
    },
    "Bol i ukočenost u zglobovima ili leđima": {
        "savet": "Kod bolova i ukočenosti u zglobovima i kičmi korisno je proveriti zapaljenske markere (CRP, LDH), mokraćnu kiselinu i osnovnu krvnu sliku.",
        "preporuke_zdravlje": "Kombinujte blage, bezbedne vežbe mobilnosti i jačanja trupa sa kratkim šetnjama, izbegavajući nagle pokrete i podizanje teškog tereta iz pogrbljenog položaja. U Režimu 4 možete izabrati ciljani program vežbi prema regiji.",
        "analize": ["CRP", "LDH", "Mokracna kiselina", "Leukociti", "Trombociti"],
        "proizvod_id": "tinktura_veselka",
    },
    "Težina u desnom rebrenom luku ili mučnina posle masne hrane": {
        "savet": "Ove tegobe zahtevaju proveru jetrenih enzima (AST, ALT, LDH), bilirubina, proteina, albumina i CRP-a.",
        "preporuke_zdravlje": "Izaberite kuvanu, dinstanu ili pečenu hranu sa malo ulja, izbegavajte pohovana jela, teške sosove i alkohol, i rasporedite obroke na manje porcije. Kod oštrog bola ispod desnog rebarnog luka, žutice ili povraćanja javite se lekaru.",
        "analize": ["AST", "ALT", "LDH", "Bilirubin ukupni", "Ukupni proteini", "Albumin", "CRP"],
        "proizvod_id": "tinktura_sikavica",
    },
    "Sklonost modricama ili duže zaustavljanje krvarenja": {
        "savet": "Pojava učestalih modrica bez većeg udarca ili produženo krvarenje zahteva proveru trombocita i kompletne krvne slike.",
        "preporuke_zdravlje": "Izbegavajte rizične aktivnosti i udarce, budite oprezni pri upotrebi preparata ili lekova koji utiču na zgrušavanje krvi i obavezno uradite kontrolu krvne slike. Kod spontanih krvarenja iz nosa, desni ili tamne stolice odmah se javite lekaru.",
        "analize": ["Trombociti", "MPV", "Eritrociti", "Hemoglobin", "Hematokrit", "Leukociti"],
        "proizvod_id": "tinktura_veselka",
    },
    "Osećaj lupanja srca, nervoza i unutrašnji nemir": {
        "savet": "Kod osećaja lupanja srca i napetosti korisno je proveriti elektrolite (kalijum, natrijum, hloride), glukozu, osnovnu krvnu sliku i CRP.",
        "preporuke_zdravlje": "Ograničite kofein, energetska pića, nikotin i alkohol, uvodite tehnike sporog disanja i redovne šetnje na svežem vazduhu. Ako lupanje srca prate bol u grudima, gušenje ili vrtoglavica, neophodan je hitan pregled.",
        "analize": ["Kalijum", "Natrijum", "Hloridi", "Glukoza", "Hemoglobin", "CRP"],
        "proizvod_id": "brezin_sok",
    },
    "Loš san, jutarnji umor i teže buđenje": {
        "savet": "Kod dugotrajnog lošeg sna i jutarnje iscrpljenosti korisno je proveriti kompletnu krvnu sliku, glukozu, parametre jetre i osnovne elektrolite.",
        "preporuke_zdravlje": "Ležite i budite se u približno isto vreme svakog dana, isključite jake ekrane bar 45–60 minuta pre spavanja i neka spavaća soba bude prohladna, tiha i zamračena. Izbegavajte teške obroke i kofein u drugom delu dana.",
        "analize": ["Hemoglobin", "Leukociti", "Glukoza", "AST", "ALT", "Natrijum"],
        "proizvod_id": "tinktura_sikavica",
    },
    "Suva koža, ispucale usne i krti nokti": {
        "savet": "Suvoća kože i promena kvaliteta noktiju mogu pratiti manjak tečnosti, nutritivne deficite ili opterećenje metabolizma.",
        "preporuke_zdravlje": "Pijte dovoljno vode tokom dana, koristite blage sindete umesto jakih sapuna i nanosite hidratantnu kremu odmah nakon tuširanja dok je koža blago vlažna. U ishranu uključite zdrave masti, povrće i dovoljan unos proteina.",
        "analize": ["Hemoglobin", "Gvozdje", "Ukupni proteini", "Albumin", "Glukoza", "Specificna tezina urina"],
        "proizvod_id": "brezin_sok",
    },
    "Pad koncentracije, rasejanost i 'moždana magla'": {
        "savet": "Kod slabije koncentracije i mentalnog zamora korisno je proveriti hemoglobin, gvožđe, glukozu, osnovnu krvnu sliku i parametre jetre.",
        "preporuke_zdravlje": "Radite u blokovima uz kratke pauze, obezbedite redovan san i unos tečnosti, i izbegavajte dugotrajan rad bez odmora. Kratka šetnja ili istezanje tokom dana često poboljšavaju mentalnu bistrinu.",
        "analize": ["Hemoglobin", "Eritrociti", "MCV", "Gvozdje", "Glukoza", "AST", "ALT"],
        "proizvod_id": "tinktura_veselka",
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


def _dostupni_tesseract_jezici() -> str:
    """Proverava instalirane Tesseract jezike na sistemu (srp+eng ili eng fallback)."""
    try:
        import pytesseract  # type: ignore
        langs = set(pytesseract.get_languages(config=""))
        if "srp" in langs and "eng" in langs:
            return "srp+eng"
        if "srp" in langs:
            return "srp"
        if "eng" in langs:
            return "eng"
    except Exception:
        pass
    return "eng"


def _pripremi_sliku_za_ocr(img, binarizuj: bool = False):
    """
    Priprema fotografiju laboratorijskog nalaza (EXIF rotacija, skaliranje na min 2200px širine,
    blago pojačanje kontrasta i opciona adaptivna/Otsu binarizacija za tanak font štampača).
    """
    from PIL import Image, ImageOps, ImageEnhance  # type: ignore
    img = ImageOps.exif_transpose(img)
    gray = ImageOps.grayscale(img)
    w, h = gray.size
    if w < 2200:
        scale = 2200.0 / max(w, 1)
        gray = gray.resize((int(w * scale), int(h * scale)), Image.Resampling.LANCZOS)
    gray = ImageOps.autocontrast(gray, cutoff=1)
    gray = ImageEnhance.Contrast(gray).enhance(1.35)
    gray = ImageEnhance.Sharpness(gray).enhance(1.25)
    if binarizuj:
        # Adaptivno / blokovsko pražnjenje po lokalnom proseku da senka papira ne pokvari OCR
        try:
            import numpy as np  # type: ignore
            arr = np.array(gray, dtype=np.float32)
            # Brza aproksimacija lokalne pozadine pomoću umanjene i uvećane slike
            small = gray.resize((max(1, gray.width // 32), max(1, gray.height // 32)), Image.Resampling.BILINEAR)
            bg = np.array(small.resize(gray.size, Image.Resampling.BILINEAR), dtype=np.float32)
            diff = bg - arr
            bw = np.where(diff > 14.0, 0, 255).astype(np.uint8)
            return Image.fromarray(bw, mode="L")
        except Exception:
            return gray.point(lambda p: 0 if p < 165 else 255, mode="L")
    return gray


def _izvuci_redove_sa_koordinatama(img, lang_str: str = "eng", psm: int = 6) -> List[str]:
    """
    Koristi pytesseract image_to_data da rekonstruiše redove po Y-koordinati (sa korekcijom nagiba papira
    i dinamičkom tolerancijom po visini slova), što sprečava mešanje susednih redova u tabeli nalaza.
    """
    import pytesseract  # type: ignore
    cfg = f"--oem 3 --psm {psm}"
    try:
        data = pytesseract.image_to_data(img, lang=lang_str, config=cfg, output_type=pytesseract.Output.DICT)
    except Exception:
        data = pytesseract.image_to_data(img, lang="eng", config=cfg, output_type=pytesseract.Output.DICT)

    n = len(data.get("text", []))
    reci = []
    for i in range(n):
        txt = (data["text"][i] or "").strip()
        if not txt:
            continue
        conf_raw = str(data["conf"][i]).strip()
        try:
            conf = float(conf_raw)
        except ValueError:
            conf = 0.0
        # Zadržavamo kratke oznake (K, S, U, L, H, %, #, pH) i brojeve čak i pri nižem confidence-u
        if conf < 10 and len(txt) > 2 and not any(c.isdigit() for c in txt):
            continue
        x = int(data["left"][i])
        y = int(data["top"][i])
        w = int(data["width"][i])
        h = int(data["height"][i])
        reci.append({"text": txt, "x": x, "y": y, "yc": y + h / 2.0, "xc": x + w / 2.0, "h": h, "w": w})

    if not reci:
        return []

    # Procena blagog nagiba stranice (dy/dx) iz linija sa više reči radi preciznog spajanja kolona
    slika_sirina = max(r["x"] + r["w"] for r in reci) or 2000
    prosecna_visina = sum(r["h"] for r in reci) / max(len(reci), 1)
    prag_y = max(9.0, prosecna_visina * 0.58)

    reci.sort(key=lambda r: (r["yc"], r["x"]))
    redovi_reci: List[List[Dict[str, Any]]] = []
    for r in reci:
        najbolji_idx = -1
        najmanja_razlika = prag_y + 1.0
        for idx_red, red in enumerate(redovi_reci):
            yc_reda = sum(item["yc"] for item in red) / len(red)
            razlika = abs(r["yc"] - yc_reda)
            if razlika <= prag_y and razlika < najmanja_razlika:
                najmanja_razlika = razlika
                najbolji_idx = idx_red
        if najbolji_idx >= 0:
            redovi_reci[najbolji_idx].append(r)
        else:
            redovi_reci.append([r])

    redovi_reci.sort(key=lambda red: sum(item["yc"] for item in red) / len(red))
    linije_out: List[str] = []
    for red in redovi_reci:
        red.sort(key=lambda item: item["x"])
        linije_out.append(" ".join(item["text"] for item in red))
    return linije_out


def _ocr_putem_easyocr_ili_rapidocr(file_bytes: bytes) -> List[str]:
    """Opcioni fallback ako Tesseract nije dostupan u okruženju, a instaliran je rapidocr_onnxruntime ili easyocr."""
    try:
        from rapidocr_onnxruntime import RapidOCR  # type: ignore
        import numpy as np  # type: ignore
        from PIL import Image, ImageOps  # type: ignore
        img = ImageOps.exif_transpose(Image.open(io.BytesIO(file_bytes))).convert("RGB")
        engine = RapidOCR()
        res, _ = engine(np.array(img))
        if not res:
            return []
        stavke = []
        for box, txt, score in res:
            ys = [pt[1] for pt in box]
            xs = [pt[0] for pt in box]
            yc = sum(ys) / len(ys)
            h = max(ys) - min(ys)
            stavke.append({"text": txt.strip(), "x": min(xs), "yc": yc, "h": max(h, 12.0)})
        stavke.sort(key=lambda r: (r["yc"], r["x"]))
        prag = max(10.0, (sum(s["h"] for s in stavke) / len(stavke)) * 0.58)
        redovi: List[List[Dict[str, Any]]] = []
        for s in stavke:
            smesten = False
            for red in redovi:
                yc_r = sum(i["yc"] for i in red) / len(red)
                if abs(s["yc"] - yc_r) <= prag:
                    red.append(s)
                    smesten = True
                    break
            if not smesten:
                redovi.append([s])
        redovi.sort(key=lambda r: sum(i["yc"] for i in r) / len(r))
        return [" ".join(i["text"] for i in sorted(r, key=lambda k: k["x"])) for r in redovi]
    except Exception:
        return []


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
        lang_str = _dostupni_tesseract_jezici()

        # Prolaz 1: rekonstrukcija redova po Y-koordinatama na uvećanoj, kontrastnoj slici (PSM 6)
        pripremljena = _pripremi_sliku_za_ocr(img, binarizuj=False)
        redovi_1 = _izvuci_redove_sa_koordinatama(pripremljena, lang_str=lang_str, psm=6)

        # Prolaz 2: adaptivno binarizovana slika (odlično izvlači tanak font kod CRP, ALT, LDH, Urin pH, Sediment)
        binarizovana = _pripremi_sliku_za_ocr(img, binarizuj=True)
        redovi_2 = _izvuci_redove_sa_koordinatama(binarizovana, lang_str=lang_str, psm=6)

        # Prolaz 3: originalna slika sa PSM 4 (jedna kolona promenljive širine)
        redovi_3 = _izvuci_redove_sa_koordinatama(img, lang_str=lang_str, psm=4)

        kombinovano = []
        if redovi_1:
            kombinovano.append("=== OCR_PASS_1 ===")
            kombinovano.extend(redovi_1)
        if redovi_2:
            kombinovano.append("=== OCR_PASS_2 ===")
            kombinovano.extend(redovi_2)
        if redovi_3:
            kombinovano.append("=== OCR_PASS_3 ===")
            kombinovano.extend(redovi_3)

        if kombinovano:
            return "\n".join(kombinovano)

        tekst_fallback = pytesseract.image_to_string(img, lang=lang_str)
        if tekst_fallback and tekst_fallback.strip():
            return tekst_fallback
    except Exception:
        pass

    # Fallback ako Tesseract nije dostupan
    rapid_redovi = _ocr_putem_easyocr_ili_rapidocr(file_bytes)
    if rapid_redovi:
        return "=== OCR_PASS_1 ===\n" + "\n".join(rapid_redovi)
    return ""


def _koriguj_izgubljenu_decimalnu_tacku(kanon_param: str, val: float, izvorni_token: str) -> float:
    """
    Ako je OCR na fotografiji progutao decimalnu tačku (npr. '215' umesto '21.5' za Limfociti %,
    '95' umesto '9.5' za Leukociti, '103' umesto '1.03' za Specifičnu težinu urina,
    '37' umesto '3.7' za Glukozu, '06' umesto '0.6' za Bazofili % ili Askorbinsku kiselinu),
    vraća vrednost u realan LIS opseg i zaokružuje na najviše 2 decimale.
    """
    if "." in izvorni_token or "," in izvorni_token:
        return round(val, 2)

    lis_info = dohvati_lis_opseg(kanon_param)
    if not lis_info:
        return round(val, 2)
    min_v, max_v, _, _, _ = lis_info

    # Poseban slučaj: vodeća nula bez tačke (npr. "06" -> 0.6, "036" -> 0.36, "044" -> 0.44, "0060" -> 0.06)
    if izvorni_token.startswith("0") and len(izvorni_token) >= 2:
        try:
            cand_zero = round(float("0." + izvorni_token[1:]), 2)
            if _je_fizioloski_validno(kanon_param, cand_zero):
                return cand_zero
        except ValueError:
            pass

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
    """Proverava da li je očitana vrednost fiziološki moguća za dati parametar."""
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
    """
    Izvlači kolonu 'Rezultat' (prvi validan broj posle naziva parametra, pre referentnog opsega).
    Otporno na OCR spajanje slova i brojeva (npr. '3.7L', '115L', '135L', '87H', '1.031.003').
    """
    # Uklanjamo datume i jedinice tipa 10^9/L, 10^12/L
    ociscen = re.sub(r"\b\d{1,2}\.\d{1,2}\.\d{2,4}\.?\b", " ", ostatak)
    ociscen = re.sub(r"\b10\s*\^?\s*(?:9|12)\s*/\s*[lL]\b", " ", ociscen)

    # Odvajamo referentni raspon ako postoji (npr. "4.1 - 5.9", "120 - 157", "< 6.0", "< 0.1")
    m_ref = re.search(r"(?:(?<![a-zA-Z0-9_])\d+(?:[.,]\d+)?\s*[-–—]\s*\d+(?:[.,]\d+)?\b|<\s*\d+(?:[.,]\d+)?)", ociscen)
    if m_ref and m_ref.start() > 0:
        prefiks = ociscen[:m_ref.start()].strip()
        if prefiks:
            ociscen = prefiks

    # Ako u prefiksu stoji Neg / Negativan / Pozitivan (npr. Proteini = Neg, Bilirubin = Neg), to nije numerička vrednost
    if re.search(r"\b(neg|negativan|pozitivan|poz)\b", ociscen, flags=re.IGNORECASE):
        return None

    # Dozvoljavamo da posle broja odmah stoji flag L ili H (npr. 115L, 3.7L, 87H)
    tokeni = re.findall(r"(?<![a-zA-Z0-9_])[-+]?\d+[.,]\d+(?=[lLhH]?\b|[^0-9.,])|(?<![a-zA-Z0-9_])[-+]?\d+(?=[lLhH]?\b|[^0-9.,])", ociscen)
    for tok in tokeni:
        try:
            val = float(tok.replace(",", "."))
            if val >= 0.0:
                return (val, tok)
        except ValueError:
            continue
    return None


def _normalizuj_liniju_za_naziv(lin: str) -> str:
    """Normalizuje dijakritike, latinicu/ćirilicu i tipične OCR zamene slova radi pouzdanog uparivanja."""
    s = lin.lower()
    # Ćirilica -> latinica (za slučaj da srp OCR pročita ćirilične znakove)
    cir_map = {
        "а": "a", "б": "b", "в": "v", "г": "g", "д": "d", "ђ": "dj", "е": "e",
        "ж": "z", "з": "z", "и": "i", "ј": "j", "к": "k", "л": "l", "љ": "lj",
        "м": "m", "н": "n", "њ": "nj", "о": "o", "п": "p", "р": "r", "с": "s",
        "т": "t", "ћ": "c", "у": "u", "ф": "f", "х": "h", "ц": "c", "ч": "c",
        "џ": "dz", "ш": "s",
    }
    for k, v in cir_map.items():
        s = s.replace(k, v)
    repl = {"č": "c", "ć": "c", "ž": "z", "š": "s", "đ": "dj"}
    for k, v in repl.items():
        s = s.replace(k, v)
    # OCR zamene unutar reči: '0' -> 'o', '1' -> 'l' kada je okruženo slovima
    s = re.sub(r"(?<=[a-z])0(?=[a-z])", "o", s)
    s = re.sub(r"(?<=[a-z])1(?=[a-z])", "l", s)
    return s


def _poklopi_naziv_fuzzy(tekst_naziva: str, kandidat_alias: str) -> bool:
    """Proverava tačno ili približno (fuzzy) poklapanje naziva parametra na OCR tekstu."""
    t = _normalizuj_liniju_za_naziv(tekst_naziva).strip()
    a = _normalizuj_liniju_za_naziv(kandidat_alias).strip()
    if not t or not a:
        return False
    if a in t:
        return True

    t_alpha = re.sub(r"[^a-z\s.]", "", t).strip()
    a_alpha = re.sub(r"[^a-z\s.]", "", a).strip()
    if not t_alpha or not a_alpha:
        return False

    # Kratke skraćenice (MCV, MCH, MCHC, MPV, AST, ALT, LDH, CRP)
    if len(a_alpha) <= 4:
        # Provera reči u t_alpha (npr. "alt", "ast", "ldh", "crp", "mcv", "mch", "mchc", "mpv")
        reci = t_alpha.split()
        for r in reci:
            if r == a_alpha:
                return True
            if len(a_alpha) >= 3 and len(r) == len(a_alpha) and SequenceMatcher(None, r, a_alpha).ratio() >= 0.75:
                return True
        return False

    if len(a_alpha) >= 5 and len(t_alpha) >= 4:
        ratio = SequenceMatcher(None, t_alpha, a_alpha).ratio()
        if ratio >= 0.74:
            return True
    return False


def _detektuj_sekciju_po_ref_opsegu(lin_norm: str) -> Optional[str]:
    """
    Prepoznaje sekciju (Hematologija, Biohemija, Hemijski pregled urina, Sediment urina)
    na osnovu karakterističnog referentnog opsega ili jedinice u samom redu.
    Ovo rešava prelaz sa Biohemije na Urin i sa Hemijskog pregleda na Sediment urina
    čak i ako OCR preskoči naslov sekcije!
    """
    # Hematologija specifični opsezi
    if re.search(r"4[.,]0\s*[-–]\s*10[.,]0", lin_norm) or re.search(r"3[.,]80\s*[-–]\s*5[.,]10", lin_norm):
        return "Hematologija"
    if re.search(r"120\s*[-–]\s*157", lin_norm) or re.search(r"0[.,]35\s*[-–]\s*0[.,]47", lin_norm):
        return "Hematologija"
    if re.search(r"80[.,]0\s*[-–]\s*97[.,]0", lin_norm) or re.search(r"26[.,]0\s*[-–]\s*33[.,]5", lin_norm):
        return "Hematologija"
    if re.search(r"310\s*[-–]\s*360", lin_norm) or re.search(r"140\s*[-–]\s*400", lin_norm) or re.search(r"6[.,]9\s*[-–]\s*10[.,]6", lin_norm):
        return "Hematologija"

    # Biohemija specifični opsezi
    if re.search(r"4[.,]1\s*[-–]\s*5[.,]9", lin_norm) or re.search(r"2[.,]5\s*[-–]\s*7[.,]7", lin_norm):
        return "Biohemija"
    if re.search(r"43\s*[-–]\s*88", lin_norm) or re.search(r"155\s*[-–]\s*387", lin_norm):
        return "Biohemija"
    if re.search(r"3[.,]0\s*[-–]\s*21[.,]0", lin_norm) or re.search(r"64\s*[-–]\s*82", lin_norm) or re.search(r"34\s*[-–]\s*52", lin_norm):
        return "Biohemija"
    if re.search(r"136\s*[-–]\s*146", lin_norm) or re.search(r"3[.,]5\s*[-–]\s*5[.,]1", lin_norm) or re.search(r"98\s*[-–]\s*109", lin_norm):
        return "Biohemija"
    if re.search(r"9[.,]0\s*[-–]\s*30[.,]4", lin_norm) or re.search(r"0\s*[-–]\s*40\b", lin_norm) or re.search(r"0\s*[-–]\s*55\b", lin_norm):
        return "Biohemija"
    if re.search(r"35\s*[-–]\s*248", lin_norm) or re.search(r"<\s*6[.,]0", lin_norm):
        return "Biohemija"

    # Hemijski pregled urina specifični opsezi
    if re.search(r"4[.,]7\s*[-–]\s*7[.,]8", lin_norm) or re.search(r"1[.,]003\s*[-–]\s*1[.,]04", lin_norm):
        return "Hemijski pregled urina"
    if re.search(r"<\s*0[.,]1\b", lin_norm) or re.search(r"0[.,]0\s*[-–]\s*17[.,]0", lin_norm) or re.search(r"0\s*[-–]\s*6\b", lin_norm):
        return "Hemijski pregled urina"

    # Sediment urina specifični opsezi i jedinice (Ery/uL, Leu/uL, 0-17, 0-28, 0-20)
    if "ery/ul" in lin_norm or "leu/ul" in lin_norm:
        return "Sediment urina"
    if re.search(r"0\s*[-–]\s*28\b", lin_norm) or re.search(r"0\s*[-–]\s*20\b", lin_norm):
        return "Sediment urina"
    if re.search(r"(?<!\.)\b0\s*[-–]\s*17\b(?!\.)", lin_norm) and "neg" not in lin_norm:
        return "Sediment urina"

    return None


def parsiraj_parametre_iz_teksta(tekst: str) -> Dict[str, float]:
    """
    Parsira parove naziv-vrednost iz teksta sa praćenjem aktivne sekcije (i po naslovu i po referentnom
    opsegu/prefiksu U/K/S), fuzzy prepoznavanjem naziva i korekcijom decimala.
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

        # Reset sekcije na početku novog prolaza ili novog fajla
        if "=== ocr_pass_" in lin_norm or lin.startswith("--- "):
            aktivna_sekcija = "Hematologija"
            continue

        # Ignorišemo zaglavlja i potpisne linije izveštaja
        if any(skip in lin_norm for skip in [
            "mr ph", "biohemicar", "pr. datum", "vreme verifikacije",
            "licni broj", "lbo:", "dnevni br", "ext. id", "odeljenje:",
            "uputna dijagnoza", "lekar:", "izvestaj laboratorijskih",
            "rezultati analiza su kompjuterski", "ob jagodina", "laboratorija ambulanta"
        ]):
            continue

        # Detekcija promene sekcije na osnovu naslova na LIS izveštaju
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

        # Prepoznavanje sekcije po referentnom rasponu / jedinici u samoj liniji
        sekcija_iz_ref = _detektuj_sekciju_po_ref_opsegu(lin_norm)
        if sekcija_iz_ref:
            aktivna_sekcija = sekcija_iz_ref
        elif re.match(r"^[uU]\s+", lin) and aktivna_sekcija not in ("Hemijski pregled urina", "Sediment urina"):
            # Prefiks kolone "U " na LIS nalazu označava Urin
            aktivna_sekcija = "Hemijski pregled urina"
        elif re.match(r"^[sS]\s+", lin) and aktivna_sekcija == "Hematologija":
            # Prefiks kolone "S " na LIS nalazu označava Serum (Biohemija)
            aktivna_sekcija = "Biohemija"

        # Odvajamo levi tekstualni deo (naziv parametra, pre prvog broja rezultata)
        m_prvi_broj = re.search(r"(?<![a-zA-Z0-9_])\d+(?:[.,]\d+)?(?=[lLhH]?\b|[^0-9.,])", lin)
        levo_od_broja = lin[:m_prvi_broj.start()].strip() if m_prvi_broj else lin
        # Uklanjamo početni prefiks kolone ("K ", "S ", "U ")
        levo_bez_prefiksa = re.sub(r"^[ksuKSU]\s+", "", levo_od_broja).strip()
        ostatak_posle_naziva = lin[m_prvi_broj.start():] if m_prvi_broj else ""

        kandidati = list(sekcijski_kandidati.get(aktivna_sekcija, []))
        if aktivna_sekcija in ("Hematologija", "Biohemija"):
            druga = "Biohemija" if aktivna_sekcija == "Hematologija" else "Hematologija"
            kandidati.extend(sekcijski_kandidati[druga])
        elif aktivna_sekcija in ("Hemijski pregled urina", "Sediment urina"):
            druga_urin = "Sediment urina" if aktivna_sekcija == "Hemijski pregled urina" else "Hemijski pregled urina"
            kandidati.extend(sekcijski_kandidati[druga_urin])

        pronadjen_kanon: Optional[str] = None

        # 1) Posebna provera za leukocitarnu formulu (% vs #) u Hematologiji
        if aktivna_sekcija in ("Hematologija", "Biohemija"):
            levo_alpha = re.sub(r"[^a-z]", "", _normalizuj_liniju_za_naziv(levo_bez_prefiksa))
            for baza_naziv, (kanon_pct, kanon_hash) in leuko_bez_znaka.items():
                if baza_naziv in levo_alpha or (len(levo_alpha) >= 6 and SequenceMatcher(None, levo_alpha, baza_naziv).ratio() >= 0.78):
                    if "%" in levo_bez_prefiksa or "%" in lin:
                        pronadjen_kanon = kanon_pct
                    elif "#" in levo_bez_prefiksa or "10^9" in lin_norm or "109" in lin_norm:
                        pronadjen_kanon = kanon_hash
                    else:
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
                # Razlikovanje Eritrociti / Leukociti u Hematologiji vs Sedimentu urina
                if kanon in ("Eritrociti", "Leukociti") and aktivna_sekcija in ("Hemijski pregled urina", "Sediment urina"):
                    continue
                if kanon in ("Sediment Eritrociti", "Sediment Leukociti") and aktivna_sekcija in ("Hematologija", "Biohemija"):
                    continue

                if _poklopi_naziv_fuzzy(levo_bez_prefiksa, alias):
                    pronadjen_kanon = kanon
                    break

        if pronadjen_kanon is not None and ostatak_posle_naziva:
            if pronadjen_kanon in ("Proteini u urinu", "Bilirubin u urinu") and re.search(r"\b(neg|negativan|poz|pozitivan)\b", ostatak_posle_naziva, flags=re.IGNORECASE):
                continue
            pronadjen_broj = _izvuci_rezultat_iz_linije(ostatak_posle_naziva)
            if pronadjen_broj is not None:
                raw_val, tok = pronadjen_broj
                korigovana_val = round(_koriguj_izgubljenu_decimalnu_tacku(pronadjen_kanon, raw_val, tok), 2)
                if _je_fizioloski_validno(pronadjen_kanon, korigovana_val):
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
    """
    Generiše validan PDF izveštaj u fpdf2 (sa TTF fontom za srpska slova bez zastarelog uni=True,
    i sigurnim fallback-om na čist Helvetica PDF koji uvek počinje sa %PDF-).
    """
    def _pronadji_font() -> Optional[str]:
        kandidati = [
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
            "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf",
            "C:/Windows/Fonts/arial.ttf",
            "C:/Windows/Fonts/DejaVuSans.ttf",
        ]
        for p in kandidati:
            if os.path.exists(p):
                return p
        return None

    def _ocisti_tekst(txt: Any) -> str:
        s = str(txt or "")
        s = s.replace("**", "").replace("__", "").replace("`", "").replace("\r", " ")
        return " ".join(s.split())

    def _transliterisi(txt: str) -> str:
        zamene = {
            "č": "c", "ć": "c", "ž": "z", "š": "s", "đ": "dj",
            "Č": "C", "Ć": "C", "Ž": "Z", "Š": "S", "Đ": "Dj",
            "–": "-", "—": "-", "→": "->", "•": "*", "✅": "[OK]", "🔴": "[!]", "⚠️": "[!]",
            "🛒": "", "🍵": "", "🌿": "", "🌟": "", "📦": "", "📚": "", "🎁": "",
        }
        for k, v in zamene.items():
            txt = txt.replace(k, v)
        return txt.encode("latin-1", "replace").decode("latin-1")

    def _prelomi_duge_reci(linija: str, max_len: int = 55) -> str:
        if not linija:
            return " "
        reci = linija.split(" ")
        nove = []
        for r in reci:
            if len(r) > max_len:
                nove.extend([r[i:i + max_len] for i in range(0, len(r), max_len)])
            else:
                nove.append(r)
        rez = " ".join(nove).strip()
        return rez if rez else " "

    linije: List[str] = [
        "ANALIZA ZDRAVLJA - KOMPLETAN IZVEŠTAJ",
        f"Ime i prezime: {_ocisti_tekst(ime_pacijenta) or 'Nije navedeno'}",
        f"Pol: {_ocisti_tekst(pol)} | Godine: {godine}",
        f"Predloženi datum kontrole: {_ocisti_tekst(rezultat_analize.get('datum_kontrole', '-'))}",
        "=" * 60,
        "SAŽETAK I ZAKLJUČAK ANALIZE:",
    ]

    ai_txt = str(rezultat_analize.get("ai_tumacenje", "") or "")
    if ai_txt.strip():
        for raw_l in ai_txt.splitlines():
            oc = _ocisti_tekst(raw_l)
            if oc:
                linije.append(oc)

    svi_rez = rezultat_analize.get("svi_rezultati", [])
    if svi_rez:
        linije.append("-" * 60)
        linije.append("PREGLED ANALIZIRANIH PARAMETARA:")
        for r in svi_rez:
            linije.append(
                f"- {_ocisti_tekst(r.get('parametar'))}: {r.get('vrednost')} {_ocisti_tekst(r.get('jedinica'))} "
                f"(Ref: {_ocisti_tekst(r.get('referentni_opseg'))}) -> {_ocisti_tekst(r.get('status'))}"
            )

    det_tum = rezultat_analize.get("detaljna_tumacenja", [])
    if det_tum:
        linije.append("-" * 60)
        linije.append("DETALJNO TUMAČENJE ODSTUPANJA:")
        for dt in det_tum:
            linije.append(
                f"* {_ocisti_tekst(dt.get('parametar'))} ({dt.get('vrednost')} {_ocisti_tekst(dt.get('jedinica'))}) - {_ocisti_tekst(dt.get('smer'))}"
            )
            linije.append(f"  Šta znači: {_ocisti_tekst(dt.get('znacenje_smera'))}")
            linije.append(f"  Mogući uzroci: {_ocisti_tekst(dt.get('uzroci'))}")
            linije.append(f"  Način rešavanja: {_ocisti_tekst(dt.get('resavanje'))}")

    jelovnik = rezultat_analize.get("jelovnik")
    if isinstance(jelovnik, dict):
        dani = jelovnik.get("dani", [])
        if dani:
            linije.append("-" * 60)
            linije.append("PREPORUČENI JELOVNIK:")
            for d in dani:
                if isinstance(d, (list, tuple)) and len(d) >= 4:
                    linije.append(
                        f"  {_ocisti_tekst(d[0])} | Doručak: {_ocisti_tekst(d[1])} | "
                        f"Ručak: {_ocisti_tekst(d[2])} | Večera: {_ocisti_tekst(d[3])}"
                    )
        kupovina = jelovnik.get("lista_kupovina", [])
        if kupovina:
            linije.append("  Spisak namirnica za kupovinu: " + ", ".join(_ocisti_tekst(x) for x in kupovina if _ocisti_tekst(x)))

    recepti = rezultat_analize.get("recepti_bilje", [])
    alternativa = rezultat_analize.get("alternativa", [])
    if recepti or alternativa:
        linije.append("-" * 60)
        linije.append("FITOTERAPIJA I LEKOVITO BILJE:")
        for rec in recepti:
            linije.append(f"  - Recept: {_ocisti_tekst(rec)}")
        for alt in alternativa:
            linije.append(f"  - Biljna preporuka: {_ocisti_tekst(alt)}")

    preporuceni_smbk = rezultat_analize.get("preporuceni_smbk", [])
    paket_kura = rezultat_analize.get("paket_kura")
    proizvodi = rezultat_analize.get("proizvodi", [])
    if preporuceni_smbk or paket_kura or proizvodi:
        linije.append("-" * 60)
        linije.append("PREPORUČENI PRIRODNI PREPARATI:")
        for prod in preporuceni_smbk:
            if isinstance(prod, dict):
                linije.append(
                    f"  - {_ocisti_tekst(prod.get('naziv'))} ({_ocisti_tekst(prod.get('cena'))}): "
                    f"{_ocisti_tekst(prod.get('indikacija'))} | Primena: {_ocisti_tekst(prod.get('upotreba'))}"
                )
        if isinstance(paket_kura, dict):
            linije.append(
                f"  - Paket kura: {_ocisti_tekst(paket_kura.get('naziv'))} | Sastav: {_ocisti_tekst(paket_kura.get('sastav'))} "
                f"| Kod: {_ocisti_tekst(paket_kura.get('promo_kod'))}"
            )
        for pr in proizvodi:
            linije.append(f"  - {_ocisti_tekst(pr)}")

    # Pokusaj 1: fpdf2 sa TTF fontom (bez zastarelog uni=True)
    ttf_path = _pronadji_font()
    if ttf_path:
        try:
            from fpdf import FPDF  # type: ignore
            pdf = FPDF()
            pdf.set_auto_page_break(auto=True, margin=12)
            pdf.add_page()
            pdf.add_font("SrpskiPDF", "", ttf_path)
            pdf.set_font("SrpskiPDF", size=9)
            for l in linije:
                pdf.multi_cell(0, 5, _prelomi_duge_reci(l))
            raw = pdf.output()
            pdf_bytes = bytes(raw) if isinstance(raw, (bytes, bytearray)) else str(raw).encode("latin-1", "replace")
            if pdf_bytes.startswith(b"%PDF-"):
                return pdf_bytes
        except Exception:
            pass

    # Pokusaj 2: siguran fpdf2 sa ugrađenim Helvetica fontom i transliteracijom
    try:
        from fpdf import FPDF  # type: ignore
        pdf = FPDF()
        pdf.set_auto_page_break(auto=True, margin=12)
        pdf.add_page()
        pdf.set_font("Helvetica", size=9)
        for l in linije:
            bezb = _transliterisi(_prelomi_duge_reci(l))
            pdf.multi_cell(0, 5, bezb)
        raw = pdf.output()
        pdf_bytes = bytes(raw) if isinstance(raw, (bytes, bytearray)) else str(raw).encode("latin-1", "replace")
        if pdf_bytes.startswith(b"%PDF-"):
            return pdf_bytes
    except Exception:
        pass

    # Pokusaj 3: minimalni validan PDF ako bilo šta drugo zakaže
    safe_lines = [_transliterisi(_prelomi_duge_reci(l, 50)).replace("(", "[").replace(")", "]") for l in linije[:80]]
    text_ops = ["BT", "/F1 9 Tf", "40 780 Td", "12 TL"]
    for idx_l, sl in enumerate(safe_lines):
        if idx_l == 0:
            text_ops.append(f"({sl}) Tj")
        else:
            text_ops.append(f"T* ({sl}) Tj")
    text_ops.append("ET")
    stream_data = "\n".join(text_ops).encode("latin-1", "replace")
    obj1 = b"1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n"
    obj2 = b"2 0 obj\n<< /Type /Pages /Kids [3 0 R] /Count 1 >>\nendobj\n"
    obj3 = b"3 0 obj\n<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] /Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>\nendobj\n"
    obj4 = b"4 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>\nendobj\n"
    obj5 = f"5 0 obj\n<< /Length {len(stream_data)} >>\nstream\n".encode("latin-1") + stream_data + b"\nendstream\nendobj\n"
    header = b"%PDF-1.4\n"
    offsets = []
    cur = len(header)
    for o in [obj1, obj2, obj3, obj4, obj5]:
        offsets.append(cur)
        cur += len(o)
    xref_pos = cur
    xref = [f"xref\n0 6\n0000000000 65535 f \n".encode("latin-1")]
    for off in offsets:
        xref.append(f"{off:010d} 00000 n \n".encode("latin-1"))
    trailer = f"trailer\n<< /Size 6 /Root 1 0 R >>\nstartxref\n{xref_pos}\n%%EOF\n".encode("latin-1")
    return header + b"".join([obj1, obj2, obj3, obj4, obj5]) + b"".join(xref) + trailer
