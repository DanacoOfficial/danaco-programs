---
name: regresja-wizualna-obrazow
description: Paczka trzech narzędzi do automatycznego wykrywania różnic wizualnych między obrazami — odiff (bardzo szybkie porównanie piksel po pikselu z obrazem różnic i kodem wyjścia do CI), dssim (percepcyjna różnica SSIM w przestrzeni Lab, wieloskalowo, czuła na to, co faktycznie widzi człowiek) i reg-cli (porównanie całych katalogów zrzutów ekranu „przed/po" z raportem HTML). Sięgaj po ten skill, gdy pada „sprawdź, czy wygląd strony/grafiki się nie zepsuł po zmianie", „regresja wizualna", „porównaj dwa zrzuty ekranu", „czy te dwa obrazy są identyczne", „zbuduj bramkę jakości dla wielu stron naraz" — czyli automatycznej weryfikacji „czy coś się wizualnie zmieniło" bez ręcznego oglądania każdego pliku.
license: Trzy niezależne licencje open source — szczegóły przy każdym programie w sekcji 6. Wszystkie dopuszczają użycie komercyjne bez ograniczeń.
---

# Regresja wizualna: odiff, dssim, reg-cli

## 0. Dlaczego te trzy programy razem

Wszystkie trzy odpowiadają na to samo pytanie — „czy obraz B różni się od obrazu A, i jeśli tak, to
gdzie/jak bardzo" — ale każdy z innej strony: **odiff** to najszybszy, binarny werdykt piksel-po-pikselu z
kodem wyjścia gotowym do CI; **dssim** liczy różnicę tak, jak faktycznie postrzega ją ludzkie oko
(percepcyjna metryka SSIM), więc dwa obrazy różniące się dla `odiff` mogą dostać niską, nieistotną ocenę w
`dssim`, jeśli różnica jest niezauważalna wzrokowo; **reg-cli** operuje wyżej — na całych **katalogach**
zrzutów ekranu z wielu stron naraz, z czytelnym raportem HTML dla człowieka. Razem tworzą kompletny zestaw
do bramki jakości „nic się nie popsuło wizualnie" na poziomie pojedynczego obrazu i całej witryny.

## 1. Uruchamianie na serwerze Nexusa i warunki pracy agenta

```
odiff --version
dssim  # (wersja w nagłówku --help: 3.4.0)
reg-cli --help | head -1
```

`odiff` i `reg-cli`: `/danaco-nexus/danaco-programs/bin/odiff`, `/danaco-nexus/danaco-programs/kod/node/bin/reg-cli` (Node,
zainstalowane globalnie — inaczej niż większość narzędzi Node na serwerze, które mają owijkę w `bin/` z
ustawionym `CHROME_PATH`/`PLAYWRIGHT_BROWSERS_PATH`; `reg-cli` **nie** potrzebuje przeglądarki, sam tylko
porównuje gotowe pliki graficzne). `dssim`: `/danaco-nexus/danaco-programs/bin/dssim` (binarium Rust,
`/danaco-nexus/danaco-programs/grafika/dssim/program/dssim`). Żaden nie łączy się z siecią, nie potrzebuje modeli,
praca w pełni bezokienna, wyłącznie CPU. Operacje na obrazach kilkuset KB trwają dziesiątki milisekund do
pojedynczych sekund (zależnie od rozdzielczości i liczby porównywanych plików) — `nice`/`ionice`/`timeout`
niepotrzebne przy typowej pracy z zrzutami stron.

**Zrzuty do porównań** (sprawdzone 02.10.2026): `chrome --headless=new --no-sandbox --hide-scrollbars
--window-size=800,500 --screenshot=… file://…` daje **powtarzalny obraz bajt w bajt** przy dwóch
przebiegach tej samej strony (`cmp` bez różnic) — przy stałym rozmiarze okna, skali i czcionkach można
porównywać ściśle (próg 0). Strony z animacjami, datami i reklamami: ignorowane regiony (`odiff -i`)
albo zamrożenie treści przed zrzutem (WebdriverIO/Playwright).

## 2. odiff — najszybsze porównanie piksel po pikselu

### Do czego i kiedy

`odiff` (Rust/OCaml, silnik z AVX-512 gdy dostępny) porównuje dwa obrazy tej samej wielkości piksel po
pikselu, zwraca liczbę i procent różniących się pikseli, opcjonalnie zapisuje obraz różnic, i **kończy
proces odpowiednim kodem wyjścia** zaprojektowanym pod automatyzację: `0` = identyczne, `21` = różne
wymiary (z `--fail-on-layout`), `22` = znaleziono różnice pikseli. To najszybszy wybór do prostej bramki
„tak/nie" w skrypcie czy pipeline CI.

**Kiedy NIE używać:** ocena, czy różnica jest **zauważalna dla człowieka** (np. przesunięcie antyaliasingu
o 1 piksel matematycznie to różnica, ale wizualnie niezauważalna) → `dssim` (sekcja 3) liczy percepcyjnie,
nie binarnie; porównanie **wielu par plików naraz** zorganizowanych w katalogi z raportem dla człowieka →
`reg-cli` (sekcja 4).

### Opcje istotne w praktyce

| Opcja | Działanie |
|---|---|
| `odiff BAZOWY PORÓWNYWANY [ROZNICA]` | podstawowe wywołanie, trzeci argument opcjonalny |
| `-t, --threshold N` | próg czułości koloru (0,0–1,0, domyślnie 0,1) — wyżej = mniej czuły |
| `--fail-on-layout` | traktuj różne wymiary jako błąd (kod 21) zamiast automatycznego niepowodzenia bez tej flagi |
| `--parsable-stdout` | wynik jednowierszowy `liczba;procent` do parsowania w skrypcie |
| `--diff-mask` | obraz różnic tylko z różniącymi się pikselami na przezroczystym tle |
| `-i, --ignore "x1:y1-x2:y2"` | ignoruj region (np. zegar, licznik, data) — **separator to dwukropek między x i y**, przecinek między kolejnymi regionami |
| `--aa, --antialiasing` | ignoruj piksele antyaliasingu w porównaniu |
| `--diff-color HEX` | kolor podświetlenia różnic w obrazie wynikowym |
| `--reduce-ram-usage` | mniej pamięci kosztem szybkości (duże obrazy na współdzielonym serwerze) |

### Przepisy (przetestowane)

**1. Obrazy identyczne — bramka „nic się nie zmieniło"**
```
odiff original.png identyczny.png
```
Wynik próby: `Images are identical`, **kod wyjścia 0**.

**2. Obrazy różne — z obrazem różnic**
```
odiff original.png zmieniony.png diff.png
```
Wynik próby: `Found 1321 different pixels (1.10%)`, **kod wyjścia 22**, `diff.png` (7203 B) z podświetlonymi
różnicami.

**3. Wysoki próg tolerancji — drobne różnice ignorowane**
```
odiff --threshold 0.5 original.png zmieniony.png diff_prog.png
```
Wynik próby: `Images are identical` (kod 0) — ta sama para plików co przepis 2, ale przy podniesionym
progu różnica koloru uznana za nieistotną. Dobór progu to decyzja projektowa: zbyt niski próg generuje
fałszywe alarmy przy nieznacznej kompresji/antyaliasingu, zbyt wysoki przepuszcza realne regresje.

**4. Wynik maszynowy do parsowania w skrypcie**
```
odiff --parsable-stdout original.png zmieniony.png diff2.png
```
Wynik próby: `1321;1.10` (liczba pikseli i procent oddzielone średnikiem) — gotowe do `cut -d';' -f2` w
skrypcie bramki jakości bez parsowania zdania w naturalnym języku.

**5. Różne wymiary jako błąd twardy**
```
odiff --fail-on-layout original.png inny_rozmiar.png diff3.png
```
Wynik próby: `Images have different dimensions`, **kod wyjścia 21** — odróżnialny od kodu 22 (różnice
pikseli przy tym samym rozmiarze), przydatne do osobnej obsługi „strona ma inny układ" vs „strona ma
drobne różnice treści" w skrypcie CI.

**6. Ignorowanie stałego regionu (np. zegar, licznik odwiedzin)**
```
odiff -i "340:10-390:50" original.png zmieniony.png diff_ignor.png
```
Wynik próby: `Found 250 different pixels (0.21%)` (spadek z 1321 do 250 względem przepisu 2 — większość
różnicy leżała w ignorowanym regionie), kod wyjścia nadal 22 (pozostałe różnice poza regionem). **Pułapka
potwierdzona testem:** separator współrzędnych to **dwukropek** (`x:y`), nie przecinek — zapis
`"340,10-390,50"` kończy się błędem `Error: Invalid ignore regions format`; poprawny wzorzec to
`x1:y1-x2:y2`, a kilka regionów oddziela się przecinkami między całymi parami: `"x1:y1-x2:y2,x3:y3-x4:y4"`.

**7. Maska różnic na przezroczystym tle (nakładka zamiast pełnego obrazu)**
```
odiff --diff-mask original.png zmieniony.png diff_mask.png
```
Wynik próby: `Found 1321 different pixels (1.10%)`, kod 22, `diff_mask.png` — PNG RGBA 400×300 z kanałem
alfa (potwierdzone `file`), gdzie widoczne są **tylko** różniące się piksele, reszta w pełni przezroczysta.
Przydatne do nałożenia bezpośrednio na oryginał w dalszym kroku (`magick original.png diff_mask.png
-composite podglad.png`) zamiast osobnego, pełnowymiarowego obrazu różnic obok oryginału — czytelniejsze
przy przeglądzie wielu drobnych zmian na jednej, złożonej stronie.

## 3. dssim — percepcyjna różnica SSIM

### Do czego i kiedy

`dssim` liczy różnicę dwóch obrazów metodą **SSIM** (Structural Similarity) w przestrzeni barw **Lab**,
**wieloskalowo** — czyli bliżej temu, jak różnicę faktycznie postrzega człowiek, w przeciwieństwie do
surowego porównania wartości pikseli RGB. Wynik to pojedyncza liczba: **0 = identyczne**, wyższa wartość =
większa postrzegana różnica (skala nie jest procentem pikseli jak w `odiff`, tylko metryką strukturalną).
Klasyczne zastosowanie: dobór **najniższej jakości kompresji, przy której różnica nie jest jeszcze
widoczna** — coś, czego `odiff` (licząc dosłowne różnice pikseli) nie potrafi ocenić równie trafnie, bo
kompresja JPEG zmienia praktycznie każdy piksel nieznacznie, co dałoby w `odiff` wysoki procent różnicy
mimo wizualnej nierozróżnialności.

**Kiedy NIE używać:** potrzebujesz **binarnego** kodu wyjścia do prostej bramki CI („różni się czy nie") →
`odiff` ma czytelniejsze kody wyjścia (0/21/22) niż interpretacja progu liczby zmiennoprzecinkowej z
`dssim`; potrzebujesz raportu dla **wielu par plików w katalogach** → `reg-cli`. `dssim` sam w sobie
zwraca zawsze kod wyjścia 0 przy poprawnym porównaniu (nawet gdy obrazy bardzo się różnią) — informacja o
skali różnicy jest wyłącznie w wartości liczbowej na stdout, nie w kodzie wyjścia, więc do automatycznej
bramki zawsze parsuj liczbę i porównuj ją z ustalonym progiem samodzielnie w skrypcie.

### Przepisy (przetestowane)

**1. Obrazy identyczne**
```
dssim original.png identyczny.png
```
Wynik próby: `0.00000000	identyczny.png` — zero oznacza brak różnicy strukturalnej.

**2. Obrazy różne — wartość liczbowa**
```
dssim original.png zmieniony.png
```
Wynik próby: `0.03417615	zmieniony.png` — mała, ale niezerowa wartość (mały kolorowy okrąg dodany w rogu
obrazu 400×300). Nie ma jednego uniwersalnego progu „akceptowalne/nieakceptowalne" — ustal go empirycznie
dla konkretnego typu materiału (interfejs UI zwykle wymaga niższego progu tolerancji niż zdjęcie
fotograficzne).

**3. Mapa różnic — zachowanie wieloskalowe potwierdzone testem**
```
dssim -o dssim_diff.png original.png zmieniony.png
```
Wynik próby: program **nie tworzy** pojedynczego pliku `dssim_diff.png` — zamiast tego zapisuje **pięć**
plików `dssim_diff.png-0.png` … `dssim_diff.png-4.png`, po jednym na każdą skalę algorytmu wieloskalowego
SSIM (od najdrobniejszej do najgrubszej struktury obrazu). Przy automatyzacji nie zakładaj jednej,
konkretnej nazwy pliku wynikowego z `-o` — sprawdzaj wzorzec `PODANANAZWA-*.png` albo iteruj po plikach z
podanym prefiksem.

**4. Porównanie jednego oryginału z wieloma wariantami naraz**
```
dssim original.png identyczny.png zmieniony.png inny_rozmiar.png
```
Wynik próby: program przetworzył pierwsze dwa porównania poprawnie (`0.00000000` i `0.03417615`), a dla
trzeciego pliku o innym rozmiarze zwrócił czytelny błąd `error: Image inny_rozmiar.png has a different
size (200x150) than original.png (400x300)` i **zakończył się na tym błędzie** (nie kontynuował dalej,
gdyby były kolejne pliki) — sprawdzaj wszystkie porównywane obrazy pod kątem identycznego rozmiaru
**przed** wywołaniem wsadowym, `dssim` nie skaluje automatycznie do wspólnego rozmiaru.

## 4. reg-cli — regresja wizualna całych katalogów z raportem HTML

### Do czego i kiedy

`reg-cli` porównuje **dwa katalogi** (`actual` — świeże zrzuty, `expected` — zatwierdzony wzorzec) plik po
pliku po nazwie, z tym samym silnikiem porównania co dla pojedynczych obrazów, ale wyższym poziomem
raportowania: lista plików `pass`/`change`/`new`/`deleted`, raport HTML z podglądem obraz-obok-obrazu i
nakładką różnic, raport JSON do dalszej automatyzacji, tryb `--update` do świadomego zatwierdzenia nowego
stanu jako wzorca po przeglądzie zmian. To narzędzie do regularnego, powtarzalnego procesu „zrzuty
wszystkich stron marki po każdej zmianie szablonu", nie do jednorazowego porównania dwóch plików.

**Kiedy NIE używać:** porównanie **dwóch pojedynczych plików** bez struktury katalogów → `odiff`/`dssim`
prościej; generowanie samych zrzutów ekranu → `shot-scraper`/`playwright`, `reg-cli` tylko porównuje już
istniejące pliki.

### Opcje istotne w praktyce

| Opcja | Działanie |
|---|---|
| `reg-cli ACTUAL EXPECTED DIFF` | trzy argumenty pozycyjne zawsze wymagane, także z `--update` |
| `-U, --update` | po przeglądzie zmian: skopiuj `actual` → `expected` jako nowy wzorzec |
| `-R, --report ŚCIEŻKA` | raport HTML |
| `-J, --json ŚCIEŻKA` | raport JSON (domyślnie `./reg.json`) |
| `-T, --thresholdRate N` | ułamek pikseli, które mogą się różnić, zanim plik uzna się za zmieniony |
| `-S, --thresholdPixel N` | bezwzględna liczba różniących się pikseli jako próg |
| `-M, --matchingThreshold N` | próg YIQ (czułość koloru), 0–1, domyślnie 0 |
| `-A, --enableAntialias` | licz piksele antyaliasingu jako różnicę (domyślnie ignorowane) |
| `-I, --ignoreChange` | zwróć kod 0 nawet przy wykrytych zmianach (tylko raportuj, nie failuj) |
| `-E, --extendedErrors` | traktuj dodane/usunięte pliki też jako niepowodzenie |
| `--junit ŚCIEŻKA` | raport JUnit XML — integracja z systemami CI odczytującymi ten format |
| `-C, --concurrency N` | liczba równoległych porównań (domyślnie 4) |

### Przepisy (przetestowane)

**1. Porównanie katalogów z raportem JSON**
```
reg-cli actual expected diff_katalog --json=wynik.json
```
Wynik próby: konsola pokazuje listę per plik (`✔ pass strona1.png`, `✘ change strona2.png`), **kod
wyjścia 1** (bo wykryto zmianę), `wynik.json` z pełną strukturą: `failedItems`, `passedItems`,
`diffItems`, `expectedItems`, `actualItems` — gotowe do dalszego przetworzenia programowego.

**2. Raport HTML dla człowieka**
```
reg-cli actual expected diff_katalog --report=raport.html
```
Wynik próby: `raport.html` (349 813 B — zawiera osadzone zasoby porównania obraz-obok-obrazu, nie tylko
tekst) gotowy do otwarcia w przeglądarce z wizualnym podglądem różnic per plik.

**3. Tolerancja procentowa różnicy zamiast twardego „każda różnica to zmiana"**
```
reg-cli actual expected diff_katalog2 --thresholdRate 0.1 --json=wynik2.json
```
Wynik próby: przy `--thresholdRate 0.1` (10% pikseli może się różnić) ta sama para plików co w przepisie
1 (różnica 1,10% pikseli) tym razem przechodzi jako **pass**, **kod wyjścia 0** — dobór progu decyduje,
czy drobne, nieuniknione różnice (antyaliasing, subpikselowe przesunięcia czcionek) generują fałszywe
alarmy.

**4. Zatwierdzenie nowego stanu jako wzorca (update)**
```
reg-cli actual expected diff_katalog3 --update
```
Wynik próby: konsola nadal pokazuje `✘ change strona2.png`, ale dodatkowo `✨ your expected images are
updated ✨`, **kod wyjścia 0** (mimo wykrytej zmiany — `--update` zawsze kończy sukcesem, bo to świadoma
akcja zatwierdzenia). Potwierdzone `md5sum`: `expected/strona2.png` po operacji ma **identyczny skrót**
co `actual/strona2.png` — wzorzec faktycznie zaktualizowany. **Pułapka potwierdzona testem:** `--update`
nadal wymaga **wszystkich trzech** argumentów pozycyjnych (`actual expected diff`) — pominięcie katalogu
`diff` kończy się błędem użycia (`please specify actual, expected and diff directories`), mimo że sam
katalog `diff` przy trybie `--update` może pozostać praktycznie pusty/nieużywany.

## 4a. Kalibracja: co liczby naprawdę wykrywają (sprawdzone 02.10.2026)

Karta produktu 800×500 px (zrzut Chrome) porównana z wariantami. `odiff --parsable-stdout`
(`piksele;procent`, kod wyjścia), `dssim` (0 = identyczne):

| Wariant | odiff domyślny | odiff `--aa` | odiff `-t 0.3` | dssim |
|---|---|---|---|---|
| ten sam render drugi raz | 0 (kod 0) | 0 | 0 | 0 |
| zapis przez JPEG q85 | 2765; **0,69%** (22) | 0,69% | 0 (kod 0) | 0,00032 |
| kolor przycisku `#1f4e78`→`#1f4e7a` | 0 (kod 0) | 0 | 0 | 0,000002 |
| kolor przycisku → czerwony | 7711; 1,93% | 1,81% | 1,82% | 0,00698 |
| **cena 39,99 → 34,99 zł** | **98; 0,02%** | 47; 0,01% | 64; 0,02% | **0,00019** |
| przesunięcie całej treści o 1 px | 10762; 2,69% | 4768; 1,19% | 1,58% | 0,01252 |
| inna czcionka (serif) | 14059; 3,51% | 1,82% | 2,39% | 0,03688 |
| usunięty akapit „Darmowa dostawa…” | 1272; 0,32% | 0,17% | 0,24% | 0,01351 |

Wnioski:
- **Zmiana ceny — najważniejsza biznesowo — daje najmniejszy sygnał**: 0,02% pikseli i dssim
  mniejsze niż szum kompresji JPEG. Próg procentowy (np. „regresja powyżej 0,1%”) albo próg dssim
  ją przepuści, a zgłosi nieistotne przesunięcie o 1 px. Progi procentowe nadają się do wykrywania
  zmian układu, nie treści.
- Zasada: deterministyczne zrzuty + **próg 0** (każda różnica do przeglądu) + ignorowane regiony
  dynamiczne; treści krytyczne (ceny, nazwy, kwoty) dodatkowo sprawdzaj asercją tekstową w teście
  e2e (`wdio`), nie obrazem.
- `--aa` usuwa część różnic wygładzania krawędzi (przesunięcie 1 px: 2,69% → 1,19%), ale nie
  maskuje prawdziwych zmian. `-t` (próg koloru) zjada różnice JPEG i drobne odcienie — także
  świadome zmiany koloru marki o 1–2 jednostki.
- Porównuj PNG z PNG; zrzut zapisany choć raz jako JPEG różni się od wzorca na 0,7% pikseli.

**Gdzie jest zmiana** — prostokąt obejmujący wszystkie różniące się piksele:

```bash
magick baza.png cena.png -compose difference -composite -threshold 0 -trim -format '%wx%h%O\n' info:
# 12x12+68+241   ← jedna cyfra ceny; wycinek do raportu: magick cena.png -crop 200x60+20+220 wycinek.png
```

Wydajność na zrzucie 3840×2160 (`hyperfine`): **odiff 106 ms**, **dssim 931 ms** (i ok. 2,5 s CPU) —
do bramek na wielu stronach odiff, dssim do oceny percepcyjnej wybranych par.

## 5. Jakość studyjna, wydajność, limity, pułapki (całej paczki)

- **Trzy różne definicje „różnicy"** — `odiff` liczy dosłowne piksele (szybkie, binarne), `dssim` liczy
  strukturalne podobieństwo percepcyjne (wolniejsze obliczeniowo, ale bliższe ludzkiemu postrzeganiu),
  `reg-cli` opakowuje podobny silnik porównania w warstwę katalogów i raportu. Wybór narzędzia to wybór
  **rodzaju pytania**, nie tylko wygody — „czy jest identyczne bajt-w-bajt" (odiff, threshold 0) różni się
  od „czy wygląda tak samo dla oka" (dssim, próg empiryczny).
- **Separator dwukropek w regionach `odiff`** (sekcja 2, przepis 6) — łatwa pomyłka z przecinkiem używanym
  gdzie indziej w tym samym narzędziu (`--diff-color` przyjmuje hex bez separatora, ale wiele innych
  narzędzi na serwerze — patrz `zint`, `didder` w innych skillach — używa przecinka albo spacji dla list;
  zawsze sprawdzaj dokładny format konkretnego narzędzia zamiast zakładać spójność między programami).
- **`dssim -o` tworzy wiele plików, nie jeden** (sekcja 3, przepis 3) — skrypt automatyzujący musi
  spodziewać się wzorca nazw, nie pojedynczego pliku.
- **`dssim` wymaga identycznych wymiarów obu obrazów** (sekcja 3, przepis 4) — brak automatycznego
  skalowania; dopasuj rozmiary (`magick -resize`) przed porównaniem, jeśli źródła mogą się różnić.
- **`reg-cli --update` zawsze kończy kodem 0** — jeśli wpięty w CI bez przemyślenia, może „ukryć" fakt, że
  ktoś świadomie czy przypadkiem zaktualizował wzorzec; trzymaj krok `--update` jako osobną, ręcznie
  wywoływaną komendę, nie część automatycznego pipeline'u uruchamianego bez przeglądu.
- **Wydajność:** wszystkie trzy narzędzia na obrazach do ok. 400×300 px (typowy zrzut komponentu UI)
  działają w czasie poniżej 100 ms na porównanie; `reg-cli` na katalogu kilkudziesięciu zrzutów pełnych
  stron (kilka MB każdy) może zająć kilka sekund — ustaw `-C`/`--concurrency` odpowiednio do liczby
  rdzeni, jeśli porównujesz dużą witrynę.
- **Antyaliasing jako źródło fałszywych alarmów** — `odiff` domyślnie **liczy** piksele wygładzania
  (sprawdzone: przesunięcie 1 px 2,69% bez `--aa`, 1,19% z `--aa`), `reg-cli` domyślnie je ignoruje
  (`-A` włącza je do porównania). Przy zrzutach z różnych maszyn/wersji przeglądarki dodaj `--aa`;
  przy deterministycznych zrzutach z tej samej maszyny lepiej próg 0 (§4a).

- **`reg-cli` porównuje pliki po nazwie, nie po treści** — plik obecny w `actual`, ale nieobecny w
  `expected` (albo odwrotnie), trafia do list `newItems`/`deletedItems` (JSON, przepis 1) i **nie liczy
  się domyślnie jako niepowodzenie**, chyba że dodasz `-E`/`--extendedErrors`; przy przebudowie struktury
  strony (nowe podstrony, usunięte sekcje) domyślne zachowanie może przepuścić istotną zmianę zakresu bez
  ostrzeżenia — świadomie dodawaj `-E`, jeśli pojawienie się/zniknięcie strony też ma być sygnalizowane
  jako regresja.

## 6. Łączenie z innymi programami i weryfikacja wyniku

- **Pełny łańcuch regresji wizualnej strony:** `shot-scraper`/`playwright` generuje zrzuty „przed" i „po"
  zmianie → `reg-cli actual expected diff --report=raport.html --json=wynik.json` → parsowanie
  `wynik.json` w skrypcie agenta jako bramka „czy wdrożenie zmiany wygląda bezpiecznie".
  Do audytu wielu stron naraz z YAML-em zrzutów zamiast ręcznego wskazywania każdego adresu, patrz skill
  `shot-scraper`.
- **Dobór jakości kompresji bez widocznej straty:** kompresja (`caesiumclt -q N`) w pętli po malejącej
  jakości → `dssim oryginal.png skompresowany.png` po każdej próbie → wybierz najniższe `N`, przy którym
  wartość `dssim` pozostaje poniżej ustalonego progu (patrz też skill `kompresja-i-formaty-obrazow-
  publikacja`, gdzie `dssim` mógłby zweryfikować, że `--lossless`/`-q` faktycznie nie popsuło wyglądu).
- **Weryfikacja wyniku samego porównania:** obraz różnic (`odiff`, `diff.png`) otwórz/podejrzyj
  (`identify`/przegląd wizualny) — czerwone/podświetlone piksele wskazują dokładne miejsce zmiany, nie
  tylko sam fakt jej istnienia.
- **Integracja z CI/skryptami:** kod wyjścia `odiff` (0/21/22) i `reg-cli` (0/1) nadaje się bezpośrednio do
  `&&`/`||` w skrypcie powłoki albo jako warunek w dalszej logice agenta — nie trzeba parsować tekstu
  wyjścia do prostej decyzji „przejść dalej czy zatrzymać się i zgłosić różnicę".

## 7. Licencje

- **odiff**: projekt open source (dmtrKovalenko/odiff), licencja **MIT** — użycie komercyjne bez ograniczeń.
- **dssim** 3.4.0: projekt Kornela Lesińskiego (github.com/kornelski/dssim), **AGPL-3.0** (potwierdzone
  `/danaco-nexus/danaco-programs/grafika/dssim/program/copyright`). AGPL wymaga udostępnienia kodu źródłowego **także
  przy udostępnianiu programu jako usługi sieciowej** (nie tylko przy dystrybucji binarium) — użycie
  wewnętrzne na serwerze Nexusa jako bramka jakości we własnym procesie pracy (bez oferowania `dssim`
  jako usługi stronom trzecim) nie napotyka praktycznych ograniczeń, ale warto mieć świadomość tego
  warunku, gdyby narzędzie miało kiedyś zasilać publicznie dostępną usługę.
- **reg-cli**: część ekosystemu reg-suit, licencja **MIT** — użycie komercyjne bez ograniczeń.

Żaden z trzech programów nie zawiera modeli AI ani danych z osobną licencją.
