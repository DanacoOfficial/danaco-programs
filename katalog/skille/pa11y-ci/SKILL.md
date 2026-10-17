---
name: pa11y-ci
description: "Testuje dostępność WCAG wielu stron naraz (pa11y-ci 4.1.1 z pa11y 9.1.1 i axe-core 4.11): lista adresów w pliku .pa11yci albo mapa strony sitemap.xml z podmianą domeny produkcyjnej na lokalną i wykluczeniami, silniki htmlcs i axe, próg błędów globalny lub na adres, wynik w terminalu albo JSON, kod 2 przy błędach — kontrola dostępności w CI. Używaj zawsze, gdy pada: sprawdź dostępność całego serwisu, wszystkie podstrony z mapy strony, kontrola WCAG w potoku po zmianie szablonu, ile podstron nie spełnia WCAG, audyt dostępności przed wdrożeniem — także gdy użytkownik nie wymienia pa11y-ci."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie pa11y-ci; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1043
  program: pa11y-ci
  dziedzina: testy
  plik: SKILL.md
  wersja-programu: "4.1.1"
---

# pa11y-ci — dostępność WCAG wielu stron w CI

`pa11y-ci` uruchamia pa11y kolejno na liście adresów i zbiera wynik w jedno podsumowanie
„N/M URLs passed” z kodem wyjścia dla potoku. Lista pochodzi z pliku konfiguracji (`.pa11yci`)
albo z mapy strony (`--sitemap`). Do szczegółowej analizy jednej strony, akcji i raportu CSV
służy `pa11y`.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `pa11y-ci` → nakładka `/danaco-nexus/danaco-programs/bin/pa11y-ci` (`web/kontrola-stron/program`) |
| wersja | pa11y-ci 4.1.1; w środku własny pa11y 9.1.1 i axe-core 4.11.4 (starsze niż samodzielne `pa11y` 10 i `axe` 4.13) |
| przeglądarka | nakładka ustawia `PUPPETEER_EXECUTABLE_PATH` na Chrome for Testing |
| konfiguracja | `.pa11yci` (JSON) w katalogu bieżącym czytany automatycznie; `-c PLIK` wskazuje inny |
| kody wyjścia | 0 wszystkie adresy w granicy progu, 2 któryś adres ma za dużo błędów |
| czas | ok. 1–2 s na stronę lokalną |

## Opcje (z `pa11y-ci --help`)

| Opcja | Znaczenie |
|---|---|
| `-c, --config PLIK` | plik JSON lub JS z `defaults` (opcje pa11y) i `urls` |
| `-s, --sitemap URL` | adresy z mapy strony |
| `-f, --sitemap-find WZORZEC` / `-r, --sitemap-replace TEKST` | podmiana w adresach z mapy (domena produkcyjna → lokalna) |
| `-x, --sitemap-exclude WZORZEC` | pomija adresy pasujące do wzorca |
| `-T, --threshold N` | próg łącznej liczby błędów wszystkich adresów: kod 2, gdy błędów jest co najmniej N (domyślnie 0) |
| `-j, --json` | wynik JSON na stdout (`total`, `passes`, `errors`, `results`) |
| `--reporter MODUŁ` | własny reporter (moduł npm albo plik) |

Plik `.pa11yci`: `defaults` przyjmuje opcje pa11y (`runners`, `standard`, `timeout`, `wait`,
`actions`, `viewport`, `hideElements`, `ignore`, `threshold`), a każdy element `urls` może być
napisem albo obiektem `{"url": …, "threshold": …, "actions": […]}`.

## Przepisy

`scripts/serwis-probny.sh KATALOG` zakłada dwie strony (poprawną i z błędami) oraz `sitemap.xml`
z adresami `https://www.przyklad.pl/…`, uruchamia serwer HTTP na 127.0.0.1 i wypisuje port.

### Mapa strony z podmianą domeny

```bash przepis
P=$(sh "$SKILL_DIR/scripts/serwis-probny.sh" s); trap 'kill "$(cat s/serwer.pid)"' EXIT
pa11y-ci --sitemap "http://127.0.0.1:$P/sitemap.xml" --sitemap-find https://www.przyklad.pl --sitemap-replace "http://127.0.0.1:$P" > wynik.txt 2>&1 || echo "kod=$?"
grep -E 'errors|URLs passed' wynik.txt
# oczekiwane: index.html - 0 errors
# oczekiwane: kontakt.html - 2 errors
# oczekiwane: 1/2 URLs passed
# oczekiwane: kod=2
```

Bez `--sitemap-find`/`--sitemap-replace` pa11y-ci otworzy adresy z mapy dosłownie — mapa
generowana z domeną produkcyjną przetestuje produkcję, nie wersję lokalną.

### Plik .pa11yci z dwoma silnikami i progiem na adres

```bash przepis
P=$(sh "$SKILL_DIR/scripts/serwis-probny.sh" s); trap 'kill "$(cat s/serwer.pid)"' EXIT
cat > .pa11yci <<JSON
{"defaults": {"runners": ["htmlcs", "axe"], "standard": "WCAG2AA"},
 "urls": ["http://127.0.0.1:$P/index.html", {"url": "http://127.0.0.1:$P/kontakt.html", "threshold": 10}]}
JSON
pa11y-ci > wynik.txt 2>&1; echo "kod=$?"
grep -E 'within threshold|URLs passed' wynik.txt
# oczekiwane: (within threshold of 10)
# oczekiwane: 2/2 URLs passed
# oczekiwane: kod=0
```

Próg na adres pozwala przyjąć zastany stan starej podstrony i pilnować, by nie było gorzej,
a nowe podstrony trzymać na progu 0.

### Wynik JSON do dalszej obróbki

```bash przepis
P=$(sh "$SKILL_DIR/scripts/serwis-probny.sh" s); trap 'kill "$(cat s/serwer.pid)"' EXIT
pa11y-ci --json --sitemap "http://127.0.0.1:$P/sitemap.xml" -f https://www.przyklad.pl -r "http://127.0.0.1:$P" > wynik.json 2>/dev/null || echo "kod=$?"
python3 -c 'import json; d=json.load(open("wynik.json")); print("razem", d["total"], "zaliczone", d["passes"], "bledy", d["errors"]); print(sorted(len(v) for v in d["results"].values()))'
# oczekiwane: razem 2 zaliczone 1 bledy 2
# oczekiwane: [0, 2]
# oczekiwane: kod=2
```

### Wykluczenie adresów i próg globalny

```bash przepis
P=$(sh "$SKILL_DIR/scripts/serwis-probny.sh" s); trap 'kill "$(cat s/serwer.pid)"' EXIT
M="http://127.0.0.1:$P/sitemap.xml"; L="http://127.0.0.1:$P"
pa11y-ci -s "$M" -f https://www.przyklad.pl -r "$L" -x kontakt > bez.txt 2>&1; echo "bez-kontaktu=$?"
pa11y-ci -s "$M" -f https://www.przyklad.pl -r "$L" -T 2 > prog2.txt 2>&1 || echo "prog2=$?"
pa11y-ci -s "$M" -f https://www.przyklad.pl -r "$L" -T 3 > prog3.txt 2>&1; echo "prog3=$?"
tail -1 bez.txt; tail -1 prog3.txt
# oczekiwane: bez-kontaktu=0
# oczekiwane: prog2=2
# oczekiwane: prog3=0
# oczekiwane: 1/1 URLs passed
# oczekiwane: 1/2 URLs passed
```

`-T` z wiersza poleceń działa inaczej niż `threshold` w pliku: liczy błędy wszystkich adresów
razem i kończy się kodem 2, gdy jest ich **co najmniej** N (przy 2 błędach `-T 2` nie przechodzi,
`-T 3` przechodzi), a podsumowanie nadal pokazuje niezaliczone adresy. `threshold` adresu w
`.pa11yci` dopuszcza **do** N błędów włącznie.

## Pułapki

| Objaw | Przyczyna | Co zrobić |
|---|---|---|
| testowane są dodatkowe, nieznane adresy | `.pa11yci` w katalogu bieżącym jest czytany zawsze, także przy `--sitemap`, a jego `urls` dołączane | uruchamiaj w katalogu projektu świadomie albo podaj `-c` |
| testowana jest produkcja | adresy w mapie strony mają domenę produkcyjną | `--sitemap-find` i `--sitemap-replace` |
| kod 2 przy jednym błędzie | domyślny próg 0 | `threshold` adresu w `.pa11yci` (do N włącznie) albo `-T` (łącznie, poniżej N); nowe projekty trzymaj na 0 |
| brak ustaleń axe | domyślnie tylko htmlcs | `"defaults": {"runners": ["htmlcs", "axe"]}` |
| inne ustalenia niż w samodzielnym `pa11y` | pa11y-ci ma własny pa11y 9.1.1 i axe-core 4.11 | do porównań używaj tego samego narzędzia |
| strona za logowaniem pokazuje formularz logowania | brak sesji | `actions` w `defaults` (wypełnienie i wysłanie formularza) albo token w nagłówkach |

## Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [scripts/serwis-probny.sh](scripts/serwis-probny.sh) | gdy potrzebujesz lokalnego serwisu z mapą strony z domeną produkcyjną do prób albo do pokazania podmiany adresów |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pa11y-ci` · danaco-id-1043 · plik `SKILL.md`
