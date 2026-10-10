---
skill: ast-grep
danaco-id: danaco-id-0631
program: ast-grep
plik: references/integracja-wydajnosc-bledy.md
temat: "Integracja z bramką, lefthook, watchexec i formaterami; pomiary wydajności; tabela błędów; lista kontrolna"
---

# ast-grep – integracja z innymi programami, wydajność, typowe błędy

Kiedy czytać ten plik: gdy wpinasz ast-grep w hak gita, CI albo bramkę, gdy skan jest wolny albo zjada pamięć, i gdy program zwraca niezrozumiały błąd lub kod wyjścia.

## Integracja z innymi programami serwera

- **`bramka`** (`/danaco-nexus/danaco-programs/bin/bramka`): w trybie `--jakosc` (i `--przed-scaleniem`) dla JS/TS
  moduł `/danaco-nexus/danaco-programs/kod/bramka/bramka/jezyk_js.py` (funkcja `_wydmuszki`) woła
  `ast-grep scan --inline-rules <reguły> --json=stream <zmienione pliki testów>` z czterema regułami:
  `bez-asercji`, `tautologia`, `pominiecie` (`.skip`, `.only`, `xit`, `xdescribe` i oznaczenia testów na później)
  i `oczekiwanie-bez-dopasowania`. Zgłasza tylko trafienia w zmienionych liniach; linia z komentarzem
  `bramka: wydmuszka-ok` jest pomijana. Gdy ast-grep nie jest dostępny w PATH, ta część kontroli
  zostaje pominięta. Python (wydmuszki przez własny parser bramki), Go i Rust nie używają ast-grep.
  Własnych reguł ast-grep bramka nie uruchamia, a `.bramka.toml` nie przyjmuje dodatkowych poleceń —
  reguły projektu (`ast-grep scan`) wpinaj obok bramki.
- **`lefthook`** (hak gita) — sprawdzone w repozytorium próbnym z `sgconfig.yml` i regułą `bez-console-log`:

  ```yaml
  # lefthook.yml
  pre-commit:
    commands:
      ast-grep:
        glob: "*.{ts,tsx,py,go}"
        run: ast-grep scan --error {staged_files}
  ```

  `--error` podnosi wszystkie reguły do wagi `error`, więc `lefthook run pre-commit` zakończył się
  `exit status 1` i commit nie powstał. Pierwsza próba padła z `IO error … utils: No such file or
  directory` (`exit status 6`): `sgconfig.yml` wskazywał katalog `utils`, którego nie było — git nie
  przechowuje pustych katalogów, więc zostaw w nich `.gitkeep` albo usuń wpis z konfiguracji.
- **`watchexec`**: `watchexec -e ts,py -- ast-grep scan --report-style short` — reguły po każdym zapisie.
- **Formatery i kompilatory po `-U`**: `prettier --check`/`--write` (przepis 2 w `przepisy.md`), `ruff check` i `ruff format`
  (przepis 4 w `przepisy.md`), `goimports -w` + `go build` (przepis 5 w `przepisy.md`), `tsc --noEmit` dla TypeScript.
- **`rg`** do zawężenia listy plików przed kosztownym skanem: `rg -l 'Println' -t go | xargs ast-grep run …`.
- **`semgrep`/`opengrep`**: gotowe zestawy reguł bezpieczeństwa; ast-grep dla reguł specyficznych dla
  projektu i szybkich codemodów.
- **`difft`**: przegląd zmian po masowym przepisaniu (`GIT_EXTERNAL_DIFF=difft git diff`) — pokazuje
  zmianę składniową zamiast szumu formatowania.
- **`jq`** do obróbki `--json`, **CI GitHub** — `--format github` (przepis 14 w `przepisy.md`).

## Wydajność

| Pomiar (29.09.2026, serwer obciążony innymi zadaniami) | Wynik |
|---|---|
| mały projekt (4 pliki), `run` albo `scan` | 0,01–0,04 s |
| `wrangler` z `node_modules` Node: 757 plików JS (≈15 MB w samym `wrangler-dist`), `-j 2` | 1,5 s, 364 MB RAM, 37 trafień |
| to samo, `-j 8` | 0,8 s, 495 MB RAM |
| `test` z jedną regułą i snapshotami | 0,01 s |

- Czas rośnie z objętością kodu i liczbą reguł, a pamięć z wielkością pojedynczych plików
  (pakiety z wielomegabajtowymi plikami JS podnoszą RSS do setek MB).
- Na współdzielonym serwerze ustaw `-j 2`–`-j 4`; domyślne `-j 0` bierze wszystkie rdzenie.
- Zawężaj ścieżki (`src/` zamiast `.`), `--globs '!**/node_modules/**'` poza repozytorium git (tam
  `.gitignore` nie działa) i `--files-with-matches`, gdy potrzebujesz tylko listy plików.
- `--max-results N` w `scan` przerywa skan po N trafieniach — dobre do szybkiego „czy w ogóle występuje”.

## Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| Reguła z `inside`/`has` nic nie znajduje | bez `stopBy: end` sprawdzany jest tylko bezpośredni rodzic/dziecko | dopisz `stopBy: end` (przepis 7 w `przepisy.md`) |
| Po `-r` zniknął średnik | średnik należał do dopasowanego węzła | dodaj `;` do wzorca i zamiennika (przepis 2 w `przepisy.md`) |
| Wzorzec `pakiet.Funkcja($$$A)` w Go nie trafia (kod 1) | parsuje się jako konwersja typu | kontekst `func f() { … }` + `--selector call_expression` (przepis 5 w `przepisy.md`) |
| `go build`: `imported and not used` / `undefined` po przepisaniu | ast-grep nie zmienia importów | `goimports -w`; w innych językach formater/linter z naprawą importów |
| Reguła z `constraints` pomija część przypadków | warunki filtrują po dopasowaniu, `$$$` nie próbuje innych argumentów | celuj w węzeł (`kind: keyword_argument` + `has`) (przepis 10 w `przepisy.md`) |
| `Error: No ast-grep project configuration is found.`, kod 3 | `scan` bez `-r`/`--inline-rules` poza projektem | `-c ścieżka/sgconfig.yml` albo `ast-grep new project` |
| `Language must be specified for code from StdIn.`, kod 3 | `--stdin` bez `--lang` | dodaj `--lang python` itd. |
| `--debug-query` kończy się błędem o `--lang` | tryb diagnostyczny wymaga jawnego języka | dodaj `--lang` |
| `ast-grep test`: `FAIL … WW`, kod 4 | brak lub nieaktualne snapshoty | przejrzyj zmianę, `ast-grep test -U` |
| `[Noisy] Expect … to report no issue` | przypadek `valid` pasuje do reguły | zawęź regułę albo popraw przypadek testowy |
| Pliki z `.gitignore` pojawiają się w wynikach | katalog nie jest repozytorium git | `--globs '!build/**'` albo pracuj w repo |
| `sg: WARNING … deprecated` w logach | użyto aliasu `sg` | pisz `ast-grep`; ostrzeżenie idzie na stderr, JSON na stdout pozostaje poprawny |
| `sg` wypisuje `Składnia: sg <grupa>` | PATH bez katalogów Danaco, działa `/usr/bin/sg` (`newgrp`) | wczytaj `sciezki.sh` albo pisz `ast-grep` |
| Skrypt zawiesza się albo drukuje sekwencje sterujące | `-i` (tryb interaktywny) bez terminala | w automatyzacji tylko podgląd + `-U` |
| Import SARIF odrzucony | pole `version` = `0.45.3` | popraw `jq '.version="2.1.0"'` (przepis 14 w `przepisy.md`) |
| `sgconfig.yml` wskazuje nieistniejący katalog | `new project -y` zapisał ścieżki bezwzględne | zamień na względne (przepis 9 w `przepisy.md`) |
| `IO error for operation on …/utils: No such file or directory`, kod 6 | katalog z `ruleDirs`/`utilDirs` nie istnieje (np. pusty katalog nie trafił do gita) | utwórz katalog z `.gitkeep` albo usuń wpis z `sgconfig.yml` |

## Lista kontrolna

- [ ] Wzorzec sprawdzony najpierw bez `-r`: liczba trafień zgodna z oczekiwaną (`--json=compact | jq length`).
- [ ] Dla nietypowej składni obejrzane drzewo `--debug-query --lang …`; w Go wywołania przez kontekst i `--selector`.
- [ ] `inside`/`has` mają `stopBy: end`, chyba że celowo chodzi o najbliższy węzeł.
- [ ] Przepisanie: diff przejrzany, dopiero potem `-U`; średniki i przecinki objęte wzorcem.
- [ ] Po `-U`: formater, kompilator/linter (`goimports`, `ruff`, `prettier`, `tsc`) i testy.
- [ ] Reguły projektu mają testy `valid`/`invalid` i snapshoty; `ast-grep test` przechodzi.
- [ ] `sgconfig.yml` ma ścieżki względne; reguły blokujące mają `severity: error`.
- [ ] Zakres skanu sprawdzony (`--inspect summary`), poza gitem wykluczone `node_modules`/`build`.
- [ ] W skryptach `ast-grep`, nie `sg`; bez `-i`; kod 1 z `run` obsłużony jako „brak trafień”.
- [ ] Próby i kopie kodu w `$TMPDIR`, nie w `~` ani w repozytorium.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ast-grep` · danaco-id-0631 · plik `references/integracja-wydajnosc-bledy.md`
