import os
import re
import io
import math
import sqlite3
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Any, Optional

from PIL import Image, ImageOps, ImageEnhance
import pytesseract
from pypdf import PdfReader
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from dotenv import load_dotenv

load_dotenv()

from referentne_vrednosti import referentne_vrednosti
from ishrana import ishrana
from alternativna_medicina import alternativna_medicina
from prirodni_proizvodi import prirodni_proizvodi

DB_PATH = os.path.join(os.path.dirname(__file__), "natural_remedies.db")

SMBK_KATALOG = [
    {
        "id": "brezin-sok",
        "naziv": "Brezin sok (100% prirodni sok breze, 5L)",
        "cena": "4.500 RSD",
        "kljucne_rec": ["brez", "bubre", "urin", "mokrać", "mokrac", "detoks", "zglob", "reuma", "tečnost", "otok", "egfr", "kreatinin", "urea"],
        "indikacija": "Prirodna podrška detoksikaciji organizma, funkciji bubrega i urinarnog trakta, izbacivanju viška tečnosti i opštoj vitalnosti.",
        "upotreba": "Pije se svež ili blago rashlađen (2–3 dl dnevno u kurativnom ciklusu od 20 dana).",
        "link": "https://www.smbk.rs/prodavnica/",
        "oznaka": "Bašta prirode • smbk.rs"
    },
    {
        "id": "tinktura-sikavice",
        "naziv": "Tinktura semena sikavice (100 ml)",
        "cena": "2.000 RSD",
        "kljucne_rec": ["ast", "alt", "ggt", "bilirubin", "jetr", "holesterol", "ldl", "triglicerid", "masnoć", "de ritis", "lipid"],
        "indikacija": "Ciljana biljna podrška za regeneraciju i zaštitu ćelija jetre, žučnih puteva i regulaciju masnoća u krvi.",
        "upotreba": "20–30 kapi razblaženo u malo vode ili čaja 2–3 puta dnevno pre obroka.",
        "link": "https://www.smbk.rs/prodavnica/",
        "oznaka": "Bašta prirode • smbk.rs"
    },
    {
        "id": "tinktura-veselke",
        "naziv": "Tinktura gljive Veselka (Phallus impudicus)",
        "cena": "4.800 RSD",
        "kljucne_rec": ["imunit", "crp", "leukocit", "sedimentacij", "upal", "vitalnost", "oporavak", "zglob", "kardio"],
        "indikacija": "Prirodni preparat za snažno jačanje imuniteta, smirivanje zapaljenskih procesa, podršku krvnim sudovima i oporavak.",
        "upotreba": "Koristi se po 1 kafena kašičica 1–2 puta dnevno pre jela uz redovan unos vode.",
        "link": "https://www.smbk.rs/prodavnica/",
        "oznaka": "Bašta prirode • smbk.rs"
    },
    {
        "id": "smbk-asortiman",
        "naziv": "SMBK prirodni preparati i kućna rešenja",
        "cena": "Po izboru",
        "kljucne_rec": ["glukoz", "šećer", "gvožđ", "hemoglobin", "pritisak", "energij", "zdravlj"],
        "indikacija": "Kompletna ponuda prirodnih preparata i praktičnih uređaja iz radionice Bašta prirode / SMBK.",
        "upotreba": "Pogledajte sve proizvode na www.smbk.rs ili pozovite 063/252-441 za savet.",
        "link": "https://www.smbk.rs",
        "oznaka": "SMBK • www.smbk.rs"
    }
]

PAKETI_KURE = {
    "jetra_masnoce": {
        "naziv": "Paket za regeneraciju jetre i regulaciju masnoća (30 dana)",
        "sastav": "Tinktura semena sikavice + Brezin sok 5L",
        "opis": "Sinergijska kombinacija silimarina iz sikavice i prirodnog soka breze za dubinsko čišćenje jetre i snižavanje triglicerida i LDL holesterola.",
        "promo_kod": "ZDRAVLJE10",
        "link": "https://www.smbk.rs/prodavnica/"
    },
    "imunitet_detoks": {
        "naziv": "Paket za imunitet, otpornost i detoksikaciju (30 dana)",
        "sastav": "Tinktura gljive Veselka + Brezin sok 5L",
        "opis": "Kompletna prirodna podrška kod povišenih zapaljenskih markera, pada energije i oporavka organizma.",
        "promo_kod": "ZDRAVLJE10",
        "link": "https://www.smbk.rs/prodavnica/"
    }
}

RECEPTI_PO_OBLASTIMA = {
    "jetra": (
        "**Recept – Čajna mešavina za podršku jetri i žuči:** Pomešati jednake delove ploda sikavice (blago izgnječenog), "
        "korena maslačka i lista artičoke. Jednu supenu kašiku mešavine preliti sa 2,5 dl ključale vode, poklopiti i ostaviti "
        "da odstoji 15–20 minuta. Procediti i piti mlako 2 puta dnevno (ujutru na prazan stomak i uveče)."
    ),
    "bubrezi_urin": (
        "**Recept – Biljni čaj za urinarni trakt i izbacivanje tečnosti:** Pomešati list breze, kukuruznu svilu i list "
        "brusnice (ili uve) u odnosu 2:1:1. Dve kašike mešavine preliti sa 4 dl vrele vode, ostaviti 15 minuta poklopljeno, "
        "procediti i piti tokom dana u manjim gutljajima (uz dovoljan unos čiste vode)."
    ),
    "krv_gvozdje": (
        "**Recept – Tonik za krvnu sliku i prirodni napitak sa vitaminom C:** Jednu kašičicu suvog lista koprive preliti "
        "sa 2 dl vrele vode, ostaviti 10 minuta i procediti. Po želji dodati sok od pola limuna ili sveže ceđeni sok od cvekle "
        "i šargarepe radi bolje iskoristivosti gvožđa iz ishrane."
    ),
    "secer_lipidi": (
        "**Recept – Napitak sa cimetom i biljna podrška metabolizmu:** Pola kašičice cejlonskog cimeta i 1 kašičicu "
        "mlevenog lanenog semena umešati u čašu mlake vode ili jogurta uz obrok, a između obroka piti čaj od lista duda "
        "ili koprive (uz kontrolu glukoze i lipida)."
    ),
    "imunitet_upale": (
        "**Recept – Imuno čaj od šipurka, koprive i đumbira:** U 3 dl ključale vode staviti 1 kašiku zdrobljenog šipurka "
        "i 2 kolutića svežeg đumbira, kuvati 5 minuta, skloniti sa vatre, dodati 1 kašičicu koprive i ostaviti još 10 minuta. "
        "Procediti i piti toplo."
    )
}

JELOVNICI_7_DANA = {
    "jetra_lipidi": {
        "naslov": "7-dnevni jelovnik za rasterećenje jetre i snižavanje masnoća",
        "dani": [
            ("Ponedeljak", "Ovsene pahuljice sa lanenim semenom i jabukom", "Čorba od povrća, grilovani file oslića i blitva sa belim lukom", "Mladi nemasni sir, integralni dvopek i salata od rukole
