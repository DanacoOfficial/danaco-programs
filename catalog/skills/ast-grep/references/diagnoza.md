---
skill: ast-grep
danaco-id: danaco-id-0631
program: ast-grep
plik: references/diagnoza.md
temat: "Objaw, przyczyna, naprawa: wzorzec nie trafia, reguła milczy, poprawka psuje, test pada, skan wolny, błędy konfiguracji"
---

# Diagnoza: objaw, przyczyna, naprawa

Kiedy czytać ten plik: gdy ast-grep nic nie znajduje, znajduje za dużo, zapisuje zły wynik albo kończy
się błędem.

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `run` zwraca kod 1, brak trafień, choć kod istnieje | wzorzec jest innym węzłem niż kod (w Go wywołanie z jednym argumentem to konwersja typu; w Pythonie adnotacja to `generic_type`) | `--debug-query=pattern`, kontekst z `selector`; `skladnia-wzorcow.md` |
| wzorzec ma w drzewie `ERROR` | fragment nie jest poprawną konstrukcją języka (`try!` w Ruście, atrybut JSX osobno) | pełny kontekst i `selector` |
| trafia w jednym pliku, w innym nie | inny język: `.tsx` to Tsx, nie TypeScript | osobna reguła z `language: Tsx`, `generuj-reguly-tsx.py` |
| reguła z `inside` lub `has` milczy | brak `stopBy: end` | dopisz `stopBy: end` |
| `f($A, $$$B, $C)` nie trafia | metazmienna po `$$$` w środku listy | `nthChild` z `reverse: true` na relacji |
| `any` z constraints pomija część | constraint filtruje po pierwszym dopasowaniu | osobne reguły dla alternatyw |
| `-r` usunął średnik | węzeł wzorca zawierał średnik, a zamiennik nie | dopisz `;` do wzorca i zamiennika |
| drugi przebieg opakował już zmienione wywołania | `fix` dopasowuje własny wynik | `constraints` na metazmiennej; `kontrola-zestawu.py` |
| w kodzie zostały zagnieżdżone trafienia | jedno `-U` zmienia najbardziej zewnętrzne | pętla do zera (`refaktor-bezpieczny.sh`) |
| po zmianie `imported and not used` lub `undefined` | ast-grep nie zmienia importów | `goimports -w`, `ruff --select F401 --fix` |
| `predeclared any requires go1.18` | poprawka starsza niż wersja języka z `go.mod` | pomiń regułę albo podnieś `go` |
| kompilator zgłasza nowe błędy w nietkniętych miejscach | wzorzec trafił w inne API o tej samej nazwie | `constraints` na obiekcie, rozkład `-m` w raporcie |
| `ast-grep test`: kod 4, `FAIL … WW` | brak snapshotów | `--skip-snapshot-tests` albo `test -U` po przeglądzie |
| `[Noisy] Expect … to report no issue` | przypadek `valid` pasuje do reguły | zawęź regułę albo popraw przypadek |
| `[Missing] Expect … to report issues` | przypadek `invalid` nie pasuje | sprawdź wzorzec na drzewie przypadku |
| `Fail to parse yaml as Rule`, `missing field id` | pusty lub komentarzowy dokument YAML, brak `id` | usuń puste dokumenty `---`; w pliku testów brak reguł |
| `selector … matches no node in the context` | kontekst nie zawiera węzła o tym typie | `--debug-query=ast` na pełnym kontekście |
| `No ast-grep project configuration is found`, kod 3 | `scan` bez `-r` i bez `sgconfig.yml` | `-c ścieżka/sgconfig.yml` |
| `IO error … utils: No such file or directory` | katalog z `ruleDirs` nie istnieje | utwórz katalog (z plikiem, bo git nie trzyma pustych) |
| `Language must be specified for code from StdIn`, kod 3 | `--stdin` bez `--lang` | dodaj `--lang` |
| pliki z `.gitignore` w wynikach | katalog nie jest repozytorium git | `--globs '!build/**'` |
| reguła stylu zgłasza setki trafień w testach | brak `ignores` | `ignores` dla `**/test/**`, `**/*.test.*` |
| wolny skan, zajęty serwer | wszystkie rdzenie, zbyt szeroki zakres | `-j 4`, węższa ścieżka, `--filter` |
| `sg: WARNING … deprecated` | użyto aliasu `sg` | pisz `ast-grep`; bez PATH Danaco `sg` to `newgrp` |
| skrypt się zawiesił | `-i` (tryb interaktywny) bez terminala | podgląd i `-U` |
| wniosek „nie ma” wątpliwy | luka parsera (makra Rusta, kontekst Go) | druga kontrola `rg` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ast-grep` · danaco-id-0631 · plik `references/diagnoza.md`
