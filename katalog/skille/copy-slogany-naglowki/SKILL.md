---
name: copy-slogany-naglowki
description: "Warsztat sloganów, haseł i nagłówków po polsku (i angielsku) na serwerze Danaco — od kąta komunikacji przez dziesiątki wariantów do zwycięzcy testu. Narzędzia: `rymy` (rymy dokładne, męskie, przybliżone i asonanse z fonetyki i akcentu, 228 tys. słów; angielskie z CMUdict), `rytm` (sylaby, akcenty, metrum, aliteracje, rymy wewnętrzne, symetria członów, ocena zapamiętywalności 0–100), `copy-naglowki` (ranking wariantów nagłówków hero, SEO, Google Ads, tematów e-maili i tytułów: długość pod kanał, 4U, korzyść, konkret, „Ty”, jasność, brzmienie, fraza, ostrzeżenia prawne, podobieństwo wariantów). Sięgaj po ten skill przy „wymyśl slogan”, „hasło kampanii”, „nagłówek hero”, „H1 strony głównej”, „temat newslettera”, „nagłówki do Google Ads”, „claim pod logo”, „rym do…”, „który nagłówek lepszy”, „czy to dobrze brzmi”, „tagline marki”."
---

# copy-slogany-naglowki — slogany, hasła i nagłówki, które się czyta i pamięta

Nagłówek czyta 5 razy więcej osób niż resztę tekstu; slogan marki żyje latami. To dwa różne zadania:
**nagłówek** ma zatrzymać i obiecać korzyść (tu i teraz), **slogan** ma być zapamiętany i kojarzony z marką
(przez lata). Ten skill prowadzi oba procesy krok po kroku i daje trzy narzędzia do mierzenia tego,
co dotąd oceniało się „na ucho”: rymu, rytmu i siły nagłówka.

## 1. Narzędzia

| Polecenie | Do czego | Przykład |
|---|---|---|
| `rymy` | rymy PL (dokładne, męskie, przybliżone, asonanse) od najczęstszych słów; EN z CMUdict | `rymy kawa`, `rymy price --en` |
| `rytm` | sylaby z akcentem, metrum, aliteracje, rymy, symetria, ocena 0–100, ranking | `rytm --plik slogany.txt --sortuj` |
| `copy-naglowki` | ranking nagłówków pod kanał: 4U, korzyść, konkret, „Ty”, jasność, brzmienie, fraza, uwagi | `copy-naglowki --plik warianty.txt --typ hero --fraza "…"` |

Program: `/danaco-nexus/danaco-programs/tresci/warsztat-copy/program/{rymy.py,rytm.py,naglowki.py}`, fonetyka
`copylib/fonetyka.py`, słownik rymów `dane/rymy.sqlite` (228 165 słów z wordfreq z kluczami rymu
i klasą Morfeusza), angielski: `pronouncing` (CMUdict). Wszystko lokalnie, < 1 s.

**Kiedy NIE ten skill:**
- dobór pojedynczego słowa, synonimy, kolokacje, odmiana → `copy-slowo`;
- redakcja tekstu ciągłego (lead, opis, sekcje) → `copy-redakcja`;
- limity znaków platform → `copy-limity` (skill `copy-kanaly-testy`); title w pikselach → `copy-serp`;
- statystyka testu A/B → `copy-ab` (skill `copy-kanaly-testy`);
- prawna ocena claimu („najlepszy”, „nr 1”) → `copy-claimy` (skill `copy-prawo-reklamy`).

## 2. Slogan, tagline, hasło kampanii, nagłówek — czym się różnią

| Rodzaj | Zadanie | Długość | Przykład kierunku |
|---|---|---|---|
| **Slogan / tagline marki** | pozycjonowanie, zapamiętanie na lata, stoi przy logo | 2–6 słów, ≤ 12 sylab | „Mocna kawa, dobra sprawa” |
| **Hasło kampanii** | jedna idea kampanii (sezon, premiera) | 3–8 słów | „Jesień smakuje lepiej z Aromą” |
| **Nagłówek hero (H1)** | powiedzieć, co dostaję i dlaczego teraz | 4–12 słów, 25–70 znaków | „Espresso jak z kawiarni w 30 sekund” |
| **Podtytuł hero** | dopowiedzieć: dla kogo, jak, dowód | 1–2 zdania, ≤ 160 znaków | „Młynek, spieniacz i 15 barów w jednym. 2 lata gwarancji.” |
| **Nagłówek sekcji (H2)** | korzyść konkretnej sekcji | 3–8 słów | „Cicho jak szept: 39 dB” |
| **Temat e-maila** | otwarcie wiadomości | 25–50 znaków (telefon ~35–45 widać) | „Anna, Twoja kawa czeka – -15% do niedzieli” |
| **Nagłówek Google Ads** | dopasowanie do zapytania + wyróżnik | ≤ 30 znaków, 3–15 sztuk | „Cichy ekspres do biura” |

Slogan ocenia się przede wszystkim **brzmieniem i prostotą** (`rytm`), nagłówek — **korzyścią,
konkretem i dopasowaniem do kanału** (`copy-naglowki`). Oba muszą przejść `copy-claimy`.

## 3. Proces: od briefu do zwycięzcy (przepis główny)

1. **Brief w jednym zdaniu**: dla kogo, jaki problem, jaka obietnica, jaki dowód. Bez tego nie piszesz.
2. **Kąty komunikacji** (wypisz 5–8): korzyść główna, ból/problem, wynik liczbowy, szybkość/łatwość,
   status/emocja, dowód społeczny, nowość, przeciwnik („zamiast…”), ciekawość, oszczędność.
3. **Warianty**: 3–5 na kąt (20–40 łącznie). Generuj sam albo lokalnym modelem (`bielik`), potem filtruj.
   Zapisz w pliku, jeden w wierszu (`warianty.txt`).
4. **Selekcja nagłówków**: `copy-naglowki --plik warianty.txt --typ hero --fraza "…"` — odrzuć dolną połowę,
   popraw te z uwagami (frazes, słowa rzadkie, brak konkretu).
5. **Szlif brzmienia** (zwłaszcza slogany): `rytm --plik finalisci.txt --sortuj`; szukaj rymów
   (`rymy`), synonimów o lepszej liczbie sylab (`synonimy`, skill `copy-slowo`).
6. **Kontrole**: `copy-claimy` (prawo), `copy-limity`/`copy-serp` (miejsce), `copy-ton` (ton marki).
7. **Test**: 2–4 finalistów różnych kątów (copy-naglowki ostrzega, gdy warianty są zbyt podobne) →
   `copy-ab proba` (ile ruchu) → test → `copy-ab wynik`.

## 4. `copy-naglowki` — ranking wariantów

### Opcje

| Opcja | Działanie |
|---|---|
| `"wariant" …` / `--plik plik.txt` | warianty (plik: jeden w wierszu, `#` = komentarz) |
| `--typ hero\|seo\|ads\|email\|social\|produkt\|slogan` | idealna i maksymalna długość dla kanału (hero 25–70/100, seo 40–60/65, ads 20–30/30, email 25–50/70, social 40–90/150, produkt 40–75/120, slogan 12–40/60) |
| `--fraza "…"` | fraza kluczowa: punkty za obecność i miejsce w pierwszych 40% nagłówka |
| `--en`, `--json` | angielski / wynik maszynowy |

**Składniki oceny** (suma → 0–100, kary za clickbait, wersaliki, „!!”): długość 15, korzyść 15, konkret 15,
odbiorca („Ty”, tryb rozkazujący) 10, pilność 8, wyjątkowość 8, słowa mocy 8, jasność 11 (kary za słowa
rzadkie, bardzo długie, frazesy z listy `copy-styl`), brzmienie 10 (metrum i środki z `rytm`), fraza 10.
Dodatkowo 4U: Useful, Urgent, Unique, Ultra-specific.

### Przepis 1. Nagłówek hero usługi (sprawdzone 01.10.2026)

```bash
copy-naglowki "Księgowość bez stresu dla firm z Krakowa" \
  "Oszczędź 10 godzin miesięcznie na księgowości" \
  "Biuro rachunkowe Kraków – rozliczamy VAT i ZUS za Ciebie" \
  "Kompleksowe usługi księgowe na najwyższym poziomie" --fraza "biuro rachunkowe"
```

Wynik: 1. [66] „Biuro rachunkowe Kraków – rozliczamy VAT i ZUS za Ciebie” (fraza na początku, konkret
VAT/ZUS, „za Ciebie” = korzyść, „Ty”); 2. [53] „Oszczędź 10 godzin miesięcznie…” (liczba, tryb rozkazujący,
brak frazy); 3. [41] „Księgowość bez stresu…”; 4. [24] „Kompleksowe usługi księgowe na najwyższym poziomie”
(uwaga: frazes „kompleksowe”, „na najwyższym poziomie”).

Czytanie wyniku jak copywriter: zwycięzca łączy frazę SEO z korzyścią; drugi wariant ma najmocniejszą
obietnicę liczbową, ale bez frazy — **połącz**: „Biuro rachunkowe w Krakowie: oszczędź 10 godzin
miesięcznie na papierach”. Wpisz nową wersję i oceń ponownie. Liczba „10 godzin” musi mieć pokrycie
(średnia z danych klientów) — inaczej to claim wprowadzający w błąd.

### Przepis 2. Tematy e-maili (sprawdzone 01.10.2026)

```bash
copy-naglowki --plik tematy.txt --typ email
```

Wynik: 1. [62] „Anna, Twoja kawa czeka – -15% do niedzieli” (personalizacja, termin, liczba);
2. [53] „Ostatni dzień darmowej dostawy!!!” (uwagi: claim „darmowej”, więcej niż jeden wykrzyknik, słowa
spamowe — ryzyko filtra); 3. [46] „3 sposoby na espresso jak z kawiarni” (wartość, liczba);
4. [35] „Czy Twój ekspres potrzebuje odkamieniania?” (słowo rzadkie „odkamieniania”); 5. [25] „Nowości
w sklepie” (nic konkretnego); 6. [23] „NIE UWIERZYSZ, co zrobiliśmy z kawą” (clickbait, wersaliki).

Zasady tematu e-maila: kluczowa treść w pierwszych ~35 znakach (telefon), jeden wykrzyknik maks., bez
WERSALIKÓW i „$$$”, preheader dopowiada temat (nie powtarza) — sprawdź oba: `copy-limity -k email-temat`,
`-k email-preheader`. Test A/B tematów: miarą jest otwarcie albo lepiej kliknięcie (otwarcia zawyża
ochrona prywatności poczty Apple).

### Przepis 3. Nagłówki Google Ads (RSA)

```bash
copy-naglowki --plik ads.txt --typ ads --fraza "ekspres"
copy-limity -k google-ads-naglowek --plik ads.txt
```

Ranking (sprawdzone): „Darmowa dostawa jutro” [44], „Espresso w 30 sekund” [43], „Cichy ekspres do biura”
[43], „Ekspres Aroma 3000” [42], „Kawa jak z kawiarni w domu” [36]. W RSA Google łączy nagłówki
losowo — każdy musi działać samodzielnie i nie powtarzać innego. Zestaw 15 nagłówków ułóż z ról:
3–4 z frazą kluczową, 3 korzyści, 2 dowody (liczby, oceny), 2 oferta/cena, 2 CTA, 1–2 marka.
Google Ads nie przyjmie wykrzyknika w nagłówku ani nadmiaru wersalików (copy-limity to wskaże).

### Przepis 4. Czy warianty testują różne kąty?

`copy-naglowki` wypisuje pary „zbyt podobne (≥ 0,6)”. Test „Kawa jak z kawiarni” vs „Kawa jak
z kawiarni w domu” niczego nie nauczy. Testuj **kąty**: korzyść vs ból vs dowód vs ciekawość.

## 4a. Przykład pełny: sekcja hero produktu od wariantów do decyzji (sprawdzone 01.10.2026)

Brief: ekspres Aroma 3000 dla osób pracujących z domu; obietnica: kawa jak z kawiarni bez wychodzenia;
dowody: 30 s do espresso, 39 dB, 15 barów, młynek. Fraza SEO: „ekspres do kawy”. Osiem wariantów z różnych
kątów (szybkość, cisza, oszczędność, wygoda, emocja, nowość) w `hero.txt`:

```bash
copy-naglowki --plik hero.txt --typ hero --fraza "ekspres do kawy"
```

Ranking: 1. [64] „Cichy ekspres do kawy – 39 dB, czyli ciszej niż rozmowa” (fraza na początku, konkret
liczbowy, porównanie do codziennego doświadczenia); 2. [52] „Oszczędź 1200 zł rocznie na kawie na mieście”
(liczba + imperatyw, brak frazy); 3. [48] „Espresso jak z kawiarni w 30 sekund”; 4. [42] „Koniec z kolejką
po kawę. Ekspres Aroma 3000”; 5. [37] „Ekspres do kawy, który mieli ziarna tuż przed parzeniem” (słowo
rzadkie „parzeniem”); 6. [35] „Twoja poranna kawa bez wychodzenia z domu”; 7. [25] „Kawa, która budzi zmysły”
(ładne, ale bez konkretu — to materiał na slogan, nie H1); 8. [16] „Innowacyjny ekspres najwyższej jakości”
(dwa frazesy).

Decyzja i budowa sekcji:
- **H1** = zwycięzca (fraza + konkret): „Cichy ekspres do kawy – 39 dB, czyli ciszej niż rozmowa”;
- **podtytuł** = drugi kąt (oszczędność) + dowód: „Espresso w 30 sekund, młynek i 15 barów. Policz:
  1200 zł rocznie zostaje w Twojej kieszeni.” (kwotę policz z danych: 2 kawy × 22 dni × 12 mies. × cena);
- **CTA** = czasownik z kolokacji (`kolokacje oferta -w czas`): „Sprawdź cenę” / „Zamów z dostawą jutro”;
- **dowód pod CTA**: ocena i liczba opinii (z informacją o weryfikacji opinii — skill `copy-prawo-reklamy`);
- **test A/B**: H1 „cisza” vs H1 „oszczędność” (różne kąty) → `copy-ab proba --bazowa 2.5% --mde 15%`.

Tak samo pracujesz z hasłem kampanii — tylko zamiast `copy-naglowki` główną miarą jest `rytm`, a kąty
są bardziej emocjonalne niż informacyjne.

### Bank kątów do burzy wariantów (wypisz po 3–5 na kąt)

| Kąt | Pytanie do briefu | Szkielet nagłówka |
|---|---|---|
| Wynik | jaki mierzalny efekt? | „[Efekt liczbowy] w [czas]” |
| Ból | czego klient ma dość? | „Koniec z [ból]. [Rozwiązanie]” |
| Łatwość | ile wysiłku to zajmuje? | „[Efekt] jednym [kliknięciem/przyciskiem]” |
| Oszczędność | ile zaoszczędzi (czas, pieniądze)? | „Oszczędź [kwota/czas] na [czynność]” |
| Dowód | kto już korzysta, jakie oceny? | „[Liczba] [klientów] [robi X] z [marka]” |
| Porównanie | z czym klient porównuje? | „[Cecha] jak [punkt odniesienia], [przewaga]” |
| Tożsamość | kim chce być klient? | „Dla tych, którzy [wartość]” |
| Ciekawość | co go zaskoczy? | „Dlaczego [nieoczywisty fakt]?” |
| Pilność (prawdziwa) | czy jest termin? | „[Oferta] do [data]” (`copy-claimy`!) |

## 5. `rytm` — brzmienie sloganu

### Jak czytać wynik

```
„Mocna kawa, dobra sprawa” — ocena 99/100 (krótkość 30/30, rytm 30/30, brzmienie 24/25, symetria 15/15)
   sylaby: MOC-na | KA-wa | DOB-ra | SPRA-wa   [4 słów, 8 sylab, 24 znaków]
   wzór: XxXxXxXx  metrum: trochej (regularność 1.0)
   człony: Mocna kawa (4) / dobra sprawa (4)  ← rym między członami
   rym: kawa, sprawa | asonans: Mocna, dobra
```

- **sylaby** — WIELKIE = akcentowana (polski akcent pada na przedostatnią sylabę; jednosylabowe przyimki,
  spójniki i „się” są nieakcentowane — klityki);
- **wzór** — X akcent, x bez akcentu; **metrum** — najlepiej pasująca stopa: trochej (Xx — najbardziej
  „polski”, naturalny dla haseł), jamb (xX), daktyl (Xxx), amfibrach (xXx), anapest (xxX), z regularnością 0–1;
- **człony** — części rozdzielone przecinkiem/myślnikiem z liczbą sylab (symetria = równe człony);
- **środki** — aliteracja (ten sam dźwięk na początku słów treściowych), rym (wewnętrzny i między członami),
  asonans (te same samogłoski od akcentu), powtórzenie.
- **ocena** — krótkość (30), rytm (30), brzmienie (25), symetria (15), opcjonalnie marka (+5 z `--marka`).

### Przepis 5. Ranking wariantów sloganu (sprawdzone 01.10.2026)

```bash
rytm "Smak, który zostaje" "Zostaje w pamięci smak" "Smak zostaje na dłużej" "Mały łyk, wielki smak" --sortuj
```

Wynik: „Zostaje w pamięci smak” 63 (trochej, regularność 0,86, brak środków brzmieniowych); „Mały łyk,
wielki smak” 60 (symetria 3/3 sylaby, ale zderzenie akcentów ŁYK|WIEL — XxXXxX); „Smak zostaje na dłużej” 57;
„Smak, który zostaje” 50. Żaden nie ma rymu ani aliteracji — to sygnał, żeby popracować brzmieniem:

```bash
rymy smak --rodzaj dokladne meskie --limit 12
# dokładne: jak, tak, brak, znak, szlak, ptak, wszak…; męskie: jednak, atak, plecak, kurczak…
```

Kierunki sprawdzone narzędziem: „Mały łyk, a jaki smak” → 66 (trochej, regularność 1,0 — wstawione
„a” usunęło zderzenie akcentów ŁYK|WIEL), „Kawa, która koi” → 73 (trochej + aliteracja k-k-k). Wybór finalny
to decyzja kreatywna; narzędzia pokazują, co działa brzmieniowo, i oszczędzają ślepe uliczki.

### Przepis 6. Slogan z marką

```bash
rytm "Aroma – kawa jak poema" --marka Aroma
rymy aroma --rodzaj dokladne przyblizone asonanse --limit 15
```

Wynik: 61/100, „marka: jest”, brak rymu (Aroma = -oma, poema = -ema — to tylko asonans po akcencie).
`rymy aroma` (sprawdzone) → dokładne: dwoma, wieloma, kilkoma, znajoma, świadoma, paroma; przybliżone: ona,
strona, ochrona, zielona — kierunek „Aroma znajoma od rana”? Oceń `rytm`, zanim pokochasz.
Słowa rymujące się z marką dają najsilniejszy efekt pamięciowy („Mocna kawa…”), ale nie wymuszaj rymu
kosztem sensu. Sprawdź też, czy marka stoi w miejscu akcentowanym (na początku albo na końcu frazy).

### Przepis 7. Angielski slogan

```bash
rytm "Taste the feeling" "Just do it" --en
rymy fun --en --limit 8      # one, done, run, sun, won…
rymy price --en              # nice, ice, advice, twice, device, slice…
```

CMUdict podaje akcent (1 główny, 2 poboczny); jednosylabowe słowa funkcyjne (the, of, to) są nieakcentowane.

## 6. `rymy` — rymy i asonanse

| Rodzaj (`--rodzaj`) | Co to jest | Przykład dla „kawa” (sprawdzone) |
|---|---|---|
| `dokladne` | identyczne brzmienie od samogłoski akcentowanej | prawa, sprawa, ustawa, ciekawa, zabawa, wystawa, sława, trawa |
| `meskie` | ostatnia sylaba (otwarta: ze spółgłoską) | dwa, słowa, nowa, mowa, głowa, budowa |
| `przyblizone` | te same samogłoski, podobne klasy spółgłosek | nasza, klasa, kasa, baza, prasa |
| `asonanse` | te same samogłoski od akcentu | została, świata, taka, lata, miasta, prawda |

Opcje: `--klasa rzecz|przym|czas|przysł` (rym między różnymi częściami mowy brzmi lepiej niż
gramatyczny „-anie/-anie”), `--sylaby N`, `--min-zipf` (domyślnie 2,5 — słowa znane), `--limit`,
`--nazwy` (imiona, miasta), `--obce` (słowa nieznane słownikowi), `--wulgarne` (domyślnie pomijane), `--json`.
Fraza: rym liczony do ostatniego słowa (`rymy "smak lata"`).

Przykłady (sprawdzone 01.10.2026): `rymy cena --rodzaj dokladne --min-zipf 2` → scena, ocena, domena,
arena, antena, syrena, higiena; `rymy zdrowie` → głowie, powie, połowie, rozmowie; `rymy oszczędzasz` →
spędzasz.

### Przepis 8. Rym, który niesie sens

Najlepsze rymy reklamowe łączą **dwie strony obietnicy**: problem–rozwiązanie, cena–jakość, produkt–efekt.

```bash
rymy cena --rodzaj dokladne --min-zipf 2 --limit 20     # ocena! → „Niska cena, wysoka ocena”
rymy zdrowie --rodzaj dokladne --limit 20               # głowie → „Zdrowie zaczyna się w głowie”
```

Sprawdź potem: `rytm "Niska cena, wysoka ocena"` → 77/100: rym cena–ocena między członami (brzmienie 20/25),
ale człony 4 i 6 sylab (symetria 5/15) i daktyl 0,75. Wariant „Niska cena, świetna ocena” → 82/100
(człony 4/5, brzmienie 24/25) — krótsze słowo w drugim członie poprawiło symetrię.
Na koniec `copy-claimy` („wysoka ocena” wymaga źródła oceny — skill `copy-prawo-reklamy`).

## 7. Techniki sloganu i nagłówka (z narzędziem do każdej)

| Technika | Przykład kierunku | Narzędzie |
|---|---|---|
| Rym | „Mocna kawa, dobra sprawa” | `rymy`, `rytm` (rym między członami) |
| Aliteracja | „Kawa, która koi” | `rytm` (aliteracja), `synonimy` (słowa na tę samą głoskę) |
| Paralelizm (równe człony) | „Mały łyk, wielki smak” | `rytm` (symetria, sylaby członów) |
| Antyteza | „Zamiast hałasu — cisza 39 dB” | `synonimy` (antonimy) |
| Gra frazeologizmem | „Wykładamy kawę na ławę” | `kolokacje SŁOWO --frazeologia` |
| Liczba i konkret | „Espresso w 30 sekund” | `copy-naglowki` (Ultra-specific) |
| Pytanie | „Ile kosztuje Cię papierologia?” | `copy-podpowiedzi` (pytania klientów) |
| Imperatyw z korzyścią | „Oszczędź 10 godzin miesięcznie” | `copy-naglowki` (odbiorca, korzyść) |
| Formuła „jak” | „Jak parzyć espresso jak barista” | `copy-podpowiedzi` (zapytania „jak”) |
| Ciekawość (nie clickbait) | „Sekret kremowej pianki? Temperatura.” | `copy-naglowki` (kara za clickbait) |
| 4U | Useful + Urgent + Unique + Ultra-specific | `copy-naglowki` (flagi 4U) |

**Zasady rzemiosła:**
- slogan marki: 2–6 słów, ≤ 12 sylab, trochej albo równe człony, jeden środek brzmieniowy wystarczy;
- nagłówek: korzyść > cecha; liczba > przymiotnik; „Ty” > „my”; konkret > superlatyw;
- najważniejsze słowa na początku (skanowanie wzrokiem, obcinanie w SERP i na telefonie);
- jedna myśl na nagłówek; podtytuł dopowiada dowód;
- nie powtarzaj w H1 tego, co mówi logo; nie zaczynaj od nazwy firmy, chyba że to fraza, której szukają;
- gra słów tylko, gdy zrozumiała w 1 sekundę i nie zaciemnia oferty;
- czytaj na głos — `rytm` pokaże, gdzie się potkniesz (XX = zderzenie akcentów).

## 8. Polska prozodia w pigułce (żeby rozumieć wyniki `rytm` i `rymy`)

- **Akcent**: przedostatnia sylaba (pa-MIĘ-ci, KA-wa). Wyjątki normatywne: czas przeszły 1. i 2. os. lm.
  (zro-BI-li-śmy), tryb przypuszczający (zro-BI-li-by-śmy), część wyrazów z -yka/-ika (ma-te-MA-ty-ka;
  potocznie ma-te-ma-TY-ka). Narzędzie stosuje wyjątki czasownikowe; -yka w wersji potocznej.
- **Klityki**: jednosylabowe przyimki, spójniki, „się”, krótkie zaimki (mi, ci, go) — bez akcentu.
- **Sylaby**: liczba sylab = liczba samogłosek (ą, ę też), ale „i” przed samogłoską po spółgłosce tylko
  zmiękcza (sia-no: 2 sylaby; ka-wiar-nia: 3).
- **Rym dokładny** liczy się od samogłoski akcentowanej: kawa → -awa (żeński); dom → -om (męski).
  Rym ortograficzny ≠ fonetyczny: „rzeka–mleka”? r/ż — tak (ż-eka/ml-eka, rym dokładny od „e”); „chleb–sklep”
  rymują się dzięki ubezdźwięcznieniu (-ep).
- **Trochej** (Xx Xx) to naturalny rytm polszczyzny (akcent paroksytoniczny) — dlatego hasła trochaiczne
  brzmią „gładko”.

## 9. Integracja z innymi programami serwera

- `synonimy` (copy-slowo) — słowo o innej liczbie sylab, by wyrównać rytm albo zdobyć aliterację.
- `kolokacje --frazeologia` — frazeologizmy do gry słów.
- `copy-podpowiedzi` (copy-seo-badanie) — pytania i słowa klientów do nagłówków typu „jak”/„dlaczego”.
- `copy-ton` (copy-redakcja) — czy wariant brzmi w tonie marki (`--warianty`, `--cel`).
- `copy-claimy` (copy-prawo-reklamy) — każdy finalista.
- `copy-limity`, `copy-serp` (copy-kanaly-testy, copy-seo-badanie) — miejsce w kanale.
- `copy-ab` (copy-kanaly-testy) — próba i wynik testu.
- `bielik` / `bielik-minitron` (skill `bielik`) — lokalny model PL do burzy wariantów (potem filtr tym skillem).
- `copy-szablon 4u` / `aida` (skill `copywriting`) — formuły i szkielety.

## 10. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `rymy` zwraca mało wyników | słowo rzadkie albo nietypowa końcówka | `--rodzaj przyblizone asonanse`, `--min-zipf 1.5` |
| rymy „gramatyczne” (-anie/-anie) | ta sama końcówka fleksyjna | `--klasa` innej części mowy |
| akcent w złym miejscu | wyraz obcy/wyjątek (-yka) | traktuj wzór orientacyjnie; czytaj na głos |
| `rytm` symetria 0 przy „Kawa, która…” | przecinek przed „który” liczony jako granica członu | oceniaj symetrię tylko dla sloganów dwuczłonowych |
| wysoki wynik `copy-naglowki`, ale słaby sens | heurystyka liczy cechy, nie rozumie oferty | ranking to filtr, decyzja i test należą do Ciebie |
| „brak frazy” mimo frazy w odmianie | dopasowanie po rdzeniu (pierwsze litery) | zostaw frazę w formie, której ludzie szukają |
| uwaga „claim do sprawdzenia” | superlatyw/gratis/eko | `copy-claimy --tekst "…"` |

## 11. Checklista finalisty

- [ ] Jedna obietnica, zrozumiała w 1 sekundę; korzyść albo konkret (liczba, nazwa).
- [ ] Długość pod kanał (`--typ`), na telefonie widać najważniejsze słowa.
- [ ] Slogan: 2–6 słów, regularny rytm (trochej/równe człony), co najmniej jeden środek brzmieniowy.
- [ ] Bez frazesów, wersalików, „!!”, clickbaitu.
- [ ] Fraza kluczowa (gdy SEO/Ads) na początku.
- [ ] Ton zgodny z marką (`copy-ton --warianty`).
- [ ] Claimy z pokryciem (`copy-claimy`).
- [ ] 2–4 warianty różnych kątów do testu (`copy-ab proba`).

## 12. Licencje

Słownik rymów z list wordfreq (Apache-2.0, dane CC BY-SA 4.0) i Morfeusza 2 (BSD); CMUdict (BSD-2-Clause)
przez pronouncing (BSD); pyphen (LGPL/GPL/MPL — wzorce dzielenia); kod warsztatu — na potrzeby Danaco.
