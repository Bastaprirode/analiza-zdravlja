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


def _dohvati_admin_lozinku() -> str:
    try:
        for klj in ("ADMIN_LOZINKA", "PRO_ADMIN_PIN"):
            if klj in st.secrets and str(st.secrets[klj]).strip():
                return str(st.secrets[klj]).strip()
    except Exception:
        pass
    env_p = os.environ.get("ADMIN_LOZINKA", "").strip()
    return env_p if env_p else "admin123"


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

    napomena_lekara = st.text_area(
        "🩺 Napomena lekara / laboranta (štampa se u PDF-u):",
        placeholder="Unesite stručnu napomenu, komentar uz nalaz ili preporuku za pacijenta...",
        height=110,
        key="pro_napomena_lekara",
    )

    st.divider()
    st.header("👤 Podaci o pacijentu")
    ime_korisnika = st.text_input("Ime i prezime (opciono, za PDF)", placeholder="Npr. Marko Marković")
    pol = st.radio("Pol (obavezno zbog referentnih vrednosti):", ["Muškarac", "Žena"], horizontal=True)
    godine = st.number_input("Godine starosti:", min_value=1, max_value=120, value=45, step=1)

    col_vt1, col_vt2 = st.columns(2)
    with col_vt1:
        visina_cm = st.number_input("Visina (cm):", min_value=0.0, max_value=250.0, value=0.0, step=1.0)
    with col_vt2:
        tezina_kg = st.number_input("Težina (kg):", min_value=0.0, max_value=300.0, value=0.0, step=0.5)

    simptomi = st.text_area(
        "Tegobe, simptomi ili lekovi koje već pijete:",
        placeholder="Npr. umor, diskus hernija, išijas, stenoza, pijem aspirin / metformin...",
        height=105,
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
        for key in list(st.session_state.keys()):
            if key.startswith("param_"):
                del st.session_state[key]
        st.rerun()

    st.info(
        "**Medicinska napomena:** Rezultati, vežbe i preporuke služe u edukativne i preventivne svrhe "
        "i ne predstavljaju zvaničnu medicinsku dijagnozu niti zamenu za pregled lekara."
    )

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
            st.write("")
            st.write("")
            pokreni_ocr = st.button("🔍 Očitaj parametre iz dokumenta", type="primary", use_container_width=True)

        if uploaded_files and pokreni_ocr:
            with st.spinner("Očitavam laboratorijski nalaz i usklađujem LIS nazive parametara..."):
                svi_tekstovi = []
                for uf in uploaded_files:
                    fb = uf.read()
                    txt_deo = ekstraktuj_tekst_iz_fajla(fb, uf.name)
                    if txt_deo:
                        svi_tekstovi.append(f"--- {uf.name} ---
{txt_deo}")
                sirovi_tekst = "

".join(svi_tekstovi)
                st.session_state["ocr_sirovi_tekst"] = sirovi_tekst
                sirovi_parsirani = parsiraj_parametre_iz_teksta(sirovi_tekst)
                prepoznati = {}
                for k_raw, v_raw in sirovi_parsirani.items():
                    kanon_k = normalizuj_naziv_parametra(k_raw)
                    prepoznati[kanon_k] = round(float(v_raw), 2)

                st.session_state["ocr_vrednosti"].clear()
                st.session_state["ocr_vrednosti"].update(prepoznati)
                for k_state in list(st.session_state.keys()):
                    if k_state.startswith("param_"):
                        del st.session_state[k_state]
                for p_naziv, p_val in prepoznati.items():
                    st.session_state[f"param_{p_naziv}"] = round(float(p_val), 2)

                if prepoznati:
                    st.success(f"✅ Uspešno prepoznato i usklađeno **{len(prepoznati)}** parametara prema LIS nazivima!")
                    st.rerun()
                else:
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
            st.caption(f"ℹ️ {poruka_trosak}")
            with st.spinner("Analiziram rezultate prema LIS referentnim opsezima..."):
                rezultat = analiziraj_nalaz(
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
                    "odstupanja_broj": len(rezultat["odstupanja"]),
                })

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
            for p_naziv, p_val in uneseni_parametri.items():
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
                if rezultat["alternativa"]:
                    st.markdown("#### 🌿 Preporuke iz baze lekovitog bilja:")
                    for stavka in rezultat["alternativa"]:
                        st.markdown(f"- {stavka}")
                if not rezultat.get("recepti_bilje") and not rezultat["alternativa"]:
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

            sup_lek_ui = rezultat.get("suplementi_i_lekovi")
            if isinstance(sup_lek_ui, dict) and sup_lek_ui.get("oblasti"):
                st.markdown("### 💊 Informativne smernice: dijetetski suplementi i grupe lekova")
                st.warning(f"⚠️ **{sup_lek_ui.get('upozorenje', '')}**")
                for obl_ui in sup_lek_ui["oblasti"]:
                    with st.expander(f"📌 {obl_ui['oblast']}", expanded=False):
                        if obl_ui.get("suplementi"):
                            st.markdown("**Dijetetetski suplementi (informativno):**")
                            for s_u in obl_ui["suplementi"]:
                                st.markdown(f"- {s_u}")
                        if obl_ui.get("grupe_lekova"):
                            st.markdown("**Grupe lekova i terapijski pravci (informativno — uz nadzor lekara):**")
                            for l_u in obl_ui["grupe_lekova"]:
                                st.markdown(f"- {l_u}")
                        if obl_ui.get("napomena"):
                            st.caption(f"Napomena: {obl_ui['napomena']}")

            st.divider()
            logo_bajtovi = logo_fajl.getvalue() if logo_fajl is not None else None
            podaci_ustanove_pdf = {
                "naziv": naziv_ustanove,
                "adresa": adresa_ustanove,
                "telefon": telefon_ustanove,
                "logo_bytes": logo_bajtovi,
            }
            pdf_bytes = generisi_pdf_izvestaj(
                ime_pacijenta=ime_korisnika,
                pol=pol,
                godine=int(godine),
                rezultat_analize=rezultat,
                simptomi=simptomi,
                lekovi=simptomi,
                visina_cm=float(visina_cm) if visina_cm else None,
                tezina_kg=float(tezina_kg) if tezina_kg else None,
                kvalitativni_urin=st.session_state.get("ocr_kvalitativni_urin"),
                podaci_ustanove=podaci_ustanove_pdf,
                napomena_lekara=napomena_lekara,
            )
            st.download_button(
                label="📥 PREUZMI KOMPLETAN PDF IZVEŠTAJ (sa jelovnikom i preporukama)",
                data=pdf_bytes,
                file_name="Analiza_Zdravlja_Kompletan_Izvestaj.pdf",
                mime="application/pdf",
                type="primary",
                use_container_width=True,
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
        st.info(
            "Unesite administratorsku lozinku / PIN za pristup evidenciji korisnika, pregledu uplata i odobravanju pristupa "
            "(podrazumevano: `admin123`, ili vrednost `ADMIN_LOZINKA` / `PRO_ADMIN_PIN` iz `st.secrets`)."
        )
        with st.form("admin_login_form"):
            adm_pass = st.text_input("Administratorska lozinka / PIN:", type="password")
            adm_submit = st.form_submit_button("Prijavi se u Admin meni", type="primary")
            if adm_submit:
                if adm_pass == _dohvati_admin_lozinku():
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
