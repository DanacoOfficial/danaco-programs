---
skill: bielik-minitron
danaco-id: danaco-id-0032
program: bielik-minitron
plik: references/wydajnosc-i-limity.md
temat: "Czas odpowiedzi, porównanie z modelem bielik 11B, wątki, limity i typowe błędy jakości"
---

# bielik-minitron: wydajność, porównanie i limity

## Kiedy czytać ten plik

Czytaj ten plik, gdy planujesz budżet czasu wywołania, gdy wybierasz między `bielik-minitron` a `bielik`
albo `pllum`, gdy odpowiedź jest zbyt wolna, ucięta lub nie trzyma się instrukcji oraz gdy musisz
powiedzieć odbiorcy, czego model nie potrafi. Wszystkie liczby pochodzą z pomiarów na serwerze
ns341156 z 28 września 2026, wykonanych z 16 wątkami przy obciążeniu serwera od 3 do 9.

## Zmierzone metryki

- Generacja: od 7,65 do 8,73 tokena na sekundę, średnio około 8,3, czyli około 0,12 s na token.
- Wczytanie promptu: od 69 do 88 tokenów na sekundę, około 1 s na typowe polecenie z promptem
  systemowym.
- `load time` przy ciepłej pamięci podręcznej systemu: od 0,26 do 0,30 s (jednorazowo 1,15 s).
- Reguła budżetu: czas procesu to około 1 s plus 0,12 s na każdy token odpowiedzi. Przy
  `BIELIK_TOKENY=400` daje to około 50 s. Przy zimnym dysku dolicz rzędu 100 s; to szacunek z modelu 11B,
  bo zimnego startu 7B nie zmierzono. Limit `timeout 300` wystarcza z zapasem.
- Krótkie zadania mieszczą się w kilku sekundach: hasło 2 do 5 s, lista pięciu nazw około 7 s,
  opis na 150 tokenów około 19 s (czas procesu, bez czekania na blokadę).

Przy `mmap` strony modelu doczytują się w trakcie pierwszego `prompt eval`, więc zimny start objawia się
tam, a nie w `load time`. Pierwsze wywołanie po dłuższej przerwie może więc trwać minuty, a kolejne
od razu wracają do kilku sekund.

## Porównanie z modelem bielik 11B

To samo polecenie `Napisz jedno zdanie o zaletach pracy zdalnej.`, te same 60 tokenów, jedno po drugim:

| Miara | bielik-minitron 7B Q5_K_M | bielik 11B Q4_K_M |
|---|---|---|
| plik GGUF | 5,29 GB | 6,72 GB |
| `load time` (pamięć podręczna ciepła) | 0,26 s | 1,70 s |
| prompt eval (67 tokenów) | 87 tok/s | 116 tok/s |
| eval (59 tokenów) | 8,45 tok/s | 6,39 tok/s |
| czas procesu | 8,0 s | 11,6 s |
| wynik | pełne zdanie ze znacznikiem `[end of text]` | ucięte na 60 tokenach |

Przyspieszenie generacji wynosi 1,32 razy i odpowiada mniej więcej stosunkowi rozmiarów plików (1,27).
Generacja zależy od liczby bajtów czytanych z pamięci na token, a nie od liczby parametrów, więc
kwantyzacja Q5 zjada część przewagi modelu 7B. Program jest szybszy o około jedną czwartą, a nie
wielokrotnie. Wczytywanie promptu jest wolniejsze niż w 11B (około 70 do 88 wobec około 116 tok/s),
więc przy bardzo długim poleceniu wejściowym przewaga maleje.

## Wątki

| Ustawienie | Szybkość generacji |
|---|---|
| 4 wątki | 7,66 tok/s |
| 32 wątki (wszystkie sprzętowe) | 0,71 tok/s, czyli 1,4 s na token |

Generacja jest ograniczona przepustowością pamięci. Nadmiar wątków nie przyspiesza, a przy innych
procesach na serwerze potrafi spowolnić dziesięciokrotnie. Zostaw domyślne 16, a na mocno obciążonym
serwerze rozważ 8.

## Jak skrócić czas

1. Obniż `BIELIK_TOKENY`: to najsilniejszy czynnik.
2. Skróć `BIELIK_SYSTEM`: każde około 80 tokenów wejścia to około 1 s.
3. Wywołuj jedno po drugim, żeby model pozostawał w pamięci podręcznej dysku.
4. Pisz ścisłe polecenia: `jedno zdanie`, `bez wyjaśnień`.
5. Nie zwiększaj liczby wątków.

## Mocne strony

- Szybsza generacja niż w 11B i mniejszy plik, więc mniej pamięci i krótsze ładowanie z zimnego dysku.
- Poprawna polszczyzna w hasłach, listach, przeredagowaniu urzędowego zdania i opisach produktu.
- Przy domyślnej temperaturze 0,7 powtórzone polecenie daje różne warianty: `Kawa na Starówce` i
  `Kawa i Klimat` przy prośbie o nazwę kawiarni w Poznaniu. Model 11B trzy razy zwrócił tę samą nazwę.
  Przy dwóch próbach to obserwacja, nie reguła, więc dla pewnej różnorodności dodaj `--temp 1.0` albo
  wymień poprzednie propozycje w zapytaniu. Do powtarzalności służy `--seed 42`.

## Słabsze strony

- Gorzej trzyma się instrukcji i sensu. Poproszony o potwierdzenie jednym słowem odpisał
  `Siedemdziesiąt siedem`. Zapytany o nieistniejący kontekst odpowiedział echem pytania, a model 11B
  poprawnie odpowiedział, że liczby nie podano.
- Pomyłki znaczeniowe: na liście nazw sklepu z roślinami pojawił się `Sadowniczy Raj`.
- Zamiast żądanej tablicy JSON zwrócił obiekt `{"Hasła":[...]}`.
- Zignorował polecenie `2-3 zdania`: model wykorzystał wszystkie 149 tokenów i urwał trzecie zdanie.
  Dla 7B podawaj limit w tokenach (około 40 do 50 tokenów na zdanie opisowe) albo dopisz w
  `BIELIK_SYSTEM` `najwyżej 2 zdania`.

## Limity

- Okno kontekstu 4096 tokenów, wspólne dla promptu i odpowiedzi.
- Brak dostępu do sieci, narzędzi i faktów bieżących; wiedza pochodzi z treningu.
- Model może zmyślać nazwy firm, liczby i dane, więc sprawdzaj je przed użyciem.
- Jedna instancja naraz, około 5,5 GB pamięci.
- Nie używaj do długich artykułów (400 tokenów to około 50 s, tysiąc słów to kilka minut), liczb,
  faktów, aktualnych danych, kodu ani wielu równoległych procesów.

## Błędy jakości i naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| ignoruje liczbę zdań | 7B słabiej trzyma instrukcję | powtórz w `BIELIK_SYSTEM`, obniż `--temp`, podaj limit tokenów |
| JSON w innym kształcie | jak wyżej | `jq -r '.. | strings'`, walidacja `jq`, `--json-schema` |
| bardzo wolno, 1 tok/s lub mniej | wątki powyżej 16 albo obciążony serwer | `BIELIK_WATKI=16` albo 8, uruchom później |
| pierwsze wywołanie trwa minuty | model czytany z zimnego dysku | wyższy `timeout`, kolejne wywołania od razu |
| sensowna odpowiedź na poprzednie pytanie nie istnieje | brak historii | wklej historię do treści zapytania |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `bielik-minitron` · danaco-id-0032 · plik `references/wydajnosc-i-limity.md`
