---
skill: quicktype
danaco-id: danaco-id-0843
program: quicktype
plik: references/probki-i-schemat.md
temat: "Dobór próbek, wnioskowanie typów przez quicktype, opcje inferencji i dopracowanie schematu poprawkami"
---

# Próbki i schemat: skąd quicktype wie, co jest w danych

Kiedy czytać ten plik: gdy generujesz typy z próbek JSON (nie ze specyfikacji), gdy wygenerowana nazwa
typu albo pole wygląda dziwnie (`Wca`, `Date` zamiast napisu, wyliczenie z nazw produktów), gdy
trzeba zdecydować, ile próbek zebrać, i gdy przerabiasz schemat surowy na kontrakt.

## Zasada: próbki dają kształt, schemat dopracowany dopiero kontrakt

quicktype widzi tylko to, co było w próbkach. Z kilku odpowiedzi wnioskuje, które pola są wymagane,
które zerowalne i jakich typów, ale **nie wie**, jakie wartości są dozwolone. Dlatego potok ma
dwa etapy, z których drugi jest ręczną decyzją zapisaną w pliku:

1. próbki → **schemat surowy** (`schemat.surowy.json`), generowany, nigdy nie edytowany ręcznie;
2. schemat surowy + **plik poprawek** (`poprawki.json`) → **schemat** (`schemat.json`) → kod.

Poprawki leżą w repozytorium obok próbek. Gdy próbki się zmienią, schemat surowy powstaje od nowa,
a poprawki nakładają się tym samym poleceniem (`scripts/dopracuj-schemat.py`). Edycja `schemat.json`
ręcznie przepada przy następnej regeneracji, a edycja pliku kodu przepada jeszcze szybciej.

## Ile próbek i jakich

Zmierzone na odpowiedziach faktur (5 zestawów po N próbek, każdy sprawdzany na 400 świeżych odpowiedziach
z innego ziarna; wynik to liczba odpowiedzi odrzuconych przez konwerter TypeScript wygenerowany
z domyślnymi ustawieniami):

| Próbek | Odrzucone z 400 (średnio) | Co zawodzi |
|---|---|---|
| 1 | 399 | pola opcjonalne wyglądają na wymagane, `null` bez pary, każdy wariant liczby |
| 3 | 290 | brakujące pola opcjonalne i unie typów |
| 12 | 54 | wyliczenia zgadnięte z powtórzeń (rzadka wartość odrzucana) |
| 40 | 6 | rzadkie wartości wyliczeń |
| 100 | 0,4 | pojedyncze rzadkie wartości |

Pełna tabela z wariantem `--no-enums` i schematem dopracowanym: `references/pomiary.md`.

Wnioski do stosowania:

- **Co najmniej 12 próbek, najlepiej 30–100**, a przede wszystkim **różnorodnych**: z polem puste i
  wypełnione, z każdym statusem, z liczbą całkowitą i ułamkową, z osobą prywatną i firmą. Sto kopii
  tej samej odpowiedzi daje tyle samo informacji co jedna.
- Próbki pochodzą z prawdziwego API (zapisane odpowiedzi), nie z wyobraźni modelu. Odpowiedzi
  wymyślone przez agenta powtarzają jego założenia i nie ujawnią tego, co dostawca naprawdę wysyła.
- Dane osobowe w próbkach zamień na wymyślone przed zapisem do repozytorium; zachowaj kształt
  (długość NIP, format kodu pocztowego), bo na nim polegają wzorce w poprawkach.
- Przypadki skrajne dołóż ręcznie jako osobne pliki (`faktura-pusta.json`, `faktura-korekta.json`).

## Co quicktype robi z kształtem danych (sprawdzone na wersji 26.0.0)

| Obserwacja w próbkach | Wynik |
|---|---|
| pole we wszystkich próbkach | pole wymagane |
| pole w części próbek | pole opcjonalne (`?` w TypeScript, `omitempty` w Go, `Option` w Rust) |
| `null` w części próbek | `null \| T` (Go: wskaźnik, Rust: `Option<T>`) |
| `null` we wszystkich próbkach | typ najogólniejszy i ostrzeżenie `The only value for this in the input is null` |
| liczba całkowita i ułamkowa w różnych próbkach | jeden typ liczbowy (TS `number`, Go `float64`, Rust `f64`) |
| obiekt o kluczach zmiennych | klasa z polami opcjonalnymi; mapa dopiero z poprawki `additionalProperties` |
| te same pola w `sprzedawca` i `nabywca` | jedna wspólna klasa o nazwie z wspólnej końcówki (`Wca`) |
| ciąg znaków w ISO 8601 z godziną | TS `Date`, Go `time.Time`, Python `datetime` |
| ciąg `RRRR-MM-DD` | TS `Date`, Go `string`, Python `datetime` |
| napis z samych cyfr (`"12"`) | TS i Go: `string`; Python: `int` (!) |
| napis `"true"` | TS i Go: `string`; Python: `bool` (!) |
| UUID w napisie | TS i Go: `string`; Python: `UUID` |
| napisy powtarzające się w próbkach | wyliczenie zamknięte na zobaczone wartości |

Wiersze oznaczone wykrzyknikiem to ciche zmiany znaczenia: pole napisowe w API staje się liczbą
w jednym języku, a napisem w drugim. Numer lokalu `"12"` przechodzi, `"12A"` w następnej odpowiedzi
rzuca wyjątek. Wyłączają je opcje (poniżej), a `scripts/zbuduj-typy.sh` robi to domyślnie.

## Opcje inferencji, które zmieniają wynik

| Opcja | Kiedy |
|---|---|
| `--no-enums` | zawsze przy próbkach: wyliczenia wpisujesz w poprawkach, nie zgaduje ich generator |
| `--no-integer-strings`, `--no-boolean-strings`, `--no-uuids` | zawsze: napisy zostają napisami (identyfikatory, numery, kody) |
| `--no-date-times` | gdy daty mają zostać napisami (TS `Date` nie przeżywa `JSON.stringify` w tej samej postaci) |
| `--no-combine-classes` | gdy wspólna klasa ma niedobrą nazwę, a nie masz poprawek; kosztem duplikatów |
| `--no-maps` | gdy obiekt o stałych kluczach błędnie wyszedł jako mapa |
| `--all-properties-optional` | tylko dla danych częściowych (PATCH), nie dla odpowiedzi |
| `--top-level NAZWA` | zawsze; inaczej nazwa wynika z pliku wejściowego (`faktura-001` daje `Faktura001`) |

`--no-date-times` nie obejmuje formatu `date` w schemacie (`RRRR-MM-DD`): ten format zostaje i daje
`Date` w TypeScript. Jedyną pewną drogą jest poprawka zamieniająca pole na napis ze wzorcem.

## Plik poprawek

Format (`assets/poprawki-faktura.json` to działający wzór):

```json
{
  "nazwy": {"Wca": "Podmiot"},
  "ustaw": {
    "Faktura.status": {"type": "string", "enum": ["nowa", "wyslana", "oplacona"]},
    "Faktura.metadane": {"type": "object", "additionalProperties": {"type": "string"}},
    "Podmiot.nip": {"anyOf": [{"type": "null"}, {"type": "string", "pattern": "^[0-9]{10}$"}]}
  },
  "wymagane": {"Podmiot": {"dodaj": ["email"], "usun": []}}
}
```

- `nazwy` zmienia nazwę definicji razem z odwołaniami i tytułem; wymaga istniejącej definicji
  (skrypt wypisuje dostępne nazwy, gdy się pomylisz).
- `ustaw` zastępuje schemat jednego pola w całości (`Definicja.pole`).
- `wymagane` dodaje i usuwa pola z listy `required`.
- Skrypt kończy się kodem 2, gdy poprawka wskazuje nieistniejące pole. To celowe: po zmianie nazwy
  pola w API poprawka, która przestała pasować, ma głośno zawieść, a nie po cichu nie zadziałać.

### Co poprawić zawsze (lista kontrolna schematu)

1. **Nazwy** wspólnych klas (`Wca` → `Podmiot`), nazwy elementów tablic (`Pozycje` → `Pozycja`).
2. **Wyliczenia** tylko z dokumentacji dostawcy lub od właściciela API, z wszystkimi wartościami,
   także tymi, których w próbkach nie było.
3. **Mapy** zamiast klas dla obiektów o zmiennych kluczach (metadane, etykiety, słowniki).
4. **Daty**: pole bez godziny (`RRRR-MM-DD`) jako napis ze wzorcem; pole z godziną jako `date-time`.
5. **Wzorce** (`pattern`) dla identyfikatorów: NIP, kod pocztowy, numer faktury, IBAN.
6. **Liczby**: kwoty pieniężne jako liczby całkowite w groszach albo napisy dziesiętne, jeśli API tak
   robi; `number` w TypeScript to liczba zmiennoprzecinkowa.
7. **Zerowalność**: pole, które w próbkach zawsze było wypełnione, a dokumentacja dopuszcza `null`.

### Czego quicktype nie egzekwuje

Wzorce (`pattern`), długości, zakresy (`minimum`) i formaty (`email`) trafiają do schematu i są
ignorowane przez kod generowany: konwerter TypeScript odrzuca zły status, ale przyjmuje NIP `abc`.
Te reguły sprawdza `jsonschema` na tym samym `schemat.json`:

```bash
jsonschema -i odpowiedz.json -F $'{error.json_path}\t{error.validator}\t{error.message}\n' src/wygenerowane/schemat.json
```

Dwa filtry, które się uzupełniają: konwerter z kodu pilnuje kształtu w czasie działania programu,
`jsonschema` pilnuje reguł wartości w testach i monitoringu kontraktu.

## Nazwa typu głównego i pliki

`--top-level` jest obowiązkowe w praktyce. Przy wielu plikach wejściowych quicktype łączy je w jeden
typ; kilka różnych typów głównych (po jednym na plik) daje katalog próbek, w którym nazwa pliku
jest nazwą typu (`quicktype --src próbki/ -l ts`, gdzie `próbki/Faktura.json` jest typem `Faktura`, a podkatalog `Klient/` z wieloma
plikami). Wielu typów głównych w jednym przebiegu używaj tylko wtedy, gdy naprawdę są niezależne.

## Typowa kolejność decyzji

1. Czy istnieje specyfikacja (OpenAPI, SQL, proto)? Jeśli tak, nie próbki: `references/wybor-generatora.md`.
2. Zbierz próbki, uruchom `scripts/zbuduj-typy.sh` bez poprawek, przeczytaj `schemat.surowy.json`.
3. Przejdź listę kontrolną schematu, napisz `poprawki.json`, uruchom ponownie.
4. Zmierz odrzucenia na świeżych odpowiedziach (`scripts/pomiar-odrzucen.mjs`) i `jsonschema`.
5. Zatwierdź próbki, poprawki i wynik razem; w CI `zbuduj-typy.sh --sprawdz`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `quicktype` · danaco-id-0843 · plik `references/probki-i-schemat.md`
