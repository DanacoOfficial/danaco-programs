---
skill: semgrep
danaco-id: danaco-id-0086
program: semgrep
plik: references/bledy-typowe-agenta.md
temat: "Czego model zwykle nie robi albo robi źle przy analizie bezpieczeństwa semgrepem"
---

# Błędy typowe agenta przy analizie bezpieczeństwa

Kiedy czytać ten plik: przed pierwszym skanem w zleceniu i przed napisaniem raportu.

| # | Błąd | Dlaczego szkodzi | Zamiast tego |
|---|---|---|---|
| 1 | Skan bez `--no-git-ignore` na kodzie nieśledzonym; „Nothing to scan” czytane jako czysto | zero plików sprawdzonych, zielony wynik | sprawdź w wyniku `paths.scanned` (kontrola wypisuje liczbę plików) |
| 2 | Kod wyjścia 0 uznany za brak problemów | bez `--error` semgrep zwraca 0 przy 29 trafieniach | `--error` albo analiza JSON jak w `kontrola-sast.sh` |
| 3 | Skan TypeScript samym `typescript/lang` | zero trafień na próbce, bo reguły wstrzyknięć są w `javascript/*` | `kontrola-sast.sh` albo `--config javascript/lang --config javascript/express` |
| 4 | Cały rejestr jednego języka (`python`) | reguły Django i SQLAlchemy dublują wynik Flaska | język + wykryte frameworki |
| 5 | Liczenie trafień zamiast miejsc („54 problemy”) | 54 trafienia to 34 miejsca; raport przesadza | scal po `path:start.line` |
| 6 | Zaufanie, że `generic/secrets` złapie hasło w kodzie | łapie formaty kluczy, nie `haslo = "..."` (3 języki, zmierzone) | reguły `danaco-*-sekret-w-kodzie` + `gitleaks` na historii |
| 7 | `# nosemgrep` w linii, gdzie „widać” błąd | działa tylko w `start.line` dopasowania, reguła open-redirect zaczyna się przy odczycie parametru | sprawdź `start.line` w JSON, podaj sufiks reguły i powód |
| 8 | Goły `# nosemgrep` | wycisza wszystkie reguły w linii, także przyszłe | `# nosemgrep: sufiks -- powód` |
| 9 | Wyłączenie reguły „bo hałasuje” | traci się prawdziwe trafienia (np. `missing-ssl-minversion` łapie `InsecureSkipVerify`) | pomiar `pomiar-trafien.py --bez-reguly` przed decyzją |
| 10 | Poprawka objawu (`shell=False` przy sklejonym poleceniu, `.replace("'", "")`) | luka zostaje, skan może zmilknąć albo nie | tabela poprawek w `falszywe-trafienia.md` |
| 11 | Własna reguła bez testu | za szeroka reguła uczy zespół wyciszać, za wąska milczy | `# ruleid:` i `# ok:` oraz `semgrep scan --test` |
| 12 | `metavariable-regex` bez `patterns:` albo regex w nawiasach klamrowych YAML | błąd parsera reguły | stylem blokowym, w `patterns` |
| 13 | `fix:` z metazmienną niezwiązaną we wzorcu | autopoprawka wstawia dosłownie `$...ARGS` | zwiąż w `pattern`, sprawdź `.fixed` w teście |
| 14 | `--config auto` | offline błąd `Cannot create auto config when metrics are off` | lokalne ścieżki reguł |
| 15 | `--experimental` w kontroli | pomija część trafień | tylko do iteracji nad regułą |
| 16 | Przeniesienie wniosku „semgrep nic nie znalazł” do „aplikacja jest bezpieczna” | brak autoryzacji, IDOR, konfiguracji, zależności i logiki | dopisz w raporcie, czego narzędzie nie obejmuje i kto to obejmuje (`zap`, `trivy`, przegląd tras) |
| 17 | Tryb diff bez zatwierdzonej bazy | `--baseline-commit` wymaga repozytorium z commitem bazowym | `git rev-parse REF` przed skanem |
| 18 | Pełny skan w każdym PR | dług blokuje nowe zmiany, zespół omija kontrolę | diff w PR, pełny skan nocą |
| 19 | Pisanie reguły taint dla języka, w którym wystarczy `pattern` | koszt i szum; taint w OSS działa tylko w obrębie funkcji | `pattern` dla stałych wzorców (md5, `verify=False`), taint tylko dla źródło→ujście |
| 20 | Poprawianie kodu klienta bez prośby o to | zlecenie „audyt” to raport, nie zmiana | raport z miejscami; poprawki tylko gdy zlecono |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `semgrep` · danaco-id-0086 · plik `references/bledy-typowe-agenta.md`
