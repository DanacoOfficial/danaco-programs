---
skill: newman
danaco-id: danaco-id-1040
program: newman
plik: references/ci-i-raporty.md
temat: "Newman w CI: raporty JUnit i JSON, analiza czasów, test dymny po wdrożeniu, kolekcje z zewnątrz"
---

# CI i raporty

## Kiedy czytać ten plik

Gdy wpinasz newmana w potok, publikujesz wyniki albo oceniasz stabilność czasów odpowiedzi.

## Kolejność w potoku

Testy kodu (`danaco-quality-check`, testy jednostkowe) → wdrożenie na środowisko testowe → `newman run ...` (testy API z zewnątrz). `danaco-quality-check` nie wykonuje kolekcji Postmana, więc newman działa obok niej.

## Podział na foldery

Jedna kolekcja, dwa przebiegi: folder `Smoke` po każdym wdrożeniu (kilka żądań tylko do odczytu) i pełny przebieg nocny. Wywołanie: `newman run kolekcja.json -e test.json --folder Smoke --bail --color off`.

## Raporty

- JUnit: `-r cli,junit --reporter-junit-export "$TMPDIR/junit.xml"`; każde żądanie to `testsuite`, każde `pm.test` to `testcase`.
- JSON: `-r json --reporter-json-export "$TMPDIR/wynik.json"`; zawiera zmienne i treści odpowiedzi, więc traktuj jak dane poufne.
- Czasy z wielu iteracji:

```bash
newman run kolekcja.json -e srodowisko.json -n 5 -r json --reporter-json-export "$TMPDIR/n5.json" --color off
jq -r '[.run.executions[] | {n: .item.name, t: .response.responseTime}] | group_by(.n)[]
       | "\(.[0].n)\t\(map(.t)|add/length|floor) ms\tmax \(map(.t)|max) ms"' "$TMPDIR/n5.json"
```

To obraz stabilności po wdrożeniu, nie test obciążenia: iteracje idą kolejno. Do ruchu używaj `k6` albo `locust`; `--delay-request` służy do zwalniania wobec limitów API.

## Raport bez przerywania potoku

`newman run ... -x` zwraca 0 mimo porażek: użyj, gdy raport ma zostać opublikowany, a decyzję podejmuje następny krok, który czyta JUnit.

## Kolekcja od klienta

Przed pierwszym przebiegiem: sprawdź adresy żądań (`jq -r '.. | .url? // empty | tostring' od_klienta.json | sort -u`), wybierz folder tylko do odczytu i dodaj `--no-insecure-file-read`. Dopiero potem pełny przebieg.

## Obecność innych raporterów

Dostępne są `cli`, `json`, `junit`, `progress`, `emojitrain`. Raport HTML wymaga pakietu `newman-reporter-htmlextra` w projekcie; to nowa instalacja i wymaga zgody właściciela.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `newman` · danaco-id-1040 · plik `references/ci-i-raporty.md`
