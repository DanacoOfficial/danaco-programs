---
name: bielik
description: Bielik 11B v3.0 Instruct — polski model językowy (GGUF Q4_K_M, llama.cpp na CPU) do lokalnego copywritingu bez chmury i bez klucza API — hasła reklamowe, nagłówki, krótkie opisy produktów po polsku, ok. 6–7 tokenów/s. Sięgaj po ten skill, gdy potrzebny jest szkic tekstu marketingowego po polsku offline (np. gdy model w chmurze jest niedostępny albo treść nie może opuścić serwera) — nie do długich, wieloakapitowych tekstów (zbyt wolno na CPU) i nie zamiast finalnej redakcji człowieka.
---

# bielik — lokalny model językowy PL (llama.cpp, CPU)

## 1. Do czego służy i mocne strony

Bielik to polski model językowy (SpeakLeash/Politechnika Wrocławska), tu w wariancie **11B v3.0
Instruct**, skwantyzowany do formatu GGUF **Q4_K_M** (4-bitowa kwantyzacja, kompromis
jakość/rozmiar) i uruchamiany przez `llama.cpp` **w pełni lokalnie na CPU** — zero zależności od
sieci, zero kosztu API, dane zapytania nigdy nie opuszczają serwera. Wrapper `bielik` ukrywa całą
złożoność `llama-completion` za jednym argumentem: treścią zapytania.

**Mocne strony:**
- **Naprawdę lokalny, offline model po polsku** — gdy chmura jest niedostępna albo treść zapytania
  (np. dane klienta w briefie) nie może trafić do zewnętrznego API, to jedyna opcja tej klasy na
  tym serwerze.
- **Jedna komenda, gotowy format czatu** — wrapper sam buduje prompt w formacie ChatML
  (`<|im_start|>system/user/assistant`), agent podaje tylko treść pytania, nie musi znać formatu
  promptu tego konkretnego modelu.
- **W pełni konfigurowalny przez zmienne środowiskowe** (`BIELIK_SYSTEM`, `BIELIK_WATKI`,
  `BIELIK_TOKENY`, `BIELIK_LOG`) bez modyfikowania samego wrappera.
- **Jakość wystarczająca na szkic/wariant do dalszej redakcji** — w testach dał gotowe do użycia (po
  ewentualnej korekcie) hasła reklamowe i opisy produktowe po polsku, poprawne gramatycznie.

**Kiedy NIE używać i czym zastąpić:**
- **Długie, wieloakapitowe teksty** (artykuł blogowy, dłuższy opis) — przy ~6,8 tokenu/s (zmierzone
  w tej sesji) tekst na 1000 słów zajmowałby **kilkanaście minut** samej generacji; do tego lepszy
  jest model w chmurze, jeśli treść może tam trafić.
- **Zadanie, gdzie dostępny jest model w chmurze bez ograniczeń poufności** — rejestr programu wprost
  zaznacza: Bielik jest „ciężki (7 GB RAM, kilkanaście s–minut): tylko pojedynczo, gdy model w
  chmurze jest niedostępny” — nie jest to domyślny, pierwszy wybór do copywritingu na tym serwerze.
- **Zadania niejęzykowe** (kod, liczby, dane strukturalne) — to model konwersacyjny ogólnego
  przeznaczenia po polsku, nie wyspecjalizowany w żadnej z tych dziedzin.
- **Wiele równoległych zapytań naraz** — jeden proces `llama-completion` zajmuje znaczną część
  dostępnych wątków CPU (16 z 32 w testach) i kilka GB RAM; na współdzielonym serwerze zawsze
  pojedynczo, nigdy równolegle z innym ciężkim procesem.

## 2. Uruchamianie na serwerze Nexusa

Polecenie: `/danaco/programy/bin/bielik`, model **Bielik-11B-v3.0-Instruct.Q4_K_M.gguf** w
`/danaco/programy/modele/tekst/bielik-11b-v3-instruct-gguf/`, silnik
`/danaco/programy/kod/llama-cpp/program/src/build/bin/llama-completion`. Zmienne sterujące (z
wartościami domyślnymi w komentarzu wrappera): `BIELIK_SYSTEM` (prompt systemowy, domyślnie
neutralny asystent), `BIELIK_WATKI` (liczba wątków, domyślnie 16), `BIELIK_TOKENY` (limit długości
odpowiedzi, domyślnie 400), `BIELIK_LOG=1` (pełny dziennik `llama.cpp` na stderr, w tym metryki
wydajności — przepis 4). Dodatkowe argumenty `llama-completion` (np. `--temp`) można dopisać **po**
treści zapytania — przekazywane są wprost do silnika.

## 3. Warunki pracy agenta (piaskownica)

Katalog roboczy zadania do zapisu, `/danaco/programy` do odczytu (stamtąd model, ok. 7 GB pliku
GGUF), `/usr`/`/etc` tylko do odczytu, sieć wyłącznie przez pośrednika — bez znaczenia, model
działa w pełni lokalnie, zero zapytań sieciowych. **Tylko CPU** — potwierdzone w logu
(`BIELIK_LOG=1`, przepis 4): `n_threads = 16 (n_threads_batch = 16) / 32`, pełny zestaw rozszerzeń
CPU (AVX512, FMA, itd.) wykorzystywanych przez `llama.cpp` do przyspieszenia obliczeń macierzowych
bez GPU. Limity `run_program`: domyślnie 600 s — **pierwsze wywołanie w sesji może się do tego
limitu zbliżyć** (zmierzone w tej sesji: 136 s na samo załadowanie modelu z zimnego cache dysku plus
krótką generację, przepis 1); kolejne wywołania w krótkim odstępie czasu są znacznie szybsze dzięki
cache stronicowania systemu operacyjnego (przepis 3: 24 s zamiast 136 s). **Zawsze** uruchamiaj
przez `flock /danaco/cache/blokady/ciezki-proces.lock nice -n 19 ionice -c3 timeout 300
bielik ...` — to jeden z najcięższych pojedynczych procesów tej partii skilli pod względem RAM (ok.
7 GB modelu wczytanego do pamięci).

## 4. Przegląd opcji istotnych w praktyce

**`bielik "TREŚĆ ZAPYTANIA" [dodatkowe opcje llama-completion]`** — jedyny argument pozycyjny to
treść zapytania w cudzysłowie (żeby powłoka nie rozbiła wielowyrazowego tekstu). Zmienne
środowiskowe (ustawiane przez `env ZMIENNA=wartość bielik ...` albo `export` przed wywołaniem):

| Zmienna | Znaczenie | Domyślnie |
|---|---|---|
| `BIELIK_SYSTEM` | prompt systemowy (ton, rola modelu) | neutralny asystent PL |
| `BIELIK_WATKI` | liczba wątków CPU | 16 |
| `BIELIK_TOKENY` | maks. długość odpowiedzi w tokenach | 400 |
| `BIELIK_LOG` | `1` = pełny dziennik `llama.cpp` na stderr | wyłączony |

`bielik --help`/`bielik -h` (albo brak argumentu) wypisuje skrót tej samej ściągawki **bez ładowania
modelu** — bezpieczne, natychmiastowe sprawdzenie składni.

## 5. Przepisy krok po kroku (przetestowane na ns341156)

Serwer ns341156, wszystkie wywołania przez `flock .../ciezki-proces.lock nice -n 19 ionice -c3
timeout 300`.

**1. Pierwsze wywołanie w sesji — hasło reklamowe, krótki limit tokenów**
```
env BIELIK_TOKENY=60 bielik "Napisz jedno hasło reklamowe dla kawiarni z Krakowa."
```
Wynik próby: **136,4 s** (2 min 16 s) — **w całości koszt jednorazowy**: załadowanie ok. 7 GB
pliku modelu z dysku do pamięci przy zimnym cache systemowym. Wynik: *„Kawa jak u krakowskiego
mistrza — smak, który zachwyca!”* — gotowe, poprawne gramatycznie hasło na temat, z polskimi
znakami diakrytycznymi poprawnie wygenerowanymi.

**2. Własny prompt systemowy — ton i rola modelu**
```
env BIELIK_TOKENY=60 BIELIK_SYSTEM="Jesteś kreatywnym copywriterem. Piszesz krótko, z polotem, bez wykrzykników." \
  bielik "Zaproponuj nagłówek na stronę główną firmy consultingowej Danaco."
```
Wynik: *„Twój sukces, nasza strategia. Danaco — doradztwo, które napędza rozwój.”* — zauważalnie
inny rejestr językowy niż domyślny prompt systemowy (bardziej zwięzły, bez wykrzykników, zgodnie z
instrukcją), potwierdzający, że `BIELIK_SYSTEM` realnie wpływa na styl, nie tylko na deklarowaną
rolę.

**3. Dłuższy tekst (opis produktu) — cache stronicowania znacząco przyspiesza kolejne wywołania**
```
env BIELIK_TOKENY=150 bielik "Napisz krótki opis produktu: ekspres do kawy dla biura, 2-3 zdania."
```
Wynik próby: **24,3 s** — **ponad 5× szybciej niż przepis 1** mimo dłuższego limitu tokenów (150
vs 60), bo plik modelu był już w pamięci podręcznej systemu (odczytany chwilę wcześniej w przepisie
1–2). Tekst wynikowy: pełny, poprawny opis 3-zdaniowy po polsku, gotowy do redakcji końcowej.
**Wniosek praktyczny**: jeśli zadanie wymaga **kilku** wywołań `bielik` pod rząd, wykonuj je
**bezpośrednio po sobie** (nie z dużym odstępem czasowym) — korzyść z ciepłego cache dysku jest
znacząca i realna, potwierdzona pomiarem, nie tylko teoretyczna.

**4. Dziennik diagnostyczny z rzeczywistymi metrykami wydajności**
```
env BIELIK_TOKENY=30 BIELIK_LOG=1 bielik "Podaj jedno słowo: kolor nieba." 2> log.txt
```
Wynik próby: odpowiedź `„Niebieski.”`, a w `log.txt` (`BIELIK_LOG=1`) pełne metryki `llama.cpp`:
`load time = 1614,20 ms` (tym razem szybko — cache wciąż ciepły), `prompt eval: 119,09 tokens/second`
(przetwarzanie samego pytania — znacznie szybsze niż generacja), **`eval time: 6,78 tokens per
second`** — **niemal dokładnie zgodne** z szacunkiem „ok. 6 tokenów/s” podanym w rejestrze
programów, potwierdzone niezależnym pomiarem w tej sesji. Do diagnozowania, czy spowolnienie
konkretnego wywołania wynika z ładowania modelu (`load time`) czy samej generacji (`eval time`),
zawsze włączaj `BIELIK_LOG=1` zamiast zgadywać z samego czasu całkowitego `time`.

**5. Przekazanie dodatkowej opcji `llama-completion` wprost (temperatura)**
```
env BIELIK_TOKENY=40 bielik "Wymień trzy polskie miasta." --temp 0.1
```
Wynik próby: **10,8 s**, tekst wynikowy zaczynający listę miast od Warszawy — niska temperatura
(0,1, blisko deterministycznej) dała rzeczowe, mniej „kreatywne” wyliczenie, zgodnie z oczekiwaniem
dla tego parametru; argumenty **po** treści zapytania trafiają bezpośrednio do silnika
`llama-completion`, dając dostęp do pełnego zestawu jego opcji (np. `-n` jako alternatywa dla
`BIELIK_TOKENY`, `--top-p`, `--repeat-penalty`) bez modyfikowania wrappera.

**6. Pomoc bez ładowania modelu**
```
bielik --help
```
Wynik próby: natychmiastowe (poniżej 100 ms), wypisuje ściągawkę ze zmiennymi środowiskowymi
(sekcja 4) i przykładem wywołania, kod wyjścia **0**, **bez** uruchamiania `llama-completion` —
bezpieczny sposób przypomnienia sobie składni bez płacenia kosztu ładowania modelu.

**7. Pułapka potwierdzona testem — liczba wątków (`BIELIK_WATKI`) prawie nie wpływa na szybkość generacji**
```
env BIELIK_TOKENY=30 BIELIK_WATKI=4 BIELIK_LOG=1 bielik "Podaj jedno słowo: przeciwieństwo dnia."
env BIELIK_TOKENY=30 BIELIK_WATKI=32 BIELIK_LOG=1 bielik "Podaj jedno słowo: przeciwieństwo nocy."
```
Wynik próby: `BIELIK_WATKI=4` → **6,82 tokenów/s**; `BIELIK_WATKI=32` (wszystkie rdzenie serwera) →
**6,39 tokenów/s** — **praktycznie bez różnicy**, a przy 32 wątkach nawet nieznacznie wolniej.
Generacja autoregresywna (token po tokenie) jest ograniczona głównie przepustowością pamięci, nie
liczbą rdzeni obliczeniowych — zwiększanie `BIELIK_WATKI` ponad wartość domyślną (16) **nie
przyspiesza** odpowiedzi, tylko zajmuje więcej wątków CPU kosztem innych procesów na współdzielonym
serwerze. **Nie podnoś `BIELIK_WATKI` w nadziei na szybszą generację** — jedyny param wpływający
realnie na czas odpowiedzi to długość promptu/odpowiedzi (`BIELIK_TOKENY`) i stan cache dysku
(przepis 3), nie liczba wątków.

**8. Pułapka potwierdzona testem — limit tokenów ucina tekst w połowie zdania, bez ostrzeżenia**
```
env BIELIK_TOKENY=200 BIELIK_SYSTEM="Odpowiadasz wyłącznie w punktach, każdy w nowej linii z myślnikiem." \
  bielik "Wymień trzy zalety pracy zdalnej."
```
Wynik próby: **35,2 s**, model zaczął poprawnie trzy punkty, ale **trzeci punkt urwał się w
połowie zdania** („...co może przyczynić się do zwiększenia produktywności i” — bez zakończenia) —
`BIELIK_TOKENY=200` okazało się za mało na pełne trzy punkty w tym stylu odpowiedzi. Model **nie
sygnalizuje** obcięcia (brak `[end of text]` na końcu, w przeciwieństwie do pełnych odpowiedzi w
przepisach 1–7, gdzie ten znacznik zawsze się pojawiał) — **sprawdzaj obecność `[end of text]` na
końcu wyniku jako sygnał pełnej, nieuciętej odpowiedzi**; jego brak oznacza, że `BIELIK_TOKENY`
trzeba zwiększyć i powtórzyć zapytanie.

**9. Pułapka potwierdzona testem — powtórzone zapytanie daje ten sam wynik, nie różne warianty**
```bash
for i in 1 2 3; do
  bielik "Zaproponuj krótką nazwę nowej kawiarni w Poznaniu."
done
```
Wynik próby: **wszystkie trzy wywołania dały dokładnie tę samą propozycję** — *„Kawa na Ławę”*
(zgrabna gra słów, ale identyczna za każdym razem), mimo domyślnej temperatury 0,7 (nie zero, więc
teoretycznie losowość powinna dawać różne warianty). **Wniosek praktyczny**: do wygenerowania
**kilku różnych** wariantów hasła/nazwy na to samo zadanie, samo powtórzenie identycznego zapytania
**nie wystarcza** — albo jawnie podnieś temperaturę (`bielik "..." --temp 1.1`, wzorzec z przepisu
5), albo za każdym razem lekko przeformułuj samo zapytanie („Zaproponuj **inną** niż X nazwę...”,
z podaniem poprzednich propozycji wprost w treści), żeby model faktycznie eksplorował różne
odpowiedzi zamiast zbiegać do tej samej, najbardziej „oczywistej” dla niego kontynuacji.

**10. Pułapka potwierdzona testem — wrapper nie pamięta poprzednich wywołań (brak historii rozmowy)**
```bash
env BIELIK_TOKENY=40 bielik "Zapamiętaj liczbę 42. Nie odpowiadaj nic więcej, tylko potwierdź jednym słowem."
env BIELIK_TOKENY=40 bielik "Jaką liczbę podałem przed chwilą?"
```
Wynik próby: pierwsze wywołanie — *„Zapamiętano.”* (98,1 s, cache pomiędzy sesjami zdążył
częściowo wystygnąć); drugie, osobne wywołanie chwilę później — *„Nie podałeś żadnej liczby. Możesz
podać liczbę, a ja postaram się pomóc.”* (9,3 s). **Model nie ma dostępu do żadnej poprzedniej
wymiany** — każde wywołanie `bielik` to nowy, niezależny proces `llama-completion` z pustym oknem
kontekstu poza jednym promptem systemowym i bieżącą treścią zapytania. **Wniosek praktyczny**: do
rozmowy wieloturowej (np. „popraw poprzednią odpowiedź, ale krócej”) agent musi **sam budować i
przekazywać całą historię** jako część treści zapytania (np. „Wcześniej napisałeś: '...'. Teraz
skróć to do jednego zdania.”) — wrapper tego nie robi automatycznie.

**11. Budżet czasowy pełnej domyślnej odpowiedzi (bez `BIELIK_TOKENY`) — ok. 67 s przy ciepłym cache**
```bash
env BIELIK_LOG=1 bielik "Napisz szczegółowy opis oferty szkolenia z zarządzania projektami: grupa docelowa, korzyści, czas trwania."
```
Wynik próby: **66,9 s**, 101 słów wyniku, dziennik potwierdza `eval time: 62252,98 ms / 399 runs
(6,41 tokens per second)` — model wykorzystał niemal cały domyślny limit (`BIELIK_TOKENY=400`).
Zbiorcze zestawienie **wszystkich** zmierzonych w tej sesji czasów (do planowania `timeout`):

| Przepis | `BIELIK_TOKENY` | Stan cache dysku | Czas rzeczywisty |
|---|---|---|---|
| 1 (pierwsze w sesji) | 60 | zimny | 136,4 s |
| 3 (drugie pod rząd) | 150 | ciepły | 24,3 s |
| 5 (`--temp 0.1`) | 40 | ciepły | 10,8 s |
| 8 (3 punkty, ucięte) | 200 | ciepły | 35,2 s |
| 10, wywołanie 1 (po przerwie) | 40 | częściowo wystygnięty | 98,1 s |
| 10, wywołanie 2 (zaraz potem) | 40 | ciepły | 9,3 s |
| 11 (pełny domyślny limit) | 400 (domyślnie) | ciepły | 66,9 s |
| 12 (lista 5 pozycji) | 150 | ciepły | 11,5 s |

**Reguła praktyczna**: przy ciepłym cache czas rośnie mniej więcej liniowo z `BIELIK_TOKENY` (ok.
0,15–0,16 s na token, zgodnie z `eval time` z przepisu 4/11); przy zimnym cache doliczaj **do
dodatkowych 130 s** na samo załadowanie modelu z dysku. `timeout 300` (jak w przepisach tej sesji)
ma zapas nawet na zimny start z odpowiedzią bliską domyślnego limitu 400 tokenów.

**12. Instrukcja z dokładną liczbą pozycji — model poprawnie trzyma się żądanej liczby i formatu**
```bash
env BIELIK_TOKENY=150 bielik "Wypisz dokładnie 5 pomysłów na nazwę sklepu z roślinami, w formie listy numerowanej 1-5, bez dodatkowych wyjaśnień."
```
Wynik próby (11,5 s): dokładnie pięć pozycji, poprawnie ponumerowanych, bez żadnego dodatkowego
zdania wstępu ani podsumowania:
```
1. Zielony Raj
2. Ogród w Domu
3. Roślinny Świat
4. Flora & Ja
5. Eko-Zieleń
```
Model **poprawnie zastosował się** zarówno do żądanej liczby pozycji, jak i do zakazu dodatkowych
wyjaśnień — w przeciwieństwie do modeli, które przy takich instrukcjach czasem dopisują zbędny
wstęp/podsumowanie mimo wyraźnego zakazu. Wzorzec przydatny wszędzie tam, gdzie dalszy krok
potoku (np. `srt`, szablon strony) oczekuje **ściśle** N elementów w prostym, przewidywalnym
formacie do dalszego parsowania.

## 5a. Jak dostać dobry wynik — sprawdzone 02.10.2026 (11B i Minitron 7B, 8 wątków)

### Zasada 1. Model nie zna faktów o firmach i ludziach — zmyśla je pewnym tonem

Pytanie „Podaj adres siedziby i rok założenia firmy Danaco Group z Polski.” (`--temp 0.3`):
- 11B: „…siedziba w miejscowości Kłodawa … ul. Dąbska 21, 62-650 Kłodawa. Firma została założona w 1996”,
- 7B: „…z siedzibą w Gdańsku. Została założona w 2008 roku … ul. Wita Stwosza 42/12, 80-287 Gdańsk.”

Oba adresy są wymyślone. Z kontekstem i instrukcją oba odmówiły poprawnie:

```bash
BIELIK_SYSTEM="Odpowiadasz wyłącznie na podstawie podanego kontekstu. Jeśli w kontekście nie ma odpowiedzi, napisz: Brak danych w kontekście." \
BIELIK_TOKENY=80 bielik "Kontekst: $(cat opis_uslugi.txt) Pytanie: Ile kosztuje przegląd techniczny?" --temp 0.1
# 11B: „Brak danych w kontekście.” (8 s); 7B: „W podanym kontekście nie ma informacji o kosztach … Brak danych w kontekście.”
```

Reguła: fakty (dane firm, ceny, daty, prawo, nazwiska) podawaj w kontekście albo nie używaj modelu
do ich ustalania. Model nadaje się do pracy na tekście: redakcja, streszczenie, ekstrakcja,
klasyfikacja, warianty treści. Kontekst + pytanie mieszczą się w 4096 tokenach nakładki (ok. 2500
słów polskiego tekstu razem z odpowiedzią).

### Zasada 2. Dane strukturalne — wymuś schemat JSON, nie proś o niego

```bash
BIELIK_TOKENY=200 BIELIK_WATKI=8 bielik "Wyciągnij z tekstu dane do JSON: osoba, firma, czas dojazdu technika w godzinach, kanały kontaktu. Tekst: $(cat tekst.txt)" \
  --temp 0.1 --json-schema '{"type":"object","properties":{"osoba":{"type":"string"},"firma":{"type":"string"},
  "dojazd_h":{"type":"integer"},"kontakt":{"type":"array","items":{"type":"string"}}},"required":["osoba","firma","dojazd_h","kontakt"]}' \
  | sed 's/ \[end of text\]//' > dane.json
python3 -m json.tool dane.json
```

Wynik (19 s): `{"osoba": "Anna Kowalczyk", "firma": "Danaco", "dojazd_h": 24, "kontakt": ["czat",
"formularz na stronie"]}` — poprawnie, także „dwudziestu czterech godzin” → 24. `--json-schema`
(gramatyka llama.cpp) gwarantuje kształt; bez niego 7B zwracał obiekt zamiast tablicy (skill
`bielik-minitron`, przepis 15). **Pułapka**: nakładka wypisuje na końcu ` [end of text]` — przed
parsowaniem usuń (`sed`), inaczej `json.load` kończy się `Extra data`.

### Zasada 3. Korekta i redakcja — rola + „zwróć tylko tekst”

```bash
BIELIK_SYSTEM="Jesteś korektorem języka polskiego. Popraw błędy ortograficzne, interpunkcyjne i stylistyczne. Zwróć tylko poprawiony tekst, bez komentarzy." \
BIELIK_TOKENY=120 bielik "$(cat szkic.txt)" --temp 0.1
```

Tekst z 5 błędami („Wogóle”, „narazie”, „conajmniej”, „Pomimo, że”, brak przecinka przed „czemu”):
oba modele poprawiły wszystkie (11B: „co najmniej” → „przynajmniej”; 7B dodatkowo „Pomimo że … to” →
„Mimo że …”, zgrabniej). Czas 18–21 s. Kontrola: `diff` wejścia i wyjścia — model nie może zmieniać
sensu ani nazw własnych; przy dłuższych tekstach korektę rób akapitami.

### Zasada 4. Temperatura i długość

`--temp 0.1` — ekstrakcja, korekta, odpowiedzi z kontekstu (powtarzalne); 0,7 (domyślna nakładki) —
warianty haseł i tekstów; 0,9+ — burza pomysłów (więcej błędów). Limit `BIELIK_TOKENY` ustaw z
zapasem (polskie słowo ≈ 1,5–2 tokeny); brak `[end of text]` na końcu = odpowiedź ucięta.

### 11B czy 7B

| Zadanie (02.10.2026, 8 wątków, obciążenie 3–11) | Bielik 11B Q4_K_M | Minitron 7B Q5_K_M |
|---|---|---|
| generacja | 4,4 tok/s | 5,4 tok/s |
| przetwarzanie promptu | 71 tok/s | 39 tok/s |
| wczytanie (ciepła pamięć) | 1,7 s | 0,4 s |
| korekta 5 błędów | 5/5 | 5/5 (lepszy styl) |
| odmowa bez danych w kontekście | tak | tak (z dopiskiem) |
| zmyślanie faktów bez kontekstu | tak | tak |

Długie konteksty (streszczanie dokumentów) — 11B (szybciej czyta prompt, lepiej trzyma wątek);
krótkie generacje w pętli — 7B. Oba na tym serwerze dają kilka tokenów na sekundę: odpowiedź 300
słów to 1,5–2 min.

## 6. Jakość studyjna, wydajność, limity, pułapki

- **Poziom studyjny**: traktuj wynik `bielik` jako **szkic pierwszej wersji**, nie tekst finalny —
  wszystkie próby w tej sesji dały poprawną gramatycznie, sensowną treść na temat, ale bez
  dogłębnej redakcji stylistycznej charakterystycznej dla materiału marki najwyższej jakości; zawsze
  dopisz krok redakcji (`languagetool`/`vale`, skille osobne, albo redakcja człowieka) po
  wygenerowaniu wariantu.
- **Wydajność zmierzona**: **6,78 tokenów/s** generacji (zgodne z rejestrem), ładowanie modelu
  **1,6 s przy ciepłym cache** do **136 s przy zimnym** — różnica **ponad 80×**. Planuj pierwsze
  wywołanie w zadaniu z dużym zapasem czasowym (`timeout` rzędu 300 s), kolejne w tej samej sesji
  mogą być znacznie krótsze.
- **Pułapka: format promptu jest ukryty w wrapperze** — nie próbuj samodzielnie wywoływać
  `llama-completion` z modelem Bielik bez formatu ChatML (`<|im_start|>...`), wynik będzie gorszej
  jakości niż przez wrapper `bielik`, który już to poprawnie zbudował.
- **Pułapka: `BIELIK_TOKENY` ogranicza długość odpowiedzi, nie długość pytania** — bardzo długi
  prompt wejściowy (`kontekst n_ctx = 4096` widoczne w logu, przepis 4) może zająć większość okna
  kontekstu, zostawiając mało miejsca na odpowiedź niezależnie od wartości `BIELIK_TOKENY`.
- **Pułapka: obcięta odpowiedź nie jest sygnalizowana błędem** (przepis 8) — sprawdzaj obecność
  `[end of text]` na końcu wyniku jako dowód pełnej, nieprzerwanej generacji.
- **Pułapka: `BIELIK_WATKI` powyżej wartości domyślnej nie przyspiesza generacji** (przepis 7) — nie
  trać wątków CPU współdzielonego serwera na próbę optymalizacji, która empirycznie nie działa.
- **Pułapka: brak pamięci między wywołaniami** (przepis 10) — każde wywołanie `bielik` to osobny
  proces bez dostępu do wcześniejszej wymiany; rozmowę wieloturową trzeba budować ręcznie, sklejając
  historię do treści kolejnego zapytania.
- **Pułapka: powtórzenie identycznego zapytania nie daje różnych wariantów** (przepis 9) — do
  kilku realnie różnych propozycji potrzebna jest wyższa temperatura albo przeformułowanie promptu.
- **Limit**: model **nie ma dostępu do żadnych narzędzi/wyszukiwania** — czysto tekstowa generacja
  na podstawie wewnętrznej wiedzy modelu (z okresu treningu), bez możliwości sprawdzenia aktualnych
  faktów/cen/danych zewnętrznych.
- **Limit pamięciowy**: model zajmuje rzędu kilku GB RAM na czas działania procesu — na
  współdzielonym serwerze (sprawdzone `free -g`: 115 GB dostępne w chwili testów) to bezpieczne przy
  pojedynczym procesie, ale **nigdy nie uruchamiaj dwóch instancji `bielik` równolegle** na tym samym
  serwerze bez wcześniejszego sprawdzenia dostępnej pamięci.

**Podsumowanie zmierzonych metryk (wszystkie przepisy tej sesji)**: prędkość generacji **6,4–6,8
tokenów/s** niezależnie od `BIELIK_WATKI` i długości promptu (przepisy 4, 7, 11 — spójne w granicach
błędu pomiaru); prędkość przetwarzania samego promptu wejściowego zauważalnie wyższa, **119–135
tokenów/s** (przepisy 4 i 11), co potwierdza, że w praktyce to **generacja odpowiedzi**, nie
odczytanie pytania, jest wąskim gardłem czasowym każdego wywołania; ładowanie modelu z dysku
**1,5–1,6 s przy ciepłym cache** vs **do ok. 100–136 s przy zimnym** — jedyny naprawdę duży,
nieprzewidywalny składnik całkowitego czasu, zależny od tego, czy inny proces na serwerze niedawno
odczytał ten sam plik GGUF.

## 7. Łączenie z innymi programami i weryfikacja wyniku

**Łańcuch szkicu tekstu marketingowego offline**: brief klienta → `bielik` (kilka wariantów hasła/
nagłówka, przepisy 1–2, z różnymi `BIELIK_SYSTEM` dla różnych tonów) → wybór najlepszego wariantu →
`fog-pl` (kontrola zrozumiałości, skill `narzedzia-tekstu-pl`) → `cspell`/`typograf` (korekta
pisowni i typografii, ten sam skill) → redakcja końcowa człowieka.

**Łańcuch doboru słownictwa przed generacją**: `osadzenia-pl` (skill `seo-tresc`, synonimy/frazy
kluczowe do uwzględnienia) → wpisanie wybranych słów do promptu `bielik` (`BIELIK_SYSTEM` albo
bezpośrednio w treści zapytania) → generacja tekstu uwzględniającego te frazy.

**Weryfikacja wyniku bez GUI**:
- `wc -w plik.txt` — kontrola długości wyniku względem oczekiwania (przepisy 1, 3 — sanity check, że
  model nie urwał odpowiedzi w połowie zdania z powodu zbyt niskiego `BIELIK_TOKENY`).
- `BIELIK_LOG=1` (przepis 4) — metryki wydajności do diagnozy, czy wolne wywołanie to kwestia
  ładowania modelu czy samej generacji.
- `hunspell`/`cspell` (skill `narzedzia-tekstu-pl`) na wygenerowanym tekście — kontrola pisowni
  przed dalszym użyciem, mimo że w testach tej sesji wygenerowany tekst był poprawny ortograficznie.

## 8. Licencja

**Bielik 11B v3.0 Instruct** (SpeakLeash, we współpracy z Politechniką Wrocławską i ACK Cyfronet):
licencja **Apache License 2.0** — wolne użycie, w tym komercyjne, bez ograniczeń. **llama.cpp**
(silnik wykonawczy): licencja **MIT**. Żadna z dwóch licencji nie nakłada obowiązku ujawniania
treści wygenerowanych przez model ani ograniczeń na ich komercyjne wykorzystanie — wygenerowany
tekst reklamowy można używać w materiałach klienta bez dodatkowych zastrzeżeń licencyjnych, z
zastrzeżeniem zwykłej odpowiedzialności za sprawdzenie faktycznej poprawności/oryginalności treści
przed publikacją (model może wygenerować tekst zbieżny z istniejącymi frazami reklamowymi
przypadkiem, tak jak każdy generator języka).
