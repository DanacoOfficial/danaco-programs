---
name: schemathesis
description: "Generuje testy API z opisu OpenAPI albo GraphQL (Schemathesis 4.28.0): wysyła setki wygenerowanych żądań, także z danymi poza schematem, i wykrywa błędy 500, odpowiedzi niezgodne ze schematem, nieopisane kody statusu, przyjmowanie nieprawidłowych danych i złą obsługę nieobsługiwanych metod; podaje polecenie curl do odtworzenia, ziarno losowania i raporty JUnit, HAR, NDJSON. Używaj zawsze, gdy trzeba przetestować API na podstawie specyfikacji OpenAPI, sprawdzić zgodność implementacji z kontraktem, sfuzzować endpointy FastAPI, Django REST albo Express przed wydaniem, także gdy użytkownik nie wymienia Schemathesis. Tylko na lokalnej lub testowej instancji."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie schemathesis; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1053
  program: schemathesis
  dziedzina: testy
  plik: SKILL.md
  wersja-programu: "4.28.0"
---

# schemathesis

Schemathesis czyta specyfikację API i sam wymyśla przypadki: przykłady ze specyfikacji, wartości
graniczne (faza `coverage`), losowe dane (faza `fuzzing`, Hypothesis) i sekwencje wywołań (faza
`stateful`, gdy specyfikacja ma linki). Każdą odpowiedź sprawdza zestawem kontroli.

**Wysyła setki żądań, także POST i DELETE z losowymi danymi.** Uruchamiaj wyłącznie na API
postawionym lokalnie (127.0.0.1) albo na środowisku testowym właściciela — nigdy na produkcji ani
cudzych adresach.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `schemathesis` → `/danaco-nexus/danaco-programs/kod/python-jakosc/srodowisko/bin/schemathesis` |
| wersja | 4.28.0 |
| kody | 0 brak błędów, 1 znalezione błędy |
| zapis | `.schemathesis/` (baza przykładów) i `schemathesis-report/` w katalogu bieżącym |

## Kontrole i ich znaczenie

| Wpis w podsumowaniu | Kontrola (`--checks`) | Znaczenie |
|---|---|---|
| `Server error` | `not_a_server_error` | odpowiedź 5xx |
| `Response violates schema` | `response_schema_conformance` | treść niezgodna ze schematem odpowiedzi |
| `Undocumented HTTP status code` | `status_code_conformance` | kod spoza `responses` |
| `API accepted schema-violating request` | `negative_data_rejection` | dane poza schematem przyjęte z 2xx zamiast 4xx |
| `API rejected schema-compliant request` | `positive_data_acceptance` | poprawne dane odrzucone |
| `Unsupported methods` | `unsupported_method` | metoda spoza specyfikacji nie dostaje 405 |
| — | `content_type_conformance`, `response_headers_conformance`, `ignored_auth`, `use_after_free`… | pozostałe |

## Opcje

| Opcja | Znaczenie |
|---|---|
| `LOKALIZACJA` | adres `…/openapi.json` albo plik; przy pliku wymagane `-u/--url ADRES_BAZOWY` (w wersji 4 nie ma `--base-url`) |
| `-n, --max-examples N` | przypadków na operację w fazie fuzzing |
| `--seed N`, `--generation-deterministic` | powtarzalność |
| `--phases examples,coverage,fuzzing,stateful` | wybór faz |
| `-c/--checks`, `--exclude-checks` | wybór kontroli |
| `--max-time S`, `--max-failures N`, `--rate-limit 10/s`, `--request-timeout S` | limity |
| `-H 'Authorization: Bearer …'`, `-a user:hasło` | uwierzytelnienie |
| `--include-path-regex`, `--exclude-method`… | wybór operacji |
| `--report junit,har,ndjson --report-dir KATALOG` | raporty |
| `-w N` | równoległe wątki |
| `--no-color` | wynik do pliku i grep |

## Przepisy

`scripts/uruchom-serwer.sh` stawia na wolnym porcie 127.0.0.1 `scripts/serwer-testowy.py` — API
z dwoma operacjami i celowymi błędami: `/dodaj/{a}/{b}` zwraca 500 dla `a == 0` i przyjmuje
wartości spoza zakresu, `/produkt/{id}` dla `id > 1000` podaje cenę jako napis. `--naprawiony`
usuwa błędy. Serwer zatrzymuje się `kill "$(cat serwer.pid)"`.

### API z błędami: cztery rodzaje niezgodności

```bash przepis
adres=$(bash "$SKILL_DIR/scripts/uruchom-serwer.sh")
kod=0; schemathesis run "$adres/openapi.json" -n 30 --seed 1 --no-color > wynik.txt 2>&1 || kod=$?
kill "$(cat serwer.pid)"
sed -n '/^Failures:/,/^Test cases/p' wynik.txt | grep -oE '(Server error|Response violates schema|API accepted schema-violating request|Undocumented HTTP status code)'
echo "kod=$kod"
# oczekiwane: Server error
# oczekiwane: Response violates schema
# oczekiwane: API accepted schema-violating request
# oczekiwane: kod=1
# limit: 300
```

### Odtworzenie zgłoszonego błędu

```bash przepis
adres=$(bash "$SKILL_DIR/scripts/uruchom-serwer.sh")
schemathesis run "$adres/openapi.json" -n 30 --seed 1 --no-color --checks not_a_server_error > wynik.txt 2>&1 || true
polecenie=$(grep -m1 -oE "curl -X GET [^ ]+/dodaj/0/[0-9]+" wynik.txt)
echo "$polecenie" | sed 's|http://127.0.0.1:[0-9]*|ADRES|'
python3 -I -c 'import sys, urllib.request, urllib.error
try: urllib.request.urlopen(sys.argv[1])
except urllib.error.HTTPError as e: print("status", e.code)' "$(echo "$polecenie" | awk '{print $4}')"
kill "$(cat serwer.pid)"
# oczekiwane: curl -X GET ADRES/dodaj/0/
# oczekiwane: status 500
# limit: 300
```

Każdy błąd ma wiersz `Reproduce with: curl …` — wklej go do zgłoszenia.

### Po naprawie: wszystko przechodzi

```bash przepis
adres=$(bash "$SKILL_DIR/scripts/uruchom-serwer.sh" --naprawiony)
schemathesis run "$adres/openapi.json" -n 30 --seed 1 --no-color > wynik.txt 2>&1
kill "$(cat serwer.pid)"
grep -oE '[0-9]+ generated, [0-9]+ passed' wynik.txt
# oczekiwane: generated
# oczekiwane: passed
# limit: 300
```

Naprawa objęła też specyfikację: odpowiedź 400 trzeba opisać w `responses`, inaczej
`status_code_conformance` zgłosi ją jako nieudokumentowaną.

### Specyfikacja z pliku, wybrane fazy i raport JUnit

```bash przepis
adres=$(bash "$SKILL_DIR/scripts/uruchom-serwer.sh" --naprawiony)
python3 -I -c 'import sys, urllib.request; open("spec.json", "wb").write(urllib.request.urlopen(sys.argv[1] + "/openapi.json").read())' "$adres"
schemathesis run spec.json -u "$adres" -n 10 --seed 1 --phases examples,coverage --report junit --report-dir raporty --no-color > wynik.txt 2>&1
kill "$(cat serwer.pid)"
grep -o 'Fuzzing (disabled)' wynik.txt; ls raporty | grep -c '^junit-.*\.xml$'
# oczekiwane: Fuzzing (disabled)
# oczekiwane: 1
# limit: 300
```

## Praca z prawdziwym API

1. Postaw API lokalnie (`uvicorn app:app --port 18000`, `python manage.py runserver`) albo użyj
   środowiska testowego; bazę danych testową, nie produkcyjną.
2. Zacznij od `-n 20 --phases examples,coverage`, potem pełny przebieg z `--max-time`.
3. Uwierzytelnienie `-H 'Authorization: Bearer $TOKEN'` z tokenem konta testowego (token poza
   historią poleceń i raportem).
4. Błędy grupuj według kontroli; dla każdego `Reproduce with: curl …`, `Seed` i poprawka w kodzie
   albo w specyfikacji.

## Pułapki

| Objaw | Przyczyna | Co zrobić |
|---|---|---|
| `Unsupported methods` na serwerze z `http.server` | domyślnie 501 zamiast 405 | API ma odpowiadać 405 z `Allow` |
| `Undocumented HTTP status code` po dodaniu walidacji | 400/422 nieopisane w specyfikacji | dopisz kody do `responses` |
| `--base-url` nieznana opcja | składnia wersji 3 | `-u/--url` |
| wynik różny przy kolejnych przebiegach | losowanie i baza `.schemathesis/` | `--seed`, `--generation-deterministic` |
| dane testowe w bazie po przebiegu | POST i DELETE z losowymi danymi | tylko baza testowa; czyszczenie po teście |
| kolory i ramki w pliku wyniku | wyjście terminalowe | `--no-color` |

## Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [scripts/uruchom-serwer.sh](scripts/uruchom-serwer.sh) | gdy potrzebujesz lokalnego API testowego na wolnym porcie do próby lub pokazu |
| [scripts/serwer-testowy.py](scripts/serwer-testowy.py) | gdy chcesz zobaczyć, jak wyglądają celowe błędy i ich naprawa w kodzie oraz specyfikacji |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `schemathesis` · danaco-id-1053 · plik `SKILL.md`
