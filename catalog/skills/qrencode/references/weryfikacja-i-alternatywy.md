---
skill: qrencode
danaco-id: danaco-id-0603
program: qrencode
plik: references/weryfikacja-i-alternatywy.md
temat: "Weryfikacja kodu QR odczytem zbarimg, nakładanie na tło, alternatywne generatory qr-marka segno zint, błędy i lista kontrolna przed drukiem"
---

# Weryfikacja kodu i alternatywne generatory

## Kiedy czytać ten plik

Czytaj go, gdy chcesz potwierdzić, że wygenerowany kod zawiera właściwą treść, gdy potrzebujesz kodu w kolorach marki z logo, kodu wektorowego z osobnym kolorem wzorców albo
kodów kreskowych (EAN, DataMatrix), gdy kod nakładasz na materiał lub gdy diagnozujesz nieskanowalny kod. Opcje opisuje `references/opcje-i-druk.md`.

## Weryfikacja odczytem

Najpewniejszy dowód, że treść zakodowała się poprawnie, to odczyt kodu:

```bash
qrencode -o kod.png "https://danaco-group.pl/oferta"
zbarimg --raw -q kod.png
```

Opcje `--raw` i `-q` dają surową treść i cichą pracę. `zbarimg` (ZBar 0.23) kończy się kodem wyjścia różnym od zera, gdy niczego nie odczytał (kod 4), więc nadaje się na kontrolę w skrypcie.
Zawsze porównuj odczyt z zakodowaną treścią. Wyjątek: Micro QR nie jest czytany przez `zbarimg`, więc sprawdź go telefonem.

## Kod na kolorowym tle materiału

```bash
qrencode -s 8 -t PNG32 --background=FFFFFF00 -o q.png "https://danaco-group.pl"
magick -size 400x400 xc:'#F5F3FF' tlo.png
magick tlo.png q.png -gravity center -composite zlozone.png
zbarimg --raw -q zlozone.png
```

Przezroczysty kod nałożony na jasne tło zachował skanowalność (potwierdzone odczytem po kompozycji). Tło pod modułami musi być jasne; na ciemnym tle daj jasną "poduszkę" pod ciemny kod. Kod
odwrócony (jasny na ciemnym) jest niebezpieczny: `zbarimg` nie daje odczytu, a część skanerów telefonów też go nie obsługuje.

## Kiedy qrencode nie wystarcza

| Potrzeba | Narzędzie | Uwagi |
|---|---|---|
| kod w kolorach marki z logo w środku | `qr-marka` | `qrencode` daje tylko jednolity kolor planu i tła |
| QR wektorowy z osobnym kolorem wzorców pozycjonujących | `segno` | SVG z klasami CSS, efekt "oczu" w kolorze marki |
| kody kreskowe 1D (EAN-13, Code 128), DataMatrix, PDF417 | `zint` | `qrencode` generuje wyłącznie QR i Micro QR |
| odczyt kodu z obrazu | `zbarimg` | `qrencode` nie dekoduje |
| odczyt w skrypcie Pythona | `python-formaty` (zxing-cpp) | zamiast wywołania zewnętrznego |

Przykłady zweryfikowane odczytem:

```bash
segno "https://danaco-group.pl" --scale 6 --dark '#2D3436' --finder-dark '#6C5CE7' -o seg.png
zint -b QRCODE -d "https://danaco-group.pl" -o zint_qr.png
```

Oba dają skanowalny kod. `zint` obsługuje dziesiątki symbolik poza QR (typ wskazuje opcja `-b`). `qrencode` zostaw dla prostych, szybkich, jednokolorowych kodów.

## Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| plik `.svg` nie otwiera się jako SVG | brak `-t SVG`, zapisany PNG | podaj `-t SVG` |
| kod nieskanowalny mimo poprawnego wyglądu | `-m 0` lub słaby kontrast | przywróć `-m 4`, ciemny plan na jasnym tle |
| kod zbyt gęsty z daleka | długa treść, mały moduł | skróć link, zwiększ `-s` |
| adres z `&` lub `#` obcięty | powłoka zinterpretowała znaki | użyj `-r` albo standardowego wejścia |
| `zbarimg` nic nie odczytał | kod uszkodzony, zbyt niski kontrast lub rozdzielczość | sprawdź `identify`, podnieś `-s` i kontrast |
| logo w kodzie niemożliwe | `qrencode` nie wstawia logo | `qr-marka` |
| potrzebny EAN lub DataMatrix | `qrencode` robi tylko QR | `zint` |
| kolor marki znika na wydruku | zbyt mały kontrast jasnościowy | test telefonem na próbce |

## Lista kontrolna przed drukiem lub publikacją

1. Format wybrany świadomie przez `-t`.
2. Poziom korekcji dobrany do zastosowania (`L` lub `M` papier, `Q` lub `H` opakowanie i logo).
3. Margines co najmniej domyślny albo własna "quiet zone" w kompozycji.
4. Do druku `-d 300` i `-s` policzone pod rozmiar fizyczny.
5. Adresy ze znakami specjalnymi podane przez `-r` lub standardowe wejście.
6. SVG przepuszczony przez `svgo`.
7. Odczyt `zbarimg --raw -q` zwraca dokładnie zakodowaną treść.
8. Kolory marki sprawdzone telefonem na próbce.
9. Wynik w katalogu projektu, próby w `$TMPDIR`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `qrencode` · danaco-id-0603 · plik `references/weryfikacja-i-alternatywy.md`
