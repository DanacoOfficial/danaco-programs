---
name: gifski
description: "gifski 1.34.0 — najlepszy na serwerze Danaco koder animowanych GIF: osobna paleta dla każdej klatki i dithering, wejście z klatek PNG (sortowanie naturalne f1, f2 … f10) albo z wideo .y4m, także z potoku ffmpeg (`-f yuv4mpegpipe - | gifski … -`); jakość `-Q`, `--motion-quality`, `--lossy-quality`, fps, szerokość, pętla, `--bounce`, kolor tła dla półprzezroczystości `--matte`. Przy tej samej jakości (SSIM) plik o ok. 40% mniejszy niż z ffmpeg palettegen. Sięgaj po ten skill przy „gif z filmu w wysokiej jakości”, „animowany gif z klatek png”, „mniejszy gif do dokumentacji albo maila”, „GIF do README”, „zapętlona animacja w przód i w tył”. Gdy odbiorca przyjmie MP4, WebP albo AVIF — są wielokrotnie mniejsze (sekcja 1)."
license: gifski — AGPL-3.0 (wersja open source) lub licencja komercyjna od autora (Kornel Lesiński) — sprawdź warunki AGPL przed dystrybucją zmodyfikowanej wersji narzędzia; samo używanie programu do generowania plików GIF nie nakłada licencji na wynikowe pliki.
---

# gifski 1.34.0 — animowane GIF-y wysokiej jakości

gifski (Kornel Lesiński, gif.ski) koduje sekwencję klatek do GIF-a, dobierając dla każdej klatki własną
paletę 256 kolorów i rozpraszając błędy kwantyzacji między klatkami. Na serwerze Danaco to pojedyncza
binarka, działa bez okna na CPU, wielowątkowo.

## 1. Do czego służy i kiedy go używać

- **GIF z filmu** (demo interfejsu, krótka pętla do dokumentacji, e-maila, komunikatora): ffmpeg dekoduje
  i podaje surowe klatki Y4M przez potok, gifski koduje (przepis 1).
- **GIF z klatek PNG** (zrzuty ekranu, rendery, klatki z `magick`/Blendera) — przepisy 4–6.
- **Kontrola kompromisu rozmiar/jakość** trzema suwakami (`-Q`, `--motion-quality`, `--lossy-quality`)
  i rozdzielczością (`-W`), zmierzona tabelą w przepisie 2.
- **Pętle**: liczba powtórzeń (`--repeat`), odtwarzanie w przód i w tył (`--bounce`).

Zmierzone na tym samym 4-sekundowym klipie 640×360, 15 kl/s (przepisy 3 i 11):

| Format | Rozmiar | Uwagi |
|---|---|---|
| GIF gifski `-Q 90` | 5,26 MB | SSIM 0,943 |
| GIF ffmpeg `palettegen`+`paletteuse` | 9,20 MB | SSIM 0,956 |
| GIF ffmpeg bez palety | 3,12 MB | SSIM 0,705 — widoczne pasmowanie |
| WebP animowany (ffmpeg `libwebp_anim`, q 80) | 1,39 MB | przeglądarki tak, część komunikatorów nie |
| AVIF animowany (`avifenc -s 8 -q 60`) | 0,08 MB | nowoczesne przeglądarki |
| MP4 H.264 (crf 23) | 0,16 MB | najlepszy wybór, gdy wolno wideo |

### Kiedy NIE używać — alternatywy na tym serwerze

| Zadanie | Lepsze narzędzie |
|---|---|
| Odbiorca przyjmie wideo (strona WWW, `<video>`, komunikator) | `ffmpeg` → MP4/WebM (kilkadziesiąt razy mniejsze) |
| Animacja na stronę, obsługa nowoczesnych przeglądarek | `avifenc` (animowany AVIF), `ffmpeg` z `libwebp_anim` |
| Edycja istniejącego GIF-a (wycięcie klatek, zmiana opóźnień, łączenie) | `gifsicle` |
| Tekst na klatkach, efekty przed kodowaniem | `ffmpeg9` (drawtext), `magick` |
| Dźwięk | GIF go nie ma — MP4/WebM |
| Ponowna optymalizacja GIF-a z gifski | nie rób: `gifsicle -O3` powiększył plik z 4,47 do 5,14 MB (przepis 11) |

## 2. Ścieżki na serwerze

| Element | Wartość |
|---|---|
| Polecenie | `gifski` → `/danaco-nexus/danaco-programs/bin/gifski` (dowiązanie) → `/danaco-nexus/danaco-programs/grafika/gifski/program/gifski` |
| Wersja | `gifski --version` → `gifski 1.34.0` |
| Rejestr | `/danaco-nexus/danaco-programs/katalog/rejestr/wideo.json`, wpis `gifski` (dział `wideo`); wywołanie: `ffmpeg -i film.mp4 -f yuv4mpegpipe - \| gifski --fps 15 --width 640 -Q 85 -o animacja.gif -` |
| Konfiguracja | brak — tylko opcje wiersza poleceń |
| Towarzyszące | `ffmpeg` 9.0.2 (dekodowanie, Y4M, `drawtext`), `magick` (klatki, kontrola), `gifsicle` (edycja GIF), `avifenc` |

## 3. Pliki tymczasowe i pamięć podręczna

- gifski nie ma pamięci podręcznej ani konfiguracji; pisze tylko plik z `-o` (albo stdout przy `-o -`).
- Pośredni plik `.y4m` jest ogromny: 4 s 960×540 przy 25 kl/s to 77,8 MB (surowe klatki). Zamiast zapisywać
  go na dysk używaj potoku (`ffmpeg … -f yuv4mpegpipe - | gifski … -`); jeśli musisz (kilka prób na tym samym
  materiale), trzymaj go w `$TMPDIR` (`/danaco-nexus/danaco-cache/konta/$USER/tmp`, czyszczony po 2 dniach) i usuń po pracy.
- Klatki PNG z `ffmpeg -vf fps=… klatki/k%04d.png` też w `$TMPDIR`; gotowy GIF — w projekcie.
- Nic nie zapisuj w `~`.

## 4. Przegląd opcji i podkomend

Składnia: `gifski [OPCJE] --output PLIK.gif KLATKI.png…|film.y4m|-`

| Opcja | Działanie (sprawdzone na 1.34.0) |
|---|---|
| `-o, --output PLIK` | plik wynikowy; `-` = stdout |
| `-r, --fps N` | dla PNG tempo odtwarzania (wszystkie klatki zostają); dla Y4M docelowy klatkaż (klatki pomijane/powielane); domyślnie 20 |
| `--fast-forward X` | przyspieszenie: te same klatki, krótsze opóźnienia (4 s filmu → 2 s GIF-a przy `2`) |
| `-Q, --quality 1–100` | główny suwak jakości/rozmiaru, domyślnie 90 |
| `--motion-quality 1–100` | niższe = mniej szczegółów w ruchu, mniejszy plik |
| `--lossy-quality 1–100` | niższe = szum i smugi, mniejszy plik |
| `--fast` / `--extra` | szybciej i gorzej / wolniej i minimalnie lepiej |
| `-W, --width PX`, `-H, --height PX` | maksymalne wymiary; bez nich limit ok. 800×600 (1600×900 → 800×450); nie powiększa ponad źródło |
| `--no-sort` | klatki w kolejności argumentów (bez sortowania) |
| `-q, --quiet` | bez paska postępu |
| `--repeat N` | `0` bez końca (domyślnie), `-1` jedno odtworzenie, `N` — N powtórzeń (odtworzeń N+1) |
| `--bounce` | w przód i w tył (12 klatek → 22) |
| `--fixed-color RRGGBB` | kolor zawsze obecny w palecie |
| `--matte RRGGBB` | tło, na które nakładane są półprzezroczyste piksele |
| `--y4m-color-override bt709\|bt601\|…` | przestrzeń barw wejścia Y4M (domyślnie bt709 dla HD, bt601 dla SD) |
| `-h`, `-V` | pomoc, wersja |

Sortowanie: bez `--no-sort` gifski porządkuje pliki **naturalnie** (f1, f2, …, f10), niezależnie od kolejności
podanej przez powłokę — sprawdzone porównaniem klatek (wcześniejsza wersja tego skilla twierdziła inaczej).

## 5. Przepisy krok po kroku

Sprawdzone 29.09.2026 w `$TMPDIR/gifski`. Materiał: 4-sekundowy film 960×540 25 kl/s z najazdem kamery
na zdjęcie (`film.mp4`, zrobiony z obrazu testowego `cat.jpg` filtrem `zoompan`) i klatki PNG z `magick`.

### Przepis 1. GIF z filmu przez potok (wywołanie z rejestru)

```bash
ffmpeg -v error -i film.mp4 -f yuv4mpegpipe - | gifski --fps 15 --width 640 -Q 85 -o anim.gif -
magick identify anim.gif | wc -l; magick identify 'anim.gif[0]'
```

Wynik: 60 klatek 640×360 (4 s × 15 kl/s), 4,47 MB, 0,98 s. Pasek postępu (`Frame 20 / 100 ####…`) trafia do
terminala — w skryptach dodaj `-q`. `-` jako wejście oznacza Y4M ze stdin; ffmpeg musi wtedy pisać
`-f yuv4mpegpipe`, nie MP4.

### Przepis 2. Dobór jakości do rozmiaru

```bash
ffmpeg -v error -y -i film.mp4 -f yuv4mpegpipe "$TMPDIR/gifski/film.y4m"
for o in "-Q 90" "-Q 85" "-Q 70" "-Q 50" "-Q 90 --lossy-quality 60" "-Q 90 --motion-quality 50" "-Q 90 --fast" "-Q 90 --extra"; do
  /usr/bin/time -f "%e s" -o t.txt gifski -q $o --fps 15 -W 640 -o q.gif film.y4m
  printf "%-30s %8s B  %s\n" "$o" $(stat -c %s q.gif) "$(cat t.txt)"
done
```

| Opcje | Rozmiar | Czas |
|---|---|---|
| `-Q 90` (domyślna jakość) | 5,26 MB | 1,02 s |
| `-Q 85` | 4,47 MB | 0,97 s |
| `-Q 70` | 2,95 MB | 0,79 s |
| `-Q 50` | 1,25 MB | 0,52 s |
| `-Q 90 --lossy-quality 60` | 4,33 MB | 1,03 s |
| `-Q 90 --motion-quality 50` | 2,81 MB | 0,73 s |
| `-Q 90 --fast` | 5,36 MB | 1,04 s |
| `-Q 90 --extra` | 5,33 MB | 1,65 s |

Przy ruchu całego kadru najwięcej daje `--motion-quality` (−47% przy zachowanym `-Q 90`). `--fast` i `--extra`
na tym materiale praktycznie nie zmieniły rozmiaru; `--extra` wydłużył kodowanie o 60%.

### Przepis 3. Obiektywna ocena jakości (SSIM)

```bash
ssim() { ffmpeg -v error -i "$1" -i film.mp4 -lavfi "[0:v]scale=640:360,format=yuv420p[a];[1:v]fps=15,scale=640:360,format=yuv420p[b];[a][b]ssim=stats_file=-" -f null - \
  | awk '{for(i=1;i<=NF;i++) if($i ~ /^All:/){split($i,a,":"); s+=a[2]; n++}} END{printf "%.4f\n", s/n}'; }
for q in 90 70 50; do gifski -q -Q $q --fps 15 -W 640 -o q$q.gif film.y4m; echo "Q$q $(stat -c %s q$q.gif) $(ssim q$q.gif)"; done
ffmpeg -v error -y -i film.mp4 -vf "fps=15,scale=640:-1:flags=lanczos,split[s0][s1];[s0]palettegen[p];[s1][p]paletteuse" ff.gif; ssim ff.gif
```

Wynik: `-Q 90` SSIM 0,943 (5,26 MB), `-Q 70` 0,897 (2,95 MB), `-Q 50` 0,817 (1,25 MB); ffmpeg z paletą 0,956
przy 9,20 MB, ffmpeg bez palety 0,705 przy 3,12 MB. SSIM pozwala dobrać `-Q` do progu jakości zamiast na oko.

### Przepis 4. GIF z klatek PNG i kolejność klatek

```bash
mkdir kl && for i in $(seq 1 12); do magick -size 200x120 xc:"hsl($((i*25)),70%,50%)" -gravity center -pointsize 40 -fill white -annotate 0 "$i" kl/f$i.png; done
gifski -q -o sort.gif --fps 5 kl/*.png                 # kolejność f1, f2, …, f12
gifski -q --no-sort -o nosort.gif --fps 5 kl/*.png     # kolejność powłoki: f1, f10, f11, f12, f2…
magick compare -metric RMSE 'sort.gif[1]' kl/f2.png null:
```

Wynik: w `sort.gif` druga klatka to `f2.png` (RMSE 1 552 wobec 35 354 dla `f10.png`); w `nosort.gif` — `f10.png`.
Glob powłoki sortuje tekstowo, gifski bez `--no-sort` naprawia to sortowaniem naturalnym. `--no-sort` stosuj
tylko z listą plików w jawnie ustalonej kolejności (np. z pliku listy).

### Przepis 5. Pętla i odtwarzanie w przód i w tył

```bash
for r in 0 -1 1 3; do gifski -q --repeat $r -o r.gif --fps 5 kl/*.png; magick identify -verbose 'r.gif[0]' | grep -i -m1 iterations; done
gifski -q --bounce -o bounce.gif --fps 5 kl/*.png; magick identify bounce.gif | wc -l
```

Wynik: `--repeat 0` → `Iterations: 0` (bez końca), `-1` → brak pola (jedno odtworzenie), `1` → `Iterations: 2`,
`3` → `Iterations: 4` — liczba to powtórzenia po pierwszym odtworzeniu. `--bounce` z 12 klatek zrobił 22
(skrajne klatki nie są dublowane).

### Przepis 6. Przezroczystość: `--matte`

```bash
gifski -q -o alfa.gif --fps 4 alfa/*.png                  # PNG z kołem o kryciu 50%
magick 'alfa.gif[0]' -format '%[pixel:p{2,2}] %[pixel:p{60,150}]\n' info:
gifski -q --matte ffffff -o matte.gif --fps 4 alfa/*.png
```

Wynik: piksele w pełni przezroczyste zostają przezroczyste (`srgba(0,0,0,0)`), ale półprzezroczyste stają się
w pełni kryjące w oryginalnym kolorze (`srgba(220,40,30,1)`) — GIF ma tylko przezroczystość zero-jedynkową.
Z `--matte ffffff` ten sam piksel dostał kolor zmieszany z białym (`srgba(237,147,142,1)`). Ustaw `--matte`
na kolor tła, na którym GIF będzie wyświetlany, inaczej krawędzie cieni i antyaliasingu będą twarde.

### Przepis 7. Wymiary: domyślny limit i pełna rozdzielczość

```bash
gifski -q -o duze.gif duze/*.png;         magick identify 'duze.gif[0]'   # 1600x900 → 800x450
gifski -q -W 1600 -o duze1600.gif duze/*.png                              # 1600x900
gifski -q -W 1280 --fps 15 -o duzy.gif film.y4m                           # 960x540 (bez powiększania)
```

Bez `-W`/`-H` gifski zmniejsza duże klatki do ok. 800×600 z zachowaniem proporcji. `-W` większe od źródła nie
powiększa (film 960×540 z `-W 1280` dał 960×540, 11,5 MB). Podanie `-W` i `-H` naraz może rozciągnąć obraz
(opis w `--help`) — podawaj jeden wymiar.

### Przepis 8. Czas odtwarzania i `--fast-forward`

```bash
gifski -q --fps 15 -W 320 -o nff.gif film.y4m
gifski -q --fast-forward 2 --fps 15 -W 320 -o ff.gif film.y4m
magick identify -format '%T\n' nff.gif | awk '{s+=$1} END{print s/100 " s"}'    # 4 s
magick identify -format '%T\n' ff.gif  | awk '{s+=$1} END{print s/100 " s"}'    # 2 s
```

Oba pliki mają 60 klatek; `--fast-forward 2` skrócił opóźnienia o połowę (suma 200/100 s zamiast 400/100 s).
Opóźnienia GIF-a mają rozdzielczość 1/100 s, dlatego przy 15 kl/s gifski przeplata klatki 4/100 i 8/100 s,
zachowując łączny czas. Żeby GIF był krótszy w bajtach, zmniejsz `--fps` albo przytnij film (`ffmpeg -ss … -t …`).

### Przepis 9. Wycinek filmu z przeskalowaniem po stronie ffmpeg

```bash
ffmpeg -v error -ss 1 -t 2 -i film.mp4 -vf "fps=12,scale=480:-2:flags=lanczos" -f yuv4mpegpipe - \
  | gifski -q --fps 12 -Q 80 -o wycinek.gif -
```

Wynik: 24 klatki (2 s × 12 kl/s) 480×270, 0,97 MB. ffmpeg tnie i skaluje (filtr `lanczos`), gifski tylko
koduje. Klatkaż podawaj ten sam w obu programach, inaczej gifski będzie pomijał lub powielał klatki.

### Przepis 10. GIF na stdout

```bash
gifski -q -o - --fps 5 kl/*.png | wc -c        # 9 493 bajty
```

`-o -` pozwala przekazać GIF dalej bez pliku tymczasowego (np. do `curl --data-binary @-` albo do bazy).

### Przepis 11. Nie optymalizuj ponownie gifsicle; porównaj z innymi formatami

```bash
gifski -q -Q 85 --fps 15 -W 640 -o base.gif film.y4m                      # 4,47 MB
gifsicle -O3 base.gif -o g-o3.gif                                          # 5,14 MB, ostrzeżenie o kolorach
gifsicle -O3 --lossy=80 base.gif -o g-lossy.gif                            # 5,12 MB, 6,0 s
ffmpeg -v error -y -i film.mp4 -vf fps=15,scale=640:-2 -c:v libwebp_anim -quality 80 -loop 0 anim.webp   # 1,39 MB
avifenc -s 8 -j 4 -q 60 film640.y4m anim.avif                              # 0,08 MB, 0,17 s
```

gifsicle przepakował palety lokalne (`warning: too many colors, using local colormaps`) i plik urósł — wynik
gifski jest już zoptymalizowany. Jeśli rozmiar jest za duży, zmniejsz `-Q`, `--motion-quality`, fps albo
szerokość, a jeśli platforma pozwala — użyj WebP, AVIF albo MP4.

### Przepis 12. Stały kolor marki w palecie

```bash
gifski -q --fixed-color 1a2b6d -o marka.gif --fps 5 kl/*.png
```

`gifsicle --cinfo marka.gif | grep -ci 1a2b6d` → 12: kolor jest w palecie lokalnej każdej z 12 klatek
(w GIF-ie bez tej opcji — 0), choć żaden piksel klatek próbnych go nie używa. Opcja gwarantuje, że dokładny
kolor marki (np. tło strony) będzie dostępny w palecie, zamiast przybliżenia przez algorytm doboru kolorów.

### Przepis 13. Animacja interfejsu — rozmiar zależy od obszaru zmian

```bash
mkdir ui && magick -size 640x360 xc:'#f3f4f6' -fill '#1a2b6d' -draw 'rectangle 0,0 640,50' \
  -fill white -pointsize 22 -annotate +20+33 'Panel Danaco' -fill '#d1d5db' -draw 'rectangle 40,150 600,180' ui/tlo.png
for i in $(seq -w 1 40); do w=$((40 + 14*10#$i))
  magick ui/tlo.png -fill '#16a34a' -draw "rectangle 40,150 $w,180" -fill '#111827' -pointsize 20 \
    -annotate +40+220 "Postęp: $((10#$i*100/40))%" ui/k0$i.png
done
gifski -q --fps 10 -o ui.gif ui/k*.png; stat -c %s ui.gif        # 37 844 B, 40 klatek
```

Ta sama rozdzielczość (640×360) co film z przepisu 1, a plik 118 razy mniejszy (37,8 KB wobec 4,47 MB): gifski
koduje w kolejnych klatkach tylko zmieniony fragment (pasek postępu i napis). Nagrania ekranu i demo
interfejsu są dla GIF-a tanie; najazdy kamery, szum i ruch całego kadru — drogie. Nazwy `k0001…k0040`
z zerami porządkują klatki także w globie powłoki.

### Przepis 14. Pauza na ostatniej klatce

```bash
printf '%s\n' ui/k0*.png > lista.txt
for i in $(seq 1 15); do echo ui/k040.png >> lista.txt; done       # ostatnia klatka jeszcze 15 razy
gifski -q --no-sort --fps 10 -o pauza.gif $(cat lista.txt)
magick identify pauza.gif | wc -l                                    # 40
magick identify -format '%T ' pauza.gif | tr ' ' '\n' | tail -3      # 10 10 160
```

gifski łączy identyczne kolejne klatki w jedną z dłuższym opóźnieniem: zamiast 55 klatek plik ma 40, a ostatnia
wyświetla się 1,6 s (16 × 0,1 s); rozmiar nawet spadł (37 564 B). Tak robi się „zatrzymanie” na wyniku przed
ponowieniem pętli bez kosztu w bajtach. Lista z pliku wymaga `--no-sort` (inaczej sortowanie przestawiłoby
powtórzenia) i ścieżek bez spacji (`$(cat …)`).

## 6. Integracja z innymi programami serwera

- **`ffmpeg`** (9.0.2, to samo co `ffmpeg9`): dekodowanie dowolnego wideo, cięcie (`-ss`, `-t`), skalowanie,
  klatkaż, `-f yuv4mpegpipe -` do potoku, `drawtext` z `fontfile=` (napisy na klatkach przed GIF-em).
- **`magick`**: generowanie i obróbka klatek PNG, kontrola wyniku (`identify`, liczba klatek, `%T` opóźnienia,
  `-verbose` → `Iterations`), porównania klatek (`compare`).
- **`ffprobe`**: szybka kontrola GIF-a jednym poleceniem —
  `ffprobe -v error -count_frames -select_streams v:0 -show_entries stream=width,height,nb_read_frames:format=duration -of csv=p=0 anim.gif`
  dało `640,360,60` i `4.000000` (wymiary, liczba klatek, czas odtwarzania w sekundach).
- **`gifsicle`**: wycinanie klatek, zmiana opóźnień i łączenie gotowych GIF-ów — nie do ponownej kompresji
  wyniku gifski (przepis 11).
- **`avifenc`**, **`ffmpeg`** z `libwebp_anim`/`libx264`: lżejsze formaty animacji, gdy odbiorca je przyjmie.
- **Nagrania ekranu i rendery**: klatki z `blender`, `manim`, `melt` (sekwencja PNG) → gifski.
- `bramka` nie dotyczy (to nie narzędzie do kodu); GIF-y do README generuj skryptem w repozytorium.

## 7. Wydajność

| Pomiar (29.09.2026, load average ≈ 15–25) | Wynik |
|---|---|
| 60 klatek 640×360 z Y4M, `-Q 90` | 1,0 s, ok. 90 MB RAM |
| to samo, `--extra` | 1,65 s |
| 60 klatek 960×540 (`-W 1280`) | 1,84 s, 134 MB, CPU 739% |
| 12 klatek PNG 200×120 | 0,03–0,04 s |

- gifski sam używa wielu rdzeni (739% CPU w próbie) i nie ma opcji liczby wątków; na obciążonym serwerze
  uruchamiaj długie partie przez `nice -n 10`.
- Rozmiar pliku rośnie z liczbą klatek i powierzchnią — najtańsze oszczędności to niższy fps (12–15 zamiast
  25) i mniejsza szerokość, potem `--motion-quality`, na końcu `-Q`.
- Film zapisany jako `.y4m` zajmuje dziesiątki MB na sekundę — potok zamiast pliku.

## 8. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| Klatki w złej kolejności | `--no-sort` z globem powłoki (f1, f10, f2…) | bez `--no-sort` (sortowanie naturalne) albo nazwy z zerami (`f0001.png`) |
| GIF mniejszy niż źródło (800 px) | domyślny limit ok. 800×600 | `-W SZEROKOŚĆ` |
| Twarde, postrzępione krawędzie cieni | półprzezroczystość spłaszczona do pełnego krycia | `--matte KOLOR_TŁA` (przepis 6) |
| GIF odtwarza się bez końca / tylko raz | `--repeat` | `0` bez końca, `-1` raz, `N` = N powtórzeń |
| GIF za szybki/za wolny | `--fps` dla PNG to tempo, `--fast-forward` zmienia tylko opóźnienia | ustaw `--fps` zgodnie z zamierzonym tempem |
| Pasek postępu w logu skryptu | domyślny wypis postępu | `-q` |
| Po `gifsicle -O3` plik większy | ponowna kwantyzacja wyniku gifski | nie optymalizuj ponownie; zmień parametry gifski |
| Ogromny plik (MB na sekundę) | pełny ruch kadru, wysoki fps i rozdzielczość | niższy fps, `-W`, `--motion-quality`, albo MP4/WebP/AVIF |
| gifski nie czyta MP4 | wejście to tylko PNG albo Y4M | `ffmpeg … -f yuv4mpegpipe - \| gifski … -` |

## 9. Checklista

- [ ] Czy odbiorca naprawdę wymaga GIF-a? Jeśli nie — MP4, WebP albo AVIF.
- [ ] Źródło przycięte (`-ss`, `-t`) i przeskalowane w ffmpeg; ten sam fps w ffmpeg i gifski.
- [ ] Potok Y4M zamiast pliku `.y4m`; klatki PNG w `$TMPDIR`.
- [ ] Kolejność klatek sprawdzona (bez `--no-sort` albo jawna lista).
- [ ] `-W` ustawione świadomie (domyślnie limit ok. 800×600).
- [ ] Przezroczystość: `--matte` w kolorze tła docelowego.
- [ ] Rozmiar i jakość sprawdzone (`stat`, SSIM z przepisu 3), liczba klatek i czas (`identify`, `%T`).
- [ ] `--repeat` zgodny z zamiarem; `-q` w skryptach.

## 10. Ścieżka nauki

1. **Pierwszy GIF.** Przepis 1 na krótkim filmie: potok ffmpeg → gifski, kontrola liczby klatek i wymiarów.
2. **Klatki PNG.** Przepisy 4–5: kolejność klatek (z `--no-sort` i bez), pętla, `--bounce`; sprawdź opóźnienia
   `magick identify -format '%T'`.
3. **Rozmiar i jakość.** Przepisy 2–3: tabela rozmiarów dla własnego materiału i SSIM; znajdź najmniejszy
   plik z SSIM ≥ 0,9.
4. **Przezroczystość i kolor.** Przepisy 6 i 12: `--matte`, `--fixed-color` na klatkach z kanałem alfa.
5. **Czas i wymiary.** Przepisy 7–9: limit 800×600, `-W`, `--fast-forward`, wycinek z ffmpeg.
6. **Wybór formatu.** Przepis 11: ten sam klip jako GIF, WebP, AVIF, MP4; zapisz wnioski dla projektu
   (kiedy GIF, kiedy wideo) i skrypt generujący GIF do README.

## 11. Licencja

gifski — AGPL-3.0 w wersji open source albo licencja komercyjna autora (Kornel Lesiński); informacja z poprzedniej
wersji skilla — w katalogu programu jest tylko binarka, bez pliku licencji (niesprawdzone na serwerze).
Generowanie GIF-ów nie nakłada licencji na pliki wynikowe; warunki AGPL dotyczą modyfikowania
i rozpowszechniania samego programu.
