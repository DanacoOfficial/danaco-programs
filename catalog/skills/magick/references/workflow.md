---
skill: magick
danaco-id: danaco-id-0976
program: magick
plik: references/workflow.md
temat: "Od zlecenia obrazowego do pliku oddanego: kolejność kroków i decyzje"
---
# Przepływ pracy: od zlecenia do pliku

Kiedy czytać ten plik: na początku każdego zadania obrazowego, zanim napiszesz pierwsze polecenie. Zadanie „przygotuj zdjęcie” ma kilka różnych wyników końcowych i każdy wymaga innej kolejności.

## Krok 0: ustal, gdzie obraz trafi

| Cel | Piksele | Kolor | Format końcowy | Miara |
|---|---|---|---|---|
| strona WWW | szerokości 480/960/1600 (`srcset`) | sRGB | AVIF, WebP, JPEG | SSIMULACRA2 ≥ 80 (tło 70) |
| social media | dokładnie jak w tabeli `composition-and-social.md` | sRGB | JPEG q 85–90 albo PNG | oko + kontrast tekstu |
| druk | 300 dpi × rozmiar w calach + spad | CMYK z profilem papieru | TIFF, PDF/X | TAC, oko na symulacji wydruku |
| archiwum | pełna rozdzielczość | oryginalny profil | JPEG XL `-d 0` albo przepakowany JPEG | porównanie bitowe |
| arkusz do przeglądu | 300–520 px na pole | sRGB | PNG | oko |

Bez tej tabeli agent skaluje „na oko” i oddaje obraz 4000 px na stronę albo sRGB do drukarni.

## Kolejność operacji (nie zmieniaj bez powodu)

1. `-auto-orient`: obracaj piksele, zanim cokolwiek zmierzysz albo wytniesz. Kadr liczony na obrazie leżącym na boku wycina z niego pasek zamiast głowy.
2. Przestrzeń barw: wejście P3, Adobe RGB, CMYK zamień na sRGB profilem (`-profile sRGB.icc`), zanim zaczniesz skalować.
3. Kadr (`scripts/kadruj-trojpodzial.sh` albo ręcznie): przycinaj w pełnej rozdzielczości, skaluj po kadrze. Odwrotnie tracisz piksele, których potrzebujesz.
4. Skalowanie w świetle liniowym z filtrem Lanczos, potem lekkie wyostrzenie (`scaling-and-sharpness.md`).
5. Nakładki (tekst, logo, znak wodny, ramka) na już przeskalowanym obrazie: tekst skalowany razem ze zdjęciem rozmywa się.
6. Zapis: koder i jakość dobrane miarą (`scripts/dobierz-jakosc.sh`), nie liczbą z pamięci.
7. Oko: arkusz porównawczy i `Read` na PNG (`contact-sheets-and-visual-review.md`), zanim ogłosisz wynik.
8. Kontrola pliku (`scripts/kontrola-obrazu.sh`): profil, orientacja, GPS, prześwietlenia.

## Decyzje, które agent podejmuje źle

| Pytanie | Dobra odpowiedź |
|---|---|
| jedno polecenie czy kilka? | jedno polecenie `magick` na krok logiczny; pośrednie pliki tylko w bezstratnym PNG albo TIFF, nigdy w JPEG (każdy zapis JPEG to kolejna strata) |
| ile plików? | do kilkunastu: pętla `for`; setki: `scripts/wsad-z-pomiarem.sh`; tysiące albo obrazy powyżej 100 Mpx: `vips` |
| który koder? | `magick` kompozytuje i skaluje; plik wynikowy najmniejszy da `cwebp`, `avifenc`, `cjxl`, `cjpegli` (zob. `encoders-and-metrics.md`) |
| czy pokazać użytkownikowi? | zawsze po obejrzeniu samemu; w odpowiedzi podaj liczby (wymiary, rozmiar, miara) i ścieżkę pliku |

## Czego nie robić

- Nie powiększaj małych obrazów i nie nazywaj tego poprawą jakości. Wejście 640 px do `srcset` 1600 px to 6,25 raza więcej pikseli bez jednej nowej informacji. Do powiększania służy `realesrgan`, a wynik oceniasz okiem, bo sieć dorysowuje fakturę.
- Nie nadpisuj oryginałów (`mogrify` bez `-path`). Wynik zawsze do osobnego katalogu.
- Nie raportuj „przetworzone” bez liczby plików wejściowych i wyjściowych.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `magick` · danaco-id-0976 · plik `references/workflow.md`
