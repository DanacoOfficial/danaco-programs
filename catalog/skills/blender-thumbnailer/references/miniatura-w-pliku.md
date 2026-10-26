---
skill: blender-thumbnailer
danaco-id: danaco-id-0010
program: blender-thumbnailer
plik: references/miniatura-w-pliku.md
temat: "Co jest w miniaturze pliku .blend: pochodzenie obrazu, układ nagłówka i bloku, kompresja, odczyt rozmiaru bez programu"
---

# Miniatura w pliku .blend

**Kiedy czytać ten plik.** Sięgnij po niego, gdy miniatura wygląda inaczej, niż się spodziewasz (szary sześcian, zrzut okna zamiast sceny), gdy wszystkie pliki z jednego skryptu mają ten sam podgląd, gdy trzeba rozpoznać plik po pierwszych bajtach albo gdy chcesz sprawdzić rozmiar miniatury bez uruchamiania `blender-thumbnailer`. Przepisy z `$SKILL_DIR/scripts/buduj-plik-blend.py` budują potrzebne pliki same.

## Skąd się bierze obraz

Miniatura jest osobnym blokiem danych w pliku `.blend`, oznaczonym kodem `TEST`. Nie jest policzona przy odczycie: `blender-thumbnailer` kopiuje to, co zapisał twórca pliku. Z tego wynikają trzy rzeczy, które widać w pomiarach.

**Plik zapisany przez Blendera uruchomionego w tle ma miniaturę ogólną.** Blender uruchomiony z `-b` nie ma okna, więc w pliku ląduje obraz ogólny: szary sześcian na przezroczystym tle, 128 na 128 pikseli. Dwa różne pliki, jeden z pustą sceną i drugi z kulą o promieniu 3, dały miniatury identyczne co do bajta (porównanie `cmp`). Wniosek praktyczny: miniatura pliku wygenerowanego skryptem nie mówi nic o jego zawartości, a skrypt, który buduje pliki dla ludzi, powinien osobno wyrenderować podgląd.

**Plik zapisany przez człowieka z okna ma podgląd widoku, zwykle mały.** Pliki z katalogu zasobów (`ambientcg`, `blender-studio`) mają miniatury 128 na 67 pikseli: to zrzut okna programu w momencie zapisu, widać na nim układ paneli, a nie sam materiał. Na 1139 plików `.blend` z katalogu zasobów 3D wszystkie zakończyły się kodem 0, 1122 mają obraz 128 na 67, a 17 obraz 128 na 128.

**Biblioteki i pliki obcięte nie mają miniatury.** Plik zapisany przez `bpy.data.libraries.write` (paczka obiektów do dołączenia) nie ma bloku `TEST`, więc `blender-thumbnailer` kończy się na nim kodem 6. To samo dotyczy pliku uciętego w środku bloku z miniaturą.

## Układ nagłówka i bloku miniatury

Plik zapisany przez Blendera 5.2.1 bez kompresji zaczyna się od siedemnastu bajtów `BLENDER17-01v0502`: słowo `BLENDER`, rozmiar nagłówka bloku (17), znak `-`, wersja formatu pliku (`01`), litera `v` i wersja programu (`0502`). Po nim idą bloki. Blok miniatury zaczyna się od czterech znaków `TEST`, a jego dane to dwie liczby całkowite 32-bitowe (szerokość i wysokość) i potem piksele RGBA. W pliku zapisanym przez 5.2.1 szerokość leży 32 bajty za początkiem bloku.

Starsze pliki mają inny nagłówek, na przykład pliki z zasobów zaczynają się od `BLENDER-v402` (dwanaście bajtów, wersja 4.02) i inny układ nagłówków bloków. `blender-thumbnailer` czyta oba układy, dlatego te pliki dają miniatury, ale prosty odczyt rozmiaru skryptem `rozmiar-miniatury.py` działa tylko dla plików w układzie 5.x bez kompresji.

Pliki zapisane przez Blendera z kompresją zstd zaczynają się od sygnatury zstd `28 b5 2f fd`, a nie od słowa `BLENDER`. Odczyt nagłówka własnym skryptem wymaga wtedy rozpakowania; `blender-thumbnailer` robi to sam.

## Rozpoznawanie pliku po pierwszych bajtach

- `BLENDER` — zwykły plik Blendera (nowy układ: `BLENDER17-01v0502`, starszy: `BLENDER-v402`).
- `28 b5 2f fd` — plik skompresowany zstd. Tak wyszedł plik zapisany przez `save_as_mainfile` bez argumentu `compress`, więc w praktyce większość świeżych plików zapisanych skryptem na tym serwerze to właśnie one.
- `1f 8b` — kompresja gzip (stare pliki).
- Cokolwiek innego to kod 9 niezależnie od rozszerzenia.

Sprawdzenie bez uruchamiania programu: `head -c 4 plik | od -An -tx1` dla sygnatury zstd i gzip, `head -c 17 plik | od -c` dla nagłówka zwykłego pliku.

## Dalsze fakty o formacie istotne dla diagnozy

- **Blok `TEST` jest jeden i leży blisko początku.** W pliku 5.2.1 zaczyna się w bajcie 313, czyli w pierwszych 400 bajtach. Dlatego `blender-thumbnailer` nie musi czytać reszty pliku i czas nie zależy od jego rozmiaru.
- **Obcięcie pliku w środku bloku miniatury daje kod 6, nie 9.** Nagłówek jest poprawny, więc program uznaje plik za plik Blendera, ale nie znajduje kompletnego bloku. Dopiero obcięcie wewnątrz samego nagłówka (12 bajtów) daje kod 9.
- **Biblioteki obiektów nie mają bloku `TEST`.** Pliki zapisane przez `bpy.data.libraries.write` służą do dołączania obiektów do innej sceny i nie niosą podglądu. Kod 6 dla takiego pliku to oczekiwane zachowanie, a nie usterka.
- **Wersja formatu nie decyduje o możliwości odczytu.** Pliki z lat wcześniejszych (4.02) odczytał program z wydania 5.2.1 bez żadnych opcji.
- **Zapis kończy się rozmiarem obrazu, nie skalą.** W bloku jest szerokość, wysokość i piksele. Program zapisuje dokładnie te wymiary jako PNG, więc stosunek boków (128 na 67) pochodzi z pliku, a nie z programu.

## Przepis: wynik jest zawsze PNG, bez względu na rozszerzenie

```bash przepis
blender -b --factory-startup -noaudio -P "$SKILL_DIR/scripts/buduj-plik-blend.py" -- pusta scena.blend >/dev/null 2>&1
for r in png jpg webp tif; do
  blender-thumbnailer scena.blend wynik.$r
  magick identify -format "$r -> %m\n" wynik.$r
done
blender-thumbnailer scena.blend a.png ekstra; echo "trzeci argument: kod $?"
# oczekiwane: jpg -> PNG
# oczekiwane: webp -> PNG
# oczekiwane: trzeci argument: kod 0
```

Jeśli potrzebujesz prawdziwego JPEG albo WebP, przekonwertuj wynik przez `magick` (przepis o obrazie do galerii w `references/wsad-i-galerie.md`). Dodatkowy argument nie przeszkadza, ale też nic nie robi.

## Przepis: pliki zwykłe, zstd i gzip dają ten sam obraz

```bash przepis
blender -b --factory-startup -noaudio -P "$SKILL_DIR/scripts/buduj-plik-blend.py" -- pusta zwykly.blend zwykly >/dev/null 2>&1
blender -b --factory-startup -noaudio -P "$SKILL_DIR/scripts/buduj-plik-blend.py" -- pusta zstd.blend zstd >/dev/null 2>&1
gzip -c zwykly.blend > gz.blend
head -c 4 zstd.blend | od -An -tx1
head -c 2 gz.blend | od -An -tx1
for p in zwykly zstd gz; do blender-thumbnailer $p.blend $p.png; done
cmp -s zwykly.png zstd.png && cmp -s zwykly.png gz.png && echo "obrazy identyczne"
# oczekiwane: 28 b5 2f fd
# oczekiwane: 1f 8b
# oczekiwane: obrazy identyczne
```

Nie rozpakowuj plików przed wyciągnięciem miniatury: to strata czasu i miejsca.

## Przepis: rozmiar miniatury bez uruchamiania programu

```bash przepis
blender -b --factory-startup -noaudio -P "$SKILL_DIR/scripts/buduj-plik-blend.py" -- pusta ze-zdjeciem.blend zwykly >/dev/null 2>&1
blender -b --factory-startup -noaudio -P "$SKILL_DIR/scripts/buduj-plik-blend.py" -- biblioteka bez-zdjecia.blend >/dev/null 2>&1
python3 "$SKILL_DIR/scripts/rozmiar-miniatury.py" ze-zdjeciem.blend
python3 "$SKILL_DIR/scripts/rozmiar-miniatury.py" bez-zdjecia.blend
# oczekiwane: 128 128
# oczekiwane: brak bloku miniatury
```

To uproszczony odczyt dla plików zapisanych przez Blendera 5.x bez kompresji, dlatego pierwszy plik powstaje z argumentem `zwykly`: zapis bez wyboru kompresji dał na tym serwerze plik skompresowany zstd (pierwsze bajty `28 b5 2f fd`), którego prosty parser nie rozpozna i zgłosi błąd układu nagłówka. Używaj `rozmiar-miniatury.py` tylko do szybkiej klasyfikacji (czy podgląd jest i jak duży); do wydobycia obrazu zawsze używaj `blender-thumbnailer`.

## Skąd wziąć miniaturę, której plik nie ma

Gdy `blender-thumbnailer` kończy się kodem 6, a obraz jest potrzebny, są trzy drogi: zapisać plik ponownie z okna Blendera (miniatura powstanie przy zapisie), wyrenderować kadr sceny poleceniem `blender -b plik.blend -f 1` (skill `blender` ma gotowe studio produktowe i `scripts/budzet-renderu.sh` do szacowania czasu) albo użyć obrazu zastępczego przygotowanego przez `magick`. Pierwsza droga nie jest dostępna na serwerze bez okna, więc w praktyce wybierasz między renderem a obrazem zastępczym.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `blender-thumbnailer` · danaco-id-0010 · plik `references/miniatura-w-pliku.md`
