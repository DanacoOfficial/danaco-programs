---
name: newman
description: "newman 6.2.2 uruchamia kolekcje Postmana z wiersza poleceń: żądania z asercjami pm.test, zmienne środowiska i kolekcji, iteracje z CSV lub JSON (-d), foldery (--folder), skrypty prerequest, raporty cli, junit i json, kod wyjścia 1 przy porażce. Sięgaj po ten skill, gdy projekt albo klient ma kolekcję Postmana, gdy testy API mają działać w CI bez aplikacji Postman, przy regresji API po wdrożeniu i teście dymnym środowiska, także gdy nikt nie wymienia newmana. Testy HTTP pisane od zera to hurl, testy ze schematu OpenAPI to schemathesis, obciążenie to k6 i locust."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1040
  program: newman
  dziedzina: testy
  plik: SKILL.md
  wersja-programu: "6.2.2"
---

# newman

Newman to ten sam silnik co aplikacja Postman, bez interfejsu. Czyta kolekcję (JSON, format Collection v2.1), wykonuje żądania po kolei, uruchamia skrypty `pm.*` z zakładek `test` i `prerequest` i zwraca kod wyjścia: 0 gdy wszystkie asercje przeszły, 1 gdy któraś padła albo żądanie się nie powiodło. Dlatego kolekcja klienta albo zespołu QA działa w CI bez zmian.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `newman` → `/danaco-nexus/danaco-programs/bin/newman` (środowisko Node `node-jakosc`) |
| wersja | 6.2.2 |
| raportery | wbudowane: `cli`, `json`, `junit`, `progress`, `emojitrain`; `htmlextra` nie jest zainstalowany |
| start | ok. 0,5 s (Node); sam przebieg to czas odpowiedzi API |

Kiedy co innego: nowe testy HTTP pisane w repozytorium — `hurl` (plik tekstowy, 30 ms); przypadki brzegowe z OpenAPI — `schemathesis`; ruch i wydajność — `k6`, `locust`; atrapa API z OpenAPI do prób — `prism`.

## Przepływ pracy

1. Obejrzyj kolekcję przed uruchomieniem: `jq -r '.info.name, (.. | .url? // empty | tostring)' kolekcja.json | head`. Sprawdź adresy (nie produkcja), metody zapisujące i skrypty `exec` — to JavaScript wykonywany lokalnie.
2. Uruchom z `--color off` (czytelne logi CI), środowiskiem i `--bail`, gdy kolejne iteracje nie mają sensu po awarii.
3. Sekrety podawaj przez `--env-var`, nie w pliku środowiska w repozytorium. Raport JSON zawiera wartości zmiennych i odpowiedzi — trzymaj go w `$TMPDIR`, nie publikuj.
4. Wyniki dla CI: `-r cli,junit --reporter-junit-export "$TMPDIR/junit.xml"`; bez opcji `--reporter-junit-export` plik trafia do katalogu `newman/` w bieżącym katalogu.
5. Czytaj kod wyjścia: 1 to porażka testu, nie awaria programu; `-x` wymusza 0, gdy decyzję podejmuje dalszy krok potoku.

## Przepisy

API próbne i kolekcja powstają ze skryptów paczki (port wolny, proces kończy `timeout` i `trap`).

### Pierwszy przebieg ze środowiskiem

```bash przepis
python3 "$SKILL_DIR/scripts/kolekcja-probna.py" 20871
timeout 60 python3 "$SKILL_DIR/scripts/serwer-probny.py" 20871 & SERWER=$!
trap 'kill $SERWER 2>/dev/null' EXIT
sleep 1
newman run kolekcja.json -e srodowisko.json --color off | grep -E "assertions|status 201|20 produktów"
# oczekiwane: 20 produktów
# oczekiwane: status 201
# oczekiwane: assertions
```

### Iteracje z danych i zatrzymanie po porażce

```bash przepis
python3 "$SKILL_DIR/scripts/kolekcja-probna.py" 20872
timeout 60 python3 "$SKILL_DIR/scripts/serwer-probny.py" 20872 & SERWER=$!
trap 'kill $SERWER 2>/dev/null' EXIT
sleep 1
printf 'ilosc\n1\n8\n2\n' > dane.csv
newman run kolekcja.json -e srodowisko.json -d dane.csv --bail --color off > wynik.txt || echo "kod=$?"
grep -c "iteration: 2" wynik.txt
grep -c "iteration: 3" wynik.txt || true
# oczekiwane: kod=1
# oczekiwane: 2
# oczekiwane: 0
```

Kolumna CSV `ilosc` wypełnia `{{ilosc}}` w każdej iteracji. Z `--bail` iteracja 3 nie startuje; bez niego newman wykonałby całość i też zwróciłby 1.

### Raport JUnit i analiza czasów w JSON

```bash przepis
python3 "$SKILL_DIR/scripts/kolekcja-probna.py" 20873
timeout 60 python3 "$SKILL_DIR/scripts/serwer-probny.py" 20873 & SERWER=$!
trap 'kill $SERWER 2>/dev/null' EXIT
sleep 1
# opcja-spoza-pomocy: --reporter-junit-export — opcje raporterów newmana (dokumentacja newman, sekcja Reporters)
# opcja-spoza-pomocy: --reporter-json-export — opcje raporterów newmana (dokumentacja newman, sekcja Reporters)
newman run kolekcja.json -e srodowisko.json -r cli,junit,json --reporter-junit-export junit.xml --reporter-json-export wynik.json --color off > /dev/null
grep -c "<testcase" junit.xml
jq -r '.run.stats.assertions | "\(.total) razem, \(.failed) nieudanych"' wynik.json
# oczekiwane: 3
# oczekiwane: 3 razem, 0 nieudanych
```

W JUnit każde żądanie to `testsuite`, a każde `pm.test` to `testcase`.

### Zmienne z wiersza poleceń i kolejność pierwszeństwa

```bash przepis
python3 "$SKILL_DIR/scripts/kolekcja-probna.py" 20874
timeout 60 python3 "$SKILL_DIR/scripts/serwer-probny.py" 20874 & SERWER=$!
trap 'kill $SERWER 2>/dev/null' EXIT
sleep 1
newman run kolekcja.json -e srodowisko.json --env-var ilosc=9 --color off | grep -o "422 Unprocessable[^,]*" || true
newman run kolekcja.json -e srodowisko.json --global-var ilosc=9 --color off | grep -o "201 Created"
# oczekiwane: 422 Unprocessable Content
# oczekiwane: 201 Created
```

`--env-var` nadpisuje plik środowiska, a `--global-var` przegrywa ze środowiskiem (zostaje `ilosc=2`). Kolejność od najsilniejszej: dane iteracji, środowisko, zmienne kolekcji, globalne.

### Tylko jeden folder

```bash przepis
python3 "$SKILL_DIR/scripts/kolekcja-probna.py" 20875
timeout 60 python3 "$SKILL_DIR/scripts/serwer-probny.py" 20875 & SERWER=$!
trap 'kill $SERWER 2>/dev/null' EXIT
sleep 1
newman run kolekcja.json -e srodowisko.json --folder Produkty --color off | grep -E "requests"
newman run kolekcja.json --folder Nieistnieje --color off 2>&1 | grep -o "Unable to find a folder or request" || true
# oczekiwane: requests
# oczekiwane: Unable to find a folder or request
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `{{zmienna}}` wysłana dosłownie, 400 | zmienna nie istnieje, np. przy `--folder` bez żądania, które ją ustawia | `--env-var`, `--global-var` albo uruchom cały scenariusz |
| wartość ustawiona w teście nie trafia do eksportu | `pm.collectionVariables.set` nie jest eksportowane | `pm.environment.set` i `--export-environment` |
| kod 1 mimo działającego API | zbyt ostra asercja (np. czas poniżej 200 ms na wolnym środowisku) | próg w osobnym folderze albo wartość z zmiennej |
| test przechodzi, a pole znikło z API | sprawdzany tylko status | asercja `pm.response.to.have.jsonSchema(...)` |
| brak raportu HTML | `htmlextra` niezainstalowany | JUnit i JSON; instalacja w projekcie tylko za zgodą |
| sekret w logu CI | `--verbose` i raport JSON pokazują zmienne i odpowiedzi | `--silent`, raport w `$TMPDIR` |
| `ECONNREFUSED` | API nie działa albo zły `baseUrl` | `curl -sI` na adres, `--env-var baseUrl=...` |

## Pliki paczki

- `references/opcje-i-zmienne.md` — pełna lista opcji `newman run`, zakresy zmiennych, eksport stanu; sięgnij, gdy potrzebujesz opcji spoza przepisów.
- `references/budowa-kolekcji.md` — budowa JSON kolekcji, skrypty `test` i `prerequest`, asercje schematu, uwierzytelnienie; sięgnij, gdy piszesz albo poprawiasz kolekcję.
- `references/ci-i-raporty.md` — raporty JUnit i JSON, analiza czasów jq, test dymny po wdrożeniu, kolekcje z zewnątrz; sięgnij, gdy wpinasz newmana w potok.
- `scripts/serwer-probny.py` — lokalne API próbne (produkty i koszyk) do przepisów i własnych prób.
- `scripts/kolekcja-probna.py` — generuje wzorcową kolekcję i środowisko dla serwera próbnego.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `newman` · danaco-id-1040 · plik `SKILL.md`
