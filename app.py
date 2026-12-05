from datetime import datetime
import os
import streamlit as st
import pandas as pd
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
from vezbe_lokomotorni import (
    PROGRAMI_VEZBI,
    predlozi_program_po_simptomima,
    dohvati_program_vezbi,
)

st.set_page_config(
    page_title="ANALIZA ZDRAVLJA – Online savetovalište | Bašta prirode",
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


def stilizuj_red_odstupanja(row):
    status = str(row.get("Status", row.get("Novi status", "")))
    if status and status != "U referentnom opsegu":
        return ["background-color: #FFEBEE; color: #B71C1C; font-weight: 700;"] * len(row)
    return [""] * len(row)


def dohvati_validne_kodove() -> set:
    podrazumevani = {"ZDRAVLJE2026"}
    try:
        if "VALIDNI_KODOVI" in st.secrets:
            raw = st.secrets["VALIDNI_KODOVI"]
            if isinstance(raw, (list, tuple, set)):
                return {str(k).strip().upper() for k in raw if str(k).strip()}
            if isinstance(raw, str):
                return {k.strip().upper() for k in raw.split(",") if k.strip()}
    except Exception:
        pass
    return podrazumevani


st.markdown("""
<div class="main-header">
    <h1>🌿 ANALIZA ZDRAVLJA – Online savetovalište</h1>
    <p>Kompletna laboratorijska procena (LIS referentne vrednosti), zdravstveni indeksi, uporedni pregled nalaza, 7-dnevni jelovnik, lekovito bilje, plan vežbi sa ilustracijama i prirodni preparati (www.smbk.rs).</p>
</div>
""", unsafe_allow_html=True)

with st.sidebar:
    st.header("👤 Podaci o korisniku")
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
                        svi_tekstovi.append(f"--- {uf.name} ---\n{txt_deo}")
                sirovi_tekst = "\n\n".join(svi_tekstovi)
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

    # =========================================================
    # BLOK ZA IPS QR KOD (RSD) I KOD PRISTUPA
    # =========================================================
    with st.expander("💳 Plaćanje pristupa analizi putem IPS QR koda (RSD) i kod pristupa", expanded=not st.session_state["pristup_otkljucan"]):
        col_qr1, col_qr2 = st.columns([1, 2])
        with col_qr1:
            if os.path.exists("ips_qr.png"):
                st.image("ips_qr.png", caption="Skenirajte IPS QR kod u mBanking aplikaciji (800,00 RSD)", width=220)
            else:
                st.info("IPS QR slika (`ips_qr.png`) još nije otpremljena u repozitorijum.")
        with col_qr2:
            st.markdown("""
            **Uputstvo za uplatu u dinarima (RSD):**
            1. Otvorite aplikaciju svoje banke (**mBanking**) i izaberite **IPS skeniraj / Plati**.
            2. Skenirajte QR kod levo (iznos **800,00 RSD**, primalac **Dragan Ljubisavljević, Jagodina**, račun **265-0000000658639-41**).
            3. Nakon uplate javite se na **063/252-441** ili **draganipriroda@gmail.com** za dobijanje koda pristupa, zatim unesite kod ispod.
            """)
            col_kod1, col_kod2 = st.columns([2, 1])
            with col_kod1:
                uneseni_kod = st.text_input(
                    "Kod pristupa:",
                    placeholder="Unesite kod pristupa (npr. AZ-1001)...",
                    key="kod_pristupa_input",
                )
            with col_kod2:
                st.write("")
                st.write("")
                potvrdi_kod_btn = st.button("🔓 Potvrdi kod pristupa", use_container_width=True)

            if potvrdi_kod_btn:
                validni_kodovi = dohvati_validne_kodove()
                if uneseni_kod.strip().upper() in validni_kodovi:
                    st.session_state["pristup_otkljucan"] = True
                    st.success("✅ Kod pristupa je ispravan. Analiza i PDF izveštaj su otključani!")
                else:
                    st.session_state["pristup_otkljucan"] = False
                    st.error("❌ Neispravan kod pristupa. Proverite kod ili izvršite uplatu preko IPS QR koda.")

        if st.session_state["pristup_otkljucan"]:
            st.info("🔓 Pristup je aktivan za ovu sesiju.")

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
        if not st.session_state["pristup_otkljucan"]:
            st.error("🔒 Za pokretanje kompletne analize i preuzimanje PDF izveštaja potrebno je da izvršite uplatu preko IPS QR koda i potvrdite ispravan kod pristupa.")
        elif not uneseni_parametri:
            st.error("❌ Molimo vas da učitate nalaz ili unesete bar jedan laboratorijski parametar veći od 0.")
        else:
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
            pdf_bytes = generisi_pdf_izvestaj(
                ime_pacijenta=ime_korisnika,
                pol=pol,
                godine=int(godine),
                rezultat_analize=rezultat,
                simptomi=simptomi,
                lekovi=lekovi if "lekovi" in locals() else "",
                visina_cm=float(visina_cm) if "visina_cm" in locals() and visina_cm else None,
                tezina_kg=float(tezina_kg) if "tezina_kg" in locals() and tezina_kg else None,
                kvalitativni_urin=st.session_state.get("ocr_kvalitativni_urin"),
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

        st.markdown("#### 🌿 Dodatna prirodna podrška iz Bašte prirode / SMBK:")
        st.info(
            "Uz ciljane vežbe i rasterećenje, za podršku zglobovima, hrskavici i smirivanje zapaljenskih procesa "
            "pogledajte **Tinkturu gljive Veselka** i **Brezin sok (5L)** na [www.smbk.rs](https://www.smbk.rs)."
        )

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
