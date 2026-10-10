---
skill: blender-thumbnailer
danaco-id: danaco-id-0010
program: blender-thumbnailer
plik: references/wsad-i-galerie.md
temat: "Wsad miniatur z katalogu, praca równoległa, odświeżanie, arkusz kontaktowy, obraz do galerii, pomiary wydajności, łączenie z innymi programami"
---

# Wsad miniatur, galerie i wydajność

**Kiedy czytać ten plik.** Sięgnij po niego, gdy `blender-thumbnailer` ma obsłużyć więcej niż jeden plik: cały katalog zasobów, bibliotekę do galerii albo cache miniatur odświeżany po zmianach. Znajdziesz tu skrypt wsadowy z raportem, przepisy na pracę równoległą, arkusz kontaktowy i obróbkę obrazu przed publikacją, pomiary czasu oraz łańcuchy z innymi programami serwera.

## Skrypt wsadowy z raportem

`$SKILL_DIR/scripts/miniatury-katalogu.sh KATALOG_WEJSCIOWY KATALOG_WYJSCIOWY` przechodzi rekurencyjnie po plikach `.blend`, tworzy w katalogu wyjściowym taki sam układ podkatalogów i dla każdego pliku wywołuje `blender-thumbnailer`. Skrypt:

- pomija plik, którego miniatura już istnieje i jest nowsza od niego (porównanie `-nt`), więc kolejne uruchomienie po zmianie kilku plików kosztuje ułamek pierwszego;
- sprawdza kod wyjścia każdego wywołania i drukuje wiersz dla plików bez miniatury (kod 6), plików niebędących plikami Blendera (kod 9) i błędów odczytu lub zapisu (pozostałe kody);
- na końcu drukuje jeden wiersz podsumowania `udane: … swieze: … bez miniatury: … nie-blender: … bledy: …`;
- kończy się kodem 0, gdy nie było kodów 9 ani błędów (pliki bez miniatury nie są błędem), a kodem 1 w przeciwnym razie; kod 2 oznacza złe wywołanie.

Pętla nie zatrzymuje się na pliku bez podglądu, bo każdy kod różny od zera trafia do osobnej gałęzi. W prawdziwym wsadzie zapisz wydruk do pliku raportu, zamiast tylko liczyć pominięte pliki.

```bash przepis
mkdir -p zrodlo/podkatalog
blender -b --factory-startup -noaudio -P "$SKILL_DIR/scripts/buduj-plik-blend.py" -- pusta zrodlo/a.blend >/dev/null 2>&1
blender -b --factory-startup -noaudio -P "$SKILL_DIR/scripts/buduj-plik-blend.py" -- pusta zrodlo/podkatalog/b.blend >/dev/null 2>&1
blender -b --factory-startup -noaudio -P "$SKILL_DIR/scripts/buduj-plik-blend.py" -- biblioteka zrodlo/biblioteka.blend >/dev/null 2>&1
bash "$SKILL_DIR/scripts/miniatury-katalogu.sh" zrodlo miniatury
bash "$SKILL_DIR/scripts/miniatury-katalogu.sh" zrodlo miniatury
find miniatury -name '*.png' | sort
# oczekiwane: udane: 2 swieze: 0 bez miniatury: 1
# oczekiwane: udane: 0 swieze: 2 bez miniatury: 1
# oczekiwane: miniatury/podkatalog/b.png
```

Drugie uruchomienie nie wyciąga niczego, bo obie miniatury są świeże; plik biblioteki zgłasza się za każdym razem, ponieważ nie ma czego odświeżać. Raport z kodem 6 dla biblioteki nie jest usterką (patrz `references/miniatura-w-pliku.md`).

Uwaga o nazwach: wynik ma nazwę pliku wejściowego z rozszerzeniem `.png` w tym samym podkatalogu względnym, więc dwa pliki o tej samej nazwie w różnych podkatalogach nie nadpiszą się nawzajem.

## Przepis: równolegle, wiele plików naraz

```bash przepis
blender -b --factory-startup -noaudio -P "$SKILL_DIR/scripts/buduj-plik-blend.py" -- pusta wzor.blend >/dev/null 2>&1
for i in 1 2 3 4 5 6; do cp wzor.blend "plik-$i.blend"; done
printf '%s\0' plik-*.blend | xargs -0 -n1 -P4 sh -c 'blender-thumbnailer "$0" "${0%.blend}.png"'
echo "miniatur: $(ls plik-*.png | wc -l)"
# oczekiwane: miniatur: 6
```

Każde wywołanie jest niezależne i bardzo krótkie, więc `-P` równa liczbie rdzeni daje prawie liniowe przyspieszenie. Na dużych katalogach obciążenie dysku jest ważniejsze niż procesora: dla tysięcy plików wystarcza `-P 8`. Przy wsadzie z podkatalogami zbuduj listę przez `find katalog -name '*.blend' -print0` i przekaż ją do `xargs -0`; wywołanie `sh -c` musi samo wyliczyć nazwę wyniku i katalog docelowy (katalog musi istnieć, patrz kod 1).

## Przepis: odświeżanie tylko zmienionych plików

```bash przepis
blender -b --factory-startup -noaudio -P "$SKILL_DIR/scripts/buduj-plik-blend.py" -- pusta scena.blend >/dev/null 2>&1
odswiez() {
  if [ -e "$2" ] && [ "$2" -nt "$1" ]; then
    echo "pominięto $2"
  else
    blender-thumbnailer "$1" "$2" && echo "wygenerowano $2"
  fi
}
odswiez scena.blend m.png
odswiez scena.blend m.png
touch scena.blend
odswiez scena.blend m.png
# oczekiwane: wygenerowano m.png
# oczekiwane: pominięto m.png
```

Wzorzec z porównaniem czasów (`-nt`) wystarcza do cache miniatur w katalogu zasobów: miniatura starsza od pliku jest nieaktualna, nowsza jest świeża. Skrypt wsadowy robi to samo dla całego katalogu.

## Przepis: arkusz kontaktowy z miniatur

```bash przepis
blender -b --factory-startup -noaudio -P "$SKILL_DIR/scripts/buduj-plik-blend.py" -- pusta scena.blend >/dev/null 2>&1
cp scena.blend druga.blend
blender-thumbnailer scena.blend 1.png
blender-thumbnailer druga.blend 2.png
magick montage 1.png 2.png -tile 2x1 -geometry 128x128+4+4 -background white arkusz.png
magick identify -format '%wx%h\n' arkusz.png
# oczekiwane: 272x136
```

Dwie miniatury 128 na 128 z odstępem 4 piksele z każdej strony dają 272 na 136 pikseli. Miniatury o różnych proporcjach (128 na 67 i 128 na 128) `montage` wpisuje w kafelek 128 na 128 i wyśrodkowuje. Arkusz na jasnym tle jest też najlepszą kontrolą wzrokową partii: test maszynowy nie rozpozna, że wszystkie miniatury są tym samym szarym sześcianem.

## Przepis: obraz do galerii (jasne tło, powiększenie, odchudzenie, JPEG)

```bash przepis
blender -b --factory-startup -noaudio -P "$SKILL_DIR/scripts/buduj-plik-blend.py" -- pusta scena.blend >/dev/null 2>&1
blender-thumbnailer scena.blend miniatura.png
magick miniatura.png -define png:compression-level=9 mala.png
[ "$(wc -c < mala.png)" -lt "$(wc -c < miniatura.png)" ] && echo "po odchudzeniu mniejszy"
magick miniatura.png -background white -alpha remove -alpha off -filter point -resize 400% podglad.png
magick identify -format '%wx%h\n' podglad.png
magick miniatura.png -background white -alpha remove -alpha off -quality 85 miniatura.jpg
magick identify -format '%m\n' miniatura.jpg
# oczekiwane: po odchudzeniu mniejszy
# oczekiwane: 512x512
# oczekiwane: JPEG
```

Powiększenie z `-filter point` zachowuje ostre piksele i nadaje się wyłącznie do oglądania; nie próbuj w ten sposób „poprawiać” jakości, bo 128 pikseli nie przechowuje więcej szczegółów. Odchudzenie PNG ma sens przy tysiącach miniatur: plik 128 na 128 bez kompresji ma 65 737 bajtów, a po poziomie kompresji 9 obraz ogólny ma 1917 bajtów.

## Rejestracja w menedżerze plików (bez uruchomienia)

```bash przepis-bez-uruchomienia
# powód: zapis do /usr/share/thumbnailers wymaga zmiany systemu i menedżera plików z graficznym interfejsem
cat > /usr/share/thumbnailers/blender.thumbnailer <<'EOF'
[Thumbnailer Entry]
TryExec=blender-thumbnailer
Exec=blender-thumbnailer %i %o
MimeType=application/x-blender;
EOF
```

Takie wywołanie jest ilustracją specyfikacji freedesktop dla programów generujących miniatury: menedżer plików podstawia ścieżkę pliku za `%i` i ścieżkę wyniku za `%o`, co pasuje do składni `blender-thumbnailer wejście wyjście`. Na danaco-nexus nie ma menedżera plików, więc nie ma czego rejestrować.

## Wydajność

Pomiary z danaco-nexus, plik czytany z dysku serwera:

| Pomiar | Wynik |
|---|---|
| jeden plik 1,1 MB (ambientCG) | 0,010 s |
| jeden plik 36,7 MB (`blender-studio`) | 0,012 s |
| 200 plików ambientCG kolejno, jedno wywołanie na plik | 5,1 s (około 25 ms na plik, wliczając start procesu) |
| 1139 plików `.blend` z katalogu zasobów 3D, `xargs -P 8` | 10,3 s |

Wnioski:

- Czas nie zależy od rozmiaru pliku: program nie czyta całej sceny. Plik 36 MB kosztuje tyle samo co plik 1 MB.
- Koszt jednego wywołania to głównie start procesu i ładowanie bibliotek. Wsad kilku tysięcy plików kończy się w kilkanaście sekund nawet bez równoległości, a z `-P 8` szybciej o czas dostępu do dysku.
- Program nie tworzy plików tymczasowych i niczego nie buforuje na dysku: poza plikiem wyniku nie zostawia śladów.
- Wąskim gardłem wsadu staje się zwykle dalsza obróbka (`magick montage`, kompresja PNG), a nie samo wyciągnięcie miniatury.
- Przy odświeżaniu biblioteki używaj porównania czasów albo skryptu wsadowego, żeby nie wyciągać miniatur plików, które się nie zmieniły.

## Łączenie z innymi programami

- **`find` i `xargs`**: wsad dla katalogu: `find katalog -name '*.blend' -print0 | xargs -0 -n1 -P8 …`. Pętla `for` w powłoce nie rozpoznaje plików w podkatalogach, a `find` tak.
- **`magick`**: przycięcie, zmiana tła, konwersja do JPEG i WebP, odchudzenie PNG, arkusz kontaktowy `magick montage`, naklejenie podpisu z nazwą pliku (`-annotate`). Cała obróbka obrazu po wyciągnięciu miniatury należy do `magick` (skill `magick`).
- **`blender`**: render prawdziwego kadru, gdy miniatura nie wystarcza albo plik nie ma podglądu (kod 6). Skill `blender` ma gotowe studio produktowe i szacunek czasu renderu (`scripts/budzet-renderu.sh`).
- **`f3d`**: podgląd modeli w formatach, które nie niosą miniatury (glTF, STL, OBJ); `blender-thumbnailer` rozumie wyłącznie pliki `.blend`.
- **`gzip`**: stary format kompresji plików `.blend` rozpoznany bez rozpakowywania.
- **`python3`**: odczyt rozmiaru miniatury z nagłówka (`scripts/rozmiar-miniatury.py`) i skrypty wsadowe, które budują raport JSON z kodami wyjścia.
- **`exiftool` i `oiiotool`**: oglądanie i obróbka metadanych wyniku, gdy trafia on do bazy zasobów; sam `blender-thumbnailer` metadanych PNG nie zapisuje.

Typowy łańcuch dla biblioteki zasobów: `find` wskazuje pliki, `xargs -P` uruchamia `blender-thumbnailer`, kod 0 prowadzi do `magick` (odchudzenie i jasne tło), kod 6 do kolejki renderu `blender`, kody 1 i 9 do raportu błędów.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `blender-thumbnailer` · danaco-id-0010 · plik `references/wsad-i-galerie.md`
