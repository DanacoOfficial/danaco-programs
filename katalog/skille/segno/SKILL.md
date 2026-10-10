---
name: segno
description: "Tworzy kody QR i Micro QR do SVG, PDF, EPS i PNG (Segno 1.6.6, czysty Python) z osobnym kolorem każdej warstwy symbolu: moduły danych, wzorce pozycjonujące, tło, margines. Daje też gotowe treści specjalne przez API Pythona: sieć Wi-Fi, wizytówkę MeCard i vCard, przelew EPC, wiele kodów wsadowo bez uruchamiania procesu na każdy. Używaj zawsze, gdy potrzebny jest wektorowy kod QR do druku (PDF lub EPS dla drukarni), kod w dwóch kolorach marki bez logo, Micro QR na małą etykietę, kod Wi-Fi dla gości albo setki kodów z listy w skrypcie, także gdy użytkownik nie wymienia segno. Logo w środku i zaokrąglone moduły robi qr-marka, zwykły czarno-biały kod w terminalu qrencode, kody kreskowe EAN i DataMatrix zint."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (nakładka /danaco-nexus/danaco-programs/bin/segno, środowisko Pythona /danaco-nexus/danaco-programs/grafika/segno/srodowisko); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0608
  program: segno
  dziedzina: grafika
  plik: SKILL.md
  wersja-programu: "1.6.6"
---

# segno — kody QR i Micro QR z kontrolą kolorów warstw

`segno` generuje standardowe kody QR (wersje 1–40) i Micro QR (M1–M4) zgodne z ISO/IEC 18004.
Każdą warstwę symbolu kolorujesz osobno, a format wyniku wynika z rozszerzenia `-o`
(`.svg`, `.png`, `.pdf`, `.eps`, `.txt`). Ten sam pakiet ma API Pythona z gotowymi treściami
(Wi-Fi, MeCard, vCard, EPC), więc wsad setek kodów działa w jednym procesie.

## Kiedy sięgać, a kiedy po sąsiada

| Zadanie | Narzędzie |
|---|---|
| wektorowy QR do drukarni (PDF, EPS), kolory marki na warstwach, Micro QR | **segno** |
| kod Wi-Fi, wizytówka MeCard/vCard, przelew EPC, wsad z listy w Pythonie | **segno** (API) |
| logo w środku kodu, zaokrąglone moduły i narożniki, gradient | `qr-marka` |
| zwykły czarno-biały kod, podgląd w terminalu, treść z pliku `-r` | `qrencode` |
| EAN-13, Code 128, DataMatrix, GS1, kody pocztowe | `zint` |
| odczyt i kontrola gotowego kodu | `zbarimg` |

`segno` nie wkleja logo i nie zaokrągla modułów: to generator symbolu z kontrolą koloru warstw,
nie kreator kodów artystycznych.

## Najważniejsze opcje

`segno TREŚĆ [opcje] -o plik.svg|png|pdf|eps`

| Opcja | Znaczenie |
|---|---|
| `-s`, `--scale N` | rozmiar modułu; domyślnie 1, więc PNG ma 29×29 px — zawsze podawaj |
| `-e`, `--error L|M|Q|H` | korekcja (domyślnie L, ale podnoszona automatycznie, gdy wersja na to pozwala; `--no-error-boost` wyłącza) |
| `--micro` | dopuszcza Micro QR dla krótkiej treści |
| `-b`, `--border N` | szerokość marginesu w modułach (domyślnie 4, Micro QR 2) |
| `--dark`, `--light` | kolor modułów ciemnych i jasnych (tła); `transparent` dla przezroczystości |
| `--finder-dark`, `--data-dark`, `--align-dark`, `--timing-dark`, `--quiet-zone` | kolor wybranej warstwy; `--quiet-zone` to **kolor** marginesu, nie szerokość |
| `--dpi N` | DPI zapisane w PNG |
| `--title`, `--desc`, `--no-size`, `--no-xmldecl`, `--svgclass` | SVG do osadzenia w HTML |
| `-v`, `--version N` | **wersja symbolu** (1–40, M1–M4), nie wersja programu |
| `-V`, `--ver` | wersja programu |
| `--seq --symbol-count N` | treść podzielona na N symboli (Structured Append) |

## Przepisy

### 1. Kod w dwóch kolorach marki do SVG

Wzorce pozycjonujące (trzy duże kwadraty) dostają kolor ciemny, moduły danych kolor marki.
Czytnik szuka najpierw wzorców, więc ich wysoki kontrast ratuje odczyt jaśniejszego środka.

```bash przepis
segno 'https://danaco.pl' --dark '#7C5CFF' --finder-dark '#0B0D14' --scale 10 -o qr-marka.svg
grep -o 'stroke="#[0-9a-f]*"' qr-marka.svg | sort -u | tr '\n' ' '; echo
grep -o 'width="[0-9]*"' qr-marka.svg
# oczekiwane: stroke="#0b0d14" stroke="#7c5cff"
# oczekiwane: width="290"
```

Kolory w SVG trafiają małymi literami. Szerokość 290 = (21 modułów + 2×4 marginesu) × 10.

### 2. PNG do ekranu z kontrolą odczytu

```bash przepis
segno 'https://danaco.pl/oferta' --dark '#1a2b6d' --scale 8 --dpi 300 -o qr.png
magick identify -format '%wx%h\n' qr.png
zbarimg -q --raw qr.png
# oczekiwane: 264x264
# oczekiwane: https://danaco.pl/oferta
```

Bez `--scale` PNG ma rozmiar w modułach (np. 33×33 px) i rozmywa się po powiększeniu w HTML.

### 3. Micro QR na małą etykietę

```bash przepis
segno --micro 12345 --scale 5 -o micro.png
segno 12345 --scale 5 -o zwykly.png
echo "micro $(magick identify -format '%w' micro.png) px, zwykły $(magick identify -format '%w' zwykly.png) px"
# oczekiwane: micro 75 px, zwykły 145 px
```

Micro QR ma jeden wzorzec pozycjonujący i margines 2 moduły, więc zajmuje kilka razy mniej
miejsca. Starsze aplikacje aparatu w telefonach go nie czytają, a `zbarimg` 0.23 także nie —
stosuj tylko tam, gdzie czytnik jest znany (skaner magazynowy, linia produkcyjna).
Pisz `--micro` w pełnym brzmieniu: `-m` to `--mode` i kończy się błędem `invalid choice`.

### 4. Wi-Fi i wizytówka z API Pythona

Interpreter z biblioteką: `/danaco-nexus/danaco-programs/grafika/segno/srodowisko/bin/python`.
Funkcje z `segno.helpers` składają treść w formacie rozumianym przez aparaty telefonów, więc nie
trzeba ręcznie uciekać średników i dwukropków.

```bash przepis
P=/danaco-nexus/danaco-programs/grafika/segno/srodowisko/bin/python
"$P" -c "
from segno import helpers
helpers.make_wifi(ssid='Biuro', password='tajne123', security='WPA').save('wifi.png', scale=6)
helpers.make_mecard(name='Kowalski;Jan', phone='+48123456789', email='jan@example.pl').save('jan.png', scale=6)
"
zbarimg -q --raw wifi.png jan.png
# oczekiwane: WIFI:T:WPA;S:Biuro;P:tajne123;;
# oczekiwane: MECARD:N:Kowalski\;Jan;TEL:+48123456789
```

`helpers.make_vcard(...)` daje pełną vCard 3.0 (więcej pól, większy symbol), a
`helpers.make_epc_qr(name, iban, amount, text)` przelew w standardzie EPC — rozumieją go aplikacje
banków dla przelewów SEPA w euro; polskie aplikacje bankowe dla przelewów w złotych używają
innego formatu (rekomendacja ZBP), więc EPC nie zastępuje kodu na polskiej fakturze.

### 5. Wsad kodów z listy w jednym procesie i PDF dla drukarni

Jedno wywołanie polecenia trwa około 0,1 s (start Pythona); w pętli API tysiąc kodów powstaje
w kilka sekund. Do drukarni zapisuj PDF albo EPS — wektor, ostry w każdym rozmiarze.

```bash przepis
printf 'A001\nA002\nA003\n' > produkty.txt
P=/danaco-nexus/danaco-programs/grafika/segno/srodowisko/bin/python
"$P" -c "
import segno
for kod in open('produkty.txt').read().split():
    segno.make('https://danaco.pl/p/' + kod, error='m', micro=False).save(kod + '.pdf', scale=10, dark='#0B0D14')
"
head -c 5 A003.pdf; echo; ls *.pdf | wc -l
# oczekiwane: %PDF-
# oczekiwane: 3
```

`micro=False` jest ważne w API: `segno.make` dla krótkiej treści sam wybiera Micro QR.

## Pułapki

- `--version` i `-v` ustawiają wersję symbolu; zbyt mała wersja kończy się `The provided data does
  not fit into version "1"`. Wersję programu pokazuje `--ver`.
- `--quiet-zone 5` kończy się `ValueError: Unsupported color "5"` — szerokość marginesu to `--border`.
- `segno.make()` w Pythonie zwraca Micro QR dla krótkich danych (np. `12345` → M2); w poleceniu
  domyślnie `--no-micro`. W API podawaj `micro=False`, gdy czytnik jest nieznany.
- Korekcja domyślna L bywa podnoszona automatycznie do M albo Q (gdy mieści się w tej samej wersji);
  do kodu, na który później nakładasz grafikę, podaj jawnie `--error H`.
- Jasne kolory modułów na bieli (np. `#C4B5FD`) `zbarimg` jeszcze odczyta, a słabszy aparat telefonu
  w złym świetle już nie. Trzymaj kontrast modułów do tła co najmniej 4,5:1 i sprawdź wydruk telefonem.
- Kod odwrócony (jasne moduły na ciemnym tle) wielu czytników nie odczyta; na ciemnym materiale
  daj ciemny kod na jasnej plakietce.
- PNG zapisuje się z paletą (`Palette`, `graya` przy przezroczystości) — do składu z innymi warstwami
  przekonwertuj `magick qr.png PNG32:qr32.png`.
- Polskie znaki koduje sam (UTF-8 albo ISO-8859-2 dobrane automatycznie); `--encoding` ustawiaj tylko
  na żądanie konkretnego czytnika.

## Miejsce w materiałach marki

Kolory warstw bierz z palety marki (plik marki `_brand.yml`, tokeny), a kontrast sprawdzaj przed
wysłaniem do druku. Kod z logo i zaokrąglonymi modułami rób w `qr-marka`, nie przez ręczne
nakładanie logo na wynik `segno` — `qr-marka` rezerwuje miejsce na logo i wymusza korekcję H.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `segno` · danaco-id-0608 · plik `SKILL.md`
