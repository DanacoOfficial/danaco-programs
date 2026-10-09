---
name: blender-thumbnailer
description: "Wyciąga zapisaną w pliku .blend miniaturę podglądu (do 128 pikseli, zawsze PNG z kanałem alfa) bez uruchamiania Blendera i bez renderu, w kilkanaście milisekund, także z plików skompresowanych gzip i zstd. Sięgaj po blender-thumbnailer przy „miniatura pliku .blend”, „podgląd sceny do katalogu albo galerii”, „ikonki do biblioteki zasobów 3D”, „czy plik .blend ma podgląd”, „wsad miniatur z całego katalogu”. Plik bez miniatury (biblioteka, plik obcięty) kończy się kodem 6, plik niebędący plikiem Blendera kodem 9. Kadr w wybranej rozdzielczości to render blender -b, podgląd modeli glTF, STL i OBJ to f3d."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program blender-thumbnailer: GPL-2.0-or-later"
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-3d, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0010
  program: blender-thumbnailer
  dziedzina: 3d
  plik: SKILL.md
  wersja-programu: "5.2.1"
---

# blender-thumbnailer — miniatura zapisana w pliku .blend

## Spis treści

1. Do czego służy i kiedy go użyć
2. Kiedy inny program z serwera
3. Instalacja, wersja i ścieżki na serwerze
4. Składnia i dokładne zachowanie
5. Kody wyjścia
6. Przepisy
7. Najczęstsze pułapki
8. Weryfikacja wyniku
9. Granice programu
10. Licencja programu
11. Procedury krok po kroku
12. Słownik pojęć
13. Najczęstsze pytania
14. Lista kontrolna przed oddaniem
15. Pliki paczki

## 1. Do czego służy i kiedy go użyć

`blender-thumbnailer` to małe polecenie z paczki Blendera 5.2.1 LTS.

Co robi polecenie `blender-thumbnailer`:

- otwiera plik `.blend`;
- odnajduje w nim blok z miniaturą podglądu, który Blender zapisał razem ze sceną;
- zapisuje tę miniaturę jako obraz PNG.

Czego nie robi:

- nie uruchamia Blendera;
- nie ładuje sceny;
- nie renderuje niczego;
- nie potrzebuje karty graficznej ani wielu wątków.

Cała praca to odczyt nagłówka pliku, odnalezienie bloku i zapis obrazu.
Dlatego `blender-thumbnailer` trwa kilkanaście milisekund, także dla pliku ważącego kilkadziesiąt megabajtów.
Pomiary leżą w `references/wsad-i-galerie.md`.

### Kiedy sięgnąć po `blender-thumbnailer`

Używaj go, gdy potrzebujesz małego obrazka reprezentującego plik `.blend`, a nie obrazu samej sceny:

- ikonka albo kafelek pliku w katalogu zasobów, w galerii HTML, w arkuszu kontaktowym, w liście wyboru;
- szybkie zorientowanie się, czym jest nieznany plik `.blend` (materiał, scena studyjna, plik roboczy), zanim ktokolwiek otworzy go w Blenderze;
- wsad dla całej biblioteki: setki i tysiące plików w kilkanaście sekund;
- sprawdzenie, czy plik w ogóle ma zapisany podgląd (kod wyjścia 6 mówi, że nie ma);
- wyciągnięcie podglądu z pliku skompresowanego gzip albo zstd bez wcześniejszego rozpakowywania.

Na tym serwerze 1139 plików `.blend` z katalogu zasobów 3D przetworzono w 10,3 s.

### Kiedy nie sięgać po `blender-thumbnailer`

Nie używaj go, gdy zależy Ci na:

- obrazie wyrenderowanym z kamery sceny;
- większej rozdzielczości;
- konkretnym kadrze.

Miniatura ma najwyżej 128 pikseli na dłuższym boku.
Jest taka, jaką zapisał program, który ostatni zapisywał plik.
Polecenie `blender-thumbnailer` niczego nie dorysowuje, nie odświeża i nie zmienia kadru.

## 2. Kiedy inny program z serwera

| Zadanie | Narzędzie | Uwaga |
|---|---|---|
| Miniatura zapisana w pliku `.blend` | `blender-thumbnailer` | ten skill |
| Kadr sceny w wybranej rozdzielczości | `blender -b plik.blend -f 1` | render Cycles albo EEVEE; skill `blender` (skrypty `studio-produkt.py`, `budzet-renderu.sh`) |
| Packshot produktu z modelu glb, obj, stl | `blender` ze studiem produktowym | skill `blender`, rozdział o packshocie |
| Podgląd modelu glTF, STL, OBJ bez sceny | `f3d` | nie zna scen Blendera |
| Zmiana rozmiaru, tła, formatu miniatury | `magick` | `blender-thumbnailer` zapisuje wyłącznie PNG |
| Arkusz kontaktowy z wielu miniatur | `magick montage` | `references/wsad-i-galerie.md` |
| Zawartość pliku `.blend` (obiekty, materiały, wersja) | `blender -b plik.blend --python-expr …` | miniatura niczego o zawartości nie mówi |
| Kompresja modeli na stronę | `gltfpack` | zupełnie inne zadanie |

Prosta reguła wyboru:

- jeśli wystarczy obrazek „to jest ten plik”, użyj `blender-thumbnailer`;
- jeśli potrzebny jest obraz „tak wygląda scena”, renderuj.

Miniatura jest metadanymi pliku, nie wynikiem pracy sceny.

## 3. Instalacja, wersja i ścieżki na serwerze

Wartości poniżej sprawdzono na danaco-nexus.

| Co | Wartość |
|---|---|
| Polecenie w `PATH` | `/danaco-nexus/danaco-programs/bin/blender-thumbnailer` |
| Plik programu po rozwinięciu dowiązania | `/danaco-nexus/danaco-programs/3d/blender/program/blender-thumbnailer` |
| Rozmiar i data kompilacji pliku | 930 568 bajtów, 25.08.2026 02:12:34 |
| Wersja paczki Blendera | 5.2.1 LTS (`blender --version`: hash 9e2066aef7ef, zbudowano 2026-08-25) |
| Biblioteki | `libOpenImageIO.so.3.1`, `libtbb.so.12`, `libtbbmalloc.so.2` z katalogu `program/lib` obok pliku (rpath `$ORIGIN/lib`) |
| Opis w rejestrze | `danaco-id-0010`, dział `3d` |

### Wersja i opcje informacyjne

Polecenie `blender-thumbnailer` nie ma opcji `--version` ani `--help`.
Obie są traktowane jak błędne wywołanie: program drukuje wiersz użycia i kończy się kodem 255.
Wersję programu odczytujesz więc pośrednio, przez `blender --version`, bo oba pliki pochodzą z tej samej paczki wydania.
Nie wołaj pliku z katalogu `program/` wprost: polecenie z `/danaco-nexus/danaco-programs/bin` ma ustawioną resztę środowiska serwera.

### Zapis i środowisko

- Program nie zapisuje niczego poza podanym plikiem wyjściowym.
- Nie potrzebuje zapisu w katalogu domowym, który na tym serwerze jest zamknięty do zapisu.
- Nie czyta konfiguracji użytkownika.
- Nie tworzy plików tymczasowych.

Dzięki temu `blender-thumbnailer` działa tak samo z sesji konta admin, agent i z piaskownicy `run_program`.
Warunek: dostęp do czytanego pliku `.blend` i do katalogu docelowego.
Na pozostałych serwerach Danaco programu nie ma.
Używaj go wyłącznie na danaco-nexus, bezpośrednio po nazwie w Bash albo przez narzędzie `uruchom` serwera MCP `danaco-3d`.

### Zasoby do ćwiczeń

Pliki do prób leżą w `/danaco-nexus/danaco-programs/zasoby/3d`:

- `ambientcg`;
- `blender-studio`;
- `gltf-sample-assets`;
- `kenney`;
- `polyhaven`;
- plik `manifest.json`.

Pliki `.blend` z `ambientcg` i `blender-studio` to 1139 sztuk i wszystkie dają miniaturę.
Katalog zasobów jest tylko do odczytu, więc wyniki zawsze zapisuj w `$TMPDIR` albo w katalogu projektu.

## 4. Składnia i dokładne zachowanie

```
blender-thumbnailer <wejście.blend> <wyjście.png>
```

Program przyjmuje dwa argumenty pozycyjne i żadnych opcji.
Zachowania poniżej sprawdzono doświadczalnie.

### Liczba argumentów

- Zero albo jeden argument: wiersz `Usage: blender-thumbnailer <input.blend> <output.png>` i kod 255.
- Trzeci i dalsze argumenty są po cichu ignorowane.
- Wywołanie z prawdziwym plikiem i dodatkowym słowem skończyło się kodem 0 i zwykłym wynikiem.

### Format wyniku

- Format wyniku jest zawsze PNG, niezależnie od rozszerzenia nazwy wyjściowej.
- Zapis do `wynik.jpg`, `wynik.webp`, `wynik.tif`, `wynik.bmp`, `wynik.exr`, `wynik.tga`, `wynik.gif`, `wynik.xyz` albo do nazwy bez rozszerzenia dał za każdym razem plik z zawartością PNG.
- Konwersję robi się osobno przez `magick`.

### Kanał alfa i kolor

- Kanał alfa jest zachowany.
- Obraz ma 8 bitów na kanał, RGBA, sRGB.
- Miniatury bywają w dużej części przezroczyste.
- Wynik dla sceny zapisanej w tle ma średnie krycie 0,105.
- Na ciemnym tle przeglądarki taka miniatura może wyglądać na pustą.

### Rozmiar obrazu

- Rozmiar wynikowego obrazu to rozmiar miniatury w pliku; program nie skaluje.
- Dla plików zapisanych w tle przez Blendera 5.2.1 jest to 128 na 128 pikseli.
- Dla większości plików z katalogu zasobów jest to 128 na 67.

### Kompresja PNG

- Plik PNG jest zapisany bez kompresji.
- Dla obrazu 128 na 128 to 65 737 bajtów.
- Ten sam obraz po `magick … -define png:compression-level=9` ma 1917 bajtów.

### Nadpisywanie

- Istniejący plik wyjściowy jest nadpisywany bez pytania.
- Przy błędzie (kody 1, 6, 9) istniejący plik wyjściowy zostaje nietknięty, a nowy nie powstaje.

### Wejście

- Rozszerzenie wejścia nie ma znaczenia; plik o nazwie bez rozszerzenia też został odczytany.
- Liczy się zawartość pliku, a nie nazwa.
- `blender-thumbnailer` odczytał bez żadnych opcji plik zapisany przez Blendera z kompresją zstd i plik skompresowany `gzip`.
- W obu przypadkach wynik był bajt w bajt taki sam jak dla pliku nieskompresowanego.
- Dowiązanie symboliczne do pliku `.blend` jest zwykłym wejściem.
- Nazwy ze spacjami działają, o ile ujmiesz je w cudzysłowy w powłoce.

### Cisza programu

- Program niczego nie pisze na standardowe wyjście ani na wyjście błędów, poza wierszem użycia przy złej liczbie argumentów.
- O powodzie porażki mówi wyłącznie kod wyjścia.
- W skryptach zawsze sprawdzaj `$?`.

## 5. Kody wyjścia

Kody sprawdzono na plikach przygotowanych specjalnie do tego celu.

| Kod | Znaczenie | Jak to wywołano |
|---|---|---|
| 0 | miniatura zapisana | zwykły plik `.blend`, także skompresowany |
| 1 | nie udało się odczytać wejścia albo zapisać wyjścia | brak pliku wejściowego; katalog docelowy nie istnieje; wyjściem jest katalog; plik wyjściowy tylko do odczytu |
| 6 | to poprawny plik Blendera, ale nie ma w nim miniatury | plik wygenerowany przez `bpy.data.libraries.write` (biblioteka obiektów); plik obcięty wewnątrz bloku miniatury (po 1000, 3000 i 20 000 bajtach) |
| 9 | to nie jest plik Blendera | plik tekstowy, plik pusty, katalog nazwany `x.blend`, sam początek nagłówka (12 bajtów) |
| 255 | zła liczba argumentów | zero lub jeden argument, także `--help` i `--version` |

### Jak czytać kod 1

Kod 1 łączy dwie rodziny przyczyn, a `blender-thumbnailer` nie mówi, która zaszła.
Przy kodzie 1 sprawdź kolejno:

1. czy wejście istnieje (`ls -l`);
2. czy katalog docelowy istnieje;
3. czy wyjście jest zapisywalnym plikiem.

### Jak czytać kod 6

Kod 6 jest jedynym kodem, który oznacza „plik dobry, podglądu brak”.
Wymaga innego postępowania niż pozostałe.
Nie próbuj naprawiać pliku.
Zdecyduj, czy wystarczy obraz zastępczy, czy trzeba wyrenderować scenę (`blender`).

### Funkcja opakowująca kody

W skryptach wygodnie jest opakować kody w czytelną funkcję:

```bash
miniatura() {
  blender-thumbnailer "$1" "$2"
  case $? in
    0) echo "ok: $1" ;;
    6) echo "bez miniatury: $1" ;;
    9) echo "to nie jest plik Blendera: $1" ;;
    *) echo "błąd odczytu lub zapisu: $1" ;;
  esac
}
```

## 6. Przepisy

Przepisy uruchamiają się w pustym katalogu i same tworzą dane.
Pliki `.blend` do prób powstają skryptem `$SKILL_DIR/scripts/buduj-plik-blend.py` uruchomionym przez `blender -b --factory-startup -noaudio`.
Takie uruchomienie nie potrzebuje okna ani karty graficznej.
Dalsze przepisy leżą w plikach tematycznych paczki:

- rodzaje plików wejściowych: `references/miniatura-w-pliku.md`;
- wsad, arkusz kontaktowy, galeria: `references/wsad-i-galerie.md`.

### 6.1. Podstawowy: scena, miniatura, kontrola obrazu

```bash przepis
blender -b --factory-startup -noaudio -P "$SKILL_DIR/scripts/buduj-plik-blend.py" -- pusta scena.blend >/dev/null 2>&1
blender-thumbnailer scena.blend miniatura.png; echo "kod: $?"
magick identify -format '%wx%h %m\n' miniatura.png
# oczekiwane: kod: 0
# oczekiwane: 128x128 PNG
```

Skrypt zapisuje pustą scenę, a `blender-thumbnailer` natychmiast zwraca kod 0 i obraz 128 na 128.
To miniatura ogólna (szczegóły w `references/miniatura-w-pliku.md`).
Przepis pokazuje mechanikę, a nie wygląd sceny.

### 6.2. Kody wyjścia: brak miniatury, to nie plik Blendera, brak pliku, zła liczba argumentów

```bash przepis
blender -b --factory-startup -noaudio -P "$SKILL_DIR/scripts/buduj-plik-blend.py" -- biblioteka biblioteka.blend >/dev/null 2>&1
echo tekst > tekst.blend
k1=0; blender-thumbnailer biblioteka.blend a.png || k1=$?
k2=0; blender-thumbnailer tekst.blend b.png || k2=$?
k3=0; blender-thumbnailer nie-ma.blend c.png || k3=$?
k4=0; blender-thumbnailer >/dev/null || k4=$?
echo "kody: $k1 $k2 $k3 $k4"
ls *.png 2>/dev/null | wc -l
# oczekiwane: kody: 6 9 1 255
```

Cztery porażki, cztery różne kody i żaden plik PNG (ostatni wiersz wypisuje 0).
Tak wygląda rozpoznanie przyczyny bez czytania komunikatów, których program nie wypisuje.

### 6.3. Miniatura prawdziwego pliku z katalogu zasobów

```bash przepis
blender-thumbnailer /danaco-nexus/danaco-programs/zasoby/3d/ambientcg/Metal059B/Metal059B_1K-JPG.blend ambient.png; echo "kod: $?"
magick identify -format '%wx%h\n' ambient.png
magick ambient.png -format 'średnie krycie: %[fx:mean.a]\n' info:
# oczekiwane: kod: 0
# oczekiwane: 128x67
# oczekiwane: średnie krycie: 1
```

Plik pochodzi z biblioteki materiałów ambientCG i ma układ nagłówka `BLENDER-v402`.
Miniatura jest zrzutem okna Blendera, w pełni nieprzezroczystym.
Odczyt nie wymaga zapisu w katalogu zasobów: wynik trafia do bieżącego katalogu.

### 6.4. Katalog docelowy musi istnieć

```bash przepis
blender -b --factory-startup -noaudio -P "$SKILL_DIR/scripts/buduj-plik-blend.py" -- pusta scena.blend >/dev/null 2>&1
blender-thumbnailer scena.blend nowy-katalog/m.png || echo "bez katalogu: kod $?"
mkdir nowy-katalog
blender-thumbnailer scena.blend nowy-katalog/m.png; echo "z katalogiem: kod $?"
ls nowy-katalog
# oczekiwane: bez katalogu: kod 1
# oczekiwane: z katalogiem: kod 0
# oczekiwane: m.png
```

`blender-thumbnailer` nie zakłada brakujących katalogów i nie zgłasza, czego brakuje.
Przy kodzie 1 pierwsze pytanie brzmi więc: czy katalog docelowy istnieje.

### 6.5. Pozostałe przepisy paczki

Kolejne przepisy leżą w plikach tematycznych, każdy przy temacie, którego dotyczy:

- wynik zawsze w formacie PNG oraz pliki zwykłe, zstd i gzip: `references/miniatura-w-pliku.md`;
- odczyt rozmiaru miniatury bez uruchamiania programu: `references/miniatura-w-pliku.md`;
- wsad katalogu, praca równoległa, odświeżanie, arkusz kontaktowy, obraz do galerii: `references/wsad-i-galerie.md`.

## 7. Najczęstsze pułapki

Pełna tabela objawów z naprawami jest w `references/pulapki-i-weryfikacja.md`.
Cztery rzeczy, które zdarzają się najczęściej:

- Brak komunikatów: pętla bez sprawdzenia `$?` przejdzie przez wszystkie pliki i nie zgłosi problemu.
- Plik zapisany przez Blendera w tle (`-b`) ma miniaturę ogólną: wszystkie pliki z jednego skryptu wyglądają tak samo.
- Wynik zawsze jest PNG, także gdy nazwa kończy się na `.jpg`.
- Miniatura nie odświeża się sama: to program zapisujący plik tworzy podgląd, a `blender-thumbnailer` tylko go kopiuje.

### Szybka tabela objawów

| Objaw | Pierwsza rzecz do sprawdzenia |
|---|---|
| kod 255 | liczba argumentów: potrzebne dwa |
| kod 1 | istnienie wejścia i katalogu docelowego |
| kod 6 | czy to biblioteka albo plik obcięty; render zamiast miniatury |
| kod 9 | początek pliku: `BLENDER…`, `28 b5 2f fd` albo `1f 8b` |
| obraz wygląda na pusty | tło: spłaszcz alfę na jasne tło |
| wszystkie miniatury takie same | pliki zapisane w tle; wyrenderuj podgląd osobno |

## 8. Weryfikacja wyniku

Wynik wsadu uznaj za sprawdzony, gdy:

- liczba kodów 0, 6 i 9 sumuje się do liczby plików wejściowych;
- każdy plik wyniku przechodzi `test -s`;
- `magick identify -format '%m %wx%h\n'` pokazuje `PNG` i wymiary do 128 pikseli na dłuższym boku;
- obejrzałeś arkusz kontaktowy na jasnym tle.

Pełna lista kontrolna z poleceniami: `references/pulapki-i-weryfikacja.md`.

## 9. Granice programu

- Nie renderuje: nie ma tu wyboru silnika, kamery, światła, rozdzielczości ani liczby próbek.
- Nie edytuje pliku `.blend` i nie dopisuje do niego miniatury.
- Nie zamienia innych formatów modeli na obraz.
- Nie daje podglądu pliku bez zapisanej miniatury (kod 6).
- Nie służy do materiałów końcowych: miniatura ma najwyżej 128 pikseli.
- Nie przyjmuje opcji: żadna z nich nie istnieje, także `--help` i `--version`.

## 10. Licencja programu

Program `blender-thumbnailer` wchodzi w skład paczki Blendera.
Podlega licencji GNU General Public License w wersji 2 albo dowolnej późniejszej (GPL-2.0-or-later).
Tekst licencji i lista składników są w katalogu `/danaco-nexus/danaco-programs/3d/blender/program/license`.
Nota o prawach autorskich leży w pliku `copyright.txt` tej samej paczki.

Licencja dotyczy programu, nie obrazów, które wydobywasz.
Miniatura pliku jest Twoja w takim stopniu, w jakim Twój jest plik `.blend`, z którego pochodzi.

Biblioteki dołączone do paczki, z którymi program jest zlinkowany (OpenImageIO, TBB), podlegają własnym licencjom.
Teksty licencji składników leżą w podkatalogach `spdx` i `others` katalogu `license`.

## 11. Procedury krok po kroku

### 11.1. Miniatura jednego pliku

1. Ustal ścieżkę pliku `.blend` i katalog docelowy; katalog musi już istnieć.
2. Wywołaj `blender-thumbnailer plik.blend wynik.png` i zapisz kod wyjścia.
3. Kod 0: sprawdź `test -s wynik.png` i `magick identify -format '%m %wx%h\n' wynik.png`.
4. Kod 6: plik nie ma podglądu; zdecyduj o renderze `blender -b plik.blend -f 1` albo obrazie zastępczym.
5. Kod 9: to nie jest plik Blendera; sprawdź początek pliku.
6. Kod 1: sprawdź wejście, katalog docelowy i zapisywalność wyjścia.
7. Kod 255: popraw liczbę argumentów.

### 11.2. Miniatury całego katalogu

1. Wskaż katalog wejściowy z plikami `.blend` i katalog wyjściowy poza `/danaco-nexus/danaco-programs`.
2. Uruchom `bash "$SKILL_DIR/scripts/miniatury-katalogu.sh" wejscie wyjscie`.
3. Przeczytaj wiersz podsumowania: `udane`, `swieze`, `bez miniatury`, `nie-blender`, `bledy`.
4. Pliki bez miniatury (kod 6) skieruj do kolejki renderu, jeśli obraz jest potrzebny.
5. Pliki z kodem 9 i błędami opisz w raporcie osobno.
6. Przy kolejnym uruchomieniu skrypt pominie miniatury świeże, więc odświeżanie kosztuje ułamek pierwszego przebiegu.

### 11.3. Obraz do galerii

1. Wyciągnij miniaturę `blender-thumbnailer`.
2. Spłaszcz przezroczystość na jasne tło poleceniem `magick`, jeśli galeria nie obsługuje alfy.
3. Przekonwertuj na docelowy format (`magick`), bo `blender-thumbnailer` zapisuje wyłącznie PNG.
4. Odchudź PNG (`-define png:compression-level=9`), jeśli miniatur są tysiące.
5. Obejrzyj arkusz kontaktowy, zanim opublikujesz galerię.

### 11.4. Obraz większy niż miniatura

1. Odłóż `blender-thumbnailer`: w pliku jest tylko 128 pikseli.
2. Wyrenderuj kadr poleceniem `blender -b plik.blend -f 1` (skill `blender`).
3. Policz czas renderu skryptem `budzet-renderu.sh` ze skilla `blender`, zanim uruchomisz finał.

## 12. Słownik pojęć

| Pojęcie | Znaczenie |
|---|---|
| plik `.blend` | plik sceny Blendera, wejście programu |
| miniatura | podgląd zapisany w pliku `.blend` przez program, który plik zapisał |
| blok `TEST` | część pliku z miniaturą (opis w `references/miniatura-w-pliku.md`) |
| miniatura ogólna | szary sześcian zapisywany przez Blendera uruchomionego w tle |
| zrzut okna | miniatura pliku zapisanego z okna Blendera, np. 128 na 67 w zasobach |
| biblioteka obiektów | plik z `bpy.data.libraries.write`, bez miniatury (kod 6) |
| wsad | przetworzenie wielu plików jednym skryptem albo pętlą |

## 13. Najczęstsze pytania

**Czy program uruchamia Blendera?**
Nie. Czyta blok miniatury z pliku i zapisuje PNG.

**Ile to trwa?**
Kilkanaście milisekund na plik, niezależnie od jego rozmiaru.

**Jaki rozmiar ma wynik?**
Taki, jaki ma miniatura w pliku: 128 na 128 albo 128 na 67 w sprawdzonych plikach.

**Czy mogę ustawić rozmiar lub format?**
Nie. Program nie ma opcji, a wynik jest zawsze PNG. Rozmiar i format zmieniasz osobno przez `magick`.

**Dlaczego PNG się nie pojawił?**
Sprawdź kod wyjścia: 6 oznacza brak miniatury w pliku, 9 brak pliku Blendera, 1 problem z odczytem lub zapisem.

**Czy mogę odświeżyć miniaturę?**
Nie przez `blender-thumbnailer`. Miniaturę tworzy program zapisujący plik.

**Czy plik skompresowany trzeba rozpakować?**
Nie. Pliki zstd i gzip są odczytywane bez rozpakowywania.

**Gdzie zapisywać wyniki?**
W `$TMPDIR` albo w katalogu projektu. Katalog zasobów jest tylko do odczytu.

## 14. Lista kontrolna przed oddaniem

- [ ] Kod wyjścia każdego wywołania sprawdzony i zapisany.
- [ ] Kody 6 i 9 zgłoszone osobno, nie jako awaria.
- [ ] Wyniki leżą w `$TMPDIR` albo w katalogu projektu.
- [ ] `test -s` i `magick identify` potwierdzają niepusty PNG o wymiarach do 128 pikseli.
- [ ] Obraz obejrzany na jasnym tle.
- [ ] Nie obiecano większego rozmiaru ani innego formatu niż PNG.
- [ ] Pliki próbne usunięto poleceniem `rm`.

## 15. Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [references/miniatura-w-pliku.md](references/miniatura-w-pliku.md) | gdy trzeba wiedzieć, co dokładnie siedzi w miniaturze, dlaczego pliki ze skryptu wyglądają tak samo, jak plik jest zbudowany i jak odczytać rozmiar podglądu bez programu |
| [references/wsad-i-galerie.md](references/wsad-i-galerie.md) | gdy robisz wsad całego katalogu, arkusz kontaktowy, obraz do galerii, odświeżanie albo pracę równoległą, i gdy potrzebujesz pomiarów wydajności |
| [references/pulapki-i-weryfikacja.md](references/pulapki-i-weryfikacja.md) | gdy coś nie działa (objaw, przyczyna, naprawa) i przed oddaniem wsadu, żeby go zweryfikować |
| [scripts/buduj-plik-blend.py](scripts/buduj-plik-blend.py) | gdy przepis albo próba potrzebuje własnego pliku `.blend`: pusta scena (z wyborem kompresji) albo biblioteka obiektów bez miniatury |
| [scripts/miniatury-katalogu.sh](scripts/miniatury-katalogu.sh) | gdy trzeba wyciągnąć miniatury z całego katalogu z raportem kodów i pominięciem miniatur świeżych |
| [scripts/rozmiar-miniatury.py](scripts/rozmiar-miniatury.py) | gdy chcesz szybko sprawdzić, czy plik ma blok miniatury i jaki ma rozmiar, bez uruchamiania programów |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `blender-thumbnailer` · danaco-id-0010 · plik `SKILL.md`
