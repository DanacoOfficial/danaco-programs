---
name: tokeny-projektowe
description: Dwa uzupełniające się narzędzia do tokenów projektowych marki — dembrandt (+ dembrandt-mcp) wyciąga kompletny system projektowy (kolory z rolami, typografię, odstępy, cienie, komponenty) z DZIAŁAJĄCEJ strony przez prawdziwą przeglądarkę, z eksportem do JSON/W3C DTCG/Tailwind v4/shadcn/DESIGN.md i wykrywaniem dryfu wizualnego; python-brand-yml czyta i waliduje jeden plik `_brand.yml` (otwarty standard Posit) jako źródło prawdy o marce klienta. Sięgaj po dembrandt, gdy trzeba poznać/udokumentować identyfikację ISTNIEJĄCEJ strony (audyt, motyw nowej strony na bazie starej, porównanie z konkurencją, wykrycie niezamierzonej zmiany wyglądu); po python-brand-yml, gdy marka jest już OPISANA w jednym pliku `_brand.yml` i trzeba go odczytać/zwalidować/przekształcić w tokeny CSS.
---

# tokeny-projektowe — dembrandt, dembrandt-mcp, python-brand-yml

## 1. Do czego służy ta paczka i kiedy sięgać

Dwa narzędzia stoją po przeciwnych końcach tego samego przepływu pracy z tokenami marki:

- **`dembrandt`** — otwiera podaną stronę w prawdziwej przeglądarce (Chromium/Firefox) i **wyciąga**
  z niej system projektowy: paletę kolorów z wykrytymi rolami semantycznymi (tło, tekst, akcent),
  skalę typografii, odstępy, promienie zaokrągleń, cienie, style komponentów (przyciski ze stanami
  hover/focus, pola formularzy, linki), punkty przełamania układu, favicony i logo, wykryte
  frameworki CSS. To narzędzie **odkrywające** — na wejściu adres URL, na wyjściu gotowy system.
- **`dembrandt-mcp`** — dokładnie ten sam silnik ekstrakcji, ale jako serwer **MCP przez stdio** —
  agent wywołuje go jako narzędzie (`get_design_tokens` i towarzyszące), zamiast parsować surowe
  wyjście CLI.
- **`python-brand-yml`** — odwrotny kierunek: marka jest już **opisana** w jednym, ręcznie
  utrzymywanym pliku `_brand.yml` (otwarty standard firmy Posit, używany też w Quarto) — to
  narzędzie go **czyta i waliduje** (pełna walidacja typów przez Pydantic, czytelne błędy przy
  literówce w strukturze), i udostępnia jako źródło do generowania tokenów CSS/motywów.

**Mocne strony `dembrandt`**: prawdziwa przeglądarka (nie parsowanie samego CSS źródłowego — wykrywa
**faktycznie renderowane**, obliczone wartości, w tym stany `:hover`/`:focus` realnie
wywoływane w DOM), wbudowane wykrywanie **dryfu** (`--compare`) do automatycznej kontroli, czy
wygląd strony klienta się nie zmienił bez wiedzy zespołu, cztery gotowe formaty eksportu
jednym poleceniem (surowy JSON, W3C DTCG, Tailwind v4, shadcn/ui) plus czytelny raport `DESIGN.md`.

**Kiedy NIE używać i czym zastąpić:**
- **Marka jeszcze nie ma żadnej strony do przeanalizowania** (projekt od zera) — zacznij od
  `python-brand-yml`/ręcznego pliku `_brand.yml` albo wprost od `pastel`/`okolors` (skill
  `narzedzia-koloru-i-tekstur`) do zbudowania palety od podstaw.
- **Ekstrakcja samej palety kolorów ze zdjęcia/zrzutu ekranu, nie ze strony WWW** — `okolors` (ten
  sam skill co wyżej) działa na obrazie, nie renderuje strony w przeglądarce.
- **Generowanie NOWEJ grafiki wektorowej w stylu marki** — szkic w `inkscape` albo raster z
  `comfyui`/`sd-cpp` zwektoryzowany (skill `wektoryzacja`); `dembrandt` tylko odczytuje, nie tworzy.
- **Walidacja kontrastu WCAG całej strony pod kątem dostępności (nie tylko palety)** — `pa11y`/`axe`
  (osobne skille) sprawdzają realne elementy DOM pod kątem WCAG 2.x, `dembrandt --wcag` liczy
  kontrast **par kolorów z wykrytej palety**, to węższy, uzupełniający widok.

## 1a. Od ekstrakcji do systemu tokenów — wiedza i sprawdzony potok (02.10.2026)

### Architektura tokenów (żeby wynik dało się utrzymać)
1. **Prymitywy** (`color.palette.fiolet = #7c5cff`, skala odstępów 4/8/12/16/24/32, rozmiary pisma) —
   surowe wartości, bez znaczenia.
2. **Semantyka / role** (`color.role.primary = {color.palette.fiolet}`, `background`, `foreground`,
   `danger`) — tego używa kod i projekt; zmiana marki = zmiana odwołania, nie wartości w 200 miejscach.
3. (opcjonalnie) **Komponenty** (`button.primary.bg = {color.role.primary}`).
Ekstrakcja z `dembrandt` daje warstwę 1 „jak jest” (z szumem); warstwy 2–3 projektuje człowiek/agent.

### Ekstrakcja z prawdziwej strony to materiał do porządkowania
`dembrandt https://www.python.org --json-only --no-sandbox` (9,3 s): role semantyczne wykryte
sensownie (`background #FFFFFF`, `text #444444`, `primary #FFD343`, `accent #75A8D3`), ale paleta ma
**21 kolorów** (pewność high 9 / medium 7 / low 5), a kontrola ΔE2000
(`python-kolor …/narzedzia-koloru-i-tekstur/references/paleta_kontrola.py $(…)`) pokazała 12 par
bliższych niż 10, w tym praktycznie identyczne: #3776AB–#3673A5 (1,3), #E6E8EA–#F2F4F6 (2,5),
#FFFFFF–#F2F4F6 (2,6), #101010–#1A1A1A (2,8).
Porządkowanie:
- pary ΔE2000 < 3 scal (zostaw częściej używany — pole `count`);
- odcienie jednego koloru (tu niebieskie #3776AB, #2B5B84, #244E71, #1E415E) ułóż w **skalę**
  (`blue-500 … blue-900`) według jasności OKLCH L, zamiast trzymać jako osobne kolory;
- kolory `confidence: low` traktuj jako szum (pojedyncze użycia) — usuń, chyba że to akcent marki;
- dla każdej roli tekst/tło sprawdź kontrast (WCAG ≥ 4,5 i APCA — skill `narzedzia-koloru-i-tekstur`;
  dla średnio jasnych nasyconych kolorów WCAG i APCA potrafią wskazać różny kolor tekstu).

### Potok: `_brand.yml` → DTCG → CSS (sprawdzony)
```bash
R=/danaco-nexus/danaco-programs/katalog/skille/tokeny-projektowe/references
python-brand-yml $R/brand2dtcg.py _brand.yml tokeny.json      # walidacja + DTCG (prymitywy + role z odwołaniami)
style-dictionary build --config $R/sd.config.json              # build/tokeny.css (zmienne CSS, outputReferences)
```
Wynik dla `references/przyklad_brand.yml`: `--color-palette-fiolet: #7c5cff; …
--color-role-primary: var(--color-palette-fiolet); --font-base-size: 16px; --font-headings-weight: 700`.
Role zachowują odwołania (`var(--color-palette-…)`) — skrypt czyta role z surowego YAML, bo
`brand_yml` przy `model_dump` rozwiązuje je od razu do HEX. `tokeny.json` (DTCG) przyjmie też
Penpot (`penpot-mcp`, tokeny) i inne narzędzia zgodne z W3C DTCG; inne formaty wyjścia
(SCSS, JS, Android, iOS) — skill `style-dictionary`.

## 2. Uruchamianie na serwerze Nexusa

| Program | Polecenie | Wersja | Uwagi |
|---|---|---|---|
| `dembrandt` | `/danaco-nexus/danaco-programs/bin/dembrandt` | **0.36.0** (`--version`/`-V`) | Node.js + Playwright/Puppeteer, silnik Chromium serwera |
| `dembrandt-mcp` | `/danaco-nexus/danaco-programs/bin/dembrandt-mcp` | **0.36.0** | ten sam silnik jako serwer MCP stdio, bez własnego `--help` (czeka na komunikaty JSON-RPC na stdin) |
| `python-brand-yml` | `/danaco-nexus/danaco-programs/bin/python-brand-yml` | biblioteka `brand_yml` **0.2.0** | Python środowiskowy: `python-brand-yml -c "..."` albo ścieżka do skryptu |

**Pułapka narzędziowa potwierdzona testem**: `dembrandt-mcp` bez argumentów **czeka na dane wejściowe
ze stdin** (protokół MCP) i nie kończy działania samo z siebie — uruchomione wewnątrz skryptu
powłoki bez przekierowania stdin (np. w pętli `bash -s < skrypt.sh` na ssh) **pochłonie resztę
strumienia wejściowego skryptu jako rzekome komunikaty JSON-RPC**, po czym reszta skryptu, który
miał wykonać się PO tym poleceniu, nigdy się nie uruchomi — bez żadnego komunikatu błędu. Zawsze
uruchamiaj `dembrandt-mcp` z jawnym przekierowaniem stdin (`< /dev/null` do samego sprawdzenia, że
się uruchamia i kończy; prawdziwe wejście JSON-RPC przez potok, jak w przepisie 12) i nigdy w
środku dłuższego skryptu testowego bez izolacji.

## 3. Warunki pracy agenta (piaskownica)

Katalog roboczy zadania do zapisu, `/danaco-nexus/danaco-programs` do odczytu, `/usr`/`/etc` tylko do odczytu,
sieć wyłącznie przez pośrednika na 80/443. **To ma bezpośrednie znaczenie dla `dembrandt`**: cel
ekstrakcji to zwykle publiczny adres URL (strona klienta), więc Chromium sterowany przez `dembrandt`
musi wychodzić przez pośrednika — sprawdź, czy `dembrandt` honoruje `HTTPS_PROXY`/`HTTP_PROXY` ze
środowiska (standardowe zmienne, którymi Playwright/Puppeteer zwykle konfiguruje proxy przeglądarki)
albo użyj `--browser` w połączeniu z uruchomioną osobno instancją Chromium z jawną flagą
`--proxy-server=http://127.0.0.1:3128` przez `BROWSER_CDP_ENDPOINT`. W testach na ns341156 strona
docelowa była lokalna (`127.0.0.1`, serwowana przez `python3 -m http.server`), więc pośrednik nie był
potrzebny — do prawdziwej strony klienta w piaskownicy agenta Nexusa policz się z tym wymogiem
osobno. Tylko CPU. Limity `run_program`: 600 s domyślnie — z dużym zapasem, bo pojedyncza ekstrakcja
to ok. 13 s (sekcja 5), ale `--crawl`/`--sitemap` na wielu podstronach może zbliżyć się do limitu
przy dużej witrynie — ogranicz liczbę stron (`--crawl N` z rozsądnym N) w jednym wywołaniu.
Dodaj **zawsze `--no-sandbox`** w piaskownicy — Chromium bez własnego sandboksu jądra (typowe dla
kontenerów) inaczej odmawia startu.

## 4. Przegląd opcji istotnych w praktyce

**`dembrandt URL [ścieżki...] [opcje]`** — argumenty `ścieżki` dociągają i scalają tokeny z kilku
podstron tej samej domeny (`/cennik /dokumentacja`) w jeden, bogatszy zestaw. Ekstrakcja:
`--dark-mode`, `--mobile`, `--slow` (3× dłuższe limity czasu dla ciężkich SPA), `--crawl [N]`
(autodetekcja do N podstron przez linki DOM), `--sitemap` (odkrywanie przez `sitemap.xml` zamiast
linków). Eksport: `--json-only`, `--save-output`, `--dtcg` (format W3C Design Tokens), `--brand-guide`
(PDF), `--design-md`, `--tailwind [ścieżka]`, `--shadcn [ścieżka]`, `--html [ścieżka]` (samodzielny
raport HTML), `--screenshot ŚCIEŻKA`, `--raw-colors`. Analiza: `--wcag` (kontrast par kolorów
palety), `--compare BAZA.json` (porównanie dryfu — **kod wyjścia 1 przy wykrytym dryfie, 2 gdy
plik bazowy nieczytelny** — gotowa bramka CI/skryptu), `--approve` (zatwierdź bieżącą ekstrakcję
jako nową bazę). Sieć/uwierzytelnienie: `--cookie`, `--header`, `--user-agent`, `--locale`,
`--timezone`, `--screen-size`. Anty-detekcja: `--stealth` (spoofing, symulacja ruchu myszy — **„use
only when authorized”**, dosłowne zastrzeżenie w `--help`), `--no-sandbox`. Ogólne: `--color-format
{hex,rgb,oklch,lch,source}`, `--ai` (eksperymentalne przewidywanie koloru głównego modelem ML),
`--key` (klucz API do synchronizacji z kontem Dembrandt — niepotrzebny do lokalnej pracy).

**`python-brand-yml -c "kod"`** — biblioteka `brand_yml`: `Brand.from_yaml(plik)` (wczytanie +
pełna walidacja Pydantic — błędna struktura daje precyzyjny, czytelny komunikat, nie cichą
akceptację złych danych), `.meta`, `.color.palette`/`.color.to_dict()` (role kolorów rozwiązane do
konkretnych wartości), `.typography` (kroje, role tekstowe).

## 5. Przepisy krok po kroku (przetestowane na ns341156)

Strona testowa: lokalny plik HTML z paletą marki (`--kolor-podstawowy: #7c5cff` na tle `#0b0d14`),
przyciskiem z cieniem, kartą i typografią (Georgia + Arial), serwowany przez `python3 -m http.server
8899 --bind 127.0.0.1` na ns341156.

**1. Podstawowa ekstrakcja tokenów do JSON**
```
dembrandt http://127.0.0.1:8899/strona.html --json-only --no-sandbox > tokeny.json
```
Wynik próby: **12,8 s** (koszt uruchomienia przeglądarki i analizy DOM dominuje, nie sam rozmiar
strony), JSON z kluczami `colors, typography, spacing, borderRadius, shadows, components,
breakpoints, logo, favicons, frameworks...`. Kolory semantyczne rozpoznane **poprawnie**:
`background: rgb(11,13,20)` (dokładnie `#0b0d14` ze źródła), `text: rgb(232,230,240)`, `primary:
rgb(124,92,255)` (dokładnie `#7c5cff`). Dla koloru akcentu narzędzie **samo dopisało** wariant
`hover: "#694ed9"` — realnie wyliczoną, ciemniejszą wersję do stanu najechania, nie tylko to, co
dosłownie znalazło w CSS źródłowym (w moim CSS nie było reguły `:hover`).

**2. Eksport W3C Design Tokens (DTCG) razem z surowym JSON**
```
dembrandt http://127.0.0.1:8899/strona.html --dtcg --save-output --no-sandbox
```
Wynik próby: **12,8 s**, dwa pliki w `output/127.0.0.1/`: znacznik czasu `...json` (pełna ekstrakcja)
i `...tokens.json` (format DTCG). Log narzędzia dodatkowo wypisuje czytelne drzewo komponentu
(przycisk: `bg`, `text`, `padding: 12px 24px`, `radius: 8px`, `shadow: rgba(124,92,255,0.4) 0px 4px
12px 0px`) — gotowe do szybkiego przeglądu bez otwierania pliku.

**3. Eksport Tailwind v4 `@theme`**
```
dembrandt http://127.0.0.1:8899/strona.html --tailwind --no-sandbox
```
Wynik próby: **13,0 s**, plik `output/127.0.0.1/theme.css` z jawnym komentarzem: *„Observed values
only... This is a draft to check, not a source of truth”* — narzędzie **świadomie nie zgaduje**
brakujących odcieni skali (np. `primary-100`…`primary-900`), tylko zapisuje to, co faktycznie
zmierzyło (`--color-background: #0b0d14; --color-text: #e8e6f0; --color-primary: #7c5cff;`),
uczciwe podejście do automatycznej ekstrakcji zamiast fabrykowania pełnej skali z jednego odcienia.

**4. Eksport motywu shadcn/ui z jawnym raportem pokrycia**
```
dembrandt http://127.0.0.1:8899/strona.html --shadcn --no-sandbox
```
Wynik próby: **13,8 s**, plik `shadcn.css` z komentarzem *„4 of 18 slots were observed”* i **listą
z nazwy**, które sloty (np. `card`, `popover`, `destructive`, `border`) nie zostały wykryte na
stronie i pozostają na wartościach domyślnych shadcn — kluczowa różnica względem narzędzi, które po
cichu wypełniają brakujące dane zgadywaniem; tu agent od razu wie, co trzeba dokończyć ręcznie.
Kolory zapisane w `oklch()` (np. `--primary: oklch(59.9049% 0.22994 286.205);`).

**5. Raport DESIGN.md do szybkiego przeglądu przez człowieka**
```
dembrandt http://127.0.0.1:8899/strona.html --design-md --no-sandbox
```
Wynik próby: **13,9 s**, plik Markdown z YAML-podobnym podsumowaniem: role kolorów, do trzech stylów
tekstu (`text-1`/`text-2`/`text-3` z rodziną, rozmiarem, wagą), pełna skala odstępów z realnie
zmierzonymi wartościami (`base: 4px` … `xxl: 32,16px`) — gotowy do wklejenia w dokumentację projektu
bez dalszej obróbki.

**6. Zrzut ekranu widoku razem z ekstrakcją**
```
dembrandt http://127.0.0.1:8899/strona.html --screenshot podglad.png --no-sandbox
```
Wynik próby: **12,8 s**, plik `podglad.png` (21 090 B) — podgląd widoku (nie pełnej strony, zgodnie z
opisem flagi) do szybkiej wizualnej weryfikacji, że narzędzie renderowało to, co zamierzone, obok
wyciągniętych tokenów.

**7. Wykrywanie dryfu — brak zmian względem zapisanej bazy**
```
dembrandt http://127.0.0.1:8899/strona.html --json-only --no-sandbox > baza.json
dembrandt http://127.0.0.1:8899/strona.html --compare baza.json --no-sandbox
```
Wynik próby: `⟂ Drift vs baza.json (local): stable 0 — 0 changed, 0 added, 0 removed`, **kod wyjścia
0**. Gotowa bramka do automatycznego, okresowego sprawdzania „czy strona klienta wygląda tak samo
jak wtedy, gdy zatwierdziliśmy jej identyfikację”.

**8. Wykrywanie dryfu — realna, wykryta zmiana koloru**
```bash
sed -i 's/#7c5cff/#ff0000/' strona.html   # zmiana koloru przycisku z fioletu na czerwień
dembrandt http://127.0.0.1:8899/strona.html --compare baza.json --no-sandbox
```
Wynik próby: `⟂ Drift vs baza.json (local): drift 36 (threshold 10) — 1 changed, 1 added, 1 removed`,
**kod wyjścia 1** — narzędzie poprawnie wykryło zmianę koloru akcentu, przekroczenie domyślnego progu
dryfu (36 > 10) i zwróciło niezerowy kod wyjścia, gotowy do wpięcia w automatyczny monitoring
(`if ! dembrandt ... --compare baza.json; then powiadom_zespol; fi`).

**9. Zatwierdzenie nowej bazy po świadomej zmianie**
```
dembrandt http://127.0.0.1:8899/strona.html --compare baza.json --approve --no-sandbox
```
Wynik próby: `✓ Baseline accepted (--approve): baza.json` — plik bazowy nadpisany bieżącą
ekstrakcją; **kolejne** porównanie z tym samym plikiem bazowym natychmiast wraca do `stable 0`, kod
wyjścia 0 (potwierdzone bezpośrednio kolejnym wywołaniem) — cykl „wykryj zmianę → zaakceptuj jako
nowy standard” zamknięty jednym poleceniem, bez ręcznej edycji pliku bazowego.

**10. Notacja koloru OKLCh zamiast HEX/RGB**
```
dembrandt http://127.0.0.1:8899/strona.html --json-only --color-format oklch --no-sandbox
```
Wynik próby: kolory w wyjściu tekstowym/JSON w formie `oklch(62.7955% 0.25768 29.234)` zamiast hex —
przydatne, gdy docelowy system tokenów (np. Tailwind v4, gdzie OKLCh jest domyślną przestrzenią) ma
od razu dostać wartości w oczekiwanej notacji bez osobnej konwersji `pastel format oklch` (skill
`narzedzia-koloru-i-tekstur`).

**11. Serwer MCP — poprawny uścisk dłoni (handshake) i lista narzędzi**
```bash
printf '%s\n' \
  '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2024-11-05","capabilities":{},"clientInfo":{"name":"test","version":"1.0"}}}' \
  '{"jsonrpc":"2.0","method":"notifications/initialized"}' \
  '{"jsonrpc":"2.0","id":2,"method":"tools/list"}' \
| timeout 8 dembrandt-mcp
```
Wynik próby: poprawna odpowiedź `initialize` — `{"result":{"protocolVersion":"2024-11-05",
"capabilities":{"tools":{"listChanged":true}},"serverInfo":{"name":"dembrandt","version":"0.36.0"}},
...}`, potem `tools/list` zwraca m.in. narzędzie **`get_design_tokens`** z bardzo szczegółowym
opisem: domyślnie działa **asynchronicznie** (zwraca `job_id` do odpytania przez `get_job_status`,
zamiast blokować na czas ekstrakcji — od 15 do 40+ s dla jednej strony), z opcją `sync: true` do
pracy blokującej. Towarzyszące narzędzia widoczne w schemacie: `compute_drift`, `get_findings`,
`export_dtcg`, `generate_design_md`, `render_report` — cały ten sam zestaw funkcji CLI dostępny
programowo dla agenta jako osobne wywołania narzędzi MCP, operujące na tym samym `job_id` zamiast
każdorazowego ponownego przesyłania adresu URL.

**12. Uruchomienie i bezpieczne zakończenie serwera MCP bez wejścia**
```
timeout 8 dembrandt-mcp </dev/null
```
Wynik próby: proces uruchamia się i **kończy natychmiast bez żadnego wyjścia** na EOF ze stdin — brak
banera powitalnego, brak logu startowego (typowe dla serwerów MCP przez stdio: cała komunikacja to
wyłącznie komunikaty JSON-RPC, zero „szumu” tekstowego, który mógłby zmylić parser komunikatów po
stronie klienta). Bezpieczny sposób sprawdzenia „czy binarka w ogóle się uruchamia” przed
podłączeniem go jako prawdziwego narzędzia MCP agenta.

**13. Analiza kontrastu WCAG wbudowana w paletę**
```
dembrandt http://127.0.0.1:8899/strona.html --wcag --json-only --no-sandbox > tokeny_wcag.json
```
Wynik próby: JSON zyskuje klucz najwyższego poziomu **`wcag`**, a dodatkowo **każdy kolor palety**
dostaje pole `contrastAgainst` z konkretnymi parami i wynikiem — na przykładzie strony ze zmienionym
kolorem akcentu na czerwień: `{"bg": "#0b0d14", "ratio": 4.85, "aa": true}` (kontrast z ciemnym tłem
przechodzi AA) i `{"bg": "#ffffff", "ratio": 4, "aa": false}` (ten sam czerwony na białym tle **nie
przechodzi** AA, wymagany próg to 4,5:1 dla zwykłego tekstu). Gotowa, automatyczna bramka
dostępności palety bez osobnego wywoływania `pa11y`/`axe` na całej stronie, gdy interesuje wyłącznie
sama kontrastowość zestawu kolorów marki.

**14. `python-brand-yml` — poprawny odczyt pliku marki**
```python
from brand_yml import Brand
b = Brand.from_yaml('_brand.yml')
print(b.meta.name, b.color.palette, b.color.to_dict().get('primary'), b.typography.base)
```
Wynik próby (uruchomione przez `python-brand-yml -c "..."`): `nazwa: full='Danaco'`, `paleta:
{'fiolet': '#7c5cff', 'granat': '#0b0d14'}`, `primary hex realny: #7c5cff` (rola `primary`
poprawnie rozwiązana z nazwy koloru palety `fiolet` na jej wartość hex przez `.color.to_dict()`),
`typografia base: family='Inter' size='1rem'`. Walidacja Pydantic potwierdza spójność całego pliku
przy wczytaniu — brak literówki w nazwie roli koloru (np. odwołanie do nieistniejącego klucza
palety) zostałoby wychwycone tu, a nie dopiero przy próbie użycia w dalszym kodzie.

**15. Pułapka potwierdzona testem — ścisła walidacja struktury `typography.fonts`**
```yaml
typography:
  fonts:
    - family: Satoshi
      source: file
      files: [Satoshi-Regular.otf]   # błąd: musi być obiekt, nie sam tekst
```
Wynik próby: `Brand.from_yaml(...)` kończy się `pydantic_core._pydantic_core.ValidationError: 1
validation error for Brand — typography.fonts.0.file.files.0 — Input should be a valid dictionary or
instance of BrandTypographyFontFilesPath [type=model_type, input_value='Satoshi-Regular.otf', ...]`.
Format `_brand.yml` dla czcionek typu `file` wymaga **struktury obiektowej** wokół każdej ścieżki
pliku (para właściwość/wartość, nie goły ciąg znaków) — dokładna specyfikacja jest w dokumentacji
standardu (brand.posit.co), nie da się jej bezpiecznie zgadnąć z przykładów kolorów. Prostszy,
przetestowany wariant działający od razu: `source: google` z samą nazwą rodziny (przepis 14) zamiast
`source: file` z lokalnymi plikami, gdy krój jest dostępny w Google Fonts.

## 6. Jakość studyjna, wydajność, limity, pułapki

- **Poziom studyjny**: traktuj eksport `dembrandt` (zwłaszcza Tailwind/shadcn) jako **szkic do
  weryfikacji, nie gotowy system** — narzędzie samo to zaznacza wprost w komentarzach plików
  wynikowych (przepisy 3–4): pokrycie zależy od tego, co faktycznie wystąpiło na przeanalizowanej
  stronie/podstronach. Do pełnego systemu projektowego dociągnij więcej podstron (`--crawl`/
  `--sitemap`) zamiast polegać na jednej stronie głównej.
- **Wydajność zmierzona**: pojedyncza ekstrakcja to stabilnie **ok. 12,8–13,9 s** niezależnie od
  formatu eksportu (dominuje czas uruchomienia przeglądarki i renderu, nie zapis pliku) — dla
  wielostronicowego `--crawl N` licz z czasem w przybliżeniu proporcjonalnym do N, z zapasem do
  limitu 600 s dla rozsądnego N (kilkanaście podstron).
- **Pułapka potwierdzona testem: `dembrandt-mcp` konsumuje stdin skryptu, w którym jest wywołany
  bez przekierowania** (sekcja 2) — najpoważniejsza pułapka tej paczki, bo objawia się **ciszą**
  (reszta skryptu po prostu się nie wykonuje), nie błędem.
- **Pułapka: nie miesz stdout i stderr przy `--json-only`** — narzędzie wypisuje pasek postępu/drzewo
  podsumowania na inny strumień niż czysty JSON; przekierowanie `> plik.json 2>&1` (oba strumienie
  naraz) **zepsuje plik JSON** (potwierdzone: taka pomyłka w tej sesji testowej dała
  `JSONDecodeError: Expecting value` przy próbie odczytu) — zawsze `> plik.json 2>log.txt` (osobno)
  albo `2>/dev/null`, jeśli log nie jest potrzebny.
- **Obserwacja z sesji testowej — jedno wywołanie utknęło na kilka minut**: przy jednej z powtórek
  `--wcag` proces `dembrandt` nieoczekiwanie uruchomił w tle `playwright install chromium` (próbę
  instalacji przeglądarki), mimo że wcześniejsze wywołania na tym samym serwerze przebiegały bez
  tego kroku w ok. 13 s. Powtórzenie tego samego polecenia chwilę później (przepis 13) zakończyło
  się poprawnie w typowym czasie — przyczyna nie została jednoznacznie ustalona (prawdopodobnie
  chwilowa kolizja o współdzielony katalog przeglądarek `/danaco-nexus/danaco-programs/web/dembrandt/
  przegladarki` przy równoległej pracy innych autorów na tym samym serwerze). **Zawsze owijaj
  wywołania `dembrandt` w `timeout`** (np. 60–120 s) w skrypcie wsadowym, żeby pojedyncze,
  nietypowe zawieszenie nie zablokowało całego zadania bez limitu.
- **Limit**: `--ai` (przewidywanie koloru głównego modelem ML) to funkcja **eksperymentalna** wg
  własnego opisu narzędzia — nie testowana w tej sesji, traktuj wynik z ostrożnością i zawsze
  porównaj z kolorem wykrytym metodą standardową (bez `--ai`).
- **Limit/ostrzeżenie**: `--stealth` (anty-detekcja, spoofing przeglądarki) ma w `--help` dosłowne
  zastrzeżenie **„use only when authorized”** — używaj wyłącznie na stronach, do których masz
  wyraźną zgodę klienta na taki rodzaj automatycznego dostępu; nie jest to domyślne, neutralne
  ustawienie do zwykłego audytu własnej/klienckiej strony.
- **Limit `python-brand-yml`**: struktura `_brand.yml` jest **ściśle typowana** (Pydantic) — błąd
  struktury (np. podanie samej nazwy pliku czcionki jako tekstu zamiast wymaganego obiektu ze
  ścieżką) kończy się precyzyjnym, ale technicznym komunikatem walidacji, nie cichym pominięciem
  błędnego pola; czytaj pełną specyfikację formatu `_brand.yml` (brand.posit.co) przy pierwszym
  kontakcie z sekcją `typography`, nie zgaduj struktury z przykładów kolorów.

## 7. Łączenie z innymi programami i weryfikacja wyniku

**Łańcuch audytu identyfikacji strony klienta przed redesignem**: `dembrandt --crawl 5 --design-md
--screenshot` (ekstrakcja + podgląd + raport czytelny dla człowieka) → przegląd `DESIGN.md` przez
zespół → `python-brand-yml`/ręczna redakcja `_brand.yml` jako nowe, docelowe źródło prawdy →
`pastel`/`python-kolor` (skill `narzedzia-koloru-i-tekstur`) do dopracowania palety.

**Łańcuch monitoringu identyfikacji w czasie**: `dembrandt --json-only > baza.json` (raz, po
akceptacji wyglądu) → okresowe (np. cotygodniowe) `dembrandt --compare baza.json` jako zadanie
zaplanowane → alarm przy niezerowym kodzie wyjścia → ręczna decyzja `--approve` (świadoma zmiana) albo
przywrócenie poprzedniego wyglądu strony (niezamierzony dryf, np. po wdrożeniu przez inny zespół).

**Łańcuch podłączenia jako narzędzia agenta**: `dembrandt-mcp` (serwer stdio, przepis 11) →
konfiguracja klienta MCP agenta Nexusa wskazująca na tę komendę → agent wywołuje `get_design_tokens`
asynchronicznie, odpytuje `get_job_status`, dociąga `export_dtcg`/`generate_design_md` na tym samym
`job_id` bez ponownej, kosztownej ekstrakcji.

**Weryfikacja wyniku bez GUI**:
- `python3 -m json.tool tokeny.json > /dev/null` — szybka kontrola poprawności składniowej JSON
  (wychwyci pomyłkę z pułapki „stdout+stderr pomieszane”, sekcja 6).
- Porównanie wykrytych wartości hex z tymi wpisanymi ręcznie w CSS źródłowym strony (przepis 1) —
  najprostsza kontrola trafności ekstrakcji na znanym materiale testowym.
- `--compare` (przepisy 7–9) jako wbudowany, ilościowy mechanizm weryfikacji zamiast ręcznego
  porównywania dwóch plików JSON.
- Otwarcie `podglad.png` (przepis 6) — kontrola, że przeglądarka faktycznie wyrenderowała stronę
  (nie pustą/błędną), zanim zaufa się wyciągniętym z niej tokenom.

## 8. Licencja

- **dembrandt**/**dembrandt-mcp**: narzędzie komercyjne z płatnym poziomem synchronizacji do konta
  (flaga `--key`/zmienna `DEMBRANDT_KEY`), ale **pełna ekstrakcja lokalna i wszystkie formaty
  eksportu w tej sesji testowej działały bez żadnego klucza** — funkcja płatna dotyczy wyłącznie
  zapisu wyników na koncie usługi w chmurze, nie samej ekstrakcji/eksportu lokalnego. Sprawdź
  aktualny regulamin licencyjny narzędzia przed użyciem w projekcie komercyjnym na dużą skalę
  (dokładne warunki poza tym skillem — zależą od bieżącej polityki dostawcy, nie licencji
  otwartoźródłowej).
- **python-brand-yml** (biblioteka `brand_yml`, projekt Posit/RStudio): licencja **MIT** — wolne
  użycie komercyjne, sam standard `_brand.yml` jest otwartą specyfikacją bez ograniczeń użycia.
