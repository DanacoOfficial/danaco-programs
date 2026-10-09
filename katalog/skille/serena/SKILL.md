---
name: serena
description: "Pakiet kompetencji pracy z kodem przez symbole: Serena 1.7.0 – serwer MCP analizy semantycznej na serwerach języka (LSP: Pyright, typescript-language-server i inne) – przegląd symboli, wyszukiwanie symbolu z ciałem, odwołania w całym projekcie, zmiana nazwy we wszystkich plikach (z importami, bez trafiania w inne symbole o tej samej nazwie), edycje na poziomie symboli, bezpieczne usuwanie, diagnostyka typów, pamięć projektu; gotowe skrypty: klient z powłoki (wiele wywołań w jednej sesji, tryb wsadowy, schemat argumentów narzędzi), zmiana nazwy z kontrolą (diagnostyka, pozostałe wystąpienia tekstowe, testy, cofnięcie), mapa symboli całego repozytorium dla agenta; polecenia serena / serena-agent / serena-hooks, konteksty i tryb tylko do odczytu, serwer HTTP. Użyj przy pracy w dużym repozytorium przez symbole zamiast całych plików, przy zmianie nazw funkcji/metod/klas w całym projekcie, przy pytaniu „kto używa tej funkcji”, przy orientacji w nieznanym kodzie i przy podłączaniu Sereny do sesji agenta. Małe projekty – rg i zwykły odczyt; zmiany kształtu wywołań i reguły – ast-grep."
license: "Serena – MIT. Serwery języka uruchamiane przez Serenę mają własne licencje (Pyright – MIT, typescript-language-server – Apache 2.0/MIT)."
---

# Serena – praca z kodem przez symbole (LSP przez MCP)

## Kiedy i po co

Serena daje agentowi to, co IDE daje programiście: listę symboli pliku, „przejdź do definicji”,
„znajdź odwołania”, „zmień nazwę” – liczone przez serwer języka, więc z rozumieniem zakresów, importów
i typów. Sięgaj po nią w repozytoriach, których nie da się przeczytać w całości, i przy zmianach
nazw, gdzie tekstowe/składniowe podmiany są niebezpieczne.

Nie używaj do: kilku plików (`rg`, odczyt), zmian kształtu wywołań w setkach miejsc i reguł CI
(`ast-grep`), tekstu i konfiguracji (`rg`), języków bez serwera LSP.

## Model mentalny specjalisty

1. **Najpierw mapa, potem ciało jednego symbolu** – nie czytaj plików w całości (mapa `bramka`:
   ~4% objętości kodu).
2. **Zasięg przed zmianą** – `find_referencing_symbols` to lista miejsc do sprawdzenia i testów.
3. **Semantyka > składnia przy nazwach** – ta sama nazwa w innej klasie to inny symbol (ast-grep
   trafiłby 5 miejsc, LSP zmienił właściwe 4 + definicję).
4. **LSP nie widzi tekstu** – komentarze, napisy, dokumentacja i konstrukcje dynamiczne (`getattr`)
   zostają; przejrzyj je `rg -w`.
5. **Każda edycja kończy się diagnostyką, `git diff` i testami.**

## Uruchamianie

`serena` / `serena-agent` (nakładki – ustawiają `SERENA_HOME=/danaco-nexus/danaco-cache/konta/<konto>/serena`),
`serena-hooks`. Projekt: `serena project create --language python --index --log-level WARNING . < /dev/null`.
Wywołania ze skryptu: `scripts/serena-cli.py` (klient MCP z `references/klient_mcp.py`).
Szczegóły CLI, narzędzia, konteksty: `references/srodowisko-i-cli.md`.

## Przepisy

### A. Orientacja w nieznanym repozytorium
```bash
serena project create --language python --index --log-level WARNING . < /dev/null
python3 scripts/mapa-projektu.py . -o $TMPDIR/mapa.md
python3 scripts/serena-cli.py . find_symbol '{"name_path_pattern": "main", "include_body": true}'
```

### B. „Kto tego używa?” przed zmianą
```bash
python3 scripts/serena-cli.py . find_referencing_symbols '{"name_path": "Koszyk/wartosc", "relative_path": "sklep/koszyk.py"}'
```

### C. Zmiana nazwy w całym projekcie
```bash
bash scripts/zmien-nazwe.sh . sklep/ceny.py brutto cena_brutto "python3 -m pytest -q -p no:cacheprovider"
```
Czyste drzewo git → rename → diagnostyka → wystąpienia tekstowe (komentarze ALBO inne symbole) →
testy → cofnięcie przy porażce. `examples/01-…` (funkcja), `examples/02-…` (metoda vs ast-grep).

### D. Edycje symboliczne, diagnostyka, bezpieczne usuwanie (wiele kroków w jednej sesji)
```bash
python3 scripts/serena-cli.py . --schemat replace_symbol_body           # nazwy argumentów
python3 scripts/serena-cli.py . --wsad kroki.jsonl                       # {"narzedzie": …, "argumenty": {…}} w liniach
```
`safe_delete_symbol` odmawia usunięcia używanego symbolu i podaje wiersze odwołań. Przepisy 3–4,
10: `references/przepisy.md`.

### E. TypeScript i inne języki, pamięć projektu, tryb tylko do odczytu, serwer HTTP, podłączenie do klienta
`references/przepisy.md` (przepisy 5–9). Konfiguracji Claude kont nie zmieniaj – wzorzec `.mcp.json`
przekaż właścicielowi.

## Kryteria jakości efektu

| Kryterium | Dowód |
|---|---|
| zmiana nazwy kompletna | diagnostyka bez błędów, testy zielone, `git diff` obejmuje definicję, importy i wywołania |
| zmiana nazwy nienadmiarowa | inne symbole o tej samej nazwie nietknięte (wypisane jako wystąpienia tekstowe) |
| komentarze/dokumentacja | przejrzane wystąpienia tekstowe starej nazwy; poprawione tam, gdzie opisują symbol |
| orientacja | mapa + ciała tylko potrzebnych symboli (nie całe pliki) |
| bezpieczeństwo | czyste drzewo przed, commit po; usuwanie tylko `safe_delete_symbol` |

## Lista kontrolna

- [ ] Repozytorium git, czyste drzewo; projekt Sereny z `--language` i `< /dev/null`.
- [ ] Argumenty narzędzi z `--schemat`, nie z pamięci.
- [ ] Po edycjach: diagnostyka, `rg -w stara_nazwa`, testy, `git diff`.
- [ ] Procesy serwera zakończone (klient kończy sesję sam; serwer HTTP – zatrzymaj po PID).
- [ ] `.serena/project.yml`, `memories/` – do repozytorium (bez sekretów); `cache/` – nie.

## Łańcuchy z innymi programami katalogu

`ast-grep` (zmiany kształtu i reguły po tym, jak Serena wskaże miejsca), `debugowanie` (nawigacja do
definicji i odwołań podczas szukania przyczyny), `basedpyright`/`tsc`/`ruff`/`pytest`/`vitest`
(pełne sprawdzenie po serii zmian), `rg` (tekst), `zoekt` (wiele repozytoriów), `lefthook`.

## Nawigacja po pakiecie

| Sytuacja | Plik |
|---|---|
| wywołanie dowolnego narzędzia z powłoki, schemat argumentów, tryb wsadowy | `scripts/serena-cli.py` |
| zmiana nazwy z kontrolą | `scripts/zmien-nazwe.sh`, `examples/01-…`, `examples/02-…` |
| mapa repozytorium | `scripts/mapa-projektu.py`, `examples/03-mapa-duzego-projektu.md` |
| jak pracować przez symbole, Serena vs ast-grep | `references/praca-agenta.md` |
| 10 przepisów (projekt, odczyt, rename, diagnostyka, TS, pamięć, konteksty, HTTP, klient MCP, usuwanie) | `references/przepisy.md` |
| instalacja, CLI, narzędzia MCP | `references/srodowisko-i-cli.md` |
| integracja, wydajność, typowe błędy | `references/integracja-wydajnosc-bledy.md` |
| klient MCP w Pythonie (biblioteka) | `references/klient_mcp.py` |

Skrypty i przykłady uruchomione na tym serwerze 02.10.2026; przepisy w `references/przepisy.md` – 01.10.2026.
