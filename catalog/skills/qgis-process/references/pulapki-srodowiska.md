---
skill: qgis-process
danaco-id: danaco-id-0203
program: qgis_process
plik: references/pulapki-srodowiska.md
temat: "Środowisko qgis_process na serwerze: Qt bez ekranu, brak dostawców GDAL i GRASS, szum SIP, limity wyjścia"
---

# Pułapki środowiska qgis_process

## Kiedy czytać ten plik

Czytaj go, gdy `qgis_process` kończy się sygnałem i komunikatem o platformie Qt, gdy algorytm `gdal:` lub
`grass:` jest zgłaszany jako nieznany, gdy wyjście zalewa ostrzeżenie o module SIP, albo gdy wynik uruchomienia
w piaskownicy agenta jest urwany. Opis algorytmów i potoku analizy jest w `references/analiza-wektorowa.md`, a
podstawowe przepisy w `SKILL.md`.

## Pułapka 1: brak platformy Qt bez ekranu

`qgis_process` linkuje Qt. Uruchomiony bez ekranu i bez zmiennej platformy nie zwraca czytelnego błędu, tylko
się wywala. Pomiar (`env -u DISPLAY qgis_process list`): proces kończy się sygnałem SIGABRT, kod wyjścia 134,
komunikat powłoki „Przerwane (zrzut pamięci)”, a na stderr:

```
qt.qpa.plugin: Could not load the Qt platform plugin "xcb" in "" even though it was found.
This application failed to start because no Qt platform plugin could be initialized.
Available platform plugins are: eglfs, linuxfb, minimal, minimalegl, offscreen, vnc, wayland-egl, wayland, ...
```

Naprawa: ustaw `QT_QPA_PLATFORM=offscreen` przed każdym wywołaniem. Wtedy program startuje bez `DISPLAY` i bez
`xvfb-run` (kod wyjścia 0). Traktuj to jako obowiązkowy prefiks, nie jako naprawę „na wypadek błędu”. Skrypt
`scripts/qgis.sh` ustawia tę zmienną za Ciebie.

## Pułapka 2: brak dostawców GDAL i GRASS

Domyślnie `qgis_process` nie ma algorytmów `gdal:` ani `grass:`, choć pakiety są zainstalowane. Każde
wywołanie wypisuje ostrzeżenia w stylu HTML o niepowodzeniu ładowania modułu SIP:

```
Couldn't load SIP module. ... ModuleNotFoundError: No module named 'qgis'
```

Prawdopodobna przyczyna wynika z porównania ścieżek (nie jest potwierdzona w kodzie QGIS): osadzony interpreter
QGIS to Python 3.14.4, a pakiet `python3-qgis` instaluje swoje wiązania w
`/usr/lib/python3/dist-packages/qgis/`, czyli w katalogu, którego osadzony interpreter domyślnie nie ma w
`sys.path`. Systemowy `python3` to inna wersja (3.13.15). Skutek: `qgis_process list` pokazuje tylko dostawcę
natywnego (248 algorytmów) i `3d:tessellate`.

Dwie potwierdzone naprawy:

| Potrzeba | Naprawa | Skutek |
|---|---|---|
| tylko algorytmy `native:` i `3d:`, czysty log | globalna opcja `--no-python` | szybszy start, znika szum SIP; log zaczyna się od `Available algorithms` |
| także algorytmy `gdal:` i `grass:` | `PYTHONPATH=/usr/lib/python3/dist-packages` | lista zawiera 57 algorytmów `gdal:` (np. `gdal:buffervectors`, `gdal:aspect`); pojawiają się niegroźne `DeprecationWarning: codecs.open() is deprecated` |

Bez naprawy polecenie `qgis_process run gdal:buffervectors ...` kończy się kodem 1 i komunikatem `Algorithm
gdal:buffervectors not found!`. To oznacza, że algorytm nie istnieje w tej sesji, a nie że parametry są błędne.

W tej wersji `gdal:buffervectors` nie woła zewnętrznego programu `gdal_*`, tylko buduje polecenie `ogr2ogr`
z dialektem SQLite i `ST_Buffer`. Warto o tym pamiętać, gdy taki algorytm zawiedzie z niejasnym błędem.

## Pułapka 3: kolejność flag

Flagi globalne (`--no-python`, `--json`, `--verbose`) idą przed podkomendą (`run`, `list`, `help`), a parametry
algorytmu po `--` w postaci `KLUCZ=WARTOŚĆ`:

```
qgis_process [--no-python] [--json] [--verbose] run ALGORYTM_ID -- PARAM=WARTOŚĆ [PARAM2=...]
```

## Pułapka 4: limit i długość wyjścia

W piaskownicy agenta ze standardowego wyjścia wraca tylko ostatnie 6000 znaków. Pełna lista algorytmów
(`list` bez filtra) ma 259 wierszy, więc zawsze filtruj `grep`em po nazwie szukanego algorytmu albo
przekierowuj wyjście do pliku. Bez `--no-python` pierwsze kilkanaście wierszy to szum ostrzeżeń, a nie treść
listy.

## Pułapka 5: rozmiar wyników

Bufor bez rozpuszczenia na warstwie z tysiącami obiektów daje nieoczekiwanie duże pliki: w pomiarze 14 MB
z 3340 obiektów wejściowych. W piaskownicy z limitem 1,5 GB wyników na zadanie przy większych warstwach użyj
`DISSOLVE=true` albo ogranicz liczbę segmentów.

## Pułapka 6: katalog roboczy

Zapisuj wyniki w katalogu projektu lub w `$TMPDIR`. Katalog `/danaco-nexus/danaco-programs` jest tylko do odczytu, a katalog
domowy jest zamknięty do zapisu.

## Diagnostyka krok po kroku

1. Sprawdź, czy ustawiono `QT_QPA_PLATFORM=offscreen` (kod 134 oznacza brak).
2. Sprawdź, czy algorytm jest na liście: `scripts/qgis.sh list | grep nazwa`; dla `gdal:` dodaj `--gdal`.
3. Sprawdź parametry: `scripts/qgis.sh help ALGORYTM_ID`.
4. Przekieruj wyjście do pliku i przeczytaj jego koniec.
5. Sprawdź wynik: `ogrinfo -al -so plik | grep "Feature Count"`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `qgis-process` · danaco-id-0203 · plik `references/pulapki-srodowiska.md`
