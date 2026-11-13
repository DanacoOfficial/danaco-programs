---
skill: magick
danaco-id: danaco-id-0976
program: magick
plik: references/encoders-and-metrics.md
temat: "Eksport do WebP, AVIF, JPEG XL i JPEG: dobór jakości miarą przy najmniejszym pliku"
---
# Kodery i miary: najmniejszy plik przy zadanej jakości

Kiedy czytać ten plik: wybierasz format i jakość eksportu. Zasada jedna: **nie ma uniwersalnie najlepszego formatu ani uniwersalnego „q80”; jest najmniejszy plik, który jeszcze przechodzi próg miary percepcyjnej, i ten jest inny dla każdego zdjęcia.**

## Procedura

```bash
bash $SKILL_DIR/scripts/dobierz-jakosc.sh wzor.png wyniki 80 "webp avif jxl jpg"        # SSIMULACRA2 >= 80
MIARA=butteraugli bash $SKILL_DIR/scripts/dobierz-jakosc.sh wzor.png wyniki 1.5          # butteraugli <= 1,5
```

Skrypt dla każdego formatu wykonuje wyszukiwanie binarne jakości (webp: `cwebp -sharp_yuv -m 6`, avif: `avifenc -s 6`, jxl: `cjxl -e 7`, jpg: `cjpegli`), dekoduje wynik do PNG, mierzy i zapisuje plik o najniższej jakości spełniającej próg. Kończy tabelą i wskazuje najmniejszy. Wzorzec ma być już przeskalowany i skadrowany: kodowanie nie zmienia wymiarów.

Wsad wielu szerokości i znacznik `<picture>`: `scripts/obrazy-www.sh` (webp, avif, jpg).

## Dwie miary, dwa pytania

| Miara | Odpowiada na | Skala | Kiedy |
|---|---|---|---|
| `ssimulacra2` | czy obraz jako całość wygląda jak wzorzec | 0–100, wyżej lepiej: ≥ 90 nieodróżnialny z bliska, 80 wysoka (zdjęcia na stronie), 70 dobra (miniatury, tła), < 60 artefakty | domyślny próg dla całego zdjęcia |
| `butteraugli` | największe lokalne odchylenie od wzorca | odległość, niżej lepiej: < 1 niewidoczne, 1–2 granica, > 2 widoczne | grafika z tekstem i logo, kontrola krawędzi; wskazuje miejsce błędu na mapie (`--distmap`) |

Obie przyjmują PNG (dekoduj AVIF i WebP przed pomiarem, skrypt to robi) i wymagają obrazów o tych samych wymiarach i wzorca podanego pierwszym argumentem. Butteraugli reaguje na pojedynczy zepsuty fragment, ssimulacra2 uśrednia: grafika z napisem może mieć ssimulacra2 89 przy butteraugli 4,7 (widoczne pierścienie wokół liter), więc dla tekstu mierz obiema.

Różnica surowości (zdjęcie 1000×671, 10.10.2026): próg `ssimulacra2 ≥ 80` dał pliki 49–82 kB; próg `butteraugli ≤ 1,0` 140–163 kB (WebP go w ogóle nie osiągnął do q98), a `butteraugli ≤ 2,0` 46–49 kB. Próg butteraugli 1,0 odpowiada więc jakości znacznie powyżej 80 punktów ssimulacra2. Nie zmieniaj miary po zobaczeniu wyniku: wybierz próg przed kodowaniem.

## Zmierzone: ranking formatów zależy od zdjęcia

Cztery zdjęcia z `zasoby/zdjecia/unsplash-lite/1920`, szerokość 1000 px, próg ssimulacra2 ≥ 80, rozmiar najmniejszego pliku:

| Zdjęcie | WebP | AVIF | JPEG XL | JPEG (jpegli) | Najmniejszy |
|---|---|---|---|---|---|
| 1000×1500, ciemne, miękkie | 651 kB | 635 kB | 532 kB | 667 kB | JXL |
| 1000×671, jasne | 82 kB | 61 kB | 49 kB | 64 kB | JXL |
| 1000×1500 | 324 kB | 274 kB | 296 kB | 337 kB | AVIF |
| 1000×1500, gładkie | 103 kB | 68 kB | 400 kB | 95 kB | AVIF |

Wnioski:

- **AVIF** wygrywa lub jest bliski wygranej prawie zawsze (−15 do −35% względem WebP); **WebP** i **JPEG (jpegli)** są w przybliżeniu równe.
- **JPEG XL** bywa najmniejszy (−20% do −40% wobec WebP), ale na obrazie gładkim z delikatnym ziarnem potrzebował q98 i dał plik sześciokrotnie większy od AVIF. Bez pomiaru nie wiadomo, który to przypadek.
- Przeglądarki: AVIF, WebP, JPEG wszędzie; JPEG XL nie jest wyświetlany w Chrome i Firefox bez flagi. JXL jest formatem archiwum i wymiany, nie publikacji WWW.
- Czas kodowania pojedynczego 1000×1500 px przy 4 wątkach: 6–12 s całego wyszukiwania (9 kroków binarnych) na format, więc wsad setek zdjęć kosztuje godziny; do wsadu wybierz jeden format z góry i ustaw jakość z próbki 10 zdjęć.

- Gdy tabela pokazuje „brak” przy formacie, ten koder nie osiągnął progu nawet przy q98 i wypada z wyboru. Zmierzone: zdjęcie 320×214 z drobnym kolorowym detalem (krople na szybie) dało WebP tylko 59 pkt przy q98 (próbkowanie barw 4:2:0), a JPEG (jpegli) 71 pkt przy q80 (16 kB). Próg jest cechą zdjęcia i formatu, więc „brak” to wynik, nie błąd skryptu.

## Ustawienia koderów, które mają znaczenie

| Koder | Ustawienie | Dlaczego |
|---|---|---|
| `cwebp` | `-sharp_yuv -m 6` | `-sharp_yuv` zachowuje drobne barwne detale przy 4:2:0; bez niego próg 80 bywa nieosiągalny nawet przy q95 |
| `avifenc` | `-s 6` (0 wolno, 10 szybko), `-j 4` | prędkość 6 to rozsądny kompromis; `-s 4` daje kilka procent mniej za dwukrotnie dłuższy czas |
| `cjxl` | `-q`, `-e 7`, `--num_threads=4` | `-d` (odległość) i `-q` wykluczają się; domyślne 32 wątki zajmują serwer |
| `cjpegli` | `-q` | JPEG o około 19% mniejszy niż libjpeg przy tej samej mierze; wynik jest standardowym JPEG |
| `magick -quality` | przy WebP/AVIF/JPEG | działa, lecz bez ustawień zaawansowanych; do ostatecznego pliku użyj kodera wprost |

## Bezstratnie

- **PNG:** `oxipng -o 4 --strip safe` albo `ect -9`; stratnie `pngquant --quality 70-90` i sprawdź miarą. Grafika płaska, zrzut ekranu i tekst: PNG albo WebP lossless (`cwebp -lossless -z 9`), nie JPEG.
- **JPEG do archiwum:** `cjxl wej.jpg wyj.jxl --lossless_jpeg=1` (około −13…−20%, odtwarzalny co do bitu: `djxl` i `cmp`). `magick` tego nie robi (przekodowuje piksele).
- Do krótkiego porównania czasu i rozmiaru wielu ustawień jednego kodera: `benchmark_xl` (patrz skill `cjxl`).

## Typowe pułapki miar

- Wzorzec zdekodowany z JPEG o tej samej siatce bloków zaniża odległość: wzorcem ma być obraz przed kompresją stratną (PNG po skalowaniu).
- Miary dają wynik tylko dla obrazów o tych samych wymiarach. Kodowanie po skalowaniu mierz względem skalowanego wzorca, nie oryginału.
- Obraz z alfą spłaszcz (`-alpha off` albo tło) przed pomiarem; `dobierz-jakosc.sh` robi to i dlatego nie nadaje się do mierzenia przezroczystości.
- Próg 80 na zdjęciu bardzo szczegółowym (liście, tkaniny) kosztuje 2–3 razy więcej bajtów niż na gładkim; dla takich zdjęć rozważ 70 i oceń oko.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `magick` · danaco-id-0976 · plik `references/encoders-and-metrics.md`
