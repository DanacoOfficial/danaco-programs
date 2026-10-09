---
name: copy-slowo
description: "Warsztat słowa copywritera po polsku na serwerze Danaco — dobór słowa, które sprzedaje: `synonimy` (Słowosieć 4.2 + Wikisłownik + tezaurus, synonimy w formie pasującej do zdania, z częstością, rejestrem i emocją, wyrazy węższe zamiast ogólników), `kolokacje` (z czym słowo łączy się w polszczyźnie: przymiotniki, czasowniki, dopełnienia z korpusu 1 mld słów, frazeologia z Wikisłownika, zdania-przykłady), `odmiana` (nazwy produktów, kategorii i firm przez przypadki, liczebniki „5 produktów”, wołacz „Pani Anno”) i `python-copy` (biblioteka do własnych skryptów). Sięgaj po ten skill przy „znajdź synonim”, „to słowo się powtarza”, „mocniejszy przymiotnik”, „jak opisać smak/zapach/fakturę”, „co się robi z ofertą”, „odmień nazwę produktu”, „5 produkt czy produktów”, „wołacz w mailu”, „szablon opisu z odmianą nazw”."
---

# copy-slowo — warsztat słowa: synonimy, kolokacje, odmiana

Tekst reklamowy wygrywa słowem: konkretnym zamiast ogólnego, częstym zamiast książkowego, naturalnie
połączonym zamiast „przetłumaczonego”, poprawnie odmienionym zamiast „ekspres Aroma 3000 (nieodmieniony)”.
Ten skill to instrukcja **kompetencji**, nie tylko poleceń: jak w trzech krokach (znaczenie → połączenie →
forma) dobrać słowo, które klient zrozumie, poczuje i zapamięta — i jak to sprawdzić narzędziami serwera.

## 1. Narzędzia i kiedy po które sięgać

| Polecenie | Pytanie, na które odpowiada | Przykład |
|---|---|---|
| `synonimy` | „Jakim słowem to zastąpić?” — synonimy, bliskoznaczne, silniejsze/słabsze, antonimy, węższe (konkret), szersze; w formie z tekstu | `synonimy szybkiego` |
| `kolokacje` | „Z czym to słowo się łączy?” — przymiotniki, czasowniki, dopełnienia, przysłówki, frazeologia, prawdziwe zdania | `kolokacje kawy -w przym` |
| `odmiana` | „Jak to odmienić?” — fraza przez 7 przypadków i 2 liczby, liczebniki, wołacz | `odmiana "ekspres do kawy"` |
| `python-copy` | „Jak to zautomatyzować?” — te same funkcje w Pythonie (szablony, feedy) | `python-copy skrypt.py` |

Wszystkie działają lokalnie (tekst klienta nie wychodzi z serwera), bez kluczy API, w ułamku sekundy
(`synonimy` ~0,3 s, `kolokacje` ~0,1 s, `odmiana` ~0,3 s).

**Kiedy NIE ten skill:**
- rymy, rytm, slogany → skill `copy-slogany-naglowki` (`rymy`, `rytm`, `copy-naglowki`);
- redakcja całego tekstu (powtórzenia, styl urzędowy, czytelność, ton) → skill `copy-redakcja`;
- pisownia i interpunkcja → `copy-sprawdz` / `languagetool`;
- frazy, o które pytają klienci w Google → skill `copy-seo-badanie` (`copy-podpowiedzi`);
- metodyka całego tekstu (brief, AIDA, PAS) → skill `copywriting`.

## 2. Ścieżki, dane, licencje

- Program: `/danaco-nexus/danaco-programs/tresci/warsztat-copy/program/` (`synonimy.py`, `kolokacje.py`, `odmiana_cli.py`,
  biblioteka `copylib/`), środowisko `…/warsztat-copy/srodowisko` (uv, Python 3.12, morfeusz2 1.99.15,
  wordfreq 3.1.1), nakładki w `/danaco-nexus/danaco-programs/bin`.
- Dane (`/danaco-nexus/danaco-programs/tresci/warsztat-copy/dane`, tylko do odczytu):
  - `kolokacje.sqlite` (353 MB) — 3,22 mln kolokacji z 1,06 mld słów korpusu **FineWeb-2** (polski internet,
    plik `pol_Latn/train/000_00000.parquet`, licencja ODC-BY 1.0), miara logDice, tabele `lemat` i `forma`
    (frekwencje);
  - `korpus-probka.txt.gz` (88 MB) — ~350 tys. akapitów do konkordancji (zdania z danym słowem);
  - `wikislownik.sqlite` (76 MB) — 122 396 haseł polskiego **Wikisłownika** (CC BY-SA 3.0): kolokacje,
    związki frazeologiczne, synonimy, antonimy, IPA, kwalifikatory;
  - `leksykon.sqlite` (8 MB) — z **Słowosieci 4.2**: 10 991 jednostek z adnotacją emocji plWordNet-emo
    i 108 011 z kwalifikatorem rejestru (pot., książk., specj., urz., daw., posp., wulg.).
- Słowosieć 4.2 (synsety, relacje): `/danaco-nexus/danaco-programs/tresci/tekst-pl/dane/slowosiec-4.2.sqlite`
  (licencja plWordNet — dopuszcza użycie komercyjne). Tezaurus OpenOffice: `/usr/share/mythes/th_pl_PL_v2.*` (LGPL).
- Częstości słów: **wordfreq** (pl, lista „large”, skala Zipfa). Morfologia: **Morfeusz 2** ze słownikiem SGJP (BSD).
- Budowa danych (do odtworzenia): `program/budowa/{korpus_kolokacje.py,slowniki.py,rymy_slownik.py}`.

**Skala Zipfa (wordfreq)** — wszędzie, gdzie widzisz „zipf”: 7 = „i, w”; 6 = „dom, czas”; 5 = „kawa,
oferta”; 4 = „ekspres, rabat”; 3 = „aromatyczny” (słowo znane, ale rzadsze); < 3 = rzadkie, < 2 = bardzo
rzadkie/specjalistyczne. W tekstach dla szerokiego odbiorcy celuj w słowa z Zipf ≥ 3,5; słowa < 3 dawaj
tylko świadomie (branżowe, luksusowe, dla efektu).

## 3. `synonimy` — zamiennik, konkret, siła słowa

### Opcje

| Opcja | Działanie |
|---|---|
| `SŁOWO` | dowolna forma; gdy nie jest formą podstawową, synonimy wracają **w tej samej formie** |
| `--forma F` | wymuś formę wzorcową (np. podajesz lemat, a chcesz formę z tekstu) |
| `--pos rzecz\|czas\|przym\|przysł` | tylko jedna część mowy (słowa wieloznaczne: „dobry”, „lekko”) |
| `--min-zipf N` | odrzuć wyrazy rzadsze niż N (domyślnie 2,0; dla B2C daj 3) |
| `--bez-rejestru "książk.,specj.,daw."` | odrzuć wyrazy z tymi kwalifikatorami |
| `--wezsze` / `--szersze` | wyrazy węższe (hiponimy: konkret) / szersze (hiperonimy) |
| `--limit N`, `--json` | długość list / wynik maszynowy |

Wynik jest pogrupowany **znaczeniami** Słowosieci (z definicją i przykładem) — to najważniejsza cecha:
synonim pasuje do znaczenia, nie do słowa. Przy każdym wyrazie znaczniki: `[pot.]`, `[książk.]` (rejestr
występujący w ≥ 60% znaczeń słowa), `[+0.5]` (emocja −1…+1 z plWordNet-emo), `[rzadkie]` (Zipf < 3).

### Przepis 1. Zamiennik powtórzonego słowa — w formie z tekstu (sprawdzone 01.10.2026)

Zdanie: „Szybki serwis to podstawa. Dzięki szybkiej diagnozie…” — „szybki” dwa razy.

```bash
synonimy szybkiej --limit 8
```

Wynik (fragment): znaczenie 2 „taki, który trwa krótko” → synonimy **prędkiej (prędki)**; bliskie: szybko,
raz-dwa, prędko, **sprawnej (sprawny) [+0.68]**; tezaurus: żywej, **błyskawicznej (błyskawiczny) [+0.5]**,
natychmiastowej, ekspresowej. Program sam odmienił synonimy do formy „szybkiej” (D./C./Ms. lp. ż.).

Wybór copywritera: „Szybki serwis to podstawa. Dzięki **błyskawicznej** diagnozie…” — nie „prędkiej”
(rzadkie, archaiczne w reklamie) ani „żywej” (inne znaczenie). Kryteria wyboru, w tej kolejności:
1. **znaczenie** (definicja przy znaczeniu Słowosieci),
2. **siła i emocja** (błyskawiczny > szybki > sprawny; znacznik emocji),
3. **częstość** (Zipf: klient musi znać słowo),
4. **rejestr** (pot. w B2B ryzykowne, książk. w B2C sztywne),
5. **kolokacja** — sprawdź, czy połączenie istnieje: `kolokacje diagnoza -w przym`.

### Przepis 2. Konkret zamiast ogólnika: wyrazy węższe

Ogólniki („oferta”, „produkt”, „rozwiązanie”, „usługa”) to najczęstsza wada tekstów sprzedażowych.
`--wezsze` podaje hiponimy — nazwy konkretnych rodzajów:

```bash
synonimy oferta --wezsze --limit 8
# węższe: program, działanie, okazja, karta, menu, oferta handlowa, jadłospis…
synonimy napój --wezsze --limit 15
synonimy obuwie --wezsze
```

Zasada: **nazwij rzecz, którą klient może zobaczyć**. „Nasza oferta” → „Menu degustacyjne na 6 dań”;
„produkty do pielęgnacji” → „krem nawilżający, serum z witaminą C, tonik”. Węższe wyrazy pokazują,
w jakie konkrety rozpisać ogólnik; liczby i nazwy dopisujesz z briefu.

### Przepis 3. Mocniejsze słowo zamiast „bardzo”

„Bardzo” jest osłabiaczem (copy-styl go wskaże). Zamiast „bardzo dobry” — jedno silniejsze słowo:

```bash
synonimy "bardzo dobry"
# tezaurus: świetny [+1.0], idealny [+1.0], wspaniały [+1.0], doskonały [+1.0], imponujący, perfekcyjny…
synonimy duży --limit 10
# tezaurus: wielki, ogromny [+0.33], spory, znaczący [+1.0], potężny [+0.67], znaczny, gigantyczny, kolosalny
```

Uwaga prawna: „idealny”, „perfekcyjny”, „najlepszy” to claimy — sprawdź `copy-claimy` (skill
`copy-prawo-reklamy`). Mocne słowo musi mieć pokrycie w produkcie.

### Przepis 4. Ton: ten sam sens, inny rejestr

```bash
synonimy tani --pos przym --limit 10        # niedrogi; antonimy: drogi, kosztowny
synonimy pieniądz --limit 10                # Wikisłownik: kasa, hajs [posp.], forsa [pot.], szmal [posp.];
                                            # tezaurus: kapitał, finanse, środek płatniczy…
synonimy kupić --bez-rejestru "pot.,posp."  # synonimy: sprawić, nabyć, zakupić
```

Mapa decyzji: B2C swobodnie → dopuszczalne `pot.` (kasa, forsa), B2B i finanse → neutralne (środki,
kapitał), luksus → wyrazy rzadsze, ale nie urzędowe („nabyć” tak, „dokonać zakupu” nigdy). Uwaga na formę
wejściową: `synonimy pieniądze` (liczba mnoga) zwróci synonimy w lm. („kasy”, „hajsy”) — przy rzeczownikach
niepoliczalnych podawaj formę podstawową.
„Tani” w reklamie bywa odbierany jako „kiepski” — słownik wskazuje dwa znaczenia (niska cena / niska
wartość, przykład „tanie komplementy”). Bezpieczniej: „niedrogi”, „w dobrej cenie”, konkretna kwota.

### Przepis 5. Antonimy do kontrastu (schemat „zamiast X — Y”)

```bash
synonimy skomplikowany --limit 6   # antonimy: nieskomplikowany; Wikisłownik: prosty, jednolity
synonimy hałaśliwy --limit 6       # antonimy: cichy [+0.25]
```

Nagłówki kontrastowe działają, bo pokazują przejście z bólu do korzyści: „Zamiast hałaśliwego kompresora
— cichy szept: 39 dB”. Antonimy podpowiadają oś kontrastu, a konkret (39 dB) robi resztę.

## 4. `kolokacje` — słowa, które do siebie pasują

### Jak czytać wynik

Każdy wiersz: `wyraz (logDice; n)`. **logDice** (0–14) mierzy siłę związku niezależnie od częstości:
> 7 silna kolokacja (typowe połączenie), 5–7 typowe, < 4 luźne. **n** — liczba wystąpień w korpusie
(≈1 mld słów). Pod listą „np.:” — najczęstsza forma połączenia w korpusie. Wzorce:

| `-w` | Grupy wyniku | Do czego w tekście |
|---|---|---|
| `przym` | przymiotniki przed i po rzeczowniku | cechy produktu, opisy sensoryczne |
| `czas` | czasowniki + słowo jako dopełnienie | CTA, korzyści („oszczędzić czas”) |
| `dop` | rzeczownik + dopełniacz (w obie strony) | nazwy i frazy („filiżanka kawy”) |
| `przysł` | przysłówki z przymiotnikiem/czasownikiem | intensyfikacja („świeżo palona”) |
| `rzecz` (dla przymiotnika/czasownika) | rzeczowniki, z którymi łączy się dany przymiotnik/czasownik | „bezpłatny” → parking, konsultacja, wycena |

Do tego **Wikisłownik**: kolokacje (z hasła) i **związki frazeologiczne** — materiał na grę słów.

### Przepis 6. Opis sensoryczny produktu (sprawdzone 01.10.2026)

```bash
kolokacje kawy -w przym --limit 12
```

Wynik (fragment): przed rzeczownikiem — **poranny (8,5; 1772), aromatyczny (8,1), pyszny (7,8), zielony,
zmielony, mocny (6,9), gorący, palony, mielony, ulubiony**; po rzeczowniku — **ziarnisty (8,4),
rozpuszczalny (8,2), zbożowy, mielony, mrożony, bezkofeinowy, parzony**; Wikisłownik: czarna kawa, poranna
kawa, kawa z ekspresu, pić kawę, pójść na kawę; frazeologia: „wyłożyć kawę na ławę”.

Jak z tego zrobić tekst:
1. **Przymiotniki pozycji „przed”** opisują doświadczenie (poranna, aromatyczna, mocna) — to materiał
   na nagłówek i lead („Twoja poranna, mocna kawa — w 30 sekund”).
2. **Przymiotniki „po”** to kategorie (kawa ziarnista, rozpuszczalna) — to materiał na nazwy kategorii,
   filtry sklepu i frazy SEO („kawa ziarnista” jest kategorią, „ziarnista kawa” brzmi jak opis).
3. **Frazeologia** daje grę słów do hasła: „Wykładamy kawę na ławę: 100% arabiki, palona w czwartek”.
   Sprawdź, czy frazeologizm jest pozytywny i zrozumiały (definicje: `synonimy` albo Wikisłownik).

To samo dla innych kategorii — wynik prawdziwy z tego serwera:
- `kolokacje krem -w przym` → nawilżający (8,0 / 9,5 po), regenerujący, odżywczy, przeciwzmarszczkowy, lekki,
  gęsty, delikatny; po: ochronny, przeciwsłoneczny, pielęgnacyjny; Wikisłownik: krem na noc, z kwasem hialuronowym;
- `kolokacje buty -w przym` → wygodne (7,5; 3145), skórzane, damskie, sportowe, modne, eleganckie;
  po: sportowe (8,2), trekkingowe, narciarskie, biegowe, robocze.

**Wniosek copywriterski z `buty`:** „wygodne” to najsilniejszy przymiotnik oceniający przed rzeczownikiem
— klienci piszą o wygodzie. Nagłówek kategorii, który mówi o wygodzie konkretem („wkładka 8 mm z pianki
memory”), trafia w język klientów.

### Przepis 7. Czasowniki do CTA i korzyści

```bash
kolokacje oferta -w czas --limit 10
# stanowić (8,2), sprawdzić (8,2; 9715), skorzystać (7,3), znaleźć, przygotować, porównać, zobaczyć, wybrać
kolokacje czas -w czas --limit 10
# spędzać (7,6), przyjść, spędzić, nadejść, zaoszczędzić (6,1; 4950), oszczędzać, skrócić, poświęcić
kolokacje problem -w czas --limit 8
# mieć (8,4), rozwiązać (8,3), rozwiązywać, pojawiać się, powodować
```

- CTA brzmi naturalnie, gdy używa czasownika, który **naprawdę łączy się** z rzeczownikiem: „Sprawdź
  ofertę” (8,2) i „Skorzystaj z oferty” (7,3) są naturalne; „Odkryj ofertę” jest rzadsze — może być
  świeższe, ale niech to będzie decyzja, nie przypadek.
- Korzyść czasowa: „zaoszczędź czas” (6,1) jest typowe; „odzyskaj czas” mniej — czasem właśnie dlatego
  lepsze w nagłówku (zaskoczenie przy zachowaniu sensu).
- Ból klienta: „rozwiązać problem” (8,3) — język klienta; w PAS opisz problem jego słowami.

### Przepis 8. Jak ludzie piszą o produkcie — konkordancje

```bash
kolokacje "pachnie jak" --konkordancja 10
kolokacje "świeżo palon" --konkordancja 15
kolokacje "\bwygodn\w+ but" --konkordancja 10     # wyrażenie regularne
```

Wynik to zdania z polskiego internetu (opinie, blogi, sklepy), np. „kanapa wygląda i **pachnie jak** nowa”,
„Koperek **pachnie jak** lato”. Szukasz tu:
- **metafor klientów** („pachnie jak lato”) — gotowy kierunek dla hasła,
- **słów oceny** w opiniach (cichy, solidny, lekki) — materiał na sekcję korzyści,
- **naturalnego szyku** („świeżo palona kawa”, nie „kawa palona świeżo”).

Nie kopiuj zdań — to materiał badawczy (prawa autorów). Próbka to ~350 tys. akapitów; rzadkie frazy mogą
nie dać trafień.

### Przepis 9. Czy połączenie jest naturalne? (kontrola kalki)

Masz w tekście „dedykowany opiekun”, „adresować potrzeby”, „robić różnicę”? Sprawdź, czy polszczyzna
tak mówi:

```bash
kolokacje potrzeba -w czas --limit 15     # zaspokoić (8,1), zaspokajać, odpowiadać (6,6), spełniać (6,2) — „adresować” brak
kolokacje opiekun -w przym --limit 10
```

Jeśli połączenia nie ma albo ma niski logDice, a słownik podaje inne — to kalka. Zastąp połączeniem z listy.

### Przepis 10. Rzeczowniki do przymiotnika (co jest „bezpłatne”?)

```bash
kolokacje bezpłatny -w rzecz --limit 10
# parking (9,5), parkowanie, konsultacja (8,4), wycena (8,1), dostęp, porada, szkolenie…
```

Lista pokazuje, z czym klienci łączą słowo — „bezpłatna wycena”, „bezpłatna konsultacja” to oczekiwane
frazy w usługach. Pamiętaj: „bezpłatny/gratis” ma twarde zasady prawne (skill `copy-prawo-reklamy`).

## 5. `odmiana` — nazwy w każdym przypadku

### Opcje

| Opcja | Działanie |
|---|---|
| `"FRAZA"` | tabela 7 przypadków, lp. i lm. |
| `-p PRZYPADEK` | jedna forma: `mian/m`, `dop/d`, `cel/c`, `bier/b`, `narz/n`, `miejsc/ms`, `wol/w` (albo nom…voc) |
| `--lp` / `--lm` | tylko liczba pojedyncza / mnoga |
| `--liczba N` / `--liczby 1,2,5` | fraza z liczebnikiem |
| `--plik frazy.txt` | wiele fraz (jedna w wierszu), z `-p` i `--json` |

### Przepis 11. Odmiana nazwy produktu i kategorii (sprawdzone 01.10.2026)

```bash
odmiana "ekspres do kawy"
```

```
  M.  ekspres do kawy     ekspresy do kawy
  D.  ekspresu do kawy    ekspresów do kawy
  C.  ekspresowi do kawy  ekspresom do kawy
  B.  ekspres do kawy     ekspresy do kawy
  N.  ekspresem do kawy   ekspresami do kawy
  Ms. ekspresie do kawy   ekspresach do kawy
  W.  ekspresie do kawy   ekspresy do kawy
```

Narzędzie wybiera właściwy homonim („ekspresu” — urządzenie, nie „ekspresa” — pociąg/posłaniec) i zostawia
dopełnienie („do kawy”) bez zmian. Inne sprawdzone: „nowa kolekcja jesienna” → D. „nowej kolekcji jesiennej”;
„świeżo palona kawa” → B. „świeżo paloną kawę”; „Biuro Rachunkowe Nowak” → N. „Biurem Rachunkowym Nowak”
(nazwisko po nazwie pospolitej zostaje).

### Przepis 12. Marka i nazwa obca w zdaniu

```bash
odmiana "ekspres Aroma 3000" -p narz
# ekspresem Aroma 3000   (uwaga: bez odmiany — marka/nazwa obca: Aroma)
```

Zasada redakcyjna: **przed nazwą obcą postaw rzeczownik pospolity** i odmieniaj jego („z ekspresem Aroma
3000”, „w aplikacji Fakturownia”, „na platformie Shopify”). Nazwy marek, które się utarły w odmianie
(„w Lidlu”, „Samsunga”), odmieniaj zgodnie ze zwyczajem; nazwy, których odmiana brzmiałaby niezręcznie
albo zmieniałaby znak towarowy, zostaw w mianowniku po rzeczowniku pospolitym. Odmiana nazw firm:
„spółka Kawa i Spółka” → „w spółce Kawa i Spółka”.

### Przepis 13. Liczebniki w koszyku, ofercie i e-mailu

```bash
odmiana "nowy produkt" --liczby 1,2,5,12,22,25
# 1 nowy produkt / 2 nowe produkty / 5 nowych produktów / 12 nowych produktów / 22 nowe produkty / 25 nowych produktów
odmiana "zadowolony klient" --liczby 1,2,5,22
# 1 zadowolony klient / 2 zadowolonych klientów / 5 zadowolonych klientów / 22 zadowolonych klientów
odmiana "litr" --liczba 2,5
# 2,5 litra
```

Reguła (do kodu szablonów): 1 → M. lp.; końcówka 2–4 (poza 12–14) → M. lm. (męskoosobowe:
D. lm. „2 klientów”, też poprawnie „dwóch klientów”/„dwaj klienci”); pozostałe (0, 5–21, 25…) → D. lm.;
ułamki → D. lp. („2,5 litra”, „1,5 kg”). W dynamicznym tekście („Masz 3 produkty w koszyku”) użyj
`python-copy` (przepis 16) zamiast „produkt(y/ów)”.

### Przepis 14. Wołacz w e-mailu i personalizacji

```bash
odmiana "Anna" -p wol                  # Anno
odmiana "Pan Tomasz" -p wol            # Panie Tomaszu   (dop.: Pana Tomasza, cel.: Panu Tomaszowi)
odmiana "Pani Katarzyna" -p wol        # Pani Katarzyno
odmiana "Pani profesor Nowak" -p dop   # Pani profesor Nowak (tytuł i nazwisko męskie przy kobiecie — nieodmienne)
odmiana "klient indywidualny" -p wol   # kliencie indywidualny
```

Po tytule osoby (pan, pani, doktor, profesor, dyrektor, mecenas…) program odmienia też imię i nazwisko
(dopowiedzenie). Wołacz nazwiska („Panie Nowaku”) jest poprawny, ale w korespondencji brzmi sztywno —
lepiej „Panie Tomaszu” albo „Szanowny Panie”.

W zwrocie grzecznościowym z „Pan/Pani” imię stoi w wołaczu: „Szanowna Pani Anno”, „Drogi Panie Tomaszu”.
W luźnym tonie („Cześć, Anna!”) mianownik jest potoczny, ale coraz częstszy — decyzja zależy od karty tonu
marki. Pola z imieniem w systemie mailingowym: przygotuj kolumnę `imie_wolacz` skryptem (przepis 16) —
nie wpisuj „Pani Anna” mianownikiem w formalnej korespondencji.

### Przepis 15. Lista kategorii sklepu w miejscowniku (okruszki, nagłówki „w kategorii…”)

```bash
printf 'buty trekkingowe\nkurtka puchowa\nplecak turystyczny\n' > kategorie.txt
odmiana --plik kategorie.txt -p ms --json
```

## 6. `python-copy` — szablony z poprawną polszczyzną

### Przepis 16. Generator opisów z odmianą (sprawdzone 01.10.2026)

```python
# python-copy opisy.py
from copylib.odmiana import odmien_fraze, z_liczebnikiem, dopasuj_forme
produkty = [("ekspres do kawy", 3), ("młynek ręczny", 5), ("dzbanek do mleka", 1)]
for nazwa, sztuk in produkty:
    print(f"Zostało {z_liczebnikiem(sztuk, 'ostatnia sztuka')}. Zamów {odmien_fraze(nazwa, 'acc')[0]} "
          f"z dostawą jutro — o {odmien_fraze(nazwa, 'loc')[0]} piszą: „cichy i solidny”.")
```

Wynik (sprawdzony): „Zostało 3 ostatnie sztuki. Zamów ekspres do kawy z dostawą jutro — o ekspresie do kawy
piszą…”, „Zostało 5 ostatnich sztuk…”, „Zostało 1 ostatnia sztuka…”. Rzeczowniki są poprawne, ale
**orzeczenie też zależy od liczebnika**: „Została 1 sztuka”, „Zostały 3 sztuki”, „Zostało 5 sztuk”.
W szablonie wybierz czasownik tą samą regułą:

```python
def forma_czasownika(n, jeden, dwa_cztery, piec):      # ("Została", "Zostały", "Zostało")
    n = int(n)
    if n == 1: return jeden
    if n % 10 in (2, 3, 4) and n % 100 not in (12, 13, 14): return dwa_cztery
    return piec
print(forma_czasownika(3, "Została", "Zostały", "Zostało"), z_liczebnikiem(3, "ostatnia sztuka"))  # Zostały 3 ostatnie sztuki
```

Funkcje biblioteki `copylib`:
- `odmien_fraze(fraza, przypadek, liczba=None)` → (tekst, uwagi); przypadki `nom gen dat acc inst loc voc`;
- `z_liczebnikiem(n, fraza)` → „5 nowych produktów”;
- `dopasuj_forme(lemat, forma_wzorcowa)` → np. `dopasuj_forme("błyskawiczny", "szybkiego")` → „błyskawicznego”;
- `copylib.wspolne`: `zdania(t)`, `slowa(t)`, `lemat(forma)`, `zipf(slowo)`, `baza("kolokacje.sqlite")`;
- `copylib.fonetyka`: `liczba_sylab`, `akcent`, `klucz_rymu`, `podzial_na_sylaby` (używa ich skill
  `copy-slogany-naglowki`).

### Przepis 17. Zapytanie SQL do bazy kolokacji (własne zestawienia)

```bash
python-copy -c "
from copylib.wspolne import baza
db = baza('kolokacje.sqlite')
for r in db.execute(\"SELECT w1, n, logdice FROM kolokacja WHERE w2='smak' AND wzorzec='przym+rzecz' AND n>=200 ORDER BY logdice DESC LIMIT 15\"):
    print(r)"
```

Wynik (sprawdzony): słodki (2192; 8,24), niepowtarzalny (7,83), gorzki, wyrazisty (7,63), wyjątkowy,
intensywny, delikatny, kwaśny — paleta przymiotników smaku od najsilniej związanych.

Tabele: `kolokacja(w1, w2, wzorzec, n, logdice, forma)`, `lemat(lemat, n)`, `forma(forma, n)`, `info`.
Wzorce: `przym+rzecz`, `rzecz+przym`, `rzecz+rzecz(dop.)`, `czas+rzecz`, `czas+przysł`, `przysł+przym`,
`przysł+czas`. Frekwencja lematu z `lemat` pozwala porównać popularność słów w polskim internecie
(np. „wygodny” vs „komfortowy”).

## 7. Metoda: dobór słowa w trzech krokach

1. **Znaczenie** (`synonimy`): czy słowo znaczy dokładnie to, co obiecujesz? Czy ma pułapkę drugiego
   znaczenia („tani”, „wygodny” o człowieku = leniwy)?
2. **Połączenie** (`kolokacje`): czy polszczyzna łączy je z resztą zdania? Silna kolokacja = tekst
   „płynie”; brak kolokacji = kalka albo celowa świeżość (ma być decyzją).
3. **Forma** (`odmiana`): czy odmiana i liczba są poprawne, szczególnie w szablonach i nazwach?

Dodatkowe kryteria (w razie remisu):
- **częstość** — dla B2C wygrywa słowo częstsze (Zipf ≥ 3,5);
- **długość** — krótsze słowo czyta się szybciej (czytelnosc liczy słowa 4+ sylabowe jako trudne);
- **zmysłowość** — przymiotniki doświadczenia (aromatyczna, chrupiąca, cicha) mocniejsze niż oceny
  (świetna, wyjątkowa);
- **czasownik** zamiast rzeczownika odczasownikowego (zamiast „realizacja zamówienia” → „wyślemy”);
- **emocja** — znacznik `[+0.5]` z plWordNet-emo pomaga wybrać ciepłe słowo w ciepłym tonie, ale nie
  przesadzaj w tekstach eksperckich.

### Słowa, które w polskiej reklamie się zużyły (zamień konkretem)

| Zużyte | Co zrobić (narzędzie) |
|---|---|
| kompleksowy, kompleksowo | wymień 3 elementy zakresu (`synonimy usługa --wezsze`) |
| innowacyjny, nowoczesny | fakt: rok, patent, pierwszy w PL (z dowodem) |
| profesjonalny, wysokiej jakości | dowód: lata, liczba klientów, norma, materiał |
| szeroki wachlarz/gama | liczba pozycji, kategorie |
| wyjątkowy, unikalny | czym konkretnie się różni (`kolokacje` cechy) |
| rozwiązanie | nazwa produktu albo efekt |
| dedykowany | przeznaczony dla, osobny, własny |

`copy-styl` (skill `copy-redakcja`) wykrywa je automatycznie i odsyła tutaj po zamiennik.

## 8. Integracja z innymi programami serwera

- **Redakcja**: `copy-styl tekst.txt` → lista powtórzeń z lematem → `synonimy LEMAT --forma FORMA_Z_TEKSTU`
  → zamiana → `copy-styl` ponownie (ocena powinna wzrosnąć).
- **Czytelność**: `czytelnosc tekst.txt --zdania` → słowa trudne/rzadkie → `synonimy SŁOWO --min-zipf 3.5`.
- **Slogany**: `kolokacje` (frazeologia, cechy) → warianty → `rymy`, `rytm` (skill `copy-slogany-naglowki`).
- **SEO**: `copy-podpowiedzi "fraza"` daje słowa klientów; `kolokacje` pokazuje, jak je naturalnie wpleść;
  `odmiana` — wariant frazy w przypadkach (Google rozumie odmianę, ale tytuły i H1 pisz w formie, której
  ludzie szukają).
- **Słowosieć wprost**: `python-tekst-pl` (pakiet `wn`) — relacje, których `synonimy` nie pokazuje
  (meronimia, role), skill `narzedzia-tekstu-pl`.
- **Tezaurus osobno**: `tezaurus SŁOWO` (sam mythes).
- **Generowanie wariantów lokalnym modelem PL**: `bielik` (skill `bielik`) — potem sprawdzaj słowa tym skillem.

## 9. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `brak synonimów dla „…”` | forma nieznana, nazwa własna, literówka | podaj formę podstawową; `--min-zipf 0` |
| synonim „nie pasuje” | inne znaczenie | czytaj definicję znaczenia; użyj `--pos` |
| synonim bez formy w nawiasie | wyraz wielowyrazowy z tezaurusa albo brak formy w SGJP | odmień ręcznie `odmiana "…" -p …` |
| `kolokacje` miesza znaczenia (rabaty kwiatowe) | ta sama forma dwóch słów (rabat/rabata) | podaj formę podstawową (`kolokacje rabat`) — wtedy tylko ten lemat |
| dziwne czasowniki w kolokacjach | homonimia form w korpusie | filtr usuwa „widma”; ignoruj wyrazy z małym n |
| `odmiana` zostawia słowo bez zmian | marka/nazwa obca/nieznana | rzeczownik pospolity przed nazwą |
| zła odmiana homonimu („zamek”) | wybrany homonim o częstszej formie D. lp. | podaj frazę z określeniem („zamek błyskawiczny” → D. „zamku błyskawicznego”) i sprawdź wynik |
| `brak danych: …sqlite` | brak dostępu do `/danaco-nexus/danaco-programs/tresci/warsztat-copy/dane` | uprawnienia/ścieżka; zmienna `WARSZTAT_COPY` |

## 10. Checklista słowa

- [ ] Każdy ogólnik zamieniony na konkret (węższe wyrazy, liczby, nazwy).
- [ ] Brak powtórzeń treściowych w oknie ~25 słów (poza świadomym powtórzeniem frazy SEO lub marki).
- [ ] Słowa znane odbiorcy (Zipf ≥ 3–3,5 dla B2C), rejestr zgodny z tonem.
- [ ] Połączenia wyrazowe naturalne (kolokacje), bez kalk („dedykowany”, „adresować”).
- [ ] Nazwy produktów i kategorii poprawnie odmienione; marki obce po rzeczowniku pospolitym.
- [ ] Liczebniki zgodne („2 produkty”, „5 produktów”), wołacz w formalnych zwrotach.
- [ ] Mocne słowa (idealny, najlepszy) sprawdzone prawnie (`copy-claimy`).

## 11. Licencje i atrybucja

- Słowosieć (plWordNet) 4.2 — licencja plWordNet (wzorowana na WordNet; użycie komercyjne dozwolone),
  CLARIN-PL. plWordNet-emo — część Słowosieci.
- Wikisłownik — CC BY-SA 3.0 (oraz GFDL): przy publikowaniu fragmentów danych (definicji, przykładów)
  podaj źródło; w samych tekstach reklamowych korzystasz z wiedzy o języku, nie z utworu.
- FineWeb-2 — ODC-BY 1.0 (HuggingFaceFW); baza zawiera statystyki (liczby, pary słów) i próbkę akapitów do
  analizy — nie przenoś akapitów do tekstów.
- Morfeusz 2 + SGJP — BSD-2-Clause; wordfreq — Apache-2.0 (dane CC BY-SA 4.0); mythes-pl — LGPL-2.1.
