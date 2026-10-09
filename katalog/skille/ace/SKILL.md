---
name: ace
description: "Ace by DAISY 1.4.6 – kontrola dostępności EPUB (EPUB Accessibility 1.1, WCAG 2.x przez aXe): metadane schema:access*, nawigacja, teksty alternatywne, kontrast, kolejność nagłówków; raporty report.json (EARL) i report.html, bramka CI przez -E. Sięgaj po ten skill przy „sprawdź dostępność e-booka/EPUB”, „czy EPUB spełnia wymagania dostępności (EAA, ustawa o dostępności)”, „brakuje accessibilitySummary”, „raport dostępności dla wydawcy”, „zbuduj dostępny EPUB z Markdown”. Poprawność formatu EPUB sprawdza najpierw epubcheck (skill ebooki); strony WWW – pa11y/lighthouse."
---

# ace — dostępność publikacji EPUB

## 1. Po co i co musi zawierać dostępny EPUB

Od 28.06.2025 e-booki sprzedawane w UE podlegają Europejskiemu aktowi o dostępności (w Polsce:
ustawa o zapewnianiu spełniania wymagań dostępności niektórych produktów i usług). Praktyczny
standard to **EPUB Accessibility 1.1** z poziomem **WCAG 2.1 AA**. Dostępny EPUB ma:

| Warstwa | Wymaganie | Co sprawdza Ace |
|---|---|---|
| metadane pakietu (`content.opf`) | `schema:accessMode` (textual, visual…), `schema:accessModeSufficient`, `schema:accessibilityFeature` (alternativeText, structuralNavigation, tableOfContents, readingOrder…), `schema:accessibilityHazard` (none…), **`schema:accessibilitySummary`** (zdanie dla czytelnika), `dcterms:conformsTo` | obecność i wartości; brak `accessibilitySummary` = błąd |
| nawigacja | `nav.xhtml` ze spisem, logiczne nagłówki, ewentualnie lista stron (`page-list`) dla wydań z drukiem | struktura nav, kolejność nagłówków |
| treść | teksty alternatywne obrazów, kontrast ≥ 4,5:1, język dokumentu, tabele z nagłówkami, poprawna semantyka | reguły aXe na każdym XHTML |
| zasoby | wszystkie pliki z manifestu obecne | ostrzeżenia `warn:` |

**Czego Ace nie oceni** (sprawdzone 01.10.2026): sensu tekstu alternatywnego (pusty `alt=""`
uznaje za obraz dekoracyjny i nie zgłasza), tabeli bez `<th>` (nie wie, że to tabela danych), zdania
w obcym języku bez `lang`, kolejności czytania, jakości streszczenia dostępności. To przegląd człowieka
lub agenta na podstawie listy obrazów z raportu (przepis 4).

## 2. Uruchamianie

- `ace` 1.4.6 (Node.js) w `/danaco-nexus/danaco-programs/bin`; `ace --version`. Pracuje lokalnie, bez sieci;
  dokument EPUB 1–2 rozdziałów: ok. 1,5 s.
- Wewnątrz uruchamia Chromium bez okna: w logu mogą wystąpić komunikaty `ERROR:gpu/ipc/...
  ContextResult::kTransientFailure` – nie wpływają na wynik.
- Opcje: `-o KATALOG` (raporty), `-f` (nadpisz; bez niego przy istniejącym raporcie kod 1),
  `-s` (cicho), `-V` (szczegółowo), `-E` (**kod 2 przy naruszeniach** – bez tej flagi zawsze 0),
  `--subdir` (podkatalog nazwany jak plik), `-T ms` (limit na dokument, domyślnie 240 000),
  `-l pl` (w tej wersji nie tłumaczy komunikatów).

## 3. Kolejność kontroli

1. `epubcheck plik.epub` – poprawność formatu. **Ace na niepoprawnym XHTML kończy się błędem**
   (sprawdzone: `<img src="…">` bez zamknięcia w Markdownie → epubcheck `FATAL(RSC-016) … must be
   terminated`, Ace `Failed to parse EPUB`, brak raportu).
2. `ace -E` – dostępność.
3. Przegląd człowieka: teksty alternatywne, streszczenie, język, tabele (sekcja 1).

## 4. Przepisy

### Przepis 1. Dostępny EPUB z Markdownu (pandoc) – od razu bez błędów

Plik metadanych `references/metadane-dostepnosci.yaml`:
```yaml
accessModes: [textual, visual]
accessModeSufficient: [textual]
accessibilityFeatures: [alternativeText, readingOrder, structuralNavigation, tableOfContents]
accessibilityHazards: [none]
accessibilitySummary: "Publikacja z nawigacją po nagłówkach i spisem treści; ilustracje mają opisy alternatywne; tabela ma nagłówki kolumn."
```
```bash
pandoc ksiazka.md --metadata-file=metadane-dostepnosci.yaml --toc -o ksiazka.epub   # lang: pl-PL w YAML książki
epubcheck -q ksiazka.epub && ace -s -E -o raport -f ksiazka.epub; echo $?
```
Sprawdzone 01.10.2026: bez pliku metadanych pandoc wpisuje `accessMode textual`, funkcje i
`hazard none`, ale **bez `accessibilitySummary`** → Ace `fail` (`metadata-accessibilitysummary`,
moderate). Z plikiem: `pass`, kod 0, epubcheck 0. `--epub-metadata` z elementami `<meta
property="schema:…">` **nie działa** (pandoc je pomija) – używaj kluczy YAML jak wyżej.
`dcterms:conformsTo` pandoc nie zapisuje; Ace wymienia go jako brakujący, ale nie jako błąd. Gdy
wydawca wymaga deklaracji zgodności, dopisz w `content.opf` (przepis 3):
`<meta property="dcterms:conformsTo">EPUB Accessibility 1.1 - WCAG 2.1 Level AA</meta>`.

Pisząc treść: każdy obraz z opisem `![Zespół Danaco podczas warsztatu z klientem](foto.jpg)` (opis
funkcji obrazu, nie „obrazek”), nagłówki bez przeskoków (`#` → `##` → `###`), tabele potokowe Markdown
(pandoc daje im nagłówki `<th>`), język `lang: pl-PL`, fragmenty obce `[This is English]{lang=en}`.

### Przepis 2. Kontrola istniejącego EPUB i odczyt błędów
```bash
ace -s -o raport -f wydawnictwo.epub
python3 - <<'EOF'
import json
d = json.load(open("raport/report.json"))
print("wynik:", d["earl:result"]["earl:outcome"])
for a in d["assertions"]:
    for s in a.get("assertions", []):
        if s["earl:result"]["earl:outcome"] == "fail":
            t = s["earl:test"]
            print("-", t["dct:title"], "|", t.get("earl:impact"), "|", a["earl:testSubject"]["url"])
print("brak metadanych:", d["a11y-metadata"]["missing"])
EOF
```
Sprawdzone na EPUB z celowymi błędami: wykryte `image-alt` (critical, `<img>` bez `alt`),
`color-contrast` (serious, tekst #bbbbbb na białym), `heading-order` (moderate, `#` → `####`).
Niewykryte: tabela bez nagłówków, akapit angielski bez `lang`.

Priorytet naprawy wg `earl:impact`: **critical** i **serious** zawsze przed publikacją; moderate –
przed wydaniem; minor – przy okazji.

### Przepis 3. Naprawa metadanych w gotowym EPUB (bez źródła)
```bash
mkdir roz && unzip -q wydawnictwo.epub -d roz
# dopisz <meta property="schema:accessibilitySummary">…</meta> przed </metadata> w roz/EPUB/content.opf (ścieżkę wskazuje META-INF/container.xml)
cd roz && zip -X -0 -q ../naprawiony.epub mimetype && zip -X -r -q ../naprawiony.epub . -x mimetype && cd ..
epubcheck -q naprawiony.epub && ace -s -E -o raport2 -f naprawiony.epub
```
`mimetype` musi być pierwszym plikiem archiwum i **nieskompresowanym** (`-0`) – inaczej epubcheck
zgłasza błąd kontenera. Po zmianie zawsze oba sprawdzenia.

### Przepis 4. Przegląd tekstów alternatywnych
```bash
python3 -c "import json; d=json.load(open('raport/report.json'))
for i in d['data']['images']: print(i.get('src'), '|', repr(i.get('alt')))"
```
Sprawdzone: `EPUB/media/file0.jpg | 'Zespół Danaco podczas warsztatu z klientem'`. Oceń każdy opis:
czy przekazuje to, co obraz wnosi do treści (wykres → wniosek z wykresu, zdjęcie produktu → produkt i
cecha), nie zaczyna się od „Obraz/zdjęcie…”, zmieści się w ok. 150 znakach (dłuższe – opis obok
obrazu). `alt=""` tylko dla ozdobników.

### Przepis 5. Bramka wsadowa dla katalogu wydawniczego
```bash
for f in epub/*.epub; do
  epubcheck -q "$f" >/dev/null 2>&1 || { echo "FORMAT: $f"; continue; }
  ace -s -E --subdir -o raporty -f "$f" || echo "DOSTĘPNOŚĆ: $f"
done
```
Raporty trafią do `raporty/<nazwa>/report.{json,html}`. `report.html` (z katalogiem
`report-html-files/`) jest samodzielny – można go wysłać wydawcy.

## 5. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| CI przechodzi mimo błędów | brak `-E` (kod zawsze 0) | `ace -E` |
| `Running Ace would override …`, kod 1 | istniejący raport | `-f` |
| `Failed to parse EPUB` | niepoprawny XHTML (np. niezamknięty `<img>`) | najpierw `epubcheck`, popraw źródło |
| `metadata-accessibilitysummary` | brak streszczenia dostępności | YAML z przepisu 1 lub przepis 3 |
| `--epub-metadata` z `schema:` nie zmienia OPF | pandoc pomija te elementy | klucze YAML `accessModes`, `accessibilitySummary`… |
| `image-alt` critical | obraz bez `alt` (zwykle surowy HTML) | opis w `![…](…)` |
| `color-contrast` serious | jasny tekst w stylach | kontrast ≥ 4,5:1 (zwykły tekst), ≥ 3:1 (duży) |
| `heading-order` | przeskoki poziomów | kolejne poziomy bez luk |
| raport `pass`, a czytelnik ma problem | ograniczenia automatów (sekcja 1) | przegląd z przepisu 4 |

## 6. Łączenie z innymi programami

- `pandoc` (przepis 1) lub `ebook-convert` (skill `ebooki`) → `epubcheck` → `ace -E`.
- `report.json` → Python/`jq` → zestawienie dla wydawcy (liczba błędów wg wagi, brakujące metadane).
- Kontrast kolorów projektu CSS e-booka sprawdzaj już przy projektowaniu (skill `design-skills`/`pa11y`
  dla wersji HTML).
- Szczegóły formatu raportu i słowniki wartości metadanych: `references/metadane-i-format-raportu.md`.

## 7. Licencja

Ace by DAISY – MIT; silnik reguł axe-core – MPL-2.0. Bez ograniczeń w pracy komercyjnej.
