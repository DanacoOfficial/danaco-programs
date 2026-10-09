---
name: ikony-qr-web
description: "Cztery lekkie generatory małych grafik dla stron i druku z jednego pliku źródłowego — favicons (pełny zestaw ikon strony/PWA z jednego SVG/PNG), segno (kody QR i Micro QR w kolorach marki do SVG/PNG/PDF/EPS), tvg-svg2png (bardzo szybki render SVG do PNG dowolnej rozdzielczości silnikiem ThorVG) i tvg-lottie2gif (render animacji Lottie do GIF tym samym silnikiem). Sięgaj po tę paczkę, gdy trzeba: wygenerować komplet favicon.ico/apple-touch/android/manifest dla nowej strony z jednego znaku marki, dorobić kod QR na wizytówkę/opakowanie/plakat w kolorach identyfikacji, wyeksportować logo SVG do PNG w bardzo dużej rozdzielczości, albo szybko podejrzeć animację Lottie jako GIF do wiadomości bez uruchamiania przeglądarki."
---

# ikony-qr-web — favicons, segno, tvg-svg2png, tvg-lottie2gif

## 1. Do czego służy ta paczka i kiedy sięgać

Cztery narzędzia łączy wspólny wzorzec: **jeden plik źródłowy (SVG/PNG/JSON) → zestaw małych,
gotowych do wdrożenia grafik**, bez przeglądarki i bez interakcji człowieka.

- **`favicons`** — z jednego znaku marki (SVG albo PNG) generuje **cały komplet ikon strony i PWA**:
  `favicon.ico`, ikony Apple Touch we wszystkich wymaganych rozmiarach, ikony Android Chrome,
  kafelki Microsoft (`mstile`), `manifest.webmanifest`, `browserconfig.xml` oraz gotowy fragment
  `<head>` HTML ze wszystkimi znacznikami `<link>`/`<meta>` — ręczne przygotowanie tego kompletu
  zajęłoby w edytorze grafiki godzinę, tu to jedno polecenie i ułamek sekundy.
- **`segno`** — generator kodów QR (i rzadziej używanych Micro QR na krótsze dane) z **pełną kontrolą
  koloru** każdej części symbolu osobno (moduły danych, wzorce pozycjonujące, tło) — do wektorowego
  QR w kolorach marki na materiałach drukowanych, gdzie zwykły czarno-biały kod wyglądałby obco.
- **`tvg-svg2png`** — silnik ThorVG (ta sama biblioteka co w LVGL/Tizen) do **bardzo szybkiego**
  rasteryzowania SVG do PNG w dowolnej, nawet bardzo dużej rozdzielczości — alternatywa dla
  `resvg`/`rsvg-convert`, szybsza kosztem węższego wsparcia dla zaawansowanych elementów SVG (patrz
  ograniczenie z tekstem niżej).
- **`tvg-lottie2gif`** — ten sam silnik ThorVG renderujący animację Lottie (JSON z After Effects/
  Bodymovin) bezpośrednio do animowanego GIF, bez pośredniego eksportu klatek i bez przeglądarki.

**Mocne strony:** wszystkie cztery są natywnymi binariami bez sieci i bez modeli AI, działają w
dziesiątkach–setkach milisekund nawet dla dużych rozdzielczości (potwierdzone w sekcji 5), i każde
produkuje **od razu gotowy do wdrożenia artefakt** (nie surowe dane wymagające dalszej obróbki).

**Kiedy NIE używać i czym zastąpić:**

- **SVG zawierający element `<text>`** — `tvg-svg2png` **cicho pomija tekst** (bez błędu — plik
  wynikowy po prostu nie ma napisu, potwierdzone testem w sekcji 5) — użyj `resvg` albo najpierw
  zamień tekst na krzywe (`inkscape --export-text-to-path` albo `fontforge`).
- **Pełna, interaktywna animacja Lottie na stronie WWW** (pętla, interakcja, sterowanie) — biblioteka
  `lottie-web` osadzona w stronie, nie ta paczka; `tvg-lottie2gif` daje tylko statyczny GIF do
  podglądu/wiadomości, nie odtwarzacz.
- **Ikona strony wymagająca ręcznej korekty pikselowej w małych rozmiarach** (np. 16×16 nieczytelne
  po automatycznym skalowaniu) — `favicons` skaluje automatycznie z jednego źródła; przy bardzo
  szczegółowym znaku warto przygotować osobny, uproszczony wariant 16×16/32×32 ręcznie w `gimp`.
- **Kod QR z logo wklejonym na środku symbolu** — `segno` samo tego nie robi (tylko kolorowanie
  warstw symbolu); logo na środku trzeba domontować osobno w `magick`/`inkscape` po wygenerowaniu QR
  (z podwyższonym poziomem korekcji błędu `--error h`, żeby zasłonięcie środka nie zepsuło odczytu).
- **Rozdzielczość SVG powyżej 8K** — `tvg-svg2png` sam ogranicza wynik do 7680×4320, jeśli wymiary
  SVG i żądana rozdzielczość dałyby więcej (zabezpieczenie wbudowane w narzędzie, nie błąd).

## 2. Uruchamianie na serwerze Nexusa

| Program | Polecenie | Wersja | Uwagi |
|---|---|---|---|
| `favicons` | `/danaco-nexus/danaco-programs/bin/favicons` | **7.3.1** (z rejestru — `--version` **nie działa**, patrz pułapki) | Node.js, pakiet `favicons-cli` |
| `segno` | `/danaco-nexus/danaco-programs/bin/segno` | **1.6.6** (`segno --ver`) | własne środowisko Python: `/danaco-nexus/danaco-programs/grafika/segno/srodowisko/bin/python` |
| `tvg-svg2png` | `/danaco-nexus/danaco-programs/bin/tvg-svg2png` | ThorVG **1.1.2** | natywny binarz C++ |
| `tvg-lottie2gif` | `/danaco-nexus/danaco-programs/bin/tvg-lottie2gif` | ThorVG **1.1.2** | ten sam pakiet co wyżej |

`favicons` to skrypt Node uruchamiany bezpośrednio `node`-em serwera (`/danaco-nexus/danaco-programs/kod/node/
bin/node`), bez potrzeby `npm install` przy każdym wywołaniu — pakiet jest już zainstalowany na
stałe. `segno` ma **własne, dedykowane środowisko Python** (nie domenowe `python-<nazwa>` z reszty
serwera) — dostęp do biblioteki `segno` z poziomu Pythona (nie tylko z wiersza poleceń) wymaga
wprost tego interpretera: `/danaco-nexus/danaco-programs/grafika/segno/srodowisko/bin/python`.

## 3. Warunki pracy agenta (piaskownica)

Katalog roboczy zadania do zapisu, `/danaco-nexus/danaco-programs` do odczytu, `/usr`/`/etc` tylko do odczytu,
sieć wyłącznie przez pośrednika 80/443 (żaden z czterech programów jej nie potrzebuje — wszystkie
pracują wyłącznie na plikach lokalnych). Tylko CPU. Limity `run_program`: 600 s domyślnie, 40
plików/1,5 GB wyników, 6000 znaków wyjścia.

**Praktyczne znaczenie**: `favicons` w jednym wywołaniu tworzy **31 plików** (przepis 1) — bliskie
limitowi 40 plików wyników `run_program`, jeśli to jedyny efekt zadania; przy łączeniu z innymi
plikami wyjściowymi w tym samym wywołaniu rozważ zwrócenie katalogu jako ZIP zamiast pojedynczych
plików. Wszystkie cztery programy są na tyle szybkie (patrz czasy w sekcji 5 — pojedyncze
wywołania to dziesiątki-setki milisekund), że limit czasu nie ma tu praktycznego znaczenia.

## 4. Przegląd opcji istotnych w praktyce

**`favicons ŹRÓDŁO -o KATALOG [opcje]`** — `--sciezka /ikony` (prefiks URL wpisywany do wygenerowanych
znaczników `<link>`, tak żeby wskazywały właściwy katalog na serwerze docelowym), `--nazwa "Nazwa"`
(nazwa aplikacji do `manifest.webmanifest` i kafelków Microsoft), `--tlo "#HEX"` (kolor tła dla
kafelków/maskable icons, gdzie oryginalny SVG ma przezroczystość). Źródło może być SVG (najlepsza
jakość skalowania) albo PNG w wysokiej rozdzielczości.

**`segno TREŚĆ [opcje] -o PLIK`** — `--dark HEX`/`--light HEX` (kolor modułów danych i tła), `--finder-dark`/
`--finder-light` (osobny kolor trzech dużych kwadratów pozycjonujących w rogach — **uwaga: `--dark`
koloruje inaczej niż `--finder-dark`, to dwie oddzielne warstwy SVG**, patrz przepis 2), `--scale N`
(rozmiar modułu w pikselach wyjściowych), `--error {L,M,Q,H,-}` (poziom korekcji błędu — `H` = 30%
danych można stracić/zasłonić i kod nadal się odczyta, kosztem większego symbolu), `--micro`
(dopuszcza Micro QR dla krótkich danych — symbol mniejszy niż pełny QR), `--mode
{numeric,alphanumeric,byte,kanji,hanzi}` (**tryb kodowania danych, NIE tryb Micro** — łatwa pomyłka,
patrz pułapki), `-o PLIK.{svg,png,pdf,eps,txt}` (format wykrywany z rozszerzenia). Wersję **samego
programu** sprawdzisz `--ver` — flaga `--version`/`-v` w tym narzędziu oznacza coś innego (numer
wersji **symbolu QR**, 1–40).

**`tvg-svg2png ŹRÓDŁO -r SZERxWYS [-b KOLOR]`** — `-r` akceptuje dowolną rozdzielczość docelową
(z automatycznym ograniczeniem do 8K, sekcja 1), `-b` ustawia kolor tła w hex bez `#` (domyślnie
przezroczyste, jeśli SVG na to pozwala). Może przyjąć **katalog** zamiast pojedynczego pliku —
renderuje wtedy wszystkie SVG w środku jednym wywołaniem.

**`tvg-lottie2gif ŹRÓDŁO.json -r SZERxWYS -f FPS [-b KOLOR]`** — analogicznie, też akceptuje katalog
z wieloma plikami `.json` do wsadowego renderu; `-f` kontroluje liczbę klatek na sekundę wynikowego
GIF-a (niżej = mniejszy plik, gorsza płynność).

## 5. Przepisy krok po kroku (przetestowane na ns341156)

Materiał: `znak.svg` (100×100, koło + trójkąt, prosty zastępnik logo bez tekstu), `znak_tekst.svg`
(200×60, prostokąt + `<text>DANACO</text>`, do testu ograniczenia ThorVG), plik Lottie 37 KB z
gotowych zasobów demo (`/danaco-nexus/danaco-programs/zasoby/motion/lottie/lottie-web-demo/data-2.json`).

**1. Pełny komplet ikon strony i PWA z jednego SVG**
```
favicons znak.svg -o wyjscie_favicons --sciezka /ikony --nazwa "Danaco Test" --tlo "#1d1b4b"
```
Wynik próby: **0,114 s**, log `31 obrazow, 2 plikow, 25 znacznikow -> wyjscie_favicons/ (head.html)`,
katalog wynikowy **236 KB** łącznie. Zawartość: 9 wariantów `android-chrome-*.png` (36–512 px), 11
wariantów `apple-touch-icon*.png` (57–1024 px, w tym `-precomposed`), `favicon.ico` + 3 rozmiary PNG,
5 wariantów `mstile-*.png`, `manifest.webmanifest`, `browserconfig.xml` i `head.html` z gotowym
fragmentem znaczników do wklejenia w `<head>` strony. Jedno polecenie zastępuje ręczne przygotowanie
kompletu w edytorze graficznym.

**2. Kod QR w dwóch kolorach marki (moduły danych vs wzorce pozycjonujące osobno)**
```
segno 'https://danaco.pl' --dark '#7C5CFF' --finder-dark '#0B0D14' --scale 10 -o qr_marka.svg
```
Wynik próby: **0,045 s**, plik SVG 1001 B. Analiza wygenerowanego pliku potwierdza **dwie oddzielne
ścieżki `<path>`**: jedna w kolorze `#0b0d14` (wzorce pozycjonujące — `--finder-dark`), druga w
`#7c5cff` (reszta modułów danych — `--dark`) — `segno` traktuje te dwie warstwy symbolu jako
niezależnie kolorowalne, co pozwala np. dać ciemne wzorce narożne i jaśniejsze, markowe moduły
danych w środku bez utraty czytelności skanera (narożniki QR mają zawsze wysoki kontrast, środek
może być subtelniejszy).

**3. Kod QR do PNG (rastrowy, do materiałów niewektorowych)**
```
segno 'https://danaco.pl' --scale 5 -o qr.png
```
Wynik próby: 145×145 px, PNG w skali szarości (2 kolory), 268 B — domyślne kolorowanie
czarno-białe, gdy nie podano `--dark`/`--light`.

**4. Micro QR dla krótkich danych (mniejszy symbol)**
```
segno --micro 'DANACO' -o qr_micro.svg
```
Wynik próby: plik 462 B. **Pułapka potwierdzona testem**: flaga `-m` to skrót od `--mode` (tryb
kodowania danych: numeric/alphanumeric/byte/…), **nie** od `--micro` — próba `segno -m 'DANACO'`
kończy się błędem `argument --mode/-m: invalid choice: 'danaco'`, bo parser próbuje odczytać treść
jako nazwę trybu kodowania. Zawsze pisz `--micro` w pełnym brzmieniu.

**5. Wysoki poziom korekcji błędu pod zasłonięcie środka logo**
```
segno 'https://danaco.pl/oferta' --error h -o qr_errh.svg
```
Wynik próby: 1572 B (większy niż domyślny poziom korekcji, bo więcej danych nadmiarowych). Poziom
`H` (30% odporności na uszkodzenie) to punkt wyjścia, gdy planujesz nałożyć logo firmy na środek
wygenerowanego kodu w kolejnym kroku (`magick`/`inkscape`) — bez podwyższenia poziomu korekcji
zasłonięcie środka małym logo może uczynić kod nieczytelnym dla skanera.

**6. Kod QR z poziomu Pythona (pełna kontrola programowa)**
```python
# /danaco-nexus/danaco-programs/grafika/segno/srodowisko/bin/python
import segno
qr = segno.make('DANACO-2026', error='h')
qr.save('qr_api.png', scale=8, dark='#1a2b6d', light='white')
print(qr.version, qr.error)
```
Wynik próby: `2 H` (symbol wersji 2, korekcja H), plik PNG 264×264, 303 B. API programowe przydaje
się, gdy trzeba wygenerować kod QR jako krok pośredni w większym skrypcie (np. wsadowo po jednym
kodzie na każdy produkt z listy), bez wywoływania osobnego procesu na każdy symbol.

**7. Render znaku SVG do bardzo dużego PNG (ThorVG)**
```
tvg-svg2png znak.svg -r 2048x2048
```
Wynik próby: **0,116 s**, wynik `znak.png` 2048×2048, 8-bit sRGB, 84 KB — geometria (koło + trójkąt)
wyrenderowana poprawnie i ostro w dużej rozdzielczości.

**8. Ograniczenie potwierdzone testem — SVG z `<text>` renderuje się puste, bez błędu**
```
tvg-svg2png znak_tekst.svg -r 800x240
```
Wynik próby: proces zakończył się **bez komunikatu błędu** („Generated PNG file”), ale wynikowy plik
ma zaledwie **166 B** przy rozdzielczości 800×240 — dowód, że tekst został po prostu pominięty
(pozostało tylko tło). To najbardziej podstępna pułapka w tej paczce: **brak błędu nie oznacza
poprawnego wyniku** — zawsze sprawdzaj rozmiar/zawartość pliku wynikowego przy SVG pochodzącym z
nieznanego źródła (może zawierać tekst), nie tylko kod wyjścia procesu.

**9. Naprawa — to samo SVG przez `resvg` renderuje tekst poprawnie**
```
resvg znak_tekst.svg znak_tekst_resvg.png -w 800 -h 240
```
Wynik próby: plik 1313 B (ponad 7× większy niż pusty wynik ThorVG z przepisu 8) — widoczne ostrzeżenie
o braku czcionki „Times New Roman” (nieszkodliwe, `resvg` dobiera zamiennik), ale napis faktycznie
się renderuje. Zasada z sekcji 1: dla SVG z tekstem zawsze `resvg`, `tvg-svg2png` tylko dla czystej
geometrii wektorowej (loga bez napisów, ikony, kształty).

**10. Render animacji Lottie do GIF w rozdzielczości docelowej**
```
tvg-lottie2gif anim.json -r 512x512 -f 24
```
Wynik próby: **0,668 s** na plik źródłowy 37 KB JSON, wynik `anim.gif` 512×512, **577 KB**, 24
kl./s — gotowy do wysłania w wiadomości podgląd animacji bez potrzeby przeglądarki czy odtwarzacza
Lottie po stronie odbiorcy.

**11. Ten sam plik w mniejszej rozdzielczości i niższym fps — znacząco szybciej i mniejszy plik**
```
tvg-lottie2gif anim.json -r 256x256 -f 12
```
Wynik próby: **0,082 s** (ponad 8× szybciej niż przepis 10) i **145 KB** (4× mniejszy plik) —
przy podglądach roboczych/miniaturach zawsze zaczynaj od niższej rozdzielczości i fps, pełną jakość
generuj dopiero dla wersji finalnej wysyłanej do klienta.

**12. Wsadowy render katalogu wielu plików SVG jednym wywołaniem**
```
mkdir -p ikony_svg && cp znak.svg ikony_svg/ikona1.svg
tvg-svg2png ikony_svg -r 512x512
```
`tvg-svg2png` przyjmuje katalog zamiast pojedynczego pliku i renderuje wszystkie SVG w środku jednym
procesem — szybszy sposób na wsadowy eksport całego zestawu ikon niż pętla powłoki wywołująca
program osobno dla każdego pliku (każde uruchomienie procesu ma swój, choć mały, narzut startowy).

**13. Kod QR wektorowy do druku offsetowego (PDF/EPS zamiast SVG/PNG)**
```
segno 'https://danaco.pl/katalog-2026' --scale 10 -o qr_druk.pdf
segno 'https://danaco.pl/katalog-2026' --scale 10 -o qr_druk.eps
```
`segno` wybiera format wyjściowy z rozszerzenia pliku bez dodatkowej flagi — ten sam zestaw opcji
koloru/skali/korekcji błędu działa identycznie dla SVG, PNG, PDF i EPS. Do materiałów idących na
maszynę offsetową (skill `pdfcpu`/`gs` dalej w łańcuchu) wybieraj **PDF albo EPS**, nie rastrowy PNG
powiększany do dużego formatu — kod QR jako wektor pozostaje ostry niezależnie od rozmiaru wydruku.

**14. Powiększenie marginesu ciszy (quiet zone) wokół symbolu**
```
segno 'DANACO' -o qr_margines_domyslny.svg
segno 'DANACO' --border 8 -o qr_margines.svg
```
Wynik próby: domyślny płótno **29×29** jednostek (21 modułów symbolu + 2×4 modułów marginesu wg
specyfikacji QR), z `--border 8` **37×37** (2×8 modułów marginesu) — potwierdzone porównaniem
atrybutów `width`/`height` obu plików SVG. **Pułapka nazewnictwa**: flaga sterująca szerokością
marginesu to `--border` (w modułach), nie `--quiet-zone` — ta druga flaga istnieje w `segno`, ale
odpowiada za **kolor** obszaru marginesu (analogicznie do `--dark`/`--light` dla pozostałych
warstw), nie za jego szerokość; podanie tam liczby zamiast koloru kończy się błędem `ValueError:
Unsupported color`. Powiększony margines (`--border 6`–`10`) pomaga, gdy kod ląduje blisko innych
elementów graficznych na kolorowym tle, gdzie standardowy margines wizualnie zlewałby się z
otoczeniem i utrudniał skanerowi telefonu znalezienie krawędzi symbolu.

## 5b. Komplet ikon strony: co naprawdę jest potrzebne i ikona maskable (sprawdzone 01.10.2026)

`favicons znak.svg -o out --nazwa "Danaco" --tlo "#0B0D14" --motyw "#4B3BFF"` (263 ms) tworzy **34 pliki**
(232 KB): `favicon.ico` z warstwami 16/24/32/48/64, 9 rozmiarów `android-chrome`, 13 `apple-touch-icon`,
5 `mstile`, `browserconfig.xml`, `manifest.webmanifest`, `head.html` z 25 znacznikami. Większość to
spuścizna starych systemów. **Minimalny komplet dla współczesnych przeglądarek** (praktyka branżowa):
1. `favicon.ico` 32×32 (albo 16+32) — dla starszych przeglądarek i narzędzi czytających `/favicon.ico`;
2. `icon.svg` — wektorowa favicona, może mieć wariant ciemny przez `@media (prefers-color-scheme: dark)`
   w samym SVG;
3. `apple-touch-icon.png` 180×180 **z pełnym tłem** (iOS nie zachowuje przezroczystości — dostaje czarne tło);
4. w manifeście: 192×192 i 512×512 `"purpose": "any"` oraz **512×512 `"purpose": "maskable"`**.
Reszty (mstile, `browserconfig.xml`, apple-touch 57–167) nie trzeba wdrażać — mniej plików i znaczników w `<head>`.

**Pułapka: manifest z `favicons` nie ma ikony maskable** (`grep -c maskable manifest.webmanifest` → 0).
Android przycina ikony aplikacji do kształtu systemowego (koło, „squircle”); bez wariantu maskable bierze
ikonę `any` i albo wpisuje ją pomniejszoną w białe koło, albo ucina rogi. Ikona maskable: pełne tło
w kolorze marki na całym kwadracie, a cała treść (litera, znak) w **strefie bezpiecznej — kole o średnicy
80% boku** (512 px → promień 205 px):
```bash
rsvg-convert -w 300 litera.svg -o litera-300.png        # sam znak, bez tła, ok. 60% boku
magick -size 512x512 xc:'#4B3BFF' litera-300.png -gravity center -composite maskable-512.png
python-druk  /danaco-nexus/danaco-programs/katalog/skille/ikony-qr-web/references/strefa_maskable.py maskable-512.png
# maskable-512.png: najdalszy piksel treści 129 px od środka, strefa 205 px -> OK
```
(skrypt wymaga Pillow — polecenie `python-druk` z `/danaco-nexus/danaco-programs/bin` je ma).
Ten sam test na `android-chrome-512x512.png` z `favicons` (przezroczyste rogi, znak na całą powierzchnię)
daje `320 px … WYCHODZI POZA STREFE` — dlatego nie wolno go po prostu oznaczyć jako maskable.
Wpis w manifeście: `{"src": "/ikony/maskable-512.png", "sizes": "512x512", "type": "image/png",
"purpose": "maskable"}`.

**Czytelność w 16 px**: favicona to znak, nie logo — przy 16×16 czytelna jest jedna litera albo prosty
symbol na kontrastowym tle; pełny logotyp z napisem zamienia się w plamę. Oceń `favicon-16x16.png`
w powiększeniu 800% (`magick favicon-16x16.png -filter point -resize 800% pod.png`) i, jeśli trzeba,
przygotuj osobne, uproszczone SVG do małych rozmiarów (skill `resvg`, sekcja o siatce pikseli).

## 6. Jakość studyjna, wydajność, limity, pułapki

- **Poziom studyjny**: `favicons` z SVG źródłowego wysokiej jakości (nie z małego PNG) daje
  najlepszy wynik na dużych ikonach (`apple-touch-icon-1024x1024.png`, `android-chrome-512x512.png`)
  — jeśli źródło to tylko PNG, przygotuj je w rozdzielczości co najmniej 512×512, inaczej duże
  warianty wyjdą rozmyte po powiększeniu. QR w kolorach marki (przepis 2) zawsze testuj prawdziwym
  skanerem telefonu przed drukiem — teoretyczna poprawność struktury symbolu nie gwarantuje
  wystarczającego kontrastu koloru dla słabszych kamer.
- **Wydajność zmierzona**: wszystkie cztery programy to pojedyncze dziesiątki–setki milisekund na
  wywołanie (najwolniejszy zmierzony przypadek: `tvg-lottie2gif` na animacji 37 KB w 512×512/24fps —
  0,668 s) — żaden nie zbliża się do limitów czasu `run_program` nawet przy wsadowym przetwarzaniu
  wielu plików.
- **Pułapka: `favicons --version` nie działa** — surowy parser argumentów Node.js (`node:internal/
  util/parse_args`) rzuca `ERR_PARSE_ARGS_UNKNOWN_OPTION` zamiast wypisać wersję; do potwierdzenia
  wersji zainstalowanego pakietu sprawdzaj `package.json` programu albo po prostu ufaj wersji
  zapisanej w rejestrze programów serwera (7.3.1) — nie trać czasu na szukanie działającej flagi,
  jej po prostu nie ma w tym CLI.
- **Pułapka: `segno --version` to nie to, czego oczekujesz** — patrz sekcja 4, użyj `--ver`.
- **Pułapka: `segno -m` to `--mode`, nie `--micro`** (przepis 4) — pełna nazwa flagi jest
  jednoznaczna, skrót nie.
- **Pułapka: `tvg-svg2png` cicho gubi `<text>`** (przepis 8) — najpoważniejsza pułapka tej paczki,
  bo nie daje żadnego sygnału błędu; zawsze miej `resvg` jako plan B dla SVG z nieznaną zawartością.
- **Limit**: `tvg-svg2png`/`tvg-lottie2gif` nie obsługują SVG/Lottie z osadzonymi rastrowymi
  obrazami bitmapowymi tak dobrze jak przeglądarka — do pełnej wierności złożonych plików z
  mieszaną zawartością (wektor + raster + tekst + filtry) użyj `resvg`/Chrome headless zamiast ThorVG.
- **Limit**: `segno` nie umie osadzić logo na środku symbolu ani wygenerować kodu z zaokrąglonymi
  modułami — to tylko generator standardowego QR/Micro QR z kontrolą koloru warstw, nie kreator
  „artystycznych” kodów QR.

## 7. Łączenie z innymi programami i weryfikacja wyniku

**Łańcuch nowej strony klienta**: logo marki jako SVG (`inkscape`/eksport z projektu) → `favicons`
(pełny komplet ikon + `head.html`) → wklejenie fragmentu `head.html` do szablonu strony → `vnu`
(walidacja HTML z nowymi znacznikami) → `lighthouse`/`pa11y` (kontrola, że manifest PWA jest
poprawnie podpięty).

**Łańcuch QR na materiał drukowany**: `segno --error h` (QR z zapasem na logo) → `magick`/`inkscape`
(domontowanie logo na środku, jeśli potrzebne) → `pdfcpu`/`scribus` (osadzenie w layoucie
wizytówki/plakatu) → wydrukowany test skanowania prawdziwym telefonem przed masowym drukiem.

**Łańcuch eksportu znaku do wielu formatów**: SVG źródłowy → `tvg-svg2png -r ...` (szybki PNG bez
tekstu) **albo** `resvg`/`rsvg-convert` (gdy SVG ma tekst/filtry) → `cjpegli`/`rimage` (skill
`kompresja-obrazow`, finalna kompresja pod format docelowy).

**Weryfikacja wyniku bez GUI**:
- `identify plik.png` — kontrola wymiarów i głębi każdego wygenerowanego pliku.
- **Kontrola rozmiaru pliku jako sygnał pustego wyniku** (przepis 8) — plik SVG→PNG rzędu
  kilkudziesięciu–kilkuset bajtów przy dużej rozdzielczości to sygnał ostrzegawczy „prawdopodobnie
  puste tło", nie sukces.
- `find KATALOG -type f | wc -l` po `favicons` — potwierdzenie oczekiwanej liczby wygenerowanych
  plików (31 w teście, tyle samo powinno wyjść za każdym razem dla tego samego źródła).
- Dekodowanie wygenerowanego QR z powrotem do tekstu (np. biblioteką `pyzbar` w dowolnym środowisku
  Python z zainstalowanym pakietem, albo po prostu prawdziwym czytnikiem telefonu) — jedyny pewny
  sposób potwierdzenia, że kolorowy QR faktycznie się skanuje, nie tylko wygląda poprawnie.

Dodatkowa uwaga do przepisu 1: plik `manifest.webmanifest` generowany przez `favicons` jest zgodny
ze specyfikacją W3C Web App Manifest — pole `background_color`/`theme_color` wypełnia się wartością
podaną w `--tlo`, a `name`/`short_name` wartością z `--nazwa`. Przed wdrożeniem warto ręcznie
doprecyzować w nim jeszcze `start_url` i `display` (np. `standalone` dla aplikacji PWA pełnoekranowej
bez paska adresu) — te dwa pola `favicons` ustawia na rozsądne wartości domyślne, ale zależą od
konkretnego routingu i trybu wyświetlania danej strony, którego generator nie zna z samego SVG.

## 8. Licencja

- **favicons** (`favicons-cli`/`favicons`): licencja **MIT** — wolne użycie komercyjne.
- **segno**: licencja **BSD-3-Clause**.
- **ThorVG** (`tvg-svg2png`, `tvg-lottie2gif`): projekt fundacji Samsung/LVGL, licencja
  **MIT** — wolne użycie komercyjne bez ograniczeń.
- Żaden z czterech programów nie zawiera modeli AI ani danych z osobną licencją — wszystkie
  operują wyłącznie na dostarczonych plikach źródłowych (SVG/PNG/JSON) bez treningowych zbiorów danych.
