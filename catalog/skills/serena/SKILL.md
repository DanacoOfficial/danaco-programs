---
name: serena
description: "Serena 1.7 to serwer MCP pracy z kodem przez symbole na serwerach języka (Pyright, typescript-language-server i inne): mapa symboli, symbol z ciałem, odwołania w całym projekcie, zmiana nazwy we wszystkich plikach z importami bez trafiania w inne symbole o tej samej nazwie, edycje na poziomie symboli, bezpieczne usuwanie, diagnostyka typów, pamięć projektu. Paczka ma klienta z powłoki, zmianę nazwy z kontrolą (diagnostyka, wystąpienia tekstowe, testy, cofnięcie) i mapę repozytorium. Używaj zawsze w dużym repozytorium zamiast czytania całych plików, przy „kto używa tej funkcji”, „zmień nazwę w całym projekcie”, „gdzie to jest zdefiniowane”, orientacji w nieznanym kodzie. Małe projekty to rg, zmiany kształtu wywołań ast-grep."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (serena, serena-agent); pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-0876
  program: serena
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "1.7.0"
---

# serena

Serena daje agentowi to, co IDE daje programiście: listę symboli pliku, „przejdź do definicji”,
„znajdź odwołania”, „zmień nazwę” — liczone przez serwer języka, więc z rozumieniem zakresów,
importów i typów. Działa jako serwer MCP; z powłoki wywołuje się ją skryptem `serena-cli.py`
(jedna sesja serwera, wiele wywołań, wynik JSON).

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenia | `serena` i `serena-agent` (alias) → nakładka ustawia `SERENA_HOME=/danaco-nexus/danaco-cache/accounts/<konto>/serena`; `serena-hooks` — osobny skill |
| wersja | Serena 1.7.0; 28 narzędzi MCP w kontekście `agent` |
| serwery języka | Pyright gotowy; inne języki (np. TypeScript, 26 MB) pobierane przy pierwszym projekcie, osobno dla każdego konta |
| projekt | `.serena/` w katalogu projektu: `project.yml` i `memories/` do repozytorium, `cache/` i `project.local.yml` nie |
| czasy | projekt i indeks 4 s; jedno wywołanie przez `serena-cli.py` 4 s (start serwera i Pyright); zmiana nazwy z testami 12 s |

Kiedy co innego: kilka plików albo tekst, komentarze, konfiguracja — `rg`; zmiana kształtu
wywołań w setkach miejsc i reguły CI — `ast-grep`; wyszukiwanie w wielu repozytoriach — `zoekt`;
jednorazowe odwołania w Zig — `zls`; języki bez serwera LSP — `rg`.

## Kolejność pracy

1. **Mapa** (`scripts/mapa-projektu.py`) — symbole wszystkich plików zamiast czytania całości.
2. **Lokalizacja** — `find_symbol` z `include_body: false`, potem ciało tylko potrzebnego symbolu.
3. **Zasięg** — `find_referencing_symbols` przed każdą zmianą: to lista miejsc do testów.
4. **Edycja symboliczna** — `rename_symbol`, `replace_symbol_body`, `insert_after_symbol`,
   `safe_delete_symbol` zamiast edycji wierszy.
5. **Kontrola** — `get_diagnostics_for_file`, `git diff`, testy; LSP nie zmienia komentarzy,
   napisów ani konstrukcji dynamicznych (`getattr`) — przejrzyj je `rg -w`.

## Przepisy

Przepisy pracują na repozytorium ze `scripts/projekt-probny.sh`: `sklep/ceny.py` (funkcja
`brutto`), `sklep/koszyk.py` (klasa `Koszyk` z metodą `wartosc`), test i projekt Sereny z indeksem.

### Mapa projektu

```bash przepis
# limit: 300
bash "$SKILL_DIR/scripts/projekt-probny.sh" p > /dev/null && cd p
python3 "$SKILL_DIR/scripts/mapa-projektu.py" . -o mapa.md 2>&1 | grep -o 'symboli: [0-9]*'
grep -E 'function `brutto`|method `wartosc`' mapa.md
# oczekiwane: symboli: 7
# oczekiwane: - function `brutto`
# oczekiwane:   - method `wartosc`
```

### Kto używa funkcji

```bash przepis
# limit: 300
bash "$SKILL_DIR/scripts/projekt-probny.sh" p > /dev/null && cd p
python3 "$SKILL_DIR/scripts/serena-cli.py" . find_referencing_symbols '{"name_path": "brutto", "relative_path": "sklep/ceny.py"}' 2>/dev/null > odw.json
python3 -c "import json; w=json.load(open('odw.json'))['wynik']; print(sorted(w)); print([s['name_path'] for s in w['sklep/koszyk.py']['Method']])"
# oczekiwane: ['sklep/koszyk.py']
# oczekiwane: ['Koszyk/wartosc']
```

Odpowiedź grupuje odwołania według pliku i rodzaju symbolu, z fragmentem kodu wokół
(`content_around_reference`) i zakresem wierszy liczonym od 0.

### Zmiana nazwy z kontrolą

```bash przepis
# limit: 300
bash "$SKILL_DIR/scripts/projekt-probny.sh" p > /dev/null && cd p
bash "$SKILL_DIR/scripts/zmien-nazwe.sh" . sklep/ceny.py brutto cena_brutto "python3 -m pytest -q -p no:cacheprovider" 2>&1
grep -c 'cena_brutto' sklep/koszyk.py
# oczekiwane: Successfully renamed 'brutto' to 'cena_brutto' (2 changes applied)
# oczekiwane: diagnostyka: bez błędów
# oczekiwane: tekst: ./sklep/ceny.py:5:    """Cena brutto z ceny netto."""
# oczekiwane: TESTY OK
# oczekiwane: 2
```

Skrypt wymaga czystego drzewa git, zmienia nazwę przez serwer języka, sprawdza diagnostykę
zmienionych plików, wypisuje pozostałe wystąpienia tekstowe (tu docstring — słowo, nie symbol)
i uruchamia testy; przy porażce testów cofa zmiany (kod 4).

### Argumenty narzędzia i bezpieczne usuwanie

```bash przepis
# limit: 300
bash "$SKILL_DIR/scripts/projekt-probny.sh" p > /dev/null && cd p
python3 "$SKILL_DIR/scripts/serena-cli.py" . --schemat safe_delete_symbol 2>/dev/null | grep -o '"name_path_pattern"' | head -1
python3 "$SKILL_DIR/scripts/serena-cli.py" . safe_delete_symbol '{"name_path_pattern": "brutto", "relative_path": "sklep/ceny.py"}' 2>/dev/null | grep -o 'Cannot delete, the symbol brutto is referenced in'
# oczekiwane: "name_path_pattern"
# oczekiwane: Cannot delete, the symbol brutto is referenced in
```

Nazwy argumentów różnią się między narzędziami (`safe_delete_symbol` — `name_path_pattern`,
`rename_symbol` — `name_path`); sprawdzaj `--schemat`, zamiast zgadywać. Wiele wywołań w jednej
sesji: pary `NARZĘDZIE 'JSON'` jedna po drugiej albo `--wsad plik.jsonl`.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Enable vue …? [y/N]` i `Aborted!` | `project create` pyta o języki bez terminala | `--language …` i `< /dev/null` |
| `1 validation error … Field required` | zła nazwa argumentu narzędzia | `serena-cli.py . --schemat NARZĘDZIE` |
| `Tool 'rename_symbol' is not active` | `read_only: true` w `project.yml` albo tryb bez edycji | świadoma zmiana konfiguracji projektu |
| brak `read_file` i `execute_shell_command` | kontekst `claude-code` albo `ide` | pełny zestaw: `--context agent` |
| `Permission denied` w `~/.serena` | binarka ze środowiska zamiast nakładki | `/danaco-nexus/danaco-programs/bin/serena` |
| zmiana nazwy pominęła miejsca | komentarze, napisy, konstrukcje dynamiczne | `rg -w stara_nazwa`, testy |
| odwołania tylko z jednego pliku | zapytanie z miejsca deklaracji w niezaindeksowanym projekcie | `project create --index`; kontrola `rg` |
| `relative_path` nie znaleziony | ścieżka od bieżącego katalogu zamiast od korzenia projektu | ścieżka od korzenia (`sklep/ceny.py`) |

Konfiguracji Claude kont nie zmieniaj; wzorzec `.mcp.json` i hooków przekaż właścicielowi
(`references/recipes.md`, przepis „Podłączenie do klienta MCP i hooki sesji – WZORZEC”).

## Pliki paczki

- `scripts/serena-cli.py` — wywołanie dowolnego narzędzia z powłoki (`--lista`, `--schemat`,
  pary narzędzie–JSON, `--wsad`, `--kontekst`, `--czas`); używaj przy każdym pytaniu do Sereny.
- `scripts/klient_mcp.py` — klient MCP (JSON-RPC przez stdio) importowany przez skrypty; sięgnij,
  gdy piszesz własny skrypt w Pythonie.
- `scripts/zmien-nazwe.sh` — zmiana nazwy z diagnostyką, testami i cofnięciem.
- `scripts/mapa-projektu.py` — mapa symboli repozytorium w Markdown.
- `scripts/projekt-probny.sh` — repozytorium próbne do przepisów i sprawdzenia, czy Serena działa.
- `references/agent-work.md` — czytaj przed pracą w dużym repozytorium i przy wyborze Serena
  kontra ast-grep; zawiera sprawdzone przykłady.
- `references/recipes.md` — czytaj, gdy potrzebny jest kod klienta MCP dla konkretnego narzędzia,
  TypeScript, pamięć projektu, tryb tylko do odczytu, serwer HTTP albo wzorzec `.mcp.json`.
- `references/environment-and-cli.md` — czytaj przy poleceniach CLI, kontekstach i liście narzędzi.
- `references/integration-performance-errors.md` — czytaj przy błędzie Sereny i przy łączeniu z testami.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `serena` · danaco-id-0876 · plik `SKILL.md`
