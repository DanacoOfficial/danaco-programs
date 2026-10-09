---
name: copy-kanaly-testy
description: "Teksty pod kanały i testowanie wariantów na serwerze Danaco — `copy-limity` (limity znaków 47 kanałów: Google Ads RSA i Performance Max, Meta, LinkedIn, X z liczeniem ważonym, Threads, Bluesky, TikTok, YouTube, Pinterest, e-mail temat i preheader, SMS z segmentami GSM-7/UCS-2 i wersją bez ogonków, push, Allegro, OLX, Amazon, Profil Firmy w Google, og:title, App Store i Google Play; pakiet całej kampanii z JSON) oraz `copy-ab` (statystyka testów A/B: wielkość próby i czas testu przed startem, wynik z p-wartością, przedziałem i prawdopodobieństwem bayesowskim, test wielu wariantów z poprawką Holma). Sięgaj po ten skill przy „czy zmieści się w Google Ads”, „limit znaków na Instagramie/LinkedIn/X”, „SMS z polskimi znakami”, „ile segmentów ma SMS”, „temat i preheader”, „tytuł oferty Allegro”, „sprawdź całą kampanię”, „ile ruchu na test A/B”, „czy wariant B wygrał”, „test trzech tematów e-maila”."
---

# copy-kanaly-testy — tekst, który mieści się w kanale, i decyzja oparta na danych

Ten sam przekaz w reklamie Google, w poście na LinkedIn, w SMS-ie i w tytule oferty Allegro to cztery różne
teksty: inne limity, inna widoczna część, inne zakazy i inna miara sukcesu. Ten skill daje dwa narzędzia —
kontrolę limitów kanału i statystykę testu — oraz zasady pisania pod każdy kanał.

## 1. Narzędzia

| Polecenie | Do czego | Przykład |
|---|---|---|
| `copy-limity` | długość, widoczna część, emoji, hasztagi, waga X, segmenty SMS; zakazy formalne platform | `copy-limity --pakiet kampania.json` |
| `copy-ab` | próba i czas testu, wynik A/B, test wielu wariantów | `copy-ab proba --bazowa 3% --mde 20% --ruch 1500` |

Programy: `/danaco-nexus/danaco-programs/tresci/warsztat-copy/program/{limity.py,ab.py}`, limity w
`warsztat-copy/dane/reguly/limity.json` (stan: październik 2026 — platformy zmieniają limity; plik można
aktualizować), statystyka: scipy 1.18. Lokalnie, < 1 s.

**Kiedy NIE ten skill:**
- title i meta description (piksele, nie znaki) → `copy-serp` (skill `copy-seo-badanie`);
- ocena jakości wariantów przed testem → `copy-naglowki`, `rytm` (skill `copy-slogany-naglowki`);
- prawo (raty 0%, „gratis”, oznaczanie reklam, zgody na SMS/e-mail) → `copy-claimy` (skill `copy-prawo-reklamy`);
- dane analityczne kampanii (GA4, Ads) — poza zakresem; tu liczysz na liczbach, które masz.

## 2. `copy-limity` — limity kanałów

### Opcje

| Opcja | Działanie |
|---|---|
| `--lista` | wszystkie 47 kanałów z limitem max i zalecanym |
| `-k KANAŁ --plik plik.txt` | każdy wiersz = osobny tekst (np. 15 nagłówków RSA) |
| `-k KANAŁ --plik post.txt --caly` | cały plik = jeden tekst (post, opis) |
| `-k KANAŁ --tekst "…"` | jeden tekst |
| `--pakiet kampania.json` | `{"kanał": ["tekst", …], …}` — cała kampania naraz |
| `--bez-ogonkow` | zamiana ą→a, „”→"", –→- (SMS w GSM-7) |
| `--json` | wynik maszynowy; kod wyjścia 1 = przekroczony limit |

Liczenie: **grafemy** (emoji z modyfikatorem skóry albo flaga = 1 znak, jak liczą platformy), **X**: link = 23,
emoji i znaki CJK = 2, **SMS**: GSM-7 160 znaków (153 na segment w wiadomości wieloczęściowej; znaki
`^{}[]~|€\` liczą się podwójnie) albo **UCS-2 70 (67)** — jeden znak spoza GSM-7 (ą, ć, ę, ł, ń, ó, ś, ź, ż,
„”, –, emoji) przełącza CAŁY SMS na UCS-2.

### Najważniejsze limity (z `copy-limity --lista`)

| Kanał | Max | Widoczne / zalecane | Uwagi |
|---|---|---|---|
| `google-ads-naglowek` | 30 | — | 3–15 sztuk, bez „!”, bez emoji, bez nadmiaru WERSALIKÓW |
| `google-ads-opis` | 90 | — | 2–4 sztuki |
| `google-ads-sciezka` | 15 | — | 2 pola ścieżki adresu |
| `google-ads-naglowek-dlugi` | 90 | — | Performance Max / display |
| `meta-ads-tekst` | 2200 | 125 | przed „Zobacz więcej” |
| `meta-ads-naglowek` | 255 | 40 | na telefonie ~27 |
| `linkedin-post` | 3000 | 210 | ~140 na telefonie |
| `x-post` | 280 (ważone) | — | Premium dłużej |
| `instagram-opis` | 2200 | 125 | maks. 5 hasztagów (od 19.12.2025, opis i komentarze łącznie) |
| `tiktok-opis` | 4000 | 150 | |
| `youtube-tytul` | 100 | 70 | |
| `email-temat` | 150 | 45 | telefon ~35–45 |
| `email-preheader` | 150 | 90 | 40–100 |
| `sms` | 160 / 70 | — | segmenty GSM-7/UCS-2 |
| `push-tytul` / `push-tresc` | 50 / 150 | 40 / 100 | |
| `allegro-tytul` | 75 | — | |
| `amazon-tytul` | 200 | 80 | zależy od kategorii |
| `google-wizytowka-opis` | 750 | 250 | |
| `app-store-podtytul` / `google-play-krotki` | 30 / 80 | — | |

### Przepis 1. Kontrola całej kampanii jednym poleceniem (sprawdzone 01.10.2026)

```bash
cat > kampania.json <<'EOF'
{"google-ads-naglowek": ["Ekspres do kawy Aroma 3000", "Espresso w 30 sekund", "Cichy ekspres – tylko 39 dB", "Dostawa jutro, 2 lata gwarancji"],
 "google-ads-opis": ["Młynek, spieniacz i 15 barów w jednym. Espresso jak z kawiarni w 30 s. Sprawdź cenę!",
                     "Pracuje ciszej niż rozmowa. Zamów do 15:00 – dostawa jutro. Raty 0% i zwrot do 30 dni."],
 "email-temat": ["Anna, Twoja kawa czeka – -15% do niedzieli"],
 "email-preheader": ["Aroma 3000 z młynkiem i spieniaczem. Kod KAWA15 działa do niedzieli do północy."],
 "sms": ["Kawa i Spolka: -15% na Aroma 3000 do niedzieli. Kod KAWA15. kawa.pl/a3"],
 "allegro-tytul": ["Ekspres ciśnieniowy do kawy Aroma 3000 młynek spieniacz 15 bar 1450 W srebrny"],
 "instagram-opis": ["Poranek bez kolejki po kawę ☕ Aroma 3000 mieli ziarna tuż przed parzeniem i spienia mleko jednym przyciskiem. Sprawdź link w bio! #kawa #espresso #ekspresdokawy"]}
EOF
copy-limity --pakiet kampania.json
```

Wynik: nagłówki RSA 26, 20, 27 i **31/30 PRZEKROCZONY** („Dostawa jutro, 2 lata gwarancji”); opisy 84/90
i 86/90; temat 42, preheader 79; SMS 70 znaków GSM-7, 1 segment; tytuł Allegro **77/75 PRZEKROCZONY**;
Instagram 160 znaków — powyżej zalecanych 125: przed „więcej” widać „Poranek bez kolejki po kawę ☕ Aroma
3000 mieli ziarna tuż przed parzeniem i spienia mleko jednym przyciskiem. Sprawdź link w …”. Kod wyjścia 1.

Poprawki: przekroczony nagłówek rozdziel na dwa (RSA i tak łączy nagłówki): „Dostawa jutro” i „2 lata
gwarancji” — „Dostawa jutro, gwarancja 2 lata” też ma 31 znaków (sprawdzone), a „Dostawa jutro, 2 lata ochrony”
ma 29, ale „ochrona” to nie „gwarancja” (prawnie inna obietnica). Allegro: usuń
„srebrny” do parametrów oferty albo skróć „ciśnieniowy” (tytuł Allegro = słowa, których szukają kupujący:
typ, marka, model, kluczowe cechy; kolor/rozmiar — w parametrach). Instagram: najważniejsze w pierwszych
125 znakach, CTA przed „więcej”. W opisie Google „Raty 0%” — reklama kredytu wymaga informacji z ustawy
o kredycie konsumenckim (`copy-claimy`, skill `copy-prawo-reklamy`).

### Przepis 2. SMS z polskimi znakami — ile to kosztuje (sprawdzone 01.10.2026)

```bash
copy-limity -k sms --tekst "Kawa i Spółka: -15% na Aroma 3000 do niedzieli. Kod KAWA15. Zamów: kawa.pl/a3 Rezygnacja: STOP na 8080"
# PRZEKROCZONY 102 zn. UCS-2, 2 segm. — UCS-2 przez znaki: ó ł — limit spada do 70
copy-limity -k sms --bez-ogonkow --tekst "…ten sam tekst…"
# ok 102 zn. GSM-7, 1 segm.
```

Dwa znaki (ó, ł) podwoiły koszt wysyłki. Decyzja: bez ogonków (GSM-7, 160 znaków) albo z ogonkami i ≤ 70
znaków. Polskie znaki są lepsze dla wizerunku, ale przy dużych wysyłkach różnica kosztu jest dwukrotna.
Zasady SMS: nadawca rozpoznawalny (nazwa marki w polu nadawcy lub na początku), jedna oferta, termin,
kod/link (skrócony, własna domena), informacja o rezygnacji; wysyłka tylko za zgodą (Prawo komunikacji
elektronicznej, art. 398 — skill `copy-prawo-reklamy`).

### Przepis 3. Post na X i emoji

```bash
copy-limity -k x-post --tekst "Nowa Aroma 3000 już jest ☕🔥 Espresso w 30 s, 39 dB ciszy. Sprawdź: https://kawa.pl/aroma-3000-nowosc-2026"
# ok 92/280 (ważone X) — link liczony jako 23, każde emoji jako 2
```

### Przepis 4. 15 nagłówków RSA z pliku

```bash
copy-limity -k google-ads-naglowek --plik rsa.txt
copy-naglowki --plik rsa.txt --typ ads --fraza "ekspres do kawy"     # jakość (skill copy-slogany-naglowki)
```

## 3. Pisanie pod kanał — zasady

### Google Ads (RSA)
- Nagłówki działają w dowolnej kombinacji 3 z 15 — każdy samodzielny, bez powtórzeń treści.
- Role nagłówków: 3–4 z frazą kluczową (dopasowanie do zapytania), 3 korzyści, 2 dowody (liczby, oceny),
  2 oferta (cena, dostawa), 2 CTA, 1–2 marka. Przypinaj (pin) tylko, gdy prawo/marka tego wymaga.
- Opisy: korzyść + dowód + CTA; 80–90 znaków.
- Zakazy formalne: „!” w nagłówku, emoji, nadmierne wersaliki, powtórzona interpunkcja, „kliknij tutaj”.

### Meta (Facebook/Instagram)
- Pierwsze 125 znaków tekstu głównego = hak (ból, korzyść, pytanie); reszta dla zainteresowanych.
- Nagłówek pod grafiką ≤ 40 znaków (na telefonie ~27): oferta albo efekt.
- Tekst na grafice minimalny; obietnice zdrowotne, „przed/po” i finansowe podlegają zasadom Meta i prawu.

### LinkedIn
- Pierwsze ~140–210 znaków decyduje o „…więcej”: konkretna teza, liczba, pytanie do branży.
- Ton ekspercki, „my” jako dowód (case study), akapity 1–2 zdania, 3–5 hasztagów.

### X, Threads, Bluesky
- Jedna myśl, link na końcu, 1–2 hasztagi; liczenie ważone (X) — emoji „kosztują” 2.

### E-mail
- **Temat** 25–50 znaków (kluczowe w pierwszych ~35), **preheader** 40–100 dopowiada temat (nie powtarza
  i nie zaczyna od „Zobacz w przeglądarce”).
- Treść: jeden cel, jedno główne CTA (przycisk), CTA powyżej zgięcia, wersja tekstowa, stopka z danymi
  nadawcy i rezygnacją; personalizacja (imię w wołaczu — skill `copy-slowo`).
- Miara testu: kliknięcia (CTR/CTOR), nie same otwarcia (Apple Mail Privacy Protection zawyża otwarcia).

### SMS i push
- SMS: 1 segment (160 GSM-7 / 70 UCS-2), nadawca, oferta, termin, link, STOP.
- Push: tytuł ≤ 40, treść ≤ 100; konkretna korzyść i czas („Twoja kawa czeka w koszyku — -10% do 20:00”).

### Marketplace (Allegro, Amazon, OLX)
- Tytuł = słowa wyszukiwane przez kupujących: typ + marka + model + kluczowe cechy (+ rozmiar/pojemność),
  bez „SUPER OKAZJA!!!”, bez słów niezwiązanych z produktem; Allegro 75 znaków.
- Opis: korzyści + parametry w punktach + zawartość zestawu + gwarancja (oświadczenie gwarancyjne) + zwroty.

### Profil Firmy w Google (wizytówka)
- Opis firmy do 750 znaków (pierwsze ~250 widać): czym się zajmujesz, dla kogo, gdzie, wyróżnik; bez linków
  i bez cen promocyjnych w opisie; posty (do 1500) z aktualnościami, ofertą i wydarzeniami, zawsze z CTA.

### YouTube i TikTok
- Tytuł: pytanie lub obietnica + słowo, którego szukają ludzie (z `copy-podpowiedzi --zrodla youtube`);
  najważniejsze w pierwszych ~70 znakach; opis: pierwsze ~157 znaków nad „więcej” = streszczenie + link.

### Sklepy z aplikacjami
- App Store: nazwa 30, podtytuł 30 (korzyść), słowa kluczowe 100 (po przecinku, bez spacji, bez powtórzeń
  słów z nazwy), tekst promocyjny 170 (można zmieniać bez aktualizacji); Google Play: tytuł 30, krótki opis 80.

## 3a. Wzorce tekstów z jednego briefu (sprawdzone `copy-limity --pakiet wzorce.json`, 01.10.2026)

Brief: Aroma 3000 — espresso w 30 s, młynek, spieniacz, cicha praca, dostawa jutro. Każdy kanał dostaje
inny kąt i inną długość:

| Kanał | Tekst | Wynik |
|---|---|---|
| `meta-ads-tekst` | „Kawa jak z kawiarni, a Ty w kapciach. Aroma 3000 mieli ziarna i spienia mleko jednym przyciskiem – espresso gotowe w 30 s.” | 122/2200 — cały hak przed „Zobacz więcej” (≤ 125) |
| `meta-ads-naglowek` | „Espresso w 30 s. Dostawa jutro” | 30 (zalecane 40, telefon ~27 — „jutro” może zniknąć) |
| `linkedin-post` | „Policzyliśmy: zespół 10 osób wydaje na kawę na mieście ok. 1200 zł miesięcznie. Ekspres w biurze zwraca się w 3 miesiące – i nikt nie traci 15 minut na kolejkę. Jak to wygląda u Was?” | 182 — mieści się przed „…więcej” (210), kąt B2B: koszt i czas zespołu, pytanie angażujące |
| `push-tytul` / `push-tresc` | „Twoja kawa czeka w koszyku” / „Aroma 3000 jest jeszcze dostępna. Zamów do 20:00 – dostawa jutro.” | 26 / 65 |
| `email-temat` + `email-preheader` | „3 błędy, przez które espresso jest kwaśne” + „Sprawdź temperaturę, mielenie i świeżość ziaren – i jak Aroma 3000 robi to za Ciebie.” | 41 + 85 — temat edukacyjny (ciekawość), preheader dopowiada produkt |
| `google-wizytowka-post` | „Nowość w naszym salonie przy ul. Długiej 5: Aroma 3000 do degustacji. Wpadnij na espresso od poniedziałku do piątku, 9–17.” | 122 — lokalnie, z zaproszeniem |
| `app-store-podtytul` | „Kawa z ekspresu jednym kliknięciem” | **34/30 PRZEKROCZONY** → „Twoja kawa jednym kliknięciem” (29) |
| `youtube-tytul` | „Espresso jak z kawiarni w domu? Test Aroma 3000 (głośność, smak, pianka)” | 72/100 — powyżej 70 widocznych: „…pianka)” może się uciąć; ważne słowa na początku |

Wzorce kątów: **Meta** — emocja i obraz („a Ty w kapciach”), **LinkedIn** — rachunek i pytanie do branży,
**push** — przypomnienie z terminem, **e-mail** — wartość edukacyjna, produkt w drugim kroku,
**wizytówka** — miejsce i zaproszenie, **YouTube** — pytanie + obietnica testu. Ta sama obietnica, różne
wejścia — zgodnie z tym, po co ludzie są w danym kanale.

## 4. `copy-ab` — testy A/B wariantów tekstu

### Tryby

| Tryb | Pytanie | Wejście |
|---|---|---|
| `proba` | ile odsłon/odbiorców na wariant, ile dni? | `--bazowa` (obecna konwersja), `--mde` (minimalny efekt względny), `--alfa` 0,05, `--moc` 0,8, `--warianty`, `--ruch` (dziennie łącznie) |
| `wynik` | czy B jest lepszy od A? | `--a konwersje/odsłony --b konwersje/odsłony` |
| `wiele` | czy któryś z wariantów się różni? który? | `"A:x/n" "B:x/n" "C:x/n"` |

Wynik `wynik`: współczynniki, różnica w punktach procentowych i względnie, 95% przedział ufności różnicy,
test z dwóch proporcji (z, p), **Bayes** P(B > A) z rozkładów Beta(1,1) i **oczekiwana strata** (ile tracisz,
jeśli wybierzesz B, a lepszy był A), werdykt. `wiele`: chi-kwadrat + porównania parami z poprawką Holma.

### Metryki sukcesu tekstu w kanałach (co mierzyć w teście)

| Kanał | Metryka główna tekstu | Typowa baza do `--bazowa` (orientacyjnie, sprawdź własne dane) | Uwagi |
|---|---|---|---|
| Google Ads | CTR, koszt konwersji | CTR 3–8% (wyszukiwarka) | RSA testuj przez warianty reklam, nie pojedyncze nagłówki |
| Meta Ads | CTR linku, koszt wyniku | CTR 0,5–1,5% | tekst + kreacja testowane razem — zmieniaj jedno |
| E-mail | CTR / CTOR (kliknięcia), konwersja | CTR 1–4% | otwarcia zawyżone przez ochronę prywatności poczty |
| SMS | kliknięcia linku, kody rabatowe | 2–8% | koduj warianty różnymi kodami lub linkami |
| Strona (hero, CTA) | konwersja (zapis, koszyk) | 1–5% | test w narzędziu A/B; min. 7 dni |
| Push | otwarcia powiadomienia | 3–10% | pora wysyłki zmienia wynik bardziej niż tekst |
| Marketplace | CTR z listy, konwersja | zależnie od kategorii | tytuł testuj ostrożnie (pozycja w wynikach) |

Bazy z tabeli służą tylko do pierwszego oszacowania próby — do planu testu użyj liczb z panelu klienta.

### Przepis 5. Plan testu tematu e-maila (sprawdzone 01.10.2026)

Baza 40 000 odbiorców, kliknięcia (CTR) 3%, chcesz wykryć poprawę o 20% względnie (3,0% → 3,6%):

```bash
copy-ab proba --bazowa 3% --mde 20% --ruch 1500
# 13 914 odsłon na wariant (27 828 łącznie); przy 1500 dziennie ok. 19 dni
```

Dla e-maila „ruch” to wysyłka: 2 × 13 914 odbiorców w grupach testowych, zwycięzca do reszty — wykonalne
przy bazie ≥ 40 tys. Przy 10 tys. odbiorców testuj mocniejsze różnice (MDE 40–50%) albo metrykę z wyższą
bazą (otwarcia ~22%: `copy-ab proba --bazowa 22% --mde 10% --ruch 4000` → 5 761 na wariant, 7 dni).

### Przepis 6. Odczyt wyniku — wygrana (sprawdzone)

```bash
copy-ab wynik --a 120/2400 --b 151/2380
```

A 5,00%, B 6,35%; różnica +1,34 pp (+26,9%), 95% CI [+0,03; +2,66] pp; z = 2,01, **p = 0,044 → ISTOTNY**;
P(B > A) = **97,7%**, oczekiwana strata przy wyborze B 0,006 pp → „B wygrywa — wdrażaj (jeśli test trwał
pełne tygodnie i osiągnął zaplanowaną próbę)”. Zauważ szerokość przedziału: prawdziwy efekt może być
między +0,03 a +2,66 pp — wygrana pewna co do kierunku, niepewna co do skali.

### Przepis 7. Odczyt wyniku — brak rozstrzygnięcia (sprawdzone)

```bash
copy-ab wynik --a 230/1000 --b 251/1000
```

+2,10 pp (+9,1%), 95% CI [−1,65; +5,84], p = 0,27 → nieistotny; P(B > A) = 86,4% → „brak rozstrzygnięcia —
zbieraj dane do zaplanowanej próby albo testuj mocniejszą zmianę”. 86% to NIE jest wygrana: przy takiej
próbie co siódmy „zwycięzca” byłby fałszywy.

### Przepis 8. Trzy warianty naraz (sprawdzone)

```bash
copy-ab wiele "A:412/5000" "B:468/5000" "C:455/5000"
```

Chi-kwadrat p = 0,12 → brak dowodu różnicy; A vs B: p = 0,048, ale **p(Holm) = 0,144** → nieistotne po
poprawce na wielokrotne porównania. Bez poprawki ogłosiłbyś fałszywą wygraną B. Przy 3+ wariantach
planuj próbę z `--warianty 3` (próba rośnie) i patrz na p(Holm).

### Zasady testowania tekstów

1. **Hipoteza przed testem**: „Nagłówek z liczbą (oszczędź 10 h) zwiększy kliknięcia CTA, bo konkretyzuje
   korzyść” — zmienna, oczekiwany kierunek, metryka.
2. **Jedna różnica albo różne kąty** — testuj kąty komunikacji (korzyść vs ból vs dowód), nie przecinki;
   małe zmiany wymagają ogromnych prób.
3. **Próba z góry** (`copy-ab proba`) i **pełne tygodnie** (min. 7 dni — dni tygodnia różnią się zachowaniem).
4. **Bez podglądania**: nie kończ testu przy pierwszym p < 0,05 — to zawyża fałszywe wygrane kilkukrotnie;
   jeśli musisz monitorować, ustal z góry punkty kontroli i bardziej rygorystyczny próg.
5. **Metryka bliska celowi**: kliknięcie CTA/konwersja > otwarcie; dla reklam CTR i koszt konwersji.
6. **Segmenty**: wynik ogólny może ukrywać różnice (telefon vs komputer); analizuj po teście, nie w trakcie.
7. **Zapisuj wnioski** (co testowano, wynik, CI) — zbiór wygranych kątów to wiedza o klientach marki.
8. **Testy wielu wariantów** z poprawką (Holm) albo test „bandytów” w narzędziu reklamowym — ale wtedy
   nie interpretuj wyniku jak klasycznego A/B.

## 5. Przepis główny: kampania wielokanałowa z jednego briefu

1. Obietnica i dowody z briefu (skill `copywriting`) → kąty (skill `copy-slogany-naglowki`).
2. Teksty kanałów w jednym pliku `kampania.json` (klucze = kanały z `copy-limity --lista`).
3. `copy-limity --pakiet kampania.json` → popraw przekroczenia i widoczną część.
4. `copy-naglowki` (nagłówki RSA, tematy), `copy-ton --warianty` (spójność tonu w kanałach).
5. `copy-claimy` na całości (zakresy: `--kanal social|email|sms`) — oznaczenia, zgody, raty, gratis.
6. Test: dwa najlepsze kąty → `copy-ab proba` (ruch kanału) → test → `copy-ab wynik`.
7. Zwycięski kąt przenieś do pozostałych kanałów; zapisz wnioski.

## 6. Integracja z innymi programami serwera

- `copy-szablon --limity` (skill `copywriting`) — szybka ściąga limitów; `copy-limity` sprawdza teksty.
- `copy-naglowki`, `rytm` — jakość wariantów; `copy-serp` — piksele w Google.
- `copy-claimy` — zgodność; `typografia-pl` — przed publikacją (nie w SMS, gdzie twarde spacje to UCS-2!).
- `odmiana` — personalizacja (wołacz, liczebniki w powiadomieniach).

## 7. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| SMS liczony jako UCS-2 mimo braku ogonków | cudzysłów „”, półpauza –, twarda spacja, emoji | `--bez-ogonkow` zamienia typografię; nie stosuj `typografia-pl` do SMS |
| liczba znaków różni się od panelu platformy | platforma liczy inaczej (bajty, ważenie, link) | ufaj panelowi przy różnicy 1–2 znaków; X — `x-post` |
| limit się zmienił | aktualizacja platformy | popraw `warsztat-copy/dane/reguly/limity.json` |
| `copy-ab proba` daje ogromne liczby | mała konwersja bazowa i mały efekt | większa zmiana (MDE), metryka z wyższą bazą, dłuższy test |
| `copy-ab`: istotne, ale P(B>A) < 95% | małe próby, graniczny wynik | dobierz próbę z planu, nie ogłaszaj wygranej |
| `wiele`: istotne parami, nieistotne chi-kwadrat | brak korekty wielokrotnych porównań | decyduj po p(Holm) |

## 8. Checklista

- [ ] Każdy tekst w limicie kanału; najważniejsze w części widocznej przed „więcej”.
- [ ] Zakazy formalne platform (Google Ads: „!”, emoji, wersaliki).
- [ ] SMS: 1 segment, świadoma decyzja o ogonkach, nadawca, STOP, zgoda.
- [ ] E-mail: temat + preheader razem, CTA powyżej zgięcia, rezygnacja.
- [ ] Test: hipoteza, metryka, próba z `copy-ab proba`, pełne tygodnie, bez podglądania.
- [ ] Wynik: p, przedział, P(B > A), oczekiwana strata; przy 3+ wariantach p(Holm).

## 9. Licencje

regex (Apache-2.0 / PSF), scipy i numpy (BSD); limity platform zebrane z dokumentacji publicznych (stan
październik 2026) — orientacyjne.
