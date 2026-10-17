---
name: axe
description: "Audytuje dostępność stron silnikiem axe-core 4.13 z wiersza poleceń (axe-core CLI 4.13.0) w Chrome bez okna przez chromedriver: reguły WCAG 2.0–2.2 A/AA wybierane tagami (wcag2a, wcag2aa, wcag22aa, best-practice) albo listą reguł, kilka adresów naraz, wynik w terminalu albo pełny JSON z naruszeniami, regułami zaliczonymi i niepewnymi, kod 1 z --exit dla CI. Używaj zawsze, gdy zadanie brzmi: sprawdź stronę silnikiem axe, lista naruszeń WCAG z selektorami w JSON, czy szablon przechodzi reguły WCAG 2.2, kontrola dostępności w potoku, porównanie z wynikiem axe DevTools — także gdy użytkownik nie wymienia axe."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie axe; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1003
  program: axe
  dziedzina: testy
  plik: SKILL.md
  wersja-programu: "4.13.0"
---

# axe — axe-core z wiersza poleceń

`axe` uruchamia silnik axe-core (ten sam co w rozszerzeniu axe DevTools) na wskazanych stronach
w Chrome bez okna. Silnik nie zgłasza fałszywych alarmów z założenia: co pewne — trafia do
`violations`, co wymaga oceny człowieka — do `incomplete`. JSON zawiera też `passes`, czyli dowód,
które reguły sprawdzono z wynikiem pozytywnym.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `axe` → nakładka `/danaco-nexus/danaco-programs/bin/axe` (node + `@axe-core/cli`) |
| wersja | CLI 4.13.0, silnik axe-core 4.13.0 |
| przeglądarka | nakładka dopisuje `--chrome-path` (Chrome for Testing z `bin/chrome`) i `--chromedriver-path` (zgodny `web/axe-core/program/chromedriver`), chyba że podasz własne |
| adresy | `http(s)://…` i `file:///ścieżka` (plik lokalny bez serwera); kilka adresów w jednym wywołaniu |
| kody wyjścia | 0 zawsze, chyba że `--exit` i są naruszenia — wtedy 1 |
| czas | jedna strona ok. 3 s (start Chrome i chromedriver) |

## Wybór narzędzia

| Zadanie | Program |
|---|---|
| silnik axe-core, tagi WCAG 2.2, JSON z `passes` i `incomplete` | **axe** |
| dwa silniki (htmlcs i axe), akcje przed testem, CSV | `pa11y` |
| wiele adresów z mapy strony w CI | `pa11y-ci` |
| raport dla klienta w HTML/XLSX | `achecker` |
| dostępność razem z wydajnością i SEO | `lighthouse` |
| stan po kliknięciu, za logowaniem | `playwright` z `@axe-core/playwright` |

## Opcje (z `axe --help`)

| Opcja | Znaczenie |
|---|---|
| `-t, --tags LISTA` | tagi reguł po przecinku: `wcag2a`, `wcag2aa`, `wcag21aa`, `wcag22aa`, `best-practice` |
| `-r, --rules LISTA` | tylko wskazane reguły (`image-alt,label`) |
| `-l, --disable LISTA` | wyłącza reguły |
| `-i, --include SEL`, `-e, --exclude SEL` | zawęża albo wyłącza fragmenty strony |
| `-s, --save [PLIK]` | zapis JSON (tablica, jeden obiekt na adres) |
| `-d, --dir KATALOG` | katalog zapisu wyniku |
| `-j, --stdout` | sam JSON na stdout, bez innych komunikatów |
| `--no-reporter` | bez raportu w terminalu (przy `--save`) |
| `-q, --exit` | kod 1, gdy są naruszenia |
| `--load-delay ms`, `--timeout s` | opóźnienie po załadowaniu, limit czasu (domyślnie 90 s) |
| `--chrome-options OPCJE` | dodatkowe opcje Chrome |
| `-v, --verbose` | metadane narzędzia i środowiska |

## Przepisy

Strony do prób zakłada `scripts/strony-probne.sh` i wypisuje ich adresy `file://`.

### Audyt strony w terminalu

```bash przepis
set -- $(sh "$SKILL_DIR/scripts/strony-probne.sh" s)
axe "$1" --tags wcag2a,wcag2aa > wynik.txt 2>&1
grep -E 'Violation of|issues detected' wynik.txt
# oczekiwane: Violation of "image-alt" with 1 occurrences!
# oczekiwane: Violation of "label" with 1 occurrences!
# oczekiwane: 4 Accessibility issues detected.
```

Każde naruszenie ma odnośnik do opisu reguły na dequeuniversity.com (po angielsku).

### Kontrola w CI z --exit

```bash przepis
set -- $(sh "$SKILL_DIR/scripts/strony-probne.sh" s)
axe "$2" --exit > /dev/null 2>&1; echo "poprawna=$?"
axe "$1" --exit > /dev/null 2>&1 || echo "z-bledami=$?"
# oczekiwane: poprawna=0
# oczekiwane: z-bledami=1
```

Bez `--exit` polecenie kończy się kodem 0 nawet przy naruszeniach — w potoku zawsze dodawaj tę opcję.

### JSON z tagami WCAG 2.2

```bash przepis
set -- $(sh "$SKILL_DIR/scripts/strony-probne.sh" s)
axe "$1" --tags wcag2a,wcag2aa,wcag22aa --stdout > wynik.json 2>/dev/null
python3 -c 'import json; d=json.load(open("wynik.json"))[0]; print(d["testEngine"]["version"], sorted(v["id"] for v in d["violations"])); print("selektor", d["violations"][2]["nodes"][0]["target"])'
# oczekiwane: 4.13.0 ['color-contrast', 'html-has-lang', 'image-alt', 'label']
# oczekiwane: selektor ['img']
```

`violations[].nodes[].target` to selektory do poprawy, `failureSummary` — co dokładnie naprawić.

### Wybrane reguły i fragment strony

```bash przepis
set -- $(sh "$SKILL_DIR/scripts/strony-probne.sh" s)
axe "$1" --stdout --rules image-alt,label 2>/dev/null > reguly.json
axe "$1" --stdout --disable color-contrast --include main 2>/dev/null > fragment.json
python3 -c 'import json; [print(p, sorted(v["id"] for v in json.load(open(p))[0]["violations"])) for p in ("reguly.json","fragment.json")]'
# oczekiwane: reguly.json ['image-alt', 'label']
# oczekiwane: fragment.json ['image-alt', 'label']
```

`--include main` wyklucza element `html`, więc znika też reguła `html-has-lang` — zawężaj świadomie.

### Kilka stron w jednym wywołaniu

```bash przepis
set -- $(sh "$SKILL_DIR/scripts/strony-probne.sh" s)
axe "$1" "$2" --no-reporter --save dwie.json > /dev/null 2>&1
python3 -c 'import json; [print(r["url"].rsplit("/",1)[1], len(r["violations"])) for r in json.load(open("dwie.json"))]'
# oczekiwane: strona.html 4
# oczekiwane: poprawna.html 0
```

## Pułapki

| Objaw | Przyczyna | Co zrobić |
|---|---|---|
| kod 0 mimo naruszeń | brak `--exit` | dodaj `--exit` w CI |
| błąd wersji chromedriver | własny Chrome bez zgodnego sterownika | podaj oba: `--chrome-path` i `--chromedriver-path` w tej samej wersji albo zostaw nakładkę |
| brak treści menu, okna, strony po zalogowaniu | axe bada stan po załadowaniu | `pa11y` z akcjami albo `playwright` z `@axe-core/playwright` |
| pole z samym `placeholder` nie jest zgłaszane | axe uznaje placeholder za nazwę | sprawdź też `pa11y` (htmlcs zgłasza) |
| JSON pomieszany z komunikatami | brak `--stdout` przy przekierowaniu | `--stdout` albo `--save` z `--no-reporter` |
| `incomplete` niepuste | reguła wymaga oceny człowieka (np. kontrast na obrazie tła) | oceń ręcznie, nie pomijaj |

## Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [scripts/strony-probne.sh](scripts/strony-probne.sh) | gdy potrzebujesz strony z naruszeniami WCAG i strony poprawnej do prób albo do pokazania działania kontroli |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `axe` · danaco-id-1003 · plik `SKILL.md`
