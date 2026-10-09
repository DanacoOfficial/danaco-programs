---
skill: bielik
danaco-id: danaco-id-0031
program: bielik
plik: references/wydajnosc-i-czasy.md
temat: "Wydajność bielik na CPU: tempo generacji, zimny i ciepły cache, budżet czasu, wątki, porównanie z Minitron 7B"
---

# Wydajność i czasy `bielik`

## Kiedy czytać ten plik

Czytaj ten plik, gdy planujesz wywołanie `bielik` w zadaniu z limitem czasu, gdy wywołanie trwa dłużej,
niż oczekiwano, gdy trzeba dobrać `BIELIK_TOKENY` albo `BIELIK_WATKI`, albo gdy wybierasz między modelem
11B a mniejszym modelem 7B. Pomiary pochodzą z serwera danaco-nexus z 01–02.10.2026.

## Spis treści

1. Tempo generacji i przetwarzania promptu
2. Zimny i ciepły cache dysku
3. Zestawienie zmierzonych czasów
4. Reguła planowania limitu czasu
5. Liczba wątków
6. Pamięć i uruchamianie ciężkiego procesu
7. Bielik 11B czy Minitron 7B

## 1. Tempo generacji i przetwarzania promptu

`bielik` liczy na CPU (log pokazuje `n_threads = 16 (n_threads_batch = 16) / 32` i pełny zestaw rozszerzeń
procesora, w tym AVX512 i FMA). Generacja trwa około 6,4–6,8 tokenu na sekundę niezależnie od długości
promptu i liczby wątków; rejestr podaje „około 6 tokenów na sekundę”, co pomiar potwierdził
(`eval time: 6,78 tokens per second`, w innym wywołaniu `6,41`). Przetwarzanie samego promptu jest
wyraźnie szybsze: 119–135 tokenów na sekundę. Wąskim gardłem każdego wywołania jest więc generacja
odpowiedzi, a nie czytanie pytania.

W późniejszym pomiarze z 02.10.2026 przy obciążonym serwerze (8 wątków, obciążenie 3–11) model 11B dał
4,4 tokenu na sekundę w generacji i 71 tokenów na sekundę w przetwarzaniu promptu. Tempo zależy zatem od
obciążenia serwera; podane liczby traktuj jako rząd wielkości.

Metryki konkretnego wywołania odczytasz z dziennika `llama.cpp`: ustaw `BIELIK_LOG=1` i przekieruj
standardowy strumień błędów do pliku.

```bash przepis
env BIELIK_TOKENY=30 BIELIK_LOG=1 nice -n 19 timeout 600 bielik "Podaj jedno słowo: kolor nieba." > odpowiedz.txt 2> log.txt
grep -q 'tokens per second' log.txt && echo metryki-w-dzienniku
# limit: 700
# oczekiwane: metryki-w-dzienniku
```

W dzienniku szukaj wierszy `load time` (ładowanie modelu), `prompt eval` (przetwarzanie pytania) i `eval time`
(generacja). Dzięki nim rozstrzygniesz, czy wolne wywołanie to koszt ładowania, czy samej generacji,
zamiast zgadywać z łącznego czasu.

## 2. Zimny i ciepły cache dysku

Plik modelu ma około 7 GB. Czas ładowania zależy od tego, czy system ma go jeszcze w pamięci
podręcznej:

- **zimny cache** — pierwsze wywołanie w sesji: 136,4 s (samo ładowanie plus krótka generacja); w innym
  pomiarze 98,1 s po przerwie, gdy cache częściowo wystygł;
- **ciepły cache** — wywołanie bezpośrednio po poprzednim: `load time` 1,6 s, a całe wywołanie z 150
  tokenami 24,3 s, czyli ponad pięć razy szybciej niż pierwsze.

Różnica wynosi ponad 80 razy w samym czasie ładowania. Wniosek: gdy zadanie wymaga kilku wywołań
`bielik`, wykonaj je jedno po drugim, bez długich przerw. Pierwsze wywołanie planuj z dużym zapasem
czasu, drugie i kolejne będą znacznie krótsze.

## 3. Zestawienie zmierzonych czasów

| Przypadek | `BIELIK_TOKENY` | Stan cache | Czas |
|---|---|---|---|
| pierwsze wywołanie w sesji | 60 | zimny | 136,4 s |
| drugie wywołanie pod rząd | 150 | ciepły | 24,3 s |
| `--temp 0.1`, trzy miasta | 40 | ciepły | 10,8 s |
| trzy punkty (odpowiedź ucięta) | 200 | ciepły | 35,2 s |
| zapamiętaj liczbę, po przerwie | 40 | częściowo wystygnięty | 98,1 s |
| zapytanie zaraz potem | 40 | ciepły | 9,3 s |
| pełny domyślny limit | 400 | ciepły | 66,9 s |
| lista pięciu pozycji | 150 | ciepły | 11,5 s |

## 4. Reguła planowania limitu czasu

Przy ciepłym cache czas rośnie mniej więcej liniowo z liczbą wygenerowanych tokenów: około 0,15–0,16 s na
token (`eval time` 62,25 s dla 399 tokenów w przypadku pełnego domyślnego limitu). Przy zimnym cache
doliczaj do 130 s na ładowanie modelu. Z tego wynika:

| Oczekiwana odpowiedź | Zapas czasu |
|---|---|
| hasło lub nagłówek (do 60 tokenów) | ciepły: poniżej 15 s; zimny: do około 150 s |
| opis produktu (do 150 tokenów) | ciepły: około 25 s; zimny: do około 160 s |
| pełny domyślny limit (400 tokenów) | ciepły: około 67 s; zimny: do około 200 s |

`timeout 300` ma zapas nawet na zimny start z odpowiedzią bliską domyślnemu limitowi 400 tokenów.
Odpowiedź na około 300 słów polskiego tekstu to 1,5–2 minuty. Polskie słowo to mniej więcej 1,5–2
tokenu, więc limit `BIELIK_TOKENY` ustaw z zapasem względem oczekiwanej liczby słów.

## 5. Liczba wątków

Zmienna `BIELIK_WATKI` (domyślnie 16) prawie nie zmienia szybkości generacji. Pomiar: 4 wątki dały 6,82
tokenu na sekundę, a 32 wątki (wszystkie rdzenie serwera) — 6,39, czyli praktycznie bez różnicy,
a przy 32 nieznacznie wolniej. Generacja token po tokenie jest ograniczona głównie przepustowością
pamięci, nie liczbą rdzeni. Podnoszenie `BIELIK_WATKI` ponad wartość domyślną tylko zabiera wątki innym
procesom na współdzielonym serwerze. Realny wpływ na czas mają długość odpowiedzi (`BIELIK_TOKENY`) i stan
cache dysku.

## 6. Pamięć i uruchamianie ciężkiego procesu

Model po wczytaniu zajmuje około 7 GB pamięci, a proces zajmuje znaczną część wątków (16 z 32). Podczas
testów dostępne było 115 GB, więc pojedynczy proces jest bezpieczny, ale nie uruchamiaj dwóch instancji
`bielik` równolegle bez sprawdzenia wolnej pamięci. Zalecany sposób uruchomienia ciężkiego procesu:

```bash
flock /danaco-nexus/danaco-cache/blokady/ciezki-proces.lock nice -n 19 ionice -c3 timeout 300 bielik "Napisz trzy hasła dla piekarni z Krakowa."
```

Blokada `flock` zapewnia, że ciężki proces jest jeden naraz, a `nice` i `ionice` obniżają jego priorytet
wobec innych zadań. Domyślny limit uruchomienia w piaskownicy agenta wynosi 600 s, więc zimne pierwsze
wywołanie (136 s) mieści się w nim z zapasem.

## 7. Bielik 11B czy Minitron 7B

Porównanie z 02.10.2026 (8 wątków, obciążenie serwera 3–11) modelu `bielik` (11B Q4_K_M) z
mniejszym `bielik-minitron` (7B Q5_K_M):

| Zadanie | Bielik 11B Q4_K_M | Minitron 7B Q5_K_M |
|---|---|---|
| generacja | 4,4 tok/s | 5,4 tok/s |
| przetwarzanie promptu | 71 tok/s | 39 tok/s |
| wczytanie (ciepła pamięć) | 1,7 s | 0,4 s |
| korekta pięciu błędów | 5/5 | 5/5 (lepszy styl) |
| odmowa bez danych w kontekście | tak | tak (z dopiskiem) |
| zmyślanie faktów bez kontekstu | tak | tak |

Długie konteksty, na przykład streszczanie dokumentów, lepiej powierzyć modelowi 11B: szybciej czyta prompt
i lepiej trzyma wątek. Krótkie generacje w pętli wykona szybciej `bielik-minitron`. Na tym serwerze oba
modele dają kilka tokenów na sekundę.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `bielik` · danaco-id-0031 · plik `references/wydajnosc-i-czasy.md`
