---
name: vectorizer-ai
description: "Klient płatnego API Vectorizer.AI do dokładnej wektoryzacji rastra (PNG, JPG) do SVG, PDF, EPS, DXF lub PNG, uruchamiany poleceniem vectorizer-ai; tryb test jest darmowy co do kredytów, ale dodaje znak wodny, tryb production zużywa kredyty konta. Wymaga kluczy VECTORIZER_AI_ID i VECTORIZER_AI_SECRET. Sięgaj po ten skill, gdy logo klienta istnieje tylko jako zdjęcie lub skan niskiej jakości i lokalne autotrace, potrace oraz vtracer dają widocznie gorszy wynik, a klient zaakceptował koszt i wysłanie pliku do zewnętrznego dostawcy. Proste kształty to vtracer lub potrace, szkice i podpisy jako linie środkowe to autotrace."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program vectorizer-ai: skrypt kliencki serwera; usługa Vectorizer.AI na warunkach komercyjnych dostawcy"
compatibility: "danaco-nexus: uruchamianie po nazwie vectorizer-ai; pozostałe serwery: serwer MCP danaco-ai, narzędzie uruchom; wymaga sieci przez pośrednika i kluczy konta"
metadata:
  danaco-id: danaco-id-0052
  program: vectorizer-ai
  dziedzina: ai
  plik: SKILL.md
  wersja-programu: "klient API"
---

# vectorizer-ai — wektoryzacja rastra przez API Vectorizer.AI

## 1. Do czego służy i kiedy go użyć

`vectorizer-ai` to klient wyspecjalizowanego API Vectorizer.AI. Robi wyłącznie jedną rzecz: zamienia raster
(PNG, JPG, a także obraz pod adresem `http` lub `https`) na wektor w formacie SVG, PDF, EPS, DXF albo PNG. Jest
bardzo dokładny na czystych grafikach o płaskich kolorach. Ma darmowy tryb testowy ze znakiem wodnym, który
pozwala ocenić jakość przed zapłaceniem za wynik produkcyjny.

Użyj `vectorizer-ai`, gdy zachodzą wszystkie trzy warunki:

1. logo klienta jest dostępne tylko jako raster, zwykle zdjęcie lub skan niskiej jakości;
2. lokalne narzędzia (`autotrace`, `potrace`, `vtracer`) dają widocznie gorszy wynik: postrzępione krawędzie,
   złe proporcje, zbyt wiele ścieżek;
3. klient zaakceptował koszt kredytów i to, że plik zostanie wysłany do zewnętrznego dostawcy.

Wektor ma wtedy trafić do druku lub do materiałów identyfikacji wizualnej, gdzie jakość konturu jest ważniejsza
niż koszt wywołania.

## 2. Kiedy innego programu

| Sytuacja | Program |
|---|---|
| proste kształty, logo z ostrymi narożami | `potrace` |
| ilustracja wielobarwna | `vtracer` (moduł Pythona w `python-druk`) |
| szkic odręczny, podpis, rysunek kreskowy jako linie środkowe | `autotrace -centerline` |
| prosty raster, pierwsza próba bez kosztu | `autotrace` |
| brak kluczy `VECTORIZER_AI_ID` i `VECTORIZER_AI_SECRET` | narzędzia lokalne, do czasu skonfigurowania konta |
| nowa grafika z opisu tekstowego | to nie wektoryzacja: raster z `comfyui` albo `sd-cpp`, narysuj w `inkscape` |
| uproszczenie istniejącego SVG | `svgo` albo `picosvg` |
| poprawki kształtu po wektoryzacji | `inkscape` |

Zasada nadrzędna: `vectorizer-ai` jest ostatnim, a nie pierwszym krokiem. Najpierw zawsze lokalny kandydat z
`autotrace`, dopiero potem decyzja o płatnym API. Łańcuch pracy opisuje sekcja 6.

## 3. Instalacja i ścieżki

| Element | Wartość |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/vectorizer-ai` |
| rodzaj | skrypt kliencki w Pythonie, bez własnej wersji programu |
| serwer | wyłącznie danaco-nexus; na pozostałych serwerach przez serwer MCP `danaco-ai` |
| klucze | zmienne `VECTORIZER_AI_ID` i `VECTORIZER_AI_SECRET` albo plik `/etc/danaco/klucze/vectorizer-ai` |
| sieć | tylko przez pośrednika na portach 80 i 443 |
| test działania | `vectorizer-ai --help >/dev/null 2>&1` |

Zapis wyników kierujesz do katalogu roboczego lub projektu; `/danaco-nexus/danaco-programs` jest tylko do odczytu.

Obsługa kluczy i sieci, komunikaty błędów i kody wyjścia są opisane w `references/klucze-siec-i-bledy.md`.
Najważniejsze fakty:

- program sprawdza najpierw zmienne środowiskowe, potem plik z kluczami;
- agent nigdy nie czyta i nie wypisuje zawartości pliku z kluczami;
- na serwerze klucze mogą nie być skonfigurowane, a wtedy wywołanie kończy się kodem 1 i czytelnym komunikatem;
- nawet tryb `test` wymaga kluczy, bo program sprawdza je przed rozróżnieniem trybu.

## 4. Składnia i opcje

Składnia: `vectorizer-ai [opcje] OBRAZ`. Argument `OBRAZ` to plik lokalny albo adres `http` lub `https`.

### 4.1. Wyjście: -o i -f

| Opcja | Znaczenie |
|---|---|
| `-o PLIK`, `--wyjscie PLIK` | plik wyniku; domyślnie `<obraz>.<format>` |
| `-f FORMAT` | format wyjścia: `svg`, `pdf`, `eps`, `dxf`, `png` |

Wybór formatu według zastosowania:

| Zastosowanie | Format |
|---|---|
| strony WWW, aplikacje, dalsza obróbka w `inkscape` | `svg` |
| druk i DTP | `eps` albo `pdf` |
| wycinarki, plotery, CAD | `dxf` |
| podgląd wyniku jako raster | `png` |

### 4.2. Tryb rozliczenia: -t

Opcja `-t` wybiera tryb rozliczenia zapytania. Dozwolone wartości: `test`, `test_preview`, `preview`,
`production`.

| Tryb | Koszt | Wynik | Kiedy |
|---|---|---|---|
| `test` | darmowy co do kredytów | ze znakiem wodnym | ocena jakości przed zakupem |
| `test_preview` | pośredni tryb podglądu | podgląd | opcjonalnie, gdy dostawca go oferuje |
| `preview` | pośredni tryb podglądu | podgląd | opcjonalnie |
| `production` | płatny, zużywa kredyty konta | pełny wynik bez znaku wodnego | po akceptacji jakości na teście |

Dla trybów pośrednich (`test_preview`, `preview`) rejestr programu podaje tylko ich nazwy; ich dokładne skutki
rozliczeniowe sprawdź w regulaminie dostawcy, zanim ich użyjesz w zleceniu.

### 4.3. Kolory: --kolory

`--kolory N` ogranicza paletę wynikową do N kolorów. Używaj, gdy marka ma znaną i ograniczoną liczbę kolorów:
zapobiega to powstawaniu fałszywych kolorów z krawędzi rastra i upraszcza wynik.

### 4.4. Surowe parametry API: --opcja

`--opcja KLUCZ=WARTOSC` przekazuje dowolny surowy parametr API Vectorizer.AI, niewyposażony we własną flagę.
Przykład z rejestru: `output.svg.version=svg_1_1`. Opcję można podać wielokrotnie. Nazwy parametrów bierz z
dokumentacji dostawcy; nie zgaduj ich.

### 4.5. Pomoc

`vectorizer-ai --help` wypisuje wszystkie opcje i kończy działanie przed sprawdzeniem kluczy. To bezpieczny
sposób sprawdzenia dostępnych opcji nawet bez konta i bez sieci.

### 4.6. Formaty wyjścia w praktyce

**SVG**

- Format domyślny dla stron WWW, aplikacji i dalszej obróbki wektora.
- Otwiera się w `inkscape`; poprawki konturu i kolorów robisz tam, a nie przez ponowną wektoryzację.
- Końcowy plik przepuść przez `svgo`, żeby usunąć zbędne atrybuty.
- Parametr surowy `output.svg.version=svg_1_1` (opcja `--opcja`) wymusza wersję SVG 1.1, gdy odbiorca nie czyta
  nowszych.

**PDF**

- Wektor przenośny do wymiany z drukarnią i do podglądu bez dodatkowego oprogramowania.
- Dobry wybór, gdy odbiorca nie zna formatów EPS ani SVG.

**EPS**

- Klasyczny format przekazywany do DTP i do drukarni; zachowuje wektor bez rasteryzacji.
- Weryfikuj poleceniem `file wynik.eps`, które powinno rozpoznać plik jako `type EPS`.

**DXF**

- Format CAD i ploterów: wzór dla wycinarki, grawerki albo plotera tnącego.
- Przed wysłaniem do maszyny sprawdź skalę w programie CAD, bo wektoryzacja nie zna wymiarów fizycznych.

**PNG**

- Wynik rastrowy z podglądem; służy do oceny, a nie jest wektorem.
- Do kontroli jakości konturu lepiej użyć lokalnego podglądu `resvg` z pliku SVG, który i tak powstaje.

### 4.7. Przykładowe polecenia dla typowych zleceń

Poniższe wywołania są ilustracją i nie są uruchamiane przez test. Każde z trybem `production` zużywa kredyty.

```bash
# ocena jakości logo przed zakupem
vectorizer-ai logo.png -t test -o logo-test.svg

# logo do druku, cztery kolory marki
vectorizer-ai logo.png -t production -f eps --kolory 4 -o logo.eps

# logo do strony, SVG 1.1
vectorizer-ai logo.png -t production --opcja output.svg.version=svg_1_1 -o logo.svg

# wzór dla plotera
vectorizer-ai wzor.png -t production -f dxf -o wzor.dxf

# pomoc bez konta i sieci
vectorizer-ai --help
```

## 5. Przygotowanie wejścia

Jakość wyniku zależy od jakości rastra. Przed wysłaniem do API:

1. Skonwertuj JPEG do PNG: `magick we.jpg we.png`. Artefakty kompresji stratnej zostają w obrazie, więc poproś
   klienta o oryginał, jeśli taki istnieje.
2. Wybierz najczystsze dostępne źródło, a nie najmniejszy plik.
3. Dla grafiki wektorowej rastrowanej przed wysyłką użyj wysokiej gęstości (`magick -density`).
4. Przytnij zbędne tło i marginesy, jeśli klient chce sam symbol.
5. Ustal liczbę kolorów marki i przekaż ją opcją `--kolory`.
6. Zrób lokalny wynik porównawczy `autotrace` i obejrzyj go. Daje to punkt odniesienia dla oceny wyniku API.

Najlepsze wyniki API daje na czystych grafikach o płaskich kolorach. Zdjęcia fotograficzne z gradientami nie są
typowym zastosowaniem i dają wektor o dużej liczbie kształtów.

## 6. Procedura pracy z kontrolą kosztów

1. Ustal u klienta cel: druk, strona, ploter. Od tego zależy format.
2. Wykonaj lokalnego kandydata: `autotrace -despeckle-level 4 -color-count 6 -output-format svg -output-file kandydat.svg logo.png`.
3. Obejrzyj podgląd kandydata. Jeśli jest czysty, skończ; API nie jest potrzebne.
4. Spróbuj `potrace` i `vtracer`. Jeśli któryś daje czysty wynik, skończ.
5. Uzyskaj zgodę klienta na koszt i na przekazanie pliku dostawcy.
6. Sprawdź konfigurację kluczy, wykonując wywołanie testowe: `vectorizer-ai logo.png -t test -o logo-test.svg`.
7. Oceń wynik testowy (znak wodny nie przeszkadza w ocenie konturu). Jeśli jest gorszy od oczekiwań, zmień
   przygotowanie wejścia (sekcja 5) i powtórz krok 6.
8. Po akceptacji uruchom `vectorizer-ai logo.png -t production -o logo.svg`.
9. Zweryfikuj wynik (sekcja 11) i zapisz polecenie razem z wynikiem.

Wywołania w krokach 6 i 8 wysyłają plik do zewnętrznego dostawcy i dlatego są przepisami bez uruchomienia.

### 6.1. Lista kontrolna przed wywołaniem płatnego API

1. Raster jest w PNG, a źródło jest możliwie czyste (płaskie kolory, bez kompresji stratnej).
2. Lokalny kandydat z `autotrace` został wykonany i obejrzany; wiadomo, dlaczego nie wystarcza.
3. Klient zaakceptował koszt i przekazanie pliku zewnętrznemu dostawcy.
4. Klucze konta są skonfigurowane (sprawdzian opisuje `references/klucze-siec-i-bledy.md`).
5. Pośrednik jest ustawiony, jeśli sesja tego wymaga.
6. Pierwsze wywołanie to `-t test`; `-t production` dopiero po akceptacji jakości.
7. Format wyjścia (`svg`, `pdf`, `eps`, `dxf`, `png`) pasuje do dalszego użycia.

### 6.2. Podział odpowiedzialności

| Element | Odpowiada |
|---|---|
| polecenie `vectorizer-ai`, parsowanie opcji, komunikaty | serwer danaco-nexus |
| przechowanie kluczy w `/etc/danaco/klucze/vectorizer-ai` | właściciel serwera |
| czas odpowiedzi, dostępność, kolejki | dostawca Vectorizer.AI |
| cennik, kredyty, regulamin, prawa do wyniku | dostawca Vectorizer.AI |
| jakość wektoryzacji | dostawca Vectorizer.AI |

Czas odpowiedzi, dostępność i cennik mogą się zmieniać niezależnie od konfiguracji lokalnej. Przy zadaniu z
twardym terminem poinformuj o tym zleceniodawcę i zachowaj lokalny wynik jako wariant zapasowy.

### 6.3. Scenariusze zleceń

| Zlecenie | Decyzja |
|---|---|
| logo klienta tylko jako PNG lub JPG, dobra jakość | lokalnie: `autotrace` albo `potrace`; API niepotrzebne |
| logo ze skanu lub zdjęcia, lokalny wynik postrzępiony | API: najpierw `-t test`, potem `-t production` |
| logo z ostrymi narożami, prosty kształt | `potrace` |
| ilustracja wielobarwna | `vtracer`; API tylko po ocenie, że lokalny wynik nie wystarcza |
| podpis lub szkic jako linie | `autotrace -centerline` |
| wzór dla plotera z rastra | `autotrace -output-format dxf` lub API z `-f dxf` |
| klient bez kont i bez zgody na koszt | wyłącznie narzędzia lokalne, opis wariantu w raporcie |

### 6.4. Łańcuch nowej grafiki marki

Gdy klient nie ma rastra, a ma tylko brief, `vectorizer-ai` nie jest pierwszym krokiem, bo nie generuje grafiki:

1. raster z `comfyui` albo `sd-cpp` w stylu płaskim, z małą liczbą kolorów;
2. `autotrace` albo `vtracer`;
3. poprawki w `inkscape`;
4. `svgo`;
5. `pastel` albo `python-kolor` (skill `narzedzia-koloru-i-tekstur`) do kontroli zgodności kolorów z paletą marki.

Klient API `recraft` został usunięty z serwera 2 października 2026, więc nie jest alternatywą.

### 6.5. Łańcuch bezkosztowy krok po kroku

Każde zlecenie wektoryzacji logo zaczyna się od narzędzi lokalnych, bo nie kosztują i nie wysyłają pliku klienta
poza serwer:

1. Obraz źródłowy. Jeśli to JPEG, skonwertuj go do PNG poleceniem `magick we.jpg we.png`; ewentualnie
   znormalizuj kontrast przed wektoryzacją.
2. `autotrace` z doborem `-color-count`, `-despeckle-level` i `-corner-threshold`.
3. Podgląd PNG w dużej rozdzielczości (`resvg kandydat.svg podglad.png -w 1200`) i kontrola wzrokowa.
4. `svgo` do końcowej optymalizacji pliku SVG.

Jeżeli kontur jest czysty, a proporcje poprawne, praca jest skończona i nic nie kosztowała. Jeżeli kandydat jest
postrzępiony, spróbuj `potrace` (ostre narożniki) albo `vtracer` (wiele kolorów; moduł Pythona w `python-druk`:
`python-druk -c "import vtracer; vtracer.convert_image_to_svg_py('we.png','wy.svg')"`). Dopiero gdy wszystkie
trzy lokalne narzędzia zawodzą, a źródło to zdjęcie lub skan niskiej jakości, przejdź do `vectorizer-ai`.

### 6.6. Diagnoza po nieudanym wywołaniu

1. Odczytaj kod wyjścia. Kod 1 i komunikat o braku danych oznacza brak kluczy.
2. Przy innym kodzie sprawdź, czy sesja ma ustawionego pośrednika (`HTTPS_PROXY`, `HTTP_PROXY`).
3. Sprawdź, czy argument `OBRAZ` wskazuje istniejący plik albo osiągalny adres.
4. Uruchom `vectorizer-ai --help`, żeby potwierdzić nazwy opcji; nie poprawiaj ich z pamięci.
5. Jeśli problem leży po stronie dostawcy (czas odpowiedzi, dostępność), zachowaj lokalny wynik jako wariant
   zapasowy i zgłoś to w raporcie.

## 7. Przepisy

Przepisy uruchamiane nie wywołują API ani nie wymagają kluczy. Zaczynają od wygenerowania wejść skryptem
`$SKILL_DIR/scripts/generuj-rysunki.py`, który tworzy `szkic.png` (trzy czarne linie) i `logo.png` (niebieskie
koło i pomarańczowy prostokąt) bez antyaliasingu.

**Przepis 1. Opcje klienta bez konta i bez sieci**

```bash przepis
vectorizer-ai --help | grep -q -- "--kolory" && echo opcje-ok
# oczekiwane: opcje-ok
```

Pomoc kończy działanie przed sprawdzeniem kluczy, więc przepis nie łączy się z API.

**Przepis 2. Tryby rozliczenia na liście opcji**

```bash przepis
vectorizer-ai --help | grep -q "production" && echo tryby-ok
# oczekiwane: tryby-ok
```

**Przepis 3. Lokalny kandydat przed decyzją o płatnym API**

```bash przepis
python3 -I $SKILL_DIR/scripts/generuj-rysunki.py
autotrace -despeckle-level 4 -color-count 6 -output-format svg -output-file kandydat.svg logo.png
test -s kandydat.svg && echo kandydat-gotowy
# oczekiwane: kandydat-gotowy
```

To krok 2 procedury z sekcji 6: punkt odniesienia jakości, który nic nie kosztuje.

**Przepis 4. Złożoność kandydata: liczba ścieżek**

```bash przepis
python3 -I $SKILL_DIR/scripts/generuj-rysunki.py
autotrace -despeckle-level 4 -color-count 6 -output-format svg -output-file kandydat.svg logo.png
[ "$(grep -o '<path' kandydat.svg | wc -l)" -gt 0 ] && echo sciezki-ok
# oczekiwane: sciezki-ok
```

Zbyt wiele ścieżek na prostym logo oznacza szumne źródło; nie rozwiązuje się tego wysłaniem pliku do API, tylko
lepszym przygotowaniem wejścia.

**Przepis 5. Przygotowanie wejścia: JPEG do PNG**

```bash przepis
python3 -I $SKILL_DIR/scripts/generuj-rysunki.py
magick logo.png logo.jpg
magick logo.jpg logo-z-jpeg.png
magick identify logo-z-jpeg.png
# oczekiwane: PNG
```

**Przepis 6. Dwa kandydaty o różnej liczbie kolorów**

```bash przepis
python3 -I $SKILL_DIR/scripts/generuj-rysunki.py
autotrace -color-count 4 -output-format svg -output-file kolory-4.svg logo.png
autotrace -color-count 8 -output-format svg -output-file kolory-8.svg logo.png
test -s kolory-4.svg && test -s kolory-8.svg && echo oba-kandydaty
# oczekiwane: oba-kandydaty
```

Odpowiednik opcji `--kolory` po stronie API: porównanie dwóch palet na lokalnych kandydatach pozwala wybrać
wartość przed wysłaniem płatnego zapytania.

**Przepis 7. Lokalny odpowiednik wyniku do druku: EPS**

```bash przepis
python3 -I $SKILL_DIR/scripts/generuj-rysunki.py
autotrace -color-count 4 -output-format eps -output-file kandydat.eps logo.png
file kandydat.eps
# oczekiwane: EPS
```

Lokalny EPS pozwala sprawdzić, czy dalszy proces w DTP przyjmie wektor, zanim zapłacisz za wynik z API.

**Przepis 8. Lokalny odpowiednik wyniku dla plotera: DXF**

```bash przepis
python3 -I $SKILL_DIR/scripts/generuj-rysunki.py
autotrace -output-format dxf -output-file kandydat.dxf logo.png
test -s kandydat.dxf && echo dxf-gotowy
# oczekiwane: dxf-gotowy
```

**Przepis 9. Wywołanie testowe z kluczami (znak wodny)**

```bash przepis-bez-uruchomienia
# powód: wymaga kluczy konta Vectorizer.AI i sieci przez pośrednika; wysyła plik do zewnętrznego dostawcy
vectorizer-ai logo.png -t test -o logo-test.svg
```

**Przepis 10. Wywołanie produkcyjne (płatne)**

```bash przepis-bez-uruchomienia
# powód: wymaga kluczy konta, sieci i zużywa płatne kredyty; wysyła plik do zewnętrznego dostawcy
vectorizer-ai logo.png -t production -o logo.svg
```

**Przepis 11. Format, paleta i surowy parametr API**

```bash przepis-bez-uruchomienia
# powód: wymaga kluczy konta, sieci i zużywa płatne kredyty
vectorizer-ai logo.png -t production -f eps --kolory 4 --opcja output.svg.version=svg_1_1 -o logo.eps
```

**Przepis 12. Obraz pod adresem http lub https**

```bash przepis-bez-uruchomienia
# powód: wymaga sieci, kluczy konta i publicznie dostępnego adresu obrazu
vectorizer-ai https://przyklad.example/logo.png -t test -o logo-z-adresu.svg
```

## 8. Najczęstsze pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| kod wyjścia 1 i komunikat o braku danych Vectorizer.AI | brak kluczy | skonfiguruj klucze (`references/klucze-siec-i-bledy.md`); do tego czasu narzędzia lokalne |
| ten sam błąd także w trybie `test` | program sprawdza klucze przed trybem | darmowy tryb nie omija wymogu konta |
| połączenie nie nawiązuje się | brak pośrednika w sesji | ustaw `HTTPS_PROXY` i `HTTP_PROXY` |
| w wyniku widać znak wodny | tryb `test` | do materiałów klienta użyj `production` po akceptacji |
| wynik zbyt złożony, wiele kształtów | szumne źródło, JPEG z kompresją | czystsze źródło, `--kolory N` |
| wynik API niewiele lepszy od `autotrace` | prosty kształt | zostań przy narzędziu lokalnym; koszt nieuzasadniony |
| nieznany parametr w `--opcja` | nazwa zgadnięta | bierz nazwy z dokumentacji dostawcy |
| czas dłuższy niż zwykle | zależy od zewnętrznego API | nie dotyczy serwera Nexusa; zaplanuj zapas |

## 9. Wydajność, koszty i limity

- Czas wywołania zależy od odpowiedzi zewnętrznego API, a nie od serwera Nexusa. Nie ma tu stałej wartości
  do podania.
- Limity środowiska `run_program`: 600 s domyślnie, 40 plików i 1,5 GB wyników.
- Koszt: tryb `production` zużywa kredyty konta. Zanim go uruchomisz, wykonaj tryb `test` i oceń jakość.
- Każde wywołanie `production` na tym samym pliku zużywa kredyty od nowa, więc nie powtarzaj go bez zmiany
  wejścia lub parametrów.
- Dostępność, cennik i regulamin usługi mogą się zmieniać niezależnie od konfiguracji lokalnej.
- Żaden program rodziny nie upraszcza istniejącego pliku wektorowego ani nie generuje nowej grafiki z opisu.

## 10. Co zakomunikować klientowi

Przed pierwszym wywołaniem płatnego API poinformuj zleceniodawcę o czterech sprawach:

1. plik zostanie wysłany do zewnętrznego dostawcy (Vectorizer.AI) i podlega jego regulaminowi;
2. tryb `test` jest darmowy co do kredytów, ale wymaga konta z kluczami;
3. wynik testowy ma znak wodny i służy tylko do oceny jakości;
4. wersja produkcyjna zużywa kredyty konta, więc potrzebna jest zgoda na koszt.

Bez tej zgody wykonaj pracę narzędziami lokalnymi i opisz w raporcie, że wariant z API jest dostępny.

## 11. Weryfikacja wyniku

1. Kod wyjścia procesu: 0 to sukces, 1 to błąd lub brak klucza. Nie otwieraj pliku wyniku, dopóki kod nie jest
   zerem.
2. Rozmiar i obecność pliku: `test -s wynik.svg`.
3. Podgląd: `resvg wynik.svg podglad.png -w 1200` i oględziny konturu, proporcji i kolorów.
4. Liczba ścieżek: `grep -o "<path" wynik.svg | wc -l`; porównaj z lokalnym kandydatem.
5. Kolory: porównaj z paletą marki (`pastel` albo `python-kolor`, skill `narzedzia-koloru-i-tekstur`).
6. Znak wodny: w wyniku produkcyjnym go nie powinno być.
7. Optymalizacja: `svgo` na końcowym pliku SVG.

Tabela kontroli bez interfejsu graficznego:

| Kontrola | Polecenie | Co mówi |
|---|---|---|
| kod wyjścia | `echo $?` po wywołaniu | 0 to sukces, 1 to błąd lub brak klucza; pierwsza bramka przed obróbką |
| liczba ścieżek | `grep -o "<path" plik.svg \| wc -l` | zbyt wiele na prostym logo oznacza zbyt szumne źródło |
| podgląd | `resvg` albo `tvg-svg2png` do PNG, potem oględziny | jedyny pewny sposób oceny, czy kontur odwzorował kształt |
| rozmiar | `ls -la` względem oryginału | sygnał orientacyjny, nie miara jakości |
| znak wodny | oględziny podglądu | wynik w trybie `test` ma znak wodny i nie jest materiałem dla klienta |

Granice rodziny programów do wektoryzacji: żaden z nich nie upraszcza istniejącego pliku wektorowego (to
zadanie `svgo` i `picosvg`), a szkice i podpisy jako pojedyncze ścieżki to zadanie `autotrace -centerline`.

## 12. Licencja programu

Skrypt kliencki `vectorizer-ai` nie ma odrębnej licencji ograniczającej użycie. Usługa Vectorizer.AI działa na
własnych, komercyjnych warunkach dostawcy: cennik, prawa do przetworzonej grafiki i limity użycia reguluje
regulamin dostawcy, a nie licencja otwartego oprogramowania. Przed komercyjnym wykorzystaniem wyniku dla klienta
sprawdź aktualny regulamin usługi. Prawa do logo pozostają przy kliencie.

## 13. Pliki paczki

- `references/klucze-siec-i-bledy.md` — sięgnij, gdy wywołanie kończy się kodem 1, brakuje kluczy, sieć nie działa albo trzeba ustalić, czego klient musi dostarczyć przed płatnym zapytaniem.
- `scripts/generuj-rysunki.py` — generuje `szkic.png` i `logo.png` dla przepisów; użyj go, gdy potrzebujesz wejścia bez zewnętrznych plików.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `vectorizer-ai` · danaco-id-0052 · plik `SKILL.md`
