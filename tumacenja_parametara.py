from typing import Dict, Any

# Detaljna tumačenja pojedinačnih LIS parametara:
# Svaki unos sadrži:
#   - sta_je: kratak opis uloge parametra
#   - nisko: šta znači kada je ispod referentnog opsega (L)
#   - visoko: šta znači kada je iznad referentnog opsega (H)
#   - uzroci: mogući uzroci odstupanja
#   - resavanje: praktični koraci, ishrana, praćenje i konsultacija sa lekarom

TUMACENJA_PARAMETARA: Dict[str, Dict[str, str]] = {
    "Leukociti": {
        "sta_je": "Ukupan broj belih krvnih zrnaca koja učestvuju u imunološkoj odbrani organizma.",
        "nisko": "Snižene vrednosti mogu ukazivati na pad imunološkog odgovora, oporavak nakon virusne infekcije ili preopterećenje organizma.",
        "visoko": "Povišene vrednosti najčešće prate akutnu ili hroničnu upalu, infekciju, stres ili pojačanu imunološku reakciju.",
        "uzroci": "Virusne ili bakterijske infekcije, zapaljenski procesi, fizički/psihički stres, manjak sna ili određeni lekovi.",
        "resavanje": "Ponoviti kompletnu krvnu sliku uz CRP i diferencijalnu krvnu sliku; obezbediti odmor, hidraciju i raznovrsnu ishranu, a nalaz uskladiti sa lekarom."
    },
    "Neutrofili %": {
        "sta_je": "Procenat neutrofila – ćelija koje prve reaguju kod bakterijskih infekcija i akutnih upala.",
        "nisko": "Niži procenat se češće viđa kod virusnih infekcija ili relativnog porasta limfocita.",
        "visoko": "Viši procenat često prati bakterijske infekcije, akutne upalne procese ili stresni odgovor organizma.",
        "uzroci": "Bakterijska upala, tkivno oštećenje, pojačan stres ili varijacije u odnosu na druge frakcije leukocita.",
        "resavanje": "Sagledati zajedno sa apsolutnim brojem neutrofila (Neutrofili #), leukocitima i CRP-om uz savet lekara."
    },
    "Limfociti %": {
        "sta_je": "Procenat limfocita – ćelija važnih za specifični i virusni imunitet.",
        "nisko": "Niži procenat se često javlja kada neutrofili relativno porastu usled akutne upale ili stresa.",
        "visoko": "Viši procenat se češće sreće kod virusnih infekcija ili tokom faze oporavka.",
        "uzroci": "Virusne infekcije, postinfektivni oporavak, hronični nadražaj ili reaktivne promene.",
        "resavanje": "Uporediti sa Limfociti # i opštim stanjem organizma; podsticati san, unos vitamina i prirodnu imuno-podršku."
    },
    "Monociti %": {
        "sta_je": "Procenat monocita – ćelija koje čiste ćelijski otpad i podržavaju imuni odgovor u tkivima.",
        "nisko": "Blago niže vrednosti obično nemaju poseban značaj ako su ostali parametri krvne slike uredni.",
        "visoko": "Povišen procenat se može javiti u fazi smirivanja akutne infekcije, kod hroničnih upala ili oporavka tkiva.",
        "uzroci": "Oporavak nakon infekcije, produženi zapaljenski proces ili reaktivni odgovor.",
        "resavanje": "Pratiti u kontrolnoj krvnoj slici uz sagledavanje simptoma i ostalih parametara leukocitarne loze."
    },
    "Eozinofili %": {
        "sta_je": "Procenat eozinofila – ćelija povezanih sa alergijskim reakcijama i parazitarnim nadražajem.",
        "nisko": "Niske vrednosti su uobičajene i retko predstavljaju samostalan problem.",
        "visoko": "Povišen procenat može ukazivati na alergijsku sklonost, preosetljivost na hranu/supstance ili iritaciju sluzokože.",
        "uzroci": "Alergije (polen, prašina, namirnice), atopijske tegobe, reakcija na preparate/lekove.",
        "resavanje": "Obrati pažnju na moguće alergene u okruženju i ishrani i konsultovati alergologa ili lekara opšte prakse."
    },
    "Bazofili %": {
        "sta_je": "Procenat bazofila – najmanje zastupljene frakcije leukocita uključene u alergijske i zapaljenske medijatore.",
        "nisko": "Vrlo niske ili granične vrednosti su česte i najčešće bez kliničkog značaja.",
        "visoko": "Povišen procenat se može javiti kod alergijskih ili hroničnih zapaljenskih stanja.",
        "uzroci": "Alergijske reakcije, upalne reakcije ili reaktivne promene.",
        "resavanje": "Tumačiti isključivo u širem kontekstu krvne slike i simptoma uz savet lekara."
    },
    "Neutrofili #": {
        "sta_je": "Apsolutni broj neutrofila po jedinici zapremine krvi – precizniji pokazatelj od procenta.",
        "nisko": "Snižen apsolutni broj može značiti slabiju rezervu neutrofila ili virusni/postinfektivni pad.",
        "visoko": "Povišen apsolutni broj ukazuje na stvarno povećanje neutrofila, često kod infekcije ili upale.",
        "uzroci": "Infekcije, upalni procesi, fizički napor ili stres.",
        "resavanje": "Konsultovati lekara radi procene uzroka i eventualne dopunske dijagnostike."
    },
    "Limfociti #": {
        "sta_je": "Apsolutni broj limfocita u krvi.",
        "nisko": "Niži apsolutni broj može pratiti akutni stres ili određene infekcije.",
        "visoko": "Viši apsolutni broj često prati virusne infekcije ili imunološki odgovor.",
        "uzroci": "Virusne infekcije, oporavak ili imuni odgovor.",
        "resavanje": "Pratiti u narednoj kontroli uz procenu opšteg stanja."
    },
    "Monociti #": {
        "sta_je": "Apsolutni broj monocita u krvi.",
        "nisko": "Retko ima samostalan klinički značaj pri urednoj krvnoj slici.",
        "visoko": "Povišen apsolutni broj može pratiti fazu oporavka posle infekcije ili hroničnu iritaciju.",
        "uzroci": "Oporavak nakon upale, hronični nadražaj ili reaktivni odgovor.",
        "resavanje": "Pratiti uz ostale parametre leukocita i kliničku sliku."
    },
    "Eozinofili #": {
        "sta_je": "Apsolutni broj eozinofila u krvi.",
        "nisko": "Niske vrednosti obično ne zahtevaju intervenciju.",
        "visoko": "Povišen apsolutni broj upućuje na alergijsku reakciju ili preosetljivost.",
        "uzroci": "Alergije, preosetljivost, iritacija disajnih puteva ili kože.",
        "resavanje": "Evidentirati eventualne alergene i konsultovati lekara."
    },
    "Bazofili #": {
        "sta_je": "Apsolutni broj bazofila u krvi.",
        "nisko": "Niske vrednosti su uobičajene.",
        "visoko": "Povišene vrednosti mogu pratiti alergijske ili zapaljenske procese.",
        "uzroci": "Alergijske ili zapaljenske reakcije.",
        "resavanje": "Sagledati zajedno sa kompletnom krvnom slikom i simptomima."
    },
    "Eritrociti": {
        "sta_je": "Crvena krvna zrnca koja prenose kiseonik od pluća do svih tkiva.",
        "nisko": "Snižen broj eritrocita može ukazivati na malokrvnost (anemiju), gubitak krvi, pojačanu potrošnju/razgradnju ili povećan volumen tečnosti.",
        "visoko": "Povišen broj može pratiti dehidrataciju, manjak tečnosti, pušenje, boravak na većim visinama ili pojačanu produkciju.",
        "uzroci": "Nedostatak gvožđa/vitamina, dehidratacija, povećan volumen plazme (npr. u trudnoći) ili hronična opterećenja.",
        "resavanje": "Proveriti hemoglobin, hematokrit i gvožđe; prilagoditi unos tečnosti i ishranu bogatu nutrijentima uz savet lekara."
    },
    "Hemoglobin": {
        "sta_je": "Glavni protein u eritrocitima zadužen za prenos kiseonika kroz organizam.",
        "nisko": "Snižen hemoglobin znači slabiji kapacitet prenosa kiseonika – često izaziva umor, malaksalost, bledilo, zamaranje i vrtoglavicu.",
        "visoko": "Povišen hemoglobin može biti posledica dehidratacije ili gušće krvi usled manjeg unosa vode.",
        "uzroci": "Manjak gvožđa, nedovoljan unos hranljivih materija, gubitak krvi, povećane potrebe organizma ili dehidratacija.",
        "resavanje": "Uvesti namirnice bogate gvožđem (crveno meso, mahunarke, tamnozeleno lisnato povrće) uz vitamin C, izbegavati čaj/kafu tik uz obrok i uraditi kontrolu po savetu lekara."
    },
    "Hematokrit": {
        "sta_je": "Udeo zapremine koji crvena krvna zrnca zauzimaju u ukupnoj zapremini krvi.",
        "nisko": "Niži hematokrit prati anemiju ili razblaženje krvi (veći volumen tečnosti).",
        "visoko": "Viši hematokrit često ukazuje na dehidrataciju ili gušću krv.",
        "uzroci": "Nedovoljan unos tečnosti, manjak gvožđa/eritrocita, fizičko iscrpljivanje.",
        "resavanje": "Održavati dobru hidraciju tokom dana i uskladiti nalaz sa hemoglobinom i eritrocitima kod lekara."
    },
    "MCV": {
        "sta_je": "Prosečna zapremina jednog eritrocita – pomaže u razlikovanju tipa anemije.",
        "nisko": "Mikrocitoza (manji eritrociti) se najčešće viđa kod nedostatka gvožđa.",
        "visoko": "Makrocitoza (veći eritrociti) se može javiti kod manjka vitamina B12/folata ili određenih stanja.",
        "uzroci": "Status gvožđa, vitamini B grupe, ishrana, opterećenje jetre.",
        "resavanje": "Tumačiti zajedno sa hemoglobinom, MCH, MCHC i gvožđem uz lekarski savet."
    },
    "MCH": {
        "sta_je": "Prosečna količina hemoglobina u jednom eritrocitu.",
        "nisko": "Niže vrednosti često prate manjak gvožđa i slabiju hemoglobinaciju eritrocita.",
        "visoko": "Više vrednosti mogu pratiti veće eritrocite (viši MCV).",
        "uzroci": "Nedostatak gvožđa, nutritivni disbalans.",
        "resavanje": "Korigovati ishranu i proveriti status gvožđa uz konsultaciju sa lekarom."
    },
    "MCHC": {
        "sta_je": "Prosečna koncentracija hemoglobina u zapremini eritrocita.",
        "nisko": "Snižen MCHC (hipohromija) ukazuje na manju zasićenost eritrocita hemoglobinom, često kod sideropenije.",
        "visoko": "Povišen MCHC se ređe viđa i zahteva proveru tehničke tačnosti ili specifičnih stanja.",
        "uzroci": "Manjak gvožđa, poremećaj sinteze hemoglobina.",
        "resavanje": "Uporediti sa MCV, MCH i gvožđem uz savet lekara."
    },
    "Trombociti": {
        "sta_je": "Krvne pločice ključne za zaustavljanje krvarenja i koagulaciju.",
        "nisko": "Sniženi trombociti mogu povećati sklonost ka modricama ili produženom krvarenju.",
        "visoko": "Povišeni trombociti se često javljaju reaktivno kod upala, infekcija ili nedostatka gvožđa.",
        "uzroci": "Reaktivni odgovor na upalu/infekciju, manjak gvožđa, lekovi ili poremećaj stvaranja.",
        "resavanje": "Ponoviti nalaz i konsultovati lekara, naročito ako postoje modrice, krvarenja desni ili terapija protiv zgrušavanja."
    },
    "MPV": {
        "sta_je": "Prosečna zapremina trombocita – odražava starost i aktivnost krvnih pločica.",
        "nisko": "Niže vrednosti mogu ukazivati na sitnije, starije trombocite.",
        "visoko": "Više vrednosti često prate mlađe, aktivnije trombocite u pojačanoj obnovi.",
        "uzroci": "Pojačana obnova trombocita, upalni odgovor ili varijacije u krvnoj slici.",
        "resavanje": "Posmatrati zajedno sa ukupnim brojem trombocita i kliničkim nalazom."
    },
    "Glukoza": {
        "sta_je": "Nivo šećera (glukoze) u krvi – glavni izvor energije za ćelije.",
        "nisko": "Snižena glukoza (hipoglikemija) može izazvati slabost, drhtavicu, znojenje, glad, vrtoglavicu ili konfuziju.",
        "visoko": "Povišena glukoza ukazuje na poremećaj regulacije šećera, insulinsku rezistenciju, stres ili nedovoljno gladovanje pre vađenja krvi.",
        "uzroci": "Preskakanje obroka, dug post, fizički napor, insulin/terapija, ili unos prostih šećera, insulinska rezistencija, stres.",
        "resavanje": "Kod niskih vrednosti imati zdrav užinski obrok i redovne obroke; kod povišenih smanjiti proste šećere i rafinisano brašno, povećati vlakna i kretanje, i proveriti glikemiju/HbA1c sa lekarom."
    },
    "Urea": {
        "sta_je": "Azotni proizvod razgradnje proteina koji se izlučuje preko bubrega.",
        "nisko": "Niža urea može biti posledica manjeg unosa proteina, pojačane hidracije ili opterećenja jetre.",
        "visoko": "Viša urea može ukazivati na slabiju bubrežnu filtraciju, dehidrataciju, veći unos proteina ili katabolizam.",
        "uzroci": "Dehidratacija, ishrana bogata proteinima, bubrežna funkcija, fizičko naprezanje.",
        "resavanje": "Proveriti kreatinin i urin, obezbediti adekvatnu hidraciju i uskladiti unos proteina i tečnosti sa lekarom."
    },
    "Kreatinin": {
        "sta_je": "Produkt metabolizma mišićnog kreatina koji se filtrira kroz bubrege – važan pokazatelj bubrežne funkcije.",
        "nisko": "Niži kreatinin se često viđa kod manje mišićne mase, nižeg unosa mesa ili većeg volumena tečnosti.",
        "visoko": "Povišen kreatinin može ukazivati na smanjenu bubrežnu filtraciju, dehidrataciju ili izraženiju mišićnu masu/napor.",
        "uzroci": "Bubrežna funkcija, dehidratacija, veća mišićna masa, lekovi koji utiču na bubrege.",
        "resavanje": "Sagledati zajedno sa ureom, elektrolitima i nalazom urina uz savet lekara ili nefrologa."
    },
    "Mokracna kiselina": {
        "sta_je": "Krajnji proizvod metabolizma purina koji se uglavnom izlučuje putem bubrega.",
        "nisko": "Niže vrednosti su retko klinički zabrinjavajuće i često su povezane sa ishranom ili pojačanim izlučivanjem.",
        "visoko": "Povišena mokraćna kiselina (hiperurikemija) povećava rizik od taloženja kristala u zglobovima (giht) i urinarnom traktu.",
        "uzroci": "Hrana bogata purinima (iznutrice, crveno meso, morski plodovi, suhomesnato), alkohol, zaslađena pića, slabiji unos vode ili smanjeno izlučivanje.",
        "resavanje": "Smanjiti unos purina, alkohola i fruktoznih napitaka, piti dovoljno vode (i po savetu prirodnu podršku poput brezinog soka uz nadzor lekara) i pratiti nalaz."
    },
    "Bilirubin ukupni": {
        "sta_je": "Žučni pigment nastao razgradnjom hemoglobina – pokazatelj metabolizma žuči i funkcije jetre.",
        "nisko": "Niske vrednosti nemaju negativan klinički značaj.",
        "visoko": "Povišen bilirubin može ukazivati na zastoj žuči, opterećenje jetre, pojačanu razgradnju eritrocita ili benigne varijacije (npr. Gilbertov sindrom).",
        "uzroci": "Funkcija jetre i žučnih puteva, duži post/gladovanje, pojačana hemoliza, stres.",
        "resavanje": "Proveriti AST, ALT, LDH i direktan bilirubin i konsultovati lekara."
    },
    "Ukupni proteini": {
        "sta_je": "Ukupna koncentracija proteina (uglavnom albumina i globulina) u serumu.",
        "nisko": "Sniženi ukupni proteini mogu ukazivati na nedovoljan unos proteina, lošiju apsorpciju, gubitak proteina ili opterećenje jetre/bubrega.",
        "visoko": "Povišeni ukupni proteini se često viđaju kod dehidratacije ili pojačanog stvaranja imunoglobulina kod upala.",
        "uzroci": "Hidracija, unos proteina, varenje/apsorpcija, funkcija jetre i bubrega, upalni procesi.",
        "resavanje": "Uporediti sa albuminom i pregledom urina (proteini u urinu) uz savet lekara."
    },
    "Albumin": {
        "sta_je": "Glavni protein krvne plazme koji održava onkotski pritisak i transportuje mnoge supstance.",
        "nisko": "Snižen albumin može pratiti slabiji nutritivni status, opterećenje jetre, upalu ili gubitak proteina.",
        "visoko": "Povišen albumin najčešće je posledica dehidratacije (koncentrisanja krvi).",
        "uzroci": "Hidracija, nutritivni unos, funkcija jetre, zapaljenski procesi.",
        "resavanje": "Obezbediti kvalitetne izvore proteina u ishrani i konsultovati lekara."
    },
    "Natrijum": {
        "sta_je": "Glavni vanćelijski elektrolit koji reguliše ravnotežu vode, krvni pritisak i nervno-mišićnu funkciju.",
        "nisko": "Snižen natrijum (hiponatremija) može izazvati mučninu, glavobolju, slabost, pospanost ili grčeve.",
        "visoko": "Povišen natrijum (hipernatremija) najčešće ukazuje na gubitak vode / dehidrataciju ili prekomeran unos soli.",
        "uzroci": "Količina unete vode i soli, znojenje, povraćanje/dijareja, diuretici ili druga terapija.",
        "resavanje": "Uskladiti unos vode i soli; kod odstupanja obavezno proveriti sa lekarom pre naglih promena tečnosti ili elektrolita."
    },
    "Kalijum": {
        "sta_je": "Ključni unutarćelijski elektrolit neophodan za rad srčanog mišića, nerava i mišića.",
        "nisko": "Snižen kalijum (hipokalemija) može izazvati mišićnu slabost, grčeve, zamor ili nepravilan rad srca.",
        "visoko": "Povišen kalijum (hiperkalemija) može uticati na srčani ritam i nervno-mišićnu provodljivost.",
        "uzroci": "Ishrana, diuretici/lekovi, gubitak tečnosti ili bubrežna funkcija.",
        "resavanje": "Svaku korekciju kalijuma ili suplemenata raditi isključivo uz savet lekara i kontrolu elektrolita."
    },
    "Hloridi": {
        "sta_je": "Elektrolit koji zajedno sa natrijumom i bikarbonatima održava acido-baznu ravnotežu i ravnotežu tečnosti.",
        "nisko": "Sniženi hloridi mogu pratiti gubitak elektrolita ili acido-bazne promene.",
        "visoko": "Povišeni hloridi često prate dehidrataciju ili veći unos soli.",
        "uzroci": "Hidracija, unos soli, gubitak tečnosti ili acido-bazni balans.",
        "resavanje": "Tumačiti zajedno sa natrijumom i kalijumom uz konsultaciju sa lekarom."
    },
    "Gvozdje": {
        "sta_je": "Serumsko gvožđe – mineral neophodan za stvaranje hemoglobina i ćelijsko disanje.",
        "nisko": "Nisko gvožđe često prati anemiju, umor, slabost, pad koncentracije i bledilo.",
        "visoko": "Povišeno gvožđe može se javiti kod prekomernog unosa/suplementacije, oštećenja ćelija jetre ili određenih poremećaja metabolizma gvožđa.",
        "uzroci": "Unos gvožđa ishranom/suplementima, apsorpcija u crevima, gubitak krvi ili opterećenje jetre.",
        "resavanje": "Uvek tumačiti zajedno sa kompletnom krvnom slikom (hemoglobin, MCV, eritrociti); ne uzimati preparate gvožđa na svoju ruku bez lekara."
    },
    "AST": {
        "sta_je": "Aspartat aminotransferaza – enzim prisutan najviše u jetri i mišićima (srčanom i skeletnim).",
        "nisko": "Niske vrednosti nemaju negativan značaj.",
        "visoko": "Povišen AST može ukazivati na iritaciju ili oštećenje ćelija jetre, ali i na intenzivan mišićni napor ili povredu mišića.",
        "uzroci": "Opterećenje jetre (masna jetra, alkohol, lekovi/preparati), intenzivan trening/fizički napor, upalni procesi.",
        "resavanje": "Uporediti sa ALT i LDH, smanjiti opterećenje jetre (masnu hranu, alkohol) i konsultovati lekara."
    },
    "ALT": {
        "sta_je": "Alanin aminotransferaza – enzim specifičniji za ćelije jetre.",
        "nisko": "Niske vrednosti nisu razlog za brigu.",
        "visoko": "Povišen ALT najčešće ukazuje na opterećenje ili nadražaj ćelija jetre.",
        "uzroci": "Steatoza (masna jetra), ishrana bogata šećerima/mastima, alkohol, lekovi ili biljni preparati.",
        "resavanje": "Korigovati ishranu i telesnu masu, izbegavati alkohol i nepotrebne hepatotoksične supstance, uz razmatranje podrške (npr. sikavica) i kontrolu kod lekara."
    },
    "LDH": {
        "sta_je": "Laktat dehidrogenaza – enzim prisutan u brojnim tkivima koji oslobađa pri ćelijskom stresu ili oštećenju.",
        "nisko": "Niske vrednosti obično nemaju klinički značaj.",
        "visoko": "Povišen LDH može pratiti ćelijski stres, upalu, opterećenje tkiva, intenzivan napor ili hemolizu uzorka.",
        "uzroci": "Tkivni stres/upala, fizički napor, promene u jetri ili krvi, ili hemoliza pri vađenju krvi.",
        "resavanje": "Tumačiti zajedno sa AST, ALT, CRP i kompletnom krvnom slikom uz lekarski savet."
    },
    "CRP": {
        "sta_je": "C-reaktivni protein – osetljiv pokazatelj akutne ili hronične upale u organizmu.",
        "nisko": "Niske vrednosti (< 6.0 mg/L) govore u prilog odsustvu izražene zapaljenske aktivnosti.",
        "visoko": "Povišen CRP ukazuje na aktivan zapaljenski proces, infekciju ili tkivni nadražaj.",
        "uzroci": "Infekcije, upalni procesi, povrede, hronične zapaljenske tegobe.",
        "resavanje": "Potražiti uzrok upale u dogovoru sa lekarom i pratiti vrednost u kontrolnom nalazu."
    },
    "Urin pH": {
        "sta_je": "Kiselost ili baznost mokraće.",
        "nisko": "Kiseliji urin može pogodovati stvaranju određenih kristala (npr. oksalata ili urata) kod nedovoljne hidracije.",
        "visoko": "Bazniji urin se može javiti kod određene ishrane, stajanja uzorka ili pojedinih urinarnih infekcija.",
        "uzroci": "Sastav ishrane (više mesa/žitarica vs. povrća/voća), hidracija, urinarni trakt.",
        "resavanje": "Obezbediti redovan unos vode i uravnoteženu ishranu bogatu povrćem uz procenu celog nalaza urina."
    },
    "Specificna tezina urina": {
        "sta_je": "Pokazuje koncentraciju rastvorenih materija u mokraći i sposobnost bubrega da koncentruju urin.",
        "nisko": "Niža specifična težina često prati veći unos tečnosti ili razblažen urin.",
        "visoko": "Viša specifična težina najčešće ukazuje na koncentrovaniji urin usled manjeg unosa vode ili dehidratacije.",
        "uzroci": "Količina unete tečnosti, znojenje, gubitak vode, bubrežna funkcija.",
        "resavanje": "Pratiti dnevni unos tečnosti i sagledati zajedno sa biohemijom bubrega (urea, kreatinin)."
    },
    "Proteini u urinu": {
        "sta_je": "Prisustvo belančevina u mokraći (normalno zanemarljivo ili negativno).",
        "nisko": "Niske / negativne vrednosti su uredan nalaz.",
        "visoko": "Prisustvo proteina (proteinurija) može ukazivati na iritaciju urinarnog trakta, povišenu temperaturu/napor ili bubrežno opterećenje.",
        "uzroci": "Bubrežna filtracija, urinarna infekcija, pojačan fizički napor, povišen krvni pritisak ili trudnoća.",
        "resavanje": "Ponoviti pregled urina i konsultovati lekara radi dalje procene."
    },
    "Urobilinogen": {
        "sta_je": "Proizvod razgradnje bilirubina u crevima koji se delimično izlučuje urinom.",
        "nisko": "Niske vrednosti su uobičajene.",
        "visoko": "Povišen urobilinogen može pratiti pojačano opterećenje jetre ili pojačanu razgradnju eritrocita.",
        "uzroci": "Funkcija jetre i žuči, metabolizam bilirubina.",
        "resavanje": "Uporediti sa bilirubin ukupni, AST i ALT uz savet lekara."
    },
    "Bilirubin u urinu": {
        "sta_je": "Prisustvo konjugovanog bilirubina u mokraći (normalno negativno / u granicama).",
        "nisko": "Uredan nalaz.",
        "visoko": "Pojava bilirubina u urinu može ukazivati na zastoj žuči ili opterećenje jetre.",
        "uzroci": "Žučni putevi, funkcija jetre.",
        "resavanje": "Potreban je lekarski pregled i provera jetrenih parametara i bilirubina u serumu."
    },
    "Askorbinska kiselina u urinu": {
        "sta_je": "Prisustvo vitamina C u mokraći.",
        "nisko": "Niske vrednosti su česte.",
        "visoko": "Povišen vitamin C u urinu najčešće potiče od unosa vitamina C ili citrusa/suplemenata i može uticati na neke test-trake.",
        "uzroci": "Suplementacija vitaminom C ili ishrana bogata vitaminom C.",
        "resavanje": "Ukoliko se uzimaju suplementi vitamina C, napomenuti to pri tumačenju nalaza."
    },
    "Sediment Eritrociti": {
        "sta_je": "Broj crvenih krvnih zrnaca u mikroskopskom pregledu sedimenta urina.",
        "nisko": "Uredan nalaz.",
        "visoko": "Povećan broj eritrocita u urinu (hematurija) može ukazivati na iritaciju urinarnog trakta, pesak/kamen, infekciju ili kontaminaciju uzorka.",
        "uzroci": "Urinarne infekcije, kristali/kamen u bubregu ili bešici, mehanička iritacija ili menstrualni/vaginalni tragovi.",
        "resavanje": "Ponoviti nalaz uz pravilno uzorkovanje (srednji mlaz, po potrebi van menstruacije) i konsultovati lekara."
    },
    "Sediment Leukociti": {
        "sta_je": "Broj belih krvnih zrnaca u sedimentu urina – pokazatelj upalne reakcije u urinarnom sistemu.",
        "nisko": "Uredan nalaz.",
        "visoko": "Povećan broj leukocita u urinu (piurija) često prati urinarnu infekciju ili zapaljensku iritaciju mokraćnih puteva.",
        "uzroci": "Infekcija urinarnog trakta, iritacija bešike/uretre ili kontaminacija uzorka.",
        "resavanje": "Obezbediti dobru hidraciju, razmotriti urinokulturu i obratiti se lekaru."
    },
    "Skvamozne ep. celije": {
        "sta_je": "Pločaste epitelne ćelije poreklom sa spoljašnjih sluzokoža / kože u sedimentu urina.",
        "nisko": "Uredan nalaz.",
        "visoko": "Veći broj ovih ćelija najčešće ukazuje na površinsku kontaminaciju uzorka urina tokom uzimanja.",
        "uzroci": "Neadekvatna higijena ili neuzimanje srednjeg mlaza urina pri davanju uzorka.",
        "resavanje": "Prilikom sledećeg davanja urina oprati intimnu regiju i uzeti srednji mlaz mokraće u sterilnu posudu."
    },
    "Sluz": {
        "sta_je": "Prisustvo sluzavih niti u sedimentu urina.",
        "nisko": "Uredan nalaz.",
        "visoko": "Povećana sluz može pratiti blagu iritaciju sluzokože urinarnog trakta ili kontaminaciju uzorka.",
        "uzroci": "Nadražaj sluzokože, slabija hidracija ili kontaminacija uzorka.",
        "resavanje": "Povećati unos vode i posmatrati zajedno sa leukocitima i bakterijama u urinu."
    },
    "Bakterije": {
        "sta_je": "Prisustvo bakterija u mikroskopskom pregledu sedimenta urina.",
        "nisko": "Uredan nalaz.",
        "visoko": "Povećan broj bakterija može ukazivati na urinarnu infekciju ili kontaminaciju uzorka.",
        "uzroci": "Urinarna infekcija ili kontaminacija uzorka.",
        "resavanje": "U dogovoru sa lekarom uraditi urinokulturu i antibiogram, uz dobru hidraciju."
    },
    "Kristali Ca oksalata": {
        "sta_je": "Mikroskopski kristali kalcijum-oksalata u sedimentu urina.",
        "nisko": "Uredan nalaz.",
        "visoko": "Prisustvo kristala može biti povezano sa koncentrovanijim urinom, nižim unosom tečnosti ili ishranom bogatom oksalatima.",
        "uzroci": "Manji unos tečnosti, koncentrovan urin, namirnice bogate oksalatima (npr. spanać, cvekla, orašasti plodovi, čokolada).",
        "resavanje": "Piti dovoljno vode tokom dana, umereno unositi namirnice sa visokim sadržajem oksalata i pratiti nalaz uz savet lekara."
    }
}


def dohvati_detaljno_tumacenje(parametar: str) -> Dict[str, Any]:
    return TUMACENJA_PARAMETARA.get(parametar, {
        "sta_je": "Laboratorijski parametar obuhvaćen vašim izveštajem.",
        "nisko": "Vrednost ispod referentnog opsega – proveriti u odnosu na kliničku sliku i druge parametre.",
        "visoko": "Vrednost iznad referentnog opsega – proveriti u odnosu na kliničku sliku i druge parametre.",
        "uzroci": "Više fizioloških, nutritivnih ili zdravstvenih faktora može uticati na vrednost.",
        "resavanje": "Konsultovati lekara ili biohemičara radi preciznog tumačenja i daljih koraka."
    })
