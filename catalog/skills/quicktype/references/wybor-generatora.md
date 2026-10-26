---
skill: quicktype
danaco-id: danaco-id-0843
program: quicktype
plik: references/wybor-generatora.md
temat: "Wybór generatora kodu według źródła prawdy: quicktype, sqlc, oapi-codegen, openapi-generator, kiota, buf"
---

# Wybór generatora według źródła prawdy

Kiedy czytać ten plik: na początku każdego zadania, w którym ręcznie napisałbyś więcej niż kilkadziesiąt
wierszy typów, modeli, klientów albo warstwy dostępu do danych; gdy nie wiesz, czy użyć `quicktype`, czy
sąsiada; gdy trzeba pokazać w raporcie, czemu wybrano to narzędzie.

## Reguła wyboru

**Generator pasuje do artefaktu, który jest źródłem prawdy.** Jeśli kontrakt istnieje, generuj z niego.
Jeśli nie istnieje, a masz tylko dane, wnioskuj z danych (`quicktype`) i od razu zrób z wyniku kontrakt
(schemat w repozytorium). Pisanie kontraktu po fakcie z jednej odpowiedzi to ręczne typy pod inną nazwą.

| Masz | Generuj | Narzędzie | Czego narzędzie nie zrobi |
|---|---|---|---|
| zapisane odpowiedzi JSON, brak specyfikacji | typy, konwertery, schemat, Zod | **quicktype** | nie zna reguł biznesowych, wyliczeń ani zakresów |
| JSON Schema (własny lub dopracowany) | typy i konwertery w ponad 20 językach | **quicktype** `-s schema` | wzorce i zakresy trafiają do schematu, nie do kodu |
| typy TypeScript jako kontrakt | schemat i typy w innych językach | **quicktype** `-s typescript` | tylko to, co wyraża system typów |
| zapytanie i schemat GraphQL | typy wyniku zapytania | **quicktype** `-s graphql` | zapytania i klienta HTTP |
| schemat SQL i zapytania | typowana warstwa dostępu do bazy w Go | **sqlc** | nie łączy się z bazą, nie sprawdza wydajności |
| OpenAPI 3.0, cel Go | modele, klient, serwer (net/http, chi, echo…) | **oapi-codegen** | OpenAPI 3.1 i inne języki |
| OpenAPI, dowolny język lub szkielet serwera | klient, serwer, modele, dokumentacja | **openapi-generator** | lekki, jednolity klient (to kiota) |
| OpenAPI, klient lekki i spójny między językami | klient z łańcuchem wywołań | **kiota** | szkielet serwera, języki spoza listy |
| pliki `.proto` | lint, zgodność wsteczna, kod z wbudowanych generatorów | **buf** | wtyczki Go i gRPC bez instalacji |

Zasada praktyczna: **kod, który człowiek nie powinien utrzymywać, robi generator; kod, który niesie
reguły biznesowe, pisze człowiek wokół niego.**

## Pomiar: ile wiersza kodu na wiersz wejścia

Ten sam kontrakt faktur w różnych postaciach (`references/pomiary.md`, rozdział 7):

| Narzędzie | Wejście (wiersze) | Wyjście (wiersze) | Pliki |
|---|---|---|---|
| sqlc | 72 | 325 | 3 |
| oapi-codegen (modele, klient, serwer strict) | 150 | 1263 | 1 |
| openapi-generator, Python | 143 | 4052 | 26 |
| openapi-generator, TypeScript fetch | 143 | 1332 | 12 |
| kiota, Python | 143 | 701 | 11 |
| quicktype, 3 języki | 14 (poprawki) | 606 | 3 |

Wybór według wyniku, a nie według rozmiaru: kiota i openapi-generator opisują ten sam kontrakt innym
nakładem kodu do utrzymania; przy niewielkim kliencie mniejszy plik jest łatwiejszy w przeglądzie.

## quicktype: kiedy tak, a kiedy nie

Tak:

- odpowiedzi zewnętrznego API bez specyfikacji (partner, scraping, API wewnętrzne bez dokumentu);
- plik konfiguracji, wsad, eksport z innego systemu: typ i walidacja z zapisanych przykładów;
- jeden kontrakt w kilku językach z jednego schematu (TypeScript, Go, Python, Rust);
- szybki szkic schematu do dopracowania i zatwierdzenia;
- wykrywanie zmian formatu dostawcy różnicą schematów (`references/przyklady-dryf-kontraktu.md`).

Nie:

- masz OpenAPI: operacje, parametry, kody błędów i wymagane pola są w nim, nie w próbkach;
- masz SQL: typy kolumn zna baza, nie odpowiedź JSON;
- masz `.proto`: `buf` pilnuje zgodności wstecznej, której próbki nie znają;
- kontrakt ma wiele wariantów (`oneOf` z dyskryminatorem): quicktype zrobi unię, ale dyskryminator
  trzeba opisać w schemacie.

## Wejście z istniejących źródeł

### OpenAPI → typy bez klienta

Same modele z OpenAPI robi `openapi-generator generate -g typescript-fetch` albo `oapi-codegen` z
`generate: models`. quicktype nie czyta OpenAPI: jego języki źródłowe to `json`, `schema`, `graphql`,
`postman` i `typescript`. Nie przepisuj `components.schemas` na JSON Schema ręcznie, gdy generator
OpenAPI jest pod ręką.

### SQL → Go

`sqlc generate` sprawdza zapytania względem schematu: literówka w kolumnie to błąd generowania, a nie
awaria w produkcji. Kontrola dryfu w CI: `sqlc diff` (kod 1, gdy zapytania zmieniono bez regeneracji;
zmierzone: po dopisaniu zapytania `LiczbaFaktur` diff wskazał brakującą funkcję). Polskie znaki w
komentarzach `queries.sql` przy silniku `sqlite` przesuwają wycinanie tekstu zapytań w kodzie Go;
dla SQLite pisz te komentarze bez polskich znaków.

### OpenAPI → Go

`oapi-codegen -config oapi.yaml openapi.yaml` z `strict-server: true` daje interfejs serwera, w którym
kompilator pilnuje zgodności z kontraktem (każda odpowiedź ma własny typ). Konfiguracja przycina schematy
nieużywane przez ścieżki (`skip-prune`), a klient i serwer potrzebują modułu `oapi-codegen/runtime`.
Kontrola dryfu: `go generate ./... && git diff --exit-code`.

### OpenAPI → inne języki

`openapi-generator generate -i openapi.yaml -g typescript-fetch -o klient` (1332 wiersze w 12 plikach,
`tsc` czysto) albo `-g python` (4052 wiersze w 26 plikach). Przed generowaniem `validate`: błędna
specyfikacja blokuje `generate`. Pliki własne chroni `.openapi-generator-ignore`; bez niego regeneracja
nadpisuje je bez pytania.

### OpenAPI → klient lekki

`kiota generate -l typescript -d openapi.yaml -o klient -c FakturyKlient -n fakturyK` (582 wiersze w 4
plikach) albo `-l python` (701 w 11). `--include-path '/faktury/**'` zawęża klienta do części API, a
`kiota update` odświeża go z `kiota-lock.json`. Klient wymaga pakietów uruchomieniowych
(`kiota info -l python`).

### Protobuf

`buf lint` i `buf breaking --against '.git#branch=main'` (zmierzone: usunięcie pola `kraj` daje kod 100
i komunikat „Previously present field … was deleted”). `buf generate` z `protoc_builtin: python`
zapisuje `faktury_pb2.py`; generatory Go i gRPC wymagają wtyczek, których serwer nie ma.

## Składanie: jeden kontrakt, dwa światy

Gdy odpowiedź JSON ma też opis w OpenAPI, zrób z OpenAPI źródło prawdy dla klienta i serwera, a
quicktype użyj do **sprawdzenia kontraktu z rzeczywistością**: schemat z próbek prawdziwych odpowiedzi
porównany `roznica-schematow.py` ze schematem składowym OpenAPI pokazuje pola, które dostawca zmienił
bez zmiany specyfikacji. Zasada: specyfikacja mówi, co dostawca obiecał, próbki mówią, co dostawca robi.

## Po wygenerowaniu: wspólne zasady dla każdego generatora

1. Wygenerowany plik ma w nazwie znacznik (`.gen.ts`, `_gen.py`, `_gen.go`, `db/` z nagłówkiem
   `Code generated`) i trafia do `ignoruj` w `.quality-check.toml`.
2. Jedyny sposób zmiany: źródło (próbki, poprawki, schemat, SQL, OpenAPI, proto) i regeneracja.
3. Rozjazd wygenerowanego z źródłem wykrywa polecenie, nie człowiek: `zbuduj-typy.sh --sprawdz`,
   `sqlc diff`, `go generate ./... && git diff --exit-code`, `buf breaking`.
4. Kod, który z wygenerowanego korzysta, ma testy; kontrola mierzy go normalnie
   (`references/potok-kontrola-ast-grep.md`).
5. Masowa zmiana składniowa po zmianie nazwy typu: `ast-grep`, nie ręczna edycja.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `quicktype` · danaco-id-0843 · plik `references/wybor-generatora.md`
