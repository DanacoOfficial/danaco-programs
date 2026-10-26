---
skill: quicktype
danaco-id: danaco-id-0843
program: quicktype
plik: references/jezyki-i-zaleznosci.md
temat: "Języki docelowe quicktype: zależności wygenerowanego kodu, opcje według języka, zachowanie typów, rozmiar wyniku"
---

# Języki docelowe: zależności, opcje i zachowanie typów

Kiedy czytać ten plik: gdy generujesz kod dla języka innego niż TypeScript, gdy wygenerowany kod nie
kompiluje się albo nie importuje, gdy ten sam kontrakt ma działać w dwóch językach, i gdy dobierasz
konwerter ścisły albo tolerancyjny.

## Zależności według języka

Pierwsze wiersze wygenerowanego pliku mówią, czego potrzebuje. Przeczytaj je przed oddaniem kodu.

| Język (`-l`) | Zależność | Uwaga |
|---|---|---|
| `ts` | brak | klasa `Convert` z walidacją w czasie działania; `--just-types` daje same interfejsy |
| `typescript-zod` | pakiet `zod` 3 | schematy `z.object`, typ przez `z.infer`; w Deno import `npm:zod@3` |
| `typescript-effect-schema` | pakiet `effect` | schematy Effect |
| `python` | `python-dateutil`, gdy są daty | sprawdzanie typów przez `assert` (znika przy `python -O`); `--no-date-times` usuwa zależność |
| `go` | brak (`encoding/json`) | funkcja `Unmarshal<Typ>` i metoda `Marshal` |
| `rust` | `serde`, `serde_json` z `derive` | `cargo add serde serde_json --features serde/derive` |
| `kotlin` | Jackson (`jackson-module-kotlin`) | inne: `--framework klaxon` albo `kotlinx` |
| `csharp` | brak, domyślnie System.Text.Json | `--framework NewtonSoft` wymaga pakietu Newtonsoft.Json |
| `swift` | brak (`Codable`) | |
| `java` | Jackson (importy w `Converter.java`) | wiele plików: klasa na plik i `Converter.java` |
| `cplusplus` | nagłówek `nlohmann/json` | biblioteka nagłówkowa |
| `schema` | brak | JSON Schema draft-06 z `definitions` |

Pełna lista języków (27): `quicktype --help`, sekcje „Options for ...”.

## Rozmiar wyniku z jednego schematu

Ten sam schemat dopracowany (6 typów, 34 pola), wiersze wyniku:

| Język | Wiersze |
|---|---|
| Zod | 70 |
| Go | 85 |
| Rust | 119 |
| Kotlin (Jackson) | 172 |
| TypeScript z konwerterami | 277 |
| Python | 244 |
| Swift | 359 |
| C# | 368 |
| Java | 372 (8 plików) |
| C++ | 584 |

Wygenerowano wszystkie bez błędów; kompilację sprawdzono dla TypeScript, Go, Pythona i Rusta
(`references/pomiary.md`). Pozostałe języki generują się poprawnie, ale ich kompilator i biblioteki
dodatkowe sprawdź przed oddaniem.

## Opcje według języka (z `quicktype --help`)

| Język | Opcje, które zmieniają kod na lepszy |
|---|---|
| TypeScript | `--nice-property-names` (camelCase w typie, nazwy drutu w JSON zostają; sprawdzone w obie strony), `--runtime-typecheck-ignore-unknown-properties` (tolerancja na nowe pola), `--converters all-objects` (`Convert.toPodmiot` dla każdego typu), `--prefer-types`, `--readonly`, `--acronym-style` |
| Go | `--package NAZWA` (inaczej `main`), `--omit-empty`, `--field-tags` (np. dla `db`, `yaml`), `--multi-file-output`, `--just-types-and-package` |
| Rust | `--visibility public`, `--derive-partial-eq`, `--skip-serializing-none`, `--density dense`, `--integer-type` |
| Python | `--python-version`, `--pydantic-base-model` (klasy `BaseModel`, wymaga pakietu pydantic; sprawdzono generowanie), `--no-nice-property-names` |
| C# | `--number-type decimal` (kwoty), `--framework`, `--check-required`, `--namespace`, `--array-type list` |
| Kotlin | `--framework`, `--package` |
| ogólne | `--top-level`, `--no-enums`, `--no-date-times`, `--no-integer-strings`, `--no-boolean-strings`, `--no-uuids`, `--alphabetize-properties` |

## Zachowanie tych samych danych w różnych językach

Ten sam kontrakt nie zachowuje się w każdym języku tak samo. Zmierzone na trzech odpowiedziach
(bez pola `numer`, z nowym polem, z `kwota_brutto` jako napisem) oraz na typach pól:

| Zagadnienie | TypeScript | Zod | Go | Python | Rust |
|---|---|---|---|---|---|
| brak pola wymaganego | odrzucone | odrzucone | **przyjęte** | odrzucone (`assert`) | odrzucone |
| nowe pole w odpowiedzi | odrzucone (tryb tolerancyjny przyjmuje) | przyjęte | przyjęte | przyjęte | przyjęte |
| zły typ pola | odrzucone | odrzucone | odrzucone | odrzucone (`assert`) | odrzucone |
| napis `"12"` (próbka) | `string` | `string` | `string` | `int`, jeśli nie `--no-integer-strings` | `String` |
| data `RRRR-MM-DD` (format `date`) | `Date` | `string` | `string` | `datetime` | `String` |
| data i godzina (`date-time`) | `Date` | `Date` | `time.Time` | `datetime` | `String` |

Wnioski: (1) kontrakt, który ma działać w dwóch językach, generuj z **jednego schematu** dopracowanego
poprawkami, nie z próbek osobno dla każdego; (2) Go przyjmuje odpowiedź bez pola wymaganego (pole dostaje wartość zerową), więc
`jsonschema` w testach zostaje tam jedynym egzekutorem `required`; (3) pole daty
bez godziny opisz napisem ze wzorcem w poprawkach, a nie formatem `date`.

## Konwerter ścisły czy tolerancyjny (TypeScript)

| Tryb | Opcja | Kiedy |
|---|---|---|
| ścisły (domyślny) | brak | testy kontraktu, monitoring zmian dostawcy: każde nowe pole ma być widoczne |
| tolerancyjny | `--runtime-typecheck-ignore-unknown-properties` | produkcja: dostawca dodaje pole, program ma działać |
| bez walidacji | `--no-runtime-typecheck` | tylko wewnątrz systemu po wcześniejszej walidacji; nie na granicy |

Zmierzone: odpowiedź z jednym nowym polem została odrzucona przez konwerter ścisły i przyjęta przez
tolerancyjny.

## Rust: zależności w pamięci konta

`cargo build --offline` powiódł się w pamięci konta, w której były `serde` i `serde_json` (z `derive`).
Gdy ich brak, `cargo add` wymaga sieci; zapisz wtedy w raporcie „kompilacji Rusta nie sprawdzono”
zamiast oddawać kod bez próby.

## Kotlin, Java, C#, Swift, C++

Generują się bez ostrzeżeń z dopracowanego schematu. Przed oddaniem uruchom kompilator docelowego
projektu i dopisz brakującą zależność z nagłówka pliku. Pola z `pattern` nie są egzekwowane w żadnym z
tych języków; egzekwuje je `jsonschema` w testach.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `quicktype` · danaco-id-0843 · plik `references/jezyki-i-zaleznosci.md`
