---
name: css-language-server
description: "Serwer języka (LSP po stdio) dla plików CSS z pakietu @tailwindcss/language-server 0.16.0 (silnik vscode-css-languageservice): diagnostyka nieznanych właściwości i błędów składni, podpowiedzi właściwości i wartości, opisy hover z informacją Baseline o wsparciu przeglądarek, kolory, symbole, zmiana nazw; dyrektywy Tailwinda @tailwind, @apply, @theme i @import \"tailwindcss\" nie są oznaczane jako błędy. Skrypt paczki lsp-klient.py pozwala zadać serwerowi pytanie z wiersza poleceń (diagnostyka, hover, completion). Używaj zawsze, gdy edytor albo agent potrzebuje LSP dla CSS, trzeba sprawdzić plik CSS w projekcie Tailwind bez fałszywych błędów @apply, podpowiedzieć właściwości CSS albo uruchomić css-language-server --stdio, także gdy użytkownik nie wymienia serwera. Składni SCSS i LESS nie rozumie; klasy Tailwinda podpowiada tailwindcss-language-server, lint stylów w CI robi stylelint."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0678
  program: css-language-server
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "0.16.0"
---

# css-language-server

Serwer protokołu LSP: nie ma trybu wsadowego ani `--help`, rozmawia z klientem (edytor, agent,
skrypt) przez JSON-RPC na stdin i stdout. Odpowiada dopiero na `initialize`, diagnostykę wysyła po
`textDocument/didOpen`.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/css-language-server` → `kod/node/bin/css-language-server` |
| pakiet | `@tailwindcss/language-server` 0.16.0 (`jq -r .version …/node_modules/@tailwindcss/language-server/package.json`) |
| start | wyłącznie `css-language-server --stdio`; bez transportu kończy się kodem 1 |
| możliwości | completion, hover, definition, references, rename, documentSymbol, color, codeAction, folding, selectionRange |
| klient w paczce | `scripts/lsp-klient.py` — diagnostyka, hover, completion, definition, references, rename |

## Kiedy css-language-server, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| LSP dla plików `.css` (także z dyrektywami Tailwinda) | `css-language-server --stdio` |
| podpowiedzi i diagnostyka klas Tailwinda w HTML, JSX, CSS | `tailwindcss-language-server` |
| lint stylów jako kontrola w CI | `stylelint`, `biome lint` |
| formatowanie CSS | `prettier`, `biome format` |
| SCSS i LESS | brak w katalogu serwera tych dialektów — `stylelint` z `postcss-scss` w projekcie |

## Zasady pracy

1. Klient trzyma stdin otwarte, dopóki serwer nie odpowie — zamknięcie zaraz po `initialize` kończy
   proces bez odpowiedzi. Skrypt paczki robi pełny cykl `initialize`, `initialized`, `didOpen`,
   pytanie, `shutdown`, `exit`.
2. Diagnostyka przychodzi asynchronicznie (`publishDiagnostics`) — czekaj 2–4 s po `didOpen`.
3. Literówka we właściwości (`unknownProperties`) to tylko ostrzeżenie; w kontroli traktuj ją jak błąd
   albo użyj `stylelint`.
4. Pliki `.scss` i `.less` są parsowane jak CSS: `$zmienna`, `@mixin` i zmienne LESS dają fałszywe
   błędy. Zagnieżdżanie reguł (CSS nesting) jest akceptowane.

## Przepisy

### Diagnostyka pliku CSS

```bash przepis
printf '.btn { colr: red; padding: 4px; }\n.x { color: #ggg; }\n' > a.css
python3 "$SKILL_DIR/scripts/lsp-klient.py" --czekaj 4 diagnostyka a.css -- css-language-server --stdio || echo "kod=$?"
# oczekiwane: a.css:1:8: ostrzeżenie [css:unknownProperties] Unknown property: 'colr'
# oczekiwane: a.css:2:13: błąd [css:css-propertyvalueexpected] property value expected
# oczekiwane: kod=1
```

### Dyrektywy Tailwinda bez fałszywych błędów

```bash przepis
printf '@tailwind base;\n@import "tailwindcss";\n.k { @apply px-4 py-2; }\n@theme { --color-marka: #4b3bff; }\n' > tw.css
python3 "$SKILL_DIR/scripts/lsp-klient.py" --czekaj 4 diagnostyka tw.css -- css-language-server --stdio
# oczekiwane: diagnostyk: 0
```

### Podpowiedzi i opis właściwości

```bash przepis
printf '.a { col }\n' > c.css
python3 "$SKILL_DIR/scripts/lsp-klient.py" --czekaj 2 --filtr color --limit 3 completion c.css 1 10 -- css-language-server --stdio
printf '.btn { padding: 4px; }\n' > h.css
python3 "$SKILL_DIR/scripts/lsp-klient.py" --czekaj 2 hover h.css 1 9 -- css-language-server --stdio | head -1
# oczekiwane: background-color
# oczekiwane: Shorthand property to set values for the thickness of the padding area
```

Pozycje `LINIA KOLUMNA` liczone od 1, jak w edytorze. Hover zawiera też informację Baseline o
wsparciu przeglądarek.

### Możliwości serwera i ograniczenie SCSS

```bash przepis
printf '.a {}\n' > a.css
python3 "$SKILL_DIR/scripts/lsp-klient.py" capabilities a.css -- css-language-server --stdio | jq -r 'keys[]' | grep -E '^(hoverProvider|renameProvider)$'
printf '$k: red;\n.a { color: $k; }\n' > s.scss
python3 "$SKILL_DIR/scripts/lsp-klient.py" --czekaj 3 diagnostyka s.scss -- css-language-server --stdio | grep -o 'css-ruleorselectorexpected' | head -1 || true
# oczekiwane: hoverProvider
# oczekiwane: renameProvider
# oczekiwane: css-ruleorselectorexpected
```

## Konfiguracja klienta

Edytor albo agent: polecenie `css-language-server --stdio`, języki `css` (dla `scss` i `less` serwer
odpowie, ale z fałszywymi błędami). Ustawienia reguł przekazuje się sekcją `css` w
`workspace/configuration` (np. `{"css": {"lint": {"unknownProperties": "error"}}}`) — w skrypcie
opcją `--ustawienia`.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| proces kończy się kodem 1 od razu | brak `--stdio` albo zamknięte stdin | `--stdio`, klient trzymający połączenie |
| brak diagnostyki | brak `didOpen` albo za krótkie czekanie | `--czekaj 4` w skrypcie paczki |
| `--version` i `--help` dają ślad błędu Node | serwer nie ma opcji informacyjnych | wersja z `package.json` pakietu |
| błędy na `$zmienna`, `@mixin` | SCSS i LESS parsowane jak CSS | lint SCSS w projekcie (`stylelint`) |
| literówka we właściwości przechodzi kontrolę | `unknownProperties` = ostrzeżenie | ustawienie `lint.unknownProperties: error` albo `stylelint` |

## Pliki paczki

- `scripts/lsp-klient.py [opcje] AKCJA PLIK [LINIA KOLUMNA [NOWA_NAZWA]] -- SERWER …` — uruchom, gdy
  trzeba zadać serwerowi jedno pytanie z wiersza poleceń: `capabilities`, `diagnostyka` (kod 1 przy
  błędach), `hover`, `completion` (`--filtr`, `--limit`), `definition`, `references`, `rename`;
  `--ustawienia JSON` odpowiada na `workspace/configuration`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `css-language-server` · danaco-id-0678 · plik `SKILL.md`
