# Zrzuty wyników narzędzi MCP — dane testowe i wzorce

| | |
|---|---|
| **Nazwa** | Zrzuty wyników narzędzi MCP — dane testowe i wzorce |
| **Grupa** | Danaco Programs / Agents |
| **Opis** | Dane wejściowe (`fixtures/`) i zrzuty wyników 26 narzędzi stałych serwerów<br>MCP (`results/`; bez narzędzi kategorii i narzędzi maszyn wirtualnych) dla `result_snapshot.py` i `test_byte_identity.py`.<br>Zrzut zawiera pierwszy blok tekstu wyniku, wartość `isError` i typy<br>bloków `content` każdego przypadku, a dla serwera agentów także<br>`tools/list`. Test porównuje wyniki bajt w bajt, więc dowodzi, że<br>zmiany kodu nie zmieniają tekstu wyników narzędzi. Fragmenty zmienne<br>w czasie (czasy, daty, ścieżki, losowe identyfikatory) są<br>normalizowane. |
| **Producent** | Danaco Holding Group Sp. z o.o. |
| **Twórca** | Dariusz Naharnowicz |
| **Data** | 2026-11-05 |

**Identyfikacja dokumentu**

| | |
|---|---|
| **Ścieżka** | `/danaco-nexus/danaco-programs/agents/danaco-mcp/tests/snapshots` |
| **Zależności** | `/danaco-nexus/danaco-programs/agents/danaco-mcp/tests/result_snapshot.py` (generator i porównanie zrzutów)<br>`/usr/bin/python3` (procesy serwerów uruchamiane przez generator) |
| **Dokumenty powiązane** | `/danaco-nexus/danaco-programs/agents/danaco-mcp/tests/README.md` |
| **Źródła normatywne** | `/danaco-nexus/danaco-programs/agents/danaco-mcp/tests/result_snapshot.py` (lista przypadków `CASES`) |
| **Zasada nadrzędna** | zrzut zmienia się wyłącznie na wyraźne polecenie, razem z uzasadnieniem zmiany tekstu wyniku narzędzia |
| **Zapisał** | `Danaco Agent [danaco-agent-5-0] · Danaco Code CLI by Danaco Official, 2026-11-05` |
| **Autoryzował** | `oczekuje na zatwierdzenie Danaco Official` |

## Spis treści

1. [Przeznaczenie i zakres](#1-przeznaczenie-i-zakres)
2. [Architektura](#2-architektura)
3. [Role i kontrola dostępu](#3-role-i-kontrola-dostępu)
4. [Struktura zawartości](#4-struktura-zawartości)
5. [Przepływy danych](#5-przepływy-danych)
6. [Bezpieczeństwo](#6-bezpieczeństwo)
7. [Cykl życia](#7-cykl-życia)
8. [Eksploatacja i utrzymanie](#8-eksploatacja-i-utrzymanie)
9. [Elementy zależne](#9-elementy-zależne)
10. [Diagnostyka i usuwanie awarii](#10-diagnostyka-i-usuwanie-awarii)
11. [Weryfikacja i kryteria odbioru](#11-weryfikacja-i-kryteria-odbioru)
12. [Rejestr zmian](#12-rejestr-zmian)

---

## 1. Przeznaczenie i zakres

Katalog przechowuje dane wejściowe i wzorce porównania testu tożsamości bajtowej wyników narzędzi
serwerów MCP. Dla każdego przypadku `CASES` zrzut zawiera pierwszy blok `text` odpowiedzi
(`<narzędzie>-<nr>.txt`) oraz wartość `isError` i typy bloków `content` (`<narzędzie>-<nr>.json`).
Dla serwera agentów zapisany jest ponadto `tools/list` (`tools_list.txt`), ponieważ narzędzie
`danaco_agent_start` uruchamia proces i nie jest wywoływane.

Normalizowane są wyłącznie fragmenty zmienne w czasie: czasy w milisekundach, daty ISO, katalog
tymczasowy, adres serwera próbnego, identyfikatory losowe i wartość `etag` (skrót treści zawierającej
ścieżkę katalogu tymczasowego).

---

## 2. Architektura

- **Generator:** `tests/result_snapshot.py` uruchamia każdy serwer z `servers.tsv` jak w README
  katalogu (`env -i`, `PYTHONDONTWRITEBYTECODE=1`, `/usr/bin/python3 -I`) w ustalonym środowisku
  próbnym i wykonuje przypadki po kolei
- **Porównanie:** `tests/test_byte_identity.py` wykonuje te same przypadki i porównuje wyniki ze
  zrzutami; każdy przypadek jest osobnym podtestem

---

## 3. Role i kontrola dostępu

Nie dotyczy: katalog zawiera dane testowe bez poświadczeń; plik `fixtures/sekret.env` zawiera
sztuczny token służący do sprawdzenia maskowania i odrzucania ścieżek chronionych.

---

## 4. Struktura zawartości

Wszystkie pozycje leżą w `/danaco-nexus/danaco-programs/agents/danaco-mcp/tests/snapshots`:

- `README.md` — ten opis · tworzy: danaco-official · trwały: tak
- `fixtures/` — dane wejściowe przypadków · tworzy: danaco-official · trwały: tak
- `results/` — zrzuty wyników narzędzi, po jednym katalogu na serwer z `servers.tsv` · tworzy: danaco-official · trwały: tak
- `initialize/` — surowa odpowiedź `initialize` serwerów `danaco-files-mcp` i `danaco-shell-mcp` sprzed dodania zdolności `logging` (czyta ją `test_logging_notify.py`) · tworzy: danaco-official · trwały: tak
- `initialize/files.json`, `initialize/shell.json` — zrzuty odpowiedzi `initialize` jednego serwera, jeden wiersz JSON-RPC · tworzy: danaco-official · trwały: tak
<!-- nazwy-ok:start -->
- `fixtures/plik.txt` — plik tekstowy o 120 wierszach i stałej zawartości (odczyt, wycinki, edycja) · tworzy: danaco-official · trwały: tak
- `fixtures/plik.json` — dokument JSON (wybór ścieżką `json_path`) · tworzy: danaco-official · trwały: tak
- `fixtures/notes.ipynb` — notatnik z 3 komórkami (`danaco_notebook_edit`) · tworzy: danaco-official · trwały: tak
- `fixtures/obraz.png` — obraz 1×1 px o stałej zawartości (odczyt obrazu) · tworzy: danaco-official · trwały: tak
- `fixtures/sekret.env` — plik z sztucznym tokenem `TOKEN=…` (kontrola maskowania i ścieżek chronionych) · tworzy: danaco-official · trwały: tak
- `fixtures/sample_module.py` — moduł Pythona do konspektu (`syntax=outline`) · tworzy: danaco-official · trwały: tak
- `fixtures/page.html` — strona serwowana przez lokalny serwer HTTP testu (`danaco_web_fetch`) · tworzy: danaco-official · trwały: tak
- `fixtures/drzewo/` — drzewo z 6 plikami (`danaco_glob`, `danaco_grep`) · tworzy: danaco-official · trwały: tak
- `fixtures/drzewo/a.txt`, `fixtures/drzewo/b.txt` — pliki tekstowe z wzorcem `wzorzec` · tworzy: danaco-official · trwały: tak
- `fixtures/drzewo/f.json` — plik JSON z wzorcem `wzorzec` · tworzy: danaco-official · trwały: tak
- `fixtures/drzewo/sub/` — podkatalog drzewa z plikami `c.txt` i `d.md` oraz katalogiem `deep/` · tworzy: danaco-official · trwały: tak
- `fixtures/drzewo/sub/c.txt`, `fixtures/drzewo/sub/d.md` — pliki tekstowe drzewa · tworzy: danaco-official · trwały: tak
- `fixtures/drzewo/sub/deep/e.txt` — plik tekstowy na najgłębszym poziomie drzewa · tworzy: danaco-official · trwały: tak
- `results/danaco-*-mcp/` — zrzuty jednego serwera: `<narzędzie>-<nr>.txt`, `<narzędzie>-<nr>.json` i `tools_list.txt` (serwer agentów) · tworzy: danaco-official · trwały: tak
- `results/danaco-*-mcp/*` — pliki zrzutów przypadków · tworzy: danaco-official · trwały: tak
<!-- nazwy-ok:end -->

---

## 5. Przepływy danych

```
fixtures/ ──► kopia w katalogu tymczasowym
          ──► serwery MCP (tools/call)
          ──► normalizacja
          ──► results/ albo porównanie
```

- **Wejście:** dane z `fixtures/`, kopiowane do katalogu tymczasowego (zapisy narzędzi plikowych
  nie zmieniają danych w repozytorium)
- **Wyjście:** pliki `.txt` i `.json` w `results/<serwer>/` albo różnice wypisane przez
  `result_snapshot.py`

---

## 6. Bezpieczeństwo

Katalog nie zawiera poświadczeń; token w `fixtures/sekret.env` jest sztuczny. Generator zapisuje
wyłącznie w katalogu tymczasowym oraz, przy `--write`, w katalogu wskazanym opcją `--results-dir`.

---

## 7. Cykl życia

Zrzuty powstają raz, przed zmianą kodu narzędzi (`python3 tests/result_snapshot.py --write`), i są
trwałe. Zmiana zrzutu wymaga jawnego polecenia, bo oznacza zmianę tekstu wyniku narzędzia.

---

## 8. Eksploatacja i utrzymanie

Porównanie (kod 1 przy różnicach) i zapis zrzutów:

```bash
R=/danaco-nexus/danaco-programs/agents/danaco-mcp
cd "$R"
python3 tests/result_snapshot.py
python3 tests/result_snapshot.py --write
```

Przypadek `danaco_programs_run` jest wykonywany tylko na hoście `danaco-nexus`; na innym hoście jest
pomijany.

---

## 9. Elementy zależne

- **Test:** `tests/test_byte_identity.py` — pomija się, gdy katalog `results/` nie istnieje
- **Generator:** `tests/result_snapshot.py`

---

## 10. Diagnostyka i usuwanie awarii

- **Różnica w zrzucie** — diagnoza: diff wypisany przez test albo generator pokazuje zmieniony
  wiersz; naprawa: przywrócenie poprzedniego tekstu wyniku w kodzie (zrzutu nie poprawia się, jeśli
  zmiana tekstu nie była zamierzona)
- **Niestabilny zrzut** — diagnoza: dwa kolejne uruchomienia bez `--write` dają różnice; naprawa:
  rozszerzenie normalizacji o nowy fragment zmienny w czasie

---

## 11. Weryfikacja i kryteria odbioru

- **Zrzuty:** `python3 tests/result_snapshot.py` dwukrotnie · wynik oczekiwany: `Różnic: 0`
- **Test:** `pytest -q -p no:cacheprovider tests/test_byte_identity.py` · wynik oczekiwany: kod wyjścia
  `0`

---

## 12. Rejestr zmian

Nie dotyczy: historię zmian prowadzi repozytorium git. Katalog został przeniesiony z repozytorium
danaco-config (ostatni stan tam: `49d47f23`); historia została zachowana przez `git subtree`.

---

## Cel

Katalog zawiera zrzuty wyników narzędzi serwerów MCP i dane próbne, względem których test tożsamości
bajtowej porównuje bieżące wyniki.

## Kto korzysta

Test `tests/test_byte_identity.py`, test `tests/test_logging_notify.py` i program
`tests/result_snapshot.py`.

## Wykaz

Pełny wykaz stoi w rozdziale „Struktura zawartości”:

- `fixtures/` — dane wejściowe przypadków · tworzy: danaco-official · trwały: tak
- `results/` — zrzuty wyników, po jednym katalogu na serwer · tworzy: danaco-official · trwały: tak
- `initialize/` — zrzuty odpowiedzi `initialize` · tworzy: danaco-official · trwały: tak
- `README.md` — ten opis · tworzy: danaco-official · trwały: tak

## Sprzątanie

Zrzuty zmienia się wyłącznie na wyraźne polecenie, razem z uzasadnieniem zmiany tekstu wyniku. Pliki
robocze porównania powstają w `$TMPDIR`. Nowy plik dopisuje się do wykazu w rozdziale „Struktura zawartości”.

---

*Koniec dokumentu. Zrzuty wyników narzędzi MCP — dane testowe i wzorce, 2026-11-05.*

---
*Autoryzował: oczekuje na zatwierdzenie Danaco Official.*
*© 2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone — Dariusz Naharnowicz.*
*Warunki korzystania: `/danaco-nexus/danaco-services/LICENSE.md`. Kontakt: support@danaco-group.pl*
