---
skill: krita-mcp-krita
danaco-id: danaco-id-0577
program: krita-mcp-krita
plik: references/most-http-i-porzadek.md
temat: "Most HTTP Krity: protokół, konfiguracja, zatrzymanie i diagnoza"
---

# Most HTTP Krity: protokół, konfiguracja, zatrzymanie i diagnoza

## Kiedy czytać ten plik

Czytaj go, gdy most Krity nie wstaje albo odpowiada cudzą odpowiedzią, gdy trzeba wysłać polecenie do mostu bez serwera MCP, gdy pliki wynikowe lądują w nieoczekiwanym katalogu, gdy po pracy zostają procesy `Xvfb` i `krita`
albo gdy uruchamiasz most na koncie z zamkniętym katalogiem domowym.

## Spis treści

- Co robi nakładka
- Protokół mostu
- Katalog wyników
- Zatrzymanie
- Diagnoza

## Co robi nakładka

`krita-mcp-krita` uruchamia Kritę 6.0.4 bez ekranu (`xvfb-run -a -s "-noreset -screen 0 1920x1080x24"`) z wtyczką Krita MCP Bridge. Przy pierwszym starcie kopiuje wtyczkę do `~/.local/share/krita/pykrita/kritamcp`
(odświeża kopię, gdy źródło jest nowsze) i włącza ją wpisem `enable_kritamcp=true` w sekcji `[python]` pliku `~/.config/kritarc`, więc działa tylko na koncie z zapisywalnym `.local` i `.config`. Skrypt ustawia
`PYTHONHOME` i `PYTHONPATH` na Pythona z paczki Krity (bez nich skrypty Krity nie widzą PyQt6). `-noreset` jest konieczne: bez niego Xvfb restartuje się między połączeniami i Krita pada (xcb).

## Protokół mostu

Wtyczka nasłuchuje na `127.0.0.1:5678`, port jest wpisany na stałe (`SERVER_PORT = 5678`). Polecenie to POST z ciałem JSON `{"action": "NAZWA", "params": {…}}`, odpowiedź to JSON ze `status`. Akcje odpowiadają narzędziom
`krita-mcp`: `list_brushes`, `new_canvas`, `set_color`, `set_brush`, `stroke`, `fill`, `draw_shape`, `get_canvas`, `save`, `undo`, `redo`, `clear`, `open_file`. Przykład odpowiedzi:
`{"status": "ok", "brushes": ["b) Basic-1", "b) Basic-2 Opacity"], "count": 2}`. `scripts/zapytanie-mostu.py AKCJA 'JSON'` wysyła jedno polecenie bez serwera MCP.
Most staje się gotowy po 4–8 s, więc w skrypcie czekaj na odpowiedź HTTP w pętli (`most-krita.sh start` to robi), nie stałym `sleep 40`.

## Katalog wyników

Pliki z `get_canvas` trafiają do `$KRITA_MCP_OUTPUT`, a gdy zmienna jest pusta, do `$XDG_DATA_HOME/krita-mcp-output` (u kont Danaco `/danaco-nexus/danaco-cache/accounts/<konto>/local/share/krita-mcp-output`). Starsza wersja pisała do
`~/krita-mcp-output`, co przy zamkniętym `~` kończyło się błędem zapisu i mostem, który w ogóle nie startował. `most-krita.sh start KATALOG` ustawia `KRITA_MCP_OUTPUT` na wskazany katalog projektu.
Zapis `save` przyjmuje pełną ścieżkę.

## Zatrzymanie

Zatrzymanie samego procesu `krita` zostawia `Xvfb`. Skrypt uruchamia nakładkę przez `setsid`, zapamiętuje numer grupy procesów osobno dla katalogu roboczego i kończy całą grupę (`kill -- -PGID`), czeka, aż grupa zniknie, a potem sprawdza port 5678. Stop kończy tylko most uruchomiony z tego samego katalogu; most innej sesji zostaje.
Dwie sesje naraz nie walczą o port: start czeka na wolny port (`KRITA_MOST_CZEKAJ`, domyślnie 150 s; `0` oznacza natychmiastową odmowę), a wspólna blokada `flock` szereguje starty.
Nie używaj `pkill -f` ze wzorcem zawierającym polecenie, bo potrafi zabić własną powłokę.

## Diagnoza

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `curl` dostaje cudzą odpowiedź | port 5678 zajęty przez inny proces | `most-krita.sh stan`; zatrzymaj cudzy proces tylko, jeśli to Twój most |
| most nie otwiera portu po 90 s | wtyczka nie została włączona albo `~` zamknięty | sprawdź `kritarc` (`enable_kritamcp=true`), `$stan/krita.log` |
| `Cannot connect to Krita` w narzędziach MCP | most nie działa (flaga `isError` jest wtedy `false`) | uruchom most, sprawdź `stan` |
| pliki wyników w nieoczekiwanym miejscu | brak `KRITA_MCP_OUTPUT` | `most-krita.sh start KATALOG` |
| po pracy zostają `Xvfb` i `krita` | zatrzymany tylko jeden proces | `most-krita.sh stop` (cała grupa) |
| na koncie `danaco-nexus` wtyczka ląduje w katalogu danych aplikacji | `HOME` tam wskazuje dane | ustaw `XDG_DATA_HOME` i `XDG_CONFIG_HOME` przed startem |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `krita-mcp-krita` · danaco-id-0577 · plik `references/most-http-i-porzadek.md`
