import io
import os
import re
from datetime import datetime, timedelta
from difflib import SequenceMatcher
from typing import Dict, Any, List, Tuple, Optional

from tumacenja_parametara import TUMACENJA_PARAMETARA, dohvati_detaljno_tumacenje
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


# =========================================================================
# PROŠIRENA BAZA: ISHRANA, 7-DNEVNI JELOVNIK I LEKOVITO BILJE / RECEPTI
# =========================================================================

PRAVILA_ISHRANE_PO_PARAMETRU: Dict[str, Dict[str, Any]] = {
    "Hemoglobin": {
        "nisko": [
            "Uključite namirnice bogate gvožđem (crveno meso u umerenim porcijama, džigerica, zeleno lisnato povrće, sočivo, pasulj, semenke bundeve) uz izvor vitamina C (paprika, limun, kivi, kupus) radi bolje apsorpcije.",
            "Kafu, crni čaj i veće količine mlečnih proizvoda odvojite najmanje 1–2 sata od obroka bogatog gvožđem jer fitati, tanini i kalcijum smanjuju apsorpciju gvožđa."
        ],
        "visoko": [
            "Održavajte redovnu i ravnomernu hidraciju tokom dana jer povišen hemoglobin često prati dehidrataciju ili gušću krv.",
            "Izbegavajte prekomeran unos soli, alkohola i zaslađenih napitaka koji dodatno opterećuju cirkulaciju i gustinu krvi."
        ]
    },
    "Eritrociti": {
        "nisko": [
            "Obezbedite dovoljan unos gvožđa, folata (zeleno lisnato povrće, mahunarke, avokado) i vitamina B12 kroz raznovrsne i nutritivno guste obroke."
        ],
        "visoko": [
            "Pijte dovoljno vode tokom dana i pratite balans tečnosti, posebno pri toplijem vremenu ili pojačanoj fizičkoj aktivnosti."
        ]
    },
    "Hematokrit": {
        "nisko": [
            "Kombinujte kvalitetne proteine, lisnato povrće i namirnice bogate gvožđem uz redovne obroke i oporavak."
        ],
        "visoko": [
            "Viši hematokrit često ukazuje na nedovoljan unos vode — rasporedite unos tečnosti tokom celog dana i ograničite prekomeran unos soli i alkohola."
        ]
    },
    "MCV": {
        "nisko": [
            "Mikrocitoza (niži MCV) najčešće ukazuje na manjak gvožđa — fokusirajte se na gvožđe + vitamin C i proverite feritin/gvožđe sa lekarom."
        ],
        "visoko": [
            "Makrocitoza (viši MCV) može pratiti manjak vitamina B12/folata ili opterećenje jetre/alkohol — ograničite alkohol i obogatite ishranu povrćem i kvalitetnim namirnicama."
        ]
    },
    "MCH": {
        "nisko": [
            "Manja količina hemoglobina po eritrocitu (niži MCH) upućuje na praćenje unosa gvožđa i vitamina C uz procenu lekara."
        ],
        "visoko": [
            "Pratiti zajedno sa MCV, MCHC i kompletnom krvnom slikom uz umerenu i uravnoteženu ishranu."
        ]
    },
    "MCHC": {
        "nisko": [
            "Niži MCHC (hipohromija) tipično se povezuje sa smanjenom zasićenošću eritrocita hemoglobinom usled manjka gvožđa."
        ],
        "visoko": [
            "Uskladiti sa ostalim eritrocitnim parametrima i hidracijom."
        ]
    },
    "Gvozdje": {
        "nisko": [
            "Jedite obroke bogate gvožđem u kombinaciji sa svežim povrćem bogatim vitaminom C; izbegavajte istovremeni unos većih količina mleka, čaja ili kafe."
        ],
        "visoko": [
            "Ograničite samoinicijativno uzimanje suplemenata gvožđa i multivitamina sa gvožđem dok se nalaz ne razjasni sa lekarom."
        ]
    },
    "Glukoza": {
        "visoko": [
            "Birajte namirnice niskog i srednjeg glikemijskog indeksa (integralne žitarice, mahunarke, povrće, orašasti plodovi) i uvek kombinujte ugljene hidrate sa proteinima, zdravim mastima i vlaknima.",
            "Potpuno izbacite zaslađene sokove, slatkiše, belo pecivo i grickalice; kratka šetnja 10–15 minuta posle obroka pomaže stabilnijoj glikemiji."
        ],
        "nisko": [
            "Jedite redovne, manje obroke na svakih 3–4 sata i nemojte preskakati doručak kako ne bi dolazilo do naglih padova šećera u krvi.",
            "Uvek imajte pri ruci zdrav užinski balans (npr. šaka oraha/badema i voće ili integralni kreker sa sirom), posebno ako pijete terapiju za šećer."
        ]
    },
    "AST": {
        "visoko": [
            "Zaštitite jetru izbegavanjem alkohola, pržene i duboko pohovane hrane, teških majoneza/sosova i prekomernog unosa šećera i fruktoze.",
            "Uvedite kuvano i pirjano povrće (brokoli, karfiol, tikvice, cvekla, artičoka/maslačak), nemasne izvore proteina i umerene porcije."
        ],
        "nisko": [
            "Samo po sebi niži AST retko je klinički značajan, ali je važno održavati redovnu ishranu sa dovoljno proteina i mikronutrijenata."
        ]
    },
    "ALT": {
        "visoko": [
            "Pošto je ALT specifičniji za jetru, ključno je smanjiti masnu i prženu hranu, alkohol, zaslađene napitke i višak telesne mase kroz postepene promene navika.",
            "Fokusirajte se na povrće, vlakna, maslinovo ulje u umerenoj količini, ribu i posno meso."
        ],
        "nisko": [
            "Održavati uravnoteženu ishranu i dobru hidraciju."
        ]
    },
    "LDH": {
        "visoko": [
            "Povišen LDH može pratiti ćelijski stres, upalu ili intenzivniji fizički napor — obezbedite oporavak, dobru hidraciju i izbegavajte nagla ekstremna naprezanja do procene lekara."
        ],
        "nisko": [
            "Nema posebnih dijetetskih ograničenja."
        ]
    },
    "Bilirubin ukupni": {
        "visoko": [
            "Ograničite alkohol, tešku masnu hranu i duže periode gladovanja (dugo gladovanje može privremeno podići indirektni bilirubin).",
            "Jedite redovne, lagane obroke uz dovoljno tečnosti i povrća."
        ],
        "nisko": [
            "Nema posebnih ograničenja u ishrani."
        ]
    },
    "Ukupni proteini": {
        "nisko": [
            "Povećajte kvalitetan unos proteina kroz jaja, ribu, piletinu/ćuretinu, mladi sir, jogurt, pasulj, sočivo i semenke, uz proveru varenja i jetre/bubrega."
        ],
        "visoko": [
            "Proverite hidraciju i unesite dovoljno vode tokom dana, uz konsultaciju sa lekarom radi tumačenja proteinskih frakcija i zapaljenja."
        ]
    },
    "Albumin": {
        "nisko": [
            "Podržite sintezu albumina kroz redovan unos kvalitetnih proteina (riba, jaja, fermentisani mlečni proizvodi, mahunarke) i praćenje stanja jetre i bubrega."
        ],
        "visoko": [
            "Najčešće prati dehidrataciju — poboljšajte dnevni unos vode i pratite elektrolite."
        ]
    },
    "Urea": {
        "visoko": [
            "Smanjite prekomerne porcije mesa i koncentrovanih proteinskih dodataka, ograničite so i obezbedite ravnomernu hidraciju prema savetu lekara."
        ],
        "nisko": [
            "Obezbedite dovoljan unos proteina i energije kroz uravnotežene obroke."
        ]
    },
    "Kreatinin": {
        "visoko": [
            "Izbegavajte preterane količine crvenog mesa i kreatinskih suplemenata, smanjite unos soli i proverite bubrežnu funkciju i urin sa lekarom."
        ],
        "nisko": [
            "Često odražava manju mišićnu masu — održavajte umerenu fizičku aktivnost i adekvatan unos proteina."
        ]
    },
    "Mokracna kiselina": {
        "visoko": [
            "Smanjite unos namirnica bogatih purinima (iznutrice, sardine, inćuni, mesni ekstrakti/koncentrovane supe), ograničite alkohol (posebno pivo i žestoka pića) i napitke zaslađene fruktozom/kukuruznim sirupom.",
            "Pijte dovoljno vode tokom dana i uključite trešnje/višnje, povrće i mlečne proizvode sa nižim sadržajem masti."
        ],
        "nisko": [
            "Održavati uobičajenu, raznovrsnu ishranu."
        ]
    },
    "Natrijum": {
        "visoko": [
            "Smanjite kuhinjsku so, suhomesnate proizvode, usoljene sireve, grickalice i konzervisanu hranu, a povećajte unos čiste vode tokom dana."
        ],
        "nisko": [
            "Izbegavajte prekomerno nalivanje čistom vodom bez elektrolita i konsultujte lekara oko unosa soli i eventualne terapije (npr. diuretika)."
        ]
    },
    "Kalijum": {
        "visoko": [
            "Ograničite namirnice veoma bogate kalijumom (suvo voće, banane u velikim količinama, paradajz sos, krompir u većim količinama, zamene za so na bazi kalijuma) i obavezno se javite lekaru."
        ],
        "nisko": [
            "Uključite namirnice bogate kalijumom (spanać, blitva, avokado, tikvice, pasulj, jogurt, banana u umerenoj količini) uz nadzor lekara."
        ]
    },
    "Hloridi": {
        "visoko": [
            "Smanjite unos soli i prerađene hrane i obezbedite adekvatnu hidraciju."
        ],
        "nisko": [
            "Nadoknadite tečnost i elektrolite uravnoteženom ishranom i proverite uzrok gubitka tečnosti sa lekarom."
        ]
    },
    "CRP": {
        "visoko": [
            "Primeni antiinflamatorni obrazac ishrane: više tamnozelenog i šarenog povrća, bobičastog voća, maslinovog ulja, plave ribe i semenki (lan, čia, orasi).",
            "Smanjite rafinisane šećere, ultra-prerađenu hranu, trans i zasićene masti i alkohol."
        ],
        "nisko": [
            "Nizak CRP je povoljan znak — nastavite sa protivupalnom, raznovrsnom ishranom."
        ]
    },
    "Leukociti": {
        "visoko": [
            "Podržite organizam dovoljnim unosom tečnosti, vitaminima i mineralima iz povrća i voća, kvalitetnim snom i izbegavanjem iscrpljivanja dok se ne utvrdi uzrok."
        ],
        "nisko": [
            "Obratite pažnju na higijenu hrane i ruku, izbegavajte kontakt sa obolelima i obezbedite nutritivno bogate obroke i odmor."
        ]
    },
    "Trombociti": {
        "visoko": [
            "Održavajte dobru hidraciju i izbegavajte pušenje i dehidrataciju jer se reaktivno povišenje trombocita često javlja uz upalu ili manjak tečnosti."
        ],
        "nisko": [
            "Izbegavajte alkohol i rizične aktivnosti sa većim rizikom od udaraca i modrica i pratite nalaz sa lekarom."
        ]
    },
    "Urin pH": {
        "nisko": [
            "Kiseliji urin može pogodovati stvaranju određenih kristala — povećajte unos povrća, voća i vode, a smanjite prekomeran unos mesa i slatkih napitaka."
        ],
        "visoko": [
            "Bazniji urin može pratiti određene urinarne promene ili ishranu — obezbedite dobru hidraciju i procenu nalaza urina."
        ]
    },
    "Specificna tezina urina": {
        "visoko": [
            "Viša specifična težina najčešće ukazuje na koncentrovaniji urin i manji unos vode — povećajte postepen unos tečnosti tokom dana."
        ],
        "nisko": [
            "Uskladite unos tečnosti sa žeđi i dnevnim aktivnostima."
        ]
    },
    "Proteini u urinu": {
        "visoko": [
            "Ograničite unos soli, izbegavajte prekomerne količine proteina i obavezno uradite kontrolu urina i bubrežne funkcije sa lekarom."
        ],
        "nisko": [
            "Uredan nalaz."
        ]
    },
    "Sediment Leukociti": {
        "visoko": [
            "Povećajte unos vode radi ispiranja urinarnih puteva, ograničite alkohol, kafu i ljutu/kiselu hranu koja može iritirati bešiku i pratite nalaz sa lekarom."
        ],
        "nisko": [
            "Uredan nalaz."
        ]
    },
    "Sediment Eritrociti": {
        "visoko": [
            "Obezbedite dobru hidraciju, izbegavajte naporne aktivnosti do procene uzroka i obavezno proverite nalaz sedimenta urina sa lekarom."
        ],
        "nisko": [
            "Uredan nalaz."
        ]
    },
    "Kristali Ca oksalata": {
        "visoko": [
            "Povećajte unos vode tokom dana (da urin bude svetliji i ređi), umereno ograničite namirnice bogate oksalatima (spanać, cvekla, čokolada, kikiriki, bademi u velikim količinama), a kalcijum unosite normalno kroz obroke."
        ],
        "nisko": [
            "Uredan nalaz."
        ]
    },
}


BAZA_RECEPATA_I_BILJA: Dict[str, Dict[str, Any]] = {
    "krv_gvozdje": {
        "naziv": "Tonik čaj od koprive i šipurka (podrška kod nižeg gvožđa/hemoglobina)",
        "sastojci": "1 kašičica suvog lista koprive, 1 kašičica zdrobljenog šipurka, 250 ml vode",
        "priprema": "Preliti koprivu i šipurak ključalom vodom, poklopiti i ostaviti 10–15 minuta, zatim procediti. Piti 1–2 šolje dnevno između obroka (ne neposredno uz lekove ili čaj/kafu).",
        "napomena": "Nije zamena za terapiju gvožđem kada lekar propiše suplement; oprez kod niskog pritiska ili osetljivog želuca."
    },
    "jetra_varenje": {
        "naziv": "Čajna mešavina za jetru i varenje (sikavica, maslačak i nana)",
        "sastojci": "1 kašičica mlevenog semena sikavice, 1 kašičica korena/lista maslačka, 1/2 kašičice lista nane, 250 ml vode",
        "priprema": "Preliti vrelom vodom, poklopiti 10 minuta i procediti (kod semena sikavice može se blago prokuvati 3–5 minuta). Piti 1–2 puta dnevno pre glavnih obroka.",
        "napomena": "Izbegavati kod akutne opstrukcije žučnih puteva, žučnih kamenaca bez saveta lekara ili trudnoće/dojenja bez lekarske dozvole."
    },
    "urinarni_bubrezi": {
        "naziv": "Biljni infuz za urinarni komfor i hidraciju (brezin list, kukuruzna svila i peršun)",
        "sastojci": "1 kašičica brezinog lista, 1 kašičica kukuruzne svile, prstohvat lista peršuna, 250 ml vode",
        "priprema": "Preliti ključalom vodom, ostaviti poklopljeno 10 minuta i procediti. Piti u manjim gutljajima tokom prepodneva i ranog popodneva uz dovoljno vode.",
        "napomena": "Ne koristiti kod ozbiljnih srčanih ili bubrežnih otoka i insuficijencije bez izričite saglasnosti lekara."
    },
    "glukoza_metabolizam": {
        "naziv": "Čaj od lista borovnice i cimeta (podrška metaboličkoj ravnoteži)",
        "sastojci": "1 kašičica suvog lista borovnice, prstohvat cejlonskog cimeta, 250 ml vode",
        "priprema": "List borovnice blago prokuvati 3 minuta, dodati cimet, skloniti sa vatre, poklopiti još 10 minuta i procediti. Piti 1–2 šolje dnevno.",
        "napomena": "Ako već koristite lekove za snižavanje šećera u krvi ili insulin, pratite glukozu jer biljke mogu pojačati pad šećera."
    },
    "upala_imunitet_stres": {
        "naziv": "Umirujući čaj od matičnjaka, kamilice i hajdučke trave",
        "sastojci": "1 kašičica cveta kamilice, 1 kašičica lista matičnjaka, 1/2 kašičice hajdučke trave, 250 ml vode",
        "priprema": "Preliti vrelom vodom, poklopiti 8–10 minuta i procediti. Pogodno u popodnevnim ili večernjim satima za opuštanje i bolji san.",
        "napomena": "Oprez kod alergije na biljke iz porodice Asteraceae (ambrozija, kamilica, hajdučka trava)."
    },
    "mokracna_kiselina_zglobovi": {
        "naziv": "Čaj od lista koprive i zlatnice (podrška izlučivanju i zglobnom komforu)",
        "sastojci": "1 kašičica lista koprive, 1 kašičica herbe zlatnice, 250 ml vode",
        "priprema": "Preliti vrelom vodom, ostaviti 10 minuta i procediti. Piti 1–2 puta dnevno uz dobar unos vode.",
        "napomena": "Konsultovati lekara kod hroničnih bubrežnih tegoba ili terapije za giht/pritisak."
    }
}


def _izracunaj_korelacione_uvide(
    svi_rezultati: List[Dict[str, Any]],
    odstupanja: List[Dict[str, Any]],
    simptomi_low: str,
) -> List[Dict[str, str]]:
    """
    Povezuje više parametara istovremeno sa simptomima korisnika ("velika slika")
    kako bi istakao klinički smislene obrasce (informativno).
    """
    mapa_status = {}
    for r in svi_rezultati:
        p = r.get("parametar")
        st_s = str(r.get("status", ""))
        if "Ispod" in st_s or "(L)" in st_s:
            mapa_status[p] = "L"
        elif "Iznad" in st_s or "(H)" in st_s:
            mapa_status[p] = "H"
        else:
            mapa_status[p] = "OK"

    uvidi: List[Dict[str, str]] = []

    krv_nisko = [p for p in ("Hemoglobin", "Eritrociti", "Hematokrit", "MCV", "MCH", "MCHC", "Gvozdje") if mapa_status.get(p) == "L"]
    if len(krv_nisko) >= 2 or (len(krv_nisko) == 1 and any(w in simptomi_low for w in ["umor", "malaksal", "bled", "vrtoglav", "zadihan"])):
        uvidi.append({
            "obrazac": "Smanjen kapacitet prenosa kiseonika / mogući deficit gvožđa",
            "parametri": ", ".join(krv_nisko),
            "objasnjenje": "Istovremeno sniženje više parametara crvene krvne loze (posebno uz osećaj umora, bledila ili zadihanosti) tipično ukazuje na potrebu provere feritina, statusa gvožđa, vitamina B12 i folata kod lekara.",
        })

    dehid_visoko = [p for p in ("Hemoglobin", "Eritrociti", "Hematokrit", "Natrijum", "Urea", "Specificna tezina urina", "Ukupni proteini", "Albumin") if mapa_status.get(p) == "H"]
    if len(dehid_visoko) >= 2:
        uvidi.append({
            "obrazac": "Znaci koncentrisanije krvi / manjeg unosa tečnosti",
            "parametri": ", ".join(dehid_visoko),
            "objasnjenje": "Povišenje više parametara povezanih sa gustinom krvi i koncentracijom urina često se viđa kod nedovoljne hidracije. Preporučuje se ravnomeran unos vode i kontrola nalaza.",
        })

    jetra_visoko = [p for p in ("AST", "ALT", "LDH", "Bilirubin ukupni") if mapa_status.get(p) == "H"]
    if len(jetra_visoko) >= 2 or (len(jetra_visoko) == 1 and any(w in simptomi_low for w in ["jetr", "žuč", "stomak", "nadut", "mučnin", "rebren"])):
        uvidi.append({
            "obrazac": "Metaboličko i jetreno opterećenje",
            "parametri": ", ".join(jetra_visoko),
            "objasnjenje": "Povišene transaminaze ili bilirubin (naročito uz težinu posle obroka ili nadutost) upućuju na rasterećenje ishrane od pržene hrane i alkohola i konsultaciju sa lekarom.",
        })

    urin_bub = [p for p in ("Urea", "Kreatinin", "Mokracna kiselina", "Proteini u urinu", "Sediment Leukociti", "Sediment Eritrociti", "Kristali Ca oksalata") if mapa_status.get(p) == "H"]
    if len(urin_bub) >= 2:
        uvidi.append({
            "obrazac": "Opterećenje urinarnog trakta / bubrežne ekskrecije",
            "parametri": ", ".join(urin_bub),
            "objasnjenje": "Više odstupanja u bubrežnim parametrima i sedimentu urina zahteva dobru hidraciju, proveru urinokulture/ultrazvuka po proceni lekara i praćenje elektrolita.",
        })

    upala_visoko = [p for p in ("CRP", "Leukociti", "Neutrofili %", "Neutrofili #", "Trombociti") if mapa_status.get(p) == "H"]
    if len(upala_visoko) >= 2:
        uvidi.append({
            "obrazac": "Aktiviran zapaljenski ili infektivni odgovor",
            "parametri": ", ".join(upala_visoko),
            "objasnjenje": "Udruženo povišenje CRP-a i leukocita/neutrofila ukazuje na aktuelni zapaljenski proces u organizmu koji zahteva pregled lekara.",
        })

    alerg_visoko = [p for p in ("Eozinofili %", "Eozinofili #", "Bazofili %", "Bazofili #") if mapa_status.get(p) == "H"]
    if alerg_visoko and (len(alerg_visoko) >= 2 or any(w in simptomi_low for w in ["alerg", "svrab", "kijan", "osip"])):
        uvidi.append({
            "obrazac": "Moguća alergijska ili hipersenzitivna reakcija",
            "parametri": ", ".join(alerg_visoko),
            "objasnjenje": "Povišeni eozinofili/bazofili uz simptome poput svraba, kijanja ili kožnih promena najčešće prate alergijske reakcije.",
        })

    return uvidi


def _napravi_jelovnik_i_kupovinu(
    odstupanja: List[Dict[str, Any]],
    simptomi_low: str,
    rezim_ishrane: str = "Standardni (mediteransko-domaći)",
) -> Dict[str, Any]:
    """
    Kreira 7-dnevni jelovnik i strukturisan spisak za kupovinu prilagođen
    odstupanjima u nalazu, simptomima i izabranom režimu ishrane
    (Standardni, Posni / biljni fokus, Jednostavni / ekonomični obroci).
    """
    param_set = {o.get("parametar") for o in odstupanja}
    ima_glukoza = ("Glukoza" in param_set) or any(w in simptomi_low for w in ["šećer", "glukoz", "žeđ", "pospanost"])
    ima_jetra = bool(param_set & {"AST", "ALT", "LDH", "Bilirubin ukupni"}) or any(w in simptomi_low for w in ["jetr", "žuč", "stomak", "varenj", "nadut", "mučnin"])
    ima_krv_gvozdje = bool(param_set & {"Hemoglobin", "Eritrociti", "Hematokrit", "MCV", "MCH", "MCHC", "Gvozdje"}) or any(w in simptomi_low for w in ["malaksal", "umor", "bled", "gvožđ", "anem", "vrtoglav"])
    ima_urin_bubrezi = bool(param_set & {"Urea", "Kreatinin", "Natrijum", "Kalijum", "Mokracna kiselina", "Urin pH", "Specificna tezina urina", "Proteini u urinu", "Sediment Leukociti", "Sediment Eritrociti", "Kristali Ca oksalata"}) or any(w in simptomi_low for w in ["bubreg", "urin", "mokren", "otok", "kristal", "giht"])

    rez_low = (rezim_ishrane or "").lower()
    if "posni" in rez_low or "biljni" in rez_low:
        dani = [
            ["Dan 1", "Ovsena kaša na vodi sa mlevenim lanom, orasima i borovnicama", "Čorba od sočiva i šargarepe + zelena salata sa limunom i maslinovim uljem", "Potaž od tikvica i brokolija + integralni tost sa humusom"],
            ["Dan 2", "Heljdina kaša sa semenkama bundeve, cimetom i rendanom jabukom", "Dinstani pasulj sa povrćem (bez zaprške) + sveža kupus salata", "Salata od leblebije, krastavca, paprike i peršuna"],
            ["Dan 3", "Integralni hleb sa namazom od avokada/tahini paste i paradajzom", "Pečena skuša ili pastrmka (ako je riblji dan) ili rižoto sa pečurkama + salata", "Krem čorba od karfiola i celera + pečene semenke suncokreta"],
            ["Dan 4", "Proso kuvano na vodi sa suvim šljivama/kajsijama i bademima", "Boranija sa šargarepom, belim lukom i mirođijom + integralni hleb", "Pečena bundeva ili tikvice sa maslinovim uljem i rukolom"],
            ["Dan 5", "Ovsene pahuljice sa čia semenkama, biljnim napitkom i malinama", "Grilovana riba (oslić/losos) ili grašak sa povrćem + kupus salata", "Čorba od povrća sa heljdom i svežim peršunom"],
            ["Dan 6", "Palenta sa maslinovim uljem i pečenim susamom + biljni čaj", "Dinstani kupus sa šargarepom i leblebijom + zelena salata", "Potaž od spanaća/blitve i krompira + integralni krekeri"],
            ["Dan 7", "Integralni tost sa paštetom od crvenog pasulja i paprikom", "Riba iz rerne ili punjene paprike sa pirinčem i povrćem + salata", "Lagana povrtna čorba i šaka oraha/badema"],
        ]
        naslov = "7-dnevni jelovnik — Posni / biljni fokus (usklađen sa nalazom)"
        kupovina = [
            "Povrće: tikvice, brokoli, karfiol, kupus, šargarepa, spanać/blitva, krastavac, paprika, pečurke, zelena salata",
            "Mahunarke i žitarice: sočivo, pasulj, leblebija, grašak, ovsene pahuljice, heljda, proso, integralni pirinač i hleb",
            "Riba i biljni proteini (po izboru): skuša/pastrmka/oslić, humus, tahini",
            "Voće i semenke: limun, jabuke, bobičasto voće, orasi, bademi, semenke bundeve, lan, čia, susam",
            "Ulja i bilje: hladno ceđeno maslinovo ulje, cimet, peršun, mirođija, biljni čajevi",
        ]
    elif "ekonom" in rez_low or "jednostav" in rez_low:
        dani = [
            ["Dan 1", "Ovsene pahuljice kuvane na vodi/mleku sa rendanom jabukom i cimetom", "Kuvana piletina (batak/belo meso) sa šargarepom, krompirom i kupus salatom", "2 kuvana jajeta, mladi sir i parče integralnog hleba"],
            ["Dan 2", "Kajgana od 2 jajeta sa mladim lukom/paprikom + hleb", "Čorba od pasulja bez zaprške + kupus salata sa uljem i limunom/sirćetom", "Jogurt ili kefir sa ovsenim pahuljicama"],
            ["Dan 3", "Palenta (kukuruzni griz) sa mladim sirom i jogurtom", "Dinstana pileća džigerica ili belo meso sa pirinčem i sezonskom salatom", "Čorba od povrća (šargarepa, krompir, tikvica, celer)"],
            ["Dan 4", "Integralni hleb sa mladim sirom i svežim krastavcem/paradajzom", "Sardina ili skuša iz rerne sa barenim krompirom i blitvom/kupusom", "Kajgana ili omlet sa sirom + zelena salata"],
            ["Dan 5", "Ovsena kaša sa kašičicom semenki suncokreta/lana i jabukom", "Dinstani grašak ili boranija sa komadićima piletine + kupus salata", "Potaž od tikvica ili krompira sa kiselim mlekom"],
            ["Dan 6", "Proja od kukuruznog brašna sa sirom i šoljom jogurta", "Kuvana junetina ili piletina iz supe sa povrćem i renom/salatom", "Integralni sendvič sa kuvanim jajetom i salatom"],
            ["Dan 7", "Palačinke od integralnog/ovsenog brašna sa mladim sirom", "Pečena piletina sa povrćem iz rerne i mešanom salatom", "Lagana povrtna čorba i čaj od kamilice/nane"],
        ]
        naslov = "7-dnevni jelovnik — Jednostavni i ekonomični domaći obroci"
        kupovina = [
            "Povrće (sezonsko i pristupačno): kupus, šargarepa, krompir, tikvice, crni i beli luk, krastavac, paprika, sezonska salata",
            "Proteini: jaja, piletina (celo pile ili file/bataci), sardina/skuša, mladi sir, jogurt/kiselo mleko, pasulj, grašak",
            "Žitarice: ovsene pahuljice, kukuruzni griz (palenta), kukuruzno i integralno brašno, pirinač, integralni hleb",
            "Voće i dodaci: jabuke, limun, semenke suncokreta i lana, cimet, peršun, domaći biljni čajevi",
        ]
    elif ima_glukoza:
        dani = [
            ["Dan 1", "Ovsena kaša (bez šećera) sa čia semenkama, cimetom i nekoliko borovnica", "Pečena piletina ili ćuretina, brokoli i karfiol na pari, maslinovo ulje", "Krem čorba od tikvica i mladog sira + zelena salata"],
            ["Dan 2", "Kajgana od 2 jajeta sa spanaćem i paradajzom + 1 kriška integralnog hleba", "Pečena skuša ili oslić, kupus salata sa limunom, mala porcija heljde", "Dinstana ćuretina sa boranijom i tikvicama"],
            ["Dan 3", "Grčki jogurt ili mladi sir sa mlevenim lanom i orasima", "Junetina ili teletina sa povrćem (šargarepa, tikvice, paprika) bez zaprške", "Salata sa tunjevinom (u vodi/maslinovom ulju), krastavcem i rukolom"],
            ["Dan 4", "Heljdina kaša sa bademima, cimetom i pola zelene jabuke", "Piletina na grilu, dinstani kelj/kupus i salata od krastavca", "Omlet sa pečurkama i mladim lukom + zelena salata"],
            ["Dan 5", "Integralni tost sa namazom od avokada i 1 kuvanim jajetom", "Riba (pastrmka ili losos) pečena u rerni, prokelj/brokoli i kupus salata", "Ćureći ćufteti u sosu od paradajza i bilja + salata"],
            ["Dan 6", "Kefir ili jogurt sa ovsenim mekinjama i semenkama suncokreta", "Dinstana piletina sa tikvicama i tikvom/šargarepom (umerena porcija)", "Potaž od karfiola i brokolija + parče mladog sira"],
            ["Dan 7", "Palačinke od heljdinog brašna i jajeta (bez šećera) sa malinama", "Riba ili posno meso po izboru, bogata mešana salata sa maslinovim uljem", "Čorba od povrća sa komadićima piletine i zelenim biljem"],
        ]
        naslov = "7-dnevni jelovnik (stabilna glikemija, vlakna i balansirani obroci)"
        kupovina = [
            "Povrće: tikvice, brokoli, karfiol, spanać, kupus, šargarepa, krastavac, paprika, zelena salata, rukola, pečurke",
            "Proteini: piletina/ćuretina, riba (skuša/oslić/pastrmka/losos), jaja, mladi sir, grčki jogurt/kefir",
            "Žitarice niskog GI i semenke: ovsene pahuljice/mekinje, heljda, integralni hleb, čia, mleveni lan, orasi, bademi",
            "Voće i začini: zelene jabuke, borovnice/maline, limun, avokado, maslinovo ulje, cejlonski cimet",
        ]
    elif ima_urin_bubrezi:
        dani = [
            ["Dan 1", "Ovsena kaša na vodi sa malo jabuke i semenki bundeve", "Kuvana piletina, tikvice, šargarepa i krastavac salata (malo soli)", "Potaž od krompira i tikvica (bez zaprške) + malo mladog sira"],
            ["Dan 2", "1 kuvano jaje, integralno pecivo i blagi biljni čaj/voda", "Pečena riba (oslić/pastrmka) sa kuvanim pirinčem i zelenom salatom", "Pirjana boranija sa malo maslinovog ulja i začinskog bilja"],
            ["Dan 3", "Pirinač ili kukuruzni griz (palenta) sa malo maslinovog ulja i jogurtom", "Dinstana ćuretina sa karfiolom i šargarepom", "Salata od krastavca, tikvica i malo sira + integralni hleb"],
            ["Dan 4", "Integralni hleb sa malo neslanog putera i svežim krastavcem/paprikom", "Kuvana teletina ili piletina sa povrćem i salatom", "Čorba od povrća sa prosom ili heljdom (umereno)"],
            ["Dan 5", "Ovsene pahuljice sa kruškom ili jabukom i malo cimeta", "Pečeni oslić sa kuvanom tikvicom i kupus salatom", "Lagani omlet sa povrćem + zelena salata"],
            ["Dan 6", "Proja/kukuruzni hleb sa malo mladog sira i čaj/voda", "Dinstano belo meso sa tikvicama i šargarepom", "Krem čorba od bundeve/tikvica i krastavac salata"],
            ["Dan 7", "Kefir/jogurt sa malo ovsenih pahuljica i voćem", "Riba ili posno meso po izboru sa kuvanim povrćem i salatom", "Lagana večera: kuvano povrće i malo mladog sira"],
        ]
        naslov = "7-dnevni jelovnik (podrška hidraciji, urinarnom komforu i rasterećenju)"
        kupovina = [
            "Povrće: tikvice, krastavac, šargarepa, karfiol, boranija, bundeva, krompir, zelena salata, kupus",
            "Proteini i mlečno: piletina/ćuretina, oslić/pastrmka, jaja, neslani mladi sir, kefir/jogurt",
            "Žitarice: ovsene pahuljice, pirinač, proso, kukuruzni griz, integralni hleb",
            "Voće i dodaci: jabuke, kruške, semenke bundeve, maslinovo ulje, biljni čajevi (brezin list, kukuruzna svila)",
        ]
    elif ima_krv_gvozdje:
        dani = [
            ["Dan 1", "Ovsena kaša sa semenkama bundeve, bobičastim voćem i limunom", "Junetina ili teletina sa spanaćem/blitvom i salatom od sveže paprike (vitamin C)", "Potaž od sočiva i povrća + salata"],
            ["Dan 2", "2 jajeta sa paprikom i peršunom + integralni hleb", "Pečena džigerica ili piletina (umereno) uz kupus salatu sa limunom", "Dinstani pasulj ili leblebija sa povrćem i salatom"],
            ["Dan 3", "Kefir/jogurt sa ovsenim pahuljicama i malo suve šljive/kajsije", "Riba (skuša/losos/oslić) sa kuvanim povrćem i salatom od cvekle", "Čorba od povrća sa ćuretinom i zelenim lisnatim povrćem"],
            ["Dan 4", "Integralni tost sa pastom od leblebije (humus) i paprikom", "Dinstana junetina ili ćuretina sa brokolijem i salatom od rukole", "Krem čorba od tikvica i mladog sira"],
            ["Dan 5", "Kaša od heljde sa semenkama suncokreta i citrusnim voćem/kivijem", "Piletina sa povrćem i salatom od svežeg kupusa", "Salata sa jajima, pasuljem, krastavcem i peršunom"],
            ["Dan 6", "Omlet sa spanaćem i pečurkama + integralno pecivo", "Riba ili posno meso uz povrće i salatu sa limunovim sokom", "Potaž od povrća i integralnog pirinča"],
            ["Dan 7", "Ovsena kaša sa cimetom, semenkama bundeve i voćem", "Dinstano meso po izboru sa mešanom salatom", "Lagana čorba od povrća i parče sira"],
        ]
        naslov = "7-dnevni jelovnik (fokus na gvožđe, vitamin C i oporavak krvne slike)"
        kupovina = [
            "Izvori gvožđa: junetina/teletina, piletina/ćuretina, džigerica (povremeno), sočivo, pasulj, leblebija, spanać, blitva, semenke bundeve",
            "Izvori vitamina C: sveža paprika, limun, kupus, brokoli, kivi/citrusi, peršun, cvekla",
            "Žitarice i mlečno: ovsene pahuljice, heljda, integralni hleb, jaja, mladi sir, kefir/jogurt",
            "Bilje i ulja: maslinovo ulje, čaj od koprive i šipurka",
        ]
    elif ima_jetra:
        dani = [
            ["Dan 1", "Ovsena kaša sa kuvanom jabukom i cimetom (bez šećera)", "Kuvana ili grilovana piletina, bareni brokoli i šargarepa, malo maslinovog ulja", "Lagani potaž od tikvica i zelenog povrća"],
            ["Dan 2", "Kuvano jaje ili belanca sa mladim sirom i integralnim hlebom", "Pečeni oslić ili pastrmka sa barenim krompirom/pirinčem i zelenom salatom", "Dinstana boranija sa malo maslinovog ulja"],
            ["Dan 3", "Heljdina kaša sa malo svežeg bilja i povrća", "Dinstana ćuretina sa tikvicama i karfiolom", "Salata od krastavca, rukole i malo mladog sira"],
            ["Dan 4", "Nemastan jogurt ili kefir sa ovsenim pahuljicama", "Kuvana junetina/teletina sa šargarepom, cveklom i kupus salatom", "Čorba od povrća bez zaprške"],
            ["Dan 5", "Integralni tost sa mladim sirom i paradajzom/krastavcem", "Riba na pari ili u rerni sa povrćem i salatom", "Pirjane tikvice i pečurke (umereno) + salata"],
            ["Dan 6", "Kaša od prosa ili ovsa sa malo voća", "Piletina sa povrćem (brokoli, tikvice) i malo maslinovog ulja", "Lagana čorba od povrća i malo sira"],
            ["Dan 7", "Ovsena kaša sa cimetom i jabukom", "Riba ili posno meso uz kuvano povrće i salatu", "Lagana večera: čorba od povrća"],
        ]
        naslov = "7-dnevni jelovnik (rasterećenje jetre i varenja — lagano i bez prženja)"
        kupovina = [
            "Povrće: tikvice, brokoli, karfiol, šargarepa, boranija, cvekla, kupus, krastavac, rukola",
            "Lagani proteini: piletina/ćuretina, oslić/pastrmka, mladi nemasni sir, kefir/jogurt, jaja",
            "Žitarice i voće: ovsene pahuljice, heljda, proso, pirinač, jabuke, limun",
            "Ulja i bilje: hladno ceđeno maslinovo ulje, sikavica, maslačak, nana",
        ]
    else:
        dani = [
            ["Dan 1", "Ovsena kaša sa semenkama i voćem", "Čorba od povrća, piletina ili riba, zelena salata", "Potaž od tikvica i mladog sira"],
            ["Dan 2", "Jaja (na oko ili kuvana) sa povrćem i integralnim hlebom", "Dinstana ćuretina ili riba, kuvano povrće, kupus salata", "Kefir ili jogurt sa malo ovsenih pahuljica"],
            ["Dan 3", "Heljdina ili ovsena kaša sa orašastim plodovima i voćem", "Posno meso ili riba sa povrćem i mešanom salatom", "Čorba od povrća i malo mladog sira"],
            ["Dan 4", "Integralni sendvič sa mladim sirom, povrćem i zelenilom", "Dinstana piletina sa povrćem i salatom", "Potaž od povrća sa malo maslinovog ulja"],
            ["Dan 5", "Jogurt ili kefir sa semenkama (lan, čia, suncokret) i voćem", "Riba pečena u rerni sa povrćem i salatom", "Lagana večera: povrće i sir/jaja"],
            ["Dan 6", "Ovsena kaša sa cimetom i jabukom/bobičastim voćem", "Dinstano meso ili mahunarke sa povrćem i salatom", "Krem čorba od povrća"],
            ["Dan 7", "Jaja i integralni hleb sa svežim povrćem", "Riba ili meso po izboru sa bogatom salatom", "Lagana čorba od povrća i biljni čaj"],
        ]
        naslov = "7-dnevni jelovnik (uravnotežena mediteransko-domaća ishrana)"
        kupovina = [
            "Povrće: tikvice, brokoli, karfiol, spanać/blitva, kupus, šargarepa, krastavac, paprika, zelena salata, cvekla",
            "Voće: limun, jabuke, bobičasto voće, kruške ili citrusi",
            "Proteini i mlečno: piletina/ćuretina, riba, jaja, mladi sir, kefir/jogurt, pasulj/sočivo",
            "Žitarice i semenke: ovsene pahuljice, heljda, integralni hleb/pirinač, semenke bundeve, lan, čia, orasi/bademi",
            "Osnovno i bilje: maslinovo ulje, cimet, peršun, biljni čajevi (kopriva, šipurak, nana, kamilica, brezin list)",
        ]

    return {
        "naslov": naslov,
        "dani": dani,
        "lista_kupovina": kupovina,
    }

# =========================================================================
# INFORMATIVNE SMERNICE: DIJETETSKI SUPLEMENTI I GRUPE LEKOVA PO NALAZU/TEGOBAMA
# (ISKLJUČIVO INFORMATIVNE PRIRODE — NE ZAMENJUJU LEKARSKI NI FARMACEUTSKI SAVET)
# =========================================================================

INFORMATIVNO_UPOZORENJE_SUPLEMENTI_LEKOVI = (
    "INFORMATIVNA NAPOMENA: Navedeni dijetetski suplementi i grupe lekova su isključivo "
    "informativne i edukativne prirode. Ne predstavljaju propisanu terapiju, recept, dijagnozu "
    "niti zamenu za savet lekara ili farmaceuta. Svaki suplement ili lek (posebno kod hroničnih "
    "stanja, trudnoće, dojenja ili postojeće terapije) zahteva prethodnu proveru interakcija i "
    "doziranja sa stručnim licem."
)

BAZA_SUPLEMENTI_I_LEKOVI: Dict[str, Dict[str, Any]] = {
    "krv_gvozdje": {
        "oblast": "Krvna slika, hemoglobin i gvožđe (umor, bledilo, malaksalost)",
        "suplementi": [
            "Suplementacija gvožđem (npr. gvožđe-bisglicinat ili sulfat uz vitamin C) — isključivo kada se laboratorijski potvrdi manjak gvožđa/feritina, uz razmak od kafe, čaja, kalcijuma i antacida.",
            "Vitamin C (askorbinska kiselina) — kao podrška apsorpciji ne-hem gvožđa iz ishrane/suplemenata.",
            "Vitamini B kompleksa (posebno vitamin B12 i folna kiselina / folat) — u skladu sa nalazom eritrocitnih indeksa (MCV/MCH) i krvne slike."
        ],
        "grupe_lekova": [
            "Preparati gvožđa i antianemijski lekovi — propisuje lekar na osnovu nalaza i uzroka anemije; ne uzimati 'na slepo' kod povišenog gvožđa ili upale bez procene.",
            "Parenteralna terapija gvožđem ili B12 — isključivo u zdravstvenoj ustanovi po nalogu lekara kada oralna primena nije indikovana ili nije dovoljna."
        ],
        "napomena": "Višak gvožđa može biti štetan; pre uvođenja gvožđa preporučuje se provera gvožđa, TIBC/UIBC i feritina kod lekara."
    },
    "glukoza_metabolizam": {
        "oblast": "Glukoza u krvi i metabolička ravnoteža (žeđ, pospanost nakon obroka)",
        "suplementi": [
            "Rastvorljiva dijetetska vlakna (npr. psilijum / beta-glukani) — kao podrška sporijem porastu glukoze posle obroka uz dovoljan unos vode.",
            "Magnezijum i vitamin D (uz proveru statusa) — često se razmatraju u okviru metaboličke i nervno-mišićne podrške.",
            "Alfa-lipoinska kiselina ili hrom/cimet ekstrakti — samo informativno kao dodatak ishrani uz oprez zbog mogućeg uticaja na nivo šećera."
        ],
        "grupe_lekova": [
            "Oralni antidijabetici (npr. bigvanidi / metformin, sulfonilureje, SGLT2 inhibitori, DPP-4 inhibitori) — isključivo po preporuci i receptu lekara.",
            "Insulinska terapija — strogo individualno doziranje pod lekarskim nadzorom."
        ],
        "napomena": "Kod osoba koje već koriste lekove za šećer ili insulin, suplementi i promene obroka mogu uticati na rizik od hipoglikemije."
    },
    "jetra_varenje": {
        "oblast": "Jetra i varenje (AST, ALT, LDH, bilirubin, težina u stomaku, nadutost)",
        "suplementi": [
            "Ekstrakt semena sikavice (standardizovan na silimarin) — tradicionalno se koristi kao biljna podrška funkciji jetre.",
            "Digestivni enzimi ili probiotici / sojevi korisnih bakterija — informativno kod nadutosti i digestivnog komfora, prema toleranciji.",
            "Artičoka ili list nane/đumbira — kao blaga biljna podrška varenju (uz oprez kod žučnih tegoba i refluksa)."
        ],
        "grupe_lekova": [
            "Hepatoprotektivni preparati i terapija osnovnog oboljenja jetre — isključivo uz procenu lekara/gastroenterologa.",
            "Antacidi, inhibitori protonske pumpe (IPP) ili spazmolitici — koriste se ciljano prema simptomima i savetu lekara/farmaceuta."
        ],
        "napomena": "Kod povišenih jetrenih enzima izbegavati samoinicijativno uzimanje hepatotoksičnih supstanci i prekomernih doza lekova/suplemenata."
    },
    "bubreg_urin_elektroliti": {
        "oblast": "Bubrezi, elektroliti i urinarni trakt (urea, kreatinin, natrijum, kalijum, urin)",
        "suplementi": [
            "Elektroliti (natrijum, kalijum, magnezijum) — isključivo ciljani unos kada postoji potvrđen deficit ili gubitak (npr. znojenje, povraćanje, dijareja); kod povišenog kalijuma ili bubrežne slabosti kalijum može biti rizičan.",
            "Ekstrakt brusnice, D-manoza ili biljni urološki preparati — informativno za urinarni komfor uz dobru hidraciju, ne zamenjuju terapiju infekcije."
        ],
        "grupe_lekova": [
            "Uroantiseptici i antibiotici za urinarne infekcije — isključivo po nalogu lekara (poželjno uz nalaz urina / urinokulturu).",
            "Diuretici i lekovi za regulaciju krvnog pritiska / bubrežne zaštite — strogo po savetu lekara uz praćenje elektrolita i kreatinina."
        ],
        "napomena": "Kod povišenog kreatinina, uree, kalijuma ili proteina u urinu neophodna je lekarska procena pre uvođenja bilo kakvih dodataka."
    },
    "mokracna_kiselina_zglobovi": {
        "oblast": "Mokraćna kiselina, zglobovi i lokomotorni komfor (bol/ukočenost zglobova)",
        "suplementi": [
            "Omega-3 masne kiseline (EPA/DHA) — informativno za protivupalnu podršku i zglobni komfor.",
            "Vitamin D, magnezijum ili kolagen / glukozamin — samo kao dopuna ishrani i kretanju, uz realna očekivanja i proveru interakcija.",
            "Ekstrakt višnje/trešnje — informativno se pominje u kontekstu metabolizma mokraćne kiseline."
        ],
        "grupe_lekova": [
            "Analgetici i nesteroidni antiinflamatorni lekovi (NSAIL) — kratkotrajno i uz oprez (želudac, bubrezi, pritisak) uz savet lekara/farmaceuta.",
            "Lekovi za snižavanje mokraćne kiseline (npr. inhibitori ksantin oksidaze ili urikozurici) — isključivo po receptu i protokolu lekara."
        ],
        "napomena": "Kod naglog, jakog bola i otoka zgloba potreban je pregled lekara radi tačne dijagnoze i bezbedne terapije."
    },
    "upala_imunitet_stres": {
        "oblast": "Zapaljenski markeri (CRP, leukociti), imunitet, stres i san",
        "suplementi": [
            "Vitamin D3 i cink — česta nutritivna podrška imunološkom sistemu, uz oprez pri dugotrajnom uzimanju visokih doza cinka (može uticati na bakar).",
            "Omega-3 masne kiseline — informativno za opštu protivupalnu ravnotežu.",
            "Magnezijum, L-teanin, matičnjak, valerijana ili melatonin — informativno za večernje opuštanje i higijenu sna."
        ],
        "grupe_lekova": [
            "Antipiretici i analgetici (npr. paracetamol) — samo simptomatski uz poštovanje maksimalnih dnevnih doza i savet farmaceuta/lekara.",
            "Antibiotici i imunomodulatori — isključivo kada ih propiše lekar."
        ],
        "napomena": "Povišen CRP ili leukociti zahtevaju da lekar proceni uzrok upale ili infekcije pre početka bilo kakve terapije."
    }
}


def _izracunaj_suplemente_i_lekove(
    odstupanja: List[Dict[str, Any]],
    simptomi_low: str,
) -> Dict[str, Any]:
    """
    Vraća strukturisane informativne preporuke suplemenata i grupa lekova
    povezane sa odstupanjima u nalazu i navedenim simptomima.
    """
    param_set = {o.get("parametar") for o in odstupanja}
    aktivne_oblasti: List[str] = []

    def _dodaj_obl(klj: str) -> None:
        if klj in BAZA_SUPLEMENTI_I_LEKOVI and klj not in aktivne_oblasti:
            aktivne_oblasti.append(klj)

    if bool(param_set & {"Hemoglobin", "Eritrociti", "Hematokrit", "MCV", "MCH", "MCHC", "Gvozdje"}) or any(
        w in simptomi_low for w in ["umor", "malaksal", "bled", "gvožđ", "anem", "vrtoglav", "zadihan", "koncentrac"]
    ):
        _dodaj_obl("krv_gvozdje")

    if ("Glukoza" in param_set) or any(
        w in simptomi_low for w in ["šećer", "glukoz", "žeđ", "pospanost"]
    ):
        _dodaj_obl("glukoza_metabolizam")

    if bool(param_set & {"AST", "ALT", "LDH", "Bilirubin ukupni", "Ukupni proteini", "Albumin"}) or any(
        w in simptomi_low for w in ["jetr", "žuč", "stomak", "varenj", "nadut", "mučnin", "rebren"]
    ):
        _dodaj_obl("jetra_varenje")

    if bool(
        param_set
        & {
            "Urea",
            "Kreatinin",
            "Natrijum",
            "Kalijum",
            "Hloridi",
            "Urin pH",
            "Specificna tezina urina",
            "Proteini u urinu",
            "Sediment Leukociti",
            "Sediment Eritrociti",
            "Kristali Ca oksalata",
        }
    ) or any(w in simptomi_low for w in ["bubreg", "urin", "mokren", "otok", "kristal", "grč"]):
        _dodaj_obl("bubreg_urin_elektroliti")

    if ("Mokracna kiselina" in param_set) or any(
        w in simptomi_low for w in ["zglob", "leđ", "ukočen", "giht", "mokraćn"]
    ):
        _dodaj_obl("mokracna_kiselina_zglobovi")

    if bool(
        param_set
        & {
            "CRP",
            "Leukociti",
            "Neutrofili %",
            "Limfociti %",
            "Monociti %",
            "Eozinofili %",
            "Bazofili %",
            "Neutrofili #",
            "Limfociti #",
            "Monociti #",
            "Eozinofili #",
            "Bazofili #",
            "Trombociti",
            "MPV",
        }
    ) or any(w in simptomi_low for w in ["prehlad", "imunit", "alerg", "stres", "san", "nervoz", "lupanje srca", "glavobolj"]):
        _dodaj_obl("upala_imunitet_stres")

    if not aktivne_oblasti:
        _dodaj_obl("upala_imunitet_stres")

    stavke = [BAZA_SUPLEMENTI_I_LEKOVI[k] for k in aktivne_oblasti]
    return {
        "upozorenje": INFORMATIVNO_UPOZORENJE_SUPLEMENTI_LEKOVI,
        "oblasti": stavke,
    }


def analiziraj_nalaz(
    parametri: Optional[Dict[str, float]] = None,
    pol: str = "Muškarac",
    godine: int = 35,
    simptomi: str = "",
    lekovi: str = "",
    kvalitativni_urin: Optional[Dict[str, str]] = None,
    uneseni_parametri: Optional[Dict[str, float]] = None,
    visina_cm: Optional[float] = None,
    tezina_kg: Optional[float] = None,
    **kwargs: Any,
) -> Dict[str, Any]:
    izvor_parametara = uneseni_parametri if uneseni_parametri is not None else (parametri or {})
    if lekovi is None and kwargs.get("lekovi"):
        lekovi = str(kwargs.get("lekovi"))
    """
    Centralna funkcija analize:
    - ocenjuje unete LIS parametre prema polu i uzrastu
    - izračunava zbirne zdravstvene indekse
    - kreira detaljna tumačenja odstupanja, proširenu ishranu i savete,
      7-dnevni jelovnik + spisak kupovine, kao i recepte i lekovito bilje.
    """
    svi_rezultati: List[Dict[str, Any]] = []
    odstupanja: List[Dict[str, Any]] = []
    detaljna_tumacenja: List[Dict[str, Any]] = []

    for p_raw, v_raw in izvor_parametara.items():
        kanon = normalizuj_naziv_parametra(p_raw)
        if kanon not in LIS_PARAMETRI_REF:
            continue
        try:
            val = float(v_raw)
        except Exception:
            continue
        if val <= 0.0:
            continue

        status = oceni_lis_vrednost(kanon, val)
        ref_txt = formatiraj_ref_tekst(kanon).replace("Ref: ", "")
        opseg = dohvati_lis_opseg(kanon)
        jedinica = opseg[2] if opseg else ""

        stavka = {
            "parametar": kanon,
            "vrednost": round(val, 3 if kanon in ("Bazofili #", "Specificna tezina urina") else 2),
            "jedinica": jedinica,
            "referentni_opseg": ref_txt,
            "status": status,
        }
        svi_rezultati.append(stavka)

        if status != "U referentnom opsegu":
            odstupanja.append(stavka)
            smer = "nisko" if ("Ispod" in status or "(L)" in status) else "visoko"
            tum_baza = TUMACENJA_PARAMETARA.get(kanon, {})
            detaljna_tumacenja.append({
                "parametar": kanon,
                "vrednost": stavka["vrednost"],
                "jedinica": jedinica,
                "referentni_opseg": ref_txt,
                "status": status,
                "smer": "Sniženo (L)" if smer == "nisko" else "Povišeno (H)",
                "sta_je": tum_baza.get("sta_je", f"Laboratorijski parametar {kanon}."),
                "znacenje_smera": tum_baza.get(smer, f"Vrednost parametra {kanon} je {status.lower()}."),
                "uzroci": tum_baza.get("uzroci", "Potrebno sagledati uz kliničku sliku i savet lekara."),
                "resavanje": tum_baza.get("resavanje", "Ponoviti ili konsultovati lekara uz praćenje simptoma."),
            })

    # Zdravstveni indeksi (0-100 procena usklađenosti sa referentnim opsegom)
    ukupno = len(svi_rezultati)
    urednih = ukupno - len(odstupanja)
    skor_opsti = round((urednih / ukupno) * 100, 1) if ukupno > 0 else 100.0

    def _podskor(kljucevi: List[str]) -> float:
        pod = [r for r in svi_rezultati if r["parametar"] in kljucevi]
        if not pod:
            return 100.0
        ok = sum(1 for r in pod if r["status"] == "U referentnom opsegu")
        return round((ok / len(pod)) * 100, 1)

    s_kks = _podskor(["Leukociti", "Eritrociti", "Hemoglobin", "Hematokrit", "MCV", "MCH", "MCHC", "Trombociti", "MPV"])
    s_met = _podskor(["Glukoza", "AST", "ALT", "LDH", "Bilirubin ukupni", "Ukupni proteini", "Albumin", "Mokracna kiselina", "CRP"])
    s_bub = _podskor(["Urea", "Kreatinin", "Natrijum", "Kalijum", "Hloridi", "Urin pH", "Specificna tezina urina", "Proteini u urinu", "Sediment Leukociti", "Sediment Eritrociti", "Kristali Ca oksalata"])

    indeksi_lista: List[Dict[str, Any]] = [
        {"Indeks": "Opšti skor usklađenosti", "Vrednost": skor_opsti, "Status": "Dobar" if skor_opsti >= 80 else "Za praćenje"},
        {"Indeks": "Krvna slika (KKS)", "Vrednost": s_kks, "Status": "Uredno" if s_kks >= 80 else "Odstupanja"},
        {"Indeks": "Metabolizam i jetra", "Vrednost": s_met, "Status": "Uredno" if s_met >= 80 else "Odstupanja"},
        {"Indeks": "Bubrezi, elektroliti i urin", "Vrednost": s_bub, "Status": "Uredno" if s_bub >= 80 else "Odstupanja"},
    ]
    if visina_cm and tezina_kg and float(visina_cm) > 0:
        bmi_val = round(float(tezina_kg) / ((float(visina_cm) / 100.0) ** 2), 1)
        bmi_st = "Normalan (18.5-24.9)" if 18.5 <= bmi_val < 25.0 else ("Povišen" if bmi_val >= 25.0 else "Snižen")
        indeksi_lista.append({"Indeks": "ITM / BMI", "Vrednost": bmi_val, "Status": bmi_st})
    indeksi = indeksi_lista

    if ukupno == 0:
        tumacenje = "Nisu uneti numerički parametri za analizu. Unesite rezultate u Koraku 2 ili otpremite nalaz u Koraku 1."
    elif not odstupanja:
        tumacenje = (
            f"**Zaključak prema LIS referentnim vrednostima:** Svi analizirani parametri ({ukupno}) "
            f"nalaze se u referentnom opsegu za pol ({pol}) i uzrast ({godine} god.)."
        )
    else:
        lista_odst = ", ".join(f"{o['parametar']} ({o['vrednost']} {o['jedinica']} — {o['status']})" for o in odstupanja)
        tumacenje = (
            f"**Zaključak prema LIS referentnim vrednostima:** Od {ukupno} analiziranih parametara, "
            f"**{len(odstupanja)}** pokazuje odstupanje: {lista_odst}. "
            f"Rezultate je potrebno sagledati zajedno sa tegobama i uz savet lekara."
        )

    simp_low = (simptomi or "").lower()
    lek_low = (lekovi or "").lower()

    upozorenja_lekovi: List[str] = []
    if any(k in lek_low for k in ["aspirin", "andol", "klpidogrel", "plavix", "varfarin", "farfarin", "sintrom", "eliquis", "xarelto", "pradaxa", "antikoag"]):
        upozorenja_lekovi.append("Pošto koristite terapiju koja utiče na zgrušavanje krvi, budite oprezni sa biljnim preparatima i suplementima koji mogu uticati na krvarenje ili metabolizam lekova i posavetujte se sa lekarom.")
    if any(k in lek_low for k in ["metformin", "glukophage", "siofor", "insulin", "glimepirid", "gliclazid"]):
        upozorenja_lekovi.append("Uz terapiju za regulaciju šećera u krvi važno je izbegavati naglo preskakanje obroka i pratiti glikemiju pri promeni ishrane ili uvođenju biljnih čajeva.")
    if any(k in lek_low for k in ["enalapril", "lisino", "ramipril", "losartan", "valsartan", "furosemid", "lasix", "spironolakton", "diuretik", "pritisak"]):
        upozorenja_lekovi.append("Uz lekove za krvni pritisak ili diuretike pratite elektrolite (natrijum, kalijum) i hidraciju, i budite oprezni sa biljnim čajevima koji pojačavaju izlučivanje tečnosti.")

    ishrana: List[str] = []
    recepti_bilje: List[str] = []
    alternativa: List[str] = []
    preporuceni_smbk: List[Dict[str, str]] = [SMBK_KATALOG[0], SMBK_KATALOG[1]]
    dodati_recept_kljucevi = set()

    def _dodaj_recept(r_key: str) -> None:
        if r_key in dodati_recept_kljucevi or r_key not in BAZA_RECEPATA_I_BILJA:
            return
        dodati_recept_kljucevi.add(r_key)
        rb = BAZA_RECEPATA_I_BILJA[r_key]
        recepti_bilje.append(
            f"**{rb['naziv']}** — *Sastojci:* {rb['sastojci']}. *Priprema:* {rb['priprema']} *Napomena:* {rb['napomena']}"
        )

    for o in odstupanja:
        p = o["parametar"]
        st_txt = o["status"]
        smer = "nisko" if ("Ispod" in st_txt or "(L)" in st_txt) else "visoko"

        p_pravila = PRAVILA_ISHRANE_PO_PARAMETRU.get(p, {})
        for sav in p_pravila.get(smer, []):
            if sav not in ishrana:
                ishrana.append(sav)

        if p in ("Hemoglobin", "Eritrociti", "Hematokrit", "MCV", "MCH", "MCHC", "Gvozdje"):
            _dodaj_recept("krv_gvozdje")
            alt_msg = "Kopriva (Urtica dioica) i šipurak (Rosa canina) tradicionalno se koriste kao dopuna kod blažeg umora i nutritivne podrške crvenoj krvnoj lozi."
            if alt_msg not in alternativa:
                alternativa.append(alt_msg)
        elif p == "Glukoza":
            _dodaj_recept("glukoza_metabolizam")
            alt_msg = "List borovnice (Vaccinium myrtillus) i cimet se u fitoterapiji koriste kao podrška metaboličkom balansu uz korigovanu ishranu."
            if alt_msg not in alternativa:
                alternativa.append(alt_msg)
        elif p in ("AST", "ALT", "LDH", "Bilirubin ukupni", "Ukupni proteini", "Albumin"):
            _dodaj_recept("jetra_varenje")
            alt_msg = "Seme sikavice / gujine trave (Silybum marianum) i koren maslačka (Taraxacum officinale) tradicionalno se koriste za podršku funkciji jetre i varenju."
            if alt_msg not in alternativa:
                alternativa.append(alt_msg)
            if SMBK_KATALOG[2] not in preporuceni_smbk:
                preporuceni_smbk.append(SMBK_KATALOG[2])
        elif p in ("Urea", "Kreatinin", "Natrijum", "Kalijum", "Hloridi", "Urin pH", "Specificna tezina urina", "Proteini u urinu", "Sediment Leukociti", "Sediment Eritrociti", "Kristali Ca oksalata"):
            _dodaj_recept("urinarni_bubrezi")
            alt_msg = "Brezin list i brezin sok, kukuruzna svila i zlatnica tradicionalno se koriste za podršku urinarnom komforu i održavanju hidracije."
            if alt_msg not in alternativa:
                alternativa.append(alt_msg)
        elif p == "Mokracna kiselina":
            _dodaj_recept("mokracna_kiselina_zglobovi")
            alt_msg = "List koprive, zlatnica i ekstrakt višnje/trešnje često se pominju u tradicionalnoj podršci izlučivanju mokraćne kiseline."
            if alt_msg not in alternativa:
                alternativa.append(alt_msg)
        elif p in ("CRP", "Leukociti", "Neutrofili %", "Limfociti %", "Monociti %", "Eozinofili %", "Bazofili %", "Neutrofili #", "Limfociti #", "Monociti #", "Eozinofili #", "Bazofili #", "Trombociti", "MPV"):
            _dodaj_recept("upala_imunitet_stres")

    # Dodatno povezivanje sa tegobama/simptomima korisnika ako nisu već pokrivene odstupanjima
    if any(w in simp_low for w in ["stres", "nesanic", "san", "nervoz", "anksioz", "glavobolj"]):
        _dodaj_recept("upala_imunitet_stres")
        s_sav = "Kod tegoba povezanih sa stresom, napetošću i lošim snom korisno je izbegavati kofein i teške obroke kasno uveče, uvesti redovan ritam spavanja i lagane šetnje."
        if s_sav not in ishrana:
            ishrana.append(s_sav)
    if any(w in simp_low for w in ["umor", "malaksal", "iscrplj", "vrtoglav"]):
        _dodaj_recept("krv_gvozdje")
    if any(w in simp_low for w in ["stomak", "varenj", "nadut", "jetr", "žuč"]):
        _dodaj_recept("jetra_varenje")
    if any(w in simp_low for w in ["urin", "mokren", "bubreg", "otok"]):
        _dodaj_recept("urinarni_bubrezi")

    # Ako nema nijednog odstupanja ni specifičnog simptoma, obezbeđujemo osnovne preventivne recepte i savete
    if not ishrana:
        ishrana = [
            "Održavajte raznovrsnu ishranu sa svakodnevnim unosom svežeg i kuvanog povrća, vlakana, kvalitetnih proteina i dovoljne količine vode.",
            "Smanjite unos ultra-prerađene hrane, viška soli, šećera i alkohola radi dugoročne metaboličke i kardiovaskularne prevencije.",
        ]
    if not recepti_bilje:
        _dodaj_recept("upala_imunitet_stres")
        _dodaj_recept("urinarni_bubrezi")
    if not alternativa:
        alternativa = [
            "Umerena upotreba biljnih čajeva (kopriva, šipurak, kamilica, nana, brezin list) može biti korisna dopuna zdravim životnim navikama uz uvažavanje individualne tolerancije.",
        ]

    rezim_ishrane = str(kwargs.get("rezim_ishrane", "Standardni (mediteransko-domaći)"))
    jelovnik_7_dana = _napravi_jelovnik_i_kupovinu(odstupanja, simp_low, rezim_ishrane=rezim_ishrane)
    korelacije = _izracunaj_korelacione_uvide(svi_rezultati, odstupanja, simp_low)
    suplementi_i_lekovi = _izracunaj_suplemente_i_lekove(odstupanja, simp_low)
    datum_kontrole = (datetime.now() + timedelta(days=30)).strftime("%d.%m.%Y.")

    return {
        "korelacije": korelacije,
        "suplementi_i_lekovi": suplementi_i_lekovi,
        "svi_rezultati": svi_rezultati,
        "odstupanja": odstupanja,
        "detaljna_tumacenja": detaljna_tumacenja,
        "indeksi": indeksi,
        "upozorenja_lekovi": upozorenja_lekovi,
        "ai_tumacenje": tumacenje,
        "ishrana": ishrana,
        "jelovnik": jelovnik_7_dana,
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
    simptomi: str = "",
    lekovi: str = "",
    visina_cm: Optional[float] = None,
    tezina_kg: Optional[float] = None,
    kvalitativni_urin: Optional[Dict[str, str]] = None,
    podaci_ustanove: Optional[Dict[str, Any]] = None,
    napomena_lekara: str = "",
) -> bytes:
    """
    Generiše uredan, višestranični i pregledno strukturisan PDF izveštaj u fpdf2
    sa zaglavljem laboratorije/ordinacije (logo, naziv, adresa, telefon),
    napomenom lekara/laboranta i punom podrškom za naša slova (TTF font).
    """
    import io
    import tempfile

    ustanova = podaci_ustanove or {}
    naziv_ustanove = str(ustanova.get("naziv", "") or "").strip()
    adresa_ustanove = str(ustanova.get("adresa", "") or "").strip()
    telefon_ustanove = str(ustanova.get("telefon", "") or "").strip()
    kontakt_dodatno = str(ustanova.get("kontakt_dodatno", "") or "").strip()
    logo_bytes = ustanova.get("logo_bytes")
    logo_path_arg = ustanova.get("logo_path")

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

    def _ocisti(txt: Any) -> str:
        s = str(txt or "")
        s = s.replace("**", "").replace("__", "").replace("`", "").replace("\r", " ")
        return " ".join(s.split())

    def _ocisti_viselinijski(txt: Any) -> str:
        s = str(txt or "").replace("\r\n", "\n").replace("\r", "\n")
        s = s.replace("**", "").replace("__", "").replace("`", "")
        linije = [" ".join(ln.split()) for ln in s.splitlines()]
        return "\n".join([ln for ln in linije if ln]).strip()

    def _transliterisi(txt: str) -> str:
        zamene = {
            "č": "c", "ć": "c", "ž": "z", "š": "s", "đ": "dj",
            "Č": "C", "Ć": "C", "Ž": "Z", "Š": "S", "Đ": "Dj",
            "–": "-", "—": "-", "→": "->", "•": "*", "✅": "[OK]", "🔴": "[!]", "⚠️": "[!]",
            "🛒": "", "🍵": "", "🌿": "", "🌟": "", "📦": "", "📚": "", "🎁": "", "📋": "", "💡": "",
        }
        for k, v in zamene.items():
            txt = txt.replace(k, v)
        return txt.encode("latin-1", "replace").decode("latin-1")

    def _prelomi(linija: str, max_len: int = 58) -> str:
        if not linija:
            return " "
        reci = linija.split(" ")
        out = []
        for r in reci:
            if len(r) > max_len:
                out.extend([r[i:i + max_len] for i in range(0, len(r), max_len)])
            else:
                out.append(r)
        res = " ".join(out).strip()
        return res if res else " "

    def _pripremi_logo_fajl() -> Optional[str]:
        if logo_bytes:
            try:
                from PIL import Image
                img = Image.open(io.BytesIO(logo_bytes))
                if img.mode in ("RGBA", "LA", "P"):
                    bg = Image.new("RGB", img.size, (255, 255, 255))
                    if img.mode == "P":
                        img = img.convert("RGBA")
                    bg.paste(img, mask=img.split()[-1] if "A" in img.getbands() else None)
                    img = bg
                else:
                    img = img.convert("RGB")
                img.thumbnail((320, 180))
                tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".png")
                img.save(tmp.name, format="PNG")
                tmp.close()
                return tmp.name
            except Exception:
                return None
        if logo_path_arg and os.path.exists(str(logo_path_arg)):
            return str(logo_path_arg)
        return None

    ttf_path = _pronadji_font()
    temp_logo_path = _pripremi_logo_fajl()

    try:
        from fpdf import FPDF  # type: ignore

        class IzvestajPDF(FPDF):
            def __init__(self, use_ttf: bool):
                super().__init__()
                self.use_ttf = use_ttf
                self.font_fam = "SrpskiPDF" if use_ttf else "Helvetica"
                self.set_auto_page_break(auto=True, margin=15)

            def header(self):
                if self.page_no() > 1:
                    self.set_font(self.font_fam, size=8)
                    self.set_text_color(110, 120, 130)
                    naslov_h = naziv_ustanove if naziv_ustanove else "ANALIZA ZDRAVLJA PRO - IZVEŠTAJ"
                    if not self.use_ttf:
                        naslov_h = _transliterisi(naslov_h)
                    self.cell(0, 6, naslov_h, align="R")
                    self.ln(8)
                    self.set_text_color(25, 25, 25)

            def footer(self):
                self.set_y(-11)
                self.set_font(self.font_fam, size=8)
                self.set_text_color(110, 120, 130)
                f_ust = f" | {naziv_ustanove}" if naziv_ustanove else ""
                f_txt = f"Strana {self.page_no()}/{{nb}}{f_ust} | Informativno-edukativni izveštaj"
                if not self.use_ttf:
                    f_txt = _transliterisi(f_txt)
                self.cell(0, 6, f_txt, align="C")
                self.set_text_color(25, 25, 25)

            def sekcija_naslov(self, naslov: str):
                self.ln(3)
                self.set_fill_color(232, 245, 233)
                self.set_draw_color(46, 125, 50)
                self.set_text_color(27, 94, 32)
                self.set_font(self.font_fam, size=10.5)
                t = naslov if self.use_ttf else _transliterisi(naslov)
                self.set_x(self.l_margin)
                self.cell(0, 7.5, f"  {t}", border="L", fill=True, new_x="LMARGIN", new_y="NEXT")
                self.ln(1.5)
                self.set_text_color(25, 25, 25)

            def tekst_red(self, tekst: str, size: int = 9, indent: float = 0.0, bold_prefix: str = ""):
                self.set_font(self.font_fam, size=size)
                self.set_text_color(30, 30, 30)
                puno = f"{bold_prefix}{tekst}" if bold_prefix else tekst
                puno = _prelomi(_ocisti(puno), 62)
                if not self.use_ttf:
                    puno = _transliterisi(puno)
                self.set_x(self.l_margin + indent)
                w = self.w - self.r_margin - (self.l_margin + indent)
                self.multi_cell(w, 4.8, puno)

        pdf = IzvestajPDF(use_ttf=bool(ttf_path))
        pdf.alias_nb_pages()
        if ttf_path:
            try:
                pdf.add_font("SrpskiPDF", "", ttf_path)
                pdf.font_fam = "SrpskiPDF"
            except Exception:
                pdf.use_ttf = False
                pdf.font_fam = "Helvetica"

        pdf.add_page()

        # Blok zaglavlja laboratorije / ordinacije (logo + naziv + adresa + telefon)
        ima_ustanovu = any([naziv_ustanove, adresa_ustanove, telefon_ustanove, kontakt_dodatno, temp_logo_path])
        if ima_ustanovu:
            y_start = pdf.get_y()
            x_left = pdf.l_margin
            usable_w = pdf.w - pdf.l_margin - pdf.r_margin
            logo_w = 24.0 if temp_logo_path else 0.0
            gap_w = 4.0 if temp_logo_path else 0.0

            if temp_logo_path:
                try:
                    pdf.image(temp_logo_path, x=x_left, y=y_start + 1, w=logo_w)
                except Exception:
                    pass

            text_x = x_left + logo_w + gap_w
            text_w = usable_w - logo_w - gap_w
            pdf.set_xy(text_x, y_start)

            if naziv_ustanove:
                n_txt = _ocisti(naziv_ustanove)
                if not pdf.use_ttf:
                    n_txt = _transliterisi(n_txt)
                pdf.set_font(pdf.font_fam, size=12)
                pdf.set_text_color(27, 94, 32)
                pdf.multi_cell(text_w, 5.5, n_txt)

            kontakt_linije = []
            if adresa_ustanove:
                kontakt_linije.append(f"Adresa: {_ocisti(adresa_ustanove)}")
            if telefon_ustanove:
                kontakt_linije.append(f"Telefon: {_ocisti(telefon_ustanove)}")
            if kontakt_dodatno:
                kontakt_linije.append(_ocisti(kontakt_dodatno))

            if kontakt_linije:
                k_txt = "  |  ".join(kontakt_linije)
                if not pdf.use_ttf:
                    k_txt = _transliterisi(k_txt)
                pdf.set_x(text_x)
                pdf.set_font(pdf.font_fam, size=8.8)
                pdf.set_text_color(60, 70, 75)
                pdf.multi_cell(text_w, 4.6, k_txt)

            y_after_text = pdf.get_y()
            y_after_logo = y_start + (20.0 if temp_logo_path else 0.0)
            pdf.set_y(max(y_after_text, y_after_logo) + 2.5)
            pdf.set_draw_color(46, 125, 50)
            pdf.line(x_left, pdf.get_y(), pdf.w - pdf.r_margin, pdf.get_y())
            pdf.ln(2.5)
            pdf.set_text_color(25, 25, 25)

        # Glavno zaglavlje dokumenta
        pdf.set_fill_color(27, 94, 32)
        pdf.set_text_color(255, 255, 255)
        pdf.set_font(pdf.font_fam, size=14)
        gl_naslov = "ANALIZA ZDRAVLJA PRO — LABORATORIJSKI IZVEŠTAJ"
        gl_pod = "Stručna procena (LIS), preporuke ishrane, 7-dnevni jelovnik, bilje i uputstva"
        if not pdf.use_ttf:
            gl_naslov = _transliterisi(gl_naslov)
            gl_pod = _transliterisi(gl_pod)
        pdf.cell(0, 10, f"  {gl_naslov}", fill=True, new_x="LMARGIN", new_y="NEXT")
        pdf.set_font(pdf.font_fam, size=9)
        pdf.cell(0, 6, f"  {gl_pod}", fill=True, new_x="LMARGIN", new_y="NEXT")
        pdf.ln(3)
        pdf.set_text_color(25, 25, 25)

        # 1. Osnovni podaci i profil pacijenta
        pdf.sekcija_naslov("1. Osnovni podaci i profil pacijenta")
        ime_c = _ocisti(ime_pacijenta) or "Nije navedeno"
        datum_k = _ocisti(rezultat_analize.get("datum_kontrole", "-"))
        datum_izv = datetime.now().strftime("%d.%m.%Y.")
        antrop = []
        if visina_cm:
            antrop.append(f"Visina: {visina_cm} cm")
        if tezina_kg:
            antrop.append(f"Težina: {tezina_kg} kg")
        antrop_txt = f" | {' | '.join(antrop)}" if antrop else ""
        pdf.tekst_red(f"Ime i prezime: {ime_c} | Pol: {_ocisti(pol)} | Uzrast: {godine} god.{antrop_txt}")
        pdf.tekst_red(f"Datum izrade izveštaja: {datum_izv} | Predloženi datum kontrolne analize: {datum_k}")
        if _ocisti(simptomi):
            pdf.tekst_red(f"Navedene tegobe / simptomi: {_ocisti(simptomi)}")
        if _ocisti(lekovi):
            pdf.tekst_red(f"Navedena terapija / lekovi: {_ocisti(lekovi)}")

        # Napomena lekara / laboranta za PDF izveštaj
        napomena_c = _ocisti_viselinijski(napomena_lekara)
        if napomena_c:
            pdf.sekcija_naslov("Napomena lekara / laboranta")
            for pasus in napomena_c.splitlines():
                pdf.tekst_red(pasus, size=9.2, indent=2.0)
        # Upozorenja uz lekove ako postoje
        upoz = rezultat_analize.get("upozorenja_lekovi") or []
        if upoz:
            pdf.ln(1)
            for u in upoz:
                pdf.tekst_red(_ocisti(u), size=8.8, indent=3.0, bold_prefix="Upozorenje uz terapiju: ")

        # 1b. Brzi "semafor" pregled i korelacioni uvidi ("velika slika")
        svi_r_pdf = rezultat_analize.get("svi_rezultati") or []
        odst_r_pdf = rezultat_analize.get("odstupanja") or []
        ured_r_pdf = len(svi_r_pdf) - len(odst_r_pdf)
        pdf.sekcija_naslov("1b. Brzi semafor pregled i ključni obrasci")
        pdf.tekst_red(
            f"[ZELENO / UREDNO]: {ured_r_pdf} parametara  |  [CRVENO / VAN OPSEGA]: {len(odst_r_pdf)} parametara  |  [UKUPNO]: {len(svi_r_pdf)}",
            size=9.0,
            indent=1.5,
            bold_prefix="Status nalaza: ",
        )
        kor_pdf = rezultat_analize.get("korelacije") or []
        if kor_pdf:
            for k_item in kor_pdf:
                pdf.tekst_red(
                    f"{_ocisti(k_item.get('obrazac'))} ({_ocisti(k_item.get('parametri'))}) — {_ocisti(k_item.get('objasnjenje'))}",
                    size=8.6,
                    indent=2.5,
                    bold_prefix="• Povezani obrazac: ",
                )

        # 2. Sažetak i zaključak analize
        pdf.sekcija_naslov("2. Sažetak i zaključak analize")
        ai_txt = str(rezultat_analize.get("ai_tumacenje", "") or "")
        if ai_txt.strip():
            for l_raw in ai_txt.splitlines():
                c = _ocisti(l_raw)
                if c:
                    pdf.tekst_red(c)
        else:
            pdf.tekst_red("Analiza je izvršena na osnovu unetih podataka.")

        # Zdravstveni indeksi
        indeksi = rezultat_analize.get("indeksi") or []
        if isinstance(indeksi, list) and indeksi:
            pdf.ln(1.5)
            pdf.tekst_red("Zdravstveni i klinički indeksi:", size=9.2, bold_prefix="• ")
            for ind in indeksi:
                if isinstance(ind, dict):
                    pdf.tekst_red(
                        f"{_ocisti(ind.get('Indeks'))}: {_ocisti(ind.get('Vrednost'))} ({_ocisti(ind.get('Status'))})",
                        size=8.8,
                        indent=4.0,
                        bold_prefix="- ",
                    )

        # 3. Pregled analiziranih parametara i kvalitativni urin
        svi_rez = rezultat_analize.get("svi_rezultati") or []
        if svi_rez:
            pdf.sekcija_naslov("3. Pregled laboratorijskih parametara (LIS)")
            for r in svi_rez:
                pdf.tekst_red(
                    f"{_ocisti(r.get('parametar'))}: {r.get('vrednost')} {_ocisti(r.get('jedinica'))} "
                    f"| Ref: {_ocisti(r.get('referentni_opseg'))} | Status: {_ocisti(r.get('status'))}",
                    size=8.6,
                    indent=2.0,
                    bold_prefix="• ",
                )

        if isinstance(kvalitativni_urin, dict) and kvalitativni_urin:
            pdf.ln(1)
            pdf.tekst_red("Kvalitativni parametri urina:", size=9.0, indent=2.0, bold_prefix="• ")
            for k_u, v_u in kvalitativni_urin.items():
                pdf.tekst_red(f"{_ocisti(k_u)}: {_ocisti(v_u)}", size=8.6, indent=5.0, bold_prefix="- ")

        # 4. Detaljno tumačenje odstupanja
        det_tum = rezultat_analize.get("detaljna_tumacenja") or []
        if det_tum:
            pdf.sekcija_naslov("4. Detaljno tumačenje odstupanja")
            for dt in det_tum:
                pdf.tekst_red(
                    f"{_ocisti(dt.get('parametar'))} — Rezultat: {dt.get('vrednost')} {_ocisti(dt.get('jedinica'))} "
                    f"(Ref: {_ocisti(dt.get('referentni_opseg'))}) | {_ocisti(dt.get('smer'))}",
                    size=9.0,
                    indent=1.5,
                    bold_prefix="▪ ",
                )
                if dt.get("znacenje_smera"):
                    pdf.tekst_red(_ocisti(dt.get("znacenje_smera")), size=8.6, indent=4.5, bold_prefix="Značenje: ")
                if dt.get("uzroci"):
                    pdf.tekst_red(_ocisti(dt.get("uzroci")), size=8.6, indent=4.5, bold_prefix="Mogući uzroci: ")
                if dt.get("resavanje"):
                    pdf.tekst_red(_ocisti(dt.get("resavanje")), size=8.6, indent=4.5, bold_prefix="Preporuka za praćenje: ")
                pdf.ln(1)

        # 5. Ishrana i zdravstveni saveti
        ishrana = rezultat_analize.get("ishrana") or []
        if ishrana:
            pdf.sekcija_naslov("5. Ishrana i zdravstveni saveti")
            for sav in ishrana:
                pdf.tekst_red(_ocisti(sav), size=8.8, indent=2.0, bold_prefix="• ")

        # 6. 7-dnevni jelovnik i spisak za kupovinu
        jelovnik = rezultat_analize.get("jelovnik_7_dana") or rezultat_analize.get("jelovnik")
        if isinstance(jelovnik, dict):
            pdf.sekcija_naslov("6. 7-dnevni jelovnik i spisak za kupovinu")
            if jelovnik.get("naslov"):
                pdf.tekst_red(_ocisti(jelovnik.get("naslov")), size=9.0, indent=1.5, bold_prefix="Plan: ")
            for dan_row in (jelovnik.get("dani") or []):
                if isinstance(dan_row, (list, tuple)) and len(dan_row) >= 4:
                    pdf.tekst_red(
                        f"Doručak: {_ocisti(dan_row[1])} | Ručak: {_ocisti(dan_row[2])} | Večera: {_ocisti(dan_row[3])}",
                        size=8.6,
                        indent=2.5,
                        bold_prefix=f"{_ocisti(dan_row[0])}: ",
                    )
            kupovina = jelovnik.get("lista_kupovina") or []
            if kupovina:
                pdf.ln(1.5)
                pdf.tekst_red("Spisak namirnica za kupovinu:", size=9.0, indent=1.5, bold_prefix="• ")
                for k_stavka in kupovina:
                    pdf.tekst_red(_ocisti(k_stavka), size=8.6, indent=4.5, bold_prefix="- ")

        # 7. Lekovito bilje, recepti i prirodna podrška
        recepti = rezultat_analize.get("recepti_bilje") or []
        alternativa = rezultat_analize.get("alternativa") or []
        preporuceni_smbk = rezultat_analize.get("preporuceni_smbk") or []
        paket_kura = rezultat_analize.get("paket_kura")

        if recepti or alternativa or preporuceni_smbk or paket_kura:
            pdf.sekcija_naslov("7. Lekovito bilje, recepti i prirodna podrška")
            for rec in recepti:
                pdf.tekst_red(_ocisti(rec), size=8.7, indent=2.0, bold_prefix="Recept: ")
            for alt in alternativa:
                pdf.tekst_red(_ocisti(alt), size=8.7, indent=2.0, bold_prefix="Bilje: ")
            for prod in preporuceni_smbk:
                if isinstance(prod, dict):
                    pdf.tekst_red(
                        f"{_ocisti(prod.get('naziv'))} ({_ocisti(prod.get('cena'))}) — {_ocisti(prod.get('indikacija'))}. "
                        f"Primena: {_ocisti(prod.get('upotreba'))}",
                        size=8.6,
                        indent=2.0,
                        bold_prefix="Preparat: ",
                    )
            if isinstance(paket_kura, dict):
                pdf.tekst_red(
                    f"{_ocisti(paket_kura.get('naziv'))} | Sastav: {_ocisti(paket_kura.get('sastav'))} "
                    f"| Promo kod: {_ocisti(paket_kura.get('promo_kod'))}",
                    size=8.6,
                    indent=2.0,
                    bold_prefix="Kombinovana kura: ",
                )

        # 7b. Dijetetski suplementi i grupe lekova (isključivo informativno)
        sup_lek = rezultat_analize.get("suplementi_i_lekovi")
        if isinstance(sup_lek, dict) and sup_lek.get("oblasti"):
            pdf.sekcija_naslov("7b. Dijetetski suplementi i grupe lekova (informativno)")
            pdf.tekst_red(_ocisti(sup_lek.get("upozorenje")), size=8.5, indent=1.5, bold_prefix="VAŽNO: ")
            pdf.ln(1)
            for obl in sup_lek.get("oblasti", []):
                pdf.tekst_red(_ocisti(obl.get("oblast")), size=8.9, indent=1.5, bold_prefix="▪ Oblast: ")
                for s_item in (obl.get("suplementi") or []):
                    pdf.tekst_red(_ocisti(s_item), size=8.5, indent=4.5, bold_prefix="- Suplement (informativno): ")
                for l_item in (obl.get("grupe_lekova") or []):
                    pdf.tekst_red(_ocisti(l_item), size=8.5, indent=4.5, bold_prefix="- Grupa lekova (informativno): ")
                if obl.get("napomena"):
                    pdf.tekst_red(_ocisti(obl.get("napomena")), size=8.4, indent=4.5, bold_prefix="Napomena: ")
                pdf.ln(0.8)

        # 8. Uputstva za korisnika i napomena o bezbednoj primeni
        pdf.sekcija_naslov("8. Uputstva za korisnika i važne napomene")
        uputstva_korisniku = [
            "Ovaj izveštaj je informativno-edukativne prirode i predstavlja podršku razumevanju laboratorijskih nalaza i zdravih životnih navika; ne zamenjuje pregled, dijagnozu i terapiju lekara.",
            "Uvek pokažite laboratorijski nalaz i ovaj izveštaj izabranom lekaru, naročito ako imate izražene simptome, hronična stanja ili odstupanja u više parametara.",
            "Ne menjajte i ne prekidajte propisanu terapiju na svoju ruku; pre uvođenja biljnih čajeva, tinktura ili suplemenata proverite eventualne interakcije sa lekovima koje već pijete.",
            f"Pratite preporučene navike u ishrani i hidraciji tokom narednog perioda i obavite kontrolnu analizu oko predloženog datuma ({datum_k}) ili ranije ukoliko tegobe pojačaju.",
        ]
        for idx_u, u_txt in enumerate(uputstva_korisniku, start=1):
            pdf.tekst_red(u_txt, size=8.7, indent=2.0, bold_prefix=f"{idx_u}. ")

        raw = pdf.output()
        pdf_bytes = bytes(raw) if isinstance(raw, (bytes, bytearray)) else str(raw).encode("latin-1", "replace")
        if temp_logo_path and logo_bytes and os.path.exists(temp_logo_path):
            try:
                os.remove(temp_logo_path)
            except Exception:
                pass
        if pdf_bytes.startswith(b"%PDF-"):
            return pdf_bytes
    except Exception:
        pass

    # Siguran fallback na validan minimalni %PDF-1.4 dokument ako fpdf2 iz bilo kog razloga ne uspe
    fallback_lines = [
        "KOMPLETAN IZVESTAJ ANALIZE ZDRAVLJA",
        f"Ime i prezime: {_transliterisi(_ocisti(ime_pacijenta) or 'Nije navedeno')}",
        f"Pol: {_transliterisi(_ocisti(pol))} | Godine: {godine}",
        f"Datum kontrole: {_transliterisi(_ocisti(rezultat_analize.get('datum_kontrole', '-')))}",
        _transliterisi(_ocisti(rezultat_analize.get("ai_tumacenje", ""))),
        "Uputstvo: Izvestaj je informativan i ne zamenjuje savet lekara.",
    ]
    safe_l = [_prelomi(x, 52).replace("(", "[").replace(")", "]") for x in fallback_lines if x]
    ops = ["BT", "/F1 9 Tf", "40 780 Td", "13 TL"]
    for i_l, s_l in enumerate(safe_l):
        ops.append(f"({s_l}) Tj" if i_l == 0 else f"T* ({s_l}) Tj")
    ops.append("ET")
    st_bytes = "\n".join(ops).encode("latin-1", "replace")
    o1 = b"1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n"
    o2 = b"2 0 obj\n<< /Type /Pages /Kids [3 0 R] /Count 1 >>\nendobj\n"
    o3 = b"3 0 obj\n<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] /Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>\nendobj\n"
    o4 = b"4 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>\nendobj\n"
    o5 = f"5 0 obj\n<< /Length {len(st_bytes)} >>\nstream\n".encode("latin-1") + st_bytes + b"\nendstream\nendobj\n"
    hdr = b"%PDF-1.4\n"
    offs = []
    cur = len(hdr)
    for o in [o1, o2, o3, o4, o5]:
        offs.append(cur)
        cur += len(o)
    xref_p = cur
    xref = [b"xref\n0 6\n0000000000 65535 f \n"] + [f"{off:010d} 00000 n \n".encode("latin-1") for off in offs]
    trl = f"trailer\n<< /Size 6 /Root 1 0 R >>\nstartxref\n{xref_p}\n%%EOF\n".encode("latin-1")
    return hdr + b"".join([o1, o2, o3, o4, o5]) + b"".join(xref) + trl
