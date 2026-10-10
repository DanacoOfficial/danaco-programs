---
name: hurlfmt
description: "Formatuje i sprawdza pliki testów .hurl (hurlfmt 8.0.1): kanoniczny układ wpisów, tryb kontroli --check z kodem 3 dla plików do przeformatowania i kodem 2 dla błędów składni, poprawka --in-place, eksport do JSON (struktura żądań i asercji do skryptów) i HTML z podświetleniem składni, oraz zamiana poleceń curl (np. „Copy as cURL” z przeglądarki) na wpisy Hurl. Używaj zawsze, gdy trzeba sprawdzić styl i składnię testów Hurl w CI lub haku pre-commit, poprawić formatowanie, zamienić polecenia curl w test, wygenerować podgląd HTML albo JSON testów — także gdy użytkownik nie wymienia hurlfmt. Sam nie wysyła żądań."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie hurlfmt; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1024
  program: hurlfmt
  dziedzina: testy
  plik: SKILL.md
  wersja-programu: "8.0.1"
---

# hurlfmt — formatowanie i konwersja plików Hurl

hurlfmt czyta pliki `.hurl` (albo polecenia curl) i wypisuje je w postaci kanonicznej, w JSON lub
HTML. W pracy z testami Hurl pełni rolę formatera i lintera składni: `--check` w CI, `--in-place`
lokalnie. Testy wykonuje dopiero `hurl --test`.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `hurlfmt` → `/danaco-nexus/danaco-programs/bin/hurlfmt` |
| wersja | 8.0.1 (z tego samego wydania co `hurl`) |
| kody wyjścia | 0 bez zmian, 2 błąd składni (lub nieczytelne polecenie curl), 3 `--check`: plik wymaga formatowania |

## Opcje (z `hurlfmt --help`)

| Opcja | Znaczenie |
|---|---|
| `--check` | tylko sprawdź; wypisuje `would reformat: PLIK` |
| `--in-place` | popraw pliki w miejscu |
| `--in hurl\|curl` | format wejścia (domyślnie hurl) |
| `--out hurl\|json\|html` | format wyjścia (domyślnie hurl) |
| `--standalone` | pełna strona HTML ze stylami (z `--out html`) |
| `-o, --output PLIK` | zapis do pliku zamiast na stdout |
| `--color`, `--no-color` | kolory |

## Przepisy

### Kontrola stylu i poprawka w miejscu

```bash przepis
printf 'GET   http://127.0.0.1:8080/api\nHTTP   200\n[Asserts]\njsonpath   "$.a"   ==   1\n' > test.hurl
hurlfmt --check test.hurl || echo "kod=$?"
hurlfmt --in-place test.hurl
hurlfmt --check test.hurl && echo "po=0"; cat test.hurl
# oczekiwane: would reformat: test.hurl
# oczekiwane: kod=3
# oczekiwane: po=0
# oczekiwane: jsonpath "$.a" == 1
```

Kod 3 oznacza tylko formatowanie — w CI traktuj go jako błąd stylu, nie składni.

### Błąd składni

```bash przepis
printf 'GET http://127.0.0.1:8080/api\nHTTP 200\n[Asserts]\njsonpath "$.a" ===== 1\n' > zly.hurl
hurlfmt --check zly.hurl 2> blad.txt || echo "kod=$?"
grep -E 'Parsing predicate value|zly.hurl:4' blad.txt
# oczekiwane: kod=2
# oczekiwane: Parsing predicate value
# oczekiwane: zly.hurl:4:18
```

hurlfmt wskazuje plik, wiersz i kolumnę — szybsza kontrola składni niż uruchamianie testów.

### Polecenia curl w test

```bash przepis
printf '%s\n' "curl 'http://127.0.0.1:8080/produkty/2' -H 'Accept: application/json'" \
  "curl -X POST http://127.0.0.1:8080/api -H 'Content-Type: application/json' --data '{\"a\":1}'" \
  "curl 'http://127.0.0.1:8080/form' -d 'a=1&b=2' -u jan:haslo" > curl.txt
hurlfmt --in curl curl.txt > nowy.hurl; cat nowy.hurl
# oczekiwane: GET http://127.0.0.1:8080/produkty/2
# oczekiwane: Accept: application/json
# oczekiwane: POST http://127.0.0.1:8080/api
# oczekiwane: Content-Type: application/x-www-form-urlencoded
# oczekiwane: user: jan:haslo
```

Wynik to same żądania: dopisz `HTTP …` i `[Asserts]`, a dane logowania zamień na `{{zmienne}}`
podawane przez `hurl --secret`.

### Cudzysłów podwójny w poleceniu curl

```bash przepis
printf '%s\n' 'curl -H "Accept: application/json" http://127.0.0.1:8080/x' > curl.txt
hurlfmt --in curl curl.txt 2> blad.txt || echo "kod=$?"
grep -o 'Can not parse curl command' blad.txt
# oczekiwane: kod=2
# oczekiwane: Can not parse curl command
```

Konwerter rozumie wartości w apostrofach (tak zapisuje „Copy as cURL” z przeglądarki); polecenia
z cudzysłowami podwójnymi popraw przed konwersją.

### Eksport do JSON i HTML

```bash przepis
printf 'GET http://127.0.0.1:8080/api\nHTTP 200\n[Asserts]\njsonpath "$.a" == 1\n' > test.hurl
hurlfmt --out json test.hurl > test.json
python3 -c 'import json; e=json.load(open("test.json"))["entries"][0]; print(e["request"]["method"], e["response"]["status"], e["response"]["asserts"][0]["query"]["type"])'
hurlfmt --out html --standalone -o test.html test.hurl; grep -c '<html>' test.html
# oczekiwane: GET 200 jsonpath
# oczekiwane: 1
```

JSON pozwala skryptem policzyć asercje, wypisać listę endpointów albo porównać zestawy testów;
HTML z `--standalone` to czytelny podgląd do dokumentacji.

## Pułapki

| Objaw | Przyczyna | Co zrobić |
|---|---|---|
| CI czerwone przy poprawnych testach | `--check` zwraca 3 dla samego formatowania | `hurlfmt --in-place` lokalnie albo w haku pre-commit |
| `Can not parse curl command` | cudzysłowy podwójne, nieobsługiwana opcja curl | apostrofy, uproszczenie polecenia |
| test po konwersji nic nie sprawdza | konwersja daje same żądania | dopisz `HTTP` i `[Asserts]` |
| hasło z `-u` w pliku testu | konwersja przepisuje dane wprost | zamień na zmienną i `hurl --secret` |
| sprawdzenie działania testów | hurlfmt nie wysyła żądań | `hurl --test` |

## Pliki paczki

Paczka nie ma plików dodatkowych — przepisy tworzą dane same.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `hurlfmt` · danaco-id-1024 · plik `SKILL.md`
