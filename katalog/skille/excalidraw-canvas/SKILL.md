---
name: excalidraw-canvas
description: "excalidraw-canvas (mcp-excalidraw-server 2.0.0) steruje z wiersza poleceń kanwą Excalidraw: uruchamia serwer kanwy w tle, dodaje elementy z JSON (prostokąty, elipsy, romby, strzałki przyklejone do kształtów, linie, teksty z polskimi znakami), aktualizuje, usuwa, wyrównuje i grupuje je, zapisuje migawki, opisuje scenę tekstem oraz importuje i eksportuje pliki .excalidraw. Paczka daje skrypt kanwa-do-pliku.sh, który buduje scenę na własnym porcie i zawsze zatrzymuje serwer, oraz wzory elementów JSON. Używaj do szkicu schematu w stylu odręcznym ze skryptu, makiety low-fi do omówienia z klientem i pliku .excalidraw z elementów opisanych w JSON. Diagram z tekstu robi d2 lub mmdc, obraz z pliku excalidraw-eksport."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (Node); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0550
  program: excalidraw-canvas
  dziedzina: grafika
  plik: SKILL.md
  wersja-programu: "mcp-excalidraw-server 2.0.0"
---

# excalidraw-canvas

Kanwa Excalidraw działa jako lokalny serwer, a to polecenie steruje nią z wiersza poleceń i zwraca JSON. Nadaje się do szkiców w stylu odręcznym: schemat procesu, makieta low-fi, diagram do omówienia z klientem. Obrazu kanwa
na serwerze nie wyrenderuje bez przeglądarki, więc scenę zapisuj jako `.excalidraw` i renderuj `excalidraw-eksport`.

## Kiedy excalidraw-canvas, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| schemat lub makieta w stylu odręcznym ze skryptu, plik `.excalidraw` | `excalidraw-canvas` |
| gotowy plik `.excalidraw` do SVG lub PNG | `excalidraw-eksport` |
| diagram do publikacji z tekstu | `d2`, `mmdc`, `dot` |
| ten sam serwer jako narzędzie agenta przez MCP | `excalidraw-mcp` |
| wieloetapowa edycja wektorów | `inkscape-mcp`, `inkscape` |

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `excalidraw-canvas POLECENIE` → `/danaco-nexus/danaco-programs/bin/excalidraw-canvas` (`mcp-excalidraw-server` 2.0.0, Node); bez polecenia startuje serwer MCP |
| serwer kanwy | `127.0.0.1:3000` domyślnie; ustaw `PORT`, `HOST=127.0.0.1`, `EXPRESS_SERVER_URL` na wolny port powyżej 20000 |
| start | około 0,3 s; polecenia kanwy same startują serwer w tle (wyłącza to `EXCALIDRAW_NO_AUTOSTART=1`) |
| kody wyjścia | 0 ok, 1 błąd, 2 złe użycie, 3 kanwa nieosiągalna, 4 potrzebna karta przeglądarki |
| bez przeglądarki | działa `add`, `update`, `apply`, `describe`, `arrange`, `snapshot`, `export`, `import`; nie działa `screenshot` i `mermaid` |

## Przepisy

### Scena z elementów JSON do pliku .excalidraw

```bash przepis
$SKILL_DIR/scripts/kanwa-do-pliku.sh $SKILL_DIR/assets/schemat-zamowienia.json scena.excalidraw
python3 -c "import json; d = json.load(open('scena.excalidraw')); print(d['type'], len(d['elements']))"
# oczekiwane: Types: rectangle(2), arrow(1)
# oczekiwane: OK scena.excalidraw (5 elementów
# oczekiwane: excalidraw 5
```

Dwa prostokąty z etykietami „Zamówienie” i „Wysyłka” oraz strzałka przyklejona do obu (`startElementId`, `endElementId`); eksport ma pięć elementów, bo etykiety są osobnymi tekstami. Skrypt startuje własny serwer na wolnym
porcie i zawsze go zatrzymuje.

### Kształty, tekst i opis sceny

```bash przepis
$SKILL_DIR/scripts/kanwa-do-pliku.sh $SKILL_DIR/assets/ksztalty-i-tekst.json ksztalty.excalidraw 24813
# oczekiwane: Types: text(1), diamond(1), ellipse(1), line(1)
# oczekiwane: OK ksztalty.excalidraw (
```

Romb z etykietą „Płatność?”, elipsa „Start”, linia i nagłówek tekstowy; polskie znaki są poprawne. Typy i pola: `references/elementy-json.md`.

### Praca krok po kroku: poprawka, migawka, wyrównanie

```bash przepis
export PORT=24814 HOST=127.0.0.1 EXPRESS_SERVER_URL=http://127.0.0.1:24814
excalidraw-canvas start > /dev/null
python3 $SKILL_DIR/scripts/elementy-z-wzoru.py $SKILL_DIR/assets/schemat-zamowienia.json > elementy.json
excalidraw-canvas add elementy.json > /dev/null
excalidraw-canvas snapshot save v1 | grep -o '"name": "v1"'
excalidraw-canvas apply $SKILL_DIR/assets/poprawka.json | grep -E '"(created|deleted)"'
excalidraw-canvas snapshot restore v1 | grep -o '"restored": 3'
excalidraw-canvas arrange align --ids a,b --to top | grep -o '"aligned": true'
excalidraw-canvas stop | grep -o "stopped"
# oczekiwane: "name": "v1"
# oczekiwane: "created": 1
# oczekiwane: "deleted": 1
# oczekiwane: "restored": 3
# oczekiwane: "aligned": true
# oczekiwane: stopped
```

`apply` wykonuje poprawkę `{create, update, delete}` jednym wywołaniem; migawka pozwala wrócić do stanu sprzed zmian. `update` przyjmuje JSON tylko po `--set`: `update a --set '{"backgroundColor":"#ffc9c9"}'`.

### Kody wyjścia bez serwera i bez przeglądarki

```bash przepis
export PORT=24815 HOST=127.0.0.1 EXPRESS_SERVER_URL=http://127.0.0.1:24815
EXCALIDRAW_NO_AUTOSTART=1 excalidraw-canvas status > /dev/null 2>&1 || echo "bez serwera: kod $?"
excalidraw-canvas start > /dev/null
excalidraw-canvas screenshot --format svg > /dev/null 2>&1 || echo "bez karty przeglądarki: kod $?"
excalidraw-canvas clear 2>&1 | grep -o "pass --yes to confirm" || true
excalidraw-canvas stop > /dev/null
# oczekiwane: bez serwera: kod 3
# oczekiwane: bez karty przeglądarki: kod 4
# oczekiwane: pass --yes to confirm
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| proces `node` zostaje na porcie 3000 | polecenie kanwy samo startuje serwer, port domyślny | ustaw `PORT`, `HOST`, `EXPRESS_SERVER_URL`; zawsze `stop` (skrypt paczki robi to w `trap`) |
| `ENOENT: open '{"backgroundColor":…}'` | `update` bez `--set` traktuje argument jako plik | `update ID --set '{…}'` |
| kod 4 przy `screenshot` i `mermaid` | wymagają otwartej karty przeglądarki | zapisz `.excalidraw` i wyrenderuj `excalidraw-eksport`; Mermaid przez `mmdc` |
| `clear` odmawia | bez potwierdzenia | `clear --yes` |
| `share` wysyła scenę na publiczny excalidraw.com | zachowanie polecenia | nie używaj dla materiałów klienta |
| liczba elementów po eksporcie większa niż po `add` | etykiety to osobne teksty | oczekiwane (3 elementy dają 5) |

Polecenia, kody wyjścia i granice: `references/polecenia-kanwy.md`.

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/kanwa-do-pliku.sh` | scena z JSON do pliku `.excalidraw` na własnym porcie z zatrzymaniem serwera |
| `scripts/elementy-z-wzoru.py` | wyciąga tablicę elementów z wzoru (obiekt z kluczem `elementy`), bo `add` przyjmuje tylko tablicę |
| `assets/schemat-zamowienia.json` | wzór: dwa prostokąty z etykietami i strzałka przyklejona do obu |
| `assets/ksztalty-i-tekst.json` | wzór: romb, elipsa, linia i napis |
| `assets/poprawka.json` | wzór poprawki dla `apply` (create i delete) |
| `references/polecenia-kanwy.md` | wszystkie polecenia, kody wyjścia, port i serwer w tle, ograniczenia bez przeglądarki |
| `references/elementy-json.md` | typy elementów, pola, etykiety, strzałki, kolory, typowe błędy |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `excalidraw-canvas` · danaco-id-0550 · plik `SKILL.md`
