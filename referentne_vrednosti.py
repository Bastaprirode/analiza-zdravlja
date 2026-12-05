import textwrap

# Definiše maksimalni broj karaktera po liniji (može se promeniti)
MAX_CHARS_PER_LINE = 120

# Funkcija za formatiranje opisa sa prelomima linija
def format_description(description, max_chars):
    wrapped_lines = textwrap.fill(description, width=max_chars)
    return f'"""{wrapped_lines}"""'

referentne_vrednosti = {
    # 1. KRVNA SLIKA (Hemogram)
    "Leukociti (WBC) 1000/ml": (
        4, 10.5,
        format_description(
            "Povišeno: infekcija, upala; smanjeno: imunodeficijencija. Leukociti su bela krvna zrnca ključna za imuni sistem, proizvode se u koštanoj srži i uključuju neutrofile (borba protiv bakterija), limfocite (virusni imunitet), monocite, eozinofile i bazofile. Normalne vrednosti: 4–10,5 hiljada po mikrolitru. Povišeni nivoi (leukocitoza) mogu ukazivati na akutne bakterijske infekcije, hronične upale (npr. artritis), stres, traumu ili ozbiljna stanja poput leukemije; lekovi poput kortikosteroida takođe mogu povećati nivoe. Smanjeni nivoi (leukopenija) ukazuju na oslabljen imunitet, često zbog virusnih infekcija (npr. HIV), autoimunih bolesti, nedostatka vitamina B12 ili folata, hemoterapije ili aplastične anemije. Ključni za dijagnostiku i praćenje imunih i inflamatornih stanja.",
            MAX_CHARS_PER_LINE
        )
    ),

    "Eritrociti (RBC) mln/ml": {
        "muškarac": (
            4.7, 6.1,
            format_description(
                "Smanjene vrednosti: anemija. Eritrociti su crvena krvna zrnca koja prenose kiseonik iz pluća do tkiva putem hemoglobina, proizvode se u koštanoj srži pod kontrolom eritropoetina iz bubrega, a razgrađuju se u slezeni i jetri nakon 120 dana. Normalne vrednosti za muškarce: 4,7–6,1 milion po mikrolitru. Povišeni nivoi (eritrocitoza) su retki, ali mogu ukazivati na dehidraciju, hronične bolesti pluća ili srca (kompenzacija za hipoksiju), policitemiju veru, pušenje ili život na visini. Smanjene vrednosti ukazuju na anemiju uzrokovanu gubitkom krvi (npr. povreda), nedostatkom gvožđa, nedostatkom vitamina B12 ili folata, hroničnim bolestima (bubrega, jetre) ili hemolizom (razaranje eritrocita). Važni za dijagnostiku anemije, praćenje eritropoeze i oksigenacije tkiva.",
                MAX_CHARS_PER_LINE
            )
        ),
        "žena": (
            4.2, 5.4,
            format_description(
                "Smanjene vrednosti: anemija. Eritrociti prenose kiseonik i ugljen-dioksid, proizvode se u koštanoj srži pod stimulacijom eritropoetina i razgrađuju nakon 120 dana u slezeni i jetri. Normalne vrednosti za žene: 4,2–5,4 miliona po mikrolitru, niže zbog fizioloških razlika (manja mišićna masa, menstruacija). Povišeni nivoi su retki (dehidracija, policitemija), dok smanjene vrednosti ukazuju na anemiju zbog menstrualnog gubitka krvi, nedostatka gvožđa, vitamina B12 ili folata, hroničnih bolesti ili hemolize. Ključni za dijagnostiku anemije i procenu kapaciteta krvi za prenos kiseonika.",
                MAX_CHARS_PER_LINE
            )
        ),
    },

    "Hemoglobin (HGB) g/dl": {
        "muškarac": (
            13.8, 17.2,
            format_description(
                "Nisko: anemija. Hemoglobin je protein u eritrocitima koji veže kiseonik i ugljen-dioksid zahvaljujući gvožđu, sintetiše se u koštanoj srži i razgrađuje u jetri i slezeni do bilirubina. Normalne vrednosti za muškarce: 13,8–17,2 g/dL. Povišeni nivoi su retki, uzrokovani dehidracijom, hroničnom hipoksijom (pušenje, bolesti pluća) ili policitemijom, povećavajući viskoznost krvi i rizik od tromboze. Nizak hemoglobin ukazuje na anemiju, uzrokovanu gubitkom krvi, nedostatkom gvožđa, vitamina B12 ili folata, ili hroničnim bolestima (bubrega, upala), izazivajući umor, bledilo i slabost. Ključni za dijagnostiku anemije i procenu oksigenacije.",
                MAX_CHARS_PER_LINE
            )
        ),
        "žena": (
            12.1, 15.1,
            format_description(
                "Nisko: anemija. Hemoglobin u eritrocitima omogućava transport kiseonika, sintetiše se u koštanoj srži i razgrađuje do bilirubina. Normalne vrednosti za žene: 12,1–15,1 g/dL, niže zbog fizioloških razlika. Povišeni nivoi ukazuju na dehidraciju ili hipoksiju (retko), dok nizak hemoglobin signalizira anemiju često zbog menstrualnog gubitka krvi, nedostatka gvožđa, vitamina B12 ili folata, ili hroničnih bolesti, izazivajući umor i otežano disanje. Važan za dijagnostiku anemije i praćenje zdravlja krvi.",
                MAX_CHARS_PER_LINE
            )
        )
    },

    "Hematokrit (HTC) %": {
        "muškarac": (
            40, 54,
            format_description(
                "Nisko: anemija. Hematokrit je procenat zapremine krvi koji čine eritrociti, pokazuje sposobnost krvi da prenosi kiseonik; meri se centrifugiranjem. Normalne vrednosti za muškarce: 40–54%. Povišeni nivoi ukazuju na dehidraciju, policitemiju ili hronične bolesti pluća/srca, povećavajući rizik od tromboze. Nizak hematokrit signalizira anemiju zbog gubitka krvi, nedostatka gvožđa, vitamina B12 ili folata, ili hemolize, izazivajući umor i slabost. Ključni za dijagnostiku anemije i praćenje eritropoeze ili gubitka krvi.",
                MAX_CHARS_PER_LINE
            )
        ),
        "žena": (
            36.1, 44.3,
            format_description(
                "Nisko: anemija. Hematokrit pokazuje procenat eritrocita u krvi, važan za oksigenaciju, meri se centrifugiranjem. Normalne vrednosti za žene: 36,1–44,3%, niže zbog fiziologije. Povišeni nivoi su retki (dehidracija, policitemija), dok niske vrednosti ukazuju na anemiju, često zbog menstruacije, nedostatka gvožđa, vitamina B12 ili folata, ili hroničnih bolesti, izazivajući bledilo i umor. Koristan za dijagnostiku anemije i praćenje zdravlja krvi.",
                MAX_CHARS_PER_LINE
            )
        ),
    },

    "MCV fl": (
        80, 100,
        format_description(
            "Povišeno: makrocitna anemija; smanjeno: mikrocitna anemija. MCV (srednji volumen eritrocita) meri prosečnu veličinu eritrocita, izračunava se iz hematokrita i broja eritrocita. Normalne vrednosti: 80–100 femtolitara. Povišen MCV ukazuje na makrocitnu anemiju, gde su eritrociti veći zbog nedostatka vitamina B12 ili folata, alkoholizma ili bolesti jetre; retko zbog mijelodisplazije. Smanjen MCV signalizira mikrocitnu anemiju, gde su eritrociti manji zbog nedostatka gvožđa ili talasemije. Ključni za klasifikaciju anemija i praćenje sinteze eritrocita.",
            MAX_CHARS_PER_LINE
        )
    ),

    "MCH pg": (
        27, 34,
        format_description(
            "Povišeno: makrocitna anemija; smanjeno: mikrocitna anemija. MCH (srednji sadržaj hemoglobina u eritrocitu) pokazuje prosečnu količinu hemoglobina po eritrocitu, izračunava se iz hemoglobina i broja eritrocita. Normalne vrednosti: 27–34 pikograma. Povišen MCH ukazuje na makrocitnu anemiju (nedostatak B12 ili folata), gde veći eritrociti nose više hemoglobina. Smanjen MCH signalizira mikrocitnu anemiju (nedostatak gvožđa, talasemija), gde manji eritrociti imaju manje hemoglobina. Važan za dijagnostiku tipa anemije i sinteze hemoglobina.",
            MAX_CHARS_PER_LINE
        )
    ),

    "MCHC g/dL": (
        32, 36,
        format_description(
            "Povišeno: hiperhromna anemija; smanjeno: hipohromna anemija. MCHC (srednja koncentracija hemoglobina u eritrocitu) meri količinu hemoglobina u eritrocitima, izračunava se iz hemoglobina i hematokrita. Normalne vrednosti: 32–36 g/dL. Povišen MCHC ukazuje na hiperhromnu anemiju (npr. sferocitoza), gde su eritrociti abnormalno zasićeni hemoglobinom. Smanjen MCHC signalizira hipohromnu anemiju (nedostatak gvožđa, talasemija), gde eritrociti imaju manje hemoglobina i izgledaju bledo. Ključni za procenu kvaliteta eritrocita i dijagnostiku anemije.",
            MAX_CHARS_PER_LINE
        )
    ),

    "RDW %": (
        11.5, 14.5,
        format_description(
            "Povišeno: anemija, nedostatak gvožđa. RDW (širina distribucije eritrocita) meri varijaciju veličine eritrocita, ukazujući na uniformnost ili anizocitozu. Normalne vrednosti: 11,5–14,5%. Povišen RDW ukazuje na nejednake eritrocite, često kod anemija zbog nedostatka gvožđa, vitamina B12 ili folata, hemolize ili ranih stadijuma anemije; može biti normalan kod talasemije sa niskim MCV. Smanjene vrednosti nemaju dijagnostički značaj. Važan za razlikovanje uzroka anemije i praćenje eritropoeze.",
            MAX_CHARS_PER_LINE
        )
    ),

    "Trombociti (PLT)": (
        150000, 450000,
        format_description(
            "Povišeno: upala; smanjeno: trombocitopenija. Trombociti su fragmenti megakariocita iz koštane srži, ključni za zgrušavanje krvi i zaustavljanje krvarenja aktiviranjem na mestu povrede. Normalne vrednosti: 150.000–450.000 po mikrolitru. Povišeni nivoi (trombocitoza) mogu biti reaktivni (upala, infekcije, rak, nakon splenektomije) ili primarni (esencijalna trombocitemija), povećavajući rizik od tromboze. Smanjeni nivoi (trombocitopenija) ukazuju na smanjenu proizvodnju (aplastična anemija, hemoterapija), povećano razaranje (autoimune bolesti, ITP) ili gubitak (krvarenje), izazivajući modrice i krvarenje. Ključni za procenu hemostaze i zdravlja koštane srži.",
            MAX_CHARS_PER_LINE
        )
    ),

    "MPV fL": (
        7.4, 10.4,
        format_description(
            "Povišeno: trombocitopenija; smanjeno: aplastična anemija. MPV (srednji volumen trombocita) meri prosečnu veličinu trombocita, odražavajući njihovu aktivnost i starost – mlađi trombociti su veći. Normalne vrednosti: 7,4–10,4 femtolitara. Povišen MPV ukazuje na trombocitopeniju, gde koštana srž kompenzuje razaranje trombocita (npr. ITP, gubitak krvi) proizvodnjom većih, aktivnijih trombocita. Smanjen MPV signalizira smanjenu proizvodnju u koštanoj srži (npr. aplastična anemija). Važan za dijagnostiku uzroka promena u broju trombocita i funkciji koštane srži.",
            MAX_CHARS_PER_LINE
        )
    ),

    "Neutrofili x1000/ml": (
        1.8, 8,
        format_description(
            "Povišeno: bakterijska infekcija, upala. Neutrofili su najbrojniji leukociti, proizvode se u koštanoj srži i brzo reaguju na bakterijske infekcije putem fagocitoze. Normalne vrednosti: 1,8–8 hiljada po mikrolitru. Povišeni nivoi ukazuju na akutne bakterijske infekcije (npr. pneumonija), inflamatorne procese (apendicitis), stres, traumu ili leukemiju; lekovi poput kortikosteroida mogu ih povećati. Smanjeni nivoi mogu nastati zbog virusnih infekcija, hemoterapije, autoimunih stanja ili aplastične anemije, smanjujući otpornost na bakterije. Ključni za dijagnostiku akutnih inflamatornih stanja.",
            MAX_CHARS_PER_LINE
        )
    ),

    "Neutrofili %": (
        40, 70,
        format_description(
            "Povišeno: bakterijska infekcija, upala, stres. Procenat neutrofila pokazuje njihov relativni udeo među leukocitima. Normalne vrednosti: 40–70%. Povišen procenat ukazuje na bakterijske infekcije, akutnu upalu, fizički ili emocionalni stres, ili hronične bolesti, često praćeno leukocitozom. Smanjen procenat može biti posledica virusnih infekcija (kada dominiraju limfociti) ili imunodeficijencije. Važan za diferencijalnu dijagnostiku imunih odgovora i praćenje infekcija.",
            MAX_CHARS_PER_LINE
        )
    ),

    "Limfociti x1000/ml": (
        1, 4.5,
        format_description(
            "Povišeno: virusna infekcija. Limfociti (B, T i NK ćelije) su ključni za adaptivni imunitet, proizvode se u koštanoj srži i limfnim tkivima, bore se protiv virusa i proizvode antitela. Normalne vrednosti: 1–4,5 hiljada po mikrolitru. Povišeni nivoi ukazuju na virusne infekcije (npr. mononukleoza), hronične upale ili limfoproliferativne bolesti (leukemija, limfom). Smanjeni nivoi mogu nastati zbog imunodeficijencije (HIV), hemoterapije, stresa ili autoimunih bolesti. Kritični za procenu dugoročnog imuniteta i dijagnostiku virusnih stanja.",
            MAX_CHARS_PER_LINE
        )
    ),

    "Limfociti %": (
        20, 45,
        format_description(
            "Povišeno: virusna infekcija, hronična upala. Procenat limfocita pokazuje njihov udeo među leukocitima. Normalne vrednosti: 20–45%. Povišen procenat ukazuje na virusne infekcije (npr. hepatitis), hronične upale ili leukemiju (npr. HLL), dok smanjen može biti posledica akutnih bakterijskih infekcija (dominacija neutrofila) ili imunodeficijencije. Koristan za dijagnostiku dugoročnih imunih stanja i praćenje virusnih bolesti.",
            MAX_CHARS_PER_LINE
        )
    ),

    "Monociti x1000/ml": (
        0.03, 0.8,
        format_description(
            "Povišeno: hronične infekcije, upala. Monociti su leukociti koji se pretvaraju u makrofage ili dendritične ćelije u tkivima, čiste patogene i mrtve ćelije. Normalne vrednosti: 0,03–0,8 hiljada po mikrolitru. Povišeni nivoi ukazuju na hronične infekcije (npr. tuberkuloza), inflamatorne bolesti (lupus, artritis) ili leukemiju. Smanjeni nivoi su retki, ali mogu nastati zbog aplastične anemije, hemoterapije ili imunodeficijencije. Važni za dijagnostiku hroničnih inflamatornih procesa i praćenje imunog odgovora.",
            MAX_CHARS_PER_LINE
        )
    ),

    "Eozinofili x1000/ml": (
        0.05, 0.5,
        format_description(
            "Povišeno: alergije, parazitske infekcije. Eozinofili su leukociti koji se bore protiv parazita i učestvuju u alergijskim reakcijama, oslobađajući histamin. Normalne vrednosti: 0,05–0,5 hiljada po mikrolitru. Povišeni nivoi ukazuju na alergije (astma, ekcem), parazitske infekcije (crvi), autoimune bolesti ili retko leukemiju. Smanjeni nivoi nisu značajni, ali mogu nastati zbog stresa ili terapije kortikosteroidima. Ključni za dijagnostiku alergijskih i parazitskih stanja.",
            MAX_CHARS_PER_LINE
        )
    ),

    "Bazofili x1000/ml": (
        0.0, 0.1,
        format_description(
            "Povišeno: alergije, hronične bolesti. Bazofili su najređi leukociti, uključeni u alergijske reakcije oslobađanjem histamina i heparina. Normalne vrednosti: 0,0–0,1 hiljada po mikrolitru. Povišeni nivoi ukazuju na alergije, hronične inflamatorne bolesti ili mijeloproliferativne poremećaje (npr. leukemija). Smanjeni nivoi nemaju dijagnostički značaj i česti su u normalnim uslovima. Korisni za praćenje alergijskih stanja i diferencijalnu dijagnostiku.",
            MAX_CHARS_PER_LINE
        )
    ),

    "Sedimentacija eritrocita (ESR) mm/h": (
        3, 15,
        format_description(
            "Povišene vrednosti: upala, infekcija. Sedimentacija eritrocita meri brzinu taloženja eritrocita u plazmi, nespecifični pokazatelj upale povezan sa prisustvom proteina poput fibrinogena. Normalne vrednosti: 3–15 mm/h. Povišene vrednosti ukazuju na akutnu ili hroničnu upalu (artritis), infekcije, maligne bolesti, anemiju ili trudnoću, dok smanjene vrednosti nemaju značaj, ali mogu ukazivati na policitemiju ili niske proteine. Korisna za praćenje inflamatornih procesa i dijagnostiku sistemskih bolesti.",
            MAX_CHARS_PER_LINE
        )
    ),

    "Retikulociti %": (
        0.5, 2.0,
        format_description(
            "Povišeno: hemoliza, oporavak od anemije; smanjeno: aplastična anemija. Retikulociti su mladi eritrociti koji ukazuju na aktivnost koštane srži u proizvodnji crvenih krvnih zrnaca. Normalne vrednosti: 0,5–2,0%. Povišeni nivoi ukazuju na povećanu eritropoezu zbog hemolize ili oporavka od anemije (npr. nakon terapije gvožđem), dok smanjeni nivoi ukazuju na narušenu funkciju koštane srži (aplastična anemija, hemoterapija). Ključni za dijagnostiku anemija i praćenje regeneracije eritrocita.",
            MAX_CHARS_PER_LINE
        )
    ),

    # 2. BIOHEMIJA KRVI
    "Glukoza (krv) mg/dL": (
        70, 99,
        format_description(
            "Povišeno: dijabetes; smanjeno: hipoglikemija. Glukoza je primarni izvor energije za ćelije, reguliše je insulin i glukagon iz pankreasa, apsorbuje se iz hrane i skladišti u jetri. Normalne vrednosti: 70–99 mg/dL. Povišene vrednosti ukazuju na dijabetes (loša kontrola glukoze), stres, infekcije ili lekove (kortikosteroide), izazivajući žeđ, umor i često mokrenje. Smanjene vrednosti (hipoglikemija) signaliziraju predoziranje insulinom, gladovanje, bolesti jetre ili alkoholizam, izazivajući znojenje, drhtanje i slabost. Ključna za dijagnostiku dijabetesa i praćenje metabolizma.",
            MAX_CHARS_PER_LINE
        )
    ),

    "HbA1c %": (
        4.0, 5.6,
        format_description(
            "Povišeno: dijabetes, loša kontrola glukoze. HbA1c meri prosečnu koncentraciju glukoze u krvi tokom 2-3 meseca, vezujući se za hemoglobin u eritrocitima. Normalne vrednosti: 4,0–5,6%. Povišeni nivoi ukazuju na dijabetes ili lošu glikemijsku kontrolu, povećavajući rizik od komplikacija (oči, bubrezi); zavise od dugoročnog unosa šećera i životnog veka eritrocita. Smanjeni nivoi nemaju dijagnostički značaj. Kritični za praćenje hroničnog upravljanja dijabetesom i efikasnost terapije.",
            MAX_CHARS_PER_LINE
        )
    ),

    "Kreatinin mg/dL": {
        "muškarac": (
            0.7, 1.3,
            format_description(
                "Povišeno: oštećenje bubrega. Kreatinin je produkt razgradnje kreatina u mišićima, filtrira se u bubrezima i izlučuje u mokraći, pokazujući njihovu funkciju. Normalne vrednosti za muškarce: 0,7–1,3 mg/dL. Povišeni nivoi ukazuju na oštećenje bubrega (akutna ili hronična insuficijencija), dehidraciju, lekove (npr. antibiotike) ili povećanu mišićnu masu; mogu izazvati umor i edeme. Smanjeni nivoi imaju značaj samo kod smanjene mišićne mase. Ključni za dijagnostiku i praćenje funkcije bubrega.",
                MAX_CHARS_PER_LINE
            )
        ),
        "žena": (
            0.6, 1.1,
            format_description(
                "Povišeno: oštećenje bubrega. Kreatinin nastaje iz kreatina u mišićima, izlučuje se preko bubrega, pokazujući njihovu funkciju. Normalne vrednosti za žene: 0,6–1,1 mg/dL, niže zbog smanjene mišićne mase. Povišeni nivoi signaliziraju oštećenje bubrega (insuficijencija), dehidraciju ili lekove, izazivajući slabost i edeme. Smanjeni nivoi nisu dijagnostički značajni osim kod neuhranjenosti. Važan za procenu zdravlja bubrega i dijagnostiku bubrežnih bolesti.",
                MAX_CHARS_PER_LINE
            )
        )
    },

    "Urea mg/dL": (
        16.6, 48.5,
        format_description(
            "Povišeno: oštećenje bubrega, dehidracija. Urea je krajnji produkt metabolizma proteina u jetri, filtrira se u bubrezima i izlučuje u mokraći, ukazujući na njihovu funkciju i unos proteina. Normalne vrednosti: 16,6–48,5 mg/dL. Povišeni nivoi ukazuju na oštećenje bubrega, dehidraciju, visok unos proteina ili gastrointestinalno krvarenje, izazivajući umor i mučninu. Smanjeni nivoi signaliziraju bolesti jetre (smanjena sinteza) ili neuhranjenost. Ključna za procenu funkcije bubrega i metabolizma proteina.",
            MAX_CHARS_PER_LINE
        )
    ),

    "AST (SGOT) U/l": (
        5, 31,
        format_description(
            "Povišeno: oštećenje jetre, oštećenje mišića. AST (aspartat aminotransferaza) je enzim prisutan u jetri, srcu i mišićima, oslobađa se u krvotok prilikom oštećenja ovih tkiva. Normalne vrednosti: 5–31 U/L. Povišeni nivoi ukazuju na oštećenje jetre (hepatitis, ciroza), oštećenje mišića (povrede, distrofija), infarkt miokarda ili alkoholizam, izazivajući bol u stomaku ili slabost. Smanjeni nivoi nemaju dijagnostički značaj. Ključni za dijagnostiku bolesti jetre i praćenje oštećenja tkiva.",
            MAX_CHARS_PER_LINE
        )
    ),

    "ALT (SGPT)": (
        7, 56,
        format_description(
            "Povišeno: oštećenje jetre. ALT (alanin aminotransferaza) je enzim uglavnom u jetri, specifičan pokazatelj njenog oštećenja. Normalne vrednosti: 7–56 U/L. Povišeni nivoi ukazuju na hepatitis (virusni, alkoholni), cirozu, lekove (npr. acetaminofen) ili masnu jetru, izazivajući žuticu ili umor. Smanjeni nivoi nisu značajni osim kod zdravih osoba. Važan za dijagnostiku i praćenje zdravlja jetre.",
            MAX_CHARS_PER_LINE
        )
    ),

    "Alkalna fosfataza (ALP) U/l": (
        30, 120,
        format_description(
            "Povišeno: bolesti jetre, bolesti kostiju. Alkalna fosfataza je enzim prisutan u jetri, kostima, žučnim kanalima i posteljici, oslobađa se prilikom oštećenja ili povećane aktivnosti ovih tkiva. Normalne vrednosti: 30–120 U/L. Povišeni nivoi ukazuju na bolesti jetre (opstrukcija žučnih kanala, hepatitis), kosti (Pagetova bolest, prelomi), trudnoću ili tumore, izazivajući bol ili žuticu. Smanjeni nivoi nemaju značaj osim kod retkih nedostataka. Korisna za dijagnostiku poremećaja jetre i kostiju.",
            MAX_CHARS_PER_LINE
        )
    ),

    "Gama GT (GGT)": {
        "muškarac": (
            9, 48,
            format_description(
                "Povišeno: bolesti jetre, alkoholizam. Gama GT (gama-glutamil transferaza) je enzim u jetri i žučnim kanalima, osetljiv na oštećenja i toksične supstance. Normalne vrednosti za muškarce: 9–48 U/L. Povišeni nivoi ukazuju na bolesti jetre (hepatitis, ciroza), alkoholizam, opstrukciju žučnih kanala ili lekove, izazivajući umor ili žuticu. Smanjeni nivoi nemaju dijagnostički značaj. Ključni za dijagnostiku problema jetre i praćenje štete povezane sa alkoholom.",
                MAX_CHARS_PER_LINE
            )
        ),
        "žena": (
            9, 36,
            format_description(
                "Povišeno: bolesti jetre, alkoholizam. Gama GT je enzim u jetri, ukazuje na njeno zdravlje i osetljiv je na alkohol i toksine. Normalne vrednosti za žene: 9–36 U/L, niže zbog fiziologije. Povišeni nivoi signaliziraju bolesti jetre (hepatitis, ciroza), alkoholizam ili probleme sa žučnim kanalima, izazivajući bol ili žuticu. Smanjeni nivoi nemaju značaj. Važan za procenu zdravlja jetre i dijagnostiku toksičnog oštećenja.",
                MAX_CHARS_PER_LINE
            )
        )
    },

    "Ukupni proteini g/L": (
        64, 83,
        format_description(
            "Smanjeno: neuhranjenost, bolesti jetre. Ukupni proteini (albumin i globulini) sintetišu se u jetri, održavaju onkotski pritisak i imunitet. Normalne vrednosti: 64–83 g/L. Povišeni nivoi su retki (dehidracija, hronične infekcije), dok smanjeni ukazuju na neuhranjenost, bolesti jetre (ciroza), gubitak proteina (nefrotični sindrom) ili malapsorpciju, izazivajući edeme. Korisno za opštu procenu zdravlja i dijagnostiku poremećaja jetre.",
            MAX_CHARS_PER_LINE
        )
    ),

    "Albumin g/L": (
        35, 55,
        format_description(
            "Smanjeno: bolesti jetre, bolesti bubrega. Albumin je protein koji sintetiše jetra, ključan za održavanje onkotskog pritiska i transport supstanci. Normalne vrednosti: 35–55 g/L. Povišeni nivoi su retki (dehidracija), dok smanjeni ukazuju na bolesti jetre (hepatitis, ciroza), bolesti bubrega (nefrotični sindrom), neuhranjenost ili hroničnu upalu, izazivajući edeme i slabost. Važan za dijagnostiku funkcija jetre i bubrega.",
            MAX_CHARS_PER_LINE
        )
    ),

    "Globulini g/L": (
        20, 35,
        format_description(
            "Povišeno: hronične infekcije, bolesti jetre. Globulini uključuju antitela i transportne proteine, proizvode se u jetri i imunim ćelijama. Normalne vrednosti: 20–35 g/L. Povišeni nivoi ukazuju na hronične infekcije (tuberkuloza), autoimune bolesti (lupus), bolesti jetre ili multipli mijelom, dok smanjeni signaliziraju imunodeficijenciju ili neuhranjenost. Korisno za dijagnostiku imunih stanja i bolesti jetre.",
            MAX_CHARS_PER_LINE
        )
    ),

    "A/G odnos": (
        1.1, 2.5,
        format_description(
            "Smanjeno: bolesti jetre, nefrotski sindrom. A/G odnos (albumin/globulini) pokazuje ravnotežu između ovih proteina, odražavajući funkciju jetre i gubitak proteina. Normalne vrednosti: 1,1–2,5. Smanjen odnos ukazuje na bolesti jetre (smanjena sinteza albumina), nefrotski sindrom (gubitak albumina), hronične infekcije ili maligne bolesti, izazivajući edeme. Povišeni nivoi nemaju značaj. Važan za dijagnostiku poremećaja jetre i bubrega.",
            MAX_CHARS_PER_LINE
        )
    ),

    "Ukupni bilirubin mg/dl": (
        0.2, 1.2,
        format_description(
            "Povišeno: žutica, bolesti jetre. Bilirubin je produkt razgradnje hemoglobina iz eritrocita u slezeni, metaboliše se u jetri i izlučuje u žuči. Normalne vrednosti: 0,2–1,2 mg/dL. Povišeni nivoi ukazuju na žuticu, bolesti jetre (hepatitis, ciroza), opstrukciju žučnih kanala ili hemolizu, izazivajući žutu kožu i oči; mogu biti uzrokovani lekovima ili gladovanjem. Smanjeni nivoi nemaju dijagnostički značaj. Ključan za dijagnostiku bolesti jetre i žutice.",
            MAX_CHARS_PER_LINE
        )
    ),

    "Direktni bilirubin mg/dl": (
        0.0, 0.3,
        format_description(
            "Povišeno: opstrukcija žučnih kanala. Direktni (konjugovani) bilirubin nastaje u jetri, izlučuje se u žuči i ukazuje na njenu funkciju. Normalne vrednosti: 0,0–0,3 mg/dL. Povišeni nivoi ukazuju na opstrukciju žučnih kanala (kamen, tumor), bolesti jetre (hepatitis) ili cirozu, izazivajući tamnu mokraću i žuticu. Smanjeni nivoi nemaju značaj. Važan za dijagnostiku poremećaja žuči i jetre.",
            MAX_CHARS_PER_LINE
        )
    ),

    "Indirektni bilirubin mg/dl": (
        0.1, 1.0,
        format_description(
            "Povišeno: hemoliza, bolesti jetre. Indirektni (nekonjugovani) bilirubin nastaje razgradnjom hemoglobina u slezeni, prenosi se u jetru za konjugaciju. Normalne vrednosti: 0,1–1,0 mg/dL. Povišeni nivoi ukazuju na hemolizu (razaranje eritrocita), bolesti jetre (Gilbertov sindrom) ili smanjenu konjugaciju, izazivajući žuticu. Smanjeni nivoi nemaju značaj. Ključan za dijagnostiku hemolitičkih i jetrinih stanja.",
            MAX_CHARS_PER_LINE
        )
    ),

    "LDH (Laktat dehidrogenaza) U/l": (
        140, 280,
        format_description(
            "Povišeno: oštećenje tkiva. LDH je enzim prisutan u mnogim tkivima (jetra, srce, mišići), oslobađa se prilikom oštećenja ćelija. Normalne vrednosti: 140–280 U/L. Povišeni nivoi ukazuju na oštećenje tkiva (infarkt, hepatitis), hemolizu, rak ili povredu mišića, izazivajući bol ili slabost. Smanjeni nivoi nemaju značaj. Korisno za dijagnostiku širokog spektra oštećenja tkiva.",
            MAX_CHARS_PER_LINE
        )
    ),

    "Amilaza U/l": (
        28, 100,
        format_description(
            "Povišeno: pankreatitis. Amilaza je enzim iz pankreasa i pljuvačnih žlezda, razgrađuje skrob i izlučuje se u mokraći. Normalne vrednosti: 28–100 U/L. Povišeni nivoi ukazuju na pankreatitis (akutni ili hronični), opstrukciju kanala ili bolesti pljuvačnih žlezda (zaušnjaci), izazivajući bol u stomaku. Smanjeni nivoi nemaju značaj. Ključan za dijagnostiku poremećaja pankreasa.",
            MAX_CHARS_PER_LINE
        )
    ),

    "Lipaza U/l": (
        13, 60,
        format_description(
            "Povišeno: pankreatitis. Lipaza je enzim iz pankreasa koji razgrađuje masti, specifičan pokazatelj njegovog oštećenja. Normalne vrednosti: 13–60 U/L. Povišeni nivoi ukazuju na pankreatitis (akutni ili hronični), opstrukciju ili tumore pankreasa, izazivajući bol i mučninu. Smanjeni nivoi nemaju značaj. Važan za dijagnostiku i praćenje zdravlja pankreasa.",
            MAX_CHARS_PER_LINE
        )
    ),

    "Mokraćna kiselina mg/dL": {
        "muškarac": (
            3.4, 7.0,
            format_description(
                "Povišeno: giht, bolesti bubrega. Mokraćna kiselina je produkt razgradnje purina u jetri, izlučuje se preko bubrega, ukazujući na njihovu funkciju i metabolizam. Normalne vrednosti za muškarce: 3,4–7,0 mg/dL. Povišeni nivoi ukazuju na giht (talog kristala u zglobovima), bolesti bubrega, visok unos purina (meso) ili leukemiju, izazivajući bol u zglobovima. Smanjeni nivoi nemaju značaj osim kod niskog unosa purina. Ključan za dijagnostiku gihta i poremećaja bubrega.",
                MAX_CHARS_PER_LINE
            )
        ),
        "žena": (
            2.4, 6.0,
            format_description(
                "Povišeno: giht, bolesti bubrega. Mokraćna kiselina nastaje iz purina, izlučuje se putem bubrega, ukazujući na njihovu funkciju. Normalne vrednosti za žene: 2,4–6,0 mg/dL, niže zbog fiziologije. Povišeni nivoi signaliziraju giht, bolesti bubrega, visok unos purina ili hemolizu, izazivajući bol u zglobovima. Smanjeni nivoi nemaju značaj. Važan za praćenje metabolizma purina i dijagnostiku gihta.",
                MAX_CHARS_PER_LINE
            )
        )
    },

    "CK (Kreatin kinaza) U/l": (
        38, 174,
        format_description(
            "Povišeno: oštećenje mišića, infarkt. CK je enzim u mišićima, srcu i mozgu, oslobađa se prilikom oštećenja ovih tkiva. Normalne vrednosti: 38–174 U/L. Povišeni nivoi ukazuju na oštećenje mišića (rabdomioliza, distrofija), infarkt miokarda ili fizički napor, izazivajući bol i slabost. Smanjeni nivoi nemaju značaj. Ključan za dijagnostiku oštećenja mišića i srca.",
            MAX_CHARS_PER_LINE
        )
    ),

    "CK-MB U/l": (
        0, 24,
        format_description(
            "Povišeno: oštećenje srčanog mišića. CK-MB je podtip kreatin kinaze specifičan za srce, oslobađa se prilikom njegovog oštećenja. Normalne vrednosti: 0–24 U/L. Povišeni nivoi ukazuju na infarkt miokarda, miokarditis ili traumu srca, izazivajući bol u grudima. Smanjeni nivoi nemaju značaj. Važan za dijagnostiku akutnih srčanih stanja.",
            MAX_CHARS_PER_LINE
        )
    ),

    "Troponin I ng/mL": (
        0, 0.04,
        format_description(
            "Povišeno: infarkt miokarda. Troponin I je protein u srčanom mišiću koji se oslobađa prilikom oštećenja i najspecifičniji je marker za srce. Normalne vrednosti: 0–0,04 ng/mL. Povišeni nivoi ukazuju na infarkt miokarda, nestabilnu anginu ili miokarditis, izazivajući bol i dispneju. Smanjeni nivoi nemaju značaj. Kritičan za dijagnostiku i praćenje oštećenja srca.",
            MAX_CHARS_PER_LINE
        )
    ),

    "Laktat mmol/L": (
        0.5, 2.0,
        format_description(
            "Povišeno: hipoksija, šok. Laktat je produkt anaerobnog metabolizma glukoze, povećava se kada tkivima nedostaje kiseonika. Normalne vrednosti: 0,5–2,0 mmol/L. Povišeni nivoi ukazuju na hipoksiju (šok, sepsa, infarkt), laktacidozu ili naporan fizički napor, izazivajući ubrzano disanje i slabost. Smanjeni nivoi nemaju dijagnostički značaj. Ključan za dijagnostiku kritičnih stanja i praćenje oksigenacije tkiva.",
            MAX_CHARS_PER_LINE
        )
    ),

    # 3. LIPIDNI PROFIL
    "Holesterol mg/dL": (
        125, 200,
        format_description(
            "Povišeno: rizik od kardiovaskularnih bolesti. Holesterol je lipid u krvi, sintetiše se u jetri i unosi hranom, neophodan za ćelijske membrane i hormone. Normalne vrednosti: 125–200 mg/dL. Povišeni nivoi ukazuju na hiperholesterolemiju, povećavajući rizik od ateroskleroze, infarkta ili moždanog udara; uzrokovani dijetom, genetikom ili hipotireozom. Smanjeni nivoi mogu ukazivati na neuhranjenost ili bolesti jetre. Ključan za procenu kardiovaskularnog zdravlja.",
            MAX_CHARS_PER_LINE
        )
    ),

    "Trigliceridi mg/dL": (
        40, 150,
        format_description(
            "Povišeno: bolesti jetre, dijabetes, hipotireoza. Trigliceridi su masti u krvi, zalihe energije, sintetišu se iz hrane u jetri. Normalne vrednosti: 40–150 mg/dL. Povišeni nivoi ukazuju na bolesti jetre, dijabetes, hipotireozu, alkoholizam ili lošu ishranu, povećavajući rizik za pankreatitis i aterosklerozu. Smanjeni nivoi signaliziraju neuhranjenost ili malapsorpciju. Važan za dijagnostiku metaboličkih i kardiovaskularnih poremećaja.",
            MAX_CHARS_PER_LINE
        )
    ),

    "LDL (loš holesterol) mg/dL": (
        0, 100,
        format_description(
            "Povišeno: rizik od kardiovaskularnih bolesti. LDL (lipoprotein niske gustine) prenosi holesterol do tkiva, doprinoseći stvaranju plaka u arterijama. Normalne vrednosti: 0–100 mg/dL. Povišeni nivoi ukazuju na hiperlipidemiju, povećavajući rizik od ateroskleroze, infarkta ili moždanog udara; uzrokovani dijetom, genetikom ili sedentarnim načinom života. Smanjeni nivoi nemaju značaj osim u terapiji. Ključan za procenu srčanog rizika.",
            MAX_CHARS_PER_LINE
        )
    ),

    "HDL (dobar holesterol) mg/dL": {
        "muškarac": (
            40, 60,
            format_description(
                "Smanjeno: rizik od srčanih bolesti. HDL (lipoprotein visoke gustine) uklanja holesterol iz tkiva i vraća ga u jetru, štiteći od ateroskleroze. Normalne vrednosti za muškarce: 40–60 mg/dL. Smanjeni nivoi ukazuju na povećan rizik za srčane bolesti, uzrokovani pušenjem, gojaznošću ili dijabetesom; smanjuju zaštitu arterija. Povišeni nivoi su korisni. Važan za kardiovaskularnu procenu.",
                MAX_CHARS_PER_LINE
            )
        ),
        "žena": (
            50, 60,
            format_description(
                "Smanjeno: rizik od srčanih bolesti. HDL prenosi holesterol u jetru, smanjujući rizik od plaka u arterijama. Normalne vrednosti za žene: 50–60 mg/dL, više zbog estrogena. Smanjeni nivoi signaliziraju rizik od srčanih bolesti, uzrokovani lošom ishranom, sedentarnim načinom života ili dijabetesom; smanjuju zaštitu srca. Povišeni nivoi su zaštitni. Ključan za dijagnostiku kardiovaskularnog zdravlja.",
                MAX_CHARS_PER_LINE
            )
        )
    },

    "VLDL mg/dL": (
        2, 30,
        format_description(
            "Povišeno: rizik od kardiovaskularnih bolesti. VLDL (lipoprotein veoma niske gustine) prenosi trigliceride iz jetre do tkiva, doprinoseći aterosklerozi. Normalne vrednosti: 2–30 mg/dL. Povišeni nivoi ukazuju na hiperlipidemiju, dijabetes ili lošu ishranu, povećavajući rizik za srčane bolesti i moždani udar. Smanjeni nivoi nemaju značaj osim kod neuhranjenosti. Korisno za procenu lipidnog profila i kardiovaskularnog rizika.",
            MAX_CHARS_PER_LINE
        )
    ),

    # 4. ELEKTROLITI I MINERALI
    "Natrijum (Na) mmol/L": (
        135, 145,
        format_description(
            "Povišeno: dehidracija; smanjeno: hiponatremija. Natrijum je elektrolit koji reguliše ravnotežu tečnosti, nervne impulse i funkciju mišića, unosi se hranom i izlučuje bubrezima. Normalne vrednosti: 135–145 mmol/L. Povišeni nivoi (hipernatremija) ukazuju na dehidraciju, dijabetes insipidus ili prekomeran unos soli, izazivajući žeđ i konfuziju. Smanjeni nivoi (hiponatremija) signaliziraju gubitak soli (povraćanje), bolesti bubrega ili SIADH, izazivajući slabost i grčeve. Ključan za homeostazu i dijagnostiku poremećaja elektrolita.",
            MAX_CHARS_PER_LINE
        )
    ),

    "Kalijum (K) mmol/L": (
        3.5, 5.1,
        format_description(
            "Povišeno: hiperkalemija; smanjeno: hipokalemija. Kalijum je elektrolit ključan za mišiće, nerve i srce, reguliše se bubrezima i unosi hranom. Normalne vrednosti: 3,5–5,1 mmol/L. Povišeni nivoi (hiperkalemija) ukazuju na zatajenje bubrega, lekove (ACE inhibitori) ili hemolizu, izazivajući aritmije. Smanjeni nivoi (hipokalemija) signaliziraju gubitak (proliv, diuretici) ili nedovoljan unos, izazivajući grčeve i slabost. Ključan za srčanu i neuromuskularnu funkciju.",
            MAX_CHARS_PER_LINE
        )
    ),

    "Hlorid (Cl) mmol/L": (
        98, 107,
        format_description(
            "Povišeno: dehidracija; smanjeno: hipohloremija. Hlorid je elektrolit koji pomaže u održavanju ravnoteže tečnosti i kiselinsko-baznog statusa, unosi se solju i izlučuje bubrezima. Normalne vrednosti: 98–107 mmol/L. Povišeni nivoi ukazuju na dehidraciju, bolesti bubrega ili acidozu, dok smanjeni (hipohloremija) signaliziraju gubitak (povraćanje) ili alkolozu, izazivajući neravnotežu. Korisno za dijagnostiku poremećaja elektrolita i kiselinsko-bazne ravnoteže.",
            MAX_CHARS_PER_LINE
        )
    ),

    "Kalcijum (Ca) mg/dL": (
        8.5, 10.5,
        format_description(
            "Povišeno: hiperkalcemija; smanjeno: hipokalcemija. Kalcijum je mineral ključan za kosti, mišiće i nerve, reguliše ga paratiroidni hormon i vitamin D. Normalne vrednosti: 8,5–10,5 mg/dL. Povišeni nivoi (hiperkalcemija) ukazuju na hiperparatireoidizam, tumore ili prekomeran unos vitamina D, izazivajući kamenje i slabost. Smanjeni nivoi (hipokalcemija) signaliziraju nedostatak vitamina D, hipoparatireoidizam ili bolesti bubrega, izazivajući grčeve i peckanje. Važan za dijagnostiku zdravlja kostiju i hormonalnog stanja.",
            MAX_CHARS_PER_LINE
        )
    ),

    "Magnezijum (Mg) mg/dL": (
        1.7, 2.2,
        format_description(
            "Povišeno: hipermagnezemija; smanjeno: hipomagnezemija. Magnezijum podržava mišiće, nerve i enzime, unosi se hranom i izlučuje bubrezima. Normalne vrednosti: 1,7–2,2 mg/dL. Povišeni nivoi (hipermagnezemija) ukazuju na zatajenje bubrega ili prekomeran unos, izazivajući slabost i usporen puls. Smanjeni nivoi (hipomagnezemija) signaliziraju nedostatak, alkoholizam ili gubitak (proliv), izazivajući grčeve i aritmije. Ključan za neuromuskularnu dijagnostiku.",
            MAX_CHARS_PER_LINE
        )
    ),

    "Fosfor (P) mg/dL": (
        2.5, 4.5,
        format_description(
            "Povišeno: hiperfosfatemija; smanjeno: hipofosfatemija. Fosfor je mineral vitalan za kosti i ćelijsku energiju, reguliše ga bubrezi i vitamin D. Normalne vrednosti: 2,5–4,5 mg/dL. Povišeni nivoi (hiperfosfatemija) ukazuju na zatajenje bubrega ili prekomeran unos, izazivajući kalcifikacije. Smanjeni nivoi (hipofosfatemija) signaliziraju nedostatak, alkoholizam ili diuretici, izazivajući slabost. Važan za dijagnostiku metabolizma kostiju.",
            MAX_CHARS_PER_LINE
        )
    ),

    "Gvožđe µg/dL": (
        50, 175,
        format_description(
            "Smanjeno: anemija; povišeno: hemohromatoza. Gvožđe je deo hemoglobina, apsorbuje se u crevima i skladišti kao feritin, ključno za transport kiseonika. Normalne vrednosti: 50–175 µg/dL. Smanjeni nivoi ukazuju na anemiju (nedostatak unosa, gubitak krvi), izazivajući umor i bledilo. Povišeni nivoi signaliziraju hemohromatozu, transfuzije ili upalu, izazivajući oštećenje organa. Ključno za dijagnostiku anemije i praćenje metabolizma gvožđa.",
            MAX_CHARS_PER_LINE
        )
    ),

    "TIBC µg/dL": (
        250, 450,
        format_description(
            "Povišeno: nedostatak gvožđa; smanjeno: hemohromatoza. TIBC (ukupni kapacitet vezivanja gvožđa) meri sposobnost transferina da veže gvožđe u krvi. Normalne vrednosti: 250–450 µg/dL. Povišeni nivoi ukazuju na nedostatak gvožđa (anemija), dok smanjeni signaliziraju hemohromatozu, hronične bolesti ili preopterećenje gvožđem, izazivajući promene u eritropoezi. Važan za procenu statusa gvožđa i dijagnostiku anemije.",
            MAX_CHARS_PER_LINE
        )
    ),

    "Feritin ng/mL": {
        "muškarac": (
            20, 250,
            format_description(
                "Smanjeno: nedostatak gvožđa; povišeno: upala, hemohromatoza. Feritin je protein koji skladišti gvožđe u jetri, ukazujući na njegove rezerve. Normalne vrednosti za muškarce: 20–250 ng/mL. Smanjeni nivoi ukazuju na nedostatak gvožđa (anemija), izazivajući umor i slabost. Povišeni nivoi signaliziraju upalu, hemohromatozu ili hronične bolesti, izazivajući oštećenje tkiva. Ključan za dijagnostiku anemije i praćenje nivoa gvožđa.",
                MAX_CHARS_PER_LINE
            )
        ),
        "žena": (
            15, 150,
            format_description(
                "Smanjeno: nedostatak gvožđa; povišeno: upala, hemohromatoza. Feritin skladišti gvožđe, ukazujući na rezerve tela, niži kod žena zbog menstruacije. Normalne vrednosti za žene: 15–150 ng/mL. Smanjeni nivoi ukazuju na nedostatak gvožđa (anemija), izazivajući bledilo i umor. Povišeni nivoi signaliziraju upalu, hemohromatozu ili transfuzije, izazivajući oštećenje organa. Važan za procenu statusa gvožđa i dijagnostiku anemije.",
                MAX_CHARS_PER_LINE
            )
        )
    },

    "Cink µg/dL": (
        70, 120,
        format_description(
            "Smanjeno: nedostatak, imunodeficijencija. Cink je mineral vitalan za imunitet, enzime i zarastanje, unosi se hranom i reguliše bubrezima. Normalne vrednosti: 70–120 µg/dL. Smanjeni nivoi ukazuju na nedostatak (loša ishrana, malapsorpcija), imunodeficijenciju ili hronične bolesti, izazivajući oslabljen imunitet i gubitak kose. Povišeni nivoi su retki i nemaju značaj osim kod suplementacije. Korisno za dijagnostiku imunih stanja.",
            MAX_CHARS_PER_LINE
        )
    ),

    "Bakar µg/dL": (
        70, 140,
        format_description(
            "Povišeno: Vilsonova bolest; smanjeno: nedostatak. Bakar je mineral ključan za enzime i sintezu hemoglobina, apsorbuje se u crevima i reguliše jetrom. Normalne vrednosti: 70–140 µg/dL. Povišeni nivoi ukazuju na Vilsonovu bolest (akumulacija u jetri), upalu ili trudnoću, izazivajući neurološke simptome. Smanjeni nivoi signaliziraju nedostatak (Menkesova bolest) ili neuhranjenost, izazivajući anemiju. Ključan za dijagnostiku metabolizma bakra.",
            MAX_CHARS_PER_LINE
        )
    ),

    "Selen µg/L": (
        70, 150,
        format_description(
            "Smanjeno: nedostatak, problemi sa štitnom žlezdom. Selen je antioksidans vitalan za štitnu žlezdu i imunitet, unosi se hranom. Normalne vrednosti: 70–150 µg/L. Smanjeni nivoi ukazuju na nedostatak (loša ishrana), probleme sa štitnom žlezdom ili hronične bolesti, izazivajući slabost i oslabljen imunitet. Povišeni nivoi su retki i nemaju značaj osim kod toksičnosti. Važan za dijagnostiku antioksidativne zaštite.",
            MAX_CHARS_PER_LINE
        )
    ),

    "Joni kalcijuma (Ca++) mmol/L": (
        1.12, 1.32,
        format_description(
            "Povišeno: hiperkalcemija; smanjeno: hipokalcemija. Joni kalcijuma su aktivni deo ukupnog kalcijuma u krvi, ključni za mišiće, nerve i koagulaciju. Normalne vrednosti: 1,12–1,32 mmol/L. Povišeni nivoi ukazuju na hiperparatireoidizam ili maligne bolesti, izazivajući slabost i konfuziju. Smanjeni nivoi signaliziraju hipoparatireoidizam ili nedostatak vitamina D, izazivajući tetaniju i grčeve. Ključan za preciznu dijagnostiku ravnoteže kalcijuma.",
            MAX_CHARS_PER_LINE
        )
    ),

    # 5. VITAMINI
    "Vitamin B12 pg/mL": (
        200, 900,
        format_description(
            "Smanjeno: problemi sa nervima. Vitamin B12 (kobalamin) je vitalan za eritropoezu i nerve, apsorbuje se u crevima uz pomoć intrinzičnog faktora iz želuca. Normalne vrednosti: 200–900 pg/mL. Smanjeni nivoi ukazuju na nedostatak (veganska ishrana, malapsorpcija), anemiju ili neuropatiju, izazivajući peckanje i umor. Povišeni nivoi nisu značajni osim kod suplementacije. Ključan za dijagnostiku neuroloških i hematoloških poremećaja.",
            MAX_CHARS_PER_LINE
        )
    ),

    "Folna kiselina ng/mL": (
        2.5, 20,
        format_description(
            "Smanjeno: anemija, problemi u trudnoći. Folna kiselina (vitamin B9) podržava sintezu DNK i eritropoezu, unosi se hranom i apsorbuje u crevima. Normalne vrednosti: 2,5–20 ng/mL. Smanjeni nivoi ukazuju na anemiju (megaloblastna), nedostatak u ishrani ili probleme u trudnoći (defekti neuralne cevi), izazivajući umor. Povišeni nivoi nemaju značaj. Važan za dijagnostiku anemije i zdravlja fetusa.",
            MAX_CHARS_PER_LINE
        )
    ),

    "Vitamin D ng/mL": (
        30, 50,
        format_description(
            "Smanjeno: nedostatak, bolesti kostiju. Vitamin D reguliše kalcijum i fosfor, sintetiše se u koži pod UV zracima i aktivira u jetri/bubrezima. Normalne vrednosti: 30–50 ng/mL. Smanjeni nivoi ukazuju na nedostatak (nedostatak sunčeve svetlosti, ishrana), osteoporozu ili rahitis, izazivajući bol u kostima. Povišeni nivoi ukazuju na toksičnost (suplementi), izazivajući hiperkalcemiju. Ključan za dijagnostiku zdravlja kostiju.",
            MAX_CHARS_PER_LINE
        )
    ),

    "Vitamin A µg/dL": (
        20, 60,
        format_description(
            "Povišeno: toksičnost; smanjeno: nedostatak. Vitamin A (retinol) podržava vid, imunitet i kožu, unosi se hranom i skladišti u jetri. Normalne vrednosti: 20–60 µg/dL. Povišeni nivoi ukazuju na toksičnost (prekomeran unos), izazivajući glavobolju i oštećenje jetre. Smanjeni nivoi signaliziraju nedostatak (loša ishrana), izazivajući noćno slepilo i infekcije. Važan za dijagnostiku zdravlja očiju i imuniteta.",
            MAX_CHARS_PER_LINE
        )
    ),

    "Vitamin E mg/L": (
        5, 20,
        format_description(
            "Smanjeno: nedostatak, neurološki problemi. Vitamin E je antioksidans koji štiti ćelije, unosi se hranom (ulja, orašasti plodovi). Normalne vrednosti: 5–20 mg/L. Smanjeni nivoi ukazuju na nedostatak (malapsorpcija), neurološke probleme ili anemiju, izazivajući slabost i neuropatiju. Povišeni nivoi nemaju značaj osim kod suplementacije. Ključan za dijagnostiku antioksidativne zaštite.",
            MAX_CHARS_PER_LINE
        )
    ),

    "Vitamin B1 (tiamin) µg/dL": (
        2.5, 7.5,
        format_description(
            "Smanjeno: beriberi, nedostatak. Vitamin B1 (tiamin) podržava metabolizam ugljenih hidrata i nerve, unosi se hranom (žitarice). Normalne vrednosti: 2,5–7,5 µg/dL. Smanjeni nivoi signaliziraju nedostatak (alkoholizam, loša ishrana), beriberi ili neuropatiju, izazivajući slabost i konfuziju. Povišeni nivoi nemaju značaj. Važan za dijagnostiku energetskog metabolizma.",
            MAX_CHARS_PER_LINE
        )
    ),

    "Vitamin B6 (piridoksin) nmol/L": (
        20, 125,
        format_description(
            "Smanjeno: anemija, neuropatija. Vitamin B6 (piridoksin) podržava sintezu hemoglobina i nerve, unosi se hranom (meso, banane). Normalne vrednosti: 20–125 nmol/L. Smanjeni nivoi ukazuju na nedostatak, anemiju ili neuropatiju, izazivajući umor i peckanje. Povišeni nivoi nemaju značaj osim kod suplementacije. Ključan za dijagnostiku hematoloških i neuroloških stanja.",
            MAX_CHARS_PER_LINE
        )
    ),

    # 6. HORMONI
    "TSH mIU/ml": (
        0.27, 4.2,
        format_description(
            "Povišeno: hipotireoza; smanjeno: hipertireoza. TSH (hormon koji stimuliše štitnu žlezdu) iz hipofize reguliše štitnu žlezdu, proizvodeći T3 i T4. Normalne vrednosti: 0,27–4,2 mIU/mL. Povišeni nivoi ukazuju na hipotireozu (smanjena funkcija štitne žlezde), izazivajući umor i gojaznost. Smanjeni nivoi signaliziraju hipertireozu (povećana funkcija), izazivajući gubitak težine i tahikardiju. Ključan za dijagnostiku funkcije štitne žlezde i praćenje terapije.",
            MAX_CHARS_PER_LINE
        )
    ),

    "FT4 (slobodni T4) ng/dL": (
        0.8, 1.8,
        format_description(
            "Povišeno: hipertireoza; smanjeno: hipotireoza. FT4 je slobodni oblik T4, aktivni hormon štitne žlezde koji reguliše metabolizam. Normalne vrednosti: 0,8–1,8 ng/dL. Povišeni nivoi ukazuju na hipertireozu (Grejvsova bolest), izazivajući nervozu i znojenje. Smanjeni nivoi signaliziraju hipotireozu (Hašimoto), izazivajući umor i suvu kožu. Važan za preciznu dijagnostiku funkcije štitne žlezde.",
            MAX_CHARS_PER_LINE
        )
    ),

    "FT3 (slobodni T3) pg/mL": (
        2.3, 4.2,
        format_description(
            "Povišeno: hipertireoza; smanjeno: hipotireoza. FT3 je slobodni oblik T3, najaktivniji hormon štitne žlezde za metabolizam. Normalne vrednosti: 2,3–4,2 pg/mL. Povišeni nivoi ukazuju na hipertireozu, izazivajući tahikardiju i gubitak težine. Smanjeni nivoi signaliziraju hipotireozu, izazivajući letargiju i osetljivost na hladnoću. Ključan za dijagnostiku aktivnosti štitne žlezde.",
            MAX_CHARS_PER_LINE
        )
    ),

    "T4 µg/dL": (
        5.0, 12.0,
        format_description(
            "Povišeno: hipertireoza; smanjeno: hipotireoza. T4 (tiroksin) je glavni hormon štitne žlezde, pretvara se u T3 za regulaciju metabolizma. Normalne vrednosti: 5,0–12,0 µg/dL. Povišeni nivoi ukazuju na hipertireozu (prekomerna produkcija), izazivajući nervozu. Smanjeni nivoi signaliziraju hipotireozu (smanjena produkcija), izazivajući umor. Važan za procenu funkcije štitne žlezde.",
            MAX_CHARS_PER_LINE
        )
    ),

    "T3 ng/dL": (
        80, 200,
        format_description(
            "Povišeno: hipertireoza; smanjeno: hipotireoza. T3 (trijodtironin) je aktivni hormon štitne žlezde koji nastaje iz T4 i reguliše metabolizam. Normalne vrednosti: 80–200 ng/dL. Povišeni nivoi ukazuju na hipertireozu, izazivajući znojenje i tahikardiju. Smanjeni nivoi ukazuju na hipotireozu, izazivajući slabost i gojaznost. Koristan za dijagnostiku aktivnosti štitne žlezde.",
            MAX_CHARS_PER_LINE
        )
    ),

    "Anti-TPO U/mL": (
        0, 34,
        format_description(
            "Povišeno: autoimuna bolest štitne žlezde. Anti-TPO su antitela protiv tiroidne peroksidaze, enzima u štitnoj žlezdi. Normalne vrednosti: 0–34 U/mL. Povišeni nivoi ukazuju na autoimune bolesti (Hašimoto tireoiditis, Grejvsova bolest), izazivajući disfunkciju štitne žlezde. Smanjeni nivoi nemaju značaj. Ključan za dijagnostiku autoimunih stanja štitne žlezde.",
            MAX_CHARS_PER_LINE
        )
    ),

    "Kortizol µg/dL": (
        6, 23,
        format_description(
            "Povišeno: Kušingov sindrom; smanjeno: Adisonova bolest. Kortizol je hormon nadbubrega koji reguliše stres, metabolizam i imunitet, oslobađa se pod kontrolom ACTH. Normalne vrednosti: 6–23 µg/dL. Povišeni nivoi ukazuju na Kušingov sindrom (tumori, lekovi), izazivajući gojaznost i hipertenziju. Smanjeni nivoi signaliziraju Adisonovu bolest (insuficijencija), izazivajući slabost i hipotenziju. Ključan za dijagnostiku poremećaja nadbubrega.",
            MAX_CHARS_PER_LINE
        )
    ),

    "ACTH pg/mL": (
        7.2, 63.3,
        format_description(
            "Povišeno: Adisonova bolest; smanjeno: Kušingov sindrom. ACTH (adrenokortikotropni hormon) iz hipofize stimuliše nadbubrege na lučenje kortizola. Normalne vrednosti: 7,2–63,3 pg/mL. Povišeni nivoi ukazuju na Adisonovu bolest (smanjena funkcija nadbubrega), izazivajući hiperpigmentaciju. Smanjeni nivoi signaliziraju Kušingov sindrom (višak kortizola), dovodeći do gojaznosti. Važan za dijagnostiku funkcije nadbubrega.",
            MAX_CHARS_PER_LINE
        )
    ),

    "Insulin mIU/L": (
        2.6, 24.9,
        format_description(
            "Povišeno: insulinska rezistencija. Insulin je hormon iz pankreasa koji reguliše glukozu, omogućavajući njen ulazak u ćelije. Normalne vrednosti: 2,6–24,9 mIU/L. Povišeni nivoi ukazuju na insulinsku rezistenciju (dijabetes tipa 2, gojaznost), izazivajući hiperglikemiju. Smanjeni nivoi signaliziraju dijabetes tipa 1 ili gladovanje. Ključan za dijagnostiku metaboličkih poremećaja i praćenje dijabetesa.",
            MAX_CHARS_PER_LINE
        )
    ),

    "C-peptid ng/mL": (
        0.8, 3.8,
        format_description(
            "Smanjeno: dijabetes tipa 1; povišeno: insulinska rezistencija. C-peptid je nusproizvod proizvodnje insulina u pankreasu, ukazuje na njegovu aktivnost. Normalne vrednosti: 0,8–3,8 ng/mL. Smanjeni nivoi ukazuju na dijabetes tipa 1 (smanjena proizvodnja), izazivajući hiperglikemiju. Povišeni nivoi signaliziraju insulinsku rezistenciju ili insulinome, dovodeći do metaboličkih promena. Ključan za dijagnostiku tipa dijabetesa.",
            MAX_CHARS_PER_LINE
        )
    ),

    "Testosteron ng/dL": {
        "muškarac": (
            300, 1000,
            format_description(
                "Povišeno: hipergonadizam; smanjeno: hipogonadizam. Testosteron je polni hormon iz testisa, reguliše mišiće, kosti i libido pod kontrolom LH. Normalne vrednosti za muškarce: 300–1000 ng/dL. Povišeni nivoi ukazuju na hipergonadizam (tumori), izazivajući agresiju. Smanjeni nivoi signaliziraju hipogonadizam (starenje, bolesti), izazivajući slabost i neplodnost. Ključan za dijagnostiku reproduktivnog zdravlja.",
                MAX_CHARS_PER_LINE
            )
        ),
        "žena": (
            15, 70,
            format_description(
                "Povišeno: policistični jajnici; smanjeno: hipogonadizam. Testosteron kod žena proizvode jajnici i nadbubrežne žlezde, podržava libido i kosti. Normalne vrednosti: 15–70 ng/dL. Povišeni nivoi ukazuju na policistične jajnike (PCOS), izazivajući akne i hirzutizam. Smanjeni nivoi signaliziraju hipogonadizam, izazivajući umor. Važan za dijagnostiku hormonalnih poremećaja.",
                MAX_CHARS_PER_LINE
            )
        )
    },

    "Estrogen pg/mL": {
        "muškarac": (
            10, 50,
            format_description(
                "Povišeno: hiperestrogenizam. Estrogen kod muškaraca nastaje konverzijom testosterona, podržava hormonalnu ravnotežu. Normalne vrednosti: 10–50 pg/mL. Povišeni nivoi ukazuju na hiperestrogenizam (tumori, gojaznost), izazivajući ginekomastiju. Smanjeni nivoi nemaju značaj. Korisno za dijagnostiku hormonalnih neravnoteža.",
                MAX_CHARS_PER_LINE
            )
        ),
        "žena": (
            15, 350,
            format_description(
                "Povišeno: hiperestrogenizam; varira po ciklusu. Estradiol (estrogen) iz jajnika reguliše ciklus, kosti i kožu, varira tokom menstrualnog ciklusa. Normalne vrednosti: 15–350 pg/mL. Povišeni nivoi ukazuju na hiperestrogenizam (tumori), izazivajući osetljivost dojki. Smanjeni nivoi signaliziraju menopauzu ili disfunkciju, izazivajući osteoporozu. Ključan za reproduktivnu dijagnostiku.",
                MAX_CHARS_PER_LINE
            )
        )
    },

    "Progesteron ng/mL": (
        0.1, 25,
        format_description(
            "Povišeno: trudnoća, lutealna faza. Progesteron je hormon koji proizvodi žuto telo jajnika i placenta tokom trudnoće, ključan za održavanje trudnoće i regulaciju menstrualnog ciklusa. Normalne vrednosti: 0,1–25 ng/mL, variraju u zavisnosti od faze ciklusa ili trudnoće. Povišeni nivoi ukazuju na trudnoću, lutealnu fazu nakon ovulacije ili retko hormonalne tumore, izazivajući nadimanje i osetljivost dojki. Smanjeni nivoi mogu signalizirati poremećaje ovulacije ili insuficijenciju žutog tela, potencijalno dovodeći do neplodnosti ili pobačaja. Ključan za dijagnostiku reproduktivnog zdravlja i praćenje trudnoće.",
            MAX_CHARS_PER_LINE
        )
    ),

    "LH mIU/ml": {
        "muškarac": (
            1.8, 8.6,
            format_description(
                "Povišeno: hipogonadizam; smanjeno: disfunkcija hipotalamusa. LH (luteinizirajući hormon) iz hipofize stimuliše testise na proizvodnju testosterona kod muškaraca. Normalne vrednosti za muškarce: 1,8–8,6 mIU/mL. Povišeni nivoi ukazuju na primarni hipogonadizam (smanjena funkcija testisa), izazivajući neplodnost i smanjen libido. Smanjeni nivoi signaliziraju disfunkciju hipotalamusa ili hipofize (npr. tumori), dovodeći do hormonalne neravnoteže. Ključan za dijagnostiku reproduktivnih poremećaja i praćenje hormonalne regulacije.",
                MAX_CHARS_PER_LINE
            )
        ),
        "žena": (
            2.4, 12.6,
            format_description(
                "Povišeno: menopauza; smanjeno: disfunkcija hipotalamusa. LH iz hipofize pokreće ovulaciju i proizvodnju progesterona kod žena, varira tokom ciklusa. Normalne vrednosti za žene: 2,4–12,6 mIU/mL. Povišeni nivoi ukazuju na menopauzu, policistične jajnike ili primarni otkaz jajnika, izazivajući nepravilne cikluse. Smanjeni nivoi signaliziraju disfunkciju hipotalamusa ili hipofize (stres, tumori), dovodeći do anovulacije. Važan za dijagnostiku plodnosti i hormonalnih poremećaja.",
                MAX_CHARS_PER_LINE
            )
        ),
    },

    "FSH mIU/ml": {
        "muškarac": (
            1.5, 12.4,
            format_description(
                "Povišeno: hipogonadizam; smanjeno: disfunkcija hipotalamusa. FSH (folikulostimulišući hormon) iz hipofize podržava spermatogenezu kod muškaraca. Normalne vrednosti za muškarce: 1,5–12,4 mIU/mL. Povišeni nivoi ukazuju na primarni hipogonadizam (oštećenje testisa), izazivajući neplodnost. Smanjeni nivoi signaliziraju disfunkciju hipotalamusa ili hipofize (tumori, stres), smanjujući proizvodnju sperme. Ključan za dijagnostiku muške plodnosti i hormonalne regulacije.",
                MAX_CHARS_PER_LINE
            )
        ),
        "žena": (
            3.5, 12.5,
            format_description(
                "Povišeno: menopauza; smanjeno: disfunkcija hipotalamusa. FSH iz hipofize stimuliše sazrevanje folikula u jajnicima kod žena, varira tokom ciklusa. Normalne vrednosti za žene: 3,5–12,5 mIU/mL. Povišeni nivoi ukazuju na menopauzu ili primarni otkaz jajnika, izazivajući neplodnost i valunge. Smanjeni nivoi signaliziraju disfunkciju hipotalamusa ili hipofize, dovodeći do poremećaja ovulacije. Važan za dijagnostiku reproduktivnog zdravlja i plodnosti.",
                MAX_CHARS_PER_LINE
            )
        ),
    },

    "Prolaktin ng/mL": {
        "muškarac": (
            2.5, 17,
            format_description(
                "Povišeno: prolaktinom, stres. Prolaktin iz hipofize reguliše laktaciju i igra ulogu u reprodukciji, povećava se pod stresom. Normalne vrednosti za muškarce: 2,5–17 ng/mL. Povišeni nivoi ukazuju na prolaktinom (tumor hipofize), stres ili lekove (antipsihotici), izazivajući smanjen libido i ginekomastiju. Smanjeni nivoi nemaju dijagnostički značaj. Ključan za dijagnostiku hormonalnih poremećaja i tumora hipofize.",
                MAX_CHARS_PER_LINE
            )
        ),
        "žena": (
            2.8, 29,
            format_description(
                "Povišeno: prolaktinom, trudnoća. Prolaktin iz hipofize pokreće laktaciju i utiče na menstrualni ciklus, povećava se tokom trudnoće. Normalne vrednosti za žene: 2,8–29 ng/mL. Povišeni nivoi ukazuju na prolaktinom, trudnoću, stres ili lekove, izazivajući galaktoreju i nepravilne cikluse. Smanjeni nivoi nemaju značaj osim kod insuficijencije hipofize. Važan za dijagnostiku reproduktivnih i hormonalnih stanja.",
                MAX_CHARS_PER_LINE
            )
        ),
    },

    "DHEA-S µg/dL": {
        "muškarac": (
            120, 520,
            format_description(
                "Smanjeno: insuficijencija nadbubrega. DHEA-S (dehidroepiandrosteron sulfat) je hormon nadbubrega, prekursor polnih hormona, regulisan ACTH. Normalne vrednosti za muškarce: 120–520 µg/dL. Smanjeni nivoi ukazuju na insuficijenciju nadbubrega (Adisonova bolest), izazivajući umor i slabost. Povišeni nivoi mogu signalizirati tumore nadbubrega, retko značajni. Ključan za dijagnostiku funkcije nadbubrega i hormonalne ravnoteže.",
                MAX_CHARS_PER_LINE
            )
        ),
        "žena": (
            75, 410,
            format_description(
                "Povišeno: bolesti nadbubrega. DHEA-S iz nadbubrežne žlezde je prekursor polnih hormona kod žena. Normalne vrednosti za žene: 75–410 µg/dL. Povišeni nivoi ukazuju na bolesti nadbubrega (tumori, hiperplazija), izazivajući hirzutizam i akne. Smanjeni nivoi signaliziraju insuficijenciju nadbubrega, izazivajući slabost. Važan za dijagnostiku poremećaja nadbubrega i hormonalnih neravnoteža.",
                MAX_CHARS_PER_LINE
            )
        )
    },

    "IGF-1 ng/mL": (
        115, 350,
        format_description(
            "Povišeno: akromegalija; smanjeno: hipopituitarizam. IGF-1 (insulinu sličan faktor rasta) proizvodi jetra pod stimulacijom hormona rasta, podržava rast tkiva. Normalne vrednosti: 115–350 ng/mL. Povišeni nivoi ukazuju na akromegaliju (višak hormona rasta), izazivajući uvećanje kostiju. Smanjeni nivoi signaliziraju hipopituitarizam ili nedostatak hormona rasta, izazivajući usporen rast. Ključan za dijagnostiku poremećaja rasta i funkcije hipofize.",
            MAX_CHARS_PER_LINE
        )
    ),

    "PTH pg/mL": (
        15, 65,
        format_description(
            "Povišeno: hiperparatireoza; smanjeno: hipoparatireoza. PTH iz paratiroidnih žlezda reguliše nivo kalcijuma u krvi preko kostiju, bubrega i creva. Normalne vrednosti: 15–65 pg/mL. Povišeni nivoi ukazuju na hiperparatireozu (primarnu ili sekundarnu), izazivajući hiperkalcemiju i bubrežne kamenove. Smanjeni nivoi signaliziraju hipoparatireozu, izazivajući hipokalcemiju i grčeve. Ključan za dijagnostiku poremećaja kalcijuma i zdravlja paratiroidnih žlezda.",
            MAX_CHARS_PER_LINE
        )
    ),

    "Hormon rasta (GH) ng/mL": (
        0, 5,
        format_description(
            "Povišeno: akromegalija; smanjeno: insuficijencija hipofize. Hormon rasta iz hipofize stimuliše rast i metabolizam preko IGF-1, varira tokom dana. Normalne vrednosti: 0–5 ng/mL. Povišeni nivoi ukazuju na akromegaliju ili gigantizam (tumori hipofize), izazivajući uvećanje ekstremiteta. Smanjeni nivoi signaliziraju insuficijenciju hipofize, izazivajući usporen rast kod dece. Važan za dijagnostiku rasta i funkcija hipofize.",
            MAX_CHARS_PER_LINE
        )
    ),

    # 7. TUMORSKI MARKERI
    "PSA (Prostata-specifični antigen) ng/mL": (
        0, 4,
        format_description(
            "Povišeno: rak prostate, prostatitis. PSA je protein koji proizvodi prostata, povećava se pri oštećenju ili bolesti. Normalne vrednosti: 0–4 ng/mL. Povišeni nivoi ukazuju na rak prostate, prostatitis ili benignu hiperplaziju, izazivajući poteškoće pri mokrenju. Smanjeni nivoi nemaju značaj. Ključan za dijagnostiku i praćenje zdravlja prostate.",
            MAX_CHARS_PER_LINE
        )
    ),

    "CEA (Karcinoembrionski antigen) ng/mL": (
        0, 5,
        format_description(
            "Povišeno: rak debelog creva, rak pluća. CEA je tumorski marker koji se povećava kod malignih bolesti, proizvodi se u tkivima. Normalne vrednosti: 0–5 ng/mL. Povišeni nivoi ukazuju na rak debelog creva, pluća ili jetre, izazivajući nespecifične simptome; mogu biti povišeni i kod upale. Smanjeni nivoi nemaju značaj. Važan za praćenje tumora i terapije.",
            MAX_CHARS_PER_LINE
        )
    ),

    "AFP (Alfa-fetoprotein) ng/mL": (
        0, 10,
        format_description(
            "Povišeno: rak jetre, tumori zametnih ćelija. AFP je protein koji proizvode jetra i zametne ćelije, raste kod tumora. Normalne vrednosti: 0–10 ng/mL. Povišeni nivoi ukazuju na rak jetre, tumore testisa ili jajnika, izazivajući bol u stomaku; takođe povišeni u trudnoći. Smanjeni nivoi nemaju značaj. Ključan za dijagnostiku hepatocelularnog karcinoma i tumora zametnih ćelija.",
            MAX_CHARS_PER_LINE
        )
    ),

    "CA 19-9 U/mL": (
        0, 37,
        format_description(
            "Povišeno: rak pankreasa, rak žučnih kanala. CA 19-9 je marker koji raste kod tumora gastrointestinalnog trakta. Normalne vrednosti: 0–37 U/mL. Povišeni nivoi ukazuju na rak pankreasa, žučnih kanala ili stomaka, izazivajući žuticu i bol; mogu biti povišeni i kod benignih stanja (pankreatitis). Smanjeni nivoi nemaju značaj. Važan za dijagnostiku i praćenje tumora pankreasa.",
            MAX_CHARS_PER_LINE
        )
    ),

    "CA 125 U/mL": (
        0, 35,
        format_description(
            "Povišeno: rak jajnika, endometrioza. CA 125 je marker koji proizvode ćelije jajnika i peritoneuma, raste kod tumora. Normalne vrednosti: 0–35 U/mL. Povišeni nivoi ukazuju na rak jajnika, endometrialni rak ili peritonealni rak, izazivajući nadimanje; mogu biti povišeni i kod endometrioze ili upale. Smanjeni nivoi nemaju značaj. Ključan za dijagnostiku ginekoloških tumora.",
            MAX_CHARS_PER_LINE
        )
    ),

    "CA 15-3 U/mL": (
        0, 30,
        format_description(
            "Povišeno: rak dojke. CA 15-3 je marker koji raste kod tumora dojke, proizvodi se u epitelnim ćelijama. Normalne vrednosti: 0–30 U/mL. Povišeni nivoi ukazuju na rak dojke, posebno metastatski, izazivajući bol u kostima; nivoi mogu biti blago povišeni i kod benignih stanja. Smanjeni nivoi nemaju značaj. Važan za praćenje napredovanja i terapije raka dojke.",
            MAX_CHARS_PER_LINE
        )
    ),

    "Beta-hCG mIU/mL": (
        0, 5,
        format_description(
            "Prisustvo: trudnoća, tumori zametnih ćelija. Beta-hCG je hormon koji proizvodi placenta tokom trudnoće ili tumori zametnih ćelija. Normalne vrednosti: 0–5 mIU/mL. Povišeni nivoi ukazuju na trudnoću, tumore zametnih ćelija ili trofoblastičke bolesti, izazivajući nespecifične simptome. Smanjeni nivoi nemaju značaj osim nakon porođaja. Ključan za dijagnostiku trudnoće i tumora zametnih ćelija.",
            MAX_CHARS_PER_LINE
        )
    ),

    # 8. KOAGULACIJA
    "PT (Protrombinsko vreme) sekunde": (
        11, 13.5,
        format_description(
            "Povišeno: problemi sa zgrušavanjem. PT meri vreme zgrušavanja krvi putem spoljašnjeg puta, zavisi od faktora koagulacije koje sintetiše jetra. Normalne vrednosti: 11–13,5 sekundi. Produženo vreme ukazuje na probleme sa zgrušavanjem (bolesti jetre, nedostatak vitamina K, antikoagulansi), izazivajući krvarenje. Smanjeno vreme nema značaj osim kod hiperkoagulabilnosti. Ključan za dijagnostiku poremećaja koagulacije.",
            MAX_CHARS_PER_LINE
        )
    ),

    "INR": (
        0.8, 1.2,
        format_description(
            "Povišeno: problemi sa zgrušavanjem, terapija antikoagulansima. INR standardizuje PT za praćenje koagulacije, posebno tokom terapije antikoagulansima. Normalne vrednosti: 0,8–1,2. Povišeno ukazuje na probleme sa zgrušavanjem (varfarin, bolesti jetre), izazivajući sklonost ka krvarenju. Smanjeno nema značaj osim kod trombofilije. Važan za praćenje terapije i dijagnostiku koagulacije.",
            MAX_CHARS_PER_LINE
        )
    ),

    "APTT sekunde": (
        25, 35,
        format_description(
            "Povišeno: problemi sa zgrušavanjem, hemofilija. APTT meri vreme zgrušavanja putem unutrašnjeg puta, zavisi od faktora koagulacije. Normalne vrednosti: 25–35 sekundi. Produženo vreme ukazuje na hemofiliju, terapiju heparinom ili bolesti jetre, izazivajući krvarenje. Smanjeno vreme nema značaj osim kod hiperkoagulabilnosti. Ključan za dijagnostiku poremećaja koagulacije.",
            MAX_CHARS_PER_LINE
        )
    ),

    "Fibrinogen mg/dL": (
        200, 400,
        format_description(
            "Povišeno: upala, tromboza. Fibrinogen je protein iz jetre ključan za zgrušavanje, pretvara se u fibrin za ugruške. Normalne vrednosti: 200–400 mg/dL. Povišeni nivoi ukazuju na upalu, trombozu ili trudnoću, povećavajući rizik od ugrušaka. Smanjeni nivoi signaliziraju bolesti jetre ili DIC, izazivajući krvarenje. Važan za procenu hemostaze i upale.",
            MAX_CHARS_PER_LINE
        )
    ),

    "D-dimer µg/mL": (
        0, 0.5,
        format_description(
            "Povišeno: tromboza, embolija. D-dimer je produkt razgradnje fibrinskih ugrušaka, ukazuje na aktivnost koagulacije. Normalne vrednosti: 0–0,5 µg/mL. Povišeni nivoi ukazuju na trombozu, plućnu emboliju ili DIC, izazivajući dispneju i bol. Smanjeni nivoi nemaju značaj. Ključan za dijagnostiku tromboembolijskih stanja.",
            MAX_CHARS_PER_LINE
        )
    ),

    # 9. INFLAMATORNI I AUTOIMUNI MARKERI
    "CRP (C-reaktivni protein) mg/L": (
        0, 10,
        format_description(
            "Povišeno: upala. CRP je protein akutne faze koji sintetiše jetra tokom upale, ukazuje na sistemsku upalu. Normalne vrednosti: 0–10 mg/L. Povišeni nivoi ukazuju na akutne ili hronične infekcije, inflamatorne bolesti (artritis) ili traumu, izazivajući nespecifične simptome. Smanjeni nivoi nemaju značaj. Ključan za praćenje upale i dijagnostiku sistemskih bolesti.",
            MAX_CHARS_PER_LINE
        )
    ),

    "RF (Reumatoidni faktor) IU/mL": (
        0, 14,
        format_description(
            "Povišeno: reumatoidni artritis. RF je autoantitelo koje napada sopstvene proteine, povezano sa autoimunim bolestima. Normalne vrednosti: 0–14 IU/mL. Povišeni nivoi ukazuju na reumatoidni artritis, Šegrenov sindrom ili hronične infekcije, izazivajući bol u zglobovima. Smanjeni nivoi nemaju značaj. Važan za dijagnostiku autoimunih stanja.",
            MAX_CHARS_PER_LINE
        )
    ),

    "ANA (Antinuklearna antitela)": (
        0, 0,
        format_description(
            "Prisustvo: autoimune bolesti poput lupusa. ANA su antitela protiv ćelijskih jezgara, ukazuju na autoimune procese. Normalne vrednosti: 0 (odsustvo). Prisustvo ukazuje na sistemski lupus, sklerodermu ili druge autoimune bolesti, izazivajući osip i bol u zglobovima. Odsustvo nema značaj osim kod zdravih osoba. Ključan za dijagnostiku autoimunih poremećaja.",
            MAX_CHARS_PER_LINE
        )
    ),

    "ASO (Antistreptolizin O) U/mL": (
        0, 200,
        format_description(
            "Povišeno: streptokokna infekcija. ASO je antitelo protiv streptokoknih toksina, ukazuje na prethodnu infekciju. Normalne vrednosti: 0–200 U/mL. Povišeni nivoi ukazuju na streptokokne infekcije (grlobolja), reumatsku groznicu ili glomerulonefritis, izazivajući groznicu i bol. Smanjeni nivoi nemaju značaj. Važan za dijagnostiku komplikacija streptokoknih infekcija.",
            MAX_CHARS_PER_LINE
        )
    ),

    "IL-6 pg/mL": (
        0, 7,
        format_description(
            "Povišeno: upala, autoimune bolesti. IL-6 je citokin koji proizvode imune ćelije tokom upale, ključan za akutnu fazu odgovora. Normalne vrednosti: 0–7 pg/mL. Povišeni nivoi ukazuju na akutnu ili hroničnu upalu (sepsa, artritis), autoimune bolesti ili rak, izazivajući groznicu i bol. Smanjeni nivoi nemaju dijagnostički značaj. Važan za praćenje inflamatornih procesa i dijagnostiku sistemskih stanja.",
            MAX_CHARS_PER_LINE
        )
    ),

    # 10. ANALIZA URINA
    "Boja urina": (
        None, None,
        format_description(
            "Tamna: dehidracija, bolesti jetre. Boja urina zavisi od koncentracije urohroma, hidratacije i prisustva pigmenata. Normalna je svetlo žuta. Tamna boja ukazuje na dehidraciju, bolesti jetre (bilirubin) ili hemolizu, izazivajući tamnu mokraću. Svetla boja može signalizirati prekomernu hidrataciju. Korisno za opštu procenu metabolizma i hidratacije.",
            MAX_CHARS_PER_LINE
        )
    ),

    "Bistrita urina": (
        None, None,
        format_description(
            "Zamućenost: infekcija, kristali. Bistrita urina ukazuje na prisustvo čestica (ćelije, bakterije). Normalna je bistra. Zamućenost ukazuje na infekciju urinarnog trakta, kristale kamena ili proteine, izazivajući peckanje ili bol. Bistra voda nema značaj osim kod zdravih stanja. Važna za dijagnostiku urinarnih poremećaja.",
            MAX_CHARS_PER_LINE
        )
    ),

    "pH urina": (
        4.5, 8.0,
        format_description(
            "Povišeno: infekcija urinarnog trakta. pH urina ukazuje na kiselost ili alkalnost, zavisi od ishrane i metabolizma. Normalne vrednosti: 4,5–8,0. Povišeni nivoi (alkalni) ukazuju na infekciju (bakterije), dok smanjeni (kiseli) signaliziraju acidozu ili ishranu bogatu proteinima, izazivajući promene u mokrenju. Ključan za dijagnostiku infekcija i metaboličkih stanja.",
            MAX_CHARS_PER_LINE
        )
    ),

    "Specifična težina urina": (
        1.005, 1.030,
        format_description(
            "Nisko: prekomeran unos tečnosti; visoko: dehidracija. Specifična težina meri koncentraciju rastvorenih supstanci u urinu, ukazuje na funkciju bubrega. Normalne vrednosti: 1,005–1,030. Niske vrednosti ukazuju na prekomernu hidrataciju ili dijabetes insipidus, dok visoke signaliziraju dehidraciju ili glukozuriju, izazivajući promene u mokrenju. Važna za procenu sposobnosti koncentracije bubrega.",
            MAX_CHARS_PER_LINE
        )
    ),

    "Glukoza (urin) mg/dL": (
        0, 0,
        format_description(
            "Prisustvo: dijabetes. Glukoza u urinu ukazuje na nesposobnost bubrega da je reapsorbuju, normalno je odsutna. Normalne vrednosti: 0 mg/dL. Prisustvo ukazuje na dijabetes (nekontrolisana hiperglikemija) ili probleme bubrega, izazivajući često mokrenje i žeđ. Odsustvo nema značaj osim kod zdravih osoba. Ključan za dijagnostiku dijabetesa.",
            MAX_CHARS_PER_LINE
        )
    ),

    "Proteini (urin) mg/dL": (
        0, 15,
        format_description(
            "Prisustvo: bolesti bubrega. Proteini u urinu ukazuju na oštećenje bubrežnog filtera, normalno minimalni. Normalne vrednosti: 0–15 mg/dL. Prisustvo ukazuje na bolesti bubrega (nefrotični sindrom, glomerulonefritis), izazivajući edeme i penast urin. Odsustvo nema značaj osim kod zdravih osoba. Važan za dijagnostiku poremećaja bubrega.",
            MAX_CHARS_PER_LINE
        )
    ),

    "Krv (urin)": (
        0, 0,
        format_description(
            "Prisustvo: infekcija, kamenje, tumori. Krv u urinu (hematurija) ukazuje na oštećenje urinarnog trakta, normalno odsutna. Normalne vrednosti: 0. Prisustvo ukazuje na infekciju, kamenje, tumore ili traumu, izazivajući crveni urin i bol. Odsustvo nema značaj osim kod zdravih osoba. Ključan za dijagnostiku urinarnih problema.",
            MAX_CHARS_PER_LINE
        )
    ),

    "Leukociti (urin)": (
        0, 5,
        format_description(
            "Prisustvo: infekcija urinarnog trakta. Leukociti u urinu ukazuju na upalu, normalno minimalni. Normalne vrednosti: 0–5. Prisustvo ukazuje na infekciju urinarnog trakta (UTI), izazivajući peckanje i često mokrenje. Odsustvo nema značaj osim kod zdravih osoba. Važan za dijagnostiku infekcija.",
            MAX_CHARS_PER_LINE
        )
    ),

    "Eritrociti (urin) po vidnom polju": (
        0, 3,
        format_description(
            "Povišeno: infekcija, kamenje, tumori. Eritrociti u urinu ukazuju na krvarenje u urinarnom traktu, normalno minimalni. Normalne vrednosti: 0–3 po vidnom polju. Povišeni nivoi ukazuju na infekciju, kamenje, tumore ili glomerulonefritis, izazivajući hematuriju i bol. Smanjeni nivoi nemaju značaj. Ključan za dijagnostiku urinarnih i bubrežnih stanja.",
            MAX_CHARS_PER_LINE
        )
    ),

    "Epitelne ćelije po vidnom polju": (
        0, 10,
        format_description(
            "Povišeno: infekcija, kontaminacija. Epitelne ćelije potiču iz sluzokože urinarnog trakta, normalno prisutne u malom broju. Normalne vrednosti: 0–10 po vidnom polju. Povišeni nivoi ukazuju na infekciju, upalu ili kontaminaciju uzorka, izazivajući nespecifične promene. Smanjeni nivoi nemaju značaj. Korisno za dijagnostiku urinarnih infekcija.",
            MAX_CHARS_PER_LINE
        )
    ),

    "Nitrati": (
        0, 0,
        format_description(
            "Prisustvo: bakterijska infekcija. Nitrati nastaju redukcijom nitrata bakterijama u urinu, ukazuju na infekciju. Normalne vrednosti: 0 (odsustvo). Prisustvo ukazuje na bakterijsku infekciju urinarnog trakta (npr. E. coli), izazivajući peckanje i groznicu. Odsustvo nema značaj osim kod zdravih osoba. Ključan za dijagnostiku UTI.",
            MAX_CHARS_PER_LINE
        )
    ),

    "Ketoni": (
        0, 0,
        format_description(
            "Prisustvo: dijabetes, gladovanje. Ketoni nastaju razgradnjom masti u jetri tokom gladovanja ili nekontrolisanog dijabetesa, normalno odsutni. Normalne vrednosti: 0. Prisustvo ukazuje na ketoacidozu (dijabetes), gladovanje ili dijetu sa malo ugljenih hidrata, izazivajući voćni zadah i slabost. Odsustvo nema značaj. Važan za dijagnostiku metaboličkih stanja.",
            MAX_CHARS_PER_LINE
        )
    ),

    "Bilirubin (urin)": (
        0, 0,
        format_description(
            "Prisustvo: bolesti jetre. Bilirubin u urinu ukazuje na konjugovani bilirubin iz jetre, normalno odsutan. Normalne vrednosti: 0. Prisustvo ukazuje na bolesti jetre (hepatitis, opstrukcija žučnih kanala), izazivajući tamnu mokraću i žuticu. Odsustvo nema značaj osim kod zdravih osoba. Ključan za dijagnostiku poremećaja jetre.",
            MAX_CHARS_PER_LINE
        )
    ),

    "Urobilinogen mg/dL": (
        0.2, 1.0,
        format_description(
            "Povišeno: bolesti jetre. Urobilinogen nastaje redukcijom bilirubina u crevima, delimično se reapsorbuje i izlučuje u urinu. Normalne vrednosti: 0,2–1,0 mg/dL. Povišeni nivoi ukazuju na bolesti jetre (hepatitis) ili hemolizu, izazivajući tamnu mokraću. Smanjeni nivoi mogu signalizirati opstrukciju žučnih kanala. Važan za dijagnostiku stanja jetre i hematoloških stanja.",
            MAX_CHARS_PER_LINE
        )
    ),

    "Kristali": (
        None, None,
        format_description(
            "Prisustvo: bubrežni kamenac. Kristali u urinu (kalcijum, mokraćna kiselina) ukazuju na sklonost ka stvaranju kamenaca, zavise od pH i koncentracije. Normalno odsutni ili minimalni. Prisustvo ukazuje na bubrežni kamenac ili metaboličke poremećaje, izazivajući bol u donjem delu leđa. Odsustvo nema značaj. Korisno za dijagnostiku urolitijaze.",
            MAX_CHARS_PER_LINE
        )
    ),

    "Bakterije": (
        0, 0,
        format_description(
            "Prisustvo: infekcija. Bakterije u urinu ukazuju na kontaminaciju ili infekciju, normalno odsutne u sterilnom uzorku. Normalne vrednosti: 0. Prisustvo ukazuje na bakterijsku infekciju urinarnog trakta, izazivajući peckanje i groznicu. Odsustvo nema značaj osim kod zdravih osoba. Ključan za dijagnostiku UTI.",
            MAX_CHARS_PER_LINE
        )
    ),

    "Kreatinin (urin) mg/dL": (
        40, 200,
        format_description(
            "Smanjeno: smanjena funkcija bubrega. Kreatinin u urinu pokazuje količinu koju izlučuju bubrezi, zavisi od mišićne mase i funkcije bubrega. Normalne vrednosti: 40–200 mg/dL. Smanjeni nivoi ukazuju na smanjenu funkciju bubrega (insuficijencija), izazivajući nakupljanje toksina. Povišeni nivoi nemaju značaj osim kod visoke mišićne aktivnosti. Važan za procenu filtracije bubrega.",
            MAX_CHARS_PER_LINE
        )
    ),

    "Odnos albumin/kreatinin (ACR) mg/g": (
        0, 30,
        format_description(
            "Povišeno: bolesti bubrega. ACR meri odnos albumina i kreatinina u urinu, ukazuje na rani gubitak proteina. Normalne vrednosti: 0–30 mg/g. Povišeni nivoi ukazuju na bolesti bubrega (dijabetes, hipertenzija), izazivajući edeme i visok pritisak. Smanjeni nivoi nemaju značaj. Ključan za dijagnostiku rane bubrežne disfunkcije.",
            MAX_CHARS_PER_LINE
        )
    ),

    "Osmolalnost urina mOsm/kg": (
        50, 1200,
        format_description(
            "Povišeno: dehidracija; smanjeno: dijabetes insipidus. Osmolalnost urina meri koncentraciju rastvorenih čestica, ukazuje na sposobnost bubrega da koncentrišu urin. Normalne vrednosti: 50–1200 mOsm/kg, zavisi od hidratacije. Povišeni nivoi ukazuju na dehidraciju ili šok, dok smanjeni signaliziraju dijabetes insipidus ili prekomernu hidrataciju, izazivajući promene u mokrenju. Ključan za dijagnostiku funkcije bubrega i poremećaja vode.",
            MAX_CHARS_PER_LINE
        )
    ),

    # 11. OSTALI PARAMETRI
    "Homocistein µmol/L": (
        5, 15,
        format_description(
            "Povišeno: kardiovaskularni rizik, nedostatak vitamina. Homocistein je aminokiselina čiji nivo raste zbog nedostatka vitamina B6, B12 ili folata. Normalne vrednosti: 5–15 µmol/L. Povišeni nivoi ukazuju na povećan rizik za aterosklerozu, trombozu ili moždani udar, izazivajući nespecifične simptome. Smanjeni nivoi nemaju značaj. Ključan za procenu kardiovaskularnog zdravlja i metabolizma vitamina.",
            MAX_CHARS_PER_LINE
        )
    ),

    "BNP pg/mL": (
        0, 100,
        format_description(
            "Povišeno: srčana insuficijencija. BNP je hormon koji luče srčane komore pod stresom, pomaže u regulaciji zapremine tečnosti i pritiska. Normalne vrednosti: 0–100 pg/mL. Povišeni nivoi ukazuju na srčanu insuficijenciju, infarkt miokarda ili hipertenziju, izazivajući dispneju i edeme. Smanjeni nivoi nemaju značaj osim kod zdravih osoba. Ključan za dijagnostiku i praćenje srčanih stanja.",
            MAX_CHARS_PER_LINE
        )
    )
}