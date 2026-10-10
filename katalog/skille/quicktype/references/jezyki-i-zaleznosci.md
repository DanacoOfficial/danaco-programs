---
skill: quicktype
danaco-id: danaco-id-0843
program: quicktype
plik: references/jezyki-i-zaleznosci.md
temat: "Języki docelowe quicktype, zależności wygenerowanego kodu, Zod i Python, strategia próbek"
---

# Języki docelowe i zależności wygenerowanego kodu

Kiedy czytać ten plik: gdy generujesz kod dla języka innego niż TypeScript, gdy wygenerowany kod
nie kompiluje się albo nie importuje, i gdy dobierasz próbki danych do wnioskowania typów.

## Zależności według języka

Pierwsze wiersze wygenerowanego pliku mówią, czego potrzebuje — przeczytaj je przed przekazaniem
kodu do projektu.

| Język (`-l`) | Zależność | Uwaga |
|---|---|---|
| `ts` | brak | klasa `Convert` z walidacją `cast`/`transform`; `--just-types` — same interfejsy |
| `typescript-zod` | pakiet `zod` 3 | schematy `z.object`, typ przez `z.infer`; w Deno import `npm:zod@3` |
| `python` | `python-dateutil`, gdy są daty | sprawdzanie typów przez `assert` (znika przy `python -O`); `--no-date-times` usuwa zależność |
| `go` | brak (`encoding/json`) | funkcja `Unmarshal<Typ>` |
| `rust` | `serde`, `serde_json` z `derive` | `cargo add serde serde_json --features serde/derive` |
| `kotlin` | Jackson (`jackson-module-kotlin`) | inne: `--framework klaxon` albo `kotlinx` |
| `csharp` | brak — domyślnie System.Text.Json | `--framework NewtonSoft` wymaga pakietu Newtonsoft.Json |
| `swift` | brak (`Codable`) | |
| `java` | Jackson (importy w `Converter.java`) | wiele plików: klasa na plik i `Converter.java` |
| `ruby` | gemy `dry-struct`, `dry-types` | bez nich kod się nie uruchomi |
| `cplusplus` | nagłówek `nlohmann/json` (`json.hpp`) | biblioteka nagłówkowa |
| `schema` | — | JSON Schema draft-06 z `definitions` |

Pełna lista języków: `quicktype --help` (sekcja języków docelowych).

## Strategia próbek

1. Zbierz kilka prawdziwych odpowiedzi, nie jedną — pole zawsze `null` w jedynej próbce daje typ
   najogólniejszy (`interface{}` w Go, `Option<serde_json::Value>` w Rust, `unknown` w TS) i
   komunikat `Issue in line N: The only value for this in the input is null`.
2. Pole obecne tylko w części próbek staje się opcjonalne (`telefon?: string`, w schemacie poza
   `required`).
3. Wartości różnego typu w różnych próbkach dają unię (`number | null`) — sprawdź, czy to cecha
   danych, czy błąd dostawcy (np. liczba podana jako napis).
4. Wyliczenia (`status: "nowe" | "wyslane"`) quicktype zgaduje tylko przy powtarzających się
   wartościach; reguły biznesowe dopisz w JSON Schema i generuj z niej (`-s schema`).

## Wykrywanie zmian kontraktu

```bash
quicktype -l schema stare/*.json --top-level Zamowienie -o stary.schema.json
quicktype -l schema stare/*.json nowe/*.json --top-level Zamowienie -o nowy.schema.json
diff <(jq -S . stary.schema.json) <(jq -S . nowy.schema.json)
```

Nowe `anyOf` (np. `integer | string`) albo pole znikające z `required` oznacza zmianę formatu
po stronie dostawcy — zdecyduj, czy to błąd API, zanim wygenerujesz typy z nowych próbek.

## GraphQL

`quicktype -s graphql --graphql-schema schemat-introspekcji.json zapytanie.graphql -l ts` generuje
typy wyniku zapytania. Schemat introspekcji można pobrać `--graphql-introspect URL` (wymaga sieci
i zwykle nagłówka autoryzacji `--http-header`).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `quicktype` · danaco-id-0843 · plik `references/jezyki-i-zaleznosci.md`
