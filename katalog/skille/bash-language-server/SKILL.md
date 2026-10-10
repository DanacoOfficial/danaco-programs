---
name: bash-language-server
description: "Serwer języka (LSP) dla skryptów Bash i sh: diagnostyka shellcheck na żywo, definicje i odwołania funkcji i zmiennych, symbole dokumentu, podpowiedzi, opis przy najechaniu, formatowanie przez shfmt; komunikacja JSON-RPC po stdio (bash-language-server start). Używaj zawsze, gdy edytor albo agent z klientem LSP pracuje na skryptach powłoki, gdy pada „skonfiguruj LSP dla Bash”, „gdzie zdefiniowano tę funkcję w skrypcie”, „spis funkcji dużego skryptu”, „diagnostyka skryptu w trakcie edycji”, także przy budowie własnego klienta LSP. Jednorazowa kontrola to shellcheck, formatowanie shfmt, YAML yaml-language-server."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (/danaco-nexus/danaco-programs/bin/bash-language-server, Node.js), offline, bez okna; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0636
  program: bash-language-server
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "5.8.1"
---

# bash-language-server

Proces działający w tle, który rozmawia z klientem protokołem LSP (JSON-RPC z nagłówkiem
`Content-Length`) po stdin i stdout. Parsuje skrypty przez tree-sitter, diagnostykę bierze z
`shellcheck` z `PATH`, formatowanie z `shfmt`. Nie ma trybu „sprawdź plik i zakończ” — każde
użycie to sesja: `initialize` → odpowiedź → `initialized` → `didOpen` → żądania → `shutdown`.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| wersja | 5.8.1 (`--version`) |
| start | wyłącznie `bash-language-server start` (stdio); bez podpolecenia wypisuje pomoc |
| diagnostyka | `shellcheck` z `/danaco-nexus/danaco-programs/bin` — przy okrojonym `PATH` serwer milczy |
| dziennik | `BASH_IDE_LOG_LEVEL=debug` — komunikaty idą protokołem (`window/logMessage`), nie na stderr |

Kiedy co innego: jednorazowa kontrola skryptów i CI — `shellcheck`; formatowanie — `shfmt`;
YAML — `yaml-language-server`; Markdown — `marksman`.

## Klient do prób i automatyzacji

`scripts/lsp-sesja.py` prowadzi krótką sesję: otwiera pliki, zbiera diagnostykę (format
`plik:wiersz:kolumna: poziom [źródło:kod] komunikat`, kod wyjścia 1 przy błędzie) i wysyła żądania
`--zadanie METODA:PLIK[:WIERSZ:KOLUMNA]` (`hover`, `definition`, `references`, `completion`,
`documentSymbol`, `formatting`; wiersze i kolumny od 1). Klient czeka na odpowiedź na `initialize`,
zanim wyśle cokolwiek dalej — serwer gubi komunikaty wysłane wcześniej.

## Przepisy

### Diagnostyka shellcheck przez LSP

```bash przepis
printf '#!/bin/bash\nkatalog=$1\nrm -rf $katalog/tmp\nfor f in $(ls *.txt); do echo "$f"; done\n' > skrypt.sh
timeout 60 python3 "$SKILL_DIR/scripts/lsp-sesja.py" --czekaj 6 skrypt.sh -- bash-language-server start || echo "kod=$?"
# oczekiwane: skrypt.sh:3:8: informacja [shellcheck:SC2086] Double quote to prevent globbing
# oczekiwane: skrypt.sh:4:10: błąd [shellcheck:SC2045] Iterating over ls output is fragile.
# oczekiwane: kod=1
```

Poziomy pochodzą z shellcheck (`error` → błąd, `info` → informacja). Kod 1 klienta oznacza co
najmniej jeden błąd.

### Definicja, opis i symbole dokumentu

```bash przepis
printf '#!/bin/bash\npobierz() {\n  echo pobrane\n}\nWYNIK=$(pobierz)\necho "$WYNIK"\n' > s.sh
timeout 60 python3 "$SKILL_DIR/scripts/lsp-sesja.py" --czekaj 5 --zadanie hover:s.sh:5:9 --zadanie definition:s.sh:5:9 --zadanie documentSymbol:s.sh s.sh -- bash-language-server start
# oczekiwane: Function: **pobierz** - *defined on line 2*
# oczekiwane: "range": {"start": {"line": 1, "character": 0}, "end": {"line": 3, "character": 1}}
# oczekiwane: "name": "WYNIK", "kind": 13
```

W odpowiedziach LSP wiersze i kolumny liczą się od 0 (`"line": 1` to drugi wiersz pliku). Rodzaje
symboli: 12 funkcja, 13 zmienna.

### Wersja i odpowiedź na initialize

```bash przepis
bash-language-server --version
m='{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"processId":null,"rootUri":null,"capabilities":{}}}'
{ printf 'Content-Length: %d\r\n\r\n%s' ${#m} "$m"; sleep 4; } | timeout 8 bash-language-server start | grep -o '"definitionProvider":true' || true
# oczekiwane: 5.8.1
# oczekiwane: "definitionProvider":true
```

Bez `timeout` proces czekałby na kolejne komunikaty bez końca — każde ręczne uruchomienie serwera
LSP owijaj w `timeout`.

## Konfiguracja edytora albo agenta

Polecenie serwera: `bash-language-server start`, języki `sh` i `bash`. Ustawienia (sekcja
`bashIde`, przez `workspace/configuration`): `shellcheckPath`, `shellcheckArguments`,
`shfmt.path`, `backgroundAnalysisMaxFiles` (domyślnie 500 — zmniejsz w wielkim repozytorium),
`globPattern` (które pliki indeksować w tle), `explainshellEndpoint` (opis poleceń z serwisu
explainshell; wymaga sieci).

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| proces wisi | brak sesji LSP na wejściu albo brak `timeout` | `timeout N`, klient z sesją |
| brak diagnostyki | `shellcheck` poza `PATH` albo `didOpen` przed odpowiedzią na `initialize` | pełny `PATH`, czekaj na `id: 1` |
| samo `bash-language-server` wypisuje pomoc | brak podpolecenia | `bash-language-server start` |
| dziennik debug „nie działa” | komunikaty idą protokołem | czytaj `window/logMessage` |
| powolny start w dużym repozytorium | analiza w tle wszystkich skryptów | `backgroundAnalysisMaxFiles`, `globPattern` |

## Pliki paczki

- `scripts/lsp-sesja.py` — uruchom, gdy trzeba sprawdzić skrypty przez serwer albo zadać mu
  żądanie (opis, definicja, odwołania, symbole, formatowanie) bez edytora.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `bash-language-server` · danaco-id-0636 · plik `SKILL.md`
