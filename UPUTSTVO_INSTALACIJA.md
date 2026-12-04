# UPUTSTVO KORAK PO KORAK: Postavljanje online aplikacije ANALIZA ZDRAVLJA na vaš sajt

Ovaj paket sadrži **sve kompletne fajlove** (nove optimizovane web module + vaše postojeće baze znanja) spremne za lokalno pokretanje i besplatno postavljanje na internet i ugradnju u vaš WordPress sajt (`www.smbk.rs`).

---

## Sadržaj paketa
1. `app.py` – Glavna web aplikacija (korisnički interfejs u Streamlit-u)
2. `analiza_engine.py` – Optimizovani motor za OCR/PDF čitanje, obradu parametara, AI tumačenje i PDF izveštaje
3. `requirements.txt` – Spisak Python biblioteka potrebnih za rad
4. `packages.txt` – Sistemski paketi (Tesseract OCR za srpski/engleski i Poppler za PDF) za cloud server
5. `referentne_vrednosti.py` – Vaša baza referentnih vrednosti
6. `ishrana.py` – Vaša baza preporuka za ishranu
7. `alternativna_medicina.py` – Vaša baza prirodnih lekova i bilja
8. `prirodni_proizvodi.py` – Vaša baza prirodnih proizvoda
9. `natural_remedies.db` – Vaša SQLite baza znanja

---

## DEO 1: Lokalno pokretanje na vašem računaru (opciono, za probu)
1. Raspakujte sve fajlove iz ove ZIP arhive u jedan folder (npr. `C:\AnalizaZdravljaWeb`).
2. Otvorite Command Prompt (CMD) ili Terminal u tom folderu.
3. Instalirajte potrebne biblioteke komandom:
   ```bash
   pip install -r requirements.txt
   ```
4. Pokrenite web aplikaciju komandom:
   ```bash
   streamlit run app.py
   ```
5. Aplikacija će se automatski otvoriti u vašem pregledaču na adresi `http://localhost:8501`.

---

## DEO 2: Besplatno postavljanje aplikacije na internet (Streamlit Cloud)

### Korak 1: Otpremanje fajlova na GitHub
1. Idite na [https://github.com](https://github.com) i prijavite se (ili napravite besplatan nalog).
2. Kliknite na dugme **New** (kreiranje novog repozitorijuma).
3. Unesite naziv repozitorijuma, npr. `analiza-zdravlja`.
4. Izaberite opciju **Private** (privatno, kako vaš kod i baze znanja ne bi bili javno dostupni drugima) i kliknite **Create repository**.
5. Na sledećem ekranu kliknite na link **uploading an existing file**.
6. Prevucite **svih 9 fajlova** iz raspakovanog foldera (nemojte ubacivati `.env` fajl sa tajnim ključevima!) i kliknite na zeleno dugme **Commit changes**.

### Korak 2: Povezivanje sa Streamlit Community Cloud-om
1. Idite na [https://share.streamlit.io](https://share.streamlit.io) i prijavite se klikom na **Continue with GitHub**.
2. Kliknite na **Create app** -> **Deploy a public/private app from GitHub**.
3. Popunite sledeća tri polja:
   - **Repository:** izaberite `vaše-korisničko-ime/analiza-zdravlja`
   - **Branch:** `main`
   - **Main file path:** `app.py`
4. *(Opciono)* Ako imate OpenAI API ključ za napredno AI tumačenje:
   - Kliknite na **Advanced settings...**
   - U polje **Secrets** upišite:
     ```toml
     OPENAI_API_KEY = "sk-vaš-tajni-ključ-ovde"
     ```
   - *(Napomena: Ako nemate OpenAI ključ, ostavite prazno — aplikacija ima ugrađen stručni sistem koji radi potpuno samostalno i besplatno).*
5. Kliknite na **Deploy!**
6. Sačekajte 2–3 minuta dok server instalira biblioteke. Kada se aplikacija učita, kopirajte njenu web adresu iz adresne trake pregledača (npr. `https://analiza-zdravlja.streamlit.app`).

---

## DEO 3: Ugradnja aplikacije u vaš WordPress sajt (`www.smbk.rs`)

Da bi vaši posetioci koristili aplikaciju direktno na vašem sajtu bez napuštanja domena:

1. Prijavite se u administraciju vašeg WordPress sajta (`www.smbk.rs/wp-admin`).
2. U levom meniju kliknite na **Stranice (Pages) -> Dodaj novu (Add New)**.
3. Kao naslov stranice upišite: **Analiza zdravlja** (adresa stranice će biti `www.smbk.rs/analiza-zdravlja`).
4. Kliknite na znak **+** za dodavanje novog bloka, pronađite blok **Prilagođeni HTML (Custom HTML)** i nalepite sledeći kod (zamenite `VAS-LINK` adresom koju ste dobili na Streamlit-u, uz dodatak `?embed=true` na kraju):

```html
<div style="width: 100%; max-width: 1200px; margin: 0 auto;">
  <iframe
    src="https://VAS-LINK.streamlit.app/?embed=true"
    style="width: 100%; height: 1450px; border: none; border-radius: 12px; box-shadow: 0 4px 20px rgba(0,0,0,0.08);"
    allow="camera; microphone; clipboard-read; clipboard-write"
  ></iframe>
</div>
```

5. Kliknite **Objavi (Publish)** u gornjem desnom uglu.
6. Idite na **Izgled (Appearance) -> Meniji (Menus)** i dodajte novu stranicu **Analiza zdravlja** u glavni navigacioni meni vašeg sajta.

---

### Važna napomena o spavanju besplatnog servera
Besplatni Streamlit Cloud server uspava aplikaciju ako je niko ne poseti duže od 24–48 sati. Kada sledeći posetilac otvori stranicu, pojaviće se dugme *"Yes, get this app back up!"* i aplikacija se budi za oko 20 sekundi. Ako želite da se nikada ne uspavljuje, možete podesiti besplatan servis **UptimeRobot** ([https://uptimerobot.com](https://uptimerobot.com)) da na svakih 15 minuta poseti vaš Streamlit link.
