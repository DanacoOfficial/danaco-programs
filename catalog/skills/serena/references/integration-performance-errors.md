---
skill: serena
danaco-id: danaco-id-0876
program: serena
plik: references/integration-performance-errors.md
temat: "Integracja Sereny z innymi programami, czasy działania i typowe błędy"
---

# Serena – integracja, wydajność, typowe błędy

Kiedy czytać ten plik: gdy Serena zwraca błąd, działa wolno albo trzeba ją połączyć z testami, lintem i hakami.

## Integracja z innymi programami serwera

- `git` – każda sesja edycyjna na czystym drzewie, kontrola `git diff`, cofanie `git checkout -- plik`.
- `pytest`, `vitest`, `jest` – testy po refaktoryzacji (Serena nie uruchamia testów sama, chyba że
  przez `execute_shell_command`).
- `basedpyright`, `tsc`, `ruff`, `biome` – pełne sprawdzenie projektu po serii zmian.
- `ast-grep` – zmiany wzorców składniowych (np. wszystkie wywołania `requests.get(…, verify=False)`),
  których LSP nie obejmuje; `zoekt`/`rg` – wyszukiwanie tekstu (komentarze, napisy, pliki konfiguracji).
- `lefthook` – hooki gita z testami i lintem po zmianach agenta.

## Wydajność

- Start serwera MCP: ok. 0,8 s; pierwsze zapytanie uruchamia serwer języka (Pyright ok. 1–2 s, TS ok. 5 s).
- Zapytania po rozgrzaniu: dziesiąte części sekundy (`rename_symbol` 0,2 s w małym projekcie).
- Indeks (`serena project index`) w dużym repozytorium trwa długo i zajmuje pamięć serwera języka
  (setki MB dla dużych projektów TS) – buduj go raz i trzymaj w `.serena/cache/`.
- Jeden rozgrzany serwer HTTP (przepis „Serwer MCP przez HTTP (streamable-http)”) zamiast wielu procesów stdio, gdy pracuje kilku klientów.
- Pamięć podręczna konta: `/danaco-nexus/danaco-cache/accounts/<konto>/serena` (26 MB po Pythonie i TS).

## Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Enable vue …? [y/N]` i `Aborted!` | `project create` pyta o języki bez terminala | `--language …` i `< /dev/null` |
| `Tool 'rename_symbol' is not active` | projekt `read_only: true` albo tryb bez edycji | świadomie zmień `project.yml` / tryb |
| Brak `read_file`/`execute_shell_command` | kontekst klienta (`claude-code`, `ide`) | to zamierzone; pełny zestaw: `--context agent` |
| `Permission denied` przy `~/.serena` | uruchomiona binarka ze środowiska zamiast nakładki | `/danaco-nexus/danaco-programs/bin/serena` |
| Pierwsze zapytanie w nowym języku trwa długo / błąd sieci | pobieranie serwera języka | sieć przy pierwszym użyciu; potem z `SERENA_HOME` |
| Zmiana nazwy pominęła miejsca | konstrukcje dynamiczne, napisy, inne języki | `rg nazwa` po zmianie, testy |
| Klient MCP czeka bez końca | serwer wypisuje logi na stdout / zły transport | `--log-level WARNING`, transport `stdio`, okno logów wyłączone |
| Port HTTP zajęty | poprzedni serwer działa | `ss -ltnp | grep PORT`, zakończ proces |
| `1 validation error … Field required [type=missing]` | inna nazwa argumentu narzędzia (`name_path` vs `name_path_pattern`) | schemat z `tools/list` (`inputSchema`) |
| `Cannot delete, the symbol … is referenced in` | `safe_delete_symbol` znalazł użycia | najpierw usuń/zmień odwołania (lista wierszy w komunikacie) |
| `relative_path` nie znaleziony | ścieżka względem katalogu głównego projektu, nie bieżącego | ścieżki od korzenia projektu (`pakiet/kwoty.py`) |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `serena` · danaco-id-0876 · plik `references/integration-performance-errors.md`
