---
skill: excalidraw-canvas
danaco-id: danaco-id-0550
program: excalidraw-canvas
plik: references/polecenia-kanwy.md
temat: "Polecenia kanwy Excalidraw, kody wyjścia i praca na wspólnym serwerze"
---

# Polecenia kanwy Excalidraw, kody wyjścia i praca na wspólnym serwerze

## Kiedy czytać ten plik

Czytaj go, gdy budujesz scenę krok po kroku (dodawanie, aktualizacja, usuwanie, wyrównywanie, migawki, import i eksport), diagnozujesz kod wyjścia, ustawiasz port na wspólnym serwerze albo musisz wiedzieć,
czego kanwa nie zrobi bez przeglądarki. Program to `mcp-excalidraw-server` 2.0.0 w trybie wiersza poleceń pod krótką nazwą `excalidraw-canvas`; bez argumentów uruchamia serwer MCP, dlatego zawsze podawaj polecenie.

## Spis treści

- Polecenia
- Kody wyjścia
- Port i serwer w tle
- Czego nie zrobi bez przeglądarki
- Dalsza obróbka

## Polecenia

| Polecenie | Działanie |
|---|---|
| `start`, `stop` | uruchamia i zatrzymuje serwer kanwy w tle (wypisuje PID) |
| `status` | stan serwera: adres, PID, liczba elementów, liczba kart przeglądarki |
| `add PLIK.json` | tworzy elementy z tablicy JSON; wynik: lista elementów z nadanymi polami |
| `apply PLIK.json\|-` | jedna poprawka `{"create":[…], "update":[…], "delete":[…]}`; `update` przyjmuje pola wprost albo `{id, set:{…}}` |
| `update ID --set '{…}'` | zmienia jeden element (JSON po `--set`, inaczej program traktuje argument jako plik) |
| `delete ID …` | usuwa elementy po id |
| `get ID`, `query` | odczyt elementu; `query [--type rectangle] [--bbox x0,y0,x1,y1] [--filter locked=true] [--filter-json '{…}']` |
| `describe` | tekstowy opis sceny: liczba i typy elementów, ramka, lista z etykietami i kolorami |
| `arrange align\|distribute\|group\|ungroup\|lock\|unlock\|duplicate --ids a,b [--to left\|top\|horizontal\|…]` | wyrównanie, rozmieszczenie, grupowanie, blokada, powielenie |
| `snapshot save\|list\|restore NAZWA` | migawki nazwane (zapis, wykaz z liczbą elementów, przywrócenie) |
| `export --out PLIK.excalidraw` | zapis sceny (bez `--out` JSON na stdout); także Obsidian `.excalidraw.md` |
| `import PLIK` | wczytanie `.excalidraw` lub `.excalidraw.md`, domyślnie scalanie |
| `clear --yes` | czyści kanwę; bez `--yes` odmawia |
| `share` | wysyła scenę na publiczny excalidraw.com: nie dla materiałów klienta |
| `mermaid`, `screenshot` | wymagają otwartej karty przeglądarki (kod 4) |

## Kody wyjścia

`0` sukces, `1` błąd (zły JSON, nieznany element), `2` złe użycie, `3` kanwa nieosiągalna, `4` potrzebna karta przeglądarki (`screenshot`, `mermaid`). Polecenia kanwy same startują serwer w tle;
`EXCALIDRAW_NO_AUTOSTART=1` to wyłącza, wtedy `status` bez serwera kończy się kodem 3. Wyniki są JSON-em na stdout (`describe` to zwykły tekst), diagnostyka idzie na stderr.

## Port i serwer w tle

Domyślny adres to `127.0.0.1:3000` i bywa zajęty przez inne konto. Ustaw zmienne `PORT`, `HOST=127.0.0.1` i `EXPRESS_SERVER_URL=http://127.0.0.1:PORT` na wolny port powyżej 20000 (albo opcję `--url`).
Serwer przeżywa zamknięcie sesji, więc kończ pracę `excalidraw-canvas stop` i sprawdź, że port zniknął; `scripts/kanwa-do-pliku.sh` zawsze to robi (pułapka `trap … EXIT`). Uruchomienie samego `start` bez ustawionych
zmiennych zostawia proces na porcie 3000.

## Czego nie zrobi bez przeglądarki

Zrzut sceny (`screenshot`), konwersja Mermaid (`mermaid`) i eksport do obrazu przez kanwę wymagają frontendu w przeglądarce. Na serwerze zapisz scenę `.excalidraw` i wyrenderuj ją programem `excalidraw-eksport`
(polskie znaki poprawne, styl odręczny); diagramy z Mermaid renderuje `mmdc`.

## Dalsza obróbka

Plik `.excalidraw` to JSON (`type`, `version`, `source`, `elements`, `appState`): wersjonuj go w repozytorium dokumentacji. Etykieta w kształcie tworzy osobny element tekstowy, więc scena z trzema elementami
ma po eksporcie pięć (dwa prostokąty, strzałka i dwa teksty).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `excalidraw-canvas` · danaco-id-0550 · plik `references/polecenia-kanwy.md`