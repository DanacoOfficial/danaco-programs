---
name: ab-av1
description: "ab-av1 — automatyczny dobór jakości kodowania AV1 (SVT-AV1) do zadanego progu VMAF/XPSNR: szuka najmniejszego pliku spełniającego minimalną jakość, zamiast ręcznego zgadywania wartości CRF. Sięgaj po ten skill przy „skompresuj wideo do AV1 z zachowaniem jakości\", „znajdź najlepszy CRF dla najmniejszego pliku promo\", „porównaj jakość dwóch plików wideo (VMAF/XPSNR)\". Wrapper `/danaco-nexus/danaco-programs/bin/ab-av1` automatycznie podpina ffmpeg9 (SVT-AV1) do PATH — domyślny encoder działa od razu, bez ręcznej konfiguracji (patrz przepis 2)."
license: ab-av1 — licencja MIT. Użycie komercyjne bez ograniczeń.
---

# ab-av1 — automatyczny dobór CRF dla AV1 wg progu VMAF/XPSNR

## 1. Do czego służy i kiedy sięgać

`ab-av1` rozwiązuje typowy problem kodowania wideo: **jaką wartość CRF wybrać**, żeby plik był jak
najmniejszy, ale nie stracił zauważalnie na jakości? Zamiast ręcznych prób, narzędzie koduje **krótkie
próbki** wideo przy różnych CRF, mierzy **VMAF** (albo XPSNR) — obiektywną metrykę jakości opracowaną przez
Netflix — i binarnym wyszukiwaniem znajduje najniższy CRF (największa kompresja) wciąż spełniający zadany
próg jakości. Wykorzystuje encoder **SVT-AV1** (szybszy niż referencyjny `libaom-av1`).

**Kiedy NIE używać i czym zastąpić:**
- **Kodowanie z zadaną, znaną z góry wartością CRF** (bez potrzeby szukania) → `ffmpeg9 -c:v libsvtav1 -crf
  N` bezpośrednio, albo `ab-av1 encode --crf N` (przepis 8, pomija wyszukiwanie).
- **Format inny niż AV1** → `-e libx264`/`-e libx265`/`-e libvpx-vp9` istnieją jako opcje `--encoder`, ale
  główna wartość narzędzia (VMAF-driven search) ma sens dla dowolnego kodeka — nie ogranicza się do AV1
  mimo nazwy.
- **Bardzo krótkie, syntetyczne klipy testowe do oceny XPSNR** → w tej sesji testowej tryb `--min-xpsnr`
  **nie znalazł odpowiedniego CRF** na sztucznym wzorcu `testsrc` (ujemne wartości XPSNR w całym zakresie
  prób, przepis 12) — użyj VMAF (domyślne) albo testuj XPSNR na prawdziwym materiale wideo, nie na
  syntetycznych wzorcach testowych ffmpeg.

## 2. Uruchamianie na serwerze Nexusa — kluczowe ustalenie o ffmpeg9

```
ab-av1 --version
# 0.11.7
```
**Ustalone bezpośrednio z kodu wrappera** (`cat /danaco-nexus/danaco-programs/bin/ab-av1`) — to **skrypt powłoki**, nie
goły plik binarny:
```sh
#!/bin/sh
export PATH="/danaco-nexus/danaco-programs/wideo/ffmpeg-9/program/bin:$PATH"
exec /danaco-nexus/danaco-programs/wideo/ab-av1/program/ab-av1 "$@"
```
**To rozstrzyga kluczową wątpliwość:** domyślny encoder `ab-av1` to `libsvtav1`, którego **dawny `ffmpeg`
7.0.2 nie obsługiwał** (od 02.10.2026 `ffmpeg` w `bin/` to 9.0.2 z `libsvtav1` — sprawdzone `ffmpeg -encoders`) — wrapper `ab-av1` **automatycznie podstawia katalog `ffmpeg9`na
początek PATH** przed uruchomieniem właściwego programu, więc wewnętrzne wywołania „ffmpeg" przez `ab-av1`
trafiają na `ffmpeg9`, który **ma** SVT-AV1 (`--enable-libsvtav1` w konfiguracji kompilacji). **Wniosek:
używaj polecenia `ab-av1` normalnie — nie trzeba niczego ręcznie ustawiać ani podawać żadnej flagi
`--ffmpeg`, poprawna wersja jest już podłączona przez sam wrapper.**

**Warunki pracy agenta:** praca CPU, offline, brak zależności sieciowych. Kodowanie próbek do oceny VMAF
jest znacznie szybsze niż pełne kodowanie (patrz przepisy 4-5) — narzędzie zaprojektowane właśnie pod kątem
unikania kosztownego pełnego kodowania „na ślepo".

## 3. Przegląd podpoleceń i kluczowych opcji (potwierdzone `--help`)

| Podpolecenie | Działanie |
|---|---|
| `crf-search` | wyszukiwanie binarne najlepszego CRF wg progu VMAF/XPSNR (bez tworzenia finalnego pliku) |
| `auto-encode` | `crf-search` + pełne kodowanie do finalnego pliku jednym poleceniem (przepis 5) |
| `encode` | koduje z **podaną wprost** wartością `--crf` (bez wyszukiwania, przepis 8) |
| `sample-encode` | kodowanie i analiza pojedynczych próbek (niżej poziomowe, używane wewnętrznie przez `crf-search`) |
| `vmaf` | pełne porównanie VMAF dwóch gotowych plików: `--reference`/`--distorted` (przepis 6) |
| `xpsnr` | jak `vmaf`, ale metryką XPSNR |

| Opcja `crf-search`/`auto-encode` | Działanie |
|---|---|
| `-e, --encoder <ENC>` | domyślnie `libsvtav1`; też `libx264`/`libx265`/`libvpx-vp9`/inne |
| `--min-vmaf <N>` | docelowy minimalny VMAF (domyślnie **95**) |
| `--min-xpsnr <N>` | użyj XPSNR zamiast VMAF |
| `--max-encoded-percent <N>` | maksymalny % rozmiaru oryginału (domyślnie **80**) |
| `--samples <N>` / `--sample-every <czas>` | liczba próbek do analizy (domyślnie co 12 minut materiału) |
| `--sample-duration <czas>` | długość pojedynczej próbki (domyślnie 20 s) |
| `--preset <0-13>` | preset SVT-AV1 (szybkość vs jakość; domyślnie 8) |
| `--vfilter <FILTR>` | filtr ffmpeg zastosowany przed kodowaniem (też do VMAF referencji) |
| `--keep` / `--temp-dir <ścieżka>` | zachowaj pliki tymczasowe próbek do inspekcji (przepis 9) |
| `--stdout-format <human\|json>` | JSON do integracji programowej (przepis 7) |
| `--thorough` | szukaj dokładniej (węższa tolerancja VMAF) |

## 4. Przepisy krok po kroku (przetestowane na serwerze)

Źródło testowe: 2-sekundowy syntetyczny klip 320×240 (`testsrc` + `sine`, H.264, **32 529 B**).

**1. Weryfikacja braku SVT-AV1 w zwykłym `ffmpeg` — kontekst dla przepisu 2**
```
ffmpeg -i zrodlo.mp4 -c:v libsvtav1 -t 1 -y test.mp4
```
Wynik próby sprzed 02.10.2026 (stary `ffmpeg` 7.0.2 bez `--enable-libsvtav1`): `Unknown encoder 'libsvtav1'`.
Od 02.10.2026 `ffmpeg` w `bin/` to 9.0.2 z SVT-AV1, więc to polecenie działa także bez nakładki `ab-av1`.

**2. Podstawowe `crf-search` — znajdowanie optymalnego CRF**
```
ab-av1 crf-search -i zrodlo.mp4 --min-samples 1 --samples 1
```
Wynik próby: **exit 0**, log pokazuje próby przy CRF 37.5 (VMAF 95.67, 35% rozmiaru), 57 (VMAF 92.14, 18%),
41.25 (VMAF 95.07, 30%) — wynik końcowy: `crf 41.25 successful`, `VMAF 95.07 predicted video stream size
9.64 KiB (30%)` — wyszukiwanie binarne trafia w CRF spełniający domyślny próg (min-vmaf 95) przy najmniejszym
przewidywanym rozmiarze, bez kodowania całego pliku przy każdej próbie.

**3. Własny, niższy próg VMAF (większa kompresja)**
```
ab-av1 crf-search -i zrodlo.mp4 --min-samples 1 --samples 1 --min-vmaf 85
```
Wynik próby: **exit 0**, znaleziony CRF **65** (znacznie wyższy = mocniejsza kompresja niż CRF 41.25 z
przepisu 2), `VMAF 85.17`, **13%** przewidywanego rozmiaru oryginału — potwierdza, że obniżenie progu
jakości poprawnie prowadzi do agresywniejszej kompresji, dokładnie zgodnie z oczekiwaniem.

**4. Pomiar czasu — dlaczego próbkowanie jest szybsze niż pełne kodowanie**
Widoczne w logach przepisów 2-3: `taking 0 seconds` dla każdej próbki (próbka 20 s materiału testowego przy
tak krótkim klipie 2 s w praktyce to cały klip) — dla dłuższych, rzeczywistych plików różnica jest
kluczowa: `crf-search` koduje tylko **kilka 20-sekundowych próbek**, nie cały plik, przy każdej próbie CRF —
oszczędność czasu rośnie proporcjonalnie do długości pełnego materiału względem próbek.

**5. `auto-encode` — pełny cykl jednym poleceniem (szukanie + finalne kodowanie)**
```
ab-av1 auto-encode -i zrodlo.mp4 -o wynik-auto.mp4 --min-samples 1 --samples 1
```
Wynik próby: **exit 0**, log kończy się `encoding wynik-auto.mp4`, `Encoded 28.45 KiB (90%)`, plik
**29 135 B** (z oryginalnych 32 529 B) — potwierdzone `ffprobe`: `codec_name=av1` (wideo) + `codec_name=aac`
(dźwięk zachowany) — **to najważniejsze, praktyczne polecenie tego narzędzia**: jedna komenda od źródła do
gotowego, skompresowanego pliku z automatycznie dobraną jakością.

**6. Niezależna weryfikacja VMAF gotowego wyniku (`vmaf` jako osobne polecenie)**
```
ab-av1 vmaf --reference zrodlo.mp4 --distorted wynik-auto.mp4
```
Wynik próby: **exit 0**, `95.07185` — **zgodne co do wartości** z VMAF raportowanym przez `crf-search`
(przepis 2, „VMAF 95.07") dla tego samego CRF — dobra, niezależna kontrola spójności wyniku. **Pułapka
nazw flag:** poprawne nazwy to `--reference`/`--distorted` **bez** krótkich form `-r`/`-i` (błąd `error:
unexpected argument '-r' found` przy próbie użycia skróconych flag z innych podpoleceń — flagi różnią się
między podpoleceniami, sprawdzaj `ab-av1 POLECENIE --help` osobno).

**7. Wyjście JSON do integracji programowej**
```
ab-av1 crf-search -i zrodlo.mp4 --min-samples 1 --samples 1 --stdout-format json
```
Wynik próby: log INFO nadal na stderr (czytelny dla człowieka), ale na **stdout** wypisywane są linie JSON
(JSONL — jeden obiekt na zdarzenie), np. `{"crf":41.25,"from_cache":true,"predicted_encode_percent":30.34,
"predicted_encode_seconds":0.081,"predicted_encode_size":9868,"type":"crf-search-done","vmaf":95.07}` —
gotowe do parsowania w skrypcie bez konieczności wyciągania liczb z tekstu logu.

**8. `encode` bezpośredni z już znaną wartością CRF (bez wyszukiwania)**
```
ab-av1 encode -i zrodlo.mp4 -o wynik-encode-direct.mp4 --crf 41.25
```
Wynik próby: **exit 0**, plik **29 135 B** — **dokładnie ten sam rozmiar** co wynik `auto-encode` z
przepisu 5 (który wewnętrznie znalazł i użył tego samego CRF) — potwierdza deterministyczność kodowania
przy tej samej wartości CRF; przydatne, gdy CRF już wcześniej ustalono (np. z poprzedniego `crf-search` na
podobnym materiale) i chce się pominąć powtórne, niepotrzebne wyszukiwanie.

**9. Zachowanie plików tymczasowych próbek do inspekcji (`--keep`/`--temp-dir`)**
```
ab-av1 crf-search -i zrodlo.mp4 --min-samples 1 --samples 1 --keep --temp-dir keeptest --cache false
```
Wynik próby: pliki próbek **zachowane** w `keeptest/.ab-av1-XXXXXXXX/zrodlo.av1.crfXX.mp4` (jeden na każdą
próbowaną wartość CRF) — potwierdzone `ffprobe`: `codec_name=av1` na próbce — przydatne do ręcznej,
wizualnej inspekcji konkretnej próbki, jeśli automatyczny wynik VMAF budzi wątpliwości (np. podejrzenie
artefaktu niewidocznego dla samej metryki liczbowej).

**10. Preset SVT-AV1 (szybkość vs jakość)**
`--preset <0-13>` (domyślnie 8 dla SVT-AV1, potwierdzone w `--help`) — niższe wartości to wolniejsze
kodowanie z lepszą kompresją przy tej samej jakości, wyższe to szybsze kodowanie kosztem gorszej kompresji;
nie testowano numerycznie wpływu na tym krótkim klipie (różnica byłaby znikoma przy tak małym materiale),
ale mechanizm potwierdzony jako dostępny i zgodny ze standardową dokumentacją SVT-AV1.

**11. Filtr wideo stosowany też do referencji VMAF**
`--vfilter` (potwierdzone w `--help`) stosuje się **zarówno** do kodowanego materiału, **jak i** do
referencji użytej przy liczeniu VMAF — istotne przy operacjach typu przycinanie (`crop`): bez tego VMAF
porównywałby przycięty, zakodowany wynik z **nieprzyciętym** oryginałem, co dawałoby bezsensownie niski
wynik; `--reference-vfilter` pozwala nadpisać to zachowanie osobno, jeśli naprawdę potrzebne.

**12. Ograniczenie: XPSNR nie znalazł CRF na syntetycznym wzorcu testowym**
```
ab-av1 crf-search -i zrodlo.mp4 --min-samples 1 --samples 1 --min-xpsnr 30
```
Wynik próby: **exit 1**, `Error: Failed to find a suitable crf` — log pokazuje **ujemne** wartości XPSNR
(`-5.16`) przy CRF zarówno wysokim (18), jak i bardzo niskim (5, silny nadmiar jakości) — metryka nie
poprawia się nawet przy ekstremalnie niskim CRF, sugerując, że **syntetyczny wzorzec `testsrc` ffmpeg nie
jest reprezentatywnym materiałem dla analizy XPSNR** (prawdopodobnie specyficzne wzorce/krawędzie testowe
wchodzą w interakcję z algorytmem XPSNR w nietypowy sposób) — **nie potraktuj tego jako dowodu na błąd w
`ab-av1`**: testuj tryb XPSNR na prawdziwym materiale wideo, nie na syntetycznych klipach `lavfi`, zanim
wyciągniesz wnioski o jego przydatności.

## 5. Rozumienie VMAF — co dokładnie oznaczają liczby z przepisów 2-9

VMAF (Video Multimethod Assessment Fusion, opracowany przez Netflix) to obiektywna metryka jakości w skali
**0-100**, łącząca kilka modeli percepcyjnych w jeden wynik przewidujący, jak **człowiek** oceniłby różnicę
jakości między oryginałem a wersją skompresowaną — w odróżnieniu od prostszych metryk jak PSNR/SSIM, VMAF
lepiej koreluje z rzeczywistą ludzką percepcją. Orientacyjna interpretacja progów (wiedza ogólna o metryce,
nie ustalenie z tej sesji testowej):
- **VMAF ≥ 95** (domyślny próg `ab-av1`, przepis 2): strata praktycznie niedostrzegalna dla większości
  widzów w typowych warunkach oglądania — dobry domyślny wybór dla materiału premium/reklamowego.
- **VMAF 85-94** (przepis 3, tu: 85,17): strata zauważalna przy uważnym porównaniu obok-oryginału, ale
  akceptowalna dla wielu zastosowań (podgląd, materiał wewnętrzny, szybka dystrybucja).
- **VMAF < 80**: strata zwykle zauważalna nawet bez porównania — do materiałów, gdzie rozmiar pliku jest
  ważniejszy niż wierność wizualna.
Wybór progu to zawsze kompromis rozmiar/jakość specyficzny dla zastosowania — `ab-av1` automatyzuje
**znalezienie** CRF dla zadanego progu, nie decyduje **jaki próg** jest właściwy dla danego zlecenia
klienta; tę decyzję podejmuje osoba zlecająca/agent na podstawie przeznaczenia materiału.

## 6. Scenariusz: seria krótkich filmów promo do publikacji web

Zlecenie „skompresuj 10 filmów promo do jak najmniejszego rozmiaru bez utraty widocznej jakości, do
publikacji na stronie": (1) na **pierwszym** pliku uruchom `crf-search` (przepis 2) z domyślnym progiem
VMAF 95 i zanotuj znaleziony CRF; (2) jeśli pozostałe pliki są **podobnego typu materiału** (ta sama kamera/
scena/styl), można przyspieszyć pracę używając tego samego CRF wprost przez `encode --crf` (przepis 8) na
kolejnych plikach zamiast powtarzania pełnego wyszukiwania na każdym — oszczędność czasu przy dużej serii,
kosztem odrobiny precyzji (różne ujęcia mogą mieć różną optymalną wartość CRF); (3) dla materiału **istotnie
różniącego się** (inna scena, dużo ruchu vs statyczne ujęcie) uruchom `auto-encode` (przepis 5) osobno na
każdym, żeby zachować precyzyjne dopasowanie CRF do konkretnej treści; (4) końcowa kontrola przez `vmaf`
(przepis 6) na próbce finalnych plików jako niezależne potwierdzenie jakości przed publikacją.

## 7. ab-av1 na tle ręcznego kodowania AV1

| Podejście | Zaleta | Wada |
|---|---|---|
| `ab-av1 auto-encode` (ten skill) | automatyczny dobór CRF do zadanej jakości, jedna komenda | narzut czasowy na próbkowanie (choć mały względem pełnego kodowania na dużych plikach) |
| Ręczny `ffmpeg9 -c:v libsvtav1 -crf N` | pełna kontrola, brak narzutu na próbkowanie | wymaga wcześniejszej wiedzy o właściwym CRF dla danego materiału (zwykle metodą prób i błędów) |
| Stałe ustawienie CRF „na oko" dla całej serii | najszybsze, brak dodatkowych kroków | różne materiały mają różną optymalną wartość CRF — ryzyko albo zbędnie dużych plików, albo widocznej utraty jakości na trudniejszych scenach |

`ab-av1` sprawdza się najlepiej tam, gdzie **jakość ma być gwarantowana obiektywną metryką**, a nie
przyjętym z góry, niesprawdzonym ustawieniem — koszt (czas na próbkowanie) jest zwykle znikomy względem
czasu pełnego kodowania na realnym, dłuższym materiale produkcyjnym klienta.

## 7a. Na prawdziwym materiale: próg na średnią a najgorsze klatki (sprawdzone 02.10.2026)

`ab-av1 crf-search -i wzorzec.mkv --min-vmaf 95 --preset 6` na 10 s zwiastuna „Big Buck Bunny”
1080p (CC BY) — 29 s, wynik **CRF 33,25** (VMAF próbek 95,03, przewidywany rozmiar 1,05 MiB).
Pełne kodowanie tego materiału SVT-AV1 p6 CRF 30 dało VMAF średnio 95,7, ale 5% najgorszych klatek
92,8 i minimum 82,8 (ciemne wyciemnienie na końcu — skill `wideo-metryki-i-pakowanie`). Wnioski:
- `--min-vmaf` dotyczy **średniej z próbek** — przy materiale z ciemnymi scenami, mgłą, gradientami
  ustaw próg 1–2 punkty wyżej (np. 96–97 dla dostawy klientowi), bo średnia ukrywa słabe klatki;
- po kodowaniu z wybranym CRF zmierz cały plik `ffmpeg-quality-metrics` i sprawdź p5/min;
- próbki ab-av1 mogą ominąć krótką trudną scenę — dla materiału < 1 min koduj całość i mierz.

## 8. Jakość, wydajność, pułapki

- **Mechanizm ffmpeg9 już podłączony przez wrapper** (sekcja 2) — nie trzeba żadnej ręcznej konfiguracji;
  jeśli mimo to pojawi się błąd „Unknown encoder", sprawdź czy wywołujesz `ab-av1` (wrapper), nie
  bezpośrednio binarium w `/danaco-nexus/danaco-programs/wideo/ab-av1/program/ab-av1` z pominięciem PATH wrappera.
- **Nazwy flag różnią się między podpoleceniami** (przepis 6) — zawsze `ab-av1 PODPOLECENIE --help` przed
  zgadywaniem skróconej flagi.
- **XPSNR wymaga prawdziwego materiału do sensownej oceny** (przepis 12) — nie testuj tego trybu na
  syntetycznych wzorcach `lavfi`.
- **`crf-search` sam w sobie NIE tworzy finalnego pliku** — tylko znajduje wartość CRF; do gotowego pliku
  potrzebny `auto-encode` (przepis 5) albo osobne `encode --crf` (przepis 8) z już znaną wartością.
- **Determinizm przy tym samym CRF** (przepis 8) — ten sam CRF na tym samym źródle daje bajtowo bardzo
  zbliżony/identyczny wynik, przydatne przy powtarzalnych zadaniach wsadowych.
- **Cache przyspiesza powtórne wywołania** (`--cache`, domyślnie włączony) — kolejne uruchomienia na tym
  samym pliku z tymi samymi parametrami próbek korzystają z poprzednich wyników (widoczne w logach jako
  `(cache)`) zamiast ponownego kodowania próbek.

## 8b. Dlaczego wrapper-owe odkrycie w sekcji 2 ma znaczenie dla całej partii programów

Wzorzec „polecenie w `/danaco-nexus/danaco-programs/bin` to w rzeczywistości skrypt powłoki modyfikujący `PATH` przed
uruchomieniem właściwego programu" nie jest unikalny dla `ab-av1` — warto go rozpoznawać przy diagnozowaniu
**dowolnego** narzędzia w tym zestawie serwera, które w nazwie/opisie wspomina konkretną wersję zależności
(np. „używa ffmpeg 9", jak w komentarzu w samym skrypcie `ab-av1`). Zanim założysz, że narzędzie znajdzie
niewłaściwą wersję zależności i zaczniesz ręcznie manipulować `PATH`/`--ffmpeg`-podobnymi flagami, sprawdź
najpierw `cat /danaco-nexus/danaco-programs/bin/NAZWA-PROGRAMU` — jeśli to skrypt powłoki (nie binarny plik ELF),
prawdopodobnie już zawiera potrzebną konfigurację, tak jak w tym przypadku. To samo dotyczy odwrotnej
sytuacji — jeśli narzędzie **zawodzi** z błędem sugerującym brakującą zależność, warto sprawdzić, czy
istnieje osobna, dedykowana kompilacja tej zależności gdzie indziej w `/danaco-nexus/danaco-programs` (jak `ffmpeg9`
obok zwykłego `ffmpeg`), zanim uzna się problem za nierozwiązywalny brak w całej instalacji serwera — ta partia serwera świadomie utrzymuje kilka wariantów
tych samych narzędzi bazowych (np. `ffmpeg`/`ffmpeg9`, `python`/warianty domenowe) właśnie po to, żeby
poszczególne, wyspecjalizowane programy mogły podpiąć dokładnie tę wersję zależności, jakiej potrzebują,
bez wzajemnych konfliktów wersji.

## 9. Łączenie z innymi programami i weryfikacja wyniku

- **Weryfikacja kodeka wyniku:** `ffprobe -show_entries stream=codec_name` (użyte w przepisach 5, 9) —
  niezależne od `ab-av1` potwierdzenie, że wynik to rzeczywiście AV1, nie cichy fallback na inny kodek.
- **Dalsza obróbka:** wynik `auto-encode` (plik `.mp4` z AV1) gotowy do dalszego przetwarzania przez
  `ffmpeg9` (np. mux z innymi ścieżkami, `mkvmerge` do kontenera MKV) bez dodatkowej konwersji.
- **Pipeline typowy dla materiału promo:** pełny materiał źródłowy → `ab-av1 auto-encode` z domyślnym
  progiem VMAF 95 (jakość „niewidocznej straty") → weryfikacja `ffprobe`/odtworzenie próbki → dostarczenie
  klientowi najmniejszego możliwego pliku przy zachowanej jakości, bez ręcznego eksperymentowania z CRF.
- **Porównanie z ręcznym kodowaniem:** `ffmpeg9 -c:v libsvtav1 -crf N` bezpośrednio, jeśli CRF już znany z
  wcześniejszego `ab-av1 crf-search` na podobnym materiale tego samego klienta — unika powtarzania
  wyszukiwania dla kolejnych, podobnych plików tej samej kampanii.

## 10. Licencja

`ab-av1`: licencja **MIT** — użycie komercyjne bez ograniczeń. Wykorzystuje pod spodem **SVT-AV1**
(licencja BSD-2-Clause-Patent, projekt Alliance for Open Media) przez `ffmpeg9` oraz bibliotekę **libvmaf**
(BSD-2-Clause, Netflix) do obliczeń VMAF — obie w pełni wolne do użytku komercyjnego, spójne z licencją
samego `ab-av1`. Sam kodek **AV1** jest wolny od opłat licencyjnych/royalty (w odróżnieniu od HEVC/H.265,
gdzie różne pule patentowe mogą wymagać opłat przy pewnych zastosowaniach komercyjnych na dużą skalę) — to
dodatkowa, praktyczna zaleta wyboru AV1 (przez `ab-av1`) dla treści dystrybuowanych komercyjnie, poza samą
efektywnością kompresji.

## 11. Dodatkowe uwagi o dokładności wyszukiwania

Parametr `--thorough` (sekcja 3) zwiększa precyzję wyszukiwania kosztem czasu — domyślnie tolerancja VMAF
rośnie z każdą kolejną próbą (0,1 → 0,2 → 0,4 itd.), więc wynik może być nieznacznie poniżej zadanego progu
przy standardowym trybie; `--thorough` wymusza szukanie aż do uzyskania CRF w granicach `min_vmaf + 0,05`
albo wyczerpania wszystkich możliwości. Dla materiału o krytycznym znaczeniu (np. reklama telewizyjna z
rygorystycznymi wymaganiami jakości klienta) rozważ `--thorough` mimo dłuższego czasu wyszukiwania — dla
zwykłego materiału web/social media domyślna tolerancja jest zwykle wystarczająca i szybsza.
