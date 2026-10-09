---
name: ocr-vlm
description: "OCR modelem wizyjno-językowym (VLM) w pełni lokalnie na CPU, bez sieci i bez klucza API — tam, gdzie klasyczny OCR (tesseract, paddleocr) zawodzi — pismo odręczne i odręczne wpisy w formularzach, maszynopis, zeskanowane akta z kilkoma dokumentami albo stronami na jednej karcie, przekrzywione i obrócone strony, drobny druk, tabele z tekstem przyciętym na krawędzi strony. Trzy warianty modelu wybierane opcją --model — szybki model domyślny (sekundy na stronę, dobrze radzi sobie z pismem odręcznym), model wyspecjalizowany w tabelach i drobnym druku, oraz najwolniejszy i najdokładniejszy, tylko do małych wycinków (data, podpis, dopisek), nie całych stron. Sięgaj po ten skill przy „przeczytaj odręczny wpis / datę / podpis”, „OCR skanu albo zdjęcia dokumentu”, „formularz z odręcznymi danymi”, „kilka dokumentów na jednej stronie skanu”, „tabela z urwaną cyfrą na brzegu strony” — a także zawsze, gdy tesseract albo paddleocr dają błędny albo pusty wynik na piśmie odręcznym. WAŻNE — model bywa zbyt pewny siebie, na zasłoniętym fragmencie (znak wodny, zabrudzenie) potrafi zmyślić płynne, poprawne gramatycznie zdanie zamiast go pominąć; przy danych o znaczeniu prawnym/finansowym zawsze porównuj wynik z drugim silnikiem (tesseract) i traktuj rozbieżność jako sygnał do ręcznej weryfikacji z oryginałem."
---

# ocr-vlm — OCR modelem wizyjno-językowym na CPU (llama.cpp)

## 1. Do czego służy, mocne strony, kiedy NIE używać

`ocr-vlm` to nakładka bash na `llama-mtmd-cli` (llama.cpp, tryb multimodalny), która uruchamia
jeden z trzech lokalnych modeli wizyjno-językowych (VLM) na obrazie i zwraca odczytany tekst
(Markdown) na standardowe wyjście. W odróżnieniu od klasycznego OCR (detektor linii + rozpoznawanie
znaków, jak w `tesseract` czy `paddleocr`), VLM **czyta obraz tak, jak czyta go człowiek** — rozumie
kontekst, składa litery w słowa przez model językowy, nie tylko dopasowuje kształty glifów. To daje
mu przewagę tam, gdzie kontur litery jest niejednoznaczny (pismo odręczne, zabrudzenia), ale niesie
też ryzyko odwrotne do klasycznego OCR: zamiast bełkotu przy nieczytelnym fragmencie, potrafi zwrócić
płynny, ale **zmyślony** tekst (przepis 16 — najważniejsza pułapka tego skilla).

**Trzy modele (opcja `--model`), zweryfikowane na tym serwerze 28.09.2026:**

| `--model` | Model | Mocna strona | Słabość | Orientacyjny czas |
|---|---|---|---|---|
| `szybki` (domyślny) | model OCR ok. 3 mld parametrów (Q8_0 GGUF) | pismo odręczne, szybkość, całe strony | zabrudzone kserokopie, gubi ogonki pod obciążeniem | 2–30 s/strona |
| `tabele` | PaddleOCR-VL 1.6 (GGUF) | tabele, drobny druk, odtwarza przycięte na brzegu znaki | wolniejszy na piśmie odręcznym niż `szybki` | kilkanaście–30 s/strona |
| `dokladny` | Qwen3-VL-8B-Instruct (Q4_K_M GGUF) | najdokładniejszy na małych wycinkach | ~10–11 min na całą stronę (dane koordynatora, nie mierzone tutaj); na mocno zabrudzonych stronach może się zapętlić (przepis 15) | ~10 s/wycinek |

**Mocne strony (potwierdzone własnymi próbami, sekcja 5):**
- **Jedyna opcja na serwerze, która czyta pismo odręczne sensownie** — w tym samym zadaniu
  `tesseract`, `trocr` (wycofany 02.10.2026) i `florence2` zawodzą (dane koordynatora z realnych akt:
  TrOCR ✗, tesseract ✗, Florence-2 ✗; próba audytu 02.10.2026: TrOCR „Prosze a zwrot kosztow podriziy 1953”; tu `szybki`/`dokladny` ✓). Formularz z odręcznie wpisanym imieniem, datą, miejscowością,
  numerem sprawy i podpisem — odczyt bezbłędny w 12,1 s (przepis 1).
- **Rozumie strukturę strony**: dwa osobne dokumenty na jednej karcie skanu odczytane z zachowaniem
  podziału i nagłówków, bez zlania w jeden akapit (przepis 11) — realny scenariusz przy aktach, gdzie
  na jedną kartę skanu trafiają 2–4 strony dokumentu.
- **Odtwarza znaki przycięte na brzegu strony**, jeśli zostało widoczne choć część kreski glifu —
  tabela z cyframi obciętymi w połowie odtworzona bezbłędnie przez modele `tabele` i `szybki`
  (przepis 4–5); przy **całkowicie** obciętej cyfrze żaden model nic nie zgadnie.
- **Sam wykonuje transkrypcję kontekstową** — w pełnym łańcuchu na maszynopisie poprawnie złożył
  „Świadek Żaneta Wróbel”, numer NIP, REGON i kwotę w złożonym zdaniu, tam gdzie `tesseract` na tej
  samej stronie pomylił pojedyncze cyfry (REGON „000331501” → „000531501” — przepis 17).
- **W pełni lokalny i offline** — zero zależności od sieci, dane dokumentu nie opuszczają serwera;
  istotne przy aktach objętych tajemnicą.

**Kiedy NIE używać i czym zastąpić:**
- **Duży wolumen czystego druku** (dziesiątki/setki stron, potrzebna pewność/ramki w pikselach,
  JSON do dalszego przetwarzania) → `paddleocr ocr` — szybszy (sekundy), zwraca `rec_scores` i
  `rec_boxes` w pikselach oryginału, bez ryzyka konfabulacji charakterystycznego dla VLM.
- **Cały dokument do Markdown/DOCX/XLSX z tabelami w ramkach i wzorami** → `paddleocr pp_structurev3`
  — solidniejsza struktura wielostronicowa niż swobodny Markdown `ocr-vlm --model szybki`.
- **Mocno zabrudzona kserokopia, na której `szybki` daje pojedyncze słowa a `dokladny` się zapętla**
  (dane koordynatora z realnych akt) → `tesseract` po ręcznej obróbce kontrastu/progu (przepis 9) —
  jedyna opcja w skrajnych przypadkach, mimo słabszej jakości niż VLM na czytelnym materiale.
- **PDF z warstwą tekstu, nie skan** → `pdftotext -layout`, `docling` — nie trzeba w ogóle OCR.
- **Cyrylica, greka, CJK, arabski** → żaden z trzech modeli GGUF na tym serwerze nie ma dla tych
  alfabetów wsparcia sprawdzonego; ryzyko cichej konfabulacji jest tu jeszcze wyższe niż po polsku.
- **Setki stron w rozsądnym czasie z modelem `dokladny`** → nierealne (dziesiątki minut/strona); do dużych
  wolumenów zawsze `szybki` albo `tabele`, `dokladny` tylko na pojedyncze trudne wycinki.
- **Przeszukiwalny PDF (warstwa tekstu w pliku wyjściowym)** → `ocrmypdf -l pol`, nie `ocr-vlm`
  (ten zwraca tylko tekst na stdout, nie modyfikuje PDF).

## 2. Uruchamianie na serwerze Nexusa

Polecenie: `/danaco-nexus/danaco-programs/bin/ocr-vlm` (jest w PATH). Silnik:
`/danaco-nexus/danaco-programs/kod/llama-cpp/program/src/build/bin/llama-mtmd-cli`, wersja **0.5.0-dev**
(build 1, commit `308883b`, llama.cpp/ggml). Modele w `/danaco-nexus/danaco-programs/modele/dokumenty/`:

```
ocr-szybki-gguf/ocr-szybki-Q8_0.gguf                         3,1 GB
ocr-szybki-gguf/mmproj-ocr-szybki-Q8_0.gguf                  448 MB
ocr-tabele-gguf/PaddleOCR-VL-1.6-GGUF.gguf                    936 MB
ocr-tabele-gguf/PaddleOCR-VL-1.6-GGUF-mmproj.gguf             882 MB
ocr-dokladny-gguf/Qwen3VL-8B-Instruct-Q4_K_M.gguf            5,0 GB
ocr-dokladny-gguf/mmproj-Qwen3VL-8B-Instruct-F16.gguf         1,2 GB
```

Każde wywołanie ładuje model od nowa (brak trybu serwera) — sam odczyt malutkiego wycinka trwa
≥5 s głównie na wczytanie pliku GGUF z dysku; **jeśli trzeba przetworzyć wiele obrazów tym samym
modelem, podaj je w jednym wywołaniu** (`ocr-vlm --model szybki a.png b.png c.png`) zamiast wołać
polecenie osobno dla każdego — oszczędza to powtórne ładowanie modelu (przepis 12: dwa obrazy razem
11,5 s; osobno wyszłoby ok. 12,8 s plus drugie ładowanie modelu policzone osobno robi różnicę przy
większej liczbie plików).

**Piaskownica `run_program`** (bez okna, tylko CPU, zapis wyłącznie w katalogu roboczym zadania,
HOME w katalogu roboczym, sieć przez pośrednika — bez znaczenia, `ocr-vlm` nie łączy się z siecią).
Sprawdzone w tej sesji z podstawionym `HOME`/`TMPDIR` na pusty katalog roboczy: **żadnych zapisów
poza standardowym wyjściem** — ani w podstawionym `HOME`/`TMPDIR`, ani w prawdziwym katalogu domowym.
W przeciwieństwie do np. `paddleocr` (który zawsze zakłada `$TMPDIR/paddlex-cache`), `ocr-vlm` niczego
nie zostawia na dysku poza tym, co sam przekierujesz — bezpieczny domyślnie w piaskownicy.

**Składnia:**
```
ocr-vlm [--model szybki|tabele|dokladny] [--polecenie TEKST] [--ramki] [--watki N] [--tokeny N] OBRAZ...
```
Wejście: PNG/JPG. **Nie przyjmuje PDF bezpośrednio** — najpierw `pdftoppm -r 300 -png plik.pdf strona`
(przepis 17, sekcja 6). Wynik: tekst (Markdown) na stdout; przy więcej niż jednym obrazie każdy
poprzedzony nagłówkiem `=== nazwa_pliku` (przepis 12).

## 3. Opcje istotne w praktyce

- **`--model`** (domyślnie `szybki`) — patrz tabela w sekcji 1. Zacznij zawsze od modelu domyślnego;
  sięgnij po model do tabel przy drobnym druku/tabelach, po najdokładniejszy tylko na **wycinku**
  (wytnij `magick -crop` fragment z datą/podpisem/dopiskiem), nigdy na całej zabrudzonej stronie.
- **`--polecenie TEKST`** — nadpisuje domyślny prompt modelu. Domyślne prompty wbudowane w skrypt:
  `szybki` → `<|grounding|>Convert the document to markdown.` (z odczytu skryptu; ta wersja
  dołącza znaczniki ramek, usuwane potem z wyniku — patrz `--ramki`), `tabele` → `OCR:`, `dokladny` →
  pełne polskie zdanie instrukcji „Przepisz dokładnie cały tekst z obrazu w kolejności czytania…”.
  Na małym wycinku (data, jedno słowo, krótki dopisek) użyj krótszego promptu `"Free OCR."` — działa
  z modelem `szybki` i jest zauważalnie szybszy niż domyślny prompt grounding na całej stronie
  (przepis 2: 5,4 s na wycinek z promptem skróconym; por. przepis 1: 12,1 s na całą stronę domyślnym
  promptem).
- **`--ramki`** — zostawia surowe znaczniki `<|ref|>tekst<|/ref|><|det|>[[x1,y1,x2,y2]]<|/det|>`
  zamiast je wycinać. **Uwaga**: współrzędne w tych znacznikach **nie są wprost pikselami pliku
  wejściowego** — na obrazie 700×150 px model zwrócił bbox `[90, 45, 560, 238]`, gdzie druga
  współrzędna Y (238) przekracza wysokość obrazu; to najpewniej siatka wewnętrznego rozmiaru
  przetwarzania modelu, nie oryginału (przepis 13). Jeśli potrzebne dokładne ramki w pikselach
  oryginału, użyj `paddleocr` (`rec_boxes` są już w pikselach) zamiast przeliczać ręcznie tu.
- **`--watki N`** (też zmienna `OCR_VLM_WATKI`, domyślnie 16) — liczba wątków CPU. Serwer ma 32
  rdzenie; w próbach użyto 16–28 bez problemu. **Zmiana liczby wątków może zmienić wynik** nawet przy
  `--temp 0` (kolejność redukcji zmiennoprzecinkowej w mnożeniu macierzy nie jest w pełni
  asocjacyjna) — w dwóch próbach tego samego formularza, raz z 28 wątkami, raz z 16 (przez skrypt
  łańcucha), model odczytał „Żyrardów” w jednej i „Żygardów” w drugiej. Traktuj to jako dodatkowy
  argument za weryfikacją nazw własnych drugim silnikiem, nie za poleganiem na powtórnym uruchomieniu
  z tą samą liczbą wątków — **przy identycznej liczbie wątków wynik jest w pełni powtarzalny**,
  także błędny (przepis 16) — powtórne uruchomienie z tymi samymi ustawieniami nie jest kontrolą.
- **`--tokeny N`** (domyślnie 4096) — limit długości odpowiedzi; to jedyny wbudowany bezpiecznik
  przeciwko zbyt długiemu/zapętlonemu wywołaniu (przepis 14). Ustawienie niskiej wartości **ucina
  wynik czysto** (kod wyjścia 0, brak błędu) — ale bez `--ramki` może zostawić nieusunięty, urwany
  w środku znacznik grounding, bo wyrażenie czyszczące w skrypcie wymaga kompletnej pary
  `<|ref|>…<|/ref|><|det|>…<|/det|>`, żeby ją wyciąć.

## 4. Przygotowanie obrazu przed OCR

`ocr-vlm` sam nie prostuje ani nie obraca strony — to różnica względem `paddleocr`, który ma wbudowaną
klasyfikację orientacji. Łańcuch przygotowania (przetestowany, przepis 10 i 17):

1. **PDF → obraz**: `pdftoppm -r 300 -png wejscie.pdf strona` (300 dpi — wystarcza na druk i pismo
   odręczne średniej wielkości; drobny druk/małe wycinki lepiej z zapasem, np. 400 dpi).
2. **Wykrycie obrotu**: `tesseract strona-1.png - --psm 0` — dla strony obróconej o 90° zwraca
   `Orientation in degrees: 90` / `Rotate: 270` (kąt DO zastosowania, nie kąt bieżący — różnią się).
3. **Korekta**: `magick strona-1.png -rotate "$KAT" strona-naprawiona.png` (przy `Rotate: 0` pomiń —
   plik zostaje bez zmian).
4. Dopiero teraz `ocr-vlm --model … strona-naprawiona.png`.

Ten łańcuch jest zaszyty w `scripts/przetworz-strone.sh` (sekcja 6) — używaj gotowego skryptu zamiast
przepisywać go ręcznie za każdym razem.

## 5. Przepisy (przetestowane na ns341156, 28.09.2026)

Próby: pojedyncza kolejka autorów dla ciężkich programów (`nice -n 19 ionice -c3 timeout 900 …`),
katalog prób własny (nie katalog z poufnymi aktami); kolejkę ciężkich programów dla agenta zapewnia
`run_program` automatycznie, nie trzeba jej odtwarzać. Próbki syntetyczne: PNG z tekstem drukowanym/tabelą
złożone z HTML przez `weasyprint` + `pdftoppm -r 300`, odręczne wpisy złożone krojami **Caveat** i
**Kalam** (`/danaco-nexus/danaco-programs/zasoby/web/kroje/google/ofl/`, oba mają pełny komplet polskich znaków
diakrytycznych — sprawdzone `magick … caption:`; krój **Homemade Apple** ich NIE ma, pomija ą/ę/ż/ś
w renderze, więc nie nadaje się do polskich próbek testowych), maszynopis krojem **Special Elite**
(`…/google/apache/specialelite/`). Wszystkie czasy: serwer współdzielony, `nice -n 19`, 16–28 z 32
wątków — orientacyjne, nie gwarantowane przy obciążonym serwerze.

### Pismo odręczne i formularze

**1. Formularz z pięcioma odręcznymi wpisami (imię, data, miejscowość, nr sprawy, podpis)**
```
ocr-vlm --model szybki --watki 28 formularz.png
```
Wynik (12,1 s): wszystkie pięć pól odczytane bezbłędnie, łącznie z datą „14.04.2015” i numerem
sprawy „KM 3391/26” pisanymi kursywą. Zero błędów przy pierwszym uruchomieniu z 28 wątkami.

**2. Sam wycinek odręcznej daty, prompt skrócony**
```
magick formularz.png -crop 700x150+1050+950 +repage data-wycinek.png
ocr-vlm --model szybki --polecenie "Free OCR." data-wycinek.png
```
Wynik: „14.04.2015”, 5,4 s (vs 12,1 s dla całej strony domyślnym promptem grounding) — dla
pojedynczego pola warto wyciąć wycinek i uprościć prompt zamiast puszczać całą stronę.

**3. Ten sam wycinek modelem najdokładniejszym, do porównania**
```
ocr-vlm --model dokladny data-wycinek.png
```
Wynik: „14.04.2015”, 9,5 s — poprawnie, ale prawie 2× wolniej niż model domyślny na tym samym,
czytelnym wycinku. Sensowne dopiero, gdy model domyślny albo do tabel zawiodą.

### Tabele i cyfry przycięte na brzegu strony

**4. Tabela połączeń z ostatnią cyfrą każdego wiersza przyciętą w połowie (fizyczny brzeg kartki)**
```
ocr-vlm --model tabele --watki 28 przycieta-cyfra.png
```
Przygotowanie próbki: tabela z HTML → PDF (`weasyprint`) → PNG 300 dpi → `magick -crop` tak, żeby
kolumna „Czas [s]” była ucięta mniej więcej w połowie ostatniej cyfry każdego wiersza (184/63/512/27).
Wynik (30,6 s): wszystkie cztery liczby odtworzone poprawnie — model rozpoznaje ukształtowanie
widocznej części kreski i „dopowiada” resztę cyfry, tak jak zrobiłby to czytający człowiek.
**Przy całkowicie brakującej cyfrze (zero widocznych pikseli) żaden model tego nie zrobi** — to
nie jest odczyt, to uzupełnianie z widocznego fragmentu kształtu.

**5. Ta sama tabela modelem domyślnym**
```
ocr-vlm --model szybki --watki 28 przycieta-cyfra.png
```
Wynik (7,5 s, 4× szybciej niż `tabele`): też wszystkie cztery liczby poprawnie, ale raz jako tabela
`<table><tr><td>…` HTML, w innym uruchomieniu na innym obrazie jako tabela Markdown `| … | … |` —
**format wyjścia tabeli z modelu domyślnego nie jest stały**, nie parsuj go na sztywno; jeśli
potrzebny pewny format, wymuś przez `--polecenie` (np. „zwróć wyłącznie tabelę Markdown”) albo
znormalizuj przez `pandoc -f html -t gfm` (jak w skillu `paddleocr`, przepis 18 tamtego skilla).
Koordynator projektu zgłosił na realnych wydrukach list połączeń odwrotny wynik (model domyślny i
najdokładniejszy oddały ucięty znak dosłownie jako „€”, model do tabel poprawnie odtworzył cyfrę) —
**wynik zależy od tego, ile z kształtu cyfry zostało widoczne**; przy skrajnie małym skrawku nie
licz na żaden model i traktuj taką wartość jako nieczytelną, niezależnie od tego, co akurat zwrócił.

### Zabrudzone/zdegradowane kopie — porównanie trzech modeli

Próbka: akapit maszynopisu (frazy z pełnym kompletem polskich znaków diakrytycznych i cyframi
0–9) zdegradowany szumem gaussowskim, rozmyciem, obniżonym kontrastem i mocną kompresją JPEG —
symulacja zabrudzonej kserokopii (nie tak skrajna jak realne akta koordynatora, patrz przepis 8).

**6. Model domyślny**
```
ocr-vlm --model szybki --polecenie "Free OCR." akapit-brudny.jpg
```
Wynik (7,4 s): tekst czytelny i sensowny, ale **traci większość ogonków** — „ą”→„a”, „ć”→„c”,
„ę”→„e”, „ł”→„l”, „ń”→„n”, „ó”→„o”, „ś”→„s”, „ź”→„z” (tylko „ż” przetrwało). Mimo to
`scripts/ocen-slowa.py` (ocena wg `hunspell pl_PL`) dał **100 % „poprawnych” słów** — bo słowo bez
ogonka często przypadkiem trafia w inne istniejące hasło słownika. **Nie ufaj samej ocenie
słownikowej przy tekstach bez diakrytyków — sprawdzaj też wizualnie.**

**7. Model do tabel**
```
ocr-vlm --model tabele akapit-brudny.jpg
```
Wynik (13,9 s): lepiej niż model domyślny — zachował „ć, ł, ń, ó, ś, ż”, zgubił tylko „ą” (→ „a”)
i jedno „ż”→„ż” z błędem odczytu w innym miejscu zdania. Wolniejszy, ale dokładniejszy na tym
materiale niż model domyślny.

**8. Model najdokładniejszy, z ograniczonym `--tokeny` jako zabezpieczeniem czasu**
```
ocr-vlm --model dokladny --tokeny 800 akapit-brudny.jpg
```
Wynik (23,2 s): najlepszy z trójki — zgubił tylko „ą” w pierwszym słowie i odmianę „pisanym”→
„pisany”. Najwolniejszy, ale na małym wycinku wciąż liczony w sekundach, nie w minutach — różnica
czasu vs modele domyślny/do tabel jest tu akceptowalna, w przeciwieństwie do pełnej strony.
Uwaga: to **moja** synteza, mniej agresywna niż realne mocno zabrudzone kserokopie z akt, na których
koordynator zaobserwował **1 poprawne słowo** z modelu domyślnego i **zapętlenie** modelu
najdokładniejszego (77 wierszy wyniku, 19 unikalnych) — patrz przepis 15 o wykrywaniu zapętlenia;
sam nie odtworzyłem zapętlenia na tak małej, mniej zdegradowanej próbce.

**9. Ta sama próbka przez `tesseract` — recepta na obróbkę nie jest uniwersalna**
```
tesseract akapit-brudny.jpg - -l pol                                    # surowy
magick akapit-brudny.jpg -level 0%,65% -threshold 55% oczyszczony.png   # przepis koordynatora
tesseract oczyszczony.png - -l pol
magick akapit-brudny.jpg -normalize -auto-threshold Otsu otsu.png       # wariant Otsu
tesseract otsu.png - -l pol
```
Na tej próbce: `tesseract` surowy odczytał **ostatnie dwa wiersze poprawnie**, ale pierwszy wiersz
(najmocniej zdegradowany) jako bełkot. Recepta koordynatora (`-level 0%,65% -threshold 55%`),
sprawdzona na prawdziwych zabrudzonych kserokopiach z akt, na **mojej** syntetycznej próbce dała
wynik **gorszy** niż surowy `tesseract` (przepalony próg zjadł więcej niż zaszumienie). Wariant
Otsu — podobnie słaby na pierwszym wierszu. **Wniosek: progowanie do OCR trzeba dobierać pod
konkretny skan, nie kopiować gotowej liczby** — wypróbuj 2–3 warianty i porównaj wynik
`scripts/ocen-slowa.py` albo po prostu wizualnie, zamiast ufać jednej recepcie uniwersalnie.
Mimo to na tym materiale `ocr-vlm --model szybki`/`tabele` (przepisy 6–7) i tak dały wyraźnie
czytelniejszy tekst niż jakikolwiek wariant `tesseract` — zacznij od VLM, `tesseract` trzymaj jako
drugi silnik kontrolny albo ostateczność na materiale, na którym VLM odmawia/zapętla się.

### Obrót strony, wiele dokumentów na karcie, wiele plików naraz

**10. Strona obrócona o 90° — wykrycie i korekta przed OCR**
```
KAT=$(tesseract strona-obrocona.png - --psm 0 2>/dev/null | awk -F': ' '/^Rotate:/{print $2}')
magick strona-obrocona.png -rotate "$KAT" strona-naprawiona.png
ocr-vlm --model szybki strona-naprawiona.png
```
Wynik: `tesseract --psm 0` poprawnie wykrył `Rotate: 270` dla strony obróconej o 90°; po korekcie
`ocr-vlm` odczytał wszystkie pola formularza tak samo bezbłędnie jak w przepisie 1. Bez tej korekty
model VLM na mocno obróconej stronie zwykle też sobie radzi gorzej niż na prostej — zawsze prostuj
najpierw, to tańsza operacja niż licznie na model.

**11. Dwa dokumenty na jednej karcie skanu**
```
ocr-vlm --model szybki dwa-dokumenty-na-karcie.png
```
Wynik (8,9 s): oba dokumenty odczytane z zachowaniem osobnych nagłówków i treści, bez zlania w jeden
akapit — model poprawnie rozpoznaje wizualny podział strony (ramki/odstęp) jako granicę dwóch
odrębnych treści. Realny scenariusz przy aktach, gdzie skanowano po 2–4 strony na kartę.

**12. Wiele obrazów w jednym wywołaniu**
```
ocr-vlm --model szybki --polecenie "Free OCR." wycinek1.png wycinek2.png
```
Wynik (11,5 s łącznie): wypis z nagłówkiem `=== wycinek1.png` przed każdym wynikiem. Taniej niż
dwa osobne wywołania (model ładuje się raz) — przy wielu małych wycinkach (np. same daty z wielu
stron) zbieraj je do jednego polecenia zamiast pętli w powłoce wołającej `ocr-vlm` osobno za
każdym razem.

### Bezpieczniki: ramki, limit długości, zapętlenie

**13. `--ramki` pokazuje surowe znaczniki grounding**
```
ocr-vlm --model szybki --ramki data-wycinek.png
```
Wynik: `<|ref|>text<|/ref|><|det|>[[90, 45, 560, 238]]<|/det|>` przed tekstem „14.04.2015”. Bez
`--ramki` ten sam znacznik jest wycinany wyrażeniem regularnym w skrypcie — patrz sekcja 3 o
współrzędnych, które nie odpowiadają wprost pikselom pliku wejściowego.

**14. `--tokeny` jako twardy limit czasu/długości**
```
ocr-vlm --model szybki --tokeny 12 formularz.png
```
Wynik (5,6 s zamiast 12,1 s z pełnym limitem): wyjście ucięte w połowie pierwszego znacznika
grounding, kod wyjścia 0 (brak błędu). To **jedyny** wbudowany mechanizm ograniczający czas
pojedynczego wywołania od strony modelu — używaj go razem z zewnętrznym `timeout`, nie zamiast
niego: `--tokeny` ogranicza długość odpowiedzi (a więc pośrednio czas), `timeout` gwarantuje twardy
limit ściany czasu niezależnie od tego, co robi proces.

**15. Wykrywanie zapętlenia wyniku**
```
ocr-vlm --model dokladny trudny-wycinek.png | python3 scripts/wykryj-petle.py
```
Skrypt liczy udział unikalnych wierszy w wyniku (przy ≥12 wierszach) i ostrzega na stderr + kod
wyjścia 1, gdy poniżej progu (domyślnie 40 %) — dokładnie objaw zaobserwowany przez koordynatora na
realnych aktach: model najdokładniejszy na mocno zabrudzonej stronie wygenerował 77 wierszy wyniku,
z czego tylko 19 unikalnych (te same frazy w kółko aż do limitu `--tokeny`). Przetestowane na
syntetycznym wyniku zapętlonym (60× ta sama fraza → wykryte, `1/60` unikalnych) i na trzech
prawdziwych wynikach z przepisów 1–8 (żaden fałszywy alarm). **Nie odtworzyłem samego zapętlenia
modelu na moich, łagodniejszych próbkach** — opieram rekomendację tego zabezpieczenia na
udokumentowanej obserwacji koordynatora z realnych akt, nie na własnym powtórzeniu awarii. Jeśli
skrypt zgłosi podejrzenie zapętlenia: nie ufaj wynikowi, spróbuj innego modelu (`szybki` zamiast
`dokladny`) albo mniejszego/czytelniejszego wycinka obrazu, nie tylko niższego `--tokeny`.

### Krytyczne: konfabulacja pod zasłoniętym fragmentem

**16. Ukośny znak wodny przecinający wiersz tekstu — model zmyśla zamiast pominąć**
```
ocr-vlm --model szybki --polecenie "Free OCR." akapit-ze-znakiem-wodnym.png
```
Przygotowanie: ten sam akapit maszynopisu co w przepisach 6–9, z nałożonym półprzezroczystym,
obróconym o 25° napisem „KOPIA – POUFNE” (symulacja ukośnego znaku wodnego z realnych akt) w miejscu,
gdzie krzyżuje się z górnym, częściowo obciętym wierszem tekstu. Wynik (dwa identyczne uruchomienia,
7,2 s i 6,7 s): model zwrócił jako pierwszy wiersz zdanie **„są to jedynie położenia, po których
można było się”** — gramatycznie poprawne, złożone z prawdziwych polskich słów, **którego nie ma w
źródle w żadnej postaci** (nie jest to zniekształcony odczyt rzeczywistego tekstu spod znaku wodnego
— to inne zdanie o innej treści). `scripts/ocen-slowa.py` na tym wyniku dał **100,0 % „poprawnych”
słów** — metryka słownikowa jest **ślepa na konfabulację**, bo zmyślone zdanie składa się z realnych
słów języka polskiego. Dla porównania `tesseract` na tym samym miejscu zwrócił widoczny bełkot
(„hntmimiuówieinać” …) — gorszej jakości, ale **rozpoznawalnie fałszywy na pierwszy rzut oka**,
w przeciwieństwie do płynnej konfabulacji modelu VLM.

Błąd jest w pełni **powtarzalny** przy tej samej liczbie wątków (dwa identyczne uruchomienia dały
identyczny wynik) — powtórne uruchomienie z tymi samymi ustawieniami NIE jest sposobem na wykrycie
tego błędu, bo model nie „się pomylił losowo”, tylko konsekwentnie zbudował tę samą, błędną
interpretację zasłoniętego fragmentu. **Jedyne realne zabezpieczenia:**
1. Zawsze porównuj z drugim silnikiem (`tesseract`) linia po linii na fragmentach krytycznych
   (`scripts/sprawdz-liczby.py` robi to automatycznie dla ciągów cyfr — sekcja 6) — sama rozbieżność
   między silnikami, niezależnie od tego, który akurat ma rację, jest sygnałem do sprawdzenia z
   oryginałem.
2. Bądź szczególnie podejrzliwy wobec wierszy stykających się ze znakiem wodnym, pieczęcią,
   zagięciem albo inną zasłoną — to właśnie tam ryzyko konfabulacji jest największe.
3. Zdanie, które nie pasuje tematycznie do sąsiednich (tu: nagle o „położeniach”, w środku akapitu
   o znakach diakrytycznych) to sygnał ostrzegawczy nawet bez porównania z drugim silnikiem — ale
   wymaga to od czytającego (człowieka albo agenta) znajomości kontekstu dokumentu, nie da się tego
   w pełni zautomatyzować.

## 6. Łańcuch pełny i skrypty pomocnicze

`scripts/przetworz-strone.sh` — cały łańcuch z sekcji 4 plus porównanie i kontrole automatyczne:
PDF/obraz → `pdftoppm` (jeśli PDF) → wykrycie i korekta obrotu (`tesseract --psm 0` + `magick
-rotate`) → `ocr-vlm --model … --tokeny …` → `tesseract -l pol` na tej samej stronie (drugi silnik)
→ `scripts/wykryj-petle.py` na wyniku `ocr-vlm` → `scripts/sprawdz-liczby.py` między obydwoma
wynikami. Zapisuje w katalogu wyników: `NN.png` (strona po korekcie), `NN.ocr-vlm.txt`,
`NN.tesseract.txt`, `NN.uwagi.txt` (puste = brak zastrzeżeń automatycznych kontroli).

**17. Pełny łańcuch na dwustronicowym PDF, druga strona obrócona o 90°**
```
scripts/przetworz-strone.sh --model szybki --tokeny 2000 dwie-strony.pdf wyniki/
```
Wynik (22,0 s na obie strony razem): strona 2 wykryta i poprawiona (`obrocono o 270 stopni`,
zgłoszone na stderr), oba pliki `NN.ocr-vlm.txt` czytelne. `scripts/sprawdz-liczby.py` wykrył i
zgłosił realne rozbieżności: na stronie 1 numer sprawy „3391” (`ocr-vlm`) vs „3341” (`tesseract`,
pomylona cyfra w piśmie odręcznym) — sprawdzenie ze źródłem HTML potwierdza, że „3391” było poprawne;
na stronie 2 REGON „000331501” (`ocr-vlm`, poprawnie) vs „000531501” (`tesseract`, błędna cyfra) oraz
kilka dodatkowych zaszumionych ciągów z `tesseract`. **Skrypt tylko zgłasza rozbieżność, nie
rozstrzyga, który silnik ma rację** — w obu przypadkach tutaj lepszy okazał się `ocr-vlm`, ale nie
jest to reguła: w sekcji 3 (pułapka liczby wątków) `tesseract` odczytał nazwę miejscowości
poprawnie akurat tam, gdzie `ocr-vlm` się pomylił — rozbieżność zawsze wymaga sprawdzenia ze
źródłem albo wiedzy domenowej (np. suma kontrolna REGON/NIP), nie automatycznego zaufania jednemu
silnikowi.

`scripts/ocen-slowa.py plik.txt` — odsetek słów przechodzących `hunspell -d pl_PL` (tokeny ≥3 znaki).
Szybki sygnał trójki: bardzo niski wynik = tekst bełkotliwy (prawdopodobnie zawodzi model/skan);
wysoki wynik **nie jest** dowodem poprawności (przepis 16) — to tylko filtr wstępny, nie wyrocznia.

`scripts/sprawdz-liczby.py plik_a.txt plik_b.txt` — wyciąga wszystkie ciągi cyfr (`\d+`, bez łączenia
przez spacje/kropki/ukośniki — każda grupa cyfr to osobny token, żeby porównanie działało niezależnie
od tego, czy silnik zwrócił tabelę HTML czy zwykły tekst rozdzielony spacjami) i pokazuje różnicę
zbiorów; kod wyjścia 1 przy rozbieżności. Testowane na zgodnym i celowo zmienionym (`sed`) wyniku —
w obu przypadkach poprawne wykrycie.

`scripts/wykryj-petle.py [plik.txt]` (albo ze stdin) — patrz przepis 15.

## 7. Jakość, wydajność, limity, pułapki

**Jakość studyjna:** VLM OCR to dane robocze do weryfikacji, nie gotowy wynik — poziom minimum to
sprawdzenie liczb i nazw własnych drugim silnikiem, zwłaszcza w materiale o znaczeniu prawnym.
- Zawsze porównuj krytyczne pola (daty, kwoty, numery spraw, PESEL/NIP/REGON, nazwiska) z drugim
  silnikiem (`scripts/sprawdz-liczby.py` dla cyfr) — pojedynczy odczyt VLM nigdy nie wystarcza jako
  jedyne źródło w dokumencie o skutkach prawnych.
- Diakrytyki giną pierwsze pod obciążeniem (szum, niski kontrast) — model do tabel (`tabele`)
  zachowuje ich więcej niż model domyślny na tym samym materiale (przepisy 6–7), ale żaden nie jest
  w tym niezawodny; nie polegaj na ocenie `hunspell` jako dowodzie poprawności (przepis 6, 16).
  Sprawdzaj polskie nazwy własne (Ź/Ż, Sp. z o.o.) ręcznie — to samo ryzyko co w `paddleocr`
  (mylenie Ź/Ż udokumentowane w tamtym skillu).
- Rozdzielczość wejścia: 300 dpi wystarcza na formularze i maszynopis; drobny druk (poniżej ~10 pt)
  lub bardzo mały wycinek — zwiększ dpi w `pdftoppm -r` albo `magick -resize 200%` przed OCR.

**Wydajność (ns341156, CPU, `nice -n 19`, 16–28 z 32 wątków, serwer współdzielony — realne czasy
przy obciążonym serwerze mogą być dłuższe):**
- Model domyślny: 5–12 s na mały wycinek/stronę A4 przy prostym materiale; ~7 s na zdegradowany
  akapit; kilkanaście s na tabelę.
- Model do tabel: wolniejszy — 14–31 s na te same rozmiary materiału w próbach.
- Model najdokładniejszy: ~9–10 s na mały wycinek (kilka wierszy); **cała strona A4 to rząd 10–11
  minut** (dane koordynatora z realnych akt, nie mierzone w tej sesji) — używaj go wyłącznie na
  wyciętych fragmentach, nigdy na pełnych stronach przy większym wolumenie.
- Większość czasu przy małych wycinkach to wczytanie modelu z dysku, nie sama generacja — łącz wiele
  obrazów w jedno wywołanie zamiast wołać `ocr-vlm` w pętli (sekcja 2, przepis 12).

**Pułapki i naprawy:**
1. **Konfabulacja pod zasłoniętym fragmentem** (znak wodny, zabrudzenie, pieczęć) — model zwraca
   płynne, ale zmyślone zdanie zamiast bełkotu albo pominięcia; w pełni powtarzalne przy tej samej
   liczbie wątków, więc ponowne uruchomienie tego nie wyłapie — patrz przepis 16, najważniejsza
   pułapka tego skilla.
2. **Ocena `hunspell`/`ocen-slowa.py` nie wykrywa konfabulacji** — zmyślone zdanie z prawdziwych słów
   przechodzi test na 100 %. Traktuj tę metrykę jako filtr na bełkot, nie na poprawność treści.
3. **Wynik zależy od liczby wątków** (`--watki`/`OCR_VLM_WATKI`) nawet przy `--temp 0` — inna liczba
   wątków dała inny odczyt nazwy własnej na tym samym obrazie (sekcja 3). Ustal jedną liczbę wątków
   i trzymaj się jej w obrębie jednego zadania dla porównywalności; nie traktuj zmiany liczby wątków
   jako metody „drugiej opinii”.
4. **Format tabeli z modelu domyślnego niestabilny** (HTML raz, Markdown innym razem) — nie parsuj
   sztywnym regexem, znormalizuj `pandoc`-em albo wymuś format przez `--polecenie`.
5. **Całkowicie obcięta cyfra/znak na brzegu strony** — żaden model jej nie odtworzy sensownie
   (przepis 4); to nie jest błąd modelu, po prostu nie ma z czego odczytywać.
6. **PDF wprost do `ocr-vlm`** — nieobsługiwane, program oczekuje PNG/JPG; zawsze `pdftoppm` najpierw
   (sekcja 4).
7. **Model najdokładniejszy na całej zabrudzonej stronie** — ryzyko wielominutowego czasu i/albo
   zapętlenia (przepis 15); ograniczaj go do wycinków i pilnuj `--tokeny` + zewnętrzny `timeout`.
8. **Recepta na progowanie obrazu (`-level`/`-threshold`) z jednego skanu nie przenosi się wprost na
   inny** (przepis 9) — dobieraj empirycznie, porównując `ocen-slowa.py` na wariantach.
9. **Mała wartość `--tokeny` bez `--ramki`** może zostawić nieusunięty, urwany znacznik grounding w
   wyniku modelu domyślnego (przepis 14) — przy bardzo krótkich limitach rozważ `--ramki` i filtruj
   ręcznie, albo po prostu daj wyższy limit.

**Limity:** brak trybu wsadowego/serwera — każde wywołanie ładuje model od zera (patrz sekcja 2 o
łączeniu wielu obrazów); brak wsparcia PDF; model najdokładniejszy praktycznie nieużywalny na pełnych
stronach przy większym wolumenie; alfabety niełacińskie nietestowane i obarczone wyższym ryzykiem
cichej konfabulacji niż polski/angielski, na którym testowano tu i w materiale koordynatora.

## 8. Łączenie z innymi programami i sprawdzanie wyniku

- **Drugi silnik zawsze**: `tesseract -l pol` (najszybszy, dobry na czysty druk) albo
  `paddleocr ocr --lang pl` (dokładniejszy na czystym druku, ma pewność i ramki w pikselach) —
  `scripts/sprawdz-liczby.py wynik_ocr-vlm.txt wynik_drugi.txt` do automatycznego porównania cyfr.
- **PDF wejściowy**: `pdftoppm -r 300 -png plik.pdf strona` przed OCR; jeśli PDF może mieć już warstwę
  tekstu, sprawdź najpierw `pdftotext -layout plik.pdf -` — może w ogóle nie trzeba robić OCR.
- **Kontrola pisowni/literówek po OCR**: `aspell -l pl list`, `cspell` — łapią literówki, nie łapią
  konfabulacji całych zdań (przepis 16) ani błędnych, ale istniejących słów.
- **Numery z sumą kontrolną** (NIP, REGON, PESEL) — po OCR sprawdź sumą kontrolną albo
  `biala-lista-vat`/`gus-regon`, nie tylko wizualnie; to jedyny w pełni automatyczny sposób
  potwierdzenia poprawności takiego numeru bez dostępu do oryginału.
- **Tabela z modelu do tabel/domyślnego → arkusz**: wynik Markdown/HTML → `pandoc -f html -t gfm`
  (normalizacja) → wklej do `qsv`/`duckdb` do dalszej kontroli sum, jak w skillu `paddleocr`.
- **Przeszukiwalny PDF z warstwą tekstu**: `ocr-vlm` tego nie robi — `ocrmypdf -l pol` na całym PDF,
  ewentualnie po ręcznej korekcie tekstu z `ocr-vlm` jako źródła prawdy do wstrzyknięcia inaczej.
- **Podgląd i weryfikacja wzrokowa**: zawsze otwórz (Read) obraz wejściowy obok wyniku tekstowego
  przy polach krytycznych — żadna z automatycznych kontroli w tym skillu nie zastępuje jednego
  spojrzenia na oryginał przy danych, które trafią do dokumentu o skutkach prawnych.

## 9. Licencja

- **`ocr-vlm`** — wewnętrzna nakładka serwera Danaco, bez osobnej licencji.
- **llama.cpp** (silnik `llama-mtmd-cli`) — licencja **MIT**.
- **Model `szybki`** — licencja **MIT** (źródło i karta modelu: `README.md` w katalogu
  `ocr-szybki-gguf`, sprawdzona 28.09.2026).
- **PaddleOCR-VL 1.6** (model `tabele`) — licencja **Apache License 2.0** (plik `README.md` w katalogu modelu i karta
  na Hugging Face, sprawdzona 28.09.2026).
- **Qwen3-VL-8B-Instruct** (model `dokladny`) — licencja **Apache License 2.0** (karta modelu na Hugging Face,
  sprawdzona 28.09.2026).
- Wszystkie trzy modele i silnik dopuszczają użycie komercyjne, bez klauzuli niekomercyjnej i bez
  obowiązku ujawniania, że tekst pochodzi z OCR — zwykła odpowiedzialność za sprawdzenie faktycznej
  poprawności odczytu przed wykorzystaniem w dokumencie o skutkach prawnych pozostaje po stronie
  operatora (przepis 16).
