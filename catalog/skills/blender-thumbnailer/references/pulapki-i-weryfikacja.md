---
skill: blender-thumbnailer
danaco-id: danaco-id-0010
program: blender-thumbnailer
plik: references/pulapki-i-weryfikacja.md
temat: "Objaw, przyczyna, naprawa dla blender-thumbnailer oraz lista kontrolna weryfikacji wsadu"
---

# Pułapki i weryfikacja

**Kiedy czytać ten plik.** Sięgnij po niego, gdy `blender-thumbnailer` zwrócił kod inny niż 0, gdy obraz wygląda źle albo nie ma go wcale, oraz przed oddaniem wsadu miniatur, żeby sprawdzić go rzeczywistymi poleceniami zamiast zaufania do braku komunikatów.

## Objaw, przyczyna, naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| Kod 255 i wiersz `Usage:` | zero albo jeden argument, a także `--help` i `--version` (program nie ma opcji) | podaj dwa argumenty: wejście i wyjście; wersję czytaj z `blender --version` |
| Kod 1 i brak pliku wyniku | brak pliku wejściowego, brak katalogu docelowego, wyjściem jest katalog albo plik tylko do odczytu | sprawdź `ls -l` wejścia, załóż katalog (`mkdir -p`), podaj nazwę pliku, nie katalogu |
| Kod 6 | plik jest poprawny, ale nie ma miniatury: biblioteka z `bpy.data.libraries.write`, plik obcięty | zdecyduj: obraz zastępczy albo render sceny (`blender -b plik.blend -f 1`) |
| Kod 9 | plik niebędący plikiem Blendera: tekst, pusty plik, katalog, ucięty nagłówek | sprawdź początek pliku (`head -c 17 plik \| od -c`): `BLENDER…` albo `28 b5 2f fd` albo `1f 8b` |
| Plik `wynik.jpg` jest w rzeczywistości PNG | program zawsze zapisuje PNG, niezależnie od rozszerzenia | przekonwertuj `magick wynik.png wynik.jpg`; nie licz na rozszerzenie |
| Miniatura wygląda na pustą na ciemnym tle | PNG ma kanał alfa, a scena zajmuje małą część obrazu | wyświetl na jasnym tle: `magick m.png -background white -alpha remove -alpha off m.jpg` |
| Wszystkie pliki z mojego skryptu mają tę samą miniaturę | Blender uruchomiony w tle (`-b`) zapisuje miniaturę ogólną: szary sześcian | wyrenderuj podgląd osobno; miniatura nie opisuje zawartości pliku |
| Miniatura jest zrzutem okna Blendera, nie sceną | plik zapisano z okna, a miniatura to to, co było na ekranie (zasoby: 128 na 67) | to cecha pliku; potrzebny obraz sceny wymaga renderu |
| Miniatura nie zmieniła się po edycji pliku | miniaturę zapisuje program zapisujący plik, a nie `blender-thumbnailer` | zapisz plik ponownie albo wyrenderuj scenę |
| Tysiące miniatur zajmuje dużo miejsca | PNG bez kompresji, 65 737 bajtów dla 128 na 128 | `magick … -define png:compression-level=9` (1917 bajtów dla obrazu ogólnego) |
| Skrypt ruszył dalej mimo błędu | program nic nie pisze na stderr, jedynym sygnałem jest kod | sprawdzaj `$?` albo użyj `if blender-thumbnailer …; then` |
| Prosty parser nagłówka nie widzi miniatury | starsze pliki (`BLENDER-v402`) albo skompresowane zstd mają inny układ | użyj samego `blender-thumbnailer`: rozpoznaje oba układy |
| Chcę większą miniaturę, a powiększenie jest rozmyte | w pliku jest tylko 128 pikseli | wyrenderuj scenę: skill `blender` |

## Dłuższe omówienie trzech najczęstszych kłopotów

**„Miniatura wygląda jak nie moja scena.”** Najczęściej plik powstał skryptem uruchomionym w tle. Blender w trybie `-b` nie ma okna, więc zapisuje miniaturę zastępczą. Sprawdzono to doświadczalnie: scena pusta i scena z kulą dały identyczne obrazy (porównanie `cmp` bez różnic). Kto buduje biblioteki plików `.blend` skryptem i chce mieć w nich rozpoznawalne miniatury, powinien dla każdego pliku osobno wyrenderować kadr i zapisać go obok jako PNG; wtedy `blender-thumbnailer` nie jest potrzebny.

**„Skrypt twierdzi, że wszystko jest dobrze, a pliku nie ma.”** Program nie wypisuje komunikatów o błędach. Pętla bez sprawdzenia `$?` przejdzie przez wszystkie pliki i nie zgłosi ani jednego problemu. Używaj konstrukcji `if blender-thumbnailer "$f" "$w"; then …; else …; fi` i zapisuj kod wyjścia w raporcie (skrypt `scripts/miniatury-katalogu.sh` robi to za Ciebie). Przy dużych wsadach zbieraj kody 6 i 9 osobno: pierwszy oznacza zwykle plik bez podglądu, drugi uszkodzony albo podstawiony plik.

**„Obraz jest, ale wygląda na pusty.”** Miniatury mają kanał alfa. Widok przeglądarki albo edytora w trybie ciemnym zlewa przezroczyste tło z ciemnym szarym sześcianem. Średnie krycie miniatury ogólnej wynosi 0,105, czyli około dziewięciu dziesiątych obrazu jest przezroczyste. Zastosuj tło (`-background white -alpha remove -alpha off`) przed oceną i przed zapisem do formatu bez przezroczystości.

## Weryfikacja wyniku

Zanim uznasz wsad za skończony, sprawdź na prawdziwych danych:

1. **Kod wyjścia każdego wywołania.** Zapisz go razem z nazwą pliku. Liczba kodów 0 plus liczba kodów 6 i 9 musi dać liczbę plików wejściowych.
2. **Istnienie i rozmiar pliku wyniku.** `test -s wynik.png` dla każdego udanego pliku (puste pliki nie powinny się zdarzyć, ale test kosztuje nic).
3. **Format i wymiary.** `magick identify -format '%m %wx%h\n' wynik.png` musi pokazać `PNG` i wymiary z zakresu do 128 pikseli na dłuższym boku. Zestaw wymiarów w całej partii opłaca się policzyć (`sort | uniq -c`): na zasobach wyszło 1122 razy 128x67 i 17 razy 128x128, wszystko inne byłoby sygnałem do zbadania.
4. **Treść obrazu.** `magick wynik.png -format '%[fx:mean.a]\n' info:` pokazuje średnie krycie: wartość 0 oznacza obraz zupełnie przezroczysty, czyli nic do zobaczenia. Obraz ogólny z Blendera uruchomionego w tle ma 0,105, zrzut okna z pliku zasobów ma 1.
5. **Oko.** Przy pierwszym wsadzie nowego rodzaju plików obejrzyj arkusz kontaktowy (`references/wsad-i-galerie.md`) na jasnym tle. Test maszynowy nie rozpozna, że wszystkie miniatury są szarym sześcianem; to widać dopiero na obrazku.

Kontrola przed oddaniem:

- [ ] Każde wywołanie ma sprawdzony kod wyjścia, a kody 6 i 9 trafiły do osobnego raportu.
- [ ] Wyniki leżą w `$TMPDIR` albo w katalogu projektu, nie w katalogu zasobów.
- [ ] Wiadomo, że miniatura jest ogólna (plik z tła) albo zrzutem okna, i nie obiecano z niej więcej, niż niesie.
- [ ] Obrazy do publikacji mają jasne tło i są odchudzone albo przekonwertowane na właściwy format.
- [ ] Pliki próbne z `$TMPDIR` usunięto przez `rm`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `blender-thumbnailer` · danaco-id-0010 · plik `references/pulapki-i-weryfikacja.md`
