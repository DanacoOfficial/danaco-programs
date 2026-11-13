---
skill: magick
danaco-id: danaco-id-0976
program: magick
plik: references/common-agent-mistakes.md
temat: "Czego agent zwykle nie robi albo robi źle przy obrazach i jak to naprawić"
---
# Błędy typowe agenta przy obrazach

Kiedy czytać ten plik: przed oddaniem wyniku oraz zawsze, gdy wynik „wygląda poprawnie” na podstawie samego polecenia, którego nie obejrzano.

| # | Błąd | Dlaczego szkodzi | Naprawa |
|---|---|---|---|
| 1 | oddaje obraz, **którego nie obejrzał** | polecenie zakończone kodem 0 mówi o składni, nie o obrazie: obrócone, ucięte, pusty gradient, nieczytelny napis | `Read` na PNG albo arkuszu przed każdym „gotowe” |
| 2 | **`-strip` przed `-auto-orient`** (albo bez niego) | zdjęcie z telefonu leży na boku w przeglądarce, która nie czyta EXIF | `-auto-orient -strip` zawsze w tej kolejności |
| 3 | **jakość z pamięci** (`-quality 80` wszędzie) | „80” znaczy co innego w każdym koderze i na każdym zdjęciu: jedno ma 40 kB zapasu, drugie widoczne bloki | `dobierz-jakosc.sh` z progiem miary; w raporcie liczba miary, nie „q80” |
| 4 | **ten sam format dla każdego zdjęcia** | ranking WebP/AVIF/JXL zmienia się ze zdjęciem (czasem JXL −40%, czasem 6× większy) | pomiar na próbce 3–5 zdjęć (`encoders-and-metrics.md`) |
| 5 | **skalowanie w sRGB, bez wyostrzenia** | drobne jasne detale ciemnieją (128 zamiast 188 w teście szachownicy), miniatura jest miękka | `-colorspace RGB -filter Lanczos -resize … -colorspace sRGB -unsharp 0x0.75+0.6+0.008` |
| 6 | **powiększa małe obrazy** (`800x600` bez `>`) | więcej pikseli bez informacji, większy plik, miękki wynik | `'800x600>'` w apostrofach |
| 7 | **kadr środkowy domyślnie** (`-gravity center -extent`) | ucięta twarz, produkt na brzegu, punkt w środku kadru | `kadruj-trojpodzial.sh` z punktem; oglądaj wynik |
| 8 | **CMYK przez `-colorspace CMYK`** | barwy bez modelu farby; TAC poza limitem; druk wychodzi inny niż podgląd | profile ICC, zamiar renderowania, symulacja (`color-and-print.md`) |
| 9 | **tekst na zdjęciu bez pomiaru kontrastu** | napis czytelny „średnio”, a nad chmurą niewidoczny | gradient pod tekstem, kontrast w najgorszym miejscu ≥ 4,5:1 |
| 10 | **krój bez polskich znaków** | kwadraty albo litery z innego kroju zamiast ą ę ł | próbka `Zażółć gęślą jaźń` i oglądanie przed wsadem |
| 11 | **`mogrify` bez `-path`** | nadpisane oryginały, bez odwrotu | wyjście zawsze do osobnego katalogu; w zleceniu „zachowaj oryginały” sprawdź, że licznik wejść się nie zmienił |
| 12 | **pośrednie pliki w JPEG** | każdy zapis to kolejna strata, widoczna po 3–4 przebiegach | PNG albo TIFF w pośrednich, JPEG tylko na końcu |
| 13 | **PNG 16 bit** po operacjach | plik 2× większy bez zysku dla ekranu | `-depth 8` |
| 14 | **raportuje bez liczb** („przetworzono zdjęcia”) | nie ma jak sprawdzić ani porównać | liczba wejść i wyjść, wymiary, rozmiary, miara, czas |
| 15 | **wsad pętlą `for` na tysiącach plików** | godziny zamiast minut | `xargs -P` z `OMP_NUM_THREADS=1` albo `vips` (`batches-and-timing.md`) |
| 16 | **JPEG XL na stronie WWW** | Chrome i Firefox go nie wyświetlają | AVIF/WebP/JPEG; JXL do archiwum |
| 17 | **miara na nieprzeskalowanym wzorcu albo na AVIF jako wejściu** | `Could not decode`, albo wynik porównuje różne wymiary | wzorzec PNG po skalowaniu, wariant dekodowany do PNG (skrypt to robi) |
| 18 | **zmienia próg po zobaczeniu wyniku** | próg dobrany do rezultatu przestaje cokolwiek mierzyć | próg przed kodowaniem, zapisany w poleceniu |
| 19 | **czyści GPS tylko z oryginału** | kopie robocze i wersje zachowują współrzędne | `-strip` na wyjściu, `kontrola-obrazu.sh` na plikach oddawanych |
| 20 | **używa `convert`** | polecenie nie istnieje w `bin/` | zawsze `magick …` |

## Słaby i dobry wynik: ten sam obraz

Zlecenie: „zdjęcie do artykułu, 800 px, z podpisem”.

Słabo: `magick foto.jpg -resize 800 -quality 80 -fill white -annotate +10+10 'Podpis' wy.jpg`. Zdjęcie z telefonu leży na boku (brak `-auto-orient`), `-resize 800` ustawia szerokość 800 i bez `>` powiększy także obraz mniejszy, napis ma 12 pt i jest biały na białym niebie, krój nie ma „ł”, wynik nieobejrzany.

Dobrze: `-auto-orient`, skalowanie liniowe z `'800x>'`, napis przez `nakladki.sh napis` (gradient, cień, 5% szerokości), próbka polskich znaków obejrzana, `dobierz-jakosc.sh` na JPEG/WebP z progiem 80, `kontrola-obrazu.sh`, a w odpowiedzi: plik, wymiary, rozmiar, miara, uwaga o kontraście napisu.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `magick` · danaco-id-0976 · plik `references/common-agent-mistakes.md`
