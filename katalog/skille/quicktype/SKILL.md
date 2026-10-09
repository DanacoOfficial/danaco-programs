---
name: quicktype
description: Generuje typy i kod parsujący (serializacja/deserializacja) z przykładowego JSON, JSON Schema albo TypeScript — dla kilkunastu języków docelowych (TypeScript, Python, Go, Rust, Kotlin, C#, Java, Swift, C++, Ruby, Dart i inne) jednym poleceniem. Sięgaj po ten skill przy "wygeneruj typy TypeScript/Python/Go z tego przykładu JSON", "mam odpowiedź API, potrzebuję modelu danych w moim języku", "zamień JSON Schema na klasy/struktury". Oszczędza ręczne przepisywanie struktury danych i kodu (de)serializacji dla każdego nowego endpointu/formatu pliku.
---

# quicktype — generator typów i kodu (de)serializacji z przykładu JSON

## 1. Do czego służy i kiedy sięgać

`quicktype` analizuje **przykładowe dane** (JSON, JSON Schema, a w niektórych trybach TypeScript
albo GraphQL) i generuje gotowy kod: definicje typów/klas/struktur w języku docelowym **oraz**
funkcje do bezpiecznego parsowania (deserializacji) i zapisu (serializacji) tych danych — z
walidacją w czasie wykonania, nie tylko statyczne typy. To narzędzie **pierwszego wyboru**, gdy
trzeba obsłużyć odpowiedź zewnętrznego API albo format pliku, którego struktura jest znana z
przykładu, ale nie z formalnej specyfikacji — zamiast ręcznie przepisywać pola i ich typy
(łatwo o pomyłkę/literówkę), jedno polecenie generuje kompletny, przetestowany szkielet.

**Mocne strony:**
- **Kilkanaście języków docelowych** jednym narzędziem: TypeScript, JavaScript (Flow), Python,
  Go, Rust, Kotlin, Java, C#, Swift, C++, Ruby, Dart, Elm, Haskell, Objective-C, Pike, Crystal —
  potwierdzone testem dla sześciu najpopularniejszych (sekcja 4).
- Generowany kod to nie tylko „gołe” typy — dołącza gotowe funkcje `parse`/`toJson` (nazewnictwo
  zależne od języka) z **walidacją w czasie wykonania** (rzuca czytelny błąd, jeśli prawdziwe dane
  nie pasują do wywnioskowanego kształtu), nie tylko deklaracje typów bez żadnej logiki.
- Wejście **JSON Schema** zamiast surowego przykładu JSON (`-s schema`) — gdy specyfikacja formatu
  już istnieje jako schemat, a nie tylko przykładowe dane.
- Ostrzega wprost (`Issue in line N: ...`), gdy próbka danych jest niewystarczająca do trafnego
  wywnioskowania typu (np. pole zawsze `null` w podanej próbce) — nie generuje cicho złego typu.

**Kiedy NIE używać i czym zastąpić:**
- Format danych ma **już** formalną specyfikację OpenAPI/Swagger (nie tylko przykład JSON) →
  `openapi-generator` (osobny program w rejestrze serwera) — generuje pełnego klienta/serwer API
  zgodnego ze specyfikacją, nie tylko typy danych.
- Protokół binarny Protocol Buffers → `buf`(skill `buf`)/`protoc`, nie `quicktype` — inny format
  wejściowy (`.proto`, nie JSON).
- Bardzo prosta, jednorazowa struktura (2-3 pola) → czasem szybciej napisać ręcznie niż uruchamiać
  narzędzie i przeglądać wygenerowany, rozbudowany kod z pełną obsługą błędów.

## 2. Uruchamianie na serwerze Nexusa

```
$ quicktype --version
quicktype version 26.0.0
Visit quicktype.io for more info.
```

Program Node.js (`/danaco-nexus/danaco-programs/bin/quicktype`), praca bezokienna, wyłącznie CPU, bez sieci
(analiza czysto lokalna na podanych plikach wejściowych).

## 3. Przegląd opcji istotnych w praktyce

| Opcja | Znaczenie |
|---|---|
| `quicktype PLIK.json --lang JĘZYK -o WYJŚCIE` | podstawowe użycie: przykład JSON → kod w języku docelowym |
| `--lang ts\|python\|go\|rust\|kotlin\|csharp\|java\|swift\|cplusplus\|ruby\|dart\|...` | język docelowy (pełna lista: `quicktype --help`) |
| `-s schema` | wejście to JSON Schema, nie przykładowe dane JSON |
| `-s graphql --graphql-schema PLIK` | wejście to zapytanie GraphQL względem podanego schematu introspekcji |
| `--top-level NAZWA` | nazwa głównego, wygenerowanego typu (domyślnie nazwa pliku wejściowego) |
| kilka plików JSON naraz jako argumenty | łączy próbki w jeden, bardziej kompletny wywnioskowany typ (przydatne właśnie dla pól bywających `null` w jednej próbce, ale nie w innej) |
| `--just-types` | tylko definicje typów, bez kodu (de)serializacji — czystsze, gdy własna warstwa parsowania już istnieje |
| `-o PLIK` | zapis do pliku (bez tej opcji wynik trafia na stdout) |
| Komunikat `Issue in line N: ...` | ostrzeżenie o niewystarczającej próbce (np. pole zawsze `null`) — nie błąd blokujący, ale sygnał do uzupełnienia przykładu |

## 4. Przepisy krok po kroku (przetestowane na serwerze)

Testy w `quicktype/proby/`, plik `przyklad.json` (obiekt z polami: liczba, tekst, bool, tablica,
obiekt zagnieżdżony, pole `null`).

### Przepis 1 — TypeScript (interfejs + klasa Convert z walidacją)

```
quicktype przyklad.json -o typy.ts --lang ts
```
**Wynik potwierdzony testem:** pełny `export interface Typy { id: number; nazwa: string; aktywny:
boolean; tagi: string[]; kontakt: Kontakt; }` plus zagnieżdżony `interface Kontakt`, oraz klasa
`Convert` z metodami `toTypy(json: string): Typy` i `typyToJson(value: Typy): string` — **z pełną
walidacją w czasie wykonania** (funkcje `cast`/`transform` rzucające czytelny błąd przy
niezgodności typu, nie tylko deklaracje interfejsów bez żadnej logiki sprawdzającej).

### Przepis 2 — Python (dataclasses z funkcjami konwersji)

```
quicktype przyklad.json --lang python -o typy.py
```
**Wynik potwierdzony testem:** `from dataclasses import dataclass`, funkcje pomocnicze
`from_str`/`from_none`/`from_int` z jawnym `assert isinstance(...)` — typowany, weryfikowalny w
czasie wykonania kod Python, gotowy do `from typy import Typy`.

### Przepis 3 — Go (struktury z tagami JSON i funkcją Unmarshal)

```
quicktype przyklad.json --lang go --top-level Przyklad -o typy.go
```
**Wynik potwierdzony testem:** `func UnmarshalPrzyklad(data []byte) (Przyklad, error)` gotowa do
użycia, struktury ze standardowymi tagami `` `json:"pole"` ``. **Potwierdzone ostrzeżenie:** `Issue
in line 31: The only value for this in the input is null, which means you probably need a more
complete input sample.` dla pola `telefon` (zawsze `null` w przykładzie) — wygenerowany typ dla
tego pola to `interface{}` (najogólniejszy możliwy, bo brak informacji o rzeczywistym typie).

### Przepis 4 — Rust (struktury z serde)

```
quicktype przyklad.json --lang rust -o typy.rs
```
**Wynik potwierdzony testem:** `use serde::{Serialize, Deserialize};` z gotowym przykładem użycia
w komentarzu (`serde_json::from_str::<Typy>(&json)`). To samo ostrzeżenie o polu `telefon` co w
przepisie 3 — tym razem wygenerowany typ to `Option<serde_json::Value>` (rustowy odpowiednik
„dowolny typ, opcjonalny”).

### Przepis 5 — Kotlin i C# (adnotacje Jackson / System.Text.Json)

```
quicktype przyklad.json --lang kotlin -o Typy.kt
quicktype przyklad.json --lang csharp -o Typy.cs
```
**Wynik potwierdzony testem:** Kotlin — `import com.fasterxml.jackson.module.kotlin.*` z metodą
`Typy.fromJson(jsonString)`; C# — `#nullable enable`, `using QuickType; var typy =
Typy.FromJson(jsonString);`. Oba z tym samym ostrzeżeniem o polu `telefon` (potwierdza spójność
zachowania narzędzia między wszystkimi testowanymi językami — niekompletna próbka daje ten sam
sygnał ostrzegawczy niezależnie od języka docelowego).

### Przepis 6 — wejście jako JSON Schema zamiast przykładu danych

```
cat > schemat.json <<'EOF'
{
  "type": "object",
  "properties": {
    "identyfikator": {"type": "integer"},
    "etykieta": {"type": "string"}
  },
  "required": ["identyfikator", "etykieta"]
}
EOF
quicktype -s schema schemat.json --lang ts -o ze-schematu.ts
```
**Wynik potwierdzony testem:** `export interface ZeSchematu { etykieta: string; identyfikator:
number; [property: string]: unknown; }` — poprawnie odczytany typ ze schematu **zamiast** z
przykładowych danych; klucz dodatkowy `[property: string]: unknown` pojawił się, bo schemat nie
miał jawnego `"additionalProperties": false` (domyślnie JSON Schema dopuszcza dodatkowe pola).

### Przepis 7 — Swift (struct Codable) i Java (wiele plików naraz)

```
quicktype przyklad.json --lang swift -o Typy.swift
quicktype przyklad.json --lang java -o Typy.java
find . -name "*.java"
```
**Wynik potwierdzony testem:** Swift — `struct Typy: Codable { let id: Int; ... }`, idiomatyczne
użycie protokołu `Codable` (natywny mechanizm serializacji Swift, nie zewnętrzna biblioteka).
Java — **trzy osobne pliki** wygenerowane z jednego polecenia: `Typy.java`, `Kontakt.java`
(zagnieżdżony typ jako osobna klasa najwyższego poziomu, zgodnie z konwencją Javy „jedna klasa
publiczna na plik”), `Converter.java` (logika (de)serializacji) — inne zachowanie niż pozostałe
testowane języki, które generują jeden plik ze wszystkim.

### Przepis 8 — łączenie wielu próbek naprawia zbyt ogólny typ z pojedynczej próbki

```
cat > przyklad2.json <<'EOF'
{
  "id": 2, "nazwa": "Danaco Web", "aktywny": false, "tagi": ["www"],
  "kontakt": {"email": "web@danaco.pl", "telefon": "+48123456789"}
}
EOF
quicktype przyklad.json przyklad2.json --lang ts -o typy-polaczone.ts
```
**Wynik potwierdzony testem:** `telefon: null | string;` — **prawidłowy typ unii** zamiast
wcześniejszego, zbyt ogólnego wyniku z pojedynczej próbki (przepisy 3–5, gdzie `telefon` zawsze
`null` dawało `interface{}`/`Any?`/`unknown`). Podanie **drugiej** próbki z realną wartością
`telefon` (`przyklad2.json`) natychmiast poprawiło jakość wywnioskowanego typu — to jest
praktyczne, przetestowane potwierdzenie rady z sekcji 5: zawsze zbieraj więcej niż jedną próbkę
danych obejmującą różne, realne warianty wartości każdego pola.

### Przepis 9 — `--just-types`: same definicje bez kodu (de)serializacji

```
quicktype przyklad.json --lang python --just-types -o tylko-typy.py
wc -l typy.py tylko-typy.py
```
**Wynik potwierdzony testem:** `typy.py` (pełny, z konwersją) — 90 linii; `tylko-typy.py`
(`--just-types`) — **16 linii**, ponad pięciokrotnie krócej. Przydatne, gdy projekt już ma własną
warstwę parsowania JSON (np. przez inną bibliotekę) i potrzebuje tylko **kształtu** danych
(dataclass/struct/interface), bez narzucanej przez `quicktype` logiki konwersji.

### Przepis 10 — kontrola nazwy głównego typu (`--top-level`)

```
quicktype przyklad.json --lang go --top-level KonfiguracjaKlienta -o cfg.go
grep "^type\|^func Unmarshal" cfg.go
```
Bez `--top-level` nazwa głównego typu pochodzi z nazwy pliku wejściowego (np. `Przyklad` dla
`przyklad.json`, jak w przepisie 3) — często niewygodne dla plików o generycznych nazwach
(`data.json`, `response.json`). `--top-level` pozwala nadać znaczącą nazwę niezależnie od nazwy
pliku źródłowego, przydatne przy generowaniu wielu typów z kolejnych, podobnie nazwanych próbek
odpowiedzi różnych endpointów tego samego API.

### Przepis 11 — Ruby: wygenerowany kod wymaga zewnętrznych gemów

```
quicktype przyklad.json --lang ruby -o typy.rb
head -15 typy.rb
```
**Wynik potwierdzony testem:** komentarz na początku pliku wprost informuje: „To parse this JSON,
add 'dry-struct' and 'dry-types' gems” — w odróżnieniu od np. Pythona (przepis 2, tylko biblioteka
standardowa) czy TypeScript (przepis 1, zero zależności zewnętrznych), kod Ruby **wymaga**
doinstalowania dwóch gemów przed użyciem. Zawsze sprawdź komentarz nagłówkowy wygenerowanego pliku
dla danego języka — część języków docelowych zakłada obecność konkretnej biblioteki zewnętrznej
(tu: `dry-struct`/`dry-types`; C++ poniżej: `nlohmann/json`), inne nie wymagają niczego poza
biblioteką standardową.

### Przepis 12 — C++: wygenerowany kod wymaga nagłówka nlohmann/json

```
quicktype przyklad.json --lang cplusplus -o typy.hpp
head -15 typy.hpp
```
**Wynik potwierdzony testem:** `#include "json.hpp"` z komentarzem `first install json.hpp
https://github.com/nlohmann/json` — analogicznie do Ruby, kod C++ zakłada dostępność konkretnej,
popularnej biblioteki zewnętrznej (nlohmann/json, powszechny standard de facto dla JSON w C++), nie
implementuje własnego parsera JSON od zera.

### Przepis 13 — schemat Zod z dwóch próbek i walidacja w czasie działania (sprawdzone 01.10.2026)

```bash
quicktype -l typescript-zod --src zam1.json zam2.json --top-level Zamowienie -o zam.zod.ts      # 0,13 s
```
Fragment wyniku: `KlientSchema` z `"telefon": z.string().optional()` (pole tylko w drugiej próbce),
`"data": z.coerce.date()` (rozpoznany ISO 8601), `"rabat": z.union([z.number(), z.null()])` (null w jednej
próbce, liczba w drugiej) i `export type Zamowienie = z.infer<typeof ZamowienieSchema>`.
```ts
// walid.ts (Deno; w wygenerowanym pliku import "zod" → "npm:zod@3")
import { ZamowienieSchema } from "./zam.zod.deno.ts";
const ok = ZamowienieSchema.safeParse(JSON.parse(await Deno.readTextFile("zam1.json")));
console.log("zam1:", ok.success, ok.success ? ok.data.data.toISOString() : "");
const zle = ZamowienieSchema.safeParse({ numer: 1, pozycje: "x" });
console.log("zle:", zle.success, zle.success ? "" : zle.error.issues.map(i => i.path.join(".") + ": " + i.message).slice(0, 3).join(" | "));
```
```
zam1: true 2026-10-01T12:00:00.000Z
zle: false numer: Expected string, received number | data: Invalid date | klient: Required
```
Zod daje walidację danych z zewnątrz (API, webhooki, pliki) i typ TypeScript z jednego źródła. Nazwy
typów elementów tablic biorą się z nazwy pola (`pozycje` → `Pozycje`, nie `Pozycja`) – popraw je
ręcznie albo opisz dane JSON Schema z `title` i generuj z niej (przepis 6).

### Przepis 14 — JSON Schema z próbek (opis kontraktu do dokumentacji i walidacji)

```bash
quicktype -l schema zam1.json zam2.json --top-level Zamowienie -o zam.schema.json
jq -c '.definitions.Zamowienie.required, .definitions.Klient.required' zam.schema.json
# ["data","klient","numer","pozycje","rabat","status"]   ["email","nazwa"]
```
Pole `required` zawiera tylko pola obecne we **wszystkich** próbkach (`telefon` – opcjonalne). Schemat
to dobry punkt startu do OpenAPI (`components.schemas`) i walidacji (`check-jsonschema`, Ajv) – ale
sprawdź go ręcznie: `status` wyszedł jako zwykły `string`, choć biznesowo to wyliczenie (`nowe`,
`wyslane`, …) – dopisz `enum`.

### Przepis 15 — Python: uruchomienie wygenerowanego kodu i jego ograniczenia

```bash
quicktype -l python --python-version 3.7 zam1.json zam2.json --top-level Zamowienie -o zam.py
python3 -c "import zam"                     # ModuleNotFoundError: No module named 'dateutil'
uv run --no-project --quiet --with python-dateutil python -c "
import json, zam
z = zam.zamowienie_from_dict(json.load(open('zam2.json')))
print(type(z).__name__, z.numer, repr(z.data), z.klient.telefon, z.pozycje[0].cena, z.rabat)
zam.zamowienie_from_dict({'numer': 5})"
# Zamowienie ZAM/2/2026 datetime.datetime(2026, 10, 2, 8, 30, tzinfo=…) +48600000000 120.0 5.5
# AssertionError                          ← walidacja przez assert
quicktype -l python --no-date-times zam1.json --top-level Zamowienie -o zam-bez-dat.py   # bez dateutil (0 importów)
```
Pułapki: (1) daty wymagają pakietu `python-dateutil` – dodaj go do zależności albo `--no-date-times`
(daty zostają napisami); (2) **sprawdzanie typów odbywa się instrukcjami `assert`**, które Python
z flagą `-O` usuwa – w produkcji waliduj dane biblioteką (pydantic, `jsonschema`) albo nie uruchamiaj
z `-O`; (3) liczby całkowite w polu `float` są zamieniane (`120` → `120.0`), a `zamowienie_to_dict`
zapisuje daty z przesunięciem strefy (`+00:00` zamiast `Z`).

### Przepis 16 — wykrywanie zmian kontraktu: schemat ze starych i nowych próbek

```bash
quicktype -l schema zam1.json zam2.json --top-level Zamowienie -o zam.schema.json
quicktype -l schema zam1.json zam2.json zam3.json --top-level Zamowienie -o zam-nowy.schema.json
diff <(jq -S . zam.schema.json) <(jq -S . zam-nowy.schema.json)
```
Nowa próbka `zam3.json` (bez `klient`, z `"ilosc": "2"` jako napisem i nowym polem `waluta`) dała w
różnicy: nowy typ `Ilosc` = `anyOf: integer | string (format integer)`, nowe pole `waluta`, a `klient`
**zniknął z `required`**. To szybki test, czy dostawca API po cichu zmienił format (liczba podana jako
napis to częsty błąd integracji) – uruchamiaj go na świeżych odpowiedziach przed aktualizacją typów
w kodzie. Gdy różnica pokazuje osłabienie typów (`anyOf`, brak `required`), nie generuj typów z
takich próbek bez decyzji: albo dostawca ma błąd, albo kod musi obsłużyć oba warianty.

## 5. Jakość, wydajność, limity, typowe błędy

- **Czas**: generowanie z dwóch próbek do Zod/JSON Schema – 0,13 s; quicktype można uruchamiać w hookach i
  CI przy każdej zmianie próbek.
- **`typescript-zod` importuje `zod`** – w projekcie Node dodaj zależność (`pnpm add zod`), w Deno zamień
  import na `npm:zod@3` (przepis 13); wersja Zod 3 jest zgodna z generowanym kodem (`z.coerce.date()`).

- **Pojedyncza próbka z polem zawsze `null` daje najogólniejszy możliwy typ** (`interface{}`/
  `Option<serde_json::Value>`/`Any?` zależnie od języka) — potwierdzone identycznie w Go, Rust,
  Kotlin, C# (przepisy 3–5). **Zawsze podawaj więcej niż jedną próbkę** (kilka plików JSON jako
  argumenty naraz) obejmującą realne, niepuste wartości każdego pola, żeby uniknąć zbyt ogólnych
  typów w wygenerowanym kodzie.
- **Komunikat `Issue in line N` to ostrzeżenie, nie błąd** — polecenie kończy się sukcesem (plik
  wynikowy powstaje), ostrzeżenie trzeba **przeczytać** w logu, nie polega się na samym kodzie
  wyjścia jako sygnale kompletności wnioskowania typów.
- **`--additionalProperties false` w schemacie wejściowym** (JSON Schema) daje ściślejszy,
  zamknięty typ bez `[property: string]: unknown` — dodaj to jawnie w schemacie wejściowym, jeśli
  zależy Ci na ścisłym typie bez „furtki” na nieznane pola.
- **Wydajność:** generowanie kodu z małego przykładu JSON — poniżej sekundy, dla każdego z
  testowanych języków; narzut to głównie start środowiska Node.js, nie sama analiza struktury.

## 6. Łączenie z innymi programami i weryfikacja wyniku

- **Łańcuch „API zewnętrzne → typowany klient”**: `httpx`/`curl` (pobierz przykładową odpowiedź
  API) → zapisz kilka rzeczywistych odpowiedzi jako osobne pliki `.json` → `quicktype
  probka1.json probka2.json --lang LANG -o klient.EXT` (łączenie wielu próbek daje pełniejszy,
  trafniejszy typ niż jedna próbka) → wygenerowany kod trafia bezpośrednio do projektu.
- **Weryfikacja wygenerowanego kodu**: skompiluj/przetestuj natychmiast po wygenerowaniu
  (`tsc --noEmit typy.ts` dla TypeScript, `go build` dla Go, `cargo check` dla Rust) — potwierdza,
  że wygenerowany kod jest przynajmniej syntaktycznie/typowo poprawny w docelowym języku, zanim
  trafi do właściwego projektu.
- **Test round-trip**: wywołaj wygenerowaną funkcję `parse`/`fromJson` na **oryginalnym** pliku
  przykładowym, potem `toJson`/`FromJson` z powrotem i porównaj (`diff`) z oryginałem — potwierdza,
  że serializacja/deserializacja nie gubi/nie zniekształca danych.

## Checklista

- [ ] Kilka reprezentatywnych próbek (z polami opcjonalnymi, `null`, pustymi tablicami), nie jedna.
- [ ] `--top-level` z polską lub angielską nazwą domenową; nazwy typów tablic sprawdzone (`Pozycje` → `Pozycja`).
- [ ] Wynik skompilowany/uruchomiony: `tsc --noEmit`, `deno run`, `go build`, `cargo check`, import w Pythonie.
- [ ] Walidacja w czasie działania tam, gdzie dane przychodzą z zewnątrz (Zod, `Convert`, pydantic/jsonschema).
- [ ] Zależności wygenerowanego kodu dopisane do projektu (`dateutil`, `nlohmann/json`, gemy Ruby, `serde`).
- [ ] Zmiana formatu danych wykryta różnicą schematów (przepis 16) przed regeneracją typów.

## Ścieżka nauki

1. Przepisy 1–2, 9–10 – typy TS/Python, same definicje, nazwa typu głównego.
2. Przepisy 8, 13–15 – wiele próbek, Zod z walidacją, ograniczenia kodu Pythona.
3. Przepisy 3–7, 11–12 – inne języki i ich zależności, JSON Schema jako wejście.
4. Przepisy 14, 16 – schemat jako kontrakt i wykrywanie zmian.

Zasada: quicktype zgaduje typy z przykładów – im lepsze i liczniejsze próbki, tym lepsze typy; wynik
zawsze przejrzyj, bo przykład nie zna reguł biznesowych (wyliczenia, zakresy, formaty).

## 7. Licencja

`quicktype`: **licencja Apache License 2.0** — wolna, użycie komercyjne bez ograniczeń. Wygenerowany
kod (typy + funkcje parsujące) należy w całości do użytkownika narzędzia — brak jakichkolwiek
dodatkowych warunków licencyjnych narzucanych na wynik działania programu.
