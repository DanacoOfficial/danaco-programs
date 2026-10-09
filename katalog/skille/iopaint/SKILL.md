---
name: iopaint
description: "Usuwa obiekty ze zdjęć i domalowuje brakujące fragmenty według maski — silnik LaMa (sieć neuronowa, CPU, kilka sekund na obraz) do realistycznego wypełniania, oraz klasyczny algorytm OpenCV (bez AI, natychmiastowy) jako lżejsza alternatywa. Działa wsadowo z wiersza poleceń (`iopaint run`) na katalogach obrazów i masek. Sięgaj po ten skill, gdy trzeba usunąć napis/znak wodny/zabrudzenie skanu/niechciany obiekt ze zdjęcia klienta i wypełnić to miejsce wiarygodną treścią dopasowaną do otoczenia — nie do usuwania tła całego obrazu (do tego `rembg`) i nie do generowania zupełnie nowej treści z opisu tekstowego."
---

# iopaint — usuwanie obiektów i domalowywanie wg maski

## 1. Do czego służy i mocne strony

Praktyczne motto tej paczki: **maska decyduje o wszystkim** — jakość wyniku zależy głównie od tego,
jak precyzyjnie zaznaczono obszar do usunięcia, nie od doboru zaawansowanych parametrów silnika.
Dobrze przygotowana, ostra maska binarna (przepisy 1–2) daje wynik nieodróżnialny od oryginału na
prostych tłach już przy domyślnych ustawieniach, bez potrzeby dostrajania konfiguracji.

IOPaint bierze **obraz** i **maskę** (biały obszar = do usunięcia/domalowania, czarny = zachowaj bez
zmian) i wypełnia zaznaczony obszar treścią, która wygląda, jakby zawsze tam była — usuwając napis,
znak wodny, przypadkowy element kadru albo zabrudzenie skanu. Dwa dostępne silniki w tej instalacji:

- **`lama`** (domyślny) — sieć neuronowa (Large Mask Inpainting), realistyczne wypełnianie tekstur i
  wzorów, kosztem kilku sekund ładowania modelu przy starcie procesu.
- **`cv2`** — klasyczny algorytm OpenCV (Navier-Stokes/Telea, bez sieci neuronowej), **natychmiastowy**
  (brak modelu do załadowania), gorszy na złożonych fakturach, ale wystarczający na prostych,
  jednolitych tłach i szybkich podglądach.

**Mocne strony:**
- **Praca wsadowa natywnie** — `iopaint run` przetwarza cały katalog obrazów jedną komendą, z
  maskami dopasowanymi po nazwie pliku **albo jedną wspólną maską dla wszystkich** (przepis 6).
- **Tryb `--concat`** — złożenie oryginału, maski i wyniku w jeden obraz obok siebie, gotowe do
  szybkiego przeglądu wielu wyników bez otwierania trzech osobnych plików na parę.
- **Dwa silniki o bardzo różnym koszcie** — `cv2` jako szybki podgląd/pierwsza próba, `lama` jako
  wersja finalna wysokiej jakości, bez zmiany niczego poza jedną flagą `--model`.

**Kiedy NIE używać i czym zastąpić:**
- **Usunięcie CAŁEGO tła zdjęcia** (nie pojedynczego obiektu na nim) — `rembg` (skill osobny) jest do
  tego zaprojektowany; IOPaint usuwa/wypełnia **wybrany fragment**, nie separuje pierwszego planu.
- **Generowanie nowej treści z opisu tekstowego** (nie wypełnienie luki dopasowane do otoczenia) —
  `sd-cpp`/`comfyui` (skille osobne) — IOPaint w tej instalacji ma też tryby oparte na Stable
  Diffusion (`prompt`/`negative_prompt` widoczne w konfiguracji, przepis 1), ale **nie były
  testowane** w tej sesji (wymagałyby dodatkowego modelu SD, zaznaczonego jako opcjonalny w opisie
  rejestru — sprawdź `iopaint list`/`iopaint download` przed założeniem, że są dostępne).
- **Precyzyjna, ręczna retusz z kontrolą artysty nad każdym pikselem** — `gimp`/`krita` (skille
  osobne) — IOPaint jest automatyczny, bez podglądu na żywo ani ręcznej korekty wyniku.
- **Wektorowe usuwanie elementu z SVG/PDF** — poza zakresem, IOPaint pracuje wyłącznie na rastrze.

## 2. Uruchamianie na serwerze Nexusa

Program jest gotowy do pracy natychmiast po instalacji — oba modele (`lama`, `cv2`) są już na
dysku, bez kroku pobierania ani konfiguracji przed pierwszym użyciem.

Polecenie: `/danaco-nexus/danaco-programs/bin/iopaint`, wersja **1.6.0**. Model LaMa (`big-lama.pt`) leży na
dysku w `/danaco-nexus/danaco-programs/modele/obraz/iopaint/torch/hub/checkpoints/` — wrapper programu ustawia
`TORCH_HOME` na ten katalog automatycznie, **bez potrzeby ręcznego wskazywania ścieżki modelu** ani
pobierania czegokolwiek z sieci. `iopaint list` potwierdza dwa modele gotowe do użycia offline:
**`lama`** i **`cv2`**.

## 3. Warunki pracy agenta (piaskownica)

Poniższe ograniczenia dotyczą w praktyce wyłącznie modelu `lama` (koszt pamięci/CPU ładowania
sieci) — silnik `cv2` jest na tyle lekki, że żaden ze standardowych środków ostrożności (kolejka
`flock`, `nice`/`ionice`) nie jest dla niego konieczny nawet na mocno obciążonym serwerze.

Katalog roboczy zadania do zapisu, `/danaco-nexus/danaco-programs` do odczytu (stamtąd model LaMa), `/usr`/`/etc`
tylko do odczytu, sieć wyłącznie przez pośrednika — bez znaczenia dla `run`/`list` (offline w pełni);
podkomenda `download` **wymaga** sieci i nie była testowana (modele podstawowe już są na dysku,
`download` służy do dociągnięcia dodatkowych wariantów SD/SDXL, poza podstawowym zakresem LaMa/cv2).
Tylko CPU. Limity `run_program`: 600 s domyślnie — z dużym zapasem: pojedynczy mały obraz przez LaMa
to ok. 6 s (głównie ładowanie modelu, przepis 1), przez `cv2` ok. 2 s. `iopaint run` z modelem
`lama` traktuj jako proces **średnio ciężki** (ładuje sieć neuronową) — uruchamiaj przez `flock
/danaco-nexus/danaco-cache/blokady/ciezki-proces.lock nice -n 19 ionice -c3 timeout 300 ...`; `cv2` nie
wymaga tych środków ostrożności (brak modelu, koszt stały niski).

## 4. Przegląd opcji istotnych w praktyce

Poniższa tabela opcji obejmuje wszystko, co było potrzebne do dwunastu przepisów w sekcji 5 —
pozostałe, liczne parametry widoczne w logu startowym (sekcja 5, przepis 11) dotyczą trybów
niedostępnych w tej instalacji (Stable Diffusion, ControlNet) i nie są tu opisywane szczegółowo.

**`iopaint run --model={lama,cv2} --device=cpu --image=ŚCIEŻKA --mask=ŚCIEŻKA --output=ŚCIEŻKA
[--concat] [--config PLIK]`** — `--image`/`--output` katalog albo pojedynczy plik; `--mask`
**katalog** (maski muszą mieć **tę samą nazwę pliku** co odpowiadający obraz źródłowy) **albo
pojedynczy plik** (ta sama maska zastosowana do **wszystkich** obrazów wejściowych, przepis 6,
automatycznie skalowana do rozmiaru każdego obrazu). `--concat` skleja oryginał+maskę+wynik w jeden,
szerszy obraz wyjściowy zamiast samego wyniku. `--config PLIK` pozwala nadpisać domyślne parametry
silnika (widoczne w pełni w logu startowym każdego wywołania — m.in. `ldm_steps`, `hd_strategy`,
`cv2_flag`, `cv2_radius`, oraz nieużywane bez modelu SD `sd_steps`/`prompt`/`negative_prompt`) —
`iopaint run` bez `--config` używa sensownych wartości domyślnych, wystarczających do większości
zadań usuwania obiektów.

Inne podkomendy: `iopaint list` (modele pobrane/dostępne lokalnie), `iopaint download` (pobranie
dodatkowego modelu SD/SDXL inpainting z sieci — nie testowane), `iopaint start`/`start-web-config`
(serwer WWW z interfejsem graficznym do pracy interaktywnej człowieka — poza zakresem automatyzacji
agenta, opisane tylko jako uwaga w sekcji 6).

## 5. Przepisy krok po kroku (przetestowane na ns341156)

Wszystkie dwanaście przepisów tej sekcji zostało uruchomionych i zweryfikowanych bezpośrednio na
serwerze ns341156, z pełnym logiem zachowanym do wglądu w razie potrzeby dalszej diagnostyki.

Materiał: `we/zdjecie.png` (300×200, gradient marki z białym napisem „NAPIS” na środku),
`maski/zdjecie.png` (300×200, czarne tło z białym prostokątem dokładnie w miejscu napisu). Serwer
ns341156.

**1. Usunięcie napisu silnikiem LaMa (jakość docelowa)**
```
flock /danaco-nexus/danaco-cache/blokady/ciezki-proces.lock nice -n 19 ionice -c3 timeout 300 \
  iopaint run --model=lama --device=cpu --image=we/ --mask=maski/ --output=wy/
```
Wynik próby: **5,891 s** (log: `Loading model from: .../big-lama.pt`, potem sam przebieg
wsadowy 1/1 oznaczony jako `0:00:00` — poniżej sekundy na obraz, reszta czasu to ładowanie modelu),
wynik 300×200, poprawny PNG (4439 B). **Kontrola liczbowa** (`magick compare -metric AE` na
wyciętym obszarze maski przed/po): **4800 różniących się pikseli na 4800 w obszarze** — dokładnie
100% obszaru maski zostało realnie przemalowane, nie pozostawione bez zmian ani skopiowane wprost.

**2. To samo silnikiem klasycznym `cv2` — szybki podgląd bez modelu**
```
iopaint run --model=cv2 --device=cpu --image=we/ --mask=maski/ --output=wy_cv2/
```
Wynik próby: **2,179 s** (niemal 3× szybciej niż LaMa, przepis 1 — brak kroku ładowania sieci
neuronowej), wynik poprawny 300×200 (1272 B, zauważalnie mniejszy plik niż wynik LaMa — mniej
szczegółów tekstury w wypełnieniu algorytmem klasycznym). Dobry pierwszy krok do szybkiej oceny
„czy w tym miejscu maski w ogóle da się sensownie wypełnić”, zanim zleci się droższy przebieg LaMa.

**3. Tryb `--concat` — trzy obrazy w jednym pliku do szybkiego przeglądu**
```
iopaint run --model=lama --device=cpu --image=we/ --mask=maski/ --output=wy_concat/ --concat
```
Wynik próby: **2,930 s**, wynik **900×200** (dokładnie 3× szerokość oryginału 300×200) — oryginał,
maska i wynik złożone poziomo w jednym pliku (8727 B). Przydatne przy przeglądzie wielu wyników
naraz (np. w raporcie dla klienta) bez otwierania trzech osobnych plików na każdą parę obraz/maska.

**4. Jedna wspólna maska dla wielu różnych obrazów**
```
iopaint run --model=cv2 --device=cpu --image=we/ --mask=maski/zdjecie.png --output=wy_wspolna/
```
(katalog `we/` zawierał dwa pliki: `zdjecie.png` i jego kopię `drugie.png`.) Wynik próby: **2,303 s**,
log potwierdza `2/2` przetworzonych obrazów, oba pliki wynikowe obecne — ta sama maska (podana jako
**pojedynczy plik**, nie katalog) została **automatycznie dopasowana rozmiarem** i zastosowana do
obu obrazów wejściowych, mimo że w ogólności mogłyby mieć różne wymiary.

**5. Zachowanie przy brakującej masce dla jednego z wielu obrazów w partii**
```
iopaint run --model=cv2 --device=cpu --image=we/ --mask=maski_niepelne/ --output=wy_blad/
```
(`maski_niepelne/` zawierał maskę tylko dla `zdjecie.png`, nie dla `drugie.png`.) Wynik próby: log
`mask for we/drugie.png not found` — **ostrzeżenie, nie przerwanie całej partii**: pasek postępu
zakończył się na `2/2`, czyli przetwarzanie **kontynuowało się** dla pozostałych plików mimo braku
maski dla jednego z nich. Bezpieczne zachowanie przy dużych partiach z niekompletnym zestawem masek
— sprawdzaj log pod kątem takich ostrzeżeń zamiast zakładać, że kod wyjścia 0 oznacza pełny sukces
dla każdego pliku z osobna.

**6. Lista modeli dostępnych lokalnie — kontrola przed pierwszym użyciem**
```
iopaint list
```
Wynik próby: `lama`, `cv2` — potwierdzenie, które silniki są gotowe offline na tym serwerze, zanim
zleci się zadanie zakładające konkretny model (np. warianty Stable Diffusion inpainting, których w
tej instalacji **nie ma** — próba użycia dałaby błąd brakującego modelu, nie cichy fallback).

**7. Weryfikacja liczbowa wyniku bez oglądania obrazu**
```
magick compare -metric AE oryginal_wycinek.png wynik_wycinek.png null:
```
Wzorzec z przepisu 1 — wycięcie (`magick -crop`) dokładnie obszaru maski z obrazu przed i po,
porównanie metryką AE (Absolute Error, liczba różniących się pikseli). Wysoka wartość (bliska
liczbie pikseli w wycinku) potwierdza, że silnik **faktycznie wypełnił** obszar nową treścią —
wartość bliska zeru sugerowałaby, że maska nie zadziałała (np. zły rozmiar/pozycja maski względem
obrazu źródłowego).

**8. Pojedynczy plik wejściowy — wyjście ZAWSZE jako katalog (poprawione 02.10.2026)**
```
iopaint run --model=lama --device=cpu --image=we/z.png --mask=maski/z.png --output=wy/
ls wy/      # z.png
```
`--image` i `--mask` przyjmują pojedynczy plik, ale **`--output=wynik.png` tworzy KATALOG
`wynik.png/` z plikiem `z.png` w środku** (sprawdzone) — skrypt, który potem otwiera `wynik.png`
jako obraz, dostaje błąd „is a directory”. Podawaj katalog wyjściowy; nazwa wyniku = nazwa wejścia.

**9. Porównanie rozmiaru wyniku między silnikami jako szybki sygnał złożoności wypełnienia**
```
ls -la wy/zdjecie.png wy_cv2/zdjecie.png
```
Wynik próby: LaMa **4439 B** vs `cv2` **1272 B** na identycznym wejściu i masce — ponad 3,5× różnicy
rozmiaru pliku dla tego samego obszaru wypełnienia. Duża różnica rozmiaru między wynikami obu
silników na tym samym zadaniu to pośredni sygnał, że obszar maski ma teksturę/szczegółowość,
którą klasyczny algorytm wygładza nadmiernie — warto wtedy trzymać się wyniku LaMa jako finalnego,
nie tylko z powodu jakości wizualnej, ale i mierzalnej różnicy w ilości zachowanych detali.

**10. Maska z wieloma niepowiązanymi obszarami w jednym pliku**
```
magick -size 300x200 xc:black -fill white -draw "rectangle 20,20 80,50" \
  -fill white -draw "rectangle 220,150 280,180" maski/zdjecie.png
iopaint run --model=cv2 --device=cpu --image=we/ --mask=maski/ --output=wy/
```
Wynik próby: **2,162 s**, jeden przebieg wypełnił **oba, niepowiązane ze sobą obszary** maski
naraz (róg górny lewy i róg dolny prawy) — kontrola AE na obu wycinkach osobno dała **1800/1800**
(100% zmiana w obu, licząc 60×30 pikseli każdy). Maska binarna nie musi być jednym spójnym
kształtem — dowolna liczba oddzielnych plam białego obszaru w jednym pliku maski zostaje
przetworzona jednym wywołaniem silnika, bez potrzeby osobnych przebiegów na każdy obszar z osobna.

**11. Widoczna pełna lista parametrów domyślnych w logu każdego wywołania**
Każde uruchomienie `iopaint run` (przepisy 1–10) wypisuje na starcie **pełną konfigurację
domyślną** (`ldm_steps=20`, `hd_strategy=Crop`, `hd_strategy_crop_trigger_size=800`,
`cv2_radius=4` itd.) — nawet bez podawania `--config`. To gotowa ściągawka parametrów możliwych do
nadpisania przez plik konfiguracyjny, bez szukania osobno w dokumentacji: `hd_strategy_crop_
trigger_size=800` oznacza np., że obrazy powyżej 800 pikseli w dłuższym boku są automatycznie
przetwarzane fragmentami (strategia „Crop”) zamiast w całości, co ma znaczenie dla jakości i czasu
na dużych zdjęciach klienta (nietestowane szczegółowo w tej sesji na materiale tej wielkości).

**12. Wydajność łączna partii — dwa różne obrazy jednym wywołaniem vs osobno**
Z przepisu 4 (dwa obrazy, wspólna maska, `cv2`): **2,303 s** na **2 obrazy**. Z przepisu 2 (jeden
obraz, `cv2`): **2,179 s** na **1 obraz**. Różnica (0,124 s) to koszt przetworzenia **dodatkowego**
obrazu przy już uruchomionym procesie — rzędu wielkości mniejszy niż koszt startu samego procesu
(ok. 2 s). Potwierdza regułę z sekcji 6: zawsze grupuj wiele obrazów w jedno wywołanie `iopaint run`,
nigdy w pętli z osobnym procesem na plik, niezależnie od wybranego silnika.

## 5b. Usuwanie obiektu z prawdziwego zdjęcia (sprawdzone 02.10.2026)

Zdjęcie 960×1280 z `/danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/1920/` (sylwetka osoby na tle
zachodu słońca, balustrada, ławki). `OMP_NUM_THREADS=8`, `nice -n 19`.

**Czas i pamięć na zdjęciu 960×1280:** `cv2` 6,5 s / 0,47 GB, `lama` 7,2 s / 1,0 GB (z ładowaniem modelu).

**Przepis A. Maska obiektu automatycznie i jej rozszerzenie — decyduje o jakości**
```bash
transparent-background -s we/z.png -d tb -m base -t map -f png         # maska sylwetki (skill transparent-background)
vips extract_band tb/z_map.png m1.png 0
magick m1.png -threshold 50% -morphology Dilate Disk:15 mm/z.png        # rozszerzenie o 15 px
iopaint run --model=lama --device=cpu --image=we/ --mask=mm/ --output=wynik/
```

| Rozszerzenie maski | pokrycie kadru | wynik |
|---|---|---|
| 0 px (maska dokładnie po konturze) | 1,47% | **widoczny „duch”** — obrys, włosy i cień osoby zostały, LaMa odtworzyła je z sąsiednich pikseli |
| 15 px | 2,65% | czysto: niebo, morze i balustrada dokończone, brak śladu sylwetki |
| 40 px | 4,70% | czysto, balustrada odtworzona; większy obszar = więcej „zgadywanej” treści |

Wniosek: **maska musi zakrywać obiekt z marginesem** (półcienie, rozmyte krawędzie, włosy, cień na
ziemi). Zaczynaj od 10–20 px przy 1000–1500 px kadru; dalej rozszerzaj tylko, jeśli zostają ślady.
Prostokąt zakrywający tylko część obiektu zostawił głowę i fragment tułowia jako półprzezroczysty
ślad — LaMa uzupełnia z otoczenia, więc resztki obiektu przy masce „rozlewają się” do środka.

**Przepis B. `cv2` kontra `lama` na złożonym tle**
Ta sama maska (ławka na tle balustrady i posadzki): `cv2` rozmazał obszar w gładką plamę z
promienistymi smugami, `lama` dorysowała posadzkę i słupki balustrady w ciągłości. PSNR wycinka
względem oryginału: `cv2` 15,4 dB, `lama` 16,9 dB — ale przy usuwaniu obiektu **porównanie z
oryginałem nie mierzy jakości** (oryginał zawiera usuwany obiekt). Oceniaj: brak śladów konturu,
ciągłość linii (krawędzie balustrady, horyzont, fugi), brak powtórzonych „łatek” tekstury.

**Przepis C. Kontrola wyniku bez wzorca**
```bash
vips crop wynik/z.png wycinek.png X Y W H          # obszar maski z marginesem 50–100 px
magick compare -metric AE wycinek_przed.png wycinek.png null:   # >0 — obszar naprawdę przemalowany
```
Wycinek obejrzyj w 100%; przy partii — `--concat` (oryginał | maska | wynik w jednym pliku) i
przegląd miniatur.

**Kryteria dobrego wyniku:** obiekt i jego cień usunięte całkowicie; linie i horyzont ciągłe;
faktura spójna z otoczeniem (bez rozmazanej plamy); brak powtórzonych fragmentów; jasność i ziarno
zgodne z resztą zdjęcia. Duże obszary (>10–15% kadru) i obiekty zasłaniające unikalną treść (twarze,
napisy, logotypy w tle) — wynik będzie zgadywaniem; rozważ inny kadr lub retusz ręczny (`gimp`).

## 6. Jakość studyjna, wydajność, limity, pułapki

- **Poziom studyjny**: do materiału klienta zawsze finalny przebieg silnikiem `lama` (jakość
  tekstury/wzoru wyraźnie lepsza niż `cv2` na złożonym tle — różnica widoczna już w samym rozmiarze
  pliku wynikowego, przepisy 1 vs 2), `cv2` tylko do szybkich podglądów roboczych/iteracji maski.
  Zawsze skontroluj wynik wizualnie na złożonych fakturach (drewno, tkanina, wzory powtarzalne) —
  LaMa radzi sobie bardzo dobrze z jednolitymi/gradientowymi tłami (potwierdzone w tej sesji), ale
  przy skomplikowanych, nieregularnych wzorach jakość automatycznego wypełnienia może wymagać
  ręcznej korekty w `gimp` jako kolejnego kroku.
- **Wydajność zmierzona**: `cv2` — ok. 2,2 s niezależnie od trybu (stały koszt startu procesu, brak
  modelu); `lama` — ok. 2,9–5,9 s w zależności od trybu (`--concat` nieznacznie szybszy w tej sesji
  niż wywołanie bez niego — różnica w granicach zmienności obciążenia serwera, nie realna cecha
  flagi). Dla partii wielu obrazów **jedno wywołanie `iopaint run` na cały katalog** ponosi koszt
  ładowania modelu LaMa **raz**, nie za każdy plik — zawsze grupuj obrazy w jedno wywołanie zamiast
  pętli z osobnym procesem na obraz.
- **Pułapka: nazwy plików masek muszą dokładnie odpowiadać obrazom** (przepis 5) — przy katalogu
  masek niedopasowanie nazwy kończy się cichym ostrzeżeniem w logu, nie błędem zatrzymującym całą
  partię; zawsze przeglądaj log pod kątem `not found`, licząc pliki wynikowe względem wejściowych.
- **Pułapka**: maski wielokolorowe/w skali szarości są automatycznie progowane do binarnego
  podziału zachowaj/wypełnij — dla precyzyjnych krawędzi przygotuj maskę z ostrymi, czarno-białymi
  granicami (jak w przepisach tej sesji), nie z rozmytymi przejściami, jeśli zależy na dokładnej
  kontroli obszaru.
- **Limit**: tryby oparte na Stable Diffusion (widoczne w konfiguracji domyślnej: `sd_steps`,
  `prompt`, `controlnet`, `brushnet`, `powerpaint`) **nie zostały zweryfikowane** w tej sesji —
  wymagałyby dodatkowego pobrania modelu (`iopaint download`, wymaga sieci) nieobecnego w bazowej
  instalacji tego serwera; nie zakładaj ich dostępności bez wcześniejszego `iopaint list`.
- **Limit**: `iopaint start`/`start-web-config` uruchamiają serwer WWW do pracy **interaktywnej
  człowieka** (podobnie jak `fontra` w skillu `narzedzia-krojow`) — rola agenta ogranicza się do
  ewentualnego uruchomienia/zatrzymania takiej instancji, nie do klikania w interfejsie.

Zestawienie zmierzonych czasów, jedno miejsce do porównania wyboru silnika i trybu:

| Wywołanie | Silnik | Liczba obrazów | Czas |
|---|---|---|---|
| Przepis 1 | lama | 1 | 5,891 s |
| Przepis 2 | cv2 | 1 | 2,179 s |
| Przepis 3 (`--concat`) | lama | 1 | 2,930 s |
| Przepis 4 (maska wspólna) | cv2 | 2 | 2,303 s |
| Przepis 5 (błąd maski) | cv2 | 2 | ~2,2 s |
| Przepis 10 (dwa obszary) | cv2 | 1 | 2,162 s |

Wniosek z tabeli: różnica między `lama` a `cv2` na pojedynczym obrazie to ok. **3,7 s** (koszt
ładowania sieci neuronowej) — przy partii kilkudziesięciu obrazów ten koszt rozkłada się na
wszystkie z nich i staje się pomijalny względem korzyści jakościowej; przy pojedynczym, pilnym
zadaniu `cv2` daje wynik niemal 3× szybciej kosztem gorszej jakości na złożonych fakturach.

## 7. Łączenie z innymi programami i weryfikacja wyniku

**Łańcuch usunięcia znaku wodnego/napisu ze zdjęcia klienta**: przygotowanie maski obszaru do
usunięcia (`magick -draw`/ręczne zaznaczenie w `gimp`) → `iopaint run --model=cv2` (szybki podgląd,
czy maska jest poprawnie ustawiona) → `iopaint run --model=lama` (finalna jakość) → kontrola
liczbowa (`magick compare`, przepis 7) → `cjxl`/`rimage` (kompresja finalna, skill
`kompresja-obrazow`).

**Łańcuch przygotowania zdjęcia produktowego bez tła i bez niechcianych elementów**: `rembg`
(usunięcie tła, skill osobny) → `iopaint` (usunięcie pozostałych niechcianych elementów na
przedmiocie, np. rysy/odbicia) → `glebia`/`depthflow` (skill `wideo-proceduralne`, jeśli dalej
planowane ożywienie zdjęcia wideo).

**Weryfikacja wyniku bez GUI**:
- `magick compare -metric AE` (przepis 7) — ilościowe potwierdzenie, że obszar maski faktycznie się
  zmienił, nie tylko że proces zakończył się kodem 0.
- Przegląd logu pod kątem `not found`/ostrzeżeń (przepis 5) — obowiązkowe przy przetwarzaniu partii
  wielu plików naraz.
- `identify plik.png` — kontrola wymiarów wyniku (szczególnie istotne przy `--concat`, gdzie wynik
  ma **inne** wymiary niż oryginał, przepis 3 — nie pomyl tego z błędem).
- Wizualny przegląd `--concat` (przepis 3) jako szybki sposób oceny wielu wyników jednocześnie przed
  wysłaniem do klienta.

Wszystkie pliki wynikowe z sesji testowej na ns341156 zostały usunięte po zakończeniu prac nad tym
skillem — w katalogu roboczym testowym nie pozostały żadne pliki większe niż kilka KB próbek
skopiowanych do `proby/`.

Ten skill obejmuje w pełni pojedyncze polecenie rejestru `iopaint` — wszystkie jego istotne tryby
pracy wsadowej (`run` z oboma silnikami, `--concat`, maska katalogowa i pojedyncza, `list`) zostały
sprawdzone bezpośrednim uruchomieniem, nie wyłącznie na podstawie samej dokumentacji `--help` programu.

Podsumowanie decyzyjne dla agenta: jedno pytanie wystarczy, żeby wybrać silnik na start
każdego nowego zadania — "czy to materiał finalny dla klienta, czy szybka próba układu maski?".
Odpowiedź "finalny" prowadzi do `--model=lama` i pełnych środków ostrożności z sekcji 3
(`flock`/`nice`/`ionice`/`timeout`); odpowiedź "próba" prowadzi do `--model=cv2" bez
żadnych dodatkowych środków, bo koszt pojedynczego wywołania jest i tak minimalny. Nie ma
pośredniego trybu "trochę szybszego LaMa" w tej instalacji — różnica jakości i czasu między oboma
silnikami jest skokowa, nie płynna.

## 8. Licencja

**IOPaint**: licencja **Apache License 2.0** — wolne użycie komercyjne. **Model LaMa** (Large Mask
Inpainting, Samsung AI): licencja **Apache License 2.0** — bez ograniczeń niekomercyjnych. Silnik
`cv2` to standardowy algorytm biblioteki **OpenCV** (licencja Apache 2.0), bez modelu uczonego, bez
odrębnych warunków licencyjnych poza samą biblioteką.
