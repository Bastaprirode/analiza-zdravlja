import streamlit as st
import pandas as pd
from analiza_engine import (
    grupisi_sve_parametre,
    dohvati_opseg,
    ekstraktuj_tekst_iz_fajla,
    parsiraj_parametre_iz_teksta,
    analiziraj_nalaz,
    generisi_pdf_izvestaj,
    SMBK_KATALOG
)

st.set_page_config(
    page_title="ANALIZA ZDRAVLJA – Laboratorijska i holistička procena",
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
    .main-header {
        background: linear-gradient(90deg, #1B5E20 0%, #388E3C 100%);
        padding: 1.4rem 1.8rem;
        border-radius: 12px;
        color: white;
        margin-bottom: 1.5rem;
    }
    .main-header h1 {
        margin: 0;
        font-size: 1.9rem;
    }
    .main-header p {
        margin: 0.3rem 0 0 0;
        opacity: 0.92;
        font-size: 1rem;
    }
    .metric-card {
        background-color: #F1F8E9;
        border-left: 5px solid #2E7D32;
        padding: 1rem;
        border-radius: 8px;
        margin-bottom: 0.8rem;
        color: #1B2A1E;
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
</style>
""", unsafe_allow_html=True)

if "ocr_vrednosti" not in st.session_state:
    st.session_state["ocr_vrednosti"] = {}
if "ocr_sirovi_tekst" not in st.session_state:
    st.session_state["ocr_sirovi_tekst"] = ""

st.markdown("""
<div class="main-header">
    <h1>🌿 ANALIZA ZDRAVLJA – Online savetovalište</h1>
    <p>Učitajte laboratorijski nalaz (PDF/slika) ili unesite parametre krvi i urina ručno za detaljno AI tumačenje, ishranu, lekovito bilje, recepte i prirodne proizvode.</p>
</div>
""", unsafe_allow_html=True)

with st.sidebar:
    st.header("👤 Podaci o korisniku")
    ime_korisnika = st.text_input("Ime i prezime (opciono, za PDF)", placeholder="Npr. Marko Marković")
    pol = st.radio("Pol (obavezno zbog referentnih vrednosti):", ["Muškarac", "Žena"], horizontal=True)
    godine = st.number_input("Godine starosti:", min_value=1, max_value=120, value=45, step=1)
    simptomi = st.text_area(
        "Tegobe, simptomi ili terapija koju već koristite:",
        placeholder="Npr. umor, vrtoglavica, povišen pritisak, bol u zglobovima...",
        height=100
    )

    st.divider()
    if st.button("🗑️ Resetuj sve unete vrednosti", use_container_width=True):
        st.session_state["ocr_vrednosti"] = {}
        st.session_state["ocr_sirovi_tekst"] = ""
        for key in list(st.session_state.keys()):
            if key.startswith("param_"):
                del st.session_state[key]
        st.rerun()

    st.info(
        "**Medicinska napomena:** Rezultati i preporuke služe u edukativne i preventivne svrhe "
        "i ne predstavljaju zvaničnu medicinsku dijagnozu."
    )

with st.expander("📄 KORAK 1: Automatsko učitavanje nalaza iz PDF-a ili fotografije (OCR)", expanded=True):
    col_up1, col_up2 = st.columns([2, 1])
    with col_up1:
        uploaded_file = st.file_uploader(
            "Otpremite nalaz iz laboratorije (PDF, JPG, JPEG, PNG):",
            type=["pdf", "jpg", "jpeg", "png"]
        )
    with col_up2:
        st.write("")
        st.write("")
        pokreni_ocr = st.button("🔍 Očitaj parametre iz dokumenta", type="primary", use_container_width=True)

    if uploaded_file is not None and pokreni_ocr:
        with st.spinner("Očitavam laboratorijski nalaz i prepoznajem parametre..."):
            file_bytes = uploaded_file.read()
            sirovi_tekst = ekstraktuj_tekst_iz_fajla(file_bytes, uploaded_file.name)
            st.session_state["ocr_sirovi_tekst"] = sirovi_tekst
            prepoznati = parsiraj_parametre_iz_teksta(sirovi_tekst)
            st.session_state["ocr_vrednosti"].update(prepoznati)

            for p_naziv, p_val in prepoznati.items():
                st.session_state[f"param_{p_naziv}"] = float(p_val)

            if prepoznati:
                st.success(f"✅ Uspešno prepoznato **{len(prepoznati)}** parametara! Proverite ih i po potrebi dopunite u Koraku 2 ispod.")
            else:
                st.warning("⚠️ Nije automatski prepoznat nijedan parametar. Proverite kvalitet slike ili unesite vrednosti ručno u Koraku 2.")

    if st.session_state["ocr_sirovi_tekst"]:
        with st.expander("Prikaži očitan sirovi tekst sa nalaza"):
            st.text(st.session_state["ocr_sirovi_tekst"])

st.subheader("🧪 KORAK 2: Unos i provera parametara krvi i mokraće")
st.caption("Ostavite **0.00** za parametre koje niste radili. Vrednosti učitane putem OCR-a su već popunjene.")

kategorije = grupisi_sve_parametre()
tab_nazivi = list(kategorije.keys())
tabs = st.tabs(tab_nazivi)

uneseni_parametri = {}

for tab, kat_naziv in zip(tabs, tab_nazivi):
    with tab:
        lista_parametara = kategorije[kat_naziv]
        cols = st.columns(3)
        for idx, param in enumerate(lista_parametara):
            opseg = dohvati_opseg(param, pol)
            if opseg:
                ref_tekst = f"Ref: {opseg[0]} - {opseg[1]} {opseg[2]}"
            else:
                ref_tekst = "Ref: -"

            default_val = float(st.session_state["ocr_vrednosti"].get(param, 0.0))
            with cols[idx % 3]:
                val = st.number_input(
                    label=f"{param} ({ref_tekst})",
                    min_value=0.0,
                    max_value=100000.0,
                    value=default_val,
                    step=0.01,
                    format="%.2f",
                    key=f"param_{param}"
                )
                if val > 0.0:
                    uneseni_parametri[param] = val

st.divider()

col_btn1, col_btn2, col_btn3 = st.columns([1, 2, 1])
with col_btn2:
    analiziraj_btn = st.button("🚀 POKRENI KOMPLETNU ANALIZU ZDRAVLJA", type="primary", use_container_width=True)

if analiziraj_btn:
    if not uneseni_parametri:
        st.error("❌ Molimo vas da učitate nalaz ili unesete bar jedan laboratorijski parametar veći od 0.")
    else:
        with st.spinner("Analiziram rezultate, proveravam referentne vrednosti i pripremam plan akcije..."):
            rezultat = analiziraj_nalaz(
                uneseni_parametri=uneseni_parametri,
                pol=pol,
                godine=int(godine),
                simptomi=simptomi
            )

        st.success(f"Analiza završena! Obrađeno ukupno **{len(rezultat['svi_rezultati'])}** parametara, pronađeno **{len(rezultat['odstupanja'])}** odstupanja.")

        m1, m2, m3 = st.columns(3)
        m1.metric("Ukupno analizirano", len(rezultat["svi_rezultati"]))
        m2.metric("U referentnim granicama", len(rezultat["svi_rezultati"]) - len(rezultat["odstupanja"]))
        m3.metric("Odstupanja van opsega", len(rezultat["odstupanja"]))

        st.markdown("### 📊 Pregled svih analiziranih parametara")
        df_prikaz = pd.DataFrame([
            {
                "Parametar": r["Parametar"],
                "Vaša vrednost": r["Vrednost"],
                "Referentni opseg": r["Ref. opseg"],
                "Jedinica": r["Jedinica"],
                "Status": r["Status"]
            }
            for r in rezultat["svi_rezultati"]
        ])
        st.dataframe(df_prikaz, use_container_width=True, hide_index=True)

        st.markdown('<div class="metric-card">', unsafe_allow_html=True)
        st.markdown(rezultat["ai_tumacenje"])
        st.markdown('</div>', unsafe_allow_html=True)

        st.markdown("### 🌿 Personalizovane preporuke na osnovu vašeg nalaza")
        r_tab1, r_tab2, r_tab3 = st.tabs([
            "🥗 Ishrana i dijetetski režim",
            "🌱 Lekovito bilje i recepti",
            "🧴 Prirodni proizvodi (Bašta prirode / SMBK)"
        ])

        with r_tab1:
            if rezultat["ishrana"]:
                for stavka in rezultat["ishrana"]:
                    st.markdown(f"- {stavka}")
            else:
                st.info("Za unete parametre nema posebnih ograničenja — preporučuje se raznovrsna, prirodna ishrana bogata povrćem, vlaknima i kvalitetnim tečnostima.")

        with r_tab2:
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

        with r_tab3:
            if rezultat.get("preporuceni_smbk"):
                st.markdown("#### 🌟 Preporučeni proizvodi iz ponude Bašta prirode / SMBK:")
                p_cols = st.columns(len(rezultat["preporuceni_smbk"]))
                for idx, prod in enumerate(rezultat["preporuceni_smbk"]):
                    with p_cols[idx]:
                        st.markdown(
                            f"""
                            <div class="product-box">
                                <strong>{prod['naziv']}</strong><br/>
                                <small style="color:#2E7D32;">{prod['oznaka']}</small>
                                <p style="margin-top:0.5rem; font-size:0.9rem;">{prod['indikacija']}</p>
                                <p style="font-size:0.85rem; color:#444;"><em>Primena:</em> {prod['upotreba']}</p>
                                <a href="{prod['link']}" target="_blank" style="display:inline-block; margin-top:0.4rem; padding:0.4rem 0.8rem; background:#2E7D32; color:#fff; text-decoration:none; border-radius:6px; font-size:0.85rem;">Pogledaj na smbk.rs →</a>
                            </div>
                            """,
                            unsafe_allow_html=True
                        )

            if rezultat["proizvodi"]:
                st.markdown("#### 📦 Dodatne preporuke prirodnih preparata iz baze:")
                for stavka in rezultat["proizvodi"]:
                    st.markdown(f"- {stavka}")

            if rezultat["sqlite_dodaci"]:
                st.markdown("#### 📚 Zapisi iz baze prirodnih lekova:")
                for db_item in rezultat["sqlite_dodaci"]:
                    st.markdown(f"- **{db_item['izvor']}:** {db_item['sadrzaj']}")

        st.divider()
        pdf_bytes = generisi_pdf_izvestaj(
            ime_pacijenta=ime_korisnika,
            pol=pol,
            godine=int(godine),
            rezultat_analize=rezultat
        )
        st.download_button(
            label="📥 PREUZMI KOMPLETAN PDF IZVEŠTAJ",
            data=pdf_bytes,
            file_name="Analiza_Zdravlja_Izvestaj.pdf",
            mime="application/pdf",
            type="primary",
            use_container_width=True
        )

# ---------------------------------------------------------
# REKLAMNI BLOK ZA PROIZVODE SA SMBK.RS (Uvek dostupan na dnu)
# ---------------------------------------------------------
st.markdown("""
<div class="promo-banner">
    <h3 style="margin-top:0; color:#1B5E20;">🌿 Prirodni proizvodi – Bašta prirode &amp; SMBK (www.smbk.rs)</h3>
    <p style="margin-bottom:0.8rem;">
        Izaberite proverene prirodne preparate i rešenja direktno iz naše proizvodnje i ponude na <strong>www.smbk.rs</strong>:
    </p>
    <ul style="margin-bottom:0.8rem; line-height:1.6;">
        <li><strong>Brezin sok</strong> – prirodan sok breze za detoksikaciju, podršku bubrezima i urinarnom traktu.</li>
        <li><strong>Tinktura veselke</strong> – prirodni preparat za jačanje imuniteta, otpornosti i opšte vitalnosti organizma.</li>
        <li><strong>Sikavica (Tinktura sikavice)</strong> – tradicionalna biljna podrška zdravlju i regeneraciji jetre i varenju.</li>
        <li><strong>SMBK ponuda</strong> – prirodni preparati i praktični proizvodi dostupni na <strong>www.smbk.rs</strong>.</li>
    </ul>
    <p style="margin:0; font-size:0.95rem;">
        🌐 Sajt: <a href="https://www.smbk.rs" target="_blank"><strong>www.smbk.rs</strong></a> &nbsp;|&nbsp;
        📞 Telefon: <strong>063/252-441</strong> &nbsp;|&nbsp;
        ✉️ E-mail: <strong>draganipriroda@gmail.com</strong>
    </p>
</div>
""", unsafe_allow_html=True)
