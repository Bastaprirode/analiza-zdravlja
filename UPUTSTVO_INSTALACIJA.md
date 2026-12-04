# ANALIZA ZDRAVLJA - Ažurirani paket sa preciznim OCR prepoznavanjem

## Šta je uključeno u ZIP arhivu:
1. `app.py` – ažurirana glavna Streamlit aplikacija (precizan upis očitanih numeričkih i kvalitativnih parametara u LIS polja, formatiranje 3 decimale za `Bazofili #` i `Specificna tezina urina`, prikaz očitanog kvalitativnog urina, kao i precizno poređenje starog i novog nalaza).
2. `analiza_engine.py` – ažuriran modul sa funkcijom `ocitaj_parametre_sa_fajlova()` (AI Vision OCR sa striktnim LIS mapiranjem svih sekcija sa obe strane nalaza + automatski fallback na lokalni Tesseract OCR).
3. `requirements.txt` – dodati paketi `google-genai>=1.0.0` i `pydantic>=2.0.0`.
4. `lis_referentne_baze.py`, `tumacenja_parametara.py`, `vezbe_lokomotorni.py`, `packages.txt` – kompletni prateći fajlovi aplikacije spremni za repozitorijum.

## Podešavanje na Streamlit Cloud-u:
U **App settings -> Secrets** dodaj svoj Gemini API ključ:
```toml
GEMINI_API_KEY = "TVOJ_GEMINI_API_KLJUC"
```
