---
name: oxipng
description: "Bezstratna optymalizacja plików PNG (przepakowanie danych, bez utraty ani jednego piksela) — zmniejsza rozmiar pliku zwykle o 10–40% na grafice płaskiej (interfejsy, logotypy, ikony, zrzuty ekranu), przez lepszą kompresję DEFLATE/Zopfli i usunięcie zbędnych chunków metadanych. Sięgaj po ten skill tuż przed wdrożeniem dowolnego PNG na stronę, do materiału do druku wymagającego PNG, albo jako ostatni krok łańcucha po pngquant/magick/Blenderze/eksporcie z Figmy — czyli zawsze, gdy PNG opuszcza serwer i jego rozmiar ma znaczenie, a strata jakości jest niedopuszczalna."
---

# oxipng — bezstratna optymalizacja PNG

## 1. Do czego to służy

`oxipng` (wersja **10.2.1** na tym serwerze) przepisuje plik PNG na nowo, próbując wiele kombinacji
filtrów predykcji i ustawień kompresora DEFLATE (albo dodatkowo silnika Zopfli), wybiera najmniejszy
wynik i — opcjonalnie — usuwa chunki metadanych, które nie wpływają na wygląd obrazu (komentarze,
znaczniki czasu, profile bez znaczenia). Cały proces jest **bezstratny**: dekodowany obraz po
optymalizacji jest pikseloidentyczny z oryginałem. To następca `optipng` (wpis rejestru i skill wycofane
02.10.2026 — przepisy w przepisie 13), nowszy, wielowątkowy i skuteczniejszy — na serwerze Danaco to **domyślny** wybór do PNG (rejestr
programów oznacza go jako obowiązkowy przed wdrożeniem obrazów na web).

Silny punkt: **grafika płaska** — interfejsy, logotypy, ikony, zrzuty ekranu, diagramy, obrazy z dużymi
jednolitymi obszarami koloru. Na takiej grafice PNG (format bezstratny, kompresja przez powtarzalność)
radzi sobie świetnie, a `oxipng` potrafi jeszcze wycisnąć 20–40% ponad to, co dał eksporter (Figma,
Blender, ImageMagick, przeglądarka).

Słaby punkt: **treść fotograficzna** (szum, gradient, tekstura). Zobacz przepis 10 — na fotografii z
szumem `oxipng` sam z siebie oszczędził ledwie 0,54% (2,44 MiB → 2,42 MiB), bo PNG bezstratnie nie umie
skompresować danych, które nie mają powtarzalnej struktury. Do zdjęć jest inny łańcuch (sekcja 5,
przepisy 10–11) albo inny format (WebP/AVIF).

## 2. Kiedy NIE używać i czym zastąpić

- **Zdjęcia i treści z szumem/gradientem jako główny motyw** → licz się z minimalnym zyskiem
  (przepis 10). Zamiast samego `oxipng`: `pngquant` (redukcja palety, stratna ale zwykle niewidoczna,
  10× mniejszy plik) **plus** `oxipng` na wyniku jako domykający krok bezstratny (przepis 11) — albo,
  jeśli PNG nie jest wymagany formatem docelowym, `cwebp`/`magick … avif:` dają dużo mniejsze pliki przy
  tej samej jakości wizualnej (przepis 12, porównanie).
- **Gdy trzeba zmniejszyć liczbę kolorów / dopuszczalna jest utrata jakości** → to `pngquant`, nie
  `oxipng`. `oxipng` nigdy nie zmienia liczby kolorów ani wartości pikseli.
- **Gdy plik ma zostać przeskalowany, przycięty albo skonwertowany na inny format** → to `magick`/`vips`/
  `sharp`, `oxipng` uruchamiasz **na końcu** łańcucha, na już gotowym PNG.
- **Animowane PNG (APNG), gdy zależy Ci na zachowaniu chunków animacji** → `--strip all` konwertuje APNG
  na zwykły PNG (usuwa `acTL`/`fcTL`/`fdAT`) — użyj `--strip safe` (albo `-s`, alias) zamiast `all`, ta
  opcja explicite zachowuje chunki animacji.
- **Bardzo duże pliki rastrowe (mapy, tekstury 8K+) w pipeline z twardym limitem czasu** → ustaw
  `--timeout` i/albo `--max-raw-size`, inaczej poziomy 4–6 z Zopfli potrafią liczyć się w minutach
  (patrz sekcja 6, wydajność).

## 3. Uruchamianie na serwerze Danaco

### 3.1 Polecenie i wersja

```
oxipng --version   →  oxipng 10.2.1
```
Polecenie jest w PATH przez `/danaco-nexus/danaco-programs/bin/oxipng`. Bez modeli, bez danych zewnętrznych — to
samodzielny plik binarny Rust, nic do pobrania, nic do skonfigurowania.

### 3.2 Katalog programu

Binarka faktyczna leży w **`/danaco-nexus/danaco-programs/grafika/oxipng/program/`**, `/danaco-nexus/danaco-programs/bin/oxipng`
jest do niej dowiązaniem. `oxipng` nie czyta żadnych plików modeli/danych — jedyna ścieżka, która ma
znaczenie, to plik(i) wejściowe podane w poleceniu.

### 3.3 Tryb pracy

Bez okna, tylko CPU, wielowątkowy z automatu (`--threads` domyślnie = liczba rdzeni logicznych). Dla
pojedynczych małych i średnich plików (do kilku MB, poziomy 0–4) narzut jest pomijalny — nie trzeba
`nice`/`ionice`. Dla **wsadów** dużej liczby plików albo poziomu **max + `-z`/`--zopfli`** na dużych
plikach: uruchamiaj z `nice -n 19 ionice -c3` i rozważ `--timeout` (sekcja 6) — to serwer produkcyjny
ze współdzielonym, ograniczonym miejscem na dysku, licz się z innymi zadaniami w tle.

## 4. Przegląd opcji istotnych w praktyce

- `-o, --opt <0-6|max>` — **najważniejsza opcja**. Poziom kompromisu szybkość/rozmiar:
  - `0`–`1`: bardzo szybkie, umiarkowany zysk — do podglądu/iteracji.
  - `2` (**domyślny**): szybkie, dobra kompresja — sensowny wybór domyślny dla wsadów.
  - `3`–`4`: wolniejsze (`--brute-level`/`--brute-lines` włączone), wyraźnie lepszy wynik na grafice
    płaskiej — **zalecany poziom dla finalnego wdrożenia** pojedynczych ważnych plików (logo, hero
    image).
  - `5`–`6`/`max`: najsilniejsze, malejące zyski względem czasu; łącz z `-z` (Zopfli) tylko dla małych,
    ważnych plików (ikony, favicony) — na dużym pliku `-z` bywa rzędu sekund-minut (przepis 4).
- `-r, --recursive` + `--dir <katalog>` — wsadowe przetwarzanie całego drzewa katalogów na wyjście do
  osobnego katalogu (nie nadpisuje wejścia, ale **nie zachowuje struktury podkatalogów** — spłaszcza).
- `-s` / `--strip safe` — usuwa zbędne metadane, zachowując te wpływające na wygląd (`cICP`, `iCCP`,
  `sRGB`, `pHYs`, `acTL`/`fcTL`/`fdAT` czyli animację). **Bezpieczny domyślny wybór** do produkcji web.
- `--strip all` — usuwa też chunki animacji APNG (konwertuje do statycznego PNG) — używaj świadomie.
- `-a, --alpha` — dodatkowa optymalizacja kanału alfa (zmienia kolor w pikselach w pełni przezroczystych,
  bo tam jest niewidoczny) — daje dodatkowy, choć mniejszy zysk na grafice z przezroczystością
  (przepis 7: 2816 vs 2800 B — różnica bywa niewielka, ale bezkosztowa).
- `-d, --dry-run` — pokazuje, ile zaoszczędzi, **bez zapisu** — używaj przed nadpisaniem ważnego pliku.
- `--force` — zapisuje wynik, nawet gdyby wyszedł większy niż wejście (rzadkie, ale możliwe przy już
  zoptymalizowanych plikach + dodatkowych transformacjach).
- `-t, --threads N` / `--sequential` — ogranicz wątki na współdzielonym serwerze produkcyjnym.
- `--timeout SEK` i `--max-raw-size ROZMIAR` — twarde ograniczenia czasu/rozmiaru dla automatyzacji bez
  nadzoru (przepis 9).
- `--stdout` — wynik na standardowe wyjście zamiast pliku, do potoków.

## 5. Przepisy krok po kroku (przetestowane na tym serwerze)

Katalog prób: `.../skille/oxipng/proby/`. Obrazy testowe wygenerowane `magick` (gradient z tekstem —
`plaski.png`, „zdjęcie” z szumem plazmowym — `photo_szum.png`, ikona RGBA z okręgiem — `ikona_alpha.png`).

### Przepis 1 — kompresja domyślna (poziom 2) grafiki płaskiej

```bash
oxipng -o 2 plaski.png
```
Wynik: `27.1 KiB → 20.9 KiB`, zaoszczędzone `6.21 KiB (22.93%)`, plus komunikat „Removing bKGD chunk as
it no longer matches the image data” (chunk tła stał się nieaktualny po redukcji — usunięty
automatycznie, bezpiecznie). Czas: `0m0.059s`.

### Przepis 2 — próba na sucho przed nadpisaniem ważnego pliku

```bash
oxipng -o 2 -d plaski.png
```
Ten sam wynik liczbowy co przepis 1, ale z dopiskiem „Dry run, no changes saved” — plik **nie** został
zmieniony. Zawsze uruchamiaj `-d` jako pierwszy krok na plikach, których nie masz kopii zapasowej.

### Przepis 3 — poziom max ze strip safe (finalne wdrożenie)

```bash
oxipng -o max -s plaski.png
```
Wynik: `27.1 KiB → 16.8 KiB`, zaoszczędzone `10.3 KiB (37.96%)` — wyraźnie lepiej niż poziom 2 (22,93%).
Czas: `0m0.233s` (wciąż poniżej pół sekundy na obrazie 800×600) — na grafice płaskiej `max` prawie zawsze
warto, koszt czasowy jest niski.

### Przepis 4 — Zopfli na małym, ważnym pliku (ikona/favicon)

```bash
oxipng -o max -z ikona_alpha.png
```
Wynik: `3.26 KiB → 2.42 KiB` (25,73%). Czas: `0m3.431s` — **znacznie wolniej** niż bez `-z` (por.
przepis 3: ułamek sekundy), mimo pliku 8× mniejszego niż `plaski.png`. Zopfli jest rzędu wielkości
wolniejszy niż zwykły DEFLATE — używaj go tylko na małych, powtarzalnie serwowanych plikach (favicony,
ikony UI, logo w stopce), nigdy hurtowo na całym katalogu dużych obrazów.

### Przepis 5 — wsad rekurencyjny z osobnym katalogiem wyjściowym

```bash
mkdir -p wejscie/podkatalog wyjscie
cp plaski.png wejscie/a.png
cp ikona_alpha.png wejscie/podkatalog/b.png
oxipng -o 2 -r --dir wyjscie wejscie
```
Wynik: `Files processed: 2/2`, `30.3 KiB → 23.6 KiB (22.19%)`. Uwaga: `wyjscie/a.png` i `wyjscie/b.png`
lądują **obok siebie** w płaskim katalogu `wyjscie/` — struktura `podkatalog/` z wejścia **nie** została
zachowana. Jeśli struktura ma znaczenie, przetwarzaj katalogi osobno albo nadpisuj w miejscu (bez
`--dir`).

### Przepis 6 — `--strip all` kontra `--strip safe` (różnica rozmiaru)

```bash
oxipng -o 2 --strip all plaski.png    # 21 159 B
oxipng -o 2 plaski.png                # 21 372 B (domyślne: zachowaj to, co ważne)
```
Różnica u nas: 213 B (ok. 1%) na obrazie bez APNG/ICC — na plikach z profilem barw (`iCCP`) albo
metadanymi EXIF różnica bywa dużo większa. `--strip all` daje trochę więcej, ale usuwa też profil
kolorów (`iCCP`) — dla materiału druku/marki, gdzie profil ICC ma znaczenie, zostań przy `-s`/`safe`.

### Przepis 7 — optymalizacja kanału alfa

```bash
oxipng -o 2 -a ikona_alpha.png    # 2816 B
oxipng -o 2 ikona_alpha.png       # 2800 B (bez -a, ta konkretna próbka)
```
Na tej próbce `-a` akurat nie pomogło (nawet nieznacznie „przeszkodziło” — różne strategie filtrów
trafiają różnie zależnie od zawartości), ale opcja jest bezkosztowa czasowo i **nigdy nie zmienia
widocznego wyglądu** (piksele w pełni przezroczyste są niewidoczne niezależnie od zapisanego koloru) —
testuj oba warianty na docelowej grafice i wybierz mniejszy.

### Przepis 8 — wynik na stdout (do potoku)

```bash
oxipng -o 2 --stdout plaski.png > wynik.png
```
Przydatne w skryptach, gdy plik wynikowy ma trafić od razu do innego polecenia (np. `curl --upload-file
-` albo dalszego przetwarzania) bez pliku pośredniego na dysku.

### Przepis 9 — twardy limit rozmiaru w automatyzacji bez nadzoru

```bash
oxipng -o 2 --max-raw-size 100KB -d photo_szum.png
```
Wynik: `Skipped: File exceeds the maximum size (100000 bytes)`, `Files processed: 0/1`. Przydatne jako
zabezpieczenie w pipeline agenta: gdy ktoś wrzuci przypadkiem gigantyczny PNG (tekstura, mapa), zamiast
zawiesić zadanie na kilka minut, `oxipng` pomija plik z jasnym komunikatem. Uzupełnij o `--timeout SEK`
dla dodatkowego twardego limitu czasu niezależnie od rozmiaru.

### Przepis 10 — PNG na treści fotograficznej: dlaczego sam `oxipng` nie wystarcza

```bash
oxipng -o 2 photo_szum.png
```
Wynik: `2.44 MiB → 2.42 MiB`, zaoszczędzone zaledwie `13.4 KiB (0.54%)`. Podniesienie do poziomu `4` z
`-t 2` (dwa wątki) dało `0.54%` — praktycznie bez zmian (`2540320` vs `2540353` bajtów). **Wniosek
praktyczny**: na obrazach z szumem/teksturą fotograficzną bezstratna kompresja PNG ma twardy sufit —
dane po prostu nie mają powtarzalnej struktury do wykorzystania. Nie trać czasu na wyższe poziomy
`oxipng` na takiej treści — przejdź do przepisu 11.

### Przepis 11 — łańcuch `pngquant` + `oxipng` dla treści fotograficznej w PNG

```bash
pngquant --quality=65-85 --force --output photo_quant.png photo_szum.png
oxipng -o 4 photo_quant.png
```
Wynik: `pngquant` samo zredukowało `2.44 MiB → 274 KiB` (redukcja palety do ok. 256 kolorów, stratna, ale
w zakresie jakości 65–85 zwykle niewidoczna na oko), `oxipng` na tym wyniku doszlifował do `252 KiB`
(dodatkowe `8.09%`). Łącznie: **niemal 10× mniejszy plik** niż `oxipng` samo (przepis 10). To standardowy
łańcuch, gdy PNG jest **wymaganym** formatem wyjściowym (np. przez zewnętrzny system, który nie przyjmuje
WebP) dla obrazu ze szczegółami fotograficznymi.

### Przepis 12 — kiedy PNG to zły wybór formatu: porównanie z WebP

```bash
cwebp -q 80 photo_szum.png -o photo.webp
```
Wynik: `48 372 B` — **mniejszy niż sam skwantowany + zoptymalizowany PNG** (`252 KiB` z przepisu 11) przy
podobnej jakości wizualnej (q80). Wniosek: jeśli format wyjściowy nie jest z góry narzucony na PNG (np.
gdy dopuszczalny jest WebP/AVIF na stronie), dla treści fotograficznej **zacznij od WebP/AVIF**, nie od
PNG + optymalizacji — `oxipng` jest narzędziem właściwym dla grafiki, nie dla zdjęć.

### Przepis 13 — zamiast `optipng` i `ect` (wycofane 02.10.2026): odpowiedniki i naprawa CRC

Próba audytu 02.10.2026 (zdjęcie 512² i grafika 1200² z alfą, oryginały 396 493 / 365 659 B):

| Program | Czas łącznie | Rozmiar a / b |
|---|---:|---|
| `oxipng -o 2` 10.2.1 | 0,87 s | 234 718 / 341 141 |
| `optipng -o2` 7.9.1 | 2,94 s | 241 723 / 365 599 |
| `zopflipng` | 17,23 s | 235 415 / **335 987** |
| `ect` 0.9.5 | — | segfault (kod 139) przy poziomie domyślnym i `-9`; działa tylko `-1` |

Wniosek: `optipng` jest 3,4× wolniejszy i daje większe pliki, `ect` jest niesprawny dla PNG — oba
zdjęte z rejestru (systemowy `/usr/bin/optipng` jeszcze istnieje, nie używaj go w nowych przepisach).
Ostatnie procenty daje `zopflipng` (skill `kompresja-obrazu-maksymalna`) albo `oxipng -o max -z`.

| Dawna opcja `optipng` | `oxipng` |
|---|---|
| `-o2` … `-o7` | `-o 2` … `-o 6`, `-o max` |
| `-simulate` | `-d`/`--dry-run` („Dry run, no changes saved”) |
| `-out plik` / `-dir kat` | `--out plik` / `--dir kat` |
| `-strip all` | `--strip all` (zwykle lepiej `--strip safe`) |
| `-nx`, `-nc`, `-nb`, `-np` | `--nx`, `--nc`, `--nb`, `--np` (oraz `--ng`: bez zmiany na/z odcieni szarości) |
| `-fix` | `--fix` (pomija kontrolę CRC; wynik zawsze z poprawnymi sumami) |
| `-preserve` | `-p`/`--preserve` |

Naprawa PNG z błędną sumą CRC (sprawdzone 02.10.2026 na pliku z uszkodzonym CRC chunku IDAT):

```bash
oxipng -q -o 2 --out wynik.png zly.png; echo $?
# zly.png: CRC mismatch in IDAT chunk; May be recoverable by using --fix   → kod 1, brak pliku
oxipng -o 2 --fix --force --out naprawiony.png zly.png
magick compare -metric AE wzorzec.png naprawiony.png null:   # 0 = piksele jak przed uszkodzeniem
```

`--force` jest potrzebne, bo naprawiony plik bywa większy od uszkodzonego (tu 539 wobec 501 B) i bez
niego `oxipng` nic nie zapisze („could not be optimized further”). Uszkodzony oryginał zachowaj
(`--out`, nie w miejscu); przy uciętych danych obrazu `--fix` nie pomoże — obejrzyj wynik.

## 6. Jakość, wydajność, limity, pułapki

- **Poziom domyślny na produkcję**: dla materiałów marki Danaco (logo, ikony interfejsu, elementy
  landing page) minimum to `-o 4 -s`, docelowo `-o max -s` (`-z` dodatkowo tylko dla favicon/logo
  serwowanych z każdej strony — koszt Zopfli jednorazowy przy buildzie, zysk powtarzany przy każdym
  żądaniu). Poziom `2` (domyślny binarki) jest OK do szybkiego podglądu w trakcie pracy, **nie** do
  finalnego wdrożenia.
- **Wydajność na CPU**: grafika płaska do ok. 1 MB — poniżej 0,3 s nawet na `-o max`. Zopfli (`-z`) na
  małym pliku (kilka KB) — już rzędu 3–4 s (przepis 4); ekstrapolując, na dużych plikach `-z` może
  trwać minuty — **nie** stosuj `-z` hurtowo na katalogach, tylko punktowo na kilku najważniejszych
  plikach. Treść fotograficzna nie przyspiesza ani nie zwalnia deterministycznie z poziomem — zysk
  dąży do zera niezależnie od poziomu (przepis 10), więc nie warto podnosić poziomu na takich plikach.
- **Pułapka „bKGD chunk removed”**: to normalny, nieszkodliwy komunikat — chunk tła stał się nieaktualny
  względem przetworzonych danych i został bezpiecznie usunięty. Nie traktuj go jako błędu.
- **Pułapka struktury katalogów przy `--dir` + `-r`**: wyjście jest **płaskie** (przepis 5) — pliki o tej
  samej nazwie z różnych podkatalogów nadpiszą się nawzajem w katalogu wyjściowym. Jeśli nazwy plików
  się powtarzają w różnych podkatalogach, przetwarzaj bez `--dir` (nadpisz w miejscu) albo osobno per
  podkatalog.
- **Pułapka APNG + `--strip all`**: zamienia animację w statyczny PNG bez ostrzeżenia poza dokumentacją
  `--help`. Zawsze `-s`/`--strip safe`, jeśli plik może być animowany, a nie masz pewności.
- **Limit pamięci/czasu w automatyzacji**: `--max-raw-size` i `--timeout` to jedyne wbudowane
  zabezpieczenia — bez nich pojedyncze polecenie `oxipng -o max -z` na bardzo dużym pliku (tekstura 8K)
  może zająć zasoby na długo. W skryptach agenta bez nadzoru człowieka **zawsze** ustawiaj któreś z nich.
- **`--force` jako pułapka cichej regresji**: bez `--force` `oxipng` nigdy nie zapisze pliku większego
  niż wejście — to dobre zabezpieczenie domyślne; nie wyłączaj go bez konkretnego powodu (np. gdy chcesz
  ujednolicić metadane kosztem paru bajtów).

## 7. Łączenie z innymi programami i weryfikacja wyniku

- **Eksport → `oxipng`**: dowolny eksporter PNG (`magick`, `inkscape`, `blender`, `resvg`, `sharp`,
  zrzut z Figmy/`chrome`) → zawsze domknij łańcuch `oxipng -o max -s` jako ostatni krok przed wdrożeniem.
- **`pngquant` → `oxipng`**: dla treści z odcieniami/fotografii w PNG — patrz przepis 11. Kolejność ma
  znaczenie: quantyzacja **przed** optymalizacją bezstratną (odwrotna kolejność nic nie da, bo `oxipng`
  nie zmienia liczby kolorów).
- **`svgo`/`danaco-ikona` (SVG) vs `oxipng` (PNG)**: to różne warstwy tego samego problemu — jeśli obraz
  źródłowy jest wektorowy (ikona, logo, diagram), zostań w SVG jak najdłużej i renderuj do PNG (`resvg`/
  `rsvg-convert`) dopiero na końcu, potem `oxipng`. Nie konwertuj SVG→PNG wcześniej niż to konieczne.
- **Weryfikacja wyniku**: `magick identify -format '%wx%h %[colorspace] alfa=%A\n' plik.png` potwierdza
  wymiary/przestrzeń barw/obecność alfa nie uległy zmianie; wizualne porównanie `magick compare -metric
  AE oryginal.png po_oxipng.png diff.png` powinno zwrócić `0` (zero różniących się pikseli — bo kompresja
  jest bezstratna, to twardy test regresji w CI). Sprawdź też realny rozmiar pliku (`ls -la` albo
  `du -h`) i porównaj z raportem `oxipng` — powinny się zgadzać.
- **W CI/automatyzacji**: `oxipng -o 4 -s --force -d *.png` (dry-run + force) jako krok „ile
  zaoszczędzimy”, potem bez `-d` jako krok zapisu — pozwala zalogować oszczędność przed i po bez
  podwójnego przetwarzania.

## 9. Pliki tymczasowe i praca w miejscu

- **oxipng domyślnie działa W MIEJSCU** (nadpisuje wejście) — pracuj na KOPII w `$TMPDIR` =
  `/danaco-nexus/danaco-cache/konta/admin/tmp` albo użyj `--out PLIK`/`--dir KATALOG`. NIGDY nie optymalizuj plików
  wprost w `~` (0750) ani w `/danaco-nexus/danaco-programs`.
- **`--dir KATALOG`** (z `-r`) kieruje wyniki do osobnego katalogu, zostawiając oryginały — wzorzec
  wsadowy; wynik do `$TMPDIR`/projektu.
- **Bezstanowy**, ale **wielowątkowy** — używa wszystkich rdzeni domyślnie; na współdzielonym serwerze
  rozważ `--threads N` dla dużego wsadu, by nie zająć całego CPU.
- **`--strip safe` vs `all`:** `safe` usuwa bezpiecznie usuwalne kawałki (metadane), ZACHOWUJĄC te
  wpływające na wygląd (profil kolorów ICC); `all` usuwa więcej (w tym ICC) — do druku, gdzie kolor
  krytyczny, NIE używaj `all`.

## 10. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| oryginał nadpisany | oxipng działa w miejscu domyślnie | pracuj na kopii albo `--out`/`--dir`; brak wbudowanego backupu |
| zniknął profil kolorów ICC | `--strip all` usunął go | `--strip safe` (zachowuje ICC), nie `all`, gdy kolor ważny |
| za wolno na dużym wsadzie | `-o max`/`-z` (zopfli) są kosztowne | `-o 2`/`-o 4` do wsadu; `-o max`/`-z` tylko dla pojedynczych ważnych plików; `--threads` |
| wynik większy niż z pngquant | oxipng jest BEZSTRATNY (nie redukuje kolorów) | do stratnej redukcji palety → `pngquant`; oxipng zachowuje piksele |
| ostatnie procenty nieosiągalne | `-o max` to granica bezstratnego DEFLATE/zopfli oxipng | `zopflipng` (jeszcze wolniejszy) dla ostatnich procentów |
| `Permission denied` przy zapisie | zapis do `~` (0750) | `--out "$TMPDIR/..."`; pracuj z `$TMPDIR` |
| APNG (animacja) uszkodzona | zła obsługa animacji przy agresywnych opcjach | oxipng obsługuje APNG, ale weryfikuj wynik wizualnie |
| brak zysku na już zoptymalizowanym PNG | plik już minimalny | to nie błąd; oxipng zostawia bez zmian |

## 11. Checklista

1. `export TMPDIR=/danaco-nexus/danaco-cache/konta/admin/tmp`; pracuj na KOPII albo `--out`/`--dir`, nie w `~`.
2. **oxipng to domyślny wybór do PNG** (próba audytu 02.10.2026: 0,87 s wobec 2,94 s `optipng -o2`, mniejsze pliki).
3. Poziom: `-o 2`/`-o 4` do wsadu; `-o max` (+ `-z` zopfli) dla pojedynczych krytycznych plików.
4. `--strip safe` (metadane, ZACHOWUJE ICC); `--strip all` tylko gdy profil kolorów zbędny.
5. `-a`/`--alpha` optymalizuje kanał alfa; `-r --dir` do wsadu katalogu.
6. Duży wsad na współdzielonym serwerze → `--threads N` (nie zajmuj całego CPU).
7. Stratna redukcja palety → `pngquant`; ostatnie procenty → `zopflipng`; oxipng jest bezstratny.
8. Wynik do `$TMPDIR`/projektu; weryfikacja rozmiaru (`ls -l`) i bezstratności (`magick compare` = 0).
9. APNG obsługiwane — weryfikuj animację wizualnie po optymalizacji.
10. Uszkodzone CRC → `--fix --force --out` (przepis 13); `optipng` i `ect` wycofane 02.10.2026.

## 12. Ścieżka nauki

1. **Domyślny wybór.** `oxipng -o2 kopia.png` (na kopii!) — wielowątkowy, szybszy i zwykle skuteczniejszy
   niż optipng (zweryfikowano, przepis 13). Zrozum pracę w miejscu (backup!).
2. **Poziomy i strip.** `-o 2/4/max`, `-z` (zopfli), `--strip safe` vs `all` (pułapka ICC).
3. **Wsad.** `-r --dir` (oryginały nietknięte), `--threads` na współdzielonym serwerze.
4. **Alfa i APNG.** `-a` (kanał alfa), obsługa animacji.
5. **Wybór narzędzia.** oxipng (bezstratny, domyślny) vs pngquant (stratny, mocniejszy) vs zopflipng
   (ostatnie procenty); `optipng`/`ect` wycofane (przepis 13).
6. **Weryfikacja.** Rozmiar + `magick compare` (0 różnic = bezstratne).
7. **Integracja.** Łańcuch grafiki (źródło → oxipng → audyt Lighthouse `unlighthouse-ci`); `pngquant` +
   oxipng dla maksymalnej redukcji tam, gdzie strata palety dopuszczalna.

## 13. Licencja

`oxipng` jest open source na licencji **MIT** — bez ograniczeń użycia komercyjnego ani wymogu
przypisania w materiale końcowym (choć zachowanie informacji o narzędziach w wewnętrznej dokumentacji
projektu jest dobrą praktyką). Program nie zawiera żadnych modeli AI ani danych z osobną licencją — całe
przetwarzanie jest deterministyczne i lokalne.
