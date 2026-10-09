---
name: narzedzia-dokumentow-dodatkowe
description: "Dwa wąskie, uzupełniające narzędzia pracy z dokumentami na serwerze Danaco Nexus: `diff-pdf` (wizualne porównanie dwóch plików PDF strona po stronie, wynik jako PDF z zaznaczonymi różnicami — kontrola składu po poprawkach, „co się zmieniło między wersjami”) i `pandoc-crossref` (filtr do pandoc dodający automatyczną numerację rysunków, tabel i równań oraz odsyłaczy do nich w dokumentach Markdown/DOCX/PDF/HTML — „ponumeruj rysunki i tabele w raporcie”, „dodaj odsyłacz «zob. rys. 3»”). Trzecie narzędzie paczki, `trocr` (odczyt wiersza pisma), wycofano 02.10.2026 — pismo odręczne czyta `ocr-vlm`, druk `tesseract`/`paddleocr`. Sięgaj po ten skill przy kontroli wersji PDF przed wysyłką do klienta i przy przygotowaniu raportu z numerowanymi rysunkami, tabelami, wzorami i odsyłaczami."
license: >
  diff-pdf — GPL-2.0. pandoc-crossref — GPL-2.0.
---

# narzedzia-dokumentow-dodatkowe — diff-pdf, pandoc-crossref

Paczka dwóch niezależnych, wąskich narzędzi tekstowych/dokumentowych na serwerze Nexusa. Nie mają
wspólnego API ani wspólnego formatu — łączy je wyłącznie to, że każde uzupełnia lukę, której nie
pokrywają większe, już opisane osobno programy (`pandoc`, `pdfcpu`, `tesseract`, `docling`, `kraken`).

## 1. Do czego służą i kiedy sięgać

### 1.1 `diff-pdf` — wizualne porównanie dwóch PDF

Renderuje obie strony do rastra i porównuje piksel po pikselu, stronę po stronie. Wynik: kod wyjścia
(0 = brak różnic, 1 = są różnice, 2 = błąd) i opcjonalnie plik PDF z różnicami zaznaczonymi kolorem.
To narzędzie **wizualne** — porównuje to, co widać na wydrukowanej/wyeksportowanej stronie, nie kod
źródłowy ani strukturę PDF.

**Kiedy używać**: „czy poprawki grafika rzeczywiście trafiły do finalnego PDF-a", „czy nowa wersja
oferty różni się czymś od poprzedniej poza datą", kontrola składu przed wysyłką do drukarni po
wprowadzeniu poprawek klienta, regresja wizualna przy automatycznym generowaniu dokumentów (np.
`weasyprint`/`typst`/`pandoc` w potoku CI).

**Kiedy NIE używać i czym zastąpić**:
- Porównanie **tekstu/treści** dwóch wersji dokumentu (nie interesuje Cię wygląd, tylko co się
  zmieniło w słowach) → `pdftotext -layout a.pdf a.txt` i `pdftotext -layout b.pdf b.txt`, potem
  zwykłe `diff a.txt b.txt` albo `delta`/`difft` dla czytelniejszego wyniku — dużo szybsze i nie
  wymaga renderowania stron.
- Porównanie **struktury** PDF (liczba stron, boxy, metadane, czy zaszyfrowany) → `pdfcpu info` na
  obu plikach i porównanie wyników (ma już własny skill).
- Porównanie dwóch **obrazów** (nie PDF) → `magick compare -metric SSIM a.png b.png diff.png` (skill
  `magick`) — ten sam pomysł co `diff-pdf`, ale bez etapu rasteryzacji PDF.
- Bardzo długie dokumenty (setki stron) różniące się w jednym miejscu → najpierw zawęź zakres
  (`pdfcpu split` albo selekcja stron), bo `diff-pdf` renderuje **każdą** stronę obu plików do rastra
  przy porównaniu — koszt rośnie liniowo z liczbą stron.

### 1.2 `pandoc-crossref` — numeracja i odsyłacze w pandoc

To **filtr** (`-F pandoc-crossref`) do `pandoc` (ma już własny skill w tym repozytorium), nie osobny
program konwertujący dokumenty. Dokłada do standardowego pandoc mechanizm, którego pandoc sam z
siebie nie ma: automatyczną, spójną numerację rysunków (`![podpis](obraz.png){#fig:etykieta}`), tabel
(`: podpis {#tbl:etykieta}`), równań (`{#eq:etykieta}`) oraz wewnątrztekstowe odsyłacze do nich
(`@fig:etykieta` → „Rysunek 3” albo „rys. 3”, zależnie od konfiguracji), z pełną kontrolą języka
podpisów (polskie „Rysunek”/„Tabela”/„wzór” zamiast domyślnego angielskiego „Figure”/„Table”).
Działa na dowolny format wyjściowy pandoc (DOCX, PDF, HTML, EPUB) — numeracja jest wliczana w AST
dokumentu przed właściwym zapisem, więc każdy writer pandoc dostaje już gotowe, ponumerowane teksty.

**Kiedy używać**: każdy dłuższy raport/praca/dokumentacja tworzona przez pandoc z więcej niż
pojedynczym rysunkiem/tabelą, gdzie w tekście trzeba się do nich odwoływać („jak pokazuje rys. 2”) —
ręczne numerowanie i pilnowanie zgodności numerów przy każdej edycji jest źródłem błędów, filtr robi
to bezbłędnie i automatycznie przy każdym przebudowaniu dokumentu.

**Kiedy NIE używać i czym zastąpić**:
- Dokument bez żadnych rysunków/tabel/równań wymagających numeracji i odsyłaczy → zwykłe
  `pandoc plik.md -o wynik.docx` bez `-F pandoc-crossref` — filtr nic by tu nie dodał, tylko zbędny
  narzut (mikroskopijny, ale bez powodu).
- Skład typograficzny na poziomie DTP (pozycjonowanie co do milimetra, łamanie kolumn) → `scribus`.
- Numeracja już gotowego, istniejącego PDF-a (nie tworzysz go z Markdown) → nie ma tu zastosowania;
  `pandoc-crossref` działa wyłącznie na etapie generowania dokumentu z pandoc, nie edytuje gotowych
  plików.

### 1.3 `trocr` — wycofany 02.10.2026

`trocr` (TrOCR `base-handwritten`, jeden wiersz pisma) zdjęto z rejestru po próbie audytu 02.10.2026:
na druku „Zażółć gęślą jaźń” zwrócił „Zazotic gesila jazin”, na polskim zdaniu odręcznym „Prosze a zwrot
kosztow podriziy 1953” (zmyślona liczba), 2 GB RAM i 7–10 s na wiersz. Zastępcy:
- pismo odręczne (formularz, notatka, podpis z datą) → `ocr-vlm` — to samo zdanie bezbłędnie w 12 s;
- druk po polsku → `tesseract -l pol` (0,18 s), `paddleocr`/`rapidocr`, `docling` dla struktury;
- dawne druki i rękopisy, douczanie modelu → `kraken`/`ketos`.

## 2. Uruchamianie na serwerze Nexusa

| Program | Polecenie w PATH | Rzeczywista ścieżka | Wersja (zweryfikowana) |
|---|---|---|---|
| diff-pdf | `diff-pdf` | `/danaco-nexus/danaco-programs/bin/diff-pdf` → `/danaco-nexus/danaco-programs/dokumenty/diff-pdf/program/bin/diff-pdf` | 0.5.3 |
| pandoc-crossref | `pandoc-crossref` | `/danaco-nexus/danaco-programs/bin/pandoc-crossref` → `/danaco-nexus/danaco-programs/dokumenty/pandoc-crossref/program/pandoc-crossref` | 0.3.24, zbudowany z pandoc 3.9.0.2 |

**diff-pdf**: opakowanie (`/danaco-nexus/danaco-programs/bin/diff-pdf`) samo ustawia `DISPLAY=:99` i
`XAUTHORITY=/etc/danaco/ekran/ekran.xauth`, gdy `$DISPLAY` nie jest ustawione — to odwołanie do stałego
ekranu Xvfb na hoście instalacyjnym. **W piaskownicy agenta ten stały ekran nie istnieje** (patrz
sekcja 3) — nie polegaj na tym automatycznym fallbacku, zawsze wywołuj jawnie przez
`xvfb-run -a diff-pdf ...` (potwierdzone działające w każdym teście, sekcja 5).

**pandoc-crossref**: wymaga `pandoc` (osobny skill) — wywołuje się go jako filtr pandoc,
`pandoc -F pandoc-crossref ...`, nigdy samodzielnie na dokumencie. Zainstalowana wersja została
zbudowana z pandoc 3.9.0.2; sam pandoc na serwerze zgłasza się jako „3.9” (`pandoc --version`) — stąd
**nieszkodliwe ostrzeżenie przy każdym wywołaniu** (patrz pułapki, sekcja 6).

## 3. Warunki pracy agenta

Z `_zrodla/srodowisko-pracy-agenta.txt` („Środowisko pracy”):

> run_program uruchamia program w piaskownicy. Widzi: katalog roboczy zadania (bieżący katalog, do
> zapisu; znika po zadaniu, a nowe pliki wracają jako wyniki), /danaco-nexus/danaco-programs z programami,
> modelami i materiałami, /usr i /etc — te trzy tylko do odczytu — oraz własny /tmp. [...] Nie widzi
> plików innych kont, danych i usług Nexusa (baza, chmura, poczta), kodu serwera ani kluczy — nie
> szukasz ich. Sieć tylko przez pośrednika: adresy publiczne na portach 80 i 443 (pakiety, dane, API).
> Sieci prywatne, usługi i adresy serwera oraz inne porty dostają odmowę. Liczy tylko procesor, bez
> karty graficznej: w programach z modelami wybierasz CPU (`--device cpu`), a liczbę wątków ustawiasz
> według liczby dostępnych rdzeni. Ciężkie modele serwer uruchamia po jednym, reszta czeka w
> kolejce; pamięć serwera jest wspólna, więc duże dane dzielisz na części. Limity run_program: czas
> `limit_s` domyślnie 600 s, najwyżej 3600 s; wyników najwyżej 40 plików (więcej — `jako_zip`) i razem
> 1,5 GB; `pliki_tekstowe` razem do 200 000 znaków; z wyjścia programu wraca ostatnie 6000 znaków —
> długie dzienniki zapisuj do pliku. Modele AI leżą na dysku (według dziedzin) i programy biorą je
> stamtąd, bez pobierania. Materiały do projektów leżą w osobnym katalogu zasobów. Ekranu serwera w
> piaskownicy nie ma: program z oknem uruchamiasz przez `xvfb-run -a`, który daje mu własny ekran na
> czas wywołania. Kosza też nie ma: `rm` kasuje od razu, ale tylko w katalogu roboczym. Pliki
> użytkownika dostajesz jako kopie, więc oryginałów w rozmowie i w chmurze nie zmienisz ani nie
> usuniesz.

Konkretnie dla tej paczki:

- **diff-pdf jest jedynym z dwóch programów, który dosłownie wymaga ekranu.** To binarka wxWidgets
  (z zależnością GTK+ pod spodem) — bez działającego X11 kończy się błędem już na starcie. Zweryfikowano
  bezpośrednim testem (sekcja 5): uruchomienie z nieistniejącym `DISPLAY` daje `Authorization required,
  but no authorization protocol specified` i `Error: Unable to initialize GTK+, is DISPLAY set
  properly?`. Zdanie „ekranu w piaskownicy nie ma” z instrukcji Nexusa dotyczy tego programu
  dosłownie — jedyne działające rozwiązanie to `xvfb-run -a diff-pdf ...`, które daje mu **własny**,
  tymczasowy ekran na czas jednego wywołania (potwierdzone działające we wszystkich przepisach sekcji
  5). Nie polegaj na wbudowanym fallbacku `DISPLAY=:99` opakowania (sekcja 2) — to odwołanie do
  stałego ekranu instalacyjnego hosta, którego piaskownica zadania nie musi widzieć.
- **pandoc-crossref** nie dotyka sieci ani ekranu — czysty filtr tekstowy/AST, w pełni zgodny z
  piaskownicą bez żadnych zastrzeżeń.
- Żaden z dwóch programów nie potrzebuje sieci w normalnej pracy — wszystkie przepisy tego skilla
  działają w 100% offline, bez pośrednika `127.0.0.1:3128`.

## 4. Przegląd opcji istotnych w praktyce

### 4.1 diff-pdf

| Opcja | Działanie |
|---|---|
| `--output-diff=PLIK` | zapisuje PDF z zaznaczonymi różnicami; bez tej opcji `diff-pdf` tylko zwraca kod wyjścia, nic nie zapisuje |
| `-s`, `--skip-identical` | w wyniku pomija strony identyczne — w `--output-diff` trafiają tylko strony z realną różnicą (potwierdzone testem 5.11: z 2 stron wejścia wynik ma 1) |
| `-m`, `--mark-differences` | dodatkowo obrysowuje różniące się miejsca na lewej (oryginalnej) stronie, nie tylko na prawej |
| `-g`, `--grayscale` | tło w skali szarości, różnice nadal w kolorze — czytelniejsze przy dokumentach z dużą ilością koloru, gdzie różnica ginęłaby w tle |
| `--channel-tolerance=N` | próg tolerancji na kanał koloru — przydatne, gdy dwa renderowania tego samego PDF (np. inny silnik) dają nieznaczny szum antyaliasingu mylony z „różnicą” |
| `--per-page-pixel-tolerance=N` | ile pikseli różnicy na stronie ignorować zanim strona zostanie uznana za różną — filtr szumu na poziomie całej strony, nie pojedynczego kanału |
| `--dpi=N` | rozdzielczość rasteryzacji (domyślnie 300) — niższa wartość przyspiesza porównanie kosztem czułości na drobne różnice (zmierzone różnice czasu w sekcji 5.5) |
| `-v`, `--verbose` | więcej informacji diagnostycznych |
| `--view` | otwiera wynik w oknie — bezużyteczne bez ekranu, pomijaj w piaskownicy |
| kod wyjścia | `0` = brak różnic, `1` = są różnice, `2` = błąd (zły plik, brak uprawnień) — zawsze sprawdzaj `$?`, nie tylko obecność pliku wyjściowego |

### 4.2 pandoc-crossref — składnia i klucze YAML

Składnia w źródle Markdown (identyczna niezależnie od formatu wyjściowego):

| Element | Składnia | Odsyłacz w tekście |
|---|---|---|
| Rysunek | `![Podpis](plik.png){#fig:etykieta}` | `@fig:etykieta` |
| Tabela | tabela pandoc + `: Podpis {#tbl:etykieta}` zaraz pod nią | `@tbl:etykieta` |
| Równanie | `$$ wzór $$ {#eq:etykieta}` (równanie **musi** być w bloku `$$...$$`, nie inline `$...$`) | `@eq:etykieta` |
| Nagłówek/sekcja | `# Tytuł {#sec:etykieta}` (wymaga `autoSectionLabels: true` w metadanych) | `@sec:etykieta` |
| Listing kodu | blok kodu z atrybutem `{#lst:etykieta}` i podpisem | `@lst:etykieta` |

Najważniejsze klucze metadanych YAML (nagłówek dokumentu albo `-M klucz=wartość` z wiersza poleceń —
**wiersz poleceń nadpisuje YAML**, potwierdzone testem 5.9):

| Klucz | Znaczenie | Domyślnie |
|---|---|---|
| `figureTitle` | słowo przed numerem w podpisie rysunku | `Figure` |
| `tableTitle` | słowo przed numerem w podpisie tabeli | `Table` |
| `figPrefix` | słowo w odsyłaczu inline do rysunku (`@fig:x` → `figPrefix 1`) | `fig.` |
| `tblPrefix` | jw. dla tabeli | `tbl.` |
| `eqnPrefix` | jw. dla równania | `eq.` |
| `listingTitle` | słowo przed numerem podpisu listingu kodu | `Listing` |
| `linkReferences` | czy odsyłacz ma być klikalnym linkiem do obiektu (HTML/PDF z zakładkami) | `false` |
| `numberSections` | numeracja rysunków/tabel przedrostkiem numeru sekcji (`2.1`, `2.2`...) zamiast ciągłej (`1`, `2`...) | `false` |
| `chapters` | traktuj nagłówki `#` jako rozdziały do numeracji przedrostkowej | `false` |

Dla dokumentów po polsku ustaw przynajmniej: `figureTitle: Rysunek`, `tableTitle: Tabela`,
`figPrefix: rys.`, `tblPrefix: tab.`, `eqnPrefix: wzór` — dokładnie ta kombinacja jest testowana w
sekcji 5 i daje poprawną polską numerację we wszystkich formatach wyjściowych.

## 5. Przepisy krok po kroku (przetestowane na ns341156)

Materiał wspólny dla `diff-pdf`/`pandoc-crossref`: dwa warianty tego samego raportu Markdown
(`raport-v1.md`/`raport-v2.md`, różnią się jedną liczbą w tabeli i wynikającą z niej sumą w tekście)
oraz wygenerowany `magick`-iem obrazek `wykres.png` — w `proby/`. Katalog prób na serwerze:
`~/tmp/skille-proby/narzedzia-dokumentow-dodatkowe/`.

### pandoc-crossref

**5.1 Numeracja rysunku, tabeli i równania po polsku, eksport do DOCX (wzorzec z rejestru)**
```
pandoc -F pandoc-crossref raport-v1.md -o raport-v1.docx
```
Wynik próby: 0,087 s, plik 14 591 B. Nagłówek YAML dokumentu zawierał
`figureTitle: Rysunek`, `tableTitle: Tabela`, `figPrefix: rys.`, `tblPrefix: tab.`,
`eqnPrefix: wzór`. Weryfikacja otwarciem/konwersją zwrotną albo (szybciej, patrz 5.2) przez HTML.

**5.2 Eksport do HTML i weryfikacja tekstowa numeracji**
```
pandoc -F pandoc-crossref raport-v1.md -o raport-v1.html --standalone
grep -o "Rysunek [0-9]*[^<]*" raport-v1.html
grep -o "Tabela [0-9]*[^<]*" raport-v1.html
```
Wynik: `Rysunek 1: Sprzedaz w rozbiciu na miesiace`, `Tabela 1: Faktury wystawione w trzecim
kwartale`. **Pułapka weryfikacji**: odsyłacz inline `@fig:sprzedaz` w źródle HTML wygląda jak
`rys.\xa01` — pandoc-crossref wstawia twardą spację (U+00A0) między przedrostkiem a numerem (żeby
nie rozjechały się na złamaniu wiersza), więc `grep -o "rys\. [0-9]"` ze zwykłą spacją **nic nie
znajdzie**; szukaj `grep -oP "rys\.\xc2\xa0[0-9]"` albo sprawdzaj w pliku PDF/DOCX (tam ekstrakcja
tekstu zwykle normalizuje spację, patrz 5.6). Drugi drobiazg: obraz w HTML ma atrybut
`alt="Rysunek 1: ..."` (dostępność) **i** widoczny `<figcaption>` z tym samym tekstem — naiwne
zrzuty tekstu (np. `pdftotext`) pokazują go więc **dwukrotnie pod rząd**; to nie błąd numeracji,
tylko dwa niezależne miejsca z tą samą treścią (jedno niewidoczne wizualnie).

**5.3 Bez dostosowania językowego — domyślne angielskie podpisy**
```
pandoc -F pandoc-crossref raport-domyslny.md -o raport-domyslny.html --standalone
```
(ten sam dokument bez kluczy `figureTitle`/`tableTitle`/`figPrefix`/`tblPrefix`/`eqnPrefix` w YAML).
Wynik: `Figure 1: Sprzedaz w rozbiciu na miesiace`, `Table 1: Faktury wystawione w trzecim kwartale`
— domyślne angielskie etykiety potwierdzone empirycznie, nie tylko z dokumentacji.

**5.4 Nadpisanie ustawienia z wiersza poleceń (`-M`), bez zmiany źródła**
```
pandoc -F pandoc-crossref -M figureTitle=Ilustracja raport-v1.md -o raport-M.html --standalone
```
Wynik: `Ilustracja 1: Sprzedaz w rozbiciu na miesiace` — `-M` z wiersza poleceń nadpisuje wartość z
YAML dokumentu (dokument nadal miał `figureTitle: Rysunek` w nagłówku). Przydatne, gdy trzeba
wygenerować dwa warianty językowe tego samego źródła bez utrzymywania dwóch kopii pliku.

**5.5 Dokumentacja offline (bez sieci, bez pandoc)**
```
pandoc-crossref --man
```
Wynik: pełny manual filtra na `stdout` (opis składni referencji, ostrzeżeń, ograniczeń) — szybszy
sposób sprawdzenia szczegółu składni niż szukanie w sieci, działa bez żadnych zależności.

**5.6 PDF przez silnik typst — numeracja równań i test dla diff-pdf**
```
pandoc -F pandoc-crossref raport-v1.md -o raport-v1.pdf --pdf-engine=typst
pandoc -F pandoc-crossref raport-v2.md -o raport-v2.pdf --pdf-engine=typst
```
Wynik: 0,254 s / 27 769 B (v1), 0,258 s / 27 334 B (v2). `pdftotext raport-v1.pdf -` potwierdza
poprawną numerację **także dla odsyłacza do równania**: „Marze liczymy wzorem wzor 1:” z dalej
wytypesetowanym, ponumerowanym wzorem `(1)` — silnik `typst` (offline, już na serwerze) renderuje
matematykę naturalnie, w przeciwieństwie do eksportu HTML (5.2), gdzie bez dodatkowej flagi
(`--mathjax`/`--webtex`) pandoc zgłasza `[WARNING] Could not convert TeX math ..., rendering as TeX`
i wstawia surowy zapis TeX zamiast wytypesetowanego wzoru — dla dokumentów z równaniami **PDF przez
typst jest lepszym domyślnym wyborem niż HTML**, chyba że i tak dogrywasz MathJax po stronie klienta.
Wybór `--pdf-engine=typst` zamiast `tectonic`: `tectonic` przy pierwszym użyciu danego szablonu
pobiera pakiety z sieci (poza zakresem pośrednika, patrz `_zrodla` pkt 0b) — `typst` na tym serwerze
działa w pełni lokalnie, bez tego ryzyka.

**Pułapka wspólna dla wszystkich wywołań**: każde uruchomienie zgłasza na `stderr`
`WARNING: pandoc-crossref was compiled with pandoc 3.9.0.2 but is being run through 3.9. This is not
supported. Strange things may (and likely will) happen silently.` — zainstalowany `pandoc-crossref`
został zbudowany z pandoc 3.9.0.2, a `pandoc --version` na tym serwerze zgłasza się skróconą nazwą
„3.9” (to ta sama wersja, tylko inny format numeru w komunikacie powitalnym) — **we wszystkich
testach tej sekcji wynik był mimo to poprawny**, więc traktuj to ostrzeżenie jako nieszkodliwy szum
przy dokładnie tej parze wersji na tym serwerze, ale **nie ignoruj go bezrefleksyjnie** — gdyby
kiedyś zainstalowano inną wersję samego `pandoc` bez przebudowania `pandoc-crossref`, ostrzeżenie
mogłoby zapowiadać realny problem; sprawdzaj wynik (grep na numerację, jak w 5.2), nie tylko brak
błędu.

### diff-pdf

Pliki wejściowe: `raport-v1.pdf`/`raport-v2.pdf` z przepisu 5.6 (jedna strona, różnią się jedną
liczbą w tabeli i sumą w akapicie).

**5.7 Pliki identyczne — kod wyjścia 0, brak pliku wynikowego**
```
xvfb-run -a diff-pdf raport-v1.pdf raport-v1.pdf
echo "exit=$?"
```
Wynik: `exit=0`, natychmiastowo, bez `--output-diff` nic nie zostaje zapisane na dysk — sam kod
wyjścia wystarcza jako bramka „czy dwa pliki są wizualnie identyczne”.

**5.8 Pliki różne — kod wyjścia 1 i PDF z różnicami**
```
xvfb-run -a diff-pdf --output-diff=roznice.pdf raport-v1.pdf raport-v2.pdf
echo "exit=$?"
```
Wynik: `exit=1`, 0,313 s, `roznice.pdf` 205 304 B, jedna strona (`pdfinfo` → `Pages: 1`). Rozmiar
wynikowego PDF-a jest nieproporcjonalnie większy niż źródła (27 KB → 205 KB) — `diff-pdf` osadza
rastrowy render porównania, nie wektor, więc plik wynikowy służy do **przeglądu**, nie do dalszej
obróbki wektorowej.

**5.9 Oznaczenie różnic na lewej stronie + tolerancja kanału koloru**
```
xvfb-run -a diff-pdf -m --channel-tolerance=5 --output-diff=roznice-oznaczone.pdf raport-v1.pdf raport-v2.pdf
```
Wynik: `exit=1`, 205 499 B. `--channel-tolerance` przydaje się, gdy porównujesz PDF wyeksportowany
dwa razy z tego samego źródła różnymi silnikami (typst vs LibreOffice, np.) — drobny szum
antyaliasingu krawędzi liter inaczej wygenerowany przez każdy silnik bez tolerancji zgłosiłby się
jako „różnica”, mimo że treść jest identyczna.

**5.10 Szybkość: `--dpi` niższe kontra domyślne**
```
xvfb-run -a diff-pdf --dpi=100 --output-diff=r100.pdf raport-v1.pdf raport-v2.pdf   # 0,120 s
xvfb-run -a diff-pdf --dpi=300 --output-diff=r300.pdf raport-v1.pdf raport-v2.pdf   # 0,231 s (domyślne)
```
Różnica prawie dwukrotna na jednej stronie — przy dokumentach kilkudziesięciostronicowych warto
zacząć od `--dpi=100`/`150` do szybkiego zgrubnego sprawdzenia „czy w ogóle coś się zmieniło”, a
pełne 300 dpi zostawić na finalną, dokładną kontrolę pojedynczej strony ze znalezioną różnicą.

**5.11 `--skip-identical` na dokumencie wielostronicowym**
```
pdfcpu merge --force v1-2str.pdf raport-v1.pdf raport-v1.pdf
pdfcpu merge --force v2-2str.pdf raport-v2.pdf raport-v1.pdf
xvfb-run -a diff-pdf --skip-identical -m --output-diff=diff-2str.pdf v1-2str.pdf v2-2str.pdf
```
(`pdfcpu merge` posłużył tylko do zbudowania 2-stronicowych plików testowych ze strony różniącej się
i strony wspólnej — patrz skill `pdfcpu`.) Wynik: `v1-2str.pdf`/`v2-2str.pdf` mają po 2 strony
(`pdfcpu info` → `Page count: 2`), ale `diff-2str.pdf` ma **1 stronę** (`pdfinfo` → `Pages: 1`) —
`--skip-identical` faktycznie usunął z wyniku stronę wspólną, zostawiając tylko tę z różnicą.
Kluczowe przy dokumentach kilkudziesięciostronicowych: bez tej flagi trzeba by przewijać cały
wynikowy PDF szukając różnicy, z nią wynik od razu zawiera tylko strony do przejrzenia.

**5.12 Awaria bez działającego ekranu (diagnostyka)**
```
DISPLAY=:100 /danaco-nexus/danaco-programs/dokumenty/diff-pdf/program/bin/diff-pdf raport-v1.pdf raport-v2.pdf
```
(wywołanie binarki z pominięciem opakowania, z celowo nieistniejącym `DISPLAY=:100`, do
udokumentowania komunikatu błędu). Wynik: `Authorization required, but no authorization protocol
specified` i `Error: Unable to initialize GTK+, is DISPLAY set properly?` — dokładnie ten komunikat
oznacza brak działającego X11; naprawa to **zawsze** `xvfb-run -a` przed poleceniem, nie ręczne
ustawianie `DISPLAY` na wartość, która może nie istnieć w piaskownicy.

**5.13 Weryfikacja wyniku renderem PNG**
```
pdftoppm -png -r 100 roznice.pdf podglad-roznic
```
Wynik: `podglad-roznic-1.png`, 70 870 B — do szybkiego podglądu bez otwierania PDF-a (np. do
załączenia w raporcie dla klienta albo do dalszej automatycznej kontroli progu różnicy przez
`magick compare` na tym PNG).

## 6. Jakość studyjna, wydajność, limity, pułapki

- **diff-pdf renderuje CAŁY dokument do rastra przy KAŻDYM porównaniu** — dla krótkich dokumentów
  (1–2 strony testowane tutaj) to ułamki sekund (5.8–5.10), ale koszt rośnie liniowo ze stronami i
  kwadratowo z `--dpi` (dwa wymiary rastra). Dla regularnej kontroli regresji wizualnej dużych
  katalogów (dziesiątki/setki dokumentów generowanych automatycznie) rozważ pierwszy przebieg na
  niskim `--dpi` jako szybki filtr, i tylko na plikach z różnicą pełne 300 dpi.
- **`diff-pdf` nigdy nie zadziała bez `xvfb-run -a` w piaskownicy** — to jedyny program
  tej paczki z twardą zależnością od ekranu (sekcja 3), różni się tym od zdecydowanej większości
  narzędzi tekstowych/PDF na serwerze (np. `pdfcpu`, `pdftotext`, `qpdf` działają bez żadnego ekranu).
- **pandoc-crossref + PDF przez `typst`** to dobra domyślna kombinacja do raportów z numeracją: szybkie
  (ułamek sekundy, 5.6), w pełni offline, poprawnie typesetuje równania — w przeciwieństwie do HTML
  bez dodatkowej flagi matematycznej (5.6). Dla materiałów na poziomie marki Nexusa (`/danaco/nexus/
  repozytorium/promocja`, `landing`) numeracja rysunków/tabel dotyczy głównie dokumentów wewnętrznych
  i technicznych (specyfikacje, raporty), rzadziej landing page — tam liczy się bardziej typografia i
  layout niż numeracja krzyżowa.
- **Ostrzeżenie o niedopasowaniu wersji pandoc/pandoc-crossref jest kosmetyczne przy DOKŁADNIE tej
  parze wersji na tym serwerze** (3.9 / zbudowany z 3.9.0.2) — potwierdzone poprawnym wynikiem we
  wszystkich testach 5.1–5.6 — ale zawsze weryfikuj wynik (grep numeracji), nie tylko brak twardego
  błędu, bo ostrzeżenie explicité mówi „Strange things may happen silently”.

## 7. Łączenie z innymi programami i weryfikacja wyniku

- **Łańcuch kontroli regresji wizualnej dokumentów generowanych automatycznie**: `pandoc -F
  pandoc-crossref raport.md -o nowy.pdf --pdf-engine=typst` → `xvfb-run -a diff-pdf --skip-identical
  --output-diff=roznice.pdf poprzedni.pdf nowy.pdf` → kod wyjścia `1` + niepusty `roznice.pdf` =
  sygnał do przeglądu przed wysyłką; kod `0` = bezpieczna, automatyczna akceptacja.
- **Przygotowanie materiału do druku z numeracją**: `pandoc -F pandoc-crossref raport.md -o
  wstepny.pdf --pdf-engine=typst` → `pdfcpu boxes add 'trim:5, bleed:10' wstepny.pdf gotowy.pdf`
  (spady druku, skill `pdfcpu`) → `pdfcpu validate --mode strict gotowy.pdf` (bramka jakości).
- **Weryfikacja wyniku diff-pdf**: kod wyjścia (`0`/`1`/`2`) jako pierwsza, automatyczna bramka;
  `pdfinfo roznice.pdf | grep Pages` jako druga bramka (ile stron faktycznie się różni — przy
  `--skip-identical` to bezpośrednia miara zasięgu zmiany); `pdftoppm -png -r 100 roznice.pdf
  podglad` do wizualnego podglądu bez otwierania PDF-a.
- **Weryfikacja wyniku pandoc-crossref**: `grep` na spodziewany wzorzec podpisu w HTML/tekście
  (5.2–5.4) jako szybka automatyczna bramka; dla PDF `pdftotext plik.pdf -` i szukanie tego samego
  wzorca (pamiętaj, że ekstrakcja tekstu z PDF normalizuje twardą spację do zwykłej, w przeciwieństwie
  do surowego HTML, patrz pułapka 5.2).

## 8. Licencja

- **diff-pdf**: **GPL-2.0** (potwierdzone README instalacji Nexusa, budowa ze źródeł `vslavik/diff-pdf`
  v0.5.3 z `wxWidgets` 3.2 i `poppler-glib`). Copyleft silny — dotyczy dystrybucji zmodyfikowanego
  kodu samego `diff-pdf`, nie plików PDF, które przez niego przechodzą; używanie binarki jako
  narzędzia wewnętrznego serwera (bez redystrybucji zmodyfikowanego kodu) nie rodzi obowiązków
  względem klienta.
- **pandoc-crossref**: **GPL-2.0** (potwierdzone README instalacji, wydanie `lierdakil/pandoc-crossref`
  v0.3.24a). Ta sama uwaga co wyżej — używanie jako filtra pandoc w pracy wewnętrznej/dla klienta nie
  wymaga niczego dodatkowego; dystrybucja zmodyfikowanego kodu samego filtra podlegałaby GPL-2.0.

## 9. Materiały uzupełniające

`references/opcje-i-przyklady.md` — pełna tabela kluczy YAML `pandoc-crossref` (numeracja wieloczęściowa,
`chapters`, `autoSectionLabels`, grupowanie odsyłaczy `[@fig:a; @fig:b]`) i pełna lista opcji `diff-pdf`.

