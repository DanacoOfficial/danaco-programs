---
name: bielik-minitron
description: "bielik-minitron: lokalny polski model językowy Bielik Minitron 7B v3.0 Instruct (GGUF Q5_K_M, llama.cpp, tylko CPU, offline, bez klucza API, około 8,3 tokena na sekundę). Mniejszy i szybszy brat modelu bielik (11B). OBOWIĄZKOWO użyj, gdy trzeba szybko wygenerować krótki tekst po polsku: hasło, nagłówek, 2-3 zdania opisu, 3-5 nazw, przeredagowanie zdania, warianty do wyboru, krótki JSON. Do długich i trudnych tekstów, ścisłych formatów i ostrożnych odpowiedzi wybierz bielik (11B), a do pism formalnych pllum. Wynik to szkic wymagający redakcji."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program bielik-minitron: model Apache-2.0, llama.cpp MIT"
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0032
  program: bielik-minitron
  dziedzina: ai
  plik: SKILL.md
  wersja-programu: "7B v3.0 Q5_K_M"
---

# bielik-minitron

## Do czego służy

`bielik-minitron` uruchamia lokalnie model Bielik Minitron 7B v3.0 Instruct (SpeakLeash, ACK Cyfronet
AGH): przycięty i ponownie dostrojony wariant modelu Bielik 11B. Na serwerze leży kwantyzacja Q5_K_M
(5,29 GB), obsługiwana przez `llama.cpp` wyłącznie na procesorze. Program działa offline, bez sieci i
bez kosztów API. Pisze krótkie teksty po polsku: hasła, nagłówki, listy nazw, krótkie opisy,
przeredagowania i warianty do wyboru. Generacja jest około 1,3 razy szybsza niż w modelu 11B.

Ten skill opisuje program `bielik-minitron`. Mechanizm wywołania jest taki sam jak w programie `bielik`:
ta sama nakładka, te same zmienne środowiskowe, ten sam silnik i format czatu.

## Kiedy użyć, a kiedy innego programu

Użyj `bielik-minitron`, gdy:

- potrzebny jest szkic haseł i nagłówków po polsku bez API,
- trzeba krótko przeredagować zdanie albo dopasować ton,
- trzeba wygenerować wiele wariantów w pętli (na przykład 20 do selekcji),
- liczy się czas odpowiedzi bardziej niż niuanse stylu.

Wybierz inny program, gdy:

- tekst jest długi, trudny albo ma ścisły format: `bielik` (11B),
- odpowiedź ma być merytorycznie ostrożna: `bielik` (11B),
- potrzebny jest rejestr formalny albo drugi niezależny głos: `pllum`,
- chodzi o tłumaczenie PL i EN: `translateLocally` albo `argos-translate`,
- tekst ma trafić do publikacji bez redakcji: żaden model, najpierw redakcja i człowiek.

Pełna tabela wyboru i wyniki prób: `references/zastosowania-i-lancuchy.md`.

## Instalacja i ścieżki na serwerze

- Polecenie: `bielik-minitron` w `/danaco-nexus/danaco-programs/bin/bielik-minitron` (skrypt `sh`, jest w PATH).
- Model: `/danaco-nexus/danaco-programs/modele/tekst/bielik-minitron-7b-v3-instruct-gguf/minitron-Bielik-7B-v3.0-Instruct-GGUF.Q5_K_M.gguf`.
- Silnik: `/danaco-nexus/danaco-programs/kod/llama-cpp/program/src/build/bin/llama-completion`
  (`0.5.0-dev`, build 1, commit 308883b).
- Nakładka nie ma `--version`. Polecenie `bielik-minitron --help` wypisuje ściągawkę natychmiast, bez
  ładowania modelu.
- Wyniki zapisuj w katalogu projektu, a pliki tymczasowe w `$TMPDIR`. Katalog `/danaco-nexus/danaco-programs` jest tylko
  do odczytu.

## Zasady uruchamiania

1. **Treść zapytania w cudzysłowie, opcje po niej.** Wszystko po treści trafia do `llama-completion`
   i nadpisuje stałe nakładki (`-c 4096`, `--temp 0.7`).
2. **Pojedynczo i z ograniczeniem zasobów.** Jedna instancja zajmuje około 5,5 GB. Na serwerze
   współdzielonym: `flock plik-blokady nice -n 19 ionice -c3 timeout 300 bielik-minitron "..."`.
3. **Nie zwiększaj liczby wątków.** Domyślne 16 jest właściwe; 32 wątki dały spadek z 7,66 do 0,71 tok/s.
4. **Zawsze licz się z ucięciem.** Odpowiedź dłuższa niż `BIELIK_TOKENY` (domyślnie 400) jest urwana bez
   ostrzeżenia. Wykrywa to `scripts/czysty-wynik.sh` (kod 3).
5. **Brak historii.** Każde wywołanie to nowy proces; historię wklejaj w treść zapytania.
6. **Diagnoza.** Standardowy błąd jest wyciszony. Przy pustym wyniku powtórz z `BIELIK_LOG=1` i `2> log.txt`.

## Najważniejsze zmienne i opcje

| Zmienna lub opcja | Znaczenie |
|---|---|
| `BIELIK_SYSTEM="..."` | rola, ton i format wyjścia |
| `BIELIK_TOKENY=N` (domyślnie 400) | limit długości odpowiedzi |
| `BIELIK_WATKI=N` (domyślnie 16) | liczba wątków |
| `BIELIK_LOG=1` | dziennik llama.cpp z metrykami na stderr |
| `--temp 0.1` do `0.4` | odpowiedzi rzeczowe i powtarzalne |
| `--temp 0.9` do `1.1` | większa różnorodność wariantów |
| `--seed N` | powtarzalność wyniku między wywołaniami |

Pełny opis, w tym `--json-schema`, `--repeat-penalty` i format ChatML: `references/opcje-i-zmienne.md`.

## Przepisy sprawdzalne

Przepisy uruchamiane nie zależą od treści odpowiedzi modelu: sprawdzają obecność niepustego wyniku,
działanie skryptu czyszczącego, brak plików w katalogu HOME i wykrywanie ucięcia.

Ściągawka bez ładowania modelu:

```bash przepis
bielik-minitron --help > pomoc.txt 2>&1
test -s pomoc.txt && echo pomoc-wypisana
# oczekiwane: pomoc-wypisana
```

Hasło reklamowe dla piekarni (model ładuje się i odpowiada):

```bash przepis
# limit: 300
env BIELIK_TOKENY=60 bielik-minitron "Napisz jedno hasło reklamowe dla lokalnej piekarni rzemieślniczej." > wynik.txt
test -s wynik.txt && echo wynik-niepusty
# oczekiwane: wynik-niepusty
```

Skrypt czyszczący zdejmuje znacznik końca odpowiedzi:

```bash przepis
printf 'Warszawa, Kraków, Gdańsk. [end of text]\n' | sh "$SKILL_DIR/scripts/czysty-wynik.sh"
# oczekiwane: Warszawa, Kraków, Gdańsk.
```

Skrypt czyszczący zgłasza ucięcie kodem 3, gdy brakuje znacznika końca:

```bash przepis
printf 'Trzeci punkt urwany w pół sło' | sh "$SKILL_DIR/scripts/czysty-wynik.sh" > /dev/null || echo "UCIETE kod=$?"
# oczekiwane: UCIETE kod=3
```

Model w piaskownicy z pustym katalogiem HOME nie zostawia żadnych plików:

```bash przepis
# limit: 300
mkdir -p home-test
env HOME="$PWD/home-test" BIELIK_TOKENY=40 bielik-minitron "Podaj jedno słowo: stolica Polski." > wynik.txt
echo "plikow-w-home=$(find home-test -type f | wc -l)"
# oczekiwane: plikow-w-home=0
```

Zbyt niski limit tokenów ucina odpowiedź, a skrypt to wykrywa:

```bash przepis
# limit: 300
env BIELIK_TOKENY=5 bielik-minitron "Wymień trzy zalety pracy zdalnej." > surowy.txt
sh "$SKILL_DIR/scripts/czysty-wynik.sh" surowy.txt > czysty.txt || echo "UCIETE"
# oczekiwane: UCIETE
```

Własny prompt systemowy zmienia ton (treść zależy od odpowiedzi modelu):

```bash przepis
# limit: 300
env BIELIK_TOKENY=60 BIELIK_SYSTEM="Jesteś kreatywnym copywriterem. Piszesz krótko, z polotem, bez wykrzykników." \
  bielik-minitron "Zaproponuj nagłówek na stronę główną firmy consultingowej." > naglowek.txt
test -s naglowek.txt && echo naglowek-niepusty
# oczekiwane: naglowek-niepusty
```

Kształt JSON wymuszony gramatyką (zakładany do sprawdzenia na serwerze przed użyciem w produkcji):

```bash przepis-bez-uruchomienia
# powód: opcja --json-schema nie była uruchamiana w tej wersji nakładki, a wynik zależy od odpowiedzi modelu
env BIELIK_TOKENY=120 bielik-minitron "Podaj 3 krótkie hasła reklamowe dla sklepu rowerowego." --temp 0.3 \
  --json-schema '{"type":"array","items":{"type":"string"},"minItems":3,"maxItems":3}' \
  | sh "$SKILL_DIR/scripts/czysty-wynik.sh" | jq -r '.[]'
```

Porównanie z modelem bielik 11B, to samo polecenie jedno po drugim:

```bash przepis-bez-uruchomienia
# powód: wymaga załadowania dwóch modeli po kolei, co zajmuje minuty przy zimnym dysku
env BIELIK_LOG=1 BIELIK_TOKENY=60 bielik-minitron "Napisz jedno zdanie o zaletach pracy zdalnej." 2> log-minitron.txt
env BIELIK_LOG=1 BIELIK_TOKENY=60 bielik "Napisz jedno zdanie o zaletach pracy zdalnej." 2> log-bielik.txt
```

## Jak czytać wynik

Odpowiedź kończy się znacznikiem `[end of text]`, gdy model sam zakończył generację. Brak znacznika
oznacza ucięcie limitem `BIELIK_TOKENY`. Wynik zawsze traktuj jako szkic: sprawdź polszczyznę i
sens, bo model ma słabsze posłuszeństwo instrukcji niż 11B (ignoruje liczbę zdań, myli pola
znaczeniowe, zwraca obiekt zamiast tablicy JSON). Przy pomyłkach generuj więcej wariantów i wybieraj.

## Najczęstsze pułapki

- **Ucięcie bez ostrzeżenia.** Zwiększ `BIELIK_TOKENY` i sprawdzaj kod `scripts/czysty-wynik.sh`.
- **Ignorowanie liczby zdań.** Podawaj limit w tokenach (około 40 do 50 na zdanie) albo wpisz
  ograniczenie w `BIELIK_SYSTEM`.
- **Zbyt wiele wątków.** Powyżej 16 generacja zwalnia dziesięciokrotnie przy obciążonym serwerze.
- **Zimny start.** Pierwsze wywołanie po przerwie może trwać minuty; podnieś `timeout`.
- **Brak historii.** Nie pytaj o `poprzednie` wywołanie.
- **Zmyślone dane.** Nazwy firm, liczby i fakty sprawdzaj; model nie ma dostępu do sieci.
- **JSON w innym kształcie.** Waliduj `jq`, w razie potrzeby użyj `--json-schema`.

Pełna lista objawów i napraw: `references/wydajnosc-i-limity.md`.

## Weryfikacja wyniku

1. Sprawdź, że wynik nie jest pusty (`test -s wynik.txt`).
2. Uruchom `scripts/czysty-wynik.sh`: kod 0 oznacza kompletną odpowiedź, kod 3 ucięcie.
3. Przeczytaj tekst pod kątem polszczyzny, sensu i zgodności z poleceniem; zastosuj korektę
   (`languagetool`, `cspell`) i `typograf`.
4. Przy tekstach na stronę lub do marki dopracuj najlepszy wariant modelem `bielik` albo ręcznie.

## Łączenie z innymi programami

Szkic modelu przechodzi przez `scripts/czysty-wynik.sh`, następnie `languagetool` albo `cspell`,
`typograf` i `fog-pl`. Gotowy tekst można zamienić na mowę przez `piper` albo lektory wyższej jakości
(`moss-tts`, `chatterbox`, `python-lektor-voxcpm`) i znormalizować `ffmpeg-normalize`. Dane strukturalne
trafiają do `jq`. Szczegóły łańcuchów: `references/zastosowania-i-lancuchy.md`.

## Szacowanie czasu i budżetu tokenów

Prędkość generacji to około 8,3 tokena na sekundę przy 16 wątkach na wolnym serwerze. Z tego wynikają
rzędy wielkości, które pozwalają dobrać `BIELIK_TOKENY` i `timeout` bez zgadywania:

| Rodzaj tekstu | Sensowny `BIELIK_TOKENY` | Orientacyjny czas generacji |
|---|---|---|
| jedno hasło reklamowe | 40 do 60 | kilka sekund |
| nagłówek z podtytułem | 60 do 80 | około 10 sekund |
| trzy do pięciu nazw | 60 do 100 | 10 do 15 sekund |
| dwa do trzech zdań opisu | 120 do 160 | 15 do 20 sekund |
| przeredagowanie jednego zdania | 80 do 120 | 10 do 15 sekund |
| krótki obiekt JSON | 120 do 200 | 15 do 25 sekund |
| domyślny limit 400 | 400 | około 50 sekund |

Do czasu generacji dolicz ładowanie modelu (5,29 GB z dysku). Przy zimnym dysku pierwsze wywołanie
trwa minuty, kolejne są szybsze. Dlatego `timeout 300` jest dobrym punktem wyjścia dla pojedynczego
wywołania, a dla serii wariantów w pętli ustaw limit osobno na każde wywołanie.

Reguła kciuka dla zdań: około 40 do 50 tokenów na zdanie. Model nie trzyma liczby zdań, więc to limit
tokenów, a nie polecenie „napisz dwa zdania”, naprawdę ogranicza długość.

## Wzorce zapytań

Skuteczne zapytanie do małego modelu jest konkretne, krótkie i ma ustalony format wyjścia. Poniższe
wzorce są punktem wyjścia; wartości w nawiasach kwadratowych zastąp własnymi.

### Hasła reklamowe

Treść zapytania: „Napisz [liczba] różnych haseł reklamowych dla [rodzaj firmy]. Każde w osobnym
wierszu, bez numeracji, do [liczba] słów.” Ton ustaw w `BIELIK_SYSTEM`, np. „Jesteś kreatywnym
copywriterem. Piszesz krótko, z polotem, bez wykrzykników.”

### Nagłówek na stronę

Treść zapytania: „Zaproponuj nagłówek na stronę główną [rodzaj firmy] skierowanej do [odbiorca].” Podaj
odbiorcę, bo bez niego model produkuje ogólniki. Zwiększ `--temp` do 0.9, jeśli potrzebujesz
różnorodności.

### Lista nazw

Treść zapytania: „Podaj [liczba] propozycji nazw dla [produkt]. Nazwy po polsku, jedna do trzech słów.”
Nazwy sprawdź ręcznie pod kątem istniejących marek, bo model nie ma dostępu do sieci.

### Przeredagowanie zdania

Treść zapytania: „Przeredaguj to zdanie tak, aby brzmiało [ton]: [zdanie].” Podaj jedno zdanie naraz.
Dłuższy tekst dostaje model `bielik` (11B).

### Warianty do wyboru

Uruchom to samo zapytanie wielokrotnie z różnymi `--seed` i `--temp 0.9` do `1.1`. Każde wywołanie to
osobny proces, więc ziarno zmieniasz w pętli powłoki, a wyniki zbierasz do osobnych plików. Z kilkunastu
wariantów wybierasz najlepszy, a resztę odrzucasz.

### Krótki JSON

Treść zapytania: „Podaj [liczba] [czego] jako tablicę JSON ciągów znaków.” Dodaj `--temp 0.3`. Wynik
waliduj `jq`. Gdy kształt nie jest zgodny, użyj `--json-schema` (patrz `references/opcje-i-zmienne.md`)
i sprawdź działanie na serwerze przed użyciem produkcyjnym.

### Przykład stylu

Model bez API zależy od promptu. Wklej do zapytania jeden lub dwa przykłady oczekiwanego stylu, np.
dwa istniejące hasła firmy, i dopiero potem poproś o nowe. To najtańszy sposób poprawy wyniku.

## Czego nie pytać

- O fakty, liczby, daty i nazwy firm: model nie ma sieci i zmyśla.
- O długie teksty z ustaloną strukturą: bierze je `bielik` (11B).
- O pisma formalne i urzędowe: rejestr formalny to `pllum`.
- O tłumaczenie: `translateLocally` albo `argos-translate`.
- O poprzednie odpowiedzi: nie ma historii między wywołaniami.
- O treści gotowe do publikacji bez redakcji: wynik to zawsze szkic.

## Typowe zlecenia i sposób wykonania

### Zlecenie: „Daj pomysły na hasła”

1. Ustal rodzaj firmy, odbiorcę i ton. Brak tych danych oznacza ogólniki.
2. Wywołaj program 5 do 10 razy z `--temp 0.9` i różnymi `--seed`, `BIELIK_TOKENY=60`.
3. Przepuść każdy wynik przez `scripts/czysty-wynik.sh`.
4. Odrzuć wyniki urwane (kod 3), powtórzone i niegramatyczne.
5. Zgłoś zamawiającemu 3 do 5 najlepszych jako szkice do redakcji.

### Zlecenie: „Skróć albo przeredaguj to zdanie”

1. Wklej zdanie w cudzysłowie do zapytania z wyraźnym poleceniem tonu.
2. Ustaw `--temp 0.3`, żeby wynik był stabilny.
3. Porównaj wynik z oryginałem pod kątem sensu; model potrafi zmienić znaczenie.
4. Przepuść wynik przez `languagetool` albo `cspell` i `typograf`.

### Zlecenie: „Zaproponuj nazwy”

1. Podaj opis produktu, odbiorcę i ograniczenia (liczba słów, język).
2. Wygeneruj 2 do 3 serii po 5 nazw, żeby mieć wybór.
3. Zgłoś, że nazwy wymagają sprawdzenia dostępności i podobieństwa do istniejących marek.

### Zlecenie: „Krótki opis produktu”

1. Podaj cechy produktu jako listę w treści zapytania. Model nie zna produktu.
2. Ustaw `BIELIK_TOKENY` na 120 do 160.
3. Zweryfikuj, czy opis nie dodaje cech, których nie podano. Dodane cechy usuń.

### Zlecenie: „Dane w formacie JSON”

1. Poproś o tablicę ciągów albo prosty obiekt, nie o głęboką strukturę.
2. Użyj `--temp 0.3`; wynik przepuść przez `scripts/czysty-wynik.sh` i `jq`.
3. Gdy model zwraca obiekt zamiast tablicy, zmień zapytanie albo użyj `--json-schema`.

## Tablica objawów i napraw

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| wynik pusty | błąd nakładki lub modelu, stderr wyciszony | powtórz z `BIELIK_LOG=1` i `2> log.txt`, przeczytaj log |
| odpowiedź urwana w pół słowa | limit `BIELIK_TOKENY` | zwiększ limit; `scripts/czysty-wynik.sh` zgłosi kod 3 |
| generacja bardzo wolna | za dużo wątków albo obciążony serwer | wróć do 16 wątków; 32 dały 0,71 tok/s zamiast 7,66 |
| pierwsze wywołanie trwa minuty | zimny dysk | podnieś `timeout`, nie przerywaj |
| model ignoruje liczbę zdań | słabsze posłuszeństwo instrukcji | ogranicz tokenami albo wpisz limit w `BIELIK_SYSTEM` |
| JSON w złym kształcie | model zwraca obiekt zamiast tablicy | `--json-schema`, walidacja `jq` |
| ten sam wynik przy każdym wywołaniu | stałe ziarno | zmień `--seed` lub podnieś `--temp` |
| zbyt różne wyniki przy tym samym poleceniu | wysoka temperatura | obniż `--temp` do 0.1 – 0.4 i ustal `--seed` |
| zmyślone dane | brak dostępu do sieci | sprawdź fakty ręcznie, nie pytaj o fakty |
| zapisane pliki w HOME | uruchomienie bez piaskownicy | użyj pustego `HOME`, jak w przepisie sprawdzającym |

## Lista kontrolna przed uruchomieniem

- [ ] Treść zapytania jest w cudzysłowie, a opcje stoją po niej.
- [ ] Zadanie mieści się w krótkim tekście; długie zadania idą do `bielik`.
- [ ] `BIELIK_TOKENY` odpowiada oczekiwanej długości (tabela wyżej).
- [ ] Ton i rola zapisane w `BIELIK_SYSTEM`, jeśli domyślne nie wystarczą.
- [ ] Jedna instancja naraz; przy serwerze współdzielonym `flock`, `nice`, `ionice` i `timeout`.
- [ ] Liczba wątków nie została zwiększona ponad 16.
- [ ] Wyniki trafiają do katalogu projektu lub `$TMPDIR`.

## Lista kontrolna po wygenerowaniu

- [ ] Wynik nie jest pusty.
- [ ] `scripts/czysty-wynik.sh` zwrócił kod 0.
- [ ] Polszczyzna i sens sprawdzone, korekta wykonana.
- [ ] Fakty, liczby i nazwy zweryfikowane niezależnie od modelu.
- [ ] Wybrano jeden wariant z kilku, a nie pierwszy z brzegu.
- [ ] Zamawiający dostał informację, że to szkic wymagający redakcji.

## Wzór odpowiedzi dla zamawiającego

Odpowiedź ma być krótka i uczciwa co do statusu tekstu. Elementy:

1. Wynik: wybrane warianty, w kolejności polecenia.
2. Parametry: `--temp`, `BIELIK_TOKENY`, liczba wygenerowanych wariantów.
3. Status: szkic, który nie przeszedł redakcji.
4. Ostrzeżenia: elementy do sprawdzenia (nazwy marek, fakty, liczby).
5. Propozycja: dopracowanie najlepszego wariantu modelem `bielik` albo ręcznie.

## Rozstrzyganie wyboru modelu

- Hasło, nagłówek lub nazwa, liczy się szybkość: `bielik-minitron`.
- Tekst o długości akapitu lub dłuższy: `bielik`.
- Rejestr formalny, pismo, uzasadnienie: `pllum`.
- Drugi niezależny głos przy ważnym tekście: `bielik` i `pllum` na tym samym zapytaniu.
- Wątpliwość, czy mały model wystarczy: wygeneruj próbkę `bielik-minitron`; jeśli ignoruje
  instrukcje albo myli sens, przejdź do `bielik`.

## Ilustracje wywołań

Poniższe bloki są ilustracjami i nie są uruchamiane przez test paczki. Pokazują sposób składania
poleceń z elementów opisanych wyżej.

Seria wariantów z różnymi ziarnami, każdy wynik w osobnym pliku:

```bash
for ziarno in 1 2 3 4 5 6 7 8; do
  env BIELIK_TOKENY=60 bielik-minitron "Napisz jedno hasło reklamowe dla lokalnej piekarni." \
    --temp 1.0 --seed "$ziarno" > "wariant-$ziarno.txt"
done
```

Wywołanie na serwerze współdzielonym, z blokadą, obniżonym priorytetem i limitem czasu:

```bash
flock blokada-modelu nice -n 19 ionice -c3 timeout 300 \
  env BIELIK_TOKENY=120 bielik-minitron "Napisz dwa zdania opisu produktu: rower miejski." > opis.txt
```

Odrzucenie wyników urwanych w serii:

```bash
for plik in wariant-*.txt; do
  sh "$SKILL_DIR/scripts/czysty-wynik.sh" "$plik" > "czysty-$plik" || rm "czysty-$plik"
done
```

W ostatnim bloku pozostają tylko kompletne odpowiedzi; urwane znikają razem z plikami pośrednimi.

## Redakcja szkicu

Wynik małego modelu przechodzi przez redakcję przed przekazaniem dalej. Kolejność jest stała, bo
poprawka wcześniejszego kroku unieważnia kolejny.

1. **Sens i zgodność z poleceniem.** Czy tekst odpowiada na zadanie, czy nie zmienił znaczenia
   przeredagowywanego zdania, czy nie dodał faktów.
2. **Fakty i nazwy.** Każda nazwa firmy, liczba i data wymaga sprawdzenia poza modelem.
3. **Polszczyzna.** Ortografia, interpunkcja i składnia: `languagetool` albo `cspell`.
4. **Typografia.** Cudzysłowy, półpauzy, spacje nierozdzielające: `typograf`.
5. **Ton i spójność.** Wybrany wariant ma pasować do rejestru marki; w razie potrzeby przepisz go
   ręcznie albo dopracuj modelem `bielik`.
6. **Powtórzenia i klisze.** Hasła modelu bywają ogólne; zastąp ogólnik konkretem z opisu firmy.

## Słownik pojęć

- **Kwantyzacja Q5_K_M:** sposób zapisu wag modelu w mniejszej liczbie bitów, który zmniejsza
  rozmiar pliku do 5,29 GB kosztem niewielkiego spadku jakości.
- **GGUF:** format pliku modelu używany przez `llama.cpp`.
- **Token:** jednostka tekstu liczona przez model; polskie słowo to zwykle więcej niż jeden token.
- **Temperatura (`--temp`):** parametr losowości; niska daje rzeczowe i powtarzalne odpowiedzi,
  wysoka większą różnorodność.
- **Ziarno (`--seed`):** wartość startowa losowania; to samo ziarno i te same ustawienia dają
  powtarzalny wynik.
- **Prompt systemowy (`BIELIK_SYSTEM`):** instrukcja roli i tonu, poprzedzająca zapytanie.
- **Znacznik końca (`[end of text]`):** sygnał, że model sam zakończył odpowiedź; jego brak oznacza
  ucięcie limitem tokenów.
- **ChatML:** format wiadomości czatu, którym nakładka opakowuje zapytanie.
- **Zimny start:** pierwsze wywołanie po przerwie, gdy model jest dopiero wczytywany z dysku.

## Granice zastosowania

Program nadaje się do szkiców i wariantów. Nie jest źródłem faktów, nie prowadzi rozmowy z
pamięcią, nie tłumaczy i nie zastępuje redaktora. Jeśli zlecenie wymaga publikacji bez redakcji,
poinformuj zamawiającego, że przed publikacją potrzebna jest weryfikacja przez człowieka. Jeśli
zlecenie wymaga ścisłego formatu, długiego tekstu albo ostrożnej odpowiedzi, wybierz `bielik`.

## Pliki paczki

- `references/opcje-i-zmienne.md`: sięgnij po nią, gdy układasz wywołanie z własnym tonem, temperaturą,
  limitem albo ziarnem, diagnozujesz pusty wynik lub uruchamiasz program w piaskownicy agenta.
- `references/wydajnosc-i-limity.md`: sięgnij po nią, gdy planujesz budżet czasu, porównujesz z modelem
  `bielik` albo odpowiedź jest wolna, ucięta lub nie trzyma się instrukcji.
- `references/zastosowania-i-lancuchy.md`: sięgnij po nią, gdy zlecenie to konkretny rodzaj tekstu albo
  budujesz łańcuch redakcyjny z korektą, typografią i lektorem.
- `scripts/czysty-wynik.sh`: uruchom go na wyniku modelu, żeby zdjąć znacznik końca i wykryć ucięcie.

## Licencja programu

Model Bielik Minitron 7B v3.0 Instruct (SpeakLeash, ACK Cyfronet AGH) jest wydany na licencji Apache
License 2.0 według karty modelu (`README-hf.md`, pole `license: apache-2.0`), więc użycie komercyjne jest
dozwolone. Silnik `llama.cpp` jest na licencji MIT. Wygenerowany tekst można wykorzystywać komercyjnie,
ale odpowiedzialność za prawdziwość i oryginalność treści, na przykład za przypadkową zbieżność z cudzym
hasłem, spoczywa na użytkowniku.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `bielik-minitron` · danaco-id-0032 · plik `SKILL.md`
