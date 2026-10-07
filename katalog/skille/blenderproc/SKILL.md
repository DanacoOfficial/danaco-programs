---
name: blenderproc
description: "BlenderProc 2.8 (własny Blender 4.2.1 LTS, Cycles na CPU, bez okna) — sceny i rendery produktowe sterowane skryptem Pythona: wiele ujęć w jednym przebiegu, mapy głębi, normalnych i segmentacji (dane syntetyczne w HDF5), a także biblioteka scen mockupów `mockup` na tym samym silniku. Sięgaj po ten skill, gdy zlecenie wymaga własnej sceny produktowej z kodu, packshotu, serii renderów z różną grafiką, kolorem lub ujęciem albo zbioru danych do uczenia modelu wizji, oraz gdy kolor marki ma zostać zachowany w renderze. Nie używaj go do pojedynczego renderu pliku blend (blender -b), do materiałów liczonych spektralnie (python-mitsuba) ani do scen z dodatkami studyjnymi na głównym Blenderze (blender-produkt)."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program blenderproc: GPL-3.0; Blender 4.2.1: GPL-2.0-or-later"
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0011
  program: blenderproc
  dziedzina: 3d
  plik: SKILL.md
  wersja-programu: "2.8.0"
---

# blenderproc — sceny z kodu, dane syntetyczne i render bez okna

## 1. Do czego służy i kiedy po niego sięgnąć

`blenderproc` to biblioteka Pythona sterująca własnym Blenderem 4.2.1 LTS, niezależnym od głównego
Blendera 5.2 w `bin`. Powstała do generowania danych syntetycznych (wiele ujęć, losowanie sceny, mapy
głębi, normalnych i segmentacji w HDF5), a na serwerze jest też silnikiem biblioteki mockupów, programu
`mockup`. Render liczy Cycles na CPU, bez okna graficznego. Polecenie `blenderproc` uruchamia skrypt tak,
że Python działa wewnątrz środowiska Blendera.

Sięgnij po `blenderproc`, gdy:

- scena produktowa ma powstać z kodu: packshot, seria renderów tej samej sceny z różnymi grafikami,
  kolorami lub ujęciami;
- trzeba wytworzyć obrazy razem z maskami, głębią lub normalnymi do uczenia albo oceny modelu wizji;
- liczy się powtarzalność: ta sama scena ma dać kolejne warianty w jednym przebiegu.

| Zadanie | Wybór |
|---|---|
| wizytówka z grafiką klienta, folią i tłoczeniem | `mockup wizytowka` (bez pisania kodu) |
| seria renderów: ta sama scena, wiele grafik, kolorów lub ujęć | `blenderproc run`, wszystko w jednym przebiegu |
| obrazy z maskami i głębią do uczenia modelu | `blenderproc run` z `enable_*_output` i zapisem HDF5 |
| pojedynczy render istniejącego pliku `.blend` | `blender -b` |
| packshot z rigami światła i dodatkami, Blender 5.2 | `blender-produkt` |
| materiał liczony spektralnie, porównanie BRDF | `python-mitsuba` |

Powiązane programy: `mockup` (gotowa scena na tym silniku), `blender`, `deepbump` (mapy normalnych dla
tłoczenia).

## 2. Instalacja i ścieżki

- Polecenie: `/danaco/programy/bin/blenderproc`. Wywołanie: `blenderproc run scena.py -- argumenty`.
- Wersja: BlenderProc 2.8.0, Blender 4.2.1. Katalog Blendera używanego przez `blenderproc` jest tylko do
  odczytu; `blenderproc pip install` wykonuje wyłącznie administrator.
- Zasoby: `/danaco/programy/zasoby/` — sceny mockupów w `sceny-mockupow`, modele i tekstury w `3d`
  (`ambientcg`, `gltf-sample-assets`, `polyhaven`, `kenney`).
- Programy Danaco działają na danaco-nexus. Z innych serwerów używaj narzędzia `uruchom` serwera MCP
  `danaco-programy`.

## 3. Polecenia

```bash
blenderproc run skrypt.py arg1 --opcja x     # w skrypcie sys.argv = ['skrypt.py', 'arg1', '--opcja', 'x']
blenderproc quickstart                       # scena testowa, wynik w output/0.hdf5 (około 2,5 s)
blenderproc vis hdf5 plik.hdf5 --save KATALOG/       # podgląd: KATALOG/<indeks>_colors.png
blenderproc extract hdf5 plik.hdf5 --output_dir KATALOG   # wszystkie mapy do PNG, katalog musi istnieć
mockup                                       # lista scen mockupów (bez Blendera)
mockup wizytowka --help                      # opcje sceny wizytówki (bez Blendera)
mockup wizytowka --front front.png -o wynik.png
```

Zasady wywołania `blenderproc`:

- Pierwszy wiersz wykonywalny skryptu to `import blenderproc as bproc`.
- Wywołuj z `env -u DISPLAY`: współdzielony ekran `:99` bywa zawieszony.
- Ciężki render: `nice -n 19 ionice -c3 timeout 900 …`, jeden ciężki proces naraz. Cycles bierze
  wszystkie rdzenie; w skrypcie ogranicz je przez `threads_mode = "FIXED"` i `threads = 8`.
- Skrypt uruchamia się przez `blenderproc run`, nigdy zwykłym `python`.
- `blenderproc debug` otwiera okno graficzne i na serwerze jest bezużyteczne.

## 4. Najważniejsze zasady pracy

1. **Wszystkie warianty w jednym przebiegu.** Start Blendera trwa około 3 s i dominuje przy prostych
   scenach: osiem ujęć w jednym `render()` to 4,3 s, osiem osobnych wywołań to około 27 s.
2. **Kolor marki wymaga jawnego ustawienia.** `bproc.init()` zostawia `Filmic`, który przesuwa kolory
   (czerwień `#E30613` wychodzi jako `#C40814`). Gdy liczy się zgodność z księgą znaku, ustaw `Standard`
   i dobierz ekspozycję według bieli papieru (zakres około `#D0`–`#E0`). Pełne tabele pomiarów:
   `references/kolor-i-ekspozycja.md`.
3. **Mapy głębi maskuj.** Tło w głębi ma wartość 1e10; przed normalizacją zastosuj maskę `depth < 1e9`.
4. **Nowy zbiór danych — nowy katalog.** Zapis HDF5 z `append_to_existing_output=True` numeruje dalej także
   między uruchomieniami.
5. **Najpierw podgląd, potem finał.** Mała rozdzielczość i kilkanaście próbek wystarczają do ustawienia
   kadru i koloru.

## 5. Przepisy

Sprawdzenie, że silnik działa i że da się obejrzeć wynik — scena testowa, podgląd i zapis map:

```bash przepis
env -u DISPLAY blenderproc quickstart
test -s output/0.hdf5 && echo hdf5-utworzony
env -u DISPLAY blenderproc vis hdf5 output/0.hdf5 --save podglad/
test -s podglad/0_colors.png && echo podglad-utworzony
# oczekiwane: hdf5-utworzony
# oczekiwane: podglad-utworzony
```

Biblioteka mockupów odpowiada bez uruchamiania Blendera:

```bash przepis
mockup 2>&1 | grep -q wizytowka && echo scena-wizytowka-na-liscie
mockup wizytowka --help 2>&1 | grep -q -- '--front' && echo opcja-front-opisana
# oczekiwane: scena-wizytowka-na-liscie
# oczekiwane: opcja-front-opisana
```

Skrypt z wieloma ujęciami w jednym przebiegu — szkielet własnej sceny (opis w `references/wlasne-sceny.md`):

```bash przepis
env -u DISPLAY blenderproc run $SKILL_DIR/scripts/scena-osiem-ujec.py 4 320
ls ujecie_*.png | wc -l
# oczekiwane: 4
```

Dane syntetyczne i losowanie warunków mają przepisy w `references/dane-syntetyczne.md`, wizytówka z
folią w `references/mockup-wizytowka.md`, a pomiar koloru po renderze w `references/kolor-i-ekspozycja.md`.

## 6. Najczęstsze pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| kolory marki przesunięte | domyślny `Filmic` | `Standard` i ujemna ekspozycja |
| biały papier bez faktury | przepalenie przy `Standard` | obniż `--ekspozycja` |
| płaski jasny blat | literówka w `--blat`, bez błędu | sprawdź nazwę w `zasoby/3d/ambientcg` |
| `vis hdf5 --save x.jpg` bez pliku | `--save` tworzy katalog | szukaj `KATALOG/0_colors.png` |
| `extract hdf5` — `FileNotFoundError` | brak katalogu wyjściowego | `mkdir -p` przed wywołaniem |
| czarny podgląd głębi | tło 1e10 | maska `depth < 1e9` |
| długi czas serii | osobne wywołanie na wariant | jeden skrypt, wiele póz |

Pełna tablica objawów i pomiary czasów: `references/czas-i-pulapki.md`. Przy pracy w Blenderze
pamiętaj, że `blenderproc` używa Blendera 4.2.1, więc API różni się od głównego `blender` 5.2; kod z
jednego nie przenosi się bez sprawdzenia do drugiego.

## 7. Weryfikacja wyniku

- Pliki wynikowe istnieją i nie są puste (`test -s`); liczba ujęć zgadza się z oczekiwaną.
- Dla koloru marki: pipeta `magick wynik.png -format '%[hex:p{X,Y}]' info:` na płaskim bloku koloru i na
  papierze; papier nie może mieć 255/255/255 na dużej powierzchni.
- Dla danych syntetycznych: klucze `colors`, `depth`, `normals`, `category_id_segmaps` w pliku HDF5 i
  zakres głębi po zamaskowaniu tła.
- Dla mockupu: ostrość najmniejszego tekstu w powiększeniu 100%, tekstura blatu zamiast płaskiej plamy,
  brak plam szumu na folii.

## 8. Licencja programu

BlenderProc: GPL-3.0. Blender 4.2.1: GPL-2.0-or-later. Licencje dotyczą kodu, nie wyrenderowanych
obrazów. Sceny `mockup` są własnością Danaco. Tekstury ambientCG i modele Poly Haven: CC0. Grafika
klienta pozostaje jego własnością; mockup do prezentacji klientowi nie ma ograniczeń.

## 9. Pliki paczki

- `references/mockup-wizytowka.md` — sięgnij po niego przy wizytówce z folią i tłoczeniem: opcje sceny, wejścia, przepisy i kontrola wyniku.
- `references/kolor-i-ekspozycja.md` — sięgnij po niego, gdy render ma zachować kolor marki: tabele pomiarów i reguła doboru ekspozycji.
- `references/wlasne-sceny.md` — sięgnij po niego przy budowie własnej sceny ze skryptu: szkielet, materiały, modele i tekstury, seria wariantów.
- `references/dane-syntetyczne.md` — sięgnij po niego, gdy potrzebne są głębia, normalne, segmentacja, HDF5, losowanie warunków lub eksport PNG.
- `references/czas-i-pulapki.md` — sięgnij po niego przed dłuższą serią renderów albo gdy wynik odbiega od zamierzonego: pomiary czasu i tablica napraw.
- `scripts/scena-osiem-ujec.py` — wywołaj go, gdy potrzebny jest szkielet sceny z wieloma ujęciami w jednym przebiegu.
- `scripts/dane-syntetyczne.py` — wywołaj go, gdy potrzebny jest zestaw map (kolor, głębia, normalne, segmentacja) zapisany do HDF5.
- `scripts/losowanie-sceny.py` — wywołaj go, gdy scena ma zmieniać położenie, obrót i światło między ujęciami.
- `scripts/wejscia-wizytowki.sh` — wywołaj go, gdy trzeba szybko przygotować front, tył i maskę folii do próby sceny wizytówki.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `blenderproc` · danaco-id-0011 · plik `SKILL.md`
