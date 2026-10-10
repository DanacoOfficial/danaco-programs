---
skill: newman
danaco-id: danaco-id-1040
program: newman
plik: references/opcje-i-zmienne.md
temat: "Opcje newman run, zakresy zmiennych i eksport stanu po przebiegu"
---

# Opcje i zmienne

## Kiedy czytać ten plik

Gdy potrzebujesz opcji spoza przepisów w `SKILL.md`, gdy zmienna ma inną wartość niż oczekiwano albo gdy wynik jednego przebiegu ma zasilić następny.

## Opcje `newman run KOLEKCJA`

| Opcja | Znaczenie |
|---|---|
| `KOLEKCJA` | plik JSON albo URL (z `--postman-api-key` także z chmury Postmana) |
| `-e, --environment PLIK` | plik środowiska ze zmiennymi `{{...}}` |
| `-g, --globals PLIK` | zmienne globalne |
| `--env-var k=v`, `--global-var k=v` | zmienne z wiersza poleceń, nadpisują pliki |
| `-d, --iteration-data PLIK` | CSV lub JSON, jedna iteracja na wiersz albo obiekt |
| `-n, --iteration-count N` | liczba iteracji bez pliku danych |
| `--folder NAZWA` | tylko wskazany folder lub żądanie; opcję można powtarzać |
| `-r, --reporters LISTA` | `cli,json,junit,progress,emojitrain` |
| `--reporter-junit-export PLIK`, `--reporter-json-export PLIK` | miejsce raportów (bez tego powstaje katalog `newman/`) |
| `--export-environment PLIK`, `--export-globals PLIK`, `--export-collection PLIK`, `--export-cookie-jar PLIK` | zapis stanu po przebiegu |
| `--bail [folder\|failure]` | zatrzymanie po pierwszej porażce |
| `-x, --suppress-exit-code` | zawsze kod 0 |
| `--delay-request MS`, `--timeout MS`, `--timeout-request MS`, `--timeout-script MS` | opóźnienia i limity czasu |
| `--ignore-redirects` | nie podążaj za 3xx |
| `-k, --insecure`, `--ssl-client-cert`, `--ssl-client-key`, `--ssl-client-passphrase`, `--ssl-extra-ca-certs`, `--ssl-client-cert-list` | TLS i certyfikaty klienta |
| `--cookie-jar PLIK` | ciasteczka startowe |
| `--working-dir KATALOG`, `--no-insecure-file-read` | pliki w żądaniach; druga opcja blokuje odczyt spoza katalogu roboczego |
| `--color auto\|on\|off`, `--disable-unicode`, `--silent`, `--verbose` | wygląd wyniku; `--verbose` pokazuje rozbicie czasu żądania i treść odpowiedzi |

## Zakresy zmiennych

Kolejność od najsilniejszej: dane iteracji, środowisko (także `--env-var`), zmienne kolekcji, globalne. Sprawdzone na serwerze: `-e` ze zmienną `ilosc=2` i `--global-var ilosc=9` wysyła 2; `--env-var ilosc=9` wysyła 9; wartość z CSV wygrywa z obiema.

Zmienne dynamiczne bez definicji: `{{$guid}}`, `{{$timestamp}}`, `{{$randomInt}}`.

## Eksport stanu między zadaniami

Eksport środowiska zawiera wyłącznie zmienne środowiska. Wartość ustawiona przez `pm.collectionVariables.set` nie trafia ani do `--export-environment`, ani do `--export-collection`. Wartość przekazywana do kolejnego zadania CI (identyfikator utworzonego zamówienia) ustaw przez `pm.environment.set`, zapisz `--export-environment "$TMPDIR/env-po.json"` i wczytaj w następnym zadaniu przez `-e`.

## Kody wyjścia

0 — wszystkie asercje zaliczone; 1 — nieudana asercja, błąd żądania lub nieznaleziony folder; `-x` wymusza 0.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `newman` · danaco-id-1040 · plik `references/opcje-i-zmienne.md`
