---
name: danaco-git-test
description: "Testowanie i naprawa projektu Danaco: program danaco-git-test (biblioteka danaco_git_test narzędzia MCP GitTest) sprawdza repozytorium w obszarach kodu, testów, konfiguracji, nagłówków, dokumentacji i struktury, podaje każde ustalenie z plikiem, wierszem, poziomem ważności i oczekiwaną wartością, a w trybie fix stosuje poprawki bezpieczne, każdą weryfikuje ponowną kontrolą i testami i cofa poprawkę z regresją. Używaj zawsze, gdy pada „przetestuj projekt”, „sprawdź repozytorium”, „napraw projekt”, „git-test”, „kontrola przed commitem lub push”, gdy hak pre-commit albo pre-push odrzucił zmianę albo trzeba odczytać przebieg w tle (runs, status, results)."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-1313
  program: danaco-git-test
  dziedzina: kod
  plik: SKILL.md
---

# danaco-git-test

Program jest poleceniem w PATH dla tej samej biblioteki `danaco_git_test`, której używa narzędzie MCP `GitTest` (grupa `DanacoGit`).
Agent w sesji Danaco Code CLI wybiera narzędzie `GitTest` (podgląd poprawek, postęp, praca w tle); polecenie służy
hakom repozytorium, skryptom, CI i pracy poza sesją MCP.

## Na tym serwerze

| Element | Wartość (sprawdzone 09.12.2026, wersja 1.2.2) |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/danaco-git-test` → wydanie produkcyjne `danaco-code-mcp`, `services/git-test/bin/danaco-git-test` |
| konfiguracja projektu | `.github/git-test.json` (obszary, progi, `mode`, `base`, `fix.verify_tests`) i wyjątki `.github/git-test-exceptions.tsv` |
| dziennik przebiegów | `$XDG_STATE_HOME/danaco-git-test/runs/<id>` (zmienna `DANACO_CODE_MCP_GIT_TEST_RUNS_DIR`) |
| opis formalny | `/danaco-nexus/danaco-projects/danaco-code-cli/danaco-code-mcp/repository/services/git-test/program.md` |

Kody wyjścia: `0` zaliczona, `1` niezaliczona (ustalenia blokujące), `2` błąd wywołania, `3` przebieg zatrzymany.

## Wybór zakresu

| Sytuacja | Wywołanie |
|---|---|
| hak przed commitem | `danaco-git-test --level pre-commit` (pliki w indeksie) |
| hak przed push | `danaco-git-test --level pre-push` (zmiany względem `origin/main`) |
| pełna kontrola projektu | `danaco-git-test --scope full` |
| wybrane obszary | `danaco-git-test --areas conflicts,headers` (wykaz: `--list-areas`) |
| naprawa | `danaco-git-test --fix` (poprawki weryfikowane, regresja cofana) |

## Przepisy

Przepisy pracują na repozytorium ze `scripts/sample-repository.sh`: rodzaj `konflikt` ma znaczniki scalania
w `src/app.py`, rodzaj `wersja` ma w nagłówku wersję 1.0.0 przy pliku `VERSION` z wersją 1.2.0.

### Ustalenie z plikiem i wierszem

```bash przepis
bash "$SKILL_DIR/scripts/sample-repository.sh" r konflikt > /dev/null && cd r
danaco-git-test --areas conflicts --no-run-log || echo "kod=$?"
# oczekiwane: [conflict.marker] src/app.py:2:1
# oczekiwane: wynik: niezaliczona
# oczekiwane: kod=1
```

Każde ustalenie ma postać `[reguła] plik:wiersz:kolumna: opis Oczekiwane: wartość oczekiwana`.

### Tryb fix: poprawka zweryfikowana

```bash przepis
bash "$SKILL_DIR/scripts/sample-repository.sh" r wersja > /dev/null && cd r
danaco-git-test --areas rules-versions --fix --no-run-log
git diff --stat
# oczekiwane: zachowana: składnia i ponowna kontrola obszaru bez nowych ustaleń
# oczekiwane: poprawionych automatycznie 1
# oczekiwane: src/app.py | 2 +-
```

Każda zmiana pliku ma w wyniku różnicę i powód. Poprawka, po której ponowna kontrola daje nowe ustalenie, składnia
się psuje albo test przestaje przechodzić, jest cofana i zgłaszana jako `fix.reverted`.

### Raport w JSON

```bash przepis
bash "$SKILL_DIR/scripts/sample-repository.sh" r konflikt > /dev/null && cd r
danaco-git-test --areas conflicts --json --no-run-log > raport.json || true
grep -E '"passed"|"findings_total"' raport.json
# oczekiwane: "passed": false
# oczekiwane: "findings_total": 3
```

Pola raportu: `passed`, `findings_total`, `by_rule`, `by_severity`, `by_area`, `fixes`, `results` (obszary z ustaleniami).

### Dziennik przebiegu

```bash przepis
bash "$SKILL_DIR/scripts/sample-repository.sh" r konflikt > /dev/null && cd r
export XDG_STATE_HOME="$PWD/../stan"
danaco-git-test --areas conflicts > /dev/null 2>&1 || true
id=$(danaco-git-test runs | awk 'NR==1{print $1}')
danaco-git-test status "$id"
# oczekiwane: ustalenia według reguł: conflict.marker=3
# oczekiwane: status failed
```

`watch <id>` śledzi przebieg na bieżąco, `stop <id>` go zatrzymuje, a `resume <id>` wykonuje tylko niewykonane jednostki,
gdy commit i zmiany są te same.

## Pułapki

- Obszar bez programu (na przykład `mutation` bez mutmut) ma stan `missing` i nie jest zaliczeniem; wynik mówi „z błędem braku programu”.
- `--fix` zmienia pliki drzewa roboczego; przed naprawą zatwierdź albo odłóż własne zmiany, żeby różnica dotyczyła tylko poprawek.
- Zakres `staged` widzi wyłącznie pliki w indeksie git; plik niedodany nie jest sprawdzany.
- Wyjątek reguły wymaga wiersza w `.github/git-test-exceptions.tsv` z czterema polami: reguła, wzorzec ścieżki, wzorzec treści, uzasadnienie.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `danaco-git-test` · danaco-id-1313 · plik `SKILL.md`
