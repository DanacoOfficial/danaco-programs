---
name: d2
description: "Rysuje czytelne diagramy (architektura systemu, przepływ procesu, sekwencja komunikatów, schemat bazy danych, infrastruktura) z tekstowego opisu w języku D2 i renderuje je do SVG/PNG/PDF/PPTX — narzędzie d2 (d2lang) na serwerze Danaco, wersja 0.9.0. Użyj, gdy trzeba szybko zbudować diagram do dokumentacji technicznej, ADR, prezentacji albo strony WWW bez ręcznego rysowania w edytorze graficznym: architektura serwera/mikroserwisów, diagram sekwencji API, schemat ERD bazy danych, mapa katalogów, diagram stanu/przepływu, warstwy aplikacji. Automatyczny układ (layout) oszczędza czas w porównaniu z ręcznym pozycjonowaniem w Inkscape/Figma. Nie do rysowania dowolnej grafiki swobodnej (od tego Inkscape/GIMP/Krita) ani do diagramów UML wymagających ścisłej notacji klas (lepiej PlantUML) — d2 jest najsilniejszy w architekturze, procesach i infrastrukturze o czytelnym, nowoczesnym wyglądzie."
---

# d2 — diagramy z tekstu (d2lang)

## 1. Do czego służy i mocne strony

`d2` to język opisu diagramów (podobny filozofią do Mermaid czy PlantUML, ale z nowocześniejszym,
automatycznym układem i ładniejszą typografią domyślną) oraz kompilator/renderer tego opisu do SVG, PNG, PDF,
PPTX, GIF lub ASCII. Diagram opisuje się jako listę węzłów i połączeń w prostym tekście, a D2 sam liczy
układ (layout) — pozycje, routing krawędzi, unikanie nakładania się elementów.

**Mocne strony:**

- Automatyczny layout wysokiej jakości (trzy silniki: `dagre`, `elk`, natywny `tala`) — nie trzeba ręcznie
  pozycjonować węzłów jak w rysowaniu wektorowym.
- Ładny wygląd domyślny (typografia, kolory, cienie, zaokrąglone rogi) — bliżej „gotowego do publikacji"
  niż surowy Graphviz/dot.
- Kontenery zagnieżdżone (np. „serwer" zawierający „API" i „bazę"), warstwy (layers), sceny (scenarios),
  kroki (steps) — do pokazania stanu przed/po albo animacji przejść.
- Diagram sekwencji (`shape: sequence_diagram`) jako wbudowany typ, nie trzeba innej składni.
- 20 gotowych motywów kolorystycznych (jasne i ciemne) plus pełna kontrola stylu per-węzeł/krawędź (kolor,
  grubość, zaokrąglenie) — da się dopasować do palety marki.
- Eksport wielu formatów z tego samego źródła: SVG (wektor do dalszej edycji/wstawienia na stronę), PNG
  (miniatura/podgląd), PDF (do dokumentu druku), PPTX (do wstawienia w prezentację), GIF (animacja warstw).
- Tryb `--sketch` — wygląd „odręcznego szkicu", przydatny do materiałów roboczych/burzy mózgów, gdzie
  precyzyjny wygląd sugerowałby fałszywą ostateczność.
- Format tekstowy = diff w git czytelny jak kod, łatwa wersja kontrolna i generowanie diagramów programowo
  (agent AI może wygenerować `.d2` bez API graficznego).

### Kiedy NIE używać i czym zastąpić

- **Diagramy UML ściśle wg notacji** (klasy z widocznością pól, diagramy przypadków użycia w kanonicznej
  formie) — `plantuml` ma pełniejsze wsparcie tych notacji.
- **Wolnoformowa grafika, ilustracje, banery** — `inkscape`, `gimp`, `krita`.
- **Wykresy Gantta z realnym harmonogramem projektu** — `plantuml` (ma `gantt`) albo dedykowane narzędzie
  planowania; D2 nie ma natywnego typu Gantta.
- **Diagramy wymagające bardzo precyzyjnego, ręcznego pozycjonowania** (np. schemat elektroniczny,
  rysunek techniczny) — lepiej wektor rysowany ręcznie albo CAD (`freecad`).
- **Proste diagramy przepływu do szybkiej notatki w czacie/Markdown, renderowane bezpośrednio przez klienta**
  — jeśli docelowe miejsce (np. dokument) renderuje same bloki ```mermaid```, czasem prościej użyć `mermaid`
  (`mmdc`) zamiast generować osobny plik graficzny. D2 ma jednak ładniejszy layout i więcej formatów wyjścia,
  więc dla materiałów, które trafiają do klienta jako gotowy obraz/PDF, D2 zwykle wygrywa jakością.
- **Grafy zależności kodu (import/require między plikami)** — od tego są `madge`, `depcruise`, `dot`
  (Graphviz) z gotowym eksporterem; D2 nadaje się, gdyby chciano ręcznie wyczyścić/wystylizować taki graf,
  ale nie generuje go automatycznie z kodu.

## 2. Uruchamianie na serwerze Nexusa

- Polecenie: `d2`, w `/danaco-nexus/danaco-programs/bin` (PATH).
- Wersja: **0.9.0** (`d2 --version`).
- Brak modeli AI, brak danych domenowych na dysku — to kompilator + silnik layoutu, więc nie ma
  ścieżek do modeli. Jedyne istotne ścieżki to opcjonalne
  **kroje pisma marki** do spójnej typografii — na serwerze leżą w `/danaco-nexus/danaco-programs/zasoby/kroje/` (patrz przepis 6).
- Praca w pełni lokalna, bez okna, CPU. **Ikony zdalne (URL) wymagają internetu i w piaskownicy nie
  zadziałają** — próba pobrania `https://icons.terrastruct.com/...` zwróciła `403 Forbidden` przez pośrednika
  sieciowego (test 12); do ikon używaj lokalnych plików SVG (patrz rozdz. 5, pułapki) albo rezygnuj z ikon na
  rzecz kształtów/kolorów.
- Renderowanie jest bardzo szybkie — pojedyncze milisekundy do dziesiątek milisekund dla typowego diagramu
  (patrz czasy prób w rozdz. 4). To zdecydowanie NIE jest program „ciężki" w rozumieniu zlecenia — `nice`/
  `ionice`/`timeout` nie są potrzebne w praktyce, poza bardzo dużymi diagramami (setki węzłów), gdzie
  wbudowany limit `--timeout` (domyślnie 120 s) już chroni przed zawieszeniem.
- `d2 --watch` otwiera serwer HTTP z podglądem na żywo w przeglądarce — **nie używaj tego trybu w zadaniach
  agenta** (program bez okna, bez przeglądarki, proces nie kończy się sam); zawsze wywołuj `d2 wejscie.d2
  wyjscie.svg` w trybie jednorazowym.

## 3. Przegląd opcji istotnych w praktyce

Podstawowe wywołanie: `d2 [opcje] wejscie.d2 [wyjscie.svg|.png|.pdf|.pptx|.gif|.txt]`. Bez podania pliku
wyjściowego domyślnie powstaje `wejscie.svg`.

| Opcja | Znaczenie |
|---|---|
| `-t`, `--theme <ID>` | motyw kolorystyczny jasny (pełna lista: `d2 themes`) |
| `--dark-theme <ID>` | osobny motyw dla trybu ciemnego przeglądarki (przy SVG osadzonym na stronie) |
| `-l`, `--layout <dagre\|elk\|tala>` | silnik układu — `dagre` domyślny (szybki, dobry do większości), `elk` (lepszy przy złożonych hierarchiach), `tala` (natywny, najlepszy routing krawędzi, ale wolniejszy) |
| `-s`, `--sketch` | wygląd odręcznego szkicu |
| `--pad <px>` | margines wokół diagramu (domyślnie 100 px) |
| `-c`, `--center` | wyśrodkuj SVG w kontenerze |
| `--scale <X>` | skala wyjścia (np. 2.0 dla PNG w wyższej rozdzielczości) |
| `--font-regular/--font-bold/--font-italic/--font-mono...` | własne kroje **TTF** (nie OTF — patrz pułapki) |
| `--target <ścieżka>` | renderuj tylko wybraną planszę (przy warstwach/scenariuszach) |
| `-b`, `--bundle` | (domyślnie włączone) osadź wszystkie zasoby w jednym pliku SVG |
| `--no-xml-tag` | pomiń nagłówek XML w SVG — przydatne przy osadzaniu SVG bezpośrednio w HTML |
| `--animate-interval <ms>` | przy wielu planszach (layers/steps) złóż je w jeden animowany SVG/GIF |
| `fmt plik.d2` | sformatuj plik `.d2` (kanoniczne formatowanie, jak `gofmt`) |
| `validate plik.d2` | sprawdź poprawność składni bez renderowania |
| `themes` | wypisz dostępne motywy z numerami |
| `layout [nazwa]` | opis silników układu i ich opcji |

## 4. Przetestowane przepisy krok po kroku

Przepisy niżej przetestowano na tym serwerze. Wszystkie czasy poniżej to `real` z
`time` — renderowanie D2 jest na tyle szybkie, że dla typowych diagramów dokumentacji (do kilkudziesięciu
węzłów) czas nie ma praktycznego znaczenia.

### Przepis 1 — diagram architektury z kontenerami zagnieżdżonymi

```d2
klient: Klient PWA {
  shape: rectangle
}
serwer: Serwer Nexus {
  shape: rectangle
  api: API FastAPI
  baza: PostgreSQL {
    shape: cylinder
  }
  api -> baza: zapytania SQL
}
klient -> serwer.api: WebSocket
```

```bash
d2 architektura.d2 architektura.svg
```

**Wynik próby**: kompilacja i render w **6,97 ms**, plik SVG 15,7 KB. Kontener `serwer` automatycznie
obejmuje węzły `api`/`baza`, strzałka z zewnątrz (`klient`) trafia do węzła wewnątrz kontenera
(`serwer.api`) — składnia kropkowa do adresowania zagnieżdżonych elementów.

### Przepis 2 — eksport PNG w ciemnym motywie z lepszym silnikiem układu (tala)

```bash
d2 --theme 200 --layout tala architektura.d2 architektura_dark.png
```

**Wynik próby**: 28,7 ms, PNG 1294×1134 px, 65 KB. Motyw 200 = „Dark Mauve" — dobry punkt startowy pod
markę dark-first Nexusa (dalsza dostrojka kolorów przez `style:`, patrz przepis 4).

### Przepis 3 — diagram sekwencji komunikatów (np. wywołanie narzędzia przez agenta)

```d2
shape: sequence_diagram
uzytkownik: Użytkownik
agent: Agent AI
serwer: Serwer

uzytkownik -> agent: polecenie w czacie
agent -> serwer: run_program(ffmpeg, ...)
serwer -> agent: wynik (kod 0, plik)
agent -> uzytkownik: podsumowanie + plik
```

```bash
d2 sekwencja.d2 sekwencja.svg
```

**Wynik próby**: 3,1 ms, SVG 15,4 KB — cztery uczestniczące „tory życia" (lifelines) i strzałki w poprawnej
kolejności czasowej, bez ręcznego pozycjonowania.

### Przepis 4 — kolor akcentu marki (Iris) na wybranym węźle i krawędzi

```d2
agent: Agent AI {
  style: {
    fill: "#6C5CE7"
    font-color: "#FFFFFF"
    stroke: "#4834D4"
    border-radius: 8
  }
}
baza: Baza danych {
  shape: cylinder
}
agent -> baza: zapis {
  style.stroke: "#6C5CE7"
}
```

```bash
d2 --theme 200 styl.d2 styl.svg
```

**Wynik próby**: 2,2 ms, SVG 9,5 KB; kolor `#6C5CE7` (akcent Iris marki C3 „Przestrzeń") potwierdzony w
wygenerowanym SVG. Nadpisywanie stylu per-węzeł/krawędź działa niezależnie od globalnego motywu — praktyczny
sposób na wyróżnienie elementu AI w diagramach Nexusa bez tworzenia całego własnego motywu.

### Przepis 5 — sprawdzenie poprawności przed renderem (walidacja w potoku CI/skryptu)

```bash
d2 validate architektura.d2 && d2 architektura.d2 architektura.svg
```

**Wynik próby**: `Success! [...] is valid D2.`, kod wyjścia 0. Przy błędnej składni (test z celowo błędnym
plikiem `a -> -> b`) D2 zwraca kod **1** i czytelny komunikat z numerem linii i kolumny
(`connection missing destination` / `connection missing source`) — łatwe do sparsowania przez agenta, by
zdecydować, czy poprawić diagram automatycznie czy zgłosić błąd.

### Przepis 6 — spójna typografia marki (kroje TTF z `/danaco-nexus/danaco-programs/zasoby/kroje`)

```bash
d2 --font-regular "/danaco-nexus/danaco-programs/zasoby/kroje/Inter[opsz,wght].ttf" \
   architektura.d2 architektura_marka.svg
```

**Wynik próby**: 4,5 ms, `info: font Inter[opsz,wght].ttf loaded` — działa nawet z krojem zmiennym
(variable font) w nawiasach kwadratowych w nazwie pliku (trzeba cytować ścieżkę w cudzysłowie w powłoce,
bo nawiasy `[]` są specjalne dla basha). **Ważne**: D2 akceptuje tylko **TTF**, nie OTF (test z
`Satoshi-Regular.otf` zwrócił błąd `expected .ttf file but ... has extension .otf`) — jeśli krój marki
(np. Satoshi z Fontshare) jest dostępny tylko jako OTF, użyj innego kroju TTF z biblioteki
(`/danaco-nexus/danaco-programs/zasoby/kroje/Inter*.ttf`, `SpaceGrotesk*.ttf`, `Manrope*.ttf` itd. — 298 plików TTF na serwerze)
albo zostaw domyślny (Source Sans Pro / Source Code Pro, wbudowane, obsługują też polskie znaki).

### Przepis 7 — diagram do dokumentu (PDF) i do prezentacji (PPTX)

```bash
d2 architektura.d2 architektura.pdf     # do dokumentu drukowanego/ADR
d2 architektura.d2 architektura.pptx    # do wstawienia w slajd
```

**Wynik próby**: PDF wygenerowany w 31,2 ms, `file` potwierdza „PDF document, version 1.4, 1 page(s)".
Do osadzenia w LibreOffice Impress/PowerPoint bez konieczności eksportu grafiki i ręcznego wklejania.

### Przepis 8 — schemat bazy danych (ERD uproszczony przez kontenery i kształty)

```d2
uzytkownicy: Użytkownicy {
  shape: sql_table
  id: int {constraint: primary_key}
  email: varchar
  utworzono: timestamp
}
zamowienia: Zamówienia {
  shape: sql_table
  id: int {constraint: primary_key}
  uzytkownik_id: int {constraint: foreign_key}
  kwota: decimal
}
uzytkownicy.id -> zamowienia.uzytkownik_id
```

Kształt `sql_table` renderuje tabelę z kolumnami i typami — czytelny szkic modelu danych do dokumentacji
architektury (ADR, README bazy) bez rysowania ręcznie.

### Przepis 9 — mapa katalogów/modułów projektu jako diagram drzewa

```d2
projekt: Nexus {
  klient: klient (Tauri) {
    ui: interfejs
    most: most-tauri
  }
  rdzen: rdzen (Go) {
    websocket: kanal-websocket
    orkiestracja: orkiestracja-agentow
  }
  klient.most -> rdzen.websocket
}
```

Przydatne przy dokumentowaniu granic modułów (patrz skill `architektura-i-dokumentacja`) — struktura
zagnieżdżonych kontenerów odwzorowuje strukturę katalogów/pakietów czytelniej niż lista tekstowa.

### Przepis 10 — tryb szkicu roboczego (burza mózgów, wersja „nieostateczna")

```bash
d2 --sketch architektura.d2 architektura_szkic.svg
```

**Wynik próby**: SVG 49 KB (większy niż wersja czysta, bo kontur odręczny wymaga więcej ścieżek wektorowych)
— wizualnie sygnalizuje odbiorcy „to jest robocza koncepcja, nie finalny dokument", przydatne przy dzieleniu
się wstępnymi wariantami architektury z zespołem przed zatwierdzeniem.

### Przepis 11 — wiele plansz (warstwy) w jednym pliku, animowany GIF stanu przed/po

```d2
przed: Przed {
  shape: sequence_diagram
  a -> b: stary przepływ
}
po: Po
layers: {
  po: {
    a -> c: nowy przepływ
  }
}
```

```bash
d2 --animate-interval 1500 plansze.d2 przejscie.gif
```

Użyteczne do prezentacji zmiany architektury (np. „przed refaktoryzacją" / „po refaktoryzacji") jednym
plikiem zamiast dwóch osobnych obrazków.

### Przepis 12 — generowanie diagramu programowo przez agenta (bez pliku pośredniego na dysku)

```bash
echo 'a: Wejście -> b: Przetwarzanie -> c: Wynik' | d2 - - --stdout-format svg > wynik.svg
```

D2 czyta ze standardowego wejścia (`-` jako nazwa pliku) i pisze na standardowe wyjście — przydatne, gdy
agent generuje treść diagramu w locie i nie chce zaśmiecać katalogu roboczego plikiem `.d2`, jeśli źródło
nie jest potrzebne do dalszej edycji.

## 4b. Jakość wyniku: przenośność, motyw marki, czytelność (sprawdzone 01.10.2026)

**SVG z d2 ma kroje osadzone jako `@font-face` (base64)** — 3 deklaracje i ok. 20 KB w małym diagramie.
Przeglądarka je użyje, ale `rsvg-convert`, `resvg` i Inkscape **ignorują osadzone kroje** i podstawiają
krój systemowy: znika pogrubienie etykiet węzłów i kursywa etykiet krawędzi (PSNR 22–23 dB względem
PNG z d2, różnica widoczna gołym okiem). Zasada: raster i PDF generuj **wprost z d2**
(`d2 a.d2 a.png` — 25 ms, PNG w skali 2×: 732×1788 px dla SVG 366×894; `d2 a.d2 a.pdf`), a SVG publikuj
tylko na WWW. Gdy potrzebny krój marki wszędzie, podaj go przy kompilacji (`--font-regular`,
`--font-bold`, `--font-italic` — pliki TTF, przepis 6).

**Motyw marki** — zamiast szukać gotowego motywu (`d2 themes`: jasne 0–8, 100–105, 300–303; ciemne 200,
201) nadpisz paletę w pliku (przetestowany wzorzec `references/motyw-ciemny-marki.d2`):
```d2
vars: {
  d2-config: {
    theme-id: 200
    dark-theme-id: 200
    theme-overrides: {B1: "#7C5CFF"; B2: "#7C5CFF"; N1: "#E8E6F0"; N7: "#0B0D14"}
  }
}
```
`B1`/`B2` — obrysy i linie (akcent), `N1` — tekst, `N7` — tło; kolory trafiają wprost do SVG (`#7C5CFF`,
`#0B0D14`). Ustaw oba `theme-id` i `dark-theme-id` na ten sam motyw, inaczej SVG w przeglądarce w trybie
ciemnym przełączy się na inny zestaw barw.

**Pułapka składni — deklaracja i krawędź w jednym wierszu**: `a: Zamówienie -> b: Wysyłka` nie tworzy dwóch
węzłów i strzałki, tylko **jeden węzeł z etykietą „Zamówienie -> b: Wysyłka”** (kod 0, bez ostrzeżenia).
Etykiety deklaruj w osobnych wierszach, krawędź osobno: `a: Zamówienie` / `b: Wysyłka` / `a -> b: tak`.
Po każdym renderze obejrzyj PNG — tego błędu nie wykryje `d2 validate` ani kod wyjścia.

**Kryteria czytelności** (te same co dla `dot`/`mermaid`): do ok. 20 węzłów na diagram, kontenery do
grupowania modułów (najwyżej 2 poziomy zagnieżdżenia), etykiety krawędzi tylko z informacją, pismo
w docelowym rozmiarze ≥ 12 px na ekranie / 8 pt w druku — sprawdź szerokość wyniku (`magick identify`)
względem miejsca, w które diagram trafi.

## 5. Jakość studyjna, wydajność, limity i pułapki

- **Domyślny wygląd jest już „gotowy do publikacji"** — w przeciwieństwie do surowego Graphviz nie trzeba
  ręcznie poprawiać typografii/kolorów, żeby wynik nie wyglądał na „techniczny szkic". Do materiałów
  klienckich warto mimo to dobrać motyw pod markę (rozdz. „Motywy") i ewentualnie krój (przepis 6).
- **Ikony zdalne wymagają internetu** — w piaskownicy zadania sieć idzie przez pośrednika, a hosting ikon
  D2 (`icons.terrastruct.com`) zwrócił 403. Rozwiązanie: użyj lokalnych plików SVG z
  `/danaco-nexus/danaco-programs/zasoby/web/ikony/` (Iconify, 238 zestawów) przez `icon: file:///danaco/programy/zasoby/web/ikony/...`
  — d2 wspiera lokalne ścieżki plików dla `icon:`, tylko URL-e zdalne wymagają pobrania.
- **Fonty tylko TTF** — patrz przepis 6. Sprawdź `--font-*` przed renderem produkcyjnym, żeby uniknąć
  błędu w ostatniej chwili.
- **`d2 --watch` nie kończy procesu** — nigdy nie używaj w zadaniu wsadowym/agentowym; to serwer podglądu
  do pracy interaktywnej z przeglądarką, nie do automatyzacji.
- **Duże diagramy (setki węzłów)** — czas rośnie nieliniowo z liczbą krawędzi przy silniku `tala` (najlepszy
  routing, ale najwolniejszy); dla bardzo dużych diagramów zacznij od `dagre` (szybszy) i przełącz na `tala`
  dopiero dla finalnego renderu. Wbudowany `--timeout` (domyślnie 120 s) chroni przed zawieszeniem, można
  podnieść dla naprawdę dużych diagramów.
- **PNG ma limit 32768 px na wymiar** — przy bardzo szerokich diagramów (np. długa oś czasu) rozważ PDF
  (bez twardego limitu wymiarów w ten sam sposób) albo podział na kilka plansz (layers/steps).
- **Kodowanie polskich znaków**: bezpośrednio w tekście `.d2` (UTF-8) działa bez dodatkowej konfiguracji —
  potwierdzone w testach (etykiety z polskimi znakami renderują się poprawnie w domyślnym kroju Source Sans
  Pro, który ma pełne pokrycie Latin Extended).

## 6. Łączenie z innymi programami i weryfikacja wyniku

**Łańcuchy:**

1. `d2` → SVG → `svgo` (optymalizacja SVG przed wstawieniem na stronę WWW) → `resvg`/`rsvg-convert` (jeśli
   potrzebny dodatkowy render do PNG w innej rozdzielczości niż bezpośredni eksport D2).
2. `d2` → PPTX → wstawienie do gotowego szablonu prezentacji (LibreOffice Impress `soffice --headless`
   do dalszej automatyzacji, jeśli trzeba masowo wstawiać diagramy do wielu slajdów).
3. Diagram architektury wygenerowany przez agenta na podstawie realnej struktury katalogów projektu
   (wynik `fd`/`find`/`madge`/`depcruise`) przekształcony w treść `.d2` → `d2` → SVG do dokumentacji
   (`architektura-i-dokumentacja`).
4. `d2 fmt` w pre-commit/lefthook, by pliki `.d2` w repozytorium miały spójny, kanoniczny format (podobnie
   jak `gofmt`/`prettier` dla kodu) — przydatne, gdy diagramy źródłowe trzymane są w repo obok kodu.

**Weryfikacja wyniku:**

- **Kod wyjścia i komunikat**: `d2` zwraca `success: ...` i kod 0 przy powodzeniu, `err: ...` i kod 1 przy
  błędzie składni z dokładną lokalizacją (linia:kolumna) — agent powinien zawsze sprawdzić kod wyjścia, nie
  tylko istnienie pliku wynikowego (przy błędzie D2 czasem zapisuje częściowy render, jak w teście z brakującą
  ikoną: „partial render written").
- **`d2 validate plik.d2`** przed renderem — szybka kontrola składni bez generowania grafiki, warta
  uruchomienia w pętli iteracyjnej (agent generuje → validate → poprawia → dopiero renderuje finalnie).
- **Rozmiar i typ pliku wynikowego**: `file wynik.png` (sprawdź wymiary sensowne, nie 0×0), `identify
  wynik.png` (ImageMagick, jeśli trzeba dokładniejszych metadanych), dla SVG — że plik nie jest pusty i
  zawiera oczekiwane etykiety tekstowe (`grep -o "Nazwa węzła" wynik.svg`).
- **Podgląd wizualny**: przy braku możliwości wyświetlenia SVG bezpośrednio, konwersja do PNG
  (`rsvg-convert wynik.svg -o podglad.png`) i odczyt jako obraz do kontroli wzrokowej przez agenta.

## 7. Licencja

D2 (d2lang, projekt Terrastruct) jest wydawany na licencji **Mozilla Public License 2.0 (MPL-2.0)** — wolna,
dozwolone użycie komercyjne, dystrybucja i modyfikacja pod warunkiem zachowania licencji dla zmodyfikowanych
plików źródłowych samego D2 (nie dotyczy diagramów, które się nim generuje — te należą w pełni do
autora/klienta). Domyślne kroje bundlowane z D2 (Source Sans Pro, Source Code Pro) są na licencji SIL Open
Font License, również wolnej do użytku komercyjnego.
