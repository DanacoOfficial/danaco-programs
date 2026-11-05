---
skill: quicktype
danaco-id: danaco-id-0843
program: quicktype
plik: references/przyklady-dryf-kontraktu.md
temat: "Rozpracowany przykład: wykrycie zmiany formatu dostawcy różnicą schematów i bezpieczna regeneracja"
---

# Przykład: dostawca zmienił format, kontrakt to wykrywa

Kiedy czytać ten plik: gdy zewnętrzne API zmienia odpowiedzi bez zapowiedzi; gdy po aktualizacji
zależności lub dostawcy konwerter zaczyna odrzucać dane; gdy trzeba zdecydować, czy regenerować typy.

## Zlecenie

Aplikacja czyta faktury z API partnera. Kontrakt (40 próbek, poprawki, schemat) jest w repozytorium. Co
tydzień zapisujemy 12 nowych odpowiedzi. Dziś ktoś zgłasza, że „liczby się sklejają”. Trzeba ustalić, co się
zmieniło, i zdecydować, co robić.

## Krok 1: konwerter ścisły mówi, że coś jest nie tak

```bash
node $SKILL_DIR/scripts/pomiar-odrzucen.mjs src/wygenerowane/faktura.gen.ts Faktura nowe
```

```
{"ok":0,"odrzucone":12,"powody":{"Invalid value for key \"kwota_brutto\" on Faktura. Expected number ":12}}
```

Wszystkie 12 nowych odpowiedzi odrzucone z jednego powodu. To nie jest losowy błąd danych, tylko
zmiana formatu w polu `kwota_brutto`. Konwerter ścisły zadziałał jak czujnik, bo odrzuca także nowe
pola. Wersja tolerancyjna przepuściłaby nowe pola, ale typ `kwota_brutto` i tak zawiódłby.

## Krok 2: schemat wskazuje pola i reguły

```bash
args=(); for f in nowe/*.json; do args+=(-i "$f"); done
jsonschema -F $'{error.json_path}\t{error.validator}\t{error.message}\n' "${args[@]}" \
  src/wygenerowane/schemat.json 2>&1 | sort | uniq -c | sort -rn | head -4
```

```
     12 $	additionalProperties	Additional properties are not allowed ('waluta' was unexpected)
      6 $.rabat_procent	type	None is not of type 'number'
      1 $.kwota_brutto	type	'84.54' is not of type 'number'
      1 $.kwota_brutto	type	'70.72' is not of type 'number'
```

Pozostałe wiersze `$.kwota_brutto type` mają inne wartości, po jednym na odpowiedź.

Trzy zmiany: nowe pole `waluta`, `rabat_procent` bywa `null`, `kwota_brutto` jest napisem.

## Krok 3: różnica schematów w jednym poleceniu

Schemat z dotychczasowych próbek obok schematu z dotychczasowych i nowych:

```bash
flagi="--top-level Faktura --no-enums --no-integer-strings --no-boolean-strings --no-uuids --quiet"
quicktype -l schema $flagi kontrakt/probki/*.json -o stary.json
quicktype -l schema $flagi kontrakt/probki/*.json nowe/*.json -o nowy.json
python3 $SKILL_DIR/scripts/roznica-schematow.py stary.json nowy.json
```

```
ZMIANA TYPU Faktura.kwota_brutto: number -> number | string
ZMIANA TYPU Faktura.rabat_procent: number -> null | number
DODANO Faktura.waluta: string (opcjonalne)
```

Kod wyjścia 1. Ten sam przebieg w CI zatrzymuje zatwierdzenie nowych próbek, dopóki ktoś nie podejmie
decyzji. Porównanie schematu z **tymi samymi** starymi próbkami i z starymi razem z nowymi eliminuje
szum: różnice wynikają wyłącznie z nowych danych, a nie z innej liczby próbek.

## Krok 4: decyzja (człowiek lub właściciel API), nie regeneracja

| Zmiana | Pytanie | Możliwe odpowiedzi |
|---|---|---|
| `kwota_brutto` liczba na napis | błąd dostawcy czy nowy format? | napisać do dostawcy; albo przyjąć nowy format |
| `rabat_procent` bywa `null` | brak rabatu czy brak danych? | zwykle poprawka: `null \| number` |
| nowe pole `waluta` | czy aplikacja go potrzebuje? | tolerancyjny konwerter albo nowe pole w modelu |

Zasada: **nie regenerujesz typów tylko dlatego, że generator to umożliwia.** Regeneracja z nowych
próbek wchłonęłaby błąd dostawcy do kontraktu, a konwerter przestałby go zgłaszać.

## Krok 5a: format uznany za poprawny: poprawki i regeneracja

Do `poprawki.json` dochodzą dwa wiersze `ustaw`:

```json
"Faktura.kwota_brutto": {"type": "string", "pattern": "^[0-9]+\\.[0-9]{2}$"},
"Faktura.rabat_procent": {"anyOf": [{"type": "null"}, {"type": "number"}]}
```

```bash
bash $SKILL_DIR/scripts/zbuduj-typy.sh -p kontrakt/wszystkie -t Faktura -o src/wygenerowane \
  -d kontrakt/poprawki.json -l ts
tsc -p .
```

```
src/rozliczenie.ts(5,21): error TS2345: Argument of type 'string' is not assignable to parameter of type 'number'.
```

Kompilator wskazuje **jedyne** miejsce w kodzie konsumenta, które zakładało liczbę
(`Math.round(faktura.kwota_brutto)`). Zmiana typu pola, której nikt nie zauważyłby w przeglądzie 200
wierszy wygenerowanego kodu, kończy się jednym błędem kompilacji. Poprawka w kodzie: parsowanie napisu
dziesiętnego w jednym miejscu (funkcja z testem, mierzona przez `danaco-quality-check --quality`).

Uwaga o okresie przejściowym: nowy konwerter, w którym `kwota_brutto` jest napisem, odrzuca **stare**
odpowiedzi (zmierzone: 40 z 40 starych próbek odrzucone, 12 z 12 nowych przyjętych). Jeśli oba formaty
współistnieją, pole opisz unią: `{"anyOf": [{"type": "number"}, {"type": "string", "pattern": "..."}]}`.

## Krok 5b: format uznany za błąd dostawcy

Nowe próbki nie wchodzą do `kontrakt/probki`. Zgłoszenie do dostawcy zawiera wynik kroku 2 (ścieżki pól i
wartości). Aplikacja chroni się warstwą, która normalizuje napis do liczby, albo odrzuca odpowiedź z
czytelnym komunikatem; kontrakt zostaje bez zmian, a konwerter ścisły dalej alarmuje.

## Krok 6: zabezpieczenie na przyszłość

1. Zadanie cykliczne zapisuje 12 odpowiedzi tygodniowo w `nowe/`; krok CI uruchamia kroki 1–3.
2. Wynik różnicy trafia do zgłoszenia automatycznie, kod wyjścia 1 blokuje scalenie zmian próbek.
3. `zbuduj-typy.sh --sprawdz` pilnuje, że wygenerowane pliki odpowiadają próbkom i poprawkom
   (`assets/ci-github.yml`).

## Ocena

| Miara | Wynik |
|---|---|
| czas od zgłoszenia do wskazania przyczyny | trzy polecenia, kilka sekund |
| zmiany wykryte | 3 z 3 (typ, zerowalność, nowe pole) |
| miejsca w kodzie konsumenta wskazane przez kompilator | 1 |
| ryzyko cichego przyjęcia błędu dostawcy | usunięte decyzją przed regeneracją |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `quicktype` · danaco-id-0843 · plik `references/przyklady-dryf-kontraktu.md`
