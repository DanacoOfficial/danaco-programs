---
name: typescript-language-server
description: "Serwer języka (LSP) dla TypeScript i JavaScript (typescript-language-server 6.0.1 nad tsserver z TypeScript 6.0.3): definicje, odwołania w całym projekcie, typ pod kursorem, diagnostyka błędów typów i zmiana nazwy jako edycje do zastosowania, przez JSON-RPC na stdio. Na serwerze globalny TypeScript 7 nie ma tsserver.js, więc initialize wymaga tsserver.path albo typescript ≤6 w projekcie. Używaj zawsze, gdy agent albo edytor ma nawigować po kodzie TS (kto wywołuje funkcję, gdzie jest typ, bezpieczna zmiana nazwy), przy błędzie „Could not find a valid TypeScript installation” i przy konfiguracji LSP dla narzędzi agentowych."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-0903
  program: typescript-language-server
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "6.0.1"
---

# typescript-language-server

Implementacja Language Server Protocol dla TS/JS, opakowująca `tsserver`. Rozmawia wyłącznie przez
stdio: wiadomości JSON-RPC poprzedzone nagłówkiem `Content-Length`. Rzadko wołany przez człowieka —
to silnik pod edytorami i narzędziami agentowymi, które nawigują po kodzie bez czytania wszystkich plików.

## 1. Kiedy typescript-language-server, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| definicja, odwołania, typ, zmiana nazwy w projekcie TS (agent, edytor) | `typescript-language-server --stdio` |
| jednorazowe zapytanie skryptem bez LSP | `tsserver` (protokół JSON w wierszach) |
| sprawdzenie typów całego projektu z kodem wyjścia | `tsc --noEmit` |
| styl i błędy logiczne | `eslint`, `oxlint`, `biome` |
| indeks definicji i odwołań bez sesji | `scip-typescript` + `scip`, `zoekt` |
| graf importów modułów | `madge`, `depcruise` |

## 2. Instalacja na serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/typescript-language-server` → `kod/node/lib/node_modules/typescript-language-server/lib/cli.mjs` |
| wersja | `6.0.1` |
| globalny TypeScript | `tsc` 7.0.2 — **bez `tsserver.js`** |
| tsserver dla LSP | `/danaco-nexus/danaco-programs/code/narzedzia/ts-lsp/node_modules/typescript/lib/tsserver.js` (TypeScript 6.0.3; plik 272 B przekierowuje do implementacji — to normalne) |

Bez wskazania tsservera `initialize` kończy się błędem `-32603: Could not find a valid TypeScript
installation`. Dwie drogi: `typescript` ≤6 w `node_modules` projektu (serwer znajdzie go sam) albo
`initializationOptions.tsserver.path` wskazujące `ts-lsp`.

## 3. Zasady pracy

1. Cykl sesji jest obowiązkowy: `initialize` (z `tsserver.path`) → odpowiedź z `capabilities` →
   `initialized` → `textDocument/didOpen` z treścią pliku → dopiero `definition`, `references`,
   `hover`, `rename`. Bez `didOpen` odpowiedzi są puste.
2. `Content-Length` liczy **bajty UTF-8**, nie znaki — polskie litery w kodzie psują ramkowanie, jeśli
   klient liczy znaki.
3. Pozycje w protokole są od 0; `scripts/lsp-klient.py` przyjmuje wiersz i kolumnę od 1 (jak edytor).
4. `rename` zwraca edycje (`WorkspaceEdit`), niczego nie zapisuje — klient stosuje je od końca pliku.
5. `rootUri` (w kliencie: katalog projektu z `tsconfig.json`) decyduje o konfiguracji i rozwiązywaniu
   importów.
6. Jedna długo żyjąca sesja zamiast restartu na każde zapytanie: start buduje model projektu.
7. Po refaktoryzacji przez `rename` uruchom `tsc --noEmit` i testy.

## 4. Przepisy

`scripts/lsp-klient.py` uruchamia serwer, otwiera plik i zadaje jedno pytanie (`capabilities`,
`diagnostyka`, `hover`, `definition`, `references`, `rename`, `completion`); kody wyjścia: 0 odpowiedź,
1 diagnostyka z błędami, 2 błąd protokołu. `scripts/projekt-ts.sh` tworzy projekt próbny.

### Przepis 1: start bez tsservera i z `tsserver.path`

```bash przepis
"$SKILL_DIR/scripts/projekt-ts.sh" p && cd p
python3 "$SKILL_DIR/scripts/lsp-klient.py" hover src/main.ts 2 7 -- typescript-language-server --stdio 2>&1 | grep -o 'Could not find a valid TypeScript installation' || true
INIT='{"tsserver":{"path":"/danaco-nexus/danaco-programs/code/narzedzia/ts-lsp/node_modules/typescript/lib/tsserver.js"}}'
python3 "$SKILL_DIR/scripts/lsp-klient.py" --init "$INIT" hover src/main.ts 2 7 -- typescript-language-server --stdio
# oczekiwane: Could not find a valid TypeScript installation
# oczekiwane: const a: number
```

### Przepis 2: definicja i wszystkie odwołania

```bash przepis
"$SKILL_DIR/scripts/projekt-ts.sh" p && cd p
INIT='{"tsserver":{"path":"/danaco-nexus/danaco-programs/code/narzedzia/ts-lsp/node_modules/typescript/lib/tsserver.js"}}'
K="$SKILL_DIR/scripts/lsp-klient.py"
python3 "$K" --init "$INIT" definition src/main.ts 2 12 -- typescript-language-server --stdio
python3 "$K" --init "$INIT" references src/vat.ts 1 17 -- typescript-language-server --stdio
# oczekiwane: src/vat.ts:1:17
# oczekiwane: src/main.ts:1:10
# oczekiwane: src/main.ts:3:19
```

Odwołania obejmują import i oba wywołania — to zasięg zmiany sygnatury `brutto`.

### Przepis 3: zmiana nazwy jako edycje do zastosowania

```bash przepis
"$SKILL_DIR/scripts/projekt-ts.sh" p && cd p
INIT='{"tsserver":{"path":"/danaco-nexus/danaco-programs/code/narzedzia/ts-lsp/node_modules/typescript/lib/tsserver.js"}}'
python3 "$SKILL_DIR/scripts/lsp-klient.py" --init "$INIT" rename src/vat.ts 1 17 obliczBrutto -- typescript-language-server --stdio
grep -c obliczBrutto src/main.ts || echo "pliki bez zmian"
# oczekiwane: src/main.ts: 3 edycji -> obliczBrutto
# oczekiwane: src/vat.ts: 1 edycji -> obliczBrutto
# oczekiwane: pliki bez zmian
```

### Przepis 4: diagnostyka błędów typów

```bash przepis
"$SKILL_DIR/scripts/projekt-ts.sh" p && cd p
INIT='{"tsserver":{"path":"/danaco-nexus/danaco-programs/code/narzedzia/ts-lsp/node_modules/typescript/lib/tsserver.js"}}'
python3 "$SKILL_DIR/scripts/lsp-klient.py" --init "$INIT" diagnostyka src/main.ts -- typescript-language-server --stdio || echo "kod=$?"
# oczekiwane: main.ts:3:7: błąd [typescript:2322] Type 'number' is not assignable to type 'string'.
# oczekiwane: kod=1
```

Diagnostyka przychodzi jako notyfikacja `textDocument/publishDiagnostics` po `didOpen` — klient
jej nie zamawia, tylko czeka (`--czekaj S`).

## 5. Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `-32603 Could not find a valid TypeScript installation` | globalny TS 7 bez `tsserver.js` | `initializationOptions.tsserver.path` do `ts-lsp` albo `typescript@6` w projekcie |
| serwer „wisi” | zły `Content-Length` (znaki zamiast bajtów) albo brak `\r\n\r\n` | licz bajty UTF-8 |
| puste `definition` i `hover` | brak `didOpen` albo inny `uri` niż w `didOpen` | `didOpen` z tym samym `file://` |
| pozycja przesunięta o jeden | protokół liczy od 0 | przelicz albo użyj klienta paczki |
| diagnostyka inna niż `tsc` | TS 6.0.3 w LSP, TS 7.0.2 w `tsc` | sprawdź też lokalnym `typescript` projektu |
| powolny start, próby pobierania `@types` | automatyczne pobieranie typów | ogranicz `rootUri`, w `tsserver` `--disableAutomaticTypingAcquisition` |

## 6. Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/lsp-klient.py` | jedno zapytanie LSP do dowolnego serwera języka (przepisy 1–4, także w skryptach agenta) |
| `scripts/projekt-ts.sh` | projekt próbny TypeScript z funkcją `brutto` i błędem typu (`"$SKILL_DIR/scripts/projekt-ts.sh" KATALOG`) |
| `references/protokol-lsp-metody.md` | kształt żądań LSP (`definition`, `references`, `rename`, `completion`, `documentSymbol`, `workspace/symbol`), `initializationOptions`, ramkowanie w UTF-8 |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `typescript-language-server` · danaco-id-0903 · plik `SKILL.md`
