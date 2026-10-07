---
name: modele-obrazu-specjalistyczne
description: "Dwa małe, wyspecjalizowane modele AI działające na CPU, każdy do jednej wąskiej funkcji na pojedynczym obrazie — mały model wizyjno-językowy odpowiadający po angielsku na pytania o obraz (`moondream`: opis, kolory, kompozycja) i koloryzacja archiwalnych zdjęć czarno-białych modelem DDColor (`koloryzuj`). Sięgaj po ten skill przy: „opisz ten projekt/zdjęcie\", „jakie kolory dominują w tym obrazie\", „ożyw kolorami stare zdjęcie firmowe do historii/kroniki\". Zawiera ważne, uczciwie przetestowane ograniczenie: `moondream` przy pytaniach o kontrast/czytelność bywa niewiarygodny (halucynuje opis niezgodny z rzeczywistością) — patrz sekcja 3."
license: moondream — Apache License 2.0 (wagi modelu, licencja Moondream). koloryzuj (DDColor) — MIT (kod), sprawdź warunki wag modelu przy planach dystrybucji poza serwer (typowe dla modeli akademickich ICCV — używanie na serwerze do usługi dla klienta nie jest tym samym co redystrybucja wag).
---

# Modele obrazu specjalistyczne: moondream i koloryzuj

## 1. Do czego służy ta paczka i kiedy sięgać

Dwa niezależne, małe modele AI, każdy uruchamiany jako pojedyncze polecenie CLI na CPU, bez potrzeby
GPU ani długiego oczekiwania (sekundy, nie minuty, dla typowego obrazu):

| Narzędzie | Funkcja | Model | Czas typowy |
|---|---|---|---|
| `moondream` | Odpowiedź (po angielsku) na dowolne pytanie o obraz | Moondream 2 (GGUF, llama.cpp) | 3–7 s |
| `koloryzuj` | Koloryzacja zdjęcia czarno-białego | DDColor (ICCV 2023) | 2–5 s/zdjęcie |

**Kiedy NIE używać i czym zastąpić:**
- Odczyt tekstu z obrazu (OCR) → `tesseract`/`paddleocr` (trudne zdjęcia: `ocr-vlm`) — `moondream` **potrafi** czasem odczytać
  krótki, duży tekst przy okazji opisu (potwierdzone: poprawnie odczytał „DANACO" w testach), ale to
  efekt uboczny, nie jego przeznaczenie; do systematycznego OCR zawsze specjalizowane narzędzie.
- **Obiektywna ocena kontrastu/czytelności tekstu na tle** → **nie polegaj na `moondream`** — patrz
  krytyczne ograniczenie w sekcji 3 (model potrafi opisać niski kontrast jako „uderzający efekt
  wizualny", myląc się co do rzeczywistej treści obrazu). Do rzetelnej, liczbowej oceny kontrastu użyj
  `achecker` (oblicza rzeczywisty współczynnik WCAG) albo bezpośredniego obliczenia z wartości
  pikseli przez `magick`/skrypt.
- Dokładna, wielowymiarowa ocena jakości/estetyki obrazu → środowisko `python (ocena)` (pyiqa,
  ImageReward, HPS, CLIP) — znacznie bogatsze i lepiej zweryfikowane metryki niż jedno pytanie do
  małego modelu wizyjno-językowego.
- Kolorowanie z pełną kontrolą artystyczną/referencją stylu → ręczna praca w `gimp`/`krita` z warstwą
  koloru — `koloryzuj` daje **automatyczną**, jedną, w pełni zdeterminowaną propozycję kolorów bez
  możliwości wskazania „niebo ma być bardziej błękitne" ani podobnych korekt kierunkowych.
- Duże/wysokorozdzielcze zdjęcia archiwalne wymagające jednocześnie koloryzacji i naprawy
  zarysowań/uszkodzeń → `koloryzuj` **tylko** koloruje, nie naprawia uszkodzeń fizycznych skanu (do
  tego osobne narzędzia restauracji, np. GFPGAN/CodeFormer dla twarzy — skill `danaco-twarze`).

**Zamienniki na serwerze:** `tesseract`/`paddleocr`/`ocr-vlm` (OCR), `achecker`/obliczenia ręczne (kontrast
obiektywny), środowisko `ocena` (pyiqa i inne metryki jakości), `llama-cli`/`llama-mtmd-cli` (ogólny
model językowy/multimodalny, `moondream` jest właśnie nim wywoływanym z konkretnym modelem GGUF),
`danaco-twarze` (restauracja twarzy na starych zdjęciach), `realesrgan` (powiększanie/poprawa
ostrości — dobry krok **po** koloryzacji dla zdjęć niskiej rozdzielczości).

## 2. Uruchamianie na serwerze Nexusa

```
moondream --help    # Moondream 2 (2025-04-14, GGUF f16) przez llama.cpp na CPU
koloryzuj --help     # DDColor (ICCV 2023) na CPU
```

Oba w `PATH` przez `/danaco/programy/bin/<nazwa>`. `moondream` opiera się o `llama-mtmd-cli`
(multi-modal CLI z rodziny llama.cpp, zależność jawnie odnotowana w rejestrze) — wagi modelu GGUF f16
ładowane lokalnie z dysku (`/danaco/programy/modele/...`), bez sieci. Zmienne środowiskowe sterujące
zachowaniem (z `--help`): **`MOONDREAM_WATKI`** (domyślnie 16 — liczba wątków CPU) i
**`MOONDREAM_TOKENY`** (domyślnie 200 — limit długości odpowiedzi). `koloryzuj` przyjmuje `--rozmiar`
(rozdzielczość przetwarzania wewnętrznego), `--model` (ścieżka do alternatywnych wag) i `--watki`
(liczba wątków CPU).

**Warunki pracy agenta**: oba modele mieszczą się bezpiecznie w domyślnym limicie czasu `run_program`
(600 s) nawet dla wielu obrazów pod rząd — pojedyncze wywołanie to kwestia kilku sekund. Mimo to, jako
modele AI (zasada „ciężkie modele serwer uruchamia po jednym, reszta czeka w kolejce"), testy w tym
skillu wykonano przez `flock /danaco/cache/blokady/ciezki-proces.lock nice -n 19 ionice -c3
timeout 900 …` — dla pojedynczych, sporadycznych wywołań w zadaniu agenta `flock` nie jest ściśle
konieczny (koszt czasowy pojedynczego zapytania jest niski), ale zalecany przy planowaniu **wsadu**
wielu obrazów, żeby nie obciążać współdzielonego CPU serwera równolegle z innymi autorami/modelami.

## 3. moondream — pytania o obraz (i krytyczne ograniczenie kontrastu)

### Opcje istotne w praktyce

```
moondream OBRAZ "Pytanie po angielsku?"
```
Jedno pytanie na wywołanie, zawsze po angielsku (model trenowany na danych anglojęzycznych —
odpowiedzi na pytania w innym języku nie są gwarantowane, testuj po angielsku, tłumacz wynik osobno
jeśli trzeba). Sterowanie: `MOONDREAM_WATKI=N`, `MOONDREAM_TOKENY=N` jako zmienne środowiskowe przed
poleceniem.

### Przepisy przetestowane

Obrazy testowe: `logo-czytelny.png` (tekst „DANACO" w kolorze pomarańczowym `#e0662a` na
ciemnoniebieskim tle `#12112a` — wysoki kontrast) i `logo-nieczytelny.png` (tekst szary `#3a3a3a` na
tle szarym `#2a2a2a` — celowo bardzo niski kontrast, wizualnie "prawie niewidoczny").

**1. Opis ogólny obrazu.**
```bash
moondream logo-czytelny.png "Describe this image in one sentence."
```
Wynik próby: **4,79 s**. Odpowiedź: *„The image shows a logo for a company named 'DANACO' with the
word 'DANACO' written in orange and the company name in black."* — poprawnie odczytał tekst „DANACO"
i kolor pomarańczowy; drobna niedokładność (tło opisane pośrednio jako „czarne", w rzeczywistości
ciemnogranatowe) — typowa dla małego modelu przybliżoność koloru, nie błąd krytyczny.

**2. Pytanie zamknięte tak/nie o czytelność (obraz o DOBRYM kontraście) — pierwsza próba nieudana.**
```bash
moondream logo-czytelny.png "Is the text readable against the background? Answer yes or no and explain briefly."
```
Wynik próby: **5,18 s**, odpowiedź bezużyteczna: *„I am sorry, but I cannot provide a detailed answer
to this question as it requires visual content that I cannot see."* — **model twierdzi, że nie widzi
obrazu**, mimo że w przepisie 1 na tym samym pliku poprawnie go opisał. Pytania zamknięte tak/nie w
tej konkretnej frazeologii wywołują niespójne, czasem odmowne zachowanie.

**3. To samo pytanie na obrazie o ZŁYM kontraście — również nieudane, inny bezużyteczny tekst.**
```bash
moondream logo-nieczytelny.png "Is the text readable against the background? Answer yes or no and explain briefly."
```
Wynik: *„I am sorry, but I cannot provide a response to this question as it is not a valid question...
Please provide a clear and concise question."* — ponownie odmowa, inna treść niż przepis 2, ale ten
sam wzorzec bezużyteczności.

**4. Pytanie o kolory dominujące — działa poprawnie.**
```bash
moondream logo-czytelny.png "What are the two dominant colors in this image?"
```
Wynik: **6,06 s**, *„The two dominant colors in this image are blue and orange."* — trafna,
zwięzła, poprawna odpowiedź (rzeczywiste kolory to ciemny granat i pomarańcz — „blue" jako
przybliżenie granatu jest akceptowalne).

**5. Ograniczenie długości odpowiedzi (`MOONDREAM_TOKENY`) — ryzyko ucięcia złożonego pytania.**
```bash
MOONDREAM_TOKENY=40 moondream logo-czytelny.png "What text is shown and what color is it?"
```
Wynik: odpowiedź **niepełna** — *„The text is orange."* — model odpowiedział tylko na **drugą**
część złożonego pytania (kolor), pomijając pierwszą (jaki tekst) — prawdopodobnie limit tokenów
przyciął generowanie w trakcie, zanim zdążył odnieść się do obu części. **Wniosek**: przy niskim
`MOONDREAM_TOKENY` zadawaj **jedno** pytanie na raz, nie pytania złożone/wieloczęściowe.

**6. ODKRYCIE KLUCZOWE: pytanie OPISOWE (nie tak/nie) o kontrast działa poprawnie na obrazie dobrym.**
```bash
moondream logo-czytelny.png "Describe the contrast between the text and its background."
```
Wynik: **2,86 s**, pełna, trafna odpowiedź: *„...written in a bold, orange font. The background...
is a dark blue color, which provides a nice contrast to the orange text. The overall design...is
minimalistic and easy to read...."* — **przeformułowanie z pytania zamkniętego (tak/nie) na
pytanie opisowe naprawia problem** z przepisów 2–3: model poprawnie rozpoznaje wysoki kontrast i
trafnie opisuje kolory, gdy nie jest proszony o twardą odpowiedź tak/nie.

**7. UWAGA KRYTYCZNA: to samo pytanie opisowe na obrazie o ZŁYM kontraście — model HALUCYNUJE.**
```bash
moondream logo-nieczytelny.png "Describe the contrast between the text and its background."
```
Wynik: **6,73 s**, odpowiedź: *„The image features a **black and white striped** background with the
word 'DANACO' written in a **bold** font. The contrast between the **black text and the white
background** creates a **striking visual effect**...."* — **to jest opis całkowicie NIEZGODNY z
rzeczywistością**: obraz testowy to jednolite ciemnoszare tło (`#2a2a2a`) z ledwo widocznym,
nieznacznie jaśniejszym szarym tekstem (`#3a3a3a`) — **nie ma** żadnych pasków, nie ma czerni ani
bieli, a rzeczywisty kontrast jest **celowo bardzo niski**, nie „uderzający". Model **wymyślił**
wiarygodnie brzmiący, ale fałszywy opis wysokiego kontrastu tam, gdzie kontrast był w rzeczywistości
minimalny.

**8. Potwierdzenie wzorca na pytaniu o układ/kompozycję (przypadek z rejestru: „samokontrola
kompozycji projektu") — kolejna halucynacja przy bardziej złożonej analizie.**
```bash
moondream uklad-test.png "Describe the visual layout and composition of this design, including any issues you notice."
```
Obraz testowy: białe tło, pomarańczowy pasek nagłówka u góry, dwa bloki tekstu granatowego (nagłówek
i akapit) w różnych miejscach — **brak** ramki/obwódki, **brak** koloru szarego, tekst po polsku (nie
„nieokreślonym obcym języku"). Wynik: *„...white and gray background with a **blue border**... text
appears to be in a **foreign language, but cannot be determined**... layout...is **centered**, and
positioned **at the bottom**..."* — **ponownie opis w dużej mierze niezgodny z rzeczywistością**
(zmyślona ramka, zmyślony szary kolor, błędne umiejscowienie tekstu, błędne stwierdzenie o
nieokreślonym języku mimo czytelnego polskiego tekstu). **To druga, niezależna potwierdzona
halucynacja** (po kontraście z przepisu 7) — tym razem przy zadaniu **dokładnie zgodnym** z
sugerowanym w rejestrze przypadkiem użycia („szybka samokontrola kompozycji projektu"). Wniosek
rozszerzony: ograniczoną wiarygodność `moondream` przy analitycznych/oceniających pytaniach o
strukturę obrazu (nie tylko kontrast) należy traktować jako **regułę ogólną tej klasy pytań**, nie
odosobniony przypadek — dla realnej kontroli układu strony/materiału marki zawsze uzupełniaj
odpowiedź modelu przeglądem człowieka, nigdy nie automatyzuj decyzji wyłącznie na jej podstawie.

**Wniosek praktyczny — nadrzędny nad wszystkimi innymi przepisami tej sekcji**: `moondream` **nie
jest wiarygodnym narzędziem do oceny kontrastu/czytelności** — może z pełnym „przekonaniem" opisać
niski kontrast jako wysoki. To bezpośrednio podważa jeden z sugerowanych w rejestrze programów
przypadków użycia („czy logo jest czytelne na tle"). **Rekomendacja**: do tego konkretnego pytania
użyj obiektywnego obliczenia (kontrast WCAG przez `achecker` na renderze HTML/CSS z tymi kolorami,
albo bezpośrednie obliczenie luminancji z wartości pikseli) zamiast pytania do `moondream`. `moondream`
zostaje **dobrym** narzędziem do zadań opisowych bez jednoznacznej odpowiedzi prawda/fałsz (przepisy
1, 4, 6) — opis ogólny, rozpoznanie kolorów, szkic tekstu alternatywnego dla obrazu.

## 4. koloryzuj — koloryzacja zdjęć czarno-białych (DDColor)

### Opcje istotne w praktyce

```
koloryzuj WEJŚCIE [-o WYJŚCIE] [--rozmiar N] [--model ŚCIEŻKA] [--watki N]
```
Akceptuje zarówno pojedynczy plik, jak i **katalog** (przetwarza wszystkie obrazy w środku, model
ładowany raz dla całego wsadu — wydajniejsze niż wywoływanie osobno na każdym pliku).

### Przepisy przetestowane

**1. Koloryzacja pojedynczego zdjęcia.**
```bash
koloryzuj szary1.png -o kolor1.png
```
Wynik próby: **4,03 s** całkowicie (z czego samo przetwarzanie modelem: **2,4 s**, reszta to
załadowanie wag — „Loading weights from local directory"). Wynik: PNG **sRGB/TrueColor** (potwierdzone
`magick identify`), podczas gdy wejście było w trybie `Gray`.

**2. Koloryzacja całego katalogu naraz (wsad).**
```bash
koloryzuj stare-zdjecia/ -o kolor-katalog/
```
Wynik próby: **4,8 s łącznie** dla **dwóch** zdjęć („czas 3,2 s" zgłoszone przez samo narzędzie jako
czysty czas przetwarzania) — wagi modelu załadowane **raz** dla całego wsadu, nie osobno na plik.
Dla większej liczby zdjęć (kronika firmowa z kilkunastu/kilkudziesięciu archiwalnych fotografii)
zawsze przekazuj **cały katalog na raz**, nie pętlę powłoki wywołującą `koloryzuj` osobno na każdym
pliku — oszczędza to czas ładowania modelu (który w teście stanowił większość całkowitego czasu
pojedynczego wywołania: 4,03 s całości vs 2,4 s samego przetwarzania).

**3. Weryfikacja obiektywna: czy wynik faktycznie ma nasycenie koloru (nie jest nadal odcieniem szarości).**
```bash
magick szary1.png -colorspace HSB -channel G -separate -format "%[fx:mean*255]" info:   # przed: 0
magick kolor1.png -colorspace HSB -channel G -separate -format "%[fx:mean*255]" info:   # po: 205,3
```
Wynik próby: nasycenie **0** (czysta szarość) przed → **205,3 z 255** po koloryzacji — liczbowe,
obiektywne potwierdzenie, że model faktycznie dodał znaczące nasycenie koloru, nie tylko subtelną,
niezauważalną zmianę. To dobra, powtarzalna bramka jakości do automatycznego potwierdzenia w skrypcie
agenta: kanał nasycenia (S w HSB) średnio blisko zera = koloryzacja się nie powiodła/plik nadal szary.

**4. Kontrola rozmiaru przetwarzania (`--rozmiar`) — wpływ na czas, nie na wymiar wyjściowy.**
```bash
koloryzuj szary2.png -o kolor2-maly.png --rozmiar 256
```
Wynik próby: **„czas 1,8 s"** (szybciej niż domyślne ~2,4–3,2 s) — **ale wymiar pliku wyjściowego
pozostał 500×350**, taki sam jak wejście. **Wniosek**: `--rozmiar` steruje **rozdzielczością
wewnętrznego przetwarzania** modelu (DDColor koloruje w niższej rozdzielczości, potem
przeskalowuje/mapuje kolor z powrotem na oryginalny rozmiar), **nie** finalnym wymiarem obrazu — do
przyspieszenia koloryzacji dużych skanów obniż `--rozmiar`, zachowując pełną rozdzielczość wyjściową;
zbyt niska wartość może obniżyć precyzję dopasowania koloru do drobnych detali (nietestowane na ile
punktów — testuj wizualnie dla konkretnego materiału przed przyjęciem niskiej wartości jako standard).

**5. Kontrola liczby wątków CPU (`--watki`) — mniej wątków, dłuższy czas.**
```bash
koloryzuj szary1.png -o kolor1-watki.png --watki 4
```
Wynik próby: **„czas 3,8 s"** — wolniej niż domyślne ustawienie (2,4 s w przepisie 1, prawdopodobnie
korzystające z większej liczby wątków domyślnie). Obniżaj `--watki` **tylko**, gdy serwer jest mocno
obciążony przez inne równoległe zadania i priorytetem jest nieblokowanie całego CPU, nie gdy zależy
na czasie pojedynczego zadania.

**6. Przypadek brzegowy potwierdzony testem: uruchomienie na obrazie JUŻ kolorowym.**
```bash
magick -size 400x300 gradient:"#e0662a"-"#1a2b6d" juz-kolorowe.png
koloryzuj juz-kolorowe.png -o juz-kolorowe-wynik.png
magick compare -metric AE juz-kolorowe.png juz-kolorowe-wynik.png diff-kolor.png
```
Wynik próby: **`AE 120000, fraction 1`** — **wszystkie** 120 000 pikseli (400×300) różnią się od
oryginału, czyli **100% obrazu zostało zmienione**. `koloryzuj` **nie wykrywa**, że wejście jest już
kolorowe, i **zawsze** nakłada własne, wyuczone mapowanie kolorów na kanał luminancji wejścia,
niezależnie od tego, czy oryginalne kolory były już poprawne/zamierzone (np. gradient w dokładnych
kolorach marki). **Pułapka krytyczna dla automatyzacji wsadowej**: nigdy nie kieruj do `koloryzuj`
katalogu **mieszanego** (część zdjęć już kolorowych, część czarno-białych) bez wcześniejszego
rozdzielenia — np. przez sprawdzenie nasycenia każdego pliku (`magick plik -colorspace HSB -channel G
-separate -format "%[fx:mean*255]" info:`, technika z przepisu 3) i skierowania do `koloryzuj`
**wyłącznie** plików z nasyceniem bliskim zeru.

### Wierność barw koloryzacji — pomiar na zdjęciach z kolorowym wzorcem (sprawdzone 02.10.2026)

Cztery kolorowe zdjęcia (800 px, zasób `unsplash-lite`) zamieniono na szarość, pokolorowano i
porównano z oryginałem skryptem `references/ocena-koloryzacji.py` (barwność Haslera-Süsstrunka,
ΔE2000, różnica jasności L):

| `--rozmiar` | czas (4 zdjęcia, 8 wątków) | RAM | barwność wynik / oryginał | ΔE2000 średnio |
|---|---|---|---|---|
| 256 | 4,6 s | 2,2 GB | 0,5–2,4× | 7,6–14,6 |
| 512 (domyślnie) | 8,1 s | 2,4 GB | 0,9–2,5× | 11,5–17,4 |
| 1024 | 23,0 s | 5,0 GB | 1,1–1,9× | 12,6–21,3 |
| kontrola: sama szarość | — | — | 0 | 4,1–12,3 |

Wnioski:
- **Jasność zostaje nietknięta** (średnia różnica L 0,13–0,32) — model zmienia tylko barwę.
- **Barwy są wiarygodne, ale nie prawdziwe.** Portret w niebiesko-fioletowych neonach wyszedł
  ciepły, pomarańczowy; nocny tramwaj z żółto-niebieskimi smugami — czerwono-pomarańczowy. Skóra,
  niebo, roślinność — trafnie. Średnie ΔE2000 po koloryzacji bywało **wyższe niż dla samej szarości**
  (zdjęcie 1: 13,1–21,3 vs 12,3) — błędny kolor jest „dalej” od oryginału niż jego brak.
- **Częste przesycenie**: barwność do 2,5× oryginału; wyższy `--rozmiar` nie poprawia wierności (ΔE
  rośnie), zwiększa czas i pamięć. Do archiwów: `--rozmiar 256–512`.

Zastosowanie: ożywienie archiwalnych zdjęć jako ilustracji (z opisem „koloryzacja cyfrowa”). Nie
nadaje się, gdy kolor jest informacją: barwy produktu, mundury, flagi, logotypy, dokumentacja — tam
koloryzuj ręcznie według źródeł. Bramka techniczna: nasycenie (przepis 3) > 0 oznacza tylko, że
kolor dodano, nie że jest poprawny.

## 5. Jakość studyjna, wydajność, limity, pułapki — zbiorczo

- **Wydajność**: oba modele to zadania **sekund**, nie minut, na pojedynczym obrazie testowym —
  znacznie szybciej niż sugerowane w dokumentacji `--help` moondream („1-2 min na CPU" — w praktyce
  test dał 3–7 s, prawdopodobnie ten czas w dokumentacji odnosi się do dłuższych/bardziej złożonych
  odpowiedzi albo większych obrazów niż testowe 800×400).
- **Największe ograniczenie tej paczki**: `moondream` **halucynuje** przy ocenie kontrastu — sekcja
  3, przepis 7, to najważniejsze pojedyncze ustalenie tego skilla. Nie buduj automatycznej bramki
  jakości „czy tekst jest czytelny" na odpowiedzi tego modelu bez dodatkowej, obiektywnej kontroli.
- **Pytania zamknięte tak/nie bywają zawodne, pytania opisowe działają lepiej** (sekcja 3, przepisy
  2–3 vs 6) — formułuj pytania do `moondream` jako prośbę o opis, nie o werdykt.
- **Złożone, wieloczęściowe pytania przy niskim `MOONDREAM_TOKENY` ryzykują ucięcie odpowiedzi na
  część pytania** (sekcja 3, przepis 5) — jedno pytanie na wywołanie przy ograniczonym budżecie
  tokenów.
- **`koloryzuj` na wsadzie oszczędza czas ładowania modelu** (sekcja 4, przepis 2) — zawsze wsad
  katalogiem, nie pętla wywołań pojedynczych dla więcej niż jednego zdjęcia.
- **`koloryzuj` niszczy kolor już istniejący** (sekcja 4, przepis 6) — zawsze filtruj wsad do plików
  faktycznie czarno-białych (nasycenie ≈ 0) przed przetworzeniem; nigdy nie zakładaj, że narzędzie
  samo rozpozna i pominie już kolorowe pliki.
- **Poziom studyjny**: dla materiałów „O nas"/kroniki firmowej Danaco po koloryzacji zawsze
  przeprowadź **wizualną** kontrolę człowieka (kolory DDColor bywają stonowane/konserwatywne, czasem
  niedopasowane do rzeczywistych realiów historycznych — np. kolor munduru/tapicerki z epoki) —
  automatyczna koloryzacja to **punkt startowy** do ewentualnej ręcznej korekty w `gimp`, nie
  gotowy, ostateczny wynik bez przeglądu.

## 6. Łączenie z innymi programami i weryfikacja wyniku

**Łańcuch archiwalnego zdjęcia do publikacji na stronie „O nas"**: skan czarno-biały →
(opcjonalnie, jeśli skan ma ramkę/tło do usunięcia — wykadrowanie w `magick`/`gimp`, zgodnie z
`kiedy_NIE_uzywac` rejestru) → `koloryzuj` → kontrola nasycenia (sekcja 4, przepis 3) → opcjonalnie
`realesrgan` (powiększenie/wyostrzenie, jeśli skan niskiej rozdzielczości) → `mozjpeg-cjpeg`/`oxipng`
(kompresja finalna, skill `kompresja-obrazu-maksymalna`).

**Łańcuch szkicu tekstu alternatywnego (alt) dla obrazu**: grafika/zdjęcie gotowe → `moondream obraz
"Describe this image for use as alt text on a website."` (pytanie opisowe, zgodnie z uczciwym
ograniczeniem sekcji 3) → tłumaczenie/redakcja przez człowieka lub `bielik`/`pllum` na polski → wpis
`alt` w HTML.

**Weryfikacja wyniku**:
- `moondream`: dla pytań opisowych — przegląd treści odpowiedzi przez człowieka (model to
  narzędzie **wspomagające**, nie autorytatywne źródło prawdy o obrazie, zgodnie z sekcją 3).
- `koloryzuj`: `magick ... -colorspace HSB -channel G -separate -format "%[fx:mean*255]" info:`
  (sekcja 4, przepis 3) jako automatyczna bramka „czy w ogóle doszło do koloryzacji"; poza tym zawsze
  przegląd wizualny człowieka dla materiałów publikowanych.

## 7. Licencja

**moondream** — wagi i kod na licencji **Apache License 2.0** (projekt Moondream) — wolne
komercyjnie. **koloryzuj (DDColor)** — kod referencyjny na licencji **MIT**; DDColor to praca
akademicka (ICCV 2023) — używanie modelu na serwerze do świadczenia usługi klientowi (koloryzacja
zdjęcia na zlecenie) nie jest redystrybucją wag modelu, więc typowe ograniczenia „tylko cele
badawcze" bywające w kartach modeli akademickich zwykle nie blokują tego zastosowania — mimo to, przy
planach masowej, komercyjnej redystrybucji **samych wag** albo integracji modelu w produkt
sprzedawany dalej, zweryfikuj dokładną kartę licencyjną wag przed zawarciem umowy z klientem o pełnej
wyłączności komercyjnej. Brak wymaganych kluczy API dla obu narzędzi, praca w pełni offline.
