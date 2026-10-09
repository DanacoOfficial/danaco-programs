---
name: kraken
description: "Silnik OCR/HTR (`kraken`) do dokumentów historycznych i rękopisów na serwerze Danaco Nexus — segmentacja stron na wiersze (model `blla`, wykrywanie linii bazowych) i rozpoznawanie tekstu własnymi, wymienialnymi modelami (tu: `catmus-print-fondue-large`, druk wieloczęściowy/ wielojęzyczny) — oraz `ketos`, narzędzie treningu i ewaluacji modeli tego samego projektu (część tego samego pakietu, nie osobny program). Sięgaj po ten skill przy: „odczytaj stary druk/rękopis/skan historyczny\", „podziel stronę skanu na wiersze tekstu\", „wytrenuj/dostrój własny model OCR na próbkach klienta\" (`ketos train`/`segtrain`), „oceń dokładność istniejącego modelu na nowych danych\" (`ketos test`/`segtest`), „przygotuj zbiór danych treningowych z plików XML\" (`ketos compile`). Dla zwykłego współczesnego druku po polsku sięgaj najpierw po `tesseract` albo `docling` — `kraken` ujawnia przewagę dopiero przy materiale historycznym, niestandardowym układzie strony albo potrzebie douczenia modelu na danych klienta."
license: >
  kraken i ketos (ten sam pakiet PyPI `kraken`) — Apache-2.0 (potwierdzone
  `kraken-7.1.1.dist-info/METADATA`). Model segmentacji `blla` — Apache-2.0 (karta modelu, DOI
  10.5281/zenodo.22879549). Model rozpoznawania `catmus-print-fondue-large` — CC-BY-4.0 (karta
  modelu, wymaga uznania autorstwa, bez ograniczeń komercyjnych).
---

# kraken i ketos — OCR/HTR dokumentów historycznych i trening własnych modeli

`kraken` i `ketos` to dwa polecenia **tego samego** pakietu Python (`pip install kraken` instaluje
oba naraz) — `kraken` rozpoznaje tekst, `ketos` trenuje/ocenia/konwertuje modele używane przez
`kraken`. Traktuj je jako jedną całość: model wytrenowany/oceniony przez `ketos` to plik `.mlmodel`
podawany potem `kraken` przez `-m`/`-i`.

## 1. Do czego służy i kiedy sięgać

**`kraken`** to silnik OCR/HTR (Handwritten Text Recognition) zaprojektowany od podstaw pod kątem
**dokumentów historycznych i rękopisów**: starych druków, manuskryptów, materiałów o nietypowym,
nieregularnym układzie strony, mieszanych/niełacińskich pismach. Działa dwuetapowo:
1. **segmentacja** (`kraken segment`) — wykrywa linie bazowe (baseline) tekstu na obrazie strony,
   niezależnie od nachylenia, kolumn, ozdobników; model dostarczony na tym serwerze to `blla`
   (ogólny model bazowy wytrenowany na ok. 13 tys. stron druku i pisma odręcznego, wielu skryptów);
2. **rozpoznawanie** (`kraken ocr`) — zamienia każdą wykrytą linię na tekst, modelem **wymiennym**
   dobranym do konkretnego materiału (na tym serwerze: `catmus-print-fondue-large`, model druku
   diachronicznego wielojęzycznego, francusko-centryczny, ale trenowany też na innych językach
   łacińskich).

**`ketos`** to zestaw narzędzi **tego samego** projektu do: kompilacji zbiorów danych treningowych
z plików XML/ALTO/PAGE do szybkiego formatu binarnego (`ketos compile`), treningu modeli
rozpoznawania i segmentacji od podstaw albo transferem (`ketos train`, `segtrain`, `pretrain`),
ewaluacji istniejącego modelu na nowych danych (`ketos test`, `segtest`), oraz konwersji/łączenia
checkpointów (`ketos convert`, `roadd`). To jedyne narzędzie na tym serwerze pozwalające **douczyć
własny model rozpoznawania** na próbkach konkretnego klienta (np. specyficzny historyczny krój,
charakter pisma jednego skryby) — żaden inny silnik OCR serwera (`tesseract`, `docling`, `paddleocr`,
`ocr-vlm`) tego nie oferuje: to modele zamknięte, gotowe, bez ścieżki douczenia na tym serwerze.

**Kiedy używać**: skan starego druku/rękopisu o nietypowym układzie, materiał w piśmie innym niż
zwykły współczesny druk łaciński, potrzeba wykrycia samych linii bazowych (bez OCR) do dalszej
obróbki, oraz każda sytuacja wymagająca douczenia modelu na materiale klienta (`ketos`).

**Kiedy NIE używać i czym zastąpić**:
- **Współczesny druk po polsku** → `tesseract -l pol` albo `docling` — prostsze w użyciu (jeden
  krok, nie trzeba dobierać/łączyć modeli segmentacji i rozpoznawania), z reguły dokładniejsze na
  zwykłym, współczesnym materiale, i **zachowują polskie znaki diakrytyczne**, których dostarczony
  tu model `kraken` w praktyce nie oddaje (potwierdzone testem w sekcji 5 — `ą`→`a`, `ł`→`l` itd.;
  ten sam błąd był powodem wycofania `trocr` 02.10.2026).
- **Współczesne pismo odręczne (formularz, notatka)** → `ocr-vlm` — w próbie audytu 02.10.2026
  przeczytał polskie zdanie odręczne bezbłędnie (12 s, 6 GB RAM); `trocr` wycofano.
- **Wielojęzyczny współczesny skan, gdzie liczy się szybkość i prostota** → `rapidocr` albo
  `tesseract -l pol+eng` (`easyocr` wycofany 02.10.2026 — słabszy na tych samych danych).
- **Trening pełnego modelu od zera na dużym zbiorze** → poza zakresem piaskownicy agenta i tego
  skilla (patrz sekcja 3) — `ketos train`/`segtrain` z prawdziwym zbiorem danych to zadanie godzinowe/
  wielogodzinne na CPU, nie do wykonania w limicie `run_program`; ten skill pokazuje tylko lekkie
  operacje (`compile`, `test`) i uczciwie oznacza `train` jako „nie wykonano — za ciężkie”.

## 2. Uruchamianie na serwerze Nexusa

| Polecenie | Ścieżka | Wersja |
|---|---|---|
| `kraken` | `/danaco-nexus/danaco-programs/bin/kraken` → `srodowisko/bin/kraken` w `/danaco-nexus/danaco-programs/dokumenty/kraken/` | 7.1.1 (`kraken --version`) |
| `ketos` | `/danaco-nexus/danaco-programs/bin/ketos` → `srodowisko/bin/ketos` w `/danaco-nexus/danaco-programs/dokumenty/kraken/` | 7.1.1 (`ketos --version`, ten sam pakiet) |

Modele na dysku, bez pobierania, w `/danaco-nexus/danaco-programs/modele/dokumenty/kraken/htrmopo/`:

| Model | Plik | Zastosowanie | Licencja |
|---|---|---|---|
| `blla` (segmentacja) | `42866901-073f-59aa-bd97-39d36e2ae556/blla.mlmodel` | wykrywanie linii bazowych, druk + pismo odręczne, wiele skryptów (Latn/Arab/Grek) | Apache-2.0 |
| `catmus-print-fondue-large` (rozpoznawanie) | `d96caf7a-122e-5576-ab2b-a246c4e64221/catmus-print-fondue-large.mlmodel` | rozpoznawanie druku, model diachroniczny wielojęzyczny (FR-centryczny) | CC-BY-4.0 |

**Ważne — opakowanie `kraken` eksportuje zmienną `KRAKEN_MODELE`** wskazującą katalog `htrmopo`
powyżej (`export KRAKEN_MODELE=/danaco-nexus/danaco-programs/modele/dokumenty/kraken/htrmopo`) — w przepisach
sekcji 5 można się do niej odwoływać (`$KRAKEN_MODELE/<hash>/model.mlmodel`). **Opakowanie `ketos`
NIE eksportuje tej zmiennej** (zweryfikowane treścią obu skryptów opakowujących) — w przepisach
`ketos` zawsze podawaj pełną ścieżkę do modelu albo ustaw zmienną ręcznie w tej samej sesji powłoki
przed wywołaniem `ketos`.

Oba polecenia liczą się wyłącznie na CPU (`--device cpu`, ustawiane jawnie w przepisach mimo że
`auto` i tak wybiera CPU przy braku GPU) i mają własny top-level parametr `--threads N` (domyślnie
**1**!) sterujący pulą wątków OpenMP/BLAS — w przeciwieństwie do wielu innych programów serwera,
gdzie liczba wątków to zmienna środowiskowa albo osobna flaga, tu to jawna opcja `kraken`/`ketos`
**przed** nazwą podpolecenia.

## 3. Warunki pracy agenta

Z `_zrodla/srodowisko-pracy-agenta.txt` („Środowisko pracy”):

> run_program uruchamia program w piaskownicy. Widzi: katalog roboczy zadania (bieżący katalog, do
> zapisu; znika po zadaniu, a nowe pliki wracają jako wyniki), /danaco-nexus/danaco-programs z programami,
> modelami i materiałami, /usr i /etc — te trzy tylko do odczytu — oraz własny /tmp. [...] Sieć tylko
> przez pośrednika: adresy publiczne na portach 80 i 443. Sieci prywatne, usługi i adresy serwera
> oraz inne porty dostają odmowę. Liczy tylko procesor, bez karty graficznej: w programach z modelami
> wybierasz CPU, a liczbę wątków ustawiasz według liczby dostępnych rdzeni. Ciężkie modele serwer
> uruchamia po jednym, reszta czeka w kolejce; pamięć serwera jest wspólna, więc duże dane dzielisz
> na części. Limity run_program: czas `limit_s` domyślnie 600 s, najwyżej 3600 s; wyników najwyżej 40
> plików i razem 1,5 GB; `pliki_tekstowe` razem do 200 000 znaków; z wyjścia programu wraca ostatnie
> 6000 znaków — długie dzienniki zapisuj do pliku. Modele AI leżą na dysku i programy biorą je
> stamtąd, bez pobierania. Ekranu serwera w piaskownicy nie ma. Kosza też nie ma: `rm` kasuje od
> razu, ale tylko w katalogu roboczym. Pliki użytkownika dostajesz jako kopie.

Konkretnie dla `kraken`/`ketos`:

- **Oba programy działają bez ekranu i bez sieci w normalnej pracy** (segmentacja, OCR, `ketos
  compile`/`test` — wszystko lokalnie, modele z dysku). Wyjątek: `kraken list`/`get`/`show` łączą się
  z repozytorium modeli na Zenodo (HTTPS, port 443, adres publiczny) — w piaskownicy wymagałoby to
  `HTTPS_PROXY=http://127.0.0.1:3128`; **nie testowano tego z proxy w tej sesji** (w przeciwieństwie
  do analogicznego testu przy `translateLocally` w skillu `tlumaczenie-maszynowe`) — traktuj
  pobieranie nowych modeli jako niepewne w piaskownicy i **planuj przepisy wokół dwóch modeli już na
  dysku**, nie wokół pobierania kolejnych.
- **To najcięższe obliczeniowo narzędzie w tym skillu** — segmentacja+OCR pełnej strony to
  realistycznie **kilkanaście–dwadzieścia kilka sekund** nawet na małym, syntetycznym obrazie testowym
  (zmierzone w sekcji 5: 17–21 s), a instalator Nexusa zmierzył **2 min 24 s** na prawdziwej stronie
  listu (6 wierszy, 200 dpi) przy domyślnym `--threads 1`. **Zawsze** uruchamiaj przez `flock
  /danaco-nexus/danaco-cache/blokady/ciezki-proces.lock nice -n 19 ionice -c3 timeout 900 kraken ...` na
  serwerze współdzielonym — dokładnie tak testowano wszystkie przepisy tej sekcji. Dla realnych,
  wielostronicowych zleceń klienta licz się z tym, że limit domyślny `run_program` (600 s) może nie
  wystarczyć na więcej niż kilka stron — dziel pracę na mniejsze partie.
- **`--threads` ma sens tylko w pewnym zakresie** — zmierzone przyspieszenie segmentacji między
  `--threads 1` a `--threads 4` było umiarkowane (ok. 15–20%, sekcja 5), a pojedyncza linia
  rozpoznawania w ogóle nie różniła się w wyniku między `--threads 1` i `--threads 8` (identyczny
  tekst wyjściowy, sekcja 5) — nie oczekuj liniowego przyspieszenia z liczbą wątków przy małych
  zadaniach, model sam w sobie (sieć neuronowa CNN+RNN/transformer) ma ograniczony, sekwencyjny
  rdzeń obliczeń, którego nie da się dowolnie zrównoleglić.
- **`ketos train`/`segtrain`/`pretrain` są jednoznacznie poza zakresem piaskownicy** — trening
  nawet małego modelu to typowo minuty–godziny CPU i wymaga dużego zbioru danych; ten skill **nie
  wykonuje** żadnego z nich, tylko pokazuje dokładną postać polecenia (sekcja 5) i lekkie,
  wykonalne operacje (`compile`, `test`, `segtest`).

## 4. Przegląd opcji istotnych w praktyce

### 4.1 `kraken` — flagi globalne (przed nazwą podkomendy)

| Flaga | Działanie |
|---|---|
| `-i PLIK_WE PLIK_WY` | para wejście-wyjście (można powtórzyć `-i` kilka razy dla wielu plików) |
| `-I WZORZEC` | wiele plików naraz przez wzorzec glob (`--batch-input`) |
| `-f [image\|alto\|page\|pdf\|xml]` | typ wejścia — `xml`/`alto`/`page` do wznowienia pracy z gotowej segmentacji, `pdf` do wejścia bezpośrednio z PDF |
| `-x` / `-h` / `-a` / `-y` / `-n` | format serializacji wyniku: PageXML / hOCR / ALTO / abbyyXML / natywny (tekst przy OCR, JSON przy segmentacji) — **muszą być podane PRZED nazwą podkomendy**, inaczej podkomenda `segment` przechwytuje własne, inne znaczenie litery `-x` (patrz krytyczna pułapka niżej) |
| `-d, --device` | `cpu` (jedyny sensowny wybór bez GPU) |
| `--threads N` | rozmiar puli wątków OpenMP/BLAS, domyślnie **1** |
| `-r, --raise-on-error` | przy błędzie pojedynczego pliku pokazuje pełny wyjątek Pythona zamiast krótkiego komunikatu — użyteczne do diagnostyki |

**Krytyczna pułapka potwierdzona testem — `-x` na złym poziomie cicho psuje wynik**: `segment` ma
**własną** flagę `-x`/`--boxes` (przełącznik segmentera legacy/box, wykluczający się z `-bl`/
`--baseline`). Polecenie `kraken -i we.png wy.xml segment -bl -i model.mlmodel -x` **wygląda**, jakby
`-x` na końcu włączał serializację PageXML, ale w rzeczywistości należy już do `segment` i **cofa**
wybór segmentera z powrotem na `--boxes`, tylko po cichu skorygowany ostrzeżeniem `Baseline model
given but legacy segmenter selected. Forcing to -bl.` — sam plik wyjściowy **nie jest wtedy poprawnym
PageXML** (potwierdzone: 0 wykrytych `<TextLine>`, kolejna próba odczytu tego pliku kończy się błędem
`Start tag expected, '<' not found`). **Poprawna forma**: `-x` (i każda inna flaga serializacji)
**przed** nazwą podkomendy: `kraken -x -i we.png wy.xml segment -bl -i model.mlmodel`.

### 4.2 `kraken segment` / `kraken ocr` / `kraken binarize`

| Podkomenda | Kluczowe opcje |
|---|---|
| `segment` | `-i/--model` (model bazowy/regionów), `-bl/--baseline` kontra `-x/--boxes` (domyślny — **zawsze podawaj `-bl` z modelem neuronowym**, inaczej trafisz na starszy, geometryczny segmenter), `-d` kierunek tekstu |
| `ocr` | `-m/--model` (**wymagany**, brak domyślnego), `-s/--no-segmentation` (cały obraz = jeden wiersz, patrz 4.3), `-n/--reorder`, `-B/--batch-size` |
| `binarize` | `--threshold`, `--zoom`, `--perc`, `--low`/`--high` — progowanie adaptacyjne, przydatne jako krok przygotowawczy przed segmentacją zeskanowanych (nie syntetycznych) obrazów o nierównym oświetleniu |
| `get MODEL_ID` / `show MODEL_ID` / `list` | pobranie/metadane/lista modeli z repozytorium Zenodo — **wymaga sieci**, patrz zastrzeżenie w sekcji 3 |

### 4.3 `kraken ocr --no-segmentation` — tryb jednej linii

Traktuje **cały** podany obraz
jako pojedynczy wiersz tekstu, pomijając etap segmentacji. Przydatne, gdy wiersze są już wycięte
(ręcznie albo przez wcześniejszy krok `segment`) i chcesz tylko rozpoznania, bez ponownego
segmentowania pojedynczej linii.

### 4.4 `ketos` — podkomendy istotne w praktyce

| Podkomenda | Do czego | Poziom trudności w piaskownicy |
|---|---|---|
| `compile` | XML (PAGE/ALTO) → zbiór binarny `.arrow` gotowy do treningu | **lekka** — operacja na plikach, sekundy |
| `test` | ewaluacja modelu **rozpoznawania** na zbiorze testowym (CER/WER) | **lekka** na 1–2 obrazach |
| `segtest` | ewaluacja modelu **segmentacji** (precyzja/recall/F1 linii bazowych) | **lekka**, ale sensowna tylko z prawdziwym złotym standardem, nie własnym wynikiem segmentacji tego samego modelu |
| `train` / `segtrain` / `pretrain` | trening od zera/transferem | **za ciężkie na piaskownicę** — pokazane tylko jako postać polecenia, nie wykonane |
| `convert` | konwersja/łączenie checkpointów | lekka, ale bez sensu bez wcześniejszego treningu |

Format danych `-f path` (tryb ścieżkowy) różni się między `compile` i `test`: `compile` oczekuje przy
każdym obrazie pliku `.path` (JSON z geometrią linii bazowej) — potrzebne do treningu **segmentacji**
z gotowych wycinków; `test` oczekuje prostszego `.gt.txt` (sama transkrypcja tekstu) — wystarcza do
oceny **rozpoznawania** na już wyciętych liniach, bez potrzeby podawania geometrii.

## 5. Przepisy krok po kroku (przetestowane na ns341156)

Wszystkie wywołania `kraken`/`ketos` na obrazach/stronach (poza samym `--version`) uruchamiane pod
`flock /danaco-nexus/danaco-cache/blokady/ciezki-proces.lock nice -n 19 ionice -c3 timeout 900 ...` —
zgodnie z zasadą „ciężki proces” (sekcja 3). Materiał: strony testowe wygenerowane `magick`-iem
czcionką Liberation Serif (3 zdania angielskie/polskie, 1000×400 px) i pojedyncza czysta linia
700×110 px, w `~/tmp/skille-proby/kraken/` na serwerze; `$KRAKEN_MODELE` wskazuje
`/danaco-nexus/danaco-programs/modele/dokumenty/kraken/htrmopo`.

**5.1 Wersja i szybkie sprawdzenie dostępności**
```
kraken --version
ketos --version
```
Wynik: `kraken, version 7.1.1` i `ketos, version 7.1.1` — ten sam numer, bo to jeden pakiet.

**5.2 Binaryzacja obrazu przed segmentacją**
```
kraken --threads 4 -i strona-en.png binarna-en.png binarize
```
Wynik: 3,411 s, plik wyjściowy przeszedł z 16-bitowej skali szarości na 8-bitową, spadek rozmiaru
19 496 B → 4 516 B. Krok opcjonalny dla obrazów syntetycznych (już czarno-białych), ale **zalecany
dla prawdziwych skanów** o nierównym oświetleniu/tle przed segmentacją.

**5.3 Segmentacja strony na wiersze bazowe — PageXML (z krytyczną poprawką kolejności flag)**
```
kraken -x --threads 4 -i strona-en.png seg-en-ok.xml segment -bl -i "$KRAKEN_MODELE/42866901-073f-59aa-bd97-39d36e2ae556/blla.mlmodel"
```
Wynik: 16,955 s, plik `seg-en-ok.xml` — poprawny PAGE-XML (nagłówek `PcGts`, przestrzeń nazw PRImA
2019-07-15), **14 elementów `<TextLine>`** wykrytych na stronie z 3 rzeczywistymi zdaniami. **Flaga
`-x` musi stać PRZED `-i strona-en.png ...`, nie po `segment -bl`** — patrz krytyczna pułapka w
sekcji 4.1; pierwsza próba z `-x` po stronie `segment` dała plik z **0 wykrytych `<TextLine>`**
(nie był to nawet poprawny XML do odczytu przez kolejny krok — błąd `Start tag expected`).

**5.4 Wpływ liczby wątków na czas segmentacji**
```
kraken --threads 1 -i strona-en.png seg-en-t1.xml segment -bl -i "$KRAKEN_MODELE/.../blla.mlmodel"
```
Wynik: 21,671 s przy `--threads 1` wobec 16,955–18,181 s przy `--threads 4` na tej samej stronie —
przyspieszenie rzędu 15–20%, **nie** proporcjonalne do 4× liczby wątków. Sieć neuronowa segmentacji
ma ograniczoną równoległość — nie oczekuj liniowego skalowania.

**5.5 Rozpoznawanie na gotowej segmentacji XML (krok 2. potoku, oddzielony od segmentacji)**
```
kraken -n --threads 4 -f xml -i seg-en-ok.xml wynik-en-z-xml.txt ocr -m "$KRAKEN_MODELE/d96caf7a-122e-5576-ab2b-a246c4e64221/catmus-print-fondue-large.mlmodel"
```
Wynik: 4,588 s (znacznie szybsze niż segmentacja — model rozpoznawania jest lżejszy niż segmentacji
na tylu liniach), plik tekstowy z 14 fragmentów. **Jakość rozczarowująca na tym materiale**:
`This letter confirms receipt of / vour order. / The shipment will arrive within fiv / 4 / — /
Dusiness / dãy / / Please / kee / / 5 / this document for your rec / ords.` — rdzeń tekstu
rozpoznawalny, ale mocno pofragmentowany i z błędami liter (`your`→`vour`, `business`→`Dusiness`).
**Diagnoza, nie tylko obserwacja** (patrz 5.10 dla kontrastu): winna jest **segmentacja**, nie sam
model rozpoznawania — 3 rzeczywiste zdania zostały podzielone na 14 sztucznych fragmentów przez
`blla`, i każdy fragment trafił do rozpoznawania osobno, gubiąc kontekst całego wiersza.

**5.6 Potok jednym poleceniem — segmentacja i rozpoznawanie naraz**
```
kraken --threads 4 -i strona-en.png wynik-en-jednym.txt segment -bl -i "$KRAKEN_MODELE/.../blla.mlmodel" ocr -m "$KRAKEN_MODELE/.../catmus-print-fondue-large.mlmodel"
```
(dokładnie postać z rejestru programu). Wynik: 16,894 s, wynik identyczny jakościowo z 5.5 (ten sam
problem nadmiernej segmentacji, bo pod spodem dzieje się to samo). Forma jednokomandowa jest wygodna
do szybkiego testu, ale **forma dwuetapowa (5.3+5.5) jest lepsza produkcyjnie**, bo pozwala
zweryfikować/poprawić segmentację (np. ręcznie w edytorze PAGE-XML) zanim poniesie się koszt
rozpoznawania.

**5.7 To samo dla strony polskiej — utrata znaków diakrytycznych potwierdzona, nie zakładana**
```
kraken --threads 4 -i strona-pl.png wynik-pl.txt segment -bl -i "$KRAKEN_MODELE/.../blla.mlmodel" ocr -m "$KRAKEN_MODELE/.../catmus-print-fondue-large.mlmodel"
```
Wynik: 16,429 s, tekst mocno pofragmentowany (ten sam problem segmentacji co 5.5–5.6) i z utraconymi
polskimi znakami tam, gdzie w ogóle udało się cokolwiek rozpoznać (`Niniejszy`→`Niniejs.`,
„odbiór”/„Przesyłka” nieczytelne). **Dwa nakładające się problemy na materiale polskim**: nadmierna
segmentacja (wspólna z angielskim) i model rozpoznawania nieuczony na polskim (specyficzny dla PL) —
zgodne z ostrzeżeniem rejestru „Kraken gubi polskie znaki bez douczenia”, tu potwierdzone przykładem
z realnym tekstem, nie samą deklaracją.

**5.8 Serializacja ALTO XML**
```
kraken -a --threads 4 -f xml -i seg-en-ok.xml wynik-en.alto.xml ocr -m "$KRAKEN_MODELE/.../catmus-print-fondue-large.mlmodel"
```
Wynik: poprawny plik ALTO v4 (`xmlns="http://www.loc.gov/standards/alto/ns-v4#"`), z sekcją
`<Description>`/`<sourceImageInformation>`/`<Processing ID="OCR__...">` — gotowy do dalszego
przetwarzania narzędziami wspierającymi standard ALTO (typowy format wymiany w bibliotekach
cyfrowych).

**5.9 Serializacja hOCR**
```
kraken -h --threads 4 -f xml -i seg-en-ok.xml wynik-en.hocr.html ocr -m "$KRAKEN_MODELE/.../catmus-print-fondue-large.mlmodel"
```
Wynik: poprawny HTML z `meta name="ocr-system" content="kraken"` i `ocr-capabilities` deklarującymi
`ocr_page ocrx_block ocr_line ocrx_word ocrp_poly` — format hOCR czytelny też przez inne narzędzia
biblioteczne/wyszukiwarkowe (np. do nakładki tekstowej na obraz w przeglądarce dokumentów).

**5.10 Tryb bez segmentacji na czystej, pojedynczej linii — kontrast jakościowy**
```
kraken --threads 2 -i jeden-wiersz.png jeden-wiersz.txt ocr -m "$KRAKEN_MODELE/.../catmus-print-fondue-large.mlmodel" --no-segmentation
```
Wynik: 4,524 s, tekst ` Please confirm the delivery date.` — **niemal bezbłędny** (jedyna usterka:
wiodąca spacja). To dowód, że **model rozpoznawania sam w sobie działa dobrze** na czystym materiale
— problem w 5.5–5.7 leży w segmentacji `blla` tego konkretnego, syntetycznego materiału, nie w
`catmus-print-fondue-large`.

**5.11 Liczba wątków nie wpływa na wynik rozpoznawania pojedynczej linii**
```
kraken --threads 1 -i jeden-wiersz.png t1.txt ocr -m "$KRAKEN_MODELE/.../catmus-print-fondue-large.mlmodel" --no-segmentation
kraken --threads 8 -i jeden-wiersz.png t8.txt ocr -m "$KRAKEN_MODELE/.../catmus-print-fondue-large.mlmodel" --no-segmentation
diff t1.txt t8.txt
```
Wynik: 4,372 s (`--threads 1`) wobec 4,341 s (`--threads 8`) — **praktycznie bez różnicy czasu** i
**identyczny tekst wynikowy** (`diff` bez różnic). Dla pojedynczego, małego zadania rozpoznawania
`--threads` ponad 1–2 nie daje żadnej korzyści — inaczej niż przy segmentacji całej strony (5.4),
gdzie różnica była zauważalna.

**5.12 Wejście PDF — ograniczenie tej instalacji, nie błąd użycia**
```
kraken -x --threads 2 -f pdf -i jeden-wiersz.pdf strona.xml segment -bl -i "$KRAKEN_MODELE/.../blla.mlmodel"
```
Wynik: `ModuleNotFoundError: No module named 'pyvips'` — obsługa wejścia PDF w `kraken` wymaga
opcjonalnej zależności `pyvips` (bindingi Pythona do `libvips`), której **nie ma** w środowisku tej
instalacji. **Obejście**: rozbij PDF na obrazy PNG (`pdftoppm -png -r 300 plik.pdf strona`, skill
`pdfcpu`/wbudowane narzędzia Poppler) i podaj `kraken` obrazy zamiast PDF-a bezpośrednio.

### ketos — trening i ewaluacja (operacje lekkie, bez pełnego treningu)

**5.13 `ketos test` — ewaluacja modelu rozpoznawania na 1–2 znanych obrazach (tryb ścieżkowy)**
```
printf "Please confirm the delivery date." > ketos-test-1.gt.txt
printf "The shipment will arrive soon."    > ketos-test-2.gt.txt
ketos test -m "$KRAKEN_MODELE/d96caf7a-122e-5576-ab2b-a246c4e64221/catmus-print-fondue-large.mlmodel" \
  -f path ketos-test-1.png ketos-test-2.png
```
(pliki `.gt.txt` dzielą przedrostek nazwy z obrazem — tryb `path` wymaga dokładnie tej konwencji).
Wynik: **100,00% Character Accuracy, 100,00% Word Accuracy, 0 błędów** na 63 znakach dwóch linii —
model rozpoznaje bezbłędnie czysty, pojedynczy wiersz (dokładnie ten sam wniosek co 5.10, tu
potwierdzony formalną metryką `ketos`, nie tylko przeglądem tekstu). Raport zawiera też rozbicie na
klasy Unicode (`Latin`, `Common`) — przydatne przy materiale mieszającym alfabety. Na wyjściu
pojawiają się nieszkodliwe komunikaty PyTorch Lightning (`GPU available: False`, podpowiedzi o
`litlogger`/`litmodels`) — ignoruj je, liczy się sekcja `=== report ===`.

**5.14 `ketos compile` — konwersja PAGE-XML na binarny zbiór `.arrow` (z dwiema poprawkami z testów)**

Dwie pułapki napotkane i rozwiązane w tej sesji, zanim polecenie zadziałało:
1. Obraz źródłowy musi być w trybie, który PIL/kraken rozumie jako „bitonalny” bez błędu — PNG
   **16-bitowy w skali szarości** (domyślny wynik niektórych wywołań `magick` na czysto
   czarno-białym płótnie) wywołuje `ValueError: image has wrong mode` głęboko w
   `kraken.lib.util.is_bitonal`. Napraw: `magick wejscie.png -depth 8 -colorspace Gray wyjscie.png`
   przed użyciem obrazu w `ketos compile`.
2. Segmentacja `blla` na materiale tej sesji nie dawała **żadnego** użytecznego `<TextLine>` do
   wstrzyknięcia transkrypcji (patrz `references/ketos-i-segmentacja.md`) — do samej demonstracji
   formatu `ketos compile` użyto więc **ręcznie napisanego** PAGE-XML, dokładnie w tym samym
   schemacie, jaki `kraken segment -x` sam produkuje (`PcGts`/`Page`/`TextRegion`/`TextLine`/
   `Coords`/`Baseline`/`TextEquiv`/`Unicode`) — to i tak typowy sposób przygotowania danych
   treningowych w praktyce (ręczna albo półautomatyczna adnotacja), nie obejście na potrzeby testu.

```
magick jeden-wiersz.png -depth 8 -colorspace Gray jeden-wiersz-8bit.png
ketos compile -f page -o dataset-ok.arrow recznie-gt.xml
```
Wynik: `Extracting lines 100% 1/1`, `Output file written to dataset-ok.arrow` (5 306 B). Odczyt przez
`pyarrow` potwierdza poprawność: kolumna `lines` to struktura `{text, im, language}` (`im` = obraz
wiersza wycięty wg `Coords`/`Baseline` z pliku źródłowego, zapisany binarnie, tu 2 837 B), kolumny
`train`/`validation`/`test` to flagi przydziału do podzbiorów (przy jednym przykładzie wszystkie
`False` — kraken potrzebuje więcej danych, żeby sensownie podzielić zbiór). **Pole `text` w
skompilowanym rekordzie brzmi dokładnie `Please confirm the delivery date.`** — identycznie z
`<Unicode>` wpisanym do PAGE-XML, potwierdzając, że cały potok (parsowanie XML → wycięcie obrazu wg
geometrii → zapis pary obraz-tekst do Arrow) zadziałał poprawnie. Metadane schematu Arrow zawierają
też pole `alphabet` (spis znaków obecnych w danych) — automatycznie wyliczone przez `ketos compile`,
przydatne do szybkiej kontroli, czy zbiór zawiera oczekiwany zestaw znaków (np. czy polskie
diakrytyki faktycznie trafiły do danych treningowych, gdyby zbiór był po polsku). To dokładnie krok,
którego użyłby `ketos train`/`segtrain` jako wejścia — pokazuje mechanikę przygotowania danych bez
uruchamiania samego (bardzo długiego) treningu.

**5.15 `ketos train`/`segtrain`/`pretrain` — postać polecenia, NIE WYKONANO (za ciężkie na piaskownicę)**
```
ketos train -f binary --output model-wlasny -d cpu dataset-ok.arrow
ketos segtrain -f page --output segmentacja-wlasna -d cpu dane/*.xml
```
Trening nawet małego modelu na CPU to typowo minuty–godziny i wymaga dziesiątek–tysięcy
przykładów, żeby dało to sensowny model — jednoznacznie poza limitem czasu `run_program` (600–3600 s)
i poza rozsądnym zakresem próby na współdzielonym serwerze. Postać polecenia podana do wiadomości
(jak wywołać, gdy klient dostarczy prawdziwy, większy zbiór danych i zaplanuje dłuższe zadanie
wsadowe poza `run_program`) — **nie uruchamiano tego w tej sesji**.

**5.16 `ketos segtest` — ewaluacja modelu segmentacji (postać polecenia)**
```
ketos segtest -m "$KRAKEN_MODELE/.../blla.mlmodel" -f page -e recznie-gt.xml
```
Sensowna tylko z prawdziwym złotym standardem segmentacji (ręcznie zweryfikowanymi liniami bazowymi)
— testowanie modelu segmentacji na **jego własnym** wyniku (jak w tej sesji) dałoby sztucznie
doskonały wynik i nic by nie powiedziało o realnej jakości; z tego powodu ten skill nie prezentuje
liczbowego wyniku `segtest`, tylko postać wywołania — do użycia, gdy dostępny jest niezależnie
przygotowany zbiór testowy (np. z `eScriptorium` albo ręcznej adnotacji PAGE-XML).

## 6. Jakość studyjna, wydajność, limity, pułapki

- **Krytyczna pułapka kolejności flag**: `-x`/`-h`/`-a`/`-y`/`-n` (format serializacji) **muszą** iść
  przed nazwą podkomendy (`segment`/`ocr`) — `segment` ma **własną**, kolidującą flagę `-x` (legacy
  segmenter). Potwierdzone testem: zła kolejność dała plik z 0 wykrytych linii i ostrzeżenie
  `Baseline model given but legacy segmenter selected. Forcing to -bl` — samo ostrzeżenie **nie**
  mówi wprost „Twój plik wyjściowy jest bezużyteczny”, więc łatwo je przeoczyć. Zawsze sprawdzaj
  `grep -c "<TextLine"` na wyniku `segment -x`, zanim przejdziesz do kolejnego kroku.
- **Nadmierna segmentacja na czystym, syntetycznym materiale — zjawisko powtarzalne, zdiagnozowane,
  nie przypadkowe.** Strona z 3 realnymi zdaniami wyszła jako 14 (5.3) albo nawet 44 fragmenty (przy
  innym układzie marginesów, `references/ketos-i-segmentacja.md`) zamiast 3 czystych wierszy;
  pojedyncza, ciasno wycięta linia w ogóle nie dała żadnego `<TextLine>`, tylko dziesiątki
  mikroskopijnych `<TextRegion>` (patrz `references`). **Model rozpoznawania sam w sobie jest dobry**
  (5.10–5.11, 5.13 — niemal bezbłędny na czystej linii) — winna jest segmentacja tego konkretnego,
  bardzo „czystego” materiału (brak tekstury/szumu skanu, ostre krawędzie wektorowe), nie model
  rozpoznawania. `blla` był trenowany na prawdziwych zeskanowanych stronach (cBAD, OCR-D-DTA i inne
  korpusy — patrz karta modelu). Postawiona w tej sesji hipoteza „to brak naturalnej tekstury/szumu
  skanu myli detektor” **została przetestowana i obalona**: dodanie rozmycia i szumu Gaussa
  (`magick -blur 0x0.6 +noise Gaussian -attenuate 0.15`) do wariantu podstawowego, żeby upodobnić
  obraz do prawdziwego skanu, **pogorszyło** wynik do **199 wykrytych `<TextLine>`** (wobec 14 na
  czystej wersji) i wywołało to samo ostrzeżenie `Polygonizer failed`/`TopologyException` co
  ciaśniejszy wariant B (`references/ketos-i-segmentacja.md`). **Żadna z trzech wypróbowanych zmian
  materiału (ciaśniejszy układ, luźniejszy układ, dodany szum/rozmycie) nie poprawiła segmentacji —
  dwie z trzech pogorszyły ją drastycznie.** Nie ustalono ostatecznej przyczyny (możliwe, że to
  interakcja konkretnego fontu/rozmiaru punktu z architekturą `blla`, nie ogólna cecha „syntetyczne
  kontra zeskanowane”) — **nie zakładaj z góry ani że realny skan klienta zachowa się lepiej, ani że
  zachowa się tak samo**, tylko **zawsze sprawdź liczbę wykrytych linii** (`grep -c "<TextLine"`)
  względem wzrokowej oceny strony na KAŻDYM nowym materiale, zanim zaufasz dalszemu rozpoznawaniu.
  Przy podejrzeniu nadmiernej segmentacji: ręczna korekta PAGE-XML, albo dla krótkich/prostych
  materiałów ręczne wycięcie wierszy i tryb `--no-segmentation` (5.10 — tam jakość była bardzo dobra).
- **`kraken -f pdf` nie działa na tej instalacji** (brak `pyvips`, 5.12) — zawsze konwertuj PDF na
  obrazy (`pdftoppm`) przed podaniem do `kraken`.
- **`ketos compile`/`ketos train` wymagają 8-bitowych (nie 16-bitowych) obrazów** — sprawdź
  `identify -format "%z-bit"` przed kompilacją zbioru, napraw `-depth 8` w razie potrzeby (5.14).
- **Wydajność**: segmentacja strony to najdroższy krok (17–22 s nawet na maleńkiej, syntetycznej
  stronie testowej w tej sesji), rozpoznawanie na gotowej segmentacji jest wyraźnie tańsze (4–5 s na
  14 linii). Instalator Nexusa zmierzył **2 min 24 s** na prawdziwej stronie listu (6 wierszy druku,
  200 dpi) przy domyślnym `--threads 1` — dla wielostronicowych zleceń licz w minutach na stronę, nie
  sekundach, i zawsze planuj wokół limitu `run_program` (dziel na partie, jeśli trzeba).
- **Poziom jakości** dla materiału Nexusa (`/danaco/nexus/repozytorium`) — `kraken` z dostarczonymi
  tu modelami **nie nadaje się** do współczesnych materiałów marketingowych/promocyjnych (te są
  współczesnym drukiem/typografią cyfrową, domena `tesseract`/`docling`); jego miejsce to wyłącznie
  praca z materiałem historycznym klienta (genealogia, archiwistyka, digitalizacja zbiorów) — inna
  kategoria zleceń niż większość pracy Nexusa nad własną marką.

## 7. Łączenie z innymi programami i weryfikacja wyniku

- **Przygotowanie skanu przed `kraken`**: obraz ze skanera/aparatu → `kraken binarize` (progowanie) →
  `kraken segment -bl` → przegląd liczby/jakości linii (`grep -c "<TextLine"`, albo wizualnie
  `mutool draw`/`pdftoppm` na podglądzie) → dopiero `kraken ocr`. Nie pomijaj kroku przeglądu przy
  materiale o niepewnej jakości (patrz pułapka nadmiernej segmentacji, sekcja 6).
- **Łańcuch z `ocr-vlm`**: `kraken segment -bl -x` daje współrzędne wierszy (PAGE-XML `Coords`/
  `Baseline`) nawet bez rozpoznawania `kraken`; wycinki (`magick -crop` według `Coords`) współczesnego
  pisma odręcznego podaj `ocr-vlm`, a druk dawny rozpoznawaj modelem `catmus-print-fondue-large` —
  dobór modelu zależy od charakteru materiału.
- **PDF wejściowy**: `pdftoppm -png -r 300 skan.pdf strona` (Poppler) → `kraken` na każdym PNG osobno
  — obejście braku `pyvips` (5.12).
- **Weryfikacja wyniku `kraken segment`**: `grep -c "<TextLine" wynik.xml` i porównanie z liczbą
  wierszy widoczną na oko na stronie — rozbieżność (szczególnie duża, jak w tej sesji) to sygnał do
  przeglądu przed kosztownym krokiem rozpoznawania.
- **Weryfikacja wyniku `kraken ocr`**: brak wbudowanej metryki jakości przy pracy na nieznanym
  materiale — dla materiału o znanej treści testowej użyj `ketos test` (5.13, formalne CER/WER); dla
  materiału klienta (treść nieznana) jedyna weryfikacja to przegląd przez człowieka, zwłaszcza przy
  datach, liczbach i nazwiskach własnych.
- **Weryfikacja `ketos compile`**: otwórz wynikowy `.arrow` biblioteką `pyarrow` (5.14) i sprawdź
  liczbę wierszy oraz przykładową treść — cichy błąd w ścieżce obrazu albo pustej transkrypcji da
  zbiór z 0 albo nieoczekiwanie małą liczbą rekordów bez rzucenia wyjątku w niektórych trybach.

## 8. Licencja

- **`kraken`/`ketos`** (ten sam pakiet PyPI `kraken`): **Apache License 2.0** — potwierdzone wprost
  `License-Expression: Apache-2.0` w `kraken-7.1.1.dist-info/METADATA` oraz treścią pliku
  `licenses/LICENSE` w tym samym katalogu (nagłówek „Apache License, Version 2.0”). Bez ograniczeń
  użycia komercyjnego.
- **Model segmentacji `blla`**: **Apache-2.0** — potwierdzone polem `license: Apache-2.0` w karcie
  modelu (nagłówek YAML pliku `README.md` obok `blla.mlmodel`, DOI 10.5281/zenodo.22879549).
- **Model rozpoznawania `catmus-print-fondue-large`**: **CC-BY-4.0** — potwierdzone polem `"license":
  "CC-BY-4.0"` w `metadata.json` obok pliku modelu. Wymaga uznania autorstwa (Simon Gabay,
  Université de Genève, projekt CATMuS) przy dystrybucji/publikacji wyników opartych na tym modelu w
  formie, gdzie przypisanie miałoby znaczenie (np. publikacja naukowa/zbiór danych pochodny) — **nie
  ogranicza** zwykłego użycia komercyjnego do produkcji transkrypcji dla klienta.
- Modele pobierane ewentualnie z repozytorium Zenodo przez `kraken get`/`list` (sekcja 3) mają
  **każdy swoją własną, niezależną licencję** deklarowaną w metadanych modelu — zawsze sprawdź pole
  `license` w opisie modelu (`kraken show MODEL_ID`) przed użyciem nowego modelu spoza tych dwóch już
  zweryfikowanych na tym serwerze.

## 9. Materiały uzupełniające

`references/ketos-i-segmentacja.md` — pełny zrzut eksperymentu z nadmierną segmentacją (dwa różne
układy strony, oba nad-segmentujące, jeden z ostrzeżeniem `Polygonizer failed`/`TopologyException`),
pełna postać ręcznie napisanego PAGE-XML użytego do `ketos compile`, oraz próba złagodzenia problemu
szumem/rozmyciem symulującym skan.
