---
skill: freecadcmd
danaco-id: danaco-id-0016
program: freecadcmd
plik: references/uruchamianie-bez-okna.md
temat: "Uruchamianie freecadcmd: skrypt albo -c, ścieżki, wyjście, kody i różnice względem freecad z oknem"
---

# Uruchamianie `freecadcmd` bez okna

## Kiedy czytać ten plik

Czytaj go, gdy uruchamiasz `freecadcmd` po raz pierwszy w zadaniu, gdy skrypt nie drukuje
wyników albo kończy się bez widocznej przyczyny, gdy decydujesz między `freecadcmd` a `freecad`
z oknem oraz gdy przekazujesz skryptowi dane przez zmienne środowiskowe. Pisanie samych
skryptów opisuje `skrypty-part-i-partdesign.md`.

## Czym jest `freecadcmd`

`/danaco-nexus/danaco-programs/bin/freecadcmd` to konsolowa wersja FreeCAD 1.1.3 bez okna: pełny
parametryczny system CAD sterowany skryptami Pythona. W skryptach dostępne są moduły `Part`,
`PartDesign`, `Mesh` i `Draft` (bez widoku). Moduły interfejsu (`FreeCADGui`) są niedostępne,
bo nie ma okna. Polecenie nie wymaga serwera ekranu ani `xvfb-run`: wszystkie próby na serwerze
Danaco działały bezpośrednio. Nakładka `freecad` z oknem leży w `bin/`, ale nie jest programem katalogu.

Z rejestru: wersja sprawdza się poleceniem `freecadcmd --version`, a próba działania to
`freecadcmd --version >/dev/null 2>&1`; wynik weryfikacji z 2026-10-01 to „działa”.

## Dwa sposoby przekazania kodu

| Sposób | Przykład | Kiedy |
|---|---|---|
| plik skryptu jako argument | `freecadcmd skrypt.py` | każdy skrypt dłuższy niż kilka wierszy; powtarzalne zadania |
| opcja `-c` z kodem | `freecadcmd -c "import Part; Part.makeBox(80,50,20).exportStep('pudelko.step')"` | jednorazowy, krótki fragment |

Cała logika modelowania idzie do skryptu, a nie do flag wiersza poleceń. Inaczej niż w
`blender -P skrypt.py`, tu wystarczy sama nazwa skryptu jako argument pozycyjny. Długie skrypty
zapisuj do pliku: cytowanie wielowierszowego kodu w `-c` jest kłopotliwe, a błędy trudniej
zdiagnozować.

## Ścieżki plików

Ścieżki wejścia i wyjścia w skrypcie mogą być względne albo bezwzględne. Względne liczą się od
katalogu, z którego uruchomiono `freecadcmd`; skrypty z odwołaniami do plików w katalogu
roboczym działają bez wymuszania ścieżek bezwzględnych. W skryptach współdzielonych między
zadaniami używaj bezwzględnych, żeby wynik nie zależał od miejsca uruchomienia. Skrypty tej
paczki zapisują pliki w katalogu bieżącym, więc uruchamiaj je w katalogu przeznaczonym na
wyniki (na serwerze `$TMPDIR` albo katalog projektu), nie w `/danaco-nexus/danaco-programs`.

## Dane wejściowe przez zmienne środowiskowe

Skrypt odczytuje zmienne przez `os.environ.get(NAZWA, domyslna)`, więc wywołanie jest jednowierszowe:

```bash
PREFIKS=wariant-a DLUGOSC=120 bash $SKILL_DIR/scripts/uruchom.sh $SKILL_DIR/scripts/model_z_otworem.py
```

Zmienne tej paczki:

| Zmienna | Skrypt | Znaczenie | Domyślnie |
|---|---|---|---|
| `PREFIKS` | `model_z_otworem.py` | prefiks nazw plików wynikowych | `produkt` |
| `DLUGOSC`, `SZEROKOSC`, `WYSOKOSC` | `model_z_otworem.py` | wymiary korpusu w mm | 100, 60, 30 |
| `PROMIEN_OTWORU` | `model_z_otworem.py` | promień otworu w mm | 10 |
| `FCSTD` | `pomiary.py`, `siatki_stl.py` | dokument do odczytu | `produkt.FCStd` |
| `OBIEKT` | `pomiary.py`, `siatki_stl.py` | nazwa obiektu z bryłą | `Wynik` |
| `PLIK_STEP` | `import_step.py` | plik STEP do importu | `produkt.step` |
| `PROMIEN`, `DLUGOSC` | `wyciagniecie_walca.py` | promień i długość wyciągnięcia w mm | 15, 50 |
| `BOK` | `dwie_kostki.py` | bok kostki w mm | 10 |
| `MODELE` | `kontrola_bryly.py` | ścieżki bezwzględne rozdzielone dwukropkiem | brak, wymagana |

Wartość niepoprawna (nie liczba, wartość niedodatnia) kończy skrypt komunikatem i kodem 1,
zamiast po cichu przyjąć domyślną.

## Wyjście i kody zakończenia

- `sys.exit()` w skrypcie `freecadcmd` gubi wydruki, bo bufor stdout nie jest opróżniany.
  Przed każdym `sys.exit()` wołaj `sys.stdout.flush()`; wszystkie skrypty paczki to robią.
- Eksport siatki i `Checking topology` drukują pasek „(NN %)” bez znaków nowej linii. Filtr:
  `| tr -s '\t' '\n' | grep -v -e '%)' -e '^\s*$' -e Checking`.
- Poprawny eksport STEP zostawia w logu wiersz `Step File Name : ... Write Done`.
- Skrypt kontrolny zwraca kod 1, gdy model jest do poprawy. W skryptach powłoki użyj
  `cmd; echo kod=$?` albo `|| true`, jeśli kod 1 jest oczekiwanym wynikiem.
- Skrypt, który zgłosił błąd Pythona, kończy się komunikatem w logu; brak pliku wynikowego
  (`test -s plik`) jest ostatecznym sygnałem, że zadanie się nie powiodło.

## Różnice względem `freecad` z oknem

| Cecha | `freecadcmd` | `freecad` |
|---|---|---|
| okno i ekran | brak, nie potrzebuje ekranu | wymaga ekranu `:99` albo `xvfb-run -a` |
| `--version` | wypisuje wersję | pokazuje okno dialogowe i czeka na kliknięcie |
| `FreeCADGui` | niedostępny | dostępny w oknie |
| użycie | agent, skrypty, automatyzacja | człowiek przy pulpicie |
| dołączone gmsh, ccx, python | nie | tak, przez nakładkę |

Dokument `.FCStd` jest wspólny: agent buduje model w `freecadcmd`, człowiek otwiera go w
oknie `freecad`, a poprawiony plik wraca do skryptu pomiarowego.

## Wydajność i zasoby

Silnik działa na CPU i jest bardzo szybki dla typowych modeli: 0,2 do 0,3 s dla całego
skryptu z zapisem FCStd, eksportem STEP i STL. Brak modeli AI i danych domenowych na dysku:
to czysty silnik geometrii. Dla modeli tej skali nie potrzeba `nice`, `ionice` ani `timeout`.
Przy setkach operacji boolowskich albo drobnej siatce na dużej bryle zastosuj ogólną zasadę
serwera dla cięższych zadań (ograniczony priorytet i czas).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `freecadcmd` · danaco-id-0016 · plik `references/uruchamianie-bez-okna.md`
