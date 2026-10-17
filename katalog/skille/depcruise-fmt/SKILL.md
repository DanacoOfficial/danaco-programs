---
name: depcruise-fmt
description: "Przerabia zapisany wynik JSON dependency-cruiser (depcruise -T json, wersja 18.5.0) na raport err lub err-html, graf dot, archi, mermaid albo d2, z filtrami --focus, --reaches, --collapse, --include-only i --exclude, bez ponownej analizy kodu; -e daje kod błędu przy naruszeniach. Używaj zawsze, gdy pada „raport HTML z wyniku depcruise”, „kilka widoków zależności z jednej analizy”, „graf jednej warstwy do dokumentacji”, „kod wyjścia CI z gotowego pliku wyników”, „mermaid z zależności modułów”, zwłaszcza w dużych projektach, gdzie analiza trwa długo."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0686
  program: depcruise-fmt
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "18.5.0"
---

# depcruise-fmt

Formater wyników dependency-cruiser. Czyta plik JSON z `depcruise -T json` i tworzy z niego raport albo
graf w wybranym formacie, z filtrami — bez ponownego przechodzenia kodu. Jedna analiza w CI, wiele
widoków: raport HTML dla przeglądu, graf warstw do dokumentacji, graf jednej funkcji do dyskusji.

## 1. Kiedy depcruise-fmt, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| kilka raportów lub grafów z jednej analizy, raport z artefaktu CI | `depcruise-fmt wynik.json -T …` |
| jeden format od razu z kodu | `depcruise src -T <format>` |
| analiza kodu i reguły | `depcruise` |
| zapis znanych naruszeń | `depcruise --baseline` (`depcruise-baseline`) |
| obraz z grafu `dot` | `dot -Tsvg` (Graphviz) |
| obraz z grafu `d2` | `d2` |
| szybki obraz grafu bez konfiguracji | `madge -i graf.svg` |

## 2. Instalacja na serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/depcruise-fmt` → `dependency-cruiser/bin/depcruise-fmt.mjs` |
| wersja | `depcruise-fmt --version` → `18.5.0` |
| formaty `-T` | `err` (domyślny), `err-html`, `dot`, `ddot`, `archi`, `flat`, `d2`, `mermaid`, `json` |
| filtry | `-I, --include-only`, `-F, --focus`, `-R, --reaches`, `-H, --highlight`, `-x, --exclude`, `-S, --collapse` |
| inne | `-f, --output-to PLIK`, `-P, --prefix` (odnośniki w `dot` i `err-html`), `-e, --exit-code` |
| obrazy | Graphviz `dot` 14.1.2 |

## 3. Zasady pracy

1. Wejście to wyłącznie JSON z `depcruise -T json` (albo `-f wynik.json`). Inny plik kończy się
   błędem Node `SyntaxError: … is not valid JSON` i kodem 1.
2. Bez `-e` kod wyjścia jest zawsze 0. Z `-e` jest niezerowy przy naruszeniach `error` (w projekcie
   próbnym 3, gdy `depcruise` dał 2 — `depcruise-fmt` liczy każdą krawędź cyklu osobno); same
   ostrzeżenia dają 0. W kontroli porównuj z zerem, nie z konkretną liczbą.
3. Filtry działają na zapisanym grafie: wynik pokazuje tylko to, co było w analizie. JSON zbieraj
   z tymi samymi `--include-only`, `--exclude` i `tsConfig`, co docelowe widoki.
4. JSON jest migawką — po zmianie kodu wygeneruj go ponownie, inaczej raport kłamie.
5. Duże grafy: `--collapse 2` (do drugiego poziomu katalogów), `-T archi` (warstwy), `--focus` z jednym
   obszarem. Obraz rysuje Graphviz: `-T dot | dot -Tsvg -o graf.svg`.
6. Wyniki zapisuj z `-f` w projekcie albo w `$TMPDIR`, nie w `~` (zamknięty do zapisu). Raporty
   opisują kod projektu, więc dziedziczą jego poufność.

## 4. Przepisy

Każdy przepis zapisuje wynik analizy projektu próbnego `assets/projekt-probny` (warstwa `ui` → `dane`
na skróty, cykl `domena` ↔ `dane`, sierota) i przerabia go programem `depcruise-fmt`.

### Przepis 1: raport HTML i lista naruszeń z jednego wyniku

```bash przepis
cp -r "$SKILL_DIR/assets/projekt-probny" p && cd p
depcruise src -T json -f wynik.json 2> /dev/null
depcruise-fmt wynik.json -T err-html -f raport.html
depcruise-fmt wynik.json -T err
grep -c 'ui-nie-do-danych' raport.html
# oczekiwane: error ui-nie-do-danych: src/ui/widok.js → src/dane/repo.js
# oczekiwane: x 4 dependency violations (3 errors, 1 warnings)
```

`depcruise` dla tego samego kodu podaje 3 naruszenia (2 błędy): `depcruise-fmt` wypisuje cykl osobno
dla każdej krawędzi (`repo.js → faktura.js` i `faktura.js → repo.js`).

### Przepis 2: kod wyjścia dla CI z gotowego pliku

```bash przepis
cp -r "$SKILL_DIR/assets/projekt-probny" p && cd p
depcruise src -T json -f wynik.json 2> /dev/null
depcruise-fmt wynik.json -T err > /dev/null && echo "bez -e: kod=0"
depcruise-fmt wynik.json -T err -e > /dev/null || echo "z -e: kod niezerowy"
depcruise-fmt wynik.json -T err -e --include-only '^src/sierota' > /dev/null && echo "same ostrzeżenia: kod=0"
# oczekiwane: bez -e: kod=0
# oczekiwane: z -e: kod niezerowy
# oczekiwane: same ostrzeżenia: kod=0
```

### Przepis 3: graf mermaid do dokumentacji

```bash przepis
cp -r "$SKILL_DIR/assets/projekt-probny" p && cd p
depcruise src -T json -f wynik.json 2> /dev/null
depcruise-fmt wynik.json -T mermaid --collapse 2 -f zaleznosci.mmd
head -1 zaleznosci.mmd
# oczekiwane: flowchart LR
```

Plik `.mmd` wklejasz do Markdown w bloku `mermaid`; obraz tworzy `mmdc`.

### Przepis 4: graf warstw i graf jednej warstwy w SVG

```bash przepis
cp -r "$SKILL_DIR/assets/projekt-probny" p && cd p
depcruise src -T json -f wynik.json 2> /dev/null
depcruise-fmt wynik.json -T archi | dot -Tsvg -o warstwy.svg
depcruise-fmt wynik.json -T dot --focus '^src/ui' | dot -Tsvg -o ui.svg
grep -c '<svg' warstwy.svg ui.svg
# oczekiwane: warstwy.svg:1
# oczekiwane: ui.svg:1
```

### Przepis 5: filtry `--exclude` i `--reaches`

```bash przepis
cp -r "$SKILL_DIR/assets/projekt-probny" p && cd p
depcruise src -T json -f wynik.json 2> /dev/null
depcruise-fmt wynik.json -T mermaid --exclude '^src/sierota' | grep -c sierota || echo "sierota wykluczona"
depcruise-fmt wynik.json -T err --reaches '^src/domena' | grep -c 'ui-nie-do-danych'
# oczekiwane: sierota wykluczona
# oczekiwane: 1
```

`--reaches` zostawia moduły, które sięgają do wskazanych (kto ucierpi na zmianie `domena`).

### Przepis 6: błędne wejście

```bash przepis
printf 'to nie jest json\n' > zly.json
depcruise-fmt zly.json -T err > /dev/null 2> blad.txt || echo "kod=$?"
grep -c 'is not valid JSON' blad.txt
# oczekiwane: kod=1
# oczekiwane: 1
```

## 5. Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `SyntaxError: … is not valid JSON` | wejście nie jest wynikiem `depcruise -T json` (np. wynik `-T err` albo pusty plik) | `depcruise src -T json -f wynik.json` |
| kontrola przechodzi mimo naruszeń | brak `-e` | `depcruise-fmt wynik.json -T err -e` |
| kod z `-e` różny od kodu `depcruise` | inne liczenie (krawędzie cyklu) | porównuj z zerem |
| raport nie widzi nowego modułu | JSON z wcześniejszej analizy | wygeneruj JSON ponownie |
| pusty graf po filtrze | wyrażenie nie pasuje do ścieżek w JSON | sprawdź ścieżki w wyniku: `jq -r '.modules[].source' wynik.json` |
| graf nieczytelny | za dużo modułów | `--collapse 2`, `-T archi`, `--focus` |
| `Error: write EPIPE` przy `\| head` | program nie obsługuje zamkniętego potoku | zapisz do pliku `-f`, potem `head` |
| brak obrazu | program nie rysuje | `-T dot \| dot -Tsvg -o graf.svg` |

## 6. Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `references/formaty-filtry-i-ci.md` | dobór formatu do odbiorcy, kombinacje filtrów, struktura wyniku JSON, wpięcie w CI z artefaktami |
| `assets/projekt-probny/.dependency-cruiser.cjs` | reguły projektu próbnego (warstwy, cykle, sieroty) |
| `assets/projekt-probny/src/ui/widok.js` | moduł UI importujący warstwę danych na skróty |
| `assets/projekt-probny/src/domena/faktura.js` | moduł domeny, część cyklu z warstwą danych |
| `assets/projekt-probny/src/dane/repo.js` | moduł danych, część cyklu z domeną |
| `assets/projekt-probny/src/sierota.js` | moduł osierocony bez importów |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `depcruise-fmt` · danaco-id-0686 · plik `SKILL.md`
