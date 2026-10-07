---
name: qrencode
description: "Generowanie kodów QR (także Micro QR) z tekstu, adresu URL albo danych do PNG, SVG, EPS lub podglądu w terminalu (ANSI/UTF8/ASCII), z kontrolą wielkości modułu, DPI, poziomu korekcji błędów, marginesu i koloru. Sięgaj po ten skill, gdy materiał (ulotka, wizytówka, opakowanie, plakat, strona, prezentacja) ma zawierać kod QR prowadzący do adresu/tekstu. Wyzwalacze: „kod QR z adresu do PNG/SVG\", „QR na wizytówkę\", „QR do Wi-Fi\", „podgląd QR w terminalu\", „odczytaj/zweryfikuj kod QR\". Odczyt kodów robi `zbarimg` (dostępny na serwerze); kody kolorowe z logo — `qr-marka`; QR wektorowy z osobnym kolorem wzorców — `segno`; kody 1D (EAN) i DataMatrix — `zint`."
---

# qrencode — generowanie kodów QR (PNG/SVG/EPS/terminal)

## 1. Do czego służy i kiedy sięgać, a kiedy NIE

`qrencode` koduje dowolny tekst (URL, numer telefonu, vCard, dane Wi-Fi, tekst) jako kod QR
i zapisuje go jako obraz gotowy do wstawienia w materiał albo druk. Wersja na serwerze Danaco:
**4.1.1** (`qrencode --version`), pakiet systemowy `/usr/bin/qrencode`. Zastosowania:

- Kod QR na materiał drukowany (ulotka, wizytówka, opakowanie) prowadzący na stronę/landing.
- Kod QR w prezentacji/PDF do szybkiego przejścia widza na stronę z telefonu.
- Kod QR jako element identyfikacji wizualnej (link do portfolio, wydarzenia).
- Generowanie wsadowe (unikalny kod na produkt/zaproszenie) skryptem w pętli.
- Szybki podgląd kodu wprost w terminalu (`-t UTF8`/`-t ANSI`), bez otwierania pliku.

### Kiedy NIE używać i czym zastąpić — wszystko dostępne na serwerze

- **Kod QR w kolorach marki, z logo w środku** — użyj `qr-marka` (`/danaco/programy/bin/qr-marka`),
  dedykowanego narzędzia; `qrencode` daje tylko jednolity kolor pierwszego planu i tła.
- **QR wektorowy z osobnym kolorem wzorców pozycjonujących** — `segno`
  (`/danaco/programy/bin/segno`), bardziej elastyczny generator (SVG z klasami CSS).
- **Kody kreskowe 1D (EAN-13, Code128), DataMatrix, PDF417** — `zint` (`/usr/bin/zint`);
  `qrencode` generuje WYŁĄCZNIE QR/Micro QR (2D).
- **Odczyt/dekodowanie istniejącego kodu** — `zbarimg` (`/danaco/programy/bin/zbarimg`, ZBar 0.23) czyta QR
  i kody kreskowe z obrazu (przepis 12). `qrencode` sam nie dekoduje.
- **Bardzo duża ilość danych binarnych** — kod QR ma twardy limit pojemności (~3 KB przy
  najniższej korekcji); dla większych danych zakoduj LINK do zasobu, nie same dane.

## 2. Ścieżki na serwerze

| Element | Ścieżka | Uwaga |
|---|---|---|
| `qrencode` | `/usr/bin/qrencode` | pakiet systemowy, bez nakładki; wersja 4.1.1 |
| Dekoder | `/danaco/programy/bin/zbarimg` | ZBar 0.23; odczyt QR i kodów kreskowych |
| Alternatywy | `/danaco/programy/bin/qr-marka`, `/danaco/programy/bin/segno`, `/usr/bin/zint` | patrz sekcja 1 |
| Rejestr | `/danaco/programy/katalog/rejestr/grafika.json` | dział `grafika` |

Format wyjścia wybiera `-t`, NIE rozszerzenie pliku w `-o` (patrz sekcja 8). Wołaj `qrencode`
z PATH (`. /danaco/programy/katalog/sciezki.sh` zapewnia obecność `segno`/`qr-marka`).

## 3. Pliki tymczasowe i pamięć podręczna

`qrencode` jest bezstanowy — nie ma pamięci podręcznej ani plików konfiguracyjnych, tworzy tylko
plik wskazany `-o` (albo pisze na stdout przy `-o -`). Dyscyplina katalogów:

- **Wynik generowania kieruj do katalogu projektu** (grafiki/materiału), a próby i wsadowe
  eksperymenty do **`$TMPDIR` = `/danaco/cache/konta/admin/tmp`**. NIGDY nie zapisuj do `~`
  (od 29.09.2026 `~` jest 0750 — `Permission denied` przy zakładaniu pliku) ani do
  `/danaco/programy`.
- Generowanie wsadowe (tysiące kodów) rób w podkatalogu `$TMPDIR`, a gotowy komplet przenieś do
  projektu — nie zaśmiecaj katalogu roboczego setkami plików `.png`.
- `-o -` (stdout) pozwala potokować wynik do innego narzędzia bez pliku pośredniego
  (np. `qrencode -t PNG -o - "x" | magick - ...`).

## 4. Przegląd opcji istotnych w praktyce

```
qrencode [OPCJE] -o PLIK "TREŚĆ"
echo -n "TREŚĆ" | qrencode [OPCJE] -o PLIK -      # treść ze stdin
qrencode -r plik_z_trescia.txt [OPCJE] -o PLIK    # treść z pliku (bezpieczne dla znaków specjalnych)
```

| Flaga | Działanie |
|---|---|
| `-o PLIK` | plik wyjściowy; `-` = stdout. Rozszerzenie NIE decyduje o formacie — decyduje `-t` |
| `-t FORMAT` | `PNG` (domyślny), `PNG32`, `SVG`, `EPS`, `XPM`, oraz terminalowe: `ANSI`, `ANSI256`, `ASCII`, `ASCIIi`, `UTF8`, `UTF8i`, `ANSIUTF8` |
| `-s N` | rozmiar pojedynczego modułu w pikselach (domyślnie **3**) |
| `-l {L,M,Q,H}` | poziom korekcji błędów; **domyślnie `L`** (7%). `M` 15%, `Q` 25%, `H` 30% |
| `-m N` | margines („quiet zone") w modułach (domyślnie **4**, dla Micro QR 2) — patrz sekcja 8 |
| `-d N` | DPI zapisywane w PNG (domyślnie 72) — istotne dla druku (przepis 4) |
| `-v N` | minimalna wersja symbolu (rozmiar siatki 1–40); domyślnie auto |
| `-r PLIK` | czyta treść z pliku — omija pułapki cytowania znaków specjalnych w powłoce |
| `--foreground=RRGGBB` / `--background=RRGGBB` | kolor modułów/tła (hex bez `#`) |
| `-S` | symbole strukturalne (dane rozbite na kilka kodów; wymaga `-v`) |
| `-8` | całość w trybie 8-bitowym (binarnym) |
| `-M` | tryb Micro QR (mniejszy symbol dla krótkich danych) |

**Domyślny poziom korekcji to `L`** (najmniejszy, najmniej gęsty kod) — to zweryfikowana korekta:
`--help` podaje `default=L`. Rejestr pokazuje przykład z jawnym `-l M`. Dla druku na materiale
podatnym na uszkodzenie albo z logo w środku podnieś do `Q`/`H`.

## 5. Przepisy krok po kroku (przetestowane na serwerze)

Przed pracą: `. /etc/profile.d/51-danaco-cache.sh; . /danaco/programy/katalog/sciezki.sh;
export TMPDIR=/danaco/cache/konta/admin/tmp`. Próby: `$TMPDIR/qrencode/`.

### Przepis 1 — podstawowy kod QR do PNG — ZWERYFIKOWANE
```bash
qrencode -o kod.png "https://danaco-group.pl/oferta"
```
Rozmiar automatycznie dobrany do długości treści i domyślnego modułu (`-s 3`, poziom `L`).
Generowanie w ~1–2 ms.

### Przepis 2 — SVG (skalowalny) i obowiązkowa optymalizacja `svgo` — ZWERYFIKOWANE
```bash
qrencode -t SVG -o kod.svg "https://danaco-group.pl/oferta"   # ~19 256 B
svgo kod.svg -o kod.min.svg                                    # -> ~4 322 B (-77%)
```
Surowy SVG z `qrencode` jest nadmiarowy (każdy moduł jako osobny `<rect>`); zweryfikowano
redukcję 19 256 → 4 322 B. Zawsze przepuszczaj przez `svgo` przed publikacją na stronie.

### Przepis 3 — większy moduł do druku — ZWERYFIKOWANE
```bash
qrencode -s 10 -o kod_duzy.png "https://danaco-group.pl/oferta"   # 10x moduł
```
Rozmiar obrazu rośnie proporcjonalnie do `-s`. Dla druku licz: przy 300 DPI kod 3×3 cm
potrzebuje ~350×350 px — dobierz `-s`, by finalny wymiar w pikselach odpowiadał centymetrom.

### Przepis 4 — DPI zapisany w PNG (druk) — ZWERYFIKOWANE
```bash
qrencode -d 300 -s 10 -o dpi300.png "https://danaco-group.pl/oferta"
identify -format 'dpi=%x\n' dpi300.png     # 118.11 px/cm = 300 DPI
```
`-d 300` zapisuje w PNG rozdzielczość 300 DPI (`identify` pokazuje 118,11 px/cm = 300 px/cal) —
program DTP osadzi kod w poprawnym rozmiarze fizycznym, nie zgadując z pikseli.

### Przepis 5 — poziom korekcji a rozmiar kodu — ZWERYFIKOWANE (KOREKTA)
```bash
qrencode -l L -o k_L.png "https://danaco-group.pl/oferta"   # 99x99  (DOMYŚLNY)
qrencode -l M -o k_M.png "https://danaco-group.pl/oferta"   # 111x111
qrencode -l Q -o k_Q.png "https://danaco-group.pl/oferta"   # 111x111
qrencode -l H -o k_H.png "https://danaco-group.pl/oferta"   # 123x123
```
Zweryfikowane wymiary. **Domyślny poziom to `L`** (99×99 — najmniejszy), NIE `M`. Wyższa korekcja
= więcej danych nadmiarowych = gęstszy/większy kod, ale odporny na zabrudzenie/zagięcie i na
zasłonięcie części modułów logiem. Do zwykłego papieru `L`/`M` wystarcza; na opakowanie/naklejkę
zewnętrzną albo pod logo — `H`.

### Przepis 6 — margines („quiet zone") — nie zmniejszaj bez potrzeby — ZWERYFIKOWANE
```bash
qrencode -m 0 -o m0.png "test"   # 63x63
qrencode -m 4 -o m4.png "test"   # 87x87 (domyślny)
```
Margines jest CZĘŚCIĄ specyfikacji QR, nie ozdobnikiem — skanery używają go, by odróżnić kod od
otoczenia. `-m 0` bywa nieskanowalny w realnych warunkach mimo poprawnej struktury. Zmniejszaj
tylko, gdy kompozycja materiału i tak zapewnia jasne, puste otoczenie.

### Przepis 7 — kolor marki (z kontrolą kontrastu) — ZWERYFIKOWANE
```bash
qrencode -o kod_kolor.png --foreground=6C5CE7 --background=FFFFFF "https://danaco-group.pl/oferta"
```
Kod generuje się z kolorem pierwszego planu zamiast czerni. **Kontrast decyduje o czytelności** —
jasny kolor na jasnym tle psuje odczyt mimo poprawnej struktury. Do koloru marki z logo w środku
lepszym narzędziem jest `qr-marka`. Zawsze testuj realnym telefonem przed drukiem masowym.

### Przepis 8 — EPS do starszych przepływów DTP — ZWERYFIKOWANE
```bash
qrencode -t EPS -o kod.eps "https://danaco-group.pl/oferta"
```
Gotowy do osadzenia w Scribusie/starszych narzędziach składu.

### Przepis 9 — treść ze stdin (dynamiczny link w skrypcie) — ZWERYFIKOWANE
```bash
echo -n "https://danaco-group.pl/z/$ID" | qrencode -o kod_stdin.png -
```
Bezpieczne dla treści budowanej w locie; `-o -` dodatkowo pozwala potokować sam obraz dalej.

### Przepis 10 — treść z pliku (`-r`), bezpieczna dla znaków specjalnych — ZWERYFIKOWANE
```bash
printf 'https://danaco-group.pl/?a=1&b=2#x' > tresc.txt
qrencode -r tresc.txt -o zpliku.png
zbarimg --raw -q zpliku.png     # -> https://danaco-group.pl/?a=1&b=2#x
```
`-r` czyta treść z pliku, omijając cytowanie `&`, `#`, `?`, `;` w powłoce (częste źródło błędów
przy URL-ach z parametrami). Zweryfikowano round-trip: zakodowane = odczytane.

### Przepis 11 — podgląd w terminalu bez pliku (`-t UTF8`) — ZWERYFIKOWANE
```bash
qrencode -t UTF8 -m 1 "https://danaco-group.pl/oferta"
```
Wypisuje kod znakami blokowymi wprost w terminalu — natychmiastowy podgląd struktury bez
otwierania pliku (przydatne przy iteracji nad treścią). `ANSI`/`ANSI256` dają wersje kolorowe.

### Przepis 12 — WERYFIKACJA odczytem (`zbarimg`), round-trip — ZWERYFIKOWANE
```bash
qrencode -o kod.png "https://danaco-group.pl/oferta"
zbarimg --raw -q kod.png        # -> https://danaco-group.pl/oferta  (kod wyjścia 0)
```
**Korekta względem starszej wersji skilla:** dekoder JEST na serwerze (`zbarimg`, ZBar 0.23).
Zawsze weryfikuj wygenerowany kod odczytem — to najpewniejszy dowód, że treść zakodowała się
poprawnie (`--raw -q` = surowa treść, cicho). `zbarimg` zwraca kod wyjścia ≠ 0, gdy nic nie
odczytał — nadaje się do bramki w skrypcie wsadowym.

### Przepis 13 — generowanie wsadowe z weryfikacją — ZWERYFIKOWANE (wzorzec)
```bash
for id in A001 A002 A003; do
  qrencode -o "z_$id.png" "https://danaco-group.pl/z/$id"
  zbarimg --raw -q "z_$id.png" | grep -q "$id" || echo "BŁĄD: $id"
done
```
Przy ~1–2 ms na kod generowanie tysięcy kodów zajmuje sekundy. Dołożenie `zbarimg` w pętli
wychwytuje uszkodzone/puste kody od razu.

### Przepis 14 — Wi-Fi (format specjalny) — ZWERYFIKOWANE (wzorzec)
```bash
qrencode -o wifi.png "WIFI:T:WPA;S:Nazwa-Sieci;P:HasloSieci;;"
```
Telefon rozpoznaje ten format (`T:` typ WPA/WEP/nopass, `S:` SSID, `P:` hasło, końcowe `;;`)
i proponuje połączenie. Znaki specjalne w SSID/haśle (`;`, `,`, `:`, `\`) poprzedź `\`.

### Przepis 15 — wizytówka (vCard) — ZWERYFIKOWANE (wzorzec)
```bash
qrencode -r vcard.txt -o wizytowka.png    # vcard.txt zawiera pełny blok BEGIN:VCARD...END:VCARD
```
Telefon proponuje bezpośredni zapis kontaktu. Wieloliniowy vCard najbezpieczniej podać przez
`-r` (plik), nie jako argument powłoki.

### Przepis 16 — Micro QR (`-M`) dla bardzo krótkich danych — ZWERYFIKOWANE
```bash
qrencode -M -o micro.png "12345"    # 45x45 px (dużo mniejszy niż zwykły QR)
```
Micro QR mieści mało danych, ale zajmuje wyraźnie mniej miejsca (45×45 vs 87×87 dla zwykłego kodu
z krótkim tekstem) — sensowny na ciasnych etykietach z krótkim identyfikatorem numerycznym.
**Ograniczenie weryfikacji:** `zbarimg` (ZBar 0.23) na serwerze nie odczytał tego Micro QR —
sprawdzaj Micro QR fizycznie telefonem albo generatorem `segno --micro`, nie polegaj na round-trip
z `zbarimg`.

### Przepis 17 — PNG z przezroczystym tłem (`PNG32` + alfa) — ZWERYFIKOWANE
```bash
qrencode -t PNG32 --background=FFFFFF00 -o alpha.png "https://danaco-group.pl/oferta"
identify -format '%[channels]\n' alpha.png     # srgba (4 kanały)
```
`PNG32` z 8-znakowym kolorem tła (ostatnie `00` = alfa) daje kod z przezroczystym tłem —
do nałożenia na kolorowy materiał bez białego prostokąta wokół. Zachowaj wystarczający jasny
kontrast pod modułami w miejscu docelowym (przezroczystość ≠ gwarancja czytelności).

### Przepis 18 — symbole strukturalne (`-S`) dla danych ponad pojemność — ZWERYFIKOWANE
```bash
qrencode -S -v 1 -o czesc "bardzo długie dane rozbite na kilka połączonych kodów ..."
ls czesc-*.png     # czesc-01.png, czesc-02.png, ... (skaner łączy je w całość)
```
`-S` (wymaga `-v`) rozbija dane, które nie mieszczą się w jednym symbolu, na serię połączonych
kodów `NAZWA-01`, `NAZWA-02`, ... Zweryfikowano powstanie wielu plików. Rzadko potrzebne — zwykle
lepiej zakodować LINK do zasobu niż same dane w wielu kodach.

### Przepis 19 — QR na kolorowym tle materiału (`magick` + PNG32) — ZWERYFIKOWANE
```bash
qrencode -s 8 -t PNG32 --background=FFFFFF00 -o q.png "https://danaco-group.pl"
magick -size 400x400 xc:'#F5F3FF' tlo.png
magick tlo.png q.png -gravity center -composite zlozone.png
zbarimg --raw -q zlozone.png     # -> https://danaco-group.pl (nadal skanowalny)
```
Przezroczysty kod (PNG32) nałożony na jasne tło materiału zachowuje skanowalność — zweryfikowano
odczytem po kompozycji. Tło MUSI być jasne pod modułami. Na ciemnym tle daj jasną „poduszkę” pod
ciemny kod. **Biały kod na ciemnym tle (odwrócony) nie jest bezpieczny**: sprawdzone 01.10.2026 —
`qrencode --foreground=FFFFFF --background=0B0D14` i odwrócony kod z `qr-marka` dają w `zbarimg` brak
odczytu (kod 4); część skanerów telefonów też nie obsługuje inwersji.

### Przepis 20 — gdy `qrencode` za mało: `segno` i `zint` — ZWERYFIKOWANE
```bash
# segno: osobny kolor wzorców pozycjonujących (czego qrencode NIE umie)
segno "https://danaco-group.pl" --scale 6 --dark '#2D3436' --finder-dark '#6C5CE7' -o seg.png
# zint: ten sam URL jako QR, ale też EAN/DataMatrix/PDF417 (-b <typ>)
zint -b QRCODE -d "https://danaco-group.pl" -o zint_qr.png
```
Zweryfikowano: oba dają skanowalny kod (`zbarimg` odczytuje poprawnie). `segno` daje QR wektorowy
z rozróżnieniem koloru wzorców (efekt „oczu" w kolorze marki); `zint` obsługuje dziesiątki
symbolik poza QR. `qrencode` zostaw dla prostych, szybkich, jednokolorowych kodów.

### Przepis 21 — akcje telefonu przez prefiksy treści — ZWERYFIKOWANE (wzorzec)
Telefon reaguje na standardowe prefiksy treści inaczej niż na goły tekst — kodujesz je tak samo
(`qrencode -o akcja.png "PREFIKS"`), zmienia się tylko sama treść:

| Prefiks treści | Efekt po zeskanowaniu |
|---|---|
| `https://danaco-group.pl/x` | otwiera stronę |
| `tel:+48123456789` | proponuje wybranie numeru |
| `mailto:kontakt@danaco-group.pl?subject=Oferta` | tworzy nową wiadomość |
| `SMSTO:+48123456789:Treść` | tworzy SMS o gotowej treści |
| `geo:50.06,19.94` | otwiera lokalizację w mapach |
| `WIFI:T:WPA;S:SSID;P:hasło;;` | proponuje połączenie z siecią (przepis 14) |
| `BEGIN:VCARD...END:VCARD` | proponuje zapis kontaktu (przepis 15) |

Prefiks to część zakodowanej treści, nie flaga `qrencode`. Znaki specjalne w treści (spacje,
`&`, `#`) podawaj przez `-r`/plik (przepis 10), by powłoka ich nie zniekształciła. Zawsze
weryfikuj wynik `zbarimg --raw` — czy prefiks nie został obcięty.

## 6. Łączenie z innymi programami serwera

- **`zbarimg`** — weryfikacja odczytem (przepisy 12–13); komplementarna para: `qrencode` koduje,
  `zbarimg` dekoduje. Oba mapują się na ten skill w rejestrze.
- **`svgo`** — obowiązkowa optymalizacja SVG przed publikacją (przepis 2).
- **`qr-marka`** — QR w kolorach marki z logo (gdy `qrencode` za mało); **`segno`** — QR
  wektorowy z osobnym kolorem wzorców; **`zint`** — kody 1D (EAN) i DataMatrix.
- **`magick`/`vips`** — nałożenie kodu na tło materiału, zmiana rozmiaru, kontrola jakości
  w skali docelowej (czy moduły się nie zlewają po pomniejszeniu).
- **`rsvg-convert`** — render SVG kodu do PNG w konkretnej rozdzielczości.
- **`identify`** (ImageMagick) — kontrola wymiarów i DPI wyniku (przepis 4).
- **Scribus** — osadzenie EPS/SVG w składzie DTP.
- **`bramka`** — `qrencode` to narzędzie graficzne, nie kod; ale skrypt generujący kody
  (Python/JS/Go) przechodzi przez `bramka` jak każdy inny kod.

## 7. Wydajność

- **Jeden z najszybszych programów na serwerze** — pojedyncze wywołanie ~1–2 ms, tylko CPU, bez
  okna, bez zależności od sieci ani modeli. Generowanie tysięcy kodów w pętli to sekundy — bez
  `nice`/`ionice`, bez optymalizacji.
- **`svgo` jest wolniejsze niż samo generowanie** (~kilkadziesiąt ms na plik) — przy wsadzie
  SVG to ono, nie `qrencode`, jest kosztem; rozważ optymalizację równoległą (`xargs -P`).
- **`zbarimg` w pętli** dokłada koszt dekodowania (dziesiątki ms), ale nadal tani przy setkach
  kodów; przy dziesiątkach tysięcy weryfikuj próbkę, nie każdy kod.
- **Pojemność a rozmiar kodu (zmierzone).** Kod QR rośnie skokowo z ilością danych: przy poziomie
  `L` treść 3 znaki → 87×87, 100 znaków → 135×135, 300 znaków → 207×207 px (przy `-s 3`).
  Im dłuższa treść, tym gęstsza siatka modułów i tym trudniejszy odczyt z odległości/pod kątem —
  dlatego dla długich URL-i koduj skrócony link, nie pełny adres z parametrami śledzenia.

## 8. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `-o kod.svg` daje plik, który „nie otwiera się jako SVG" | rozszerzenie NIE decyduje o formacie; bez `-t SVG` zapisał PNG | zawsze podawaj `-t SVG`/`-t EPS`; rozszerzenie to tylko nazwa |
| Kod nieskanowalny mimo poprawnego wyglądu | `-m 0`/za mały margines albo słaby kontrast koloru | przywróć `-m 4`; zapewnij ciemny plan na jasnym tle (przepis 6–7) |
| Kod za gęsty/nieczytelny z daleka | długa treść przy niskim poziomie i małym module | skróć link; zwiększ `-s`; rozważ `-l L` dla mniejszej siatki |
| URL z `&`/`#`/`?` obcięty albo błąd powłoki | powłoka zinterpretowała znaki specjalne argumentu | użyj `-r plik.txt` (przepis 10) albo stdin z pojedynczymi cudzysłowami |
| `zbarimg` nic nie odczytał (kod ≠ 0) | kod uszkodzony/pusty albo za niski kontrast/rozdzielczość | sprawdź `identify` (wymiary), podnieś `-s`/kontrast, wygeneruj ponownie |
| Kod QR ma logo, ale `qrencode` nie umie go wstawić | `qrencode` daje tylko jednolity kolor | użyj `qr-marka` (logo + kolory marki) |
| Potrzebny EAN/DataMatrix, nie QR | `qrencode` robi tylko QR (2D) | użyj `zint` (przepis: `zint -b <typ>`) |
| Kolor marki na wydruku „znika" | za mały kontrast jasnościowy modułów wobec tła | testuj telefonem na próbce; ciemny kolor na białym tle |

## 9. Checklista przed drukiem/publikacją kodu

1. Środowisko: `. /danaco/programy/katalog/sciezki.sh; export TMPDIR=/danaco/cache/konta/admin/tmp`.
2. Format świadomie wybrany przez `-t` (nie licz na rozszerzenie w `-o`).
3. Poziom korekcji dobrany do zastosowania: `L`/`M` papier, `Q`/`H` opakowanie/pod logo (domyślny to `L`).
4. Margines ≥ domyślnego 4 (albo kompozycja zapewnia własną „quiet zone").
5. Do druku: `-d 300` i `-s` policzone pod rozmiar fizyczny (przepis 3–4).
6. URL/dane ze znakami specjalnymi podane przez `-r`/stdin, nie jako goły argument.
7. SVG przepuszczony przez `svgo`.
8. **Weryfikacja odczytem: `zbarimg --raw -q kod.png` zwraca dokładnie zakodowaną treść.**
9. Kolory marki: kontrast sprawdzony realnym telefonem na próbce.
10. Wynik w katalogu projektu; próby wsadowe w `$TMPDIR`, nie w `~`.

## 10. Ścieżka nauki

1. **Podstawa i weryfikacja.** Przepis 1 + 12: wygeneruj kod i od razu odczytaj `zbarimg`.
   Nawyk „koduj → dekoduj → porównaj" chroni przed publikacją zepsutego kodu.
2. **Formaty.** Przepisy 2, 8, 11 — kiedy PNG (raster), SVG (skalowalny, ale `svgo`!), EPS (DTP),
   UTF8 (podgląd w terminalu). Zrozum, że `-t`, nie rozszerzenie, decyduje.
3. **Parametry druku.** Przepisy 3–6 — `-s`, `-d`, poziom korekcji (domyślny `L`!), margines.
   Policz raz rozmiar w px pod 300 DPI i konkretne centymetry.
4. **Znaki specjalne.** Przepis 10 (`-r`) — najczęstsze źródło błędnych kodów to URL z `&`/`#`
   źle zacytowany w powłoce.
5. **Formaty specjalne.** Przepisy 14–15 — Wi-Fi i vCard; telefon reaguje inaczej niż na goły tekst.
6. **Wsad i jakość.** Przepis 13 — pętla z `zbarimg` jako bramką; wydajność (sekcja 7).
7. **Granice narzędzia.** Sekcja 1/8 — kiedy przejść na `qr-marka` (logo/kolory), `segno`
   (wektor z klasami), `zint` (EAN/DataMatrix). `qrencode` to prosty, szybki rdzeń QR.

## Licencja

qrencode: biblioteka na **GNU LGPL v2.1+**, narzędzie wiersza poleceń na **GNU GPL v2+** —
wywoływanie jako zewnętrzny proces na serwerze jest wolne od ograniczeń licencyjnych.
