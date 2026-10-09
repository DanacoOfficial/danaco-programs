---
name: bielik
description: "Bielik 11B v3.0 Instruct — polski model językowy (GGUF Q4_K_M, llama.cpp na CPU) do lokalnego copywritingu po polsku bez chmury i bez klucza API: hasła, nagłówki, krótkie opisy, warianty tekstu, korekta, ekstrakcja danych ze schematem JSON; około 6 tokenów na sekundę. Sięgaj po ten skill, gdy potrzebny jest szkic tekstu po polsku offline, gdy treść nie może opuścić serwera albo gdy model w chmurze jest niedostępny, oraz gdy trzeba ustawić prompt systemowy, temperaturę, limit tokenów lub wykryć ucięcie odpowiedzi. Nie używaj go do długich tekstów wieloakapitowych (za wolno na CPU), do ustalania faktów ani zamiast finalnej redakcji człowieka."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Model Bielik 11B v3.0 Instruct: Apache-2.0; llama.cpp: MIT"
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0031
  program: bielik
  dziedzina: ai
  plik: SKILL.md
  wersja-programu: "11B v3.0 Q4_K_M"
---

# bielik — lokalny polski model językowy na CPU

## 1. Do czego służy i kiedy po niego sięgnąć

`bielik` to wrapper na polski model językowy Bielik (SpeakLeash, Politechnika Wrocławska) w wariancie 11B
v3.0 Instruct, skwantyzowany do formatu GGUF Q4_K_M i uruchamiany przez `llama.cpp` w całości lokalnie na
CPU. Nie wymaga sieci ani klucza API, a dane zapytania nie opuszczają serwera. Wrapper `bielik` ukrywa
złożoność `llama-completion` za jednym argumentem: treścią zapytania. Sam buduje prompt w formacie ChatML,
więc wywołujący nie musi znać formatu promptu tego modelu.

Sięgnij po `bielik`, gdy:

- potrzebny jest szkic tekstu reklamowego po polsku bez chmury: hasła, nagłówki, krótkie opisy;
- treść zapytania, na przykład dane klienta w briefie, nie może trafić do zewnętrznego API;
- model w chmurze jest niedostępny;
- trzeba wykonać redakcję, korektę, streszczenie lub ekstrakcję danych na krótkim tekście.

Nie używaj `bielik`, gdy:

- tekst ma wiele akapitów: przy około 6 tokenach na sekundę 1000 słów to kilkanaście minut;
- trzeba ustalić fakty (dane firm, ceny, daty, prawo): model zmyśla je pewnym tonem;
- zadanie jest niejęzykowe (kod, liczby);
- treść może trafić do chmury i liczy się jakość lub czas — wtedy model w chmurze.

Powiązane programy: `bielik-minitron` (model 7B), `pllum`, `llama-server`. Zależność: `llama-cli`.

## 2. Instalacja i ścieżki

- Polecenie: `/danaco-nexus/danaco-programs/bin/bielik`.
- Model: `/danaco-nexus/danaco-programs/modele/tekst/bielik-11b-v3-instruct-gguf/Bielik-11B-v3.0-Instruct.Q4_K_M.gguf`
  (około 7 GB).
- Silnik: `/danaco-nexus/danaco-programs/kod/llama-cpp/program/src/build/bin/llama-completion`.
- Praca w piaskownicy agenta: katalog roboczy do zapisu, `/danaco-nexus/danaco-programs` tylko do odczytu, sieć nie
  jest używana. Domyślny limit uruchomienia wynosi 600 s.
- Programy Danaco działają na danaco-nexus. Z innych serwerów używaj narzędzia `uruchom` serwera MCP
  `danaco-programy`.

## 3. Wywołanie i zmienne

```bash
bielik "TREŚĆ ZAPYTANIA" [dodatkowe opcje llama-completion]
```

Jedyny argument pozycyjny to treść zapytania w cudzysłowie. Dodatkowe opcje silnika (`--temp`, `--top-p`,
`--repeat-penalty`, `-n`, `--json-schema`) dopisuj po treści zapytania: wrapper przekazuje je wprost.
Zmienne środowiskowe ustawiasz przez `env ZMIENNA=wartość bielik …` albo `export`.

| Zmienna | Znaczenie | Domyślnie |
|---|---|---|
| `BIELIK_SYSTEM` | prompt systemowy (rola i ton modelu) | neutralny asystent po polsku |
| `BIELIK_WATKI` | liczba wątków CPU | 16 |
| `BIELIK_TOKENY` | maksymalna długość odpowiedzi w tokenach | 400 |
| `BIELIK_LOG` | `1` wypisuje pełny dziennik `llama.cpp` na stderr | wyłączony |

Pomoc `bielik --help` (także `-h` lub wywołanie bez argumentu) wypisuje ściągawkę natychmiast, bez
ładowania modelu, z kodem wyjścia 0.

## 4. Najważniejsze zasady pracy

1. **Uruchamiaj pojedynczo i z niskim priorytetem.** Proces zajmuje około 7 GB pamięci i znaczną część
   wątków. Wzorzec: `flock /danaco-nexus/danaco-cache/blokady/ciezki-proces.lock nice -n 19 ionice -c3 timeout 300 bielik …`.
2. **Pierwsze wywołanie jest wolne, kolejne szybkie.** Zimny cache pliku modelu: do 136 s; ciepły: około 1,6 s
   ładowania. Kilka wywołań rób jedno po drugim. Szczegóły: `references/wydajnosc-i-czasy.md`.
3. **Limit tokenów ucina tekst bez ostrzeżenia.** Sprawdzaj znacznik `[end of text]` na końcu wyniku;
   jego brak oznacza odpowiedź ucięta. Skrypt: `scripts/sprawdz-odpowiedz.sh`.
4. **Fakty podawaj w kontekście.** Bez kontekstu model zmyśla adresy, lata i liczby. Z promptem „odpowiadasz
   wyłącznie na podstawie kontekstu” odmawia poprawnie. Szczegóły: `references/jakosc-wyniku.md`.
5. **Wątki nie przyspieszają.** `BIELIK_WATKI` ponad 16 nie zmienia tempa; zmienia je tylko długość odpowiedzi.
6. **Wrapper nie pamięta rozmowy.** Każde wywołanie to nowy proces; historię sklejaj w treści zapytania.
7. **Powtórzone zapytanie daje ten sam wynik.** Różne warianty wymagają `--temp 1.1` albo przeformułowania.
8. **Wynik to szkic.** Dodaj korektę i redakcję (łańcuchy: `references/lancuchy-i-weryfikacja.md`).

## 5. Przepisy

Pomoc wrappera bez ładowania modelu:

```bash przepis
bielik --help 2>&1 | grep -q BIELIK_SYSTEM && echo pomoc-opisuje-prompt-systemowy
# oczekiwane: pomoc-opisuje-prompt-systemowy
```

Krótkie hasło z kontrolą kompletności odpowiedzi (ładuje model, pierwsze wywołanie może trwać ponad 2 minuty):

```bash przepis
env BIELIK_TOKENY=60 nice -n 19 timeout 600 bielik "Napisz jedno hasło reklamowe dla kawiarni z Krakowa." > odpowiedz.txt
sh $SKILL_DIR/scripts/sprawdz-odpowiedz.sh odpowiedz.txt
# limit: 700
# oczekiwane: odpowiedz-pelna
```

Własny prompt systemowy zmienia styl (nagłówek dla firmy, zwięźle, bez wykrzykników):

```bash przepis
env BIELIK_TOKENY=60 BIELIK_SYSTEM="Jesteś kreatywnym copywriterem. Piszesz krótko, z polotem, bez wykrzykników." nice -n 19 timeout 600 bielik "Zaproponuj nagłówek na stronę główną firmy doradczej." > naglowek.txt
sh $SKILL_DIR/scripts/sprawdz-odpowiedz.sh naglowek.txt --czysty > naglowek-czysty.txt
test -s naglowek-czysty.txt && echo naglowek-wygenerowany
# limit: 700
# oczekiwane: naglowek-wygenerowany
```

Odpowiedź z dodatkową opcją silnika, niska temperatura:

```bash przepis
env BIELIK_TOKENY=40 nice -n 19 timeout 600 bielik "Wymień trzy polskie miasta." --temp 0.1 > miasta.txt
sh $SKILL_DIR/scripts/sprawdz-odpowiedz.sh miasta.txt
# limit: 700
# oczekiwane: odpowiedz-pelna
```

Przepisy dotyczące metryk, ucięcia odpowiedzi, ekstrakcji JSON, kontroli fraz i liczenia słów znajdują się
w plikach `references/wydajnosc-i-czasy.md`, `references/pulapki-i-ograniczenia.md`,
`references/jakosc-wyniku.md` i `references/lancuchy-i-weryfikacja.md`.

## 6. Najczęstsze pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| tekst urwany w połowie zdania | za małe `BIELIK_TOKENY` | zwiększ limit, sprawdź `[end of text]` |
| `json.load` zgłasza `Extra data` | znacznik ` [end of text]` | usuń przed parsowaniem (`--czysty`) |
| pierwsze wywołanie ponad 2 minuty | zimny cache modelu | normalne, kolejne szybsze |
| trzy wywołania dają to samo | niska losowość | `--temp 1.1` albo nowe sformułowanie |
| wymyślone fakty | brak kontekstu | podaj kontekst i zakaz zgadywania |
| brak „pamięci” rozmowy | osobny proces | wklej historię do zapytania |

Pełna tablica objawów: `references/pulapki-i-ograniczenia.md`.

## 7. Weryfikacja wyniku

- Kompletność: skrypt `scripts/sprawdz-odpowiedz.sh` daje `odpowiedz-pelna` albo `odpowiedz-uciete`.
- Długość: `wc -w` odpowiedzi po usunięciu znacznika porównaj z oczekiwaniem.
- Diagnoza czasu: `BIELIK_LOG=1` i `2> log.txt`; w dzienniku szukaj `load time`, `prompt eval`, `eval time`.
- Pisownia i typografia: `hunspell` albo `cspell`, zrozumiałość: `fog-pl` (skill `narzedzia-tekstu-pl`).
- Fakty (nazwy własne, liczby, daty) sprawdź ze źródłem; model nie ma dostępu do wyszukiwania.

## 8. Zmienne i opcje według efektu

Tabela odwraca perspektywę z rozdziału 3: od efektu, którego chcesz, do ustawienia, które go daje.

| Efekt | Ustawienie | Uwaga |
|---|---|---|
| krótsza, szybsza odpowiedź | `BIELIK_TOKENY=60` | przy około 6 tokenach na sekundę to około 10 s generacji |
| dłuższa odpowiedź | `BIELIK_TOKENY` powyżej domyślnych 400 | czas rośnie proporcjonalnie do długości |
| zmiana roli i tonu | `BIELIK_SYSTEM="..."` | prompt systemowy zastępuje neutralnego asystenta |
| niemal powtarzalny wynik | `--temp 0.1` | zapytanie wymieniające fakty, listy o stałej liczbie pozycji |
| różne warianty tego samego zapytania | `--temp 1.1` | albo przeformułowanie zapytania |
| odpowiedź w zadanym kształcie | `--json-schema` | ekstrakcja danych do JSON, szczegóły w `references/jakosc-wyniku.md` |
| kontrola powtórzeń | `--repeat-penalty` | opcja silnika przekazywana wprost |
| rozrzut doboru słów | `--top-p` | opcja silnika przekazywana wprost |
| podgląd dziennika silnika | `BIELIK_LOG=1` i `2> log.txt` | diagnoza czasu ładowania i generacji |
| inna liczba wątków | `BIELIK_WATKI` | powyżej domyślnych 16 tempo się nie zmienia |

Zasada doboru: najpierw skracasz odpowiedź (`BIELIK_TOKENY`), potem ustawiasz rolę (`BIELIK_SYSTEM`), na końcu
kształtujesz losowość (`--temp`). Odwrotna kolejność marnuje czas, bo każda próba z domyślnym limitem
400 tokenów kosztuje do około minuty generacji.

## 9. Budżet czasu

Czas jednego wywołania składa się z ładowania modelu i generacji.

| Składnik | Wartość |
|---|---|
| ładowanie, zimny cache pliku modelu | do 136 s |
| ładowanie, ciepły cache | około 1,6 s |
| generacja | około 6 tokenów na sekundę |
| limit uruchomienia w piaskownicy agenta | 600 s |
| tekst około 1000 słów | kilkanaście minut |

Wyliczenia praktyczne:

1. 40 tokenów to około 7 s generacji, 60 tokenów około 10 s, 400 tokenów (wartość domyślna) około 67 s.
2. Pierwsze wywołanie po dłuższej przerwie może trwać ponad 2 minuty z powodu zimnego cache modelu, nawet
   przy krótkiej odpowiedzi. Planuj dla niego `timeout` nie mniejszy niż 600 s.
3. Serię wywołań wykonuj jedno po drugim: od drugiego wywołania ładowanie trwa około 1,6 s.
4. Dla zadania, które wymaga więcej niż kilkunastu minut generacji, nie używaj `bielik`; podziel tekst na
   krótkie fragmenty albo użyj modelu w chmurze, jeśli treść wolno tam wysłać.

Więcej pomiarów i porównanie z modelem 7B: `references/wydajnosc-i-czasy.md`.

## 10. Scenariusze zleceń krok po kroku

### Scenariusz A: kilka haseł reklamowych dla firmy

1. Ustaw rolę: `BIELIK_SYSTEM="Jesteś kreatywnym copywriterem. Piszesz krótko, z polotem, bez wykrzykników."`.
2. Ogranicz długość: `BIELIK_TOKENY=120` dla trzech haseł.
3. Podaj w zapytaniu branżę, miasto i ton oraz liczbę haseł.
4. Wywołaj z `nice -n 19` i `timeout 600`, wynik przekieruj do pliku.
5. Sprawdź kompletność skryptem `sprawdz-odpowiedz.sh`.
6. Dla innych wariantów uruchom ponownie z `--temp 1.1`.

### Scenariusz B: nagłówek strony głównej

1. Rola copywritera w `BIELIK_SYSTEM`, `BIELIK_TOKENY=60`.
2. Zapytanie z opisem firmy i odbiorcy w jednym zdaniu.
3. Wynik przepuść przez `sprawdz-odpowiedz.sh --czysty`, żeby usunąć znacznik końca generacji.
4. Redakcję końcową i korektę wykonuje człowiek.

### Scenariusz C: odpowiedź wyłącznie z podanego kontekstu

1. W `BIELIK_SYSTEM` zapisz: odpowiadasz wyłącznie na podstawie kontekstu; gdy brak informacji, napisz, że jej nie masz.
2. W zapytaniu podaj kontekst, a po nim pytanie.
3. Ustaw niską temperaturę: `--temp 0.1`.
4. Porównaj odpowiedź z kontekstem; liczby, nazwy i daty sprawdź ze źródłem.

Uzasadnienie: bez kontekstu model zmyśla adresy, lata i liczby. Z promptem ograniczającym odmawia poprawnie.

### Scenariusz D: korekta krótkiego tekstu

1. Wklej tekst do zapytania z poleceniem poprawy pisowni i interpunkcji bez zmiany sensu.
2. Ustaw `BIELIK_TOKENY` na około 1,5 długości tekstu w tokenach, żeby odpowiedź się nie ucięła.
3. Sprawdź ucięcie (`sprawdz-odpowiedz.sh`), potem porównaj wynik z oryginałem narzędziem do różnic.
4. Pisownię potwierdź programem `hunspell` albo `cspell`.

### Scenariusz E: ekstrakcja danych ze schematem

1. Przygotuj schemat JSON pól do wyciągnięcia.
2. Wywołaj `bielik` z opcją `--json-schema` zgodnie z `references/jakosc-wyniku.md`.
3. Usuń znacznik ` [end of text]` przed parsowaniem (`sprawdz-odpowiedz.sh --czysty`), inaczej `json.load`
   zgłosi `Extra data`.
4. Zweryfikuj każdą wartość ze źródłem; pole bez pokrycia w tekście wejściowym uznaj za błąd.

### Scenariusz F: warianty tej samej myśli

1. Uruchom to samo zapytanie trzy razy z `--temp 1.1`, każde wywołanie jedno po drugim.
2. Jeśli warianty są zbyt podobne, przeformułuj zapytanie, zamiast zwiększać temperaturę.
3. Ze zbioru wariantów wybierz jeden i przekaż do redakcji.

### Scenariusz G: zadanie przekracza możliwości modelu

Jeśli tekst ma wiele akapitów, wymaga ustalenia faktów albo jest zadaniem niejęzykowym, nie uruchamiaj
`bielik`. Wybierz model w chmurze (gdy treść wolno tam wysłać) albo podziel zadanie na krótkie fragmenty.

## 11. Szablony zapytań

Szablony pokazują strukturę zapytania; nawiasy kwadratowe zastąp własną treścią.

Hasło reklamowe:

```text
Napisz [liczba] haseł reklamowych dla [rodzaj firmy] z [miasto]. Ton: [ton]. Każde hasło w osobnym wierszu, do [liczba] słów.
```

Nagłówek strony:

```text
Zaproponuj nagłówek na stronę główną firmy [rodzaj], której klientami są [odbiorca]. Jeden nagłówek, bez cudzysłowów.
```

Odpowiedź z kontekstu:

```text
Kontekst: [tekst źródłowy]. Pytanie: [pytanie]. Odpowiedz wyłącznie na podstawie kontekstu.
```

Korekta:

```text
Popraw pisownię i interpunkcję w poniższym tekście, nie zmieniaj sensu i nie dodawaj nowych zdań: [tekst]
```

Streszczenie:

```text
Streść w [liczba] zdaniach poniższy tekst: [tekst]
```

Zasady dla wszystkich szablonów:

- jedno zadanie na zapytanie,
- liczba oczekiwanych elementów podana wprost,
- ograniczenie formy (jeden wiersz, bez cudzysłowów) w treści zapytania,
- kontekst przed pytaniem, gdy odpowiedź ma opierać się na faktach.

## 12. Lista kontrolna

Przed wywołaniem:

- [ ] zadanie jest krótkim tekstem po polsku, a nie wieloakapitowym artykułem,
- [ ] fakty, które mają się pojawić, są podane w zapytaniu,
- [ ] `BIELIK_TOKENY` odpowiada oczekiwanej długości,
- [ ] `BIELIK_SYSTEM` ustawia właściwą rolę,
- [ ] wywołanie ma `nice -n 19` i `timeout`, a ciężkie procesy są wykonywane pojedynczo,
- [ ] wynik trafia do pliku, żeby można go było sprawdzić.

Po wywołaniu:

- [ ] `sprawdz-odpowiedz.sh` daje `odpowiedz-pelna`,
- [ ] znacznik końca generacji usunięty, jeśli wynik trafia do parsera,
- [ ] nazwy własne, liczby i daty sprawdzone ze źródłem,
- [ ] pisownia sprawdzona programem `hunspell` albo `cspell`,
- [ ] tekst przeszedł redakcję człowieka przed publikacją.

## 13. Diagnoza problemów w kolejności kontroli

1. **Brak wyniku lub przerwanie.** Sprawdź, czy `timeout` nie jest krótszy niż czas ładowania zimnego modelu
   (do 136 s) plus generacji.
2. **Wynik ucięty.** Brak `[end of text]` na końcu: zwiększ `BIELIK_TOKENY`.
3. **Wyniki identyczne.** Podnieś `--temp` do 1.1 albo przeformułuj zapytanie.
4. **Fakty błędne.** Dodaj kontekst i zakaz zgadywania, obniż temperaturę.
5. **Błąd parsowania JSON.** Usuń znacznik końca generacji (`--czysty`).
6. **Wolno mimo zwiększenia wątków.** `BIELIK_WATKI` powyżej 16 nie zmienia tempa; skróć odpowiedź.
7. **Niejasna przyczyna.** Włącz `BIELIK_LOG=1`, przekieruj `2> log.txt` i szukaj w dzienniku `load time`,
   `prompt eval` oraz `eval time`.
8. **Rozmowa bez pamięci.** Każde wywołanie to nowy proces; wklej historię w treść zapytania.

## 14. Słownik pojęć

| Pojęcie | Znaczenie |
|---|---|
| GGUF | format pliku modelu używany przez `llama.cpp` |
| Q4_K_M | wariant kwantyzacji GGUF, zmniejszający rozmiar modelu do około 7 GB |
| kwantyzacja | zapis wag modelu z mniejszą dokładnością w zamian za mniejszy rozmiar |
| `llama-completion` | silnik z `llama.cpp`, który wywołuje wrapper `bielik` |
| ChatML | format promptu, który wrapper buduje sam |
| prompt systemowy | rola i ton modelu, ustawiane zmienną `BIELIK_SYSTEM` |
| token | jednostka tekstu, na której liczony jest limit i tempo |
| temperatura | `--temp`; wyższa daje większą losowość doboru słów |
| `[end of text]` | znacznik końca generacji; jego brak oznacza ucięcie |
| zimny cache | pierwsze wczytanie pliku modelu z dysku, wolne |
| `flock` | blokada plikowa, która pozwala uruchamiać ciężkie procesy pojedynczo |

## 15. Wybór modelu spośród powiązanych programów

| Program | Rola |
|---|---|
| `bielik` | model 11B v3.0 Q4_K_M, najlepszy z lokalnych polskich modeli dostępnych w wrapperze |
| `bielik-minitron` | model 7B, mniejszy |
| `pllum` | inny polski model językowy |
| `llama-server` | serwer modeli, gdy potrzebne jest stałe ładowanie modelu między wywołaniami |
| `llama-cli` | zależność, silnik `llama.cpp` |

Reguła: do jednego krótkiego tekstu użyj `bielik`. Gdy potrzebujesz wielu wywołań pod rząd i kosztu
ładowania nie akceptujesz, rozważ `llama-server`. Gdy liczy się mniejszy rozmiar, sprawdź
`bielik-minitron`; jakość i tempo porównaj w `references/wydajnosc-i-czasy.md`.

## 16. Dodatkowe przepisy

Streszczenie krótkiego tekstu podanego w zapytaniu:

```bash przepis
cat > tekst.txt <<'EOF'
Piekarnia rodzinna z Krakowa wypieka chleb na zakwasie od 1998 roku. Pracuje w niej dwanaście osób, a pieczywo trafia do dwudziestu kawiarni w mieście.
EOF
env BIELIK_TOKENY=80 nice -n 19 timeout 600 bielik "Streść w jednym zdaniu: $(cat tekst.txt)" > streszczenie.txt
sh $SKILL_DIR/scripts/sprawdz-odpowiedz.sh streszczenie.txt
# limit: 700
# oczekiwane: odpowiedz-pelna
```

Odpowiedź wyłącznie z kontekstu, z niską temperaturą:

```bash przepis
env BIELIK_TOKENY=60 BIELIK_SYSTEM="Odpowiadasz wyłącznie na podstawie kontekstu. Gdy brak informacji, napisz: brak informacji." nice -n 19 timeout 600 bielik "Kontekst: Kawiarnia otwiera się o ósmej. Pytanie: O której kawiarnia się zamyka?" --temp 0.1 > kontekst.txt
sh $SKILL_DIR/scripts/sprawdz-odpowiedz.sh kontekst.txt
# limit: 700
# oczekiwane: odpowiedz-pelna
```

Warianty tego samego zapytania, każdy w osobnym pliku:

```bash przepis
for i in 1 2 3; do
  env BIELIK_TOKENY=40 nice -n 19 timeout 600 bielik "Napisz jedno hasło dla warsztatu rowerowego." --temp 1.1 > "wariant-$i.txt"
done
test -s wariant-1.txt && test -s wariant-2.txt && test -s wariant-3.txt && echo trzy-warianty
# limit: 900
# oczekiwane: trzy-warianty
```

Przepisy ładują model i trwają od kilkunastu sekund do kilku minut. Sprawdzenie samego opisu zmiennych nie
ładuje modelu i jest w rozdziale 5.

## 17. Obróbka wyniku

Wynik `bielik` to tekst na standardowym wyjściu, zakończony znacznikiem końca generacji. Obróbka zależy od
tego, dokąd trafia wynik.

| Cel wyniku | Obróbka |
|---|---|
| człowiek czyta szkic | brak; sprawdź pełność odpowiedzi |
| parser JSON | `sprawdz-odpowiedz.sh --czysty`, potem `json.load` |
| plik tekstowy w projekcie | przekieruj do pliku i sprawdź pełność |
| dalszy łańcuch narzędzi | wynik czysty, bez znacznika, jako wejście kolejnego kroku |
| publikacja | redakcja człowieka, korekta pisowni, sprawdzenie faktów |

Reguły ogólne:

1. Zapisuj każdy wynik do pliku, zamiast czytać go tylko z ekranu; wywołanie jest drogie i warto je
   zachować.
2. Nie zakładaj, że znacznik końca generacji jest częścią odpowiedzi użytkownika; usuń go przed publikacją.
3. Zachowaj zapytanie obok wyniku (nazwa pliku mówi, czego dotyczy), żeby wynik dało się odtworzyć.
4. Przy wielu wariantach nazywaj pliki treścią wariantu, nie numerem wersji.

## 18. Dane wrażliwe i miejsce przetwarzania

Cechą `bielik` jest lokalność: model działa w całości na serwerze, bez sieci i bez klucza API.

- Treść zapytania nie opuszcza serwera, więc nadaje się do briefów z danymi klienta.
- Wynik zapisujesz w katalogu roboczym zadania. `/danaco-nexus/danaco-programs` jest tylko do odczytu.
- Nie wklejaj do zapytania haseł, kluczy ani tokenów: pozostaną w historii poleceń i plikach wynikowych.
- Zapytania ze zmiennymi środowiskowymi zapisanymi w poleceniu (`env BIELIK_SYSTEM=...`) widać na liście
  procesów; w roli systemowej nie umieszczaj danych poufnych.

## 19. Łańcuchy z innymi programami

| Krok | Program | Cel |
|---|---|---|
| generacja szkicu | `bielik` | szkic hasła, nagłówka, opisu |
| sprawdzenie kompletności | `scripts/sprawdz-odpowiedz.sh` | wykrycie ucięcia i usunięcie znacznika |
| pisownia | `hunspell`, `cspell` | błędy pisowni i literówki |
| zrozumiałość | `fog-pl` | wskaźnik czytelności tekstu polskiego |
| liczenie słów | `wc -w` | zgodność z limitem długości |
| redakcja końcowa | człowiek | styl, fakty, oryginalność |

Zasady składania łańcucha:

1. Każdy krok zapisuje wynik do pliku, następny krok czyta ten plik.
2. Kolejność: generacja, kontrola kompletności, pisownia, czytelność, redakcja człowieka.
3. Błąd na dowolnym kroku zatrzymuje łańcuch, zamiast przekazywać wadliwy tekst dalej.

Szczegółowe łańcuchy z kontrolą fraz i liczenia słów: `references/lancuchy-i-weryfikacja.md`.

## 20. Licencja programu

Bielik 11B v3.0 Instruct (SpeakLeash, we współpracy z Politechniką Wrocławską i ACK Cyfronet): Apache
License 2.0, z wolnym użyciem także komercyjnym. `llama.cpp`: MIT. Żadna z licencji nie nakłada obowiązku
ujawniania treści wygenerowanych przez model ani nie ogranicza ich komercyjnego użycia. Odpowiedzialność za
faktyczną poprawność i oryginalność treści przed publikacją pozostaje po stronie publikującego: model może
przypadkiem wygenerować frazę zbieżną z istniejącą, jak każdy generator języka.

## 21. Pliki paczki

- `references/wydajnosc-i-czasy.md` — sięgnij po niego, gdy planujesz limit czasu, dobierasz `BIELIK_TOKENY` lub `BIELIK_WATKI` albo porównujesz model 11B z 7B.
- `references/jakosc-wyniku.md` — sięgnij po niego przy ekstrakcji, korekcie, odpowiedziach z kontekstu, listach o stałej liczbie pozycji i doborze temperatury.
- `references/pulapki-i-ograniczenia.md` — sięgnij po niego, gdy odpowiedź jest ucięta, wyniki się powtarzają, model nie pamięta rozmowy albo zadanie może przekraczać możliwości modelu.
- `references/lancuchy-i-weryfikacja.md` — sięgnij po niego, gdy wynik ma wejść do dalszego procesu albo trzeba go sprawdzić bez interfejsu graficznego.
- `scripts/sprawdz-odpowiedz.sh` — wywołaj go po każdym wywołaniu `bielik`, żeby wykryć ucięcie odpowiedzi i usunąć znacznik końca generacji.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `bielik` · danaco-id-0031 · plik `SKILL.md`
