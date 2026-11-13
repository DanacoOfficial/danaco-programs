---
name: d2
description: "Rysuje diagramy z tekstu w języku D2 (d2 0.9.0): architektura systemu z kontenerami, przepływ procesu, diagram sekwencji, schemat bazy danych (sql_table), infrastruktura; automatyczny układ dagre, elk albo tala, 20 motywów i nadpisanie palety marki, styl odręczny --sketch, wyjście SVG, PNG, PDF, PPTX, GIF i ASCII bez okna. Używaj zawsze, gdy trzeba narysować diagram architektury, schemat przepływu albo modułów do dokumentacji, ADR, oferty lub slajdu i wynik ma wyglądać na gotowy bez ręcznego układania, także gdy użytkownik nie wymienia d2. Graf zależności z setkami węzłów: dot; Mermaid w Markdownie: mmdc; ścisły UML, C4 z biblioteki, Gantt: plantuml; plik do ręcznej edycji przez klienta: drawio."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (/danaco-nexus/danaco-programs/bin/d2), bez okna i bez sieci; pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-0543
  program: d2
  dziedzina: grafika
  plik: SKILL.md
  wersja-programu: "0.9.0"
---

# d2 — diagramy architektury i procesów z tekstu

`d2` kompiluje opis węzłów i połączeń w języku D2 do gotowego rysunku. Układ, prowadzenie krawędzi,
typografię i kolory liczy sam, więc z kilkunastu wierszy tekstu powstaje diagram, który nadaje się
do dokumentu bez poprawek w edytorze. Źródło `.d2` jest tekstem — trzymaj je w repozytorium obok
kodu, a obraz generuj na żądanie.

## Kiedy d2, a kiedy sąsiad

| Zadanie | Narzędzie | Dlaczego |
|---|---|---|
| architektura z kontenerami (serwer zawiera API i bazę), infrastruktura, mapa modułów | **d2** | zagnieżdżone kontenery, nowoczesny wygląd domyślny |
| przepływ procesu, sekwencja wywołań API, tabela bazy danych do dokumentacji | **d2** | jeden język dla wszystkich tych typów |
| diagram do slajdu PowerPoint albo Impress | **d2** (`.pptx`) | eksport wprost do prezentacji |
| graf zależności z setkami węzłów, wynik `madge`/`depcruise` | `dot` | szybki układ warstwowy dużych grafów |
| diagram ma żyć jako blok `mermaid` w README na GitHubie | `mmdc` | platforma renderuje Mermaid sama |
| ścisła notacja UML, C4 z biblioteki standardowej, Gantt, mapa myśli | `plantuml` | pełne notacje i biblioteki offline |
| klient ma edytować diagram w draw.io | `drawio` | plik `.drawio` z edytowalnymi kształtami |
| szkic odręczny ułożony ręcznie | `excalidraw-eksport` | współrzędne z pliku, nie automatyczny układ |

## Uruchamianie i opcje

`d2 [opcje] wejscie.d2 [wyjscie.svg|.png|.pdf|.pptx|.gif|.txt]` — format wynika z rozszerzenia,
bez wyjścia powstaje `wejscie.svg`. `-` jako wejście lub wyjście to stdin i stdout.

| Opcja | Działanie |
|---|---|
| `--layout dagre\|elk\|tala` | silnik układu: `dagre` domyślny i najszybszy, `elk` lepszy przy głębokich hierarchiach, `tala` najlepsze prowadzenie krawędzi |
| `--theme N`, `--dark-theme N` | motyw (`d2 themes`); drugi zapisuje wariant ciemny w tym samym SVG |
| `--sketch` | wygląd odręczny — sygnał „wersja robocza” |
| `--pad N` | margines w pikselach (domyślnie 100) |
| `--scale X` | skala wyjścia; PNG domyślnie ma skalę 2 względem SVG |
| `--font-regular`, `--font-bold`, `--font-italic`, `--font-mono` | własne kroje, wyłącznie pliki `.ttf` |
| `--target NAZWA` | jedna plansza z pliku z warstwami, scenariuszami lub krokami |
| `--animate-interval MS` | wszystkie plansze w jednym animowanym SVG albo GIF |
| `--stdout-format svg\|png\|pdf\|txt` | format przy zapisie na stdout |
| `--no-xml-tag`, `--salt S` | SVG do osadzenia w HTML bez nagłówka XML, unikalne identyfikatory |
| `--ascii-mode standard\|extended` | ramki ASCII albo Unicode w wyjściu `.txt` |
| `--timeout S` | limit kompilacji (domyślnie 120 s) |
| `d2 validate plik.d2`, `d2 fmt plik.d2` | kontrola składni (kod 1 przy błędzie), formatowanie kanoniczne |
| `d2 themes`, `d2 layout NAZWA` | lista motywów, opis silników i ich opcji |

Render typowego diagramu trwa od kilku do kilkudziesięciu milisekund; PDF z wieloma planszami — około
sekundy. Nie używaj `--watch` ani `d2 play`: pierwszy uruchamia serwer podglądu, który nie kończy pracy,
drugi wysyła źródło do serwisu internetowego.

## Przepisy

Każdy przepis tworzy własne źródło `.d2` i sprawdza wynik.

### 1. Architektura z kontenerami do SVG i PNG

Kontener (`serwer: { ... }`) obejmuje węzły, a krawędź z zewnątrz trafia do elementu wewnątrz przez
zapis kropkowy. `d2 validate` przed renderem łapie błędy składni z numerem wiersza i kolumny.

```bash przepis
cat > architektura.d2 <<'KONIEC'
klient: Klient PWA
serwer: Serwer {
  api: API
  baza: PostgreSQL {shape: cylinder}
  api -> baza: zapytania SQL
}
klient -> serwer.api: HTTPS
KONIEC
d2 validate architektura.d2
d2 --layout elk architektura.d2 architektura.svg
d2 architektura.d2 architektura.png && file architektura.png
# oczekiwane: is valid D2
# oczekiwane: PNG image data
```

### 2. Błąd składni: kod 1 i miejsce błędu

Automat generujący `.d2` niech sprawdza kod wyjścia `d2 validate`, zanim cokolwiek opublikuje.

```bash przepis
printf 'a -> -> b\n' > zly.d2
if d2 validate zly.d2 2> blad.txt; then echo "nieoczekiwany sukces"; exit 1; fi
cat blad.txt
# oczekiwane: connection missing destination
```

### 3. Pułapka: etykieta i krawędź w jednym wierszu

`a: Zamówienie -> b: Wysyłka` nie tworzy dwóch węzłów i strzałki, tylko jeden węzeł z etykietą
„Zamówienie -> b: Wysyłka” — bez błędu i bez ostrzeżenia. Deklaruj etykiety osobno, krawędź osobno.
Wyjście `.txt` pozwala sprawdzić strukturę bez oglądania obrazu.

```bash przepis
printf 'a: Start -> b: Koniec\n' > zle.d2
printf 'a: Start\nb: Koniec\na -> b: tak\n' > dobrze.d2
d2 --ascii-mode standard zle.d2 zle.txt
d2 --ascii-mode standard dobrze.d2 dobrze.txt
echo "jeden wiersz: $(grep -c '+--' zle.txt) ramki; osobno: $(grep -c '+--' dobrze.txt) ramki"
# oczekiwane: jeden wiersz: 2 ramki; osobno: 4 ramki
```

Każda ramka ASCII ma górną i dolną krawędź, więc 2 ramki = jeden węzeł, 4 = dwa węzły.

### 4. Paleta marki zamiast gotowego motywu

`theme-overrides` w `vars.d2-config` podmienia barwy motywu; kolory trafiają wprost do SVG. Ustaw
`theme-id` i `dark-theme-id` na ten sam motyw, inaczej przeglądarka w trybie ciemnym pokaże inny zestaw.
Gotowy wzorzec: `assets/motyw-ciemny-marki.d2`.

```bash przepis
d2 "$SKILL_DIR/assets/motyw-ciemny-marki.d2" marka.svg
grep -o -E '#(7C5CFF|0B0D14)' marka.svg | sort -u
# oczekiwane: #0B0D14
# oczekiwane: #7C5CFF
```

### 5. Tabela bazy danych do PDF i slajdu

```bash przepis
cat > baza.d2 <<'KONIEC'
uzytkownicy: Użytkownicy {
  shape: sql_table
  id: int {constraint: primary_key}
  email: varchar {constraint: unique}
}
zamowienia: Zamówienia {shape: sql_table; id: int {constraint: primary_key}; uzytkownik_id: int {constraint: foreign_key}}
zamowienia.uzytkownik_id -> uzytkownicy.id
KONIEC
d2 baza.d2 baza.pdf && pdfinfo baza.pdf | grep Pages
d2 baza.d2 baza.pptx && file baza.pptx
# oczekiwane: Pages:           1
# oczekiwane: Microsoft PowerPoint
```

### 6. Diagram sekwencji ze standardowego wejścia

Agent generujący diagram w locie nie musi zostawiać pliku `.d2`: `-` czyta stdin, drugi `-` pisze
na stdout w formacie z `--stdout-format`.

```bash przepis
printf 'shape: sequence_diagram\nklient: Klient\napi: API\nklient -> api: żądanie\napi -> klient: odpowiedź\n' \
  | d2 --stdout-format svg - - > sekwencja.svg
grep -o 'odpowiedź' sekwencja.svg | head -1
# oczekiwane: odpowiedź
```

### 7. Krój marki

`--font-*` przyjmuje tylko TTF (plik OTF kończy się błędem `expected .ttf file`). Ścieżkę z nawiasami
kwadratowymi (kroje zmienne) ujmij w cudzysłów.

```bash przepis
printf 'a: Zażółć gęślą jaźń\n' > kroj.d2
d2 --font-regular "/danaco-nexus/danaco-programs/assets/kroje/Inter[opsz,wght].ttf" kroj.d2 kroj.png 2>&1
# oczekiwane: font Inter[opsz,wght].ttf loaded
```

## Pułapki

- Pliki wynikowe dostają prawa 0600. Przed publikacją na stronie albo przekazaniem innemu kontu:
  `chmod 644 wynik.svg`.
- SVG z d2 osadza kroje jako `@font-face`. Przeglądarka ich użyje, ale `rsvg-convert`, `resvg`
  i Inkscape podstawią krój systemowy (znika pogrubienie i kursywa etykiet). PNG i PDF generuj
  wprost z d2, SVG publikuj na WWW.
- Plik z `layers`, `scenarios` albo `steps` renderowany do `.svg` tworzy katalog z wieloma plikami,
  nie jeden plik (szczegóły w `references/themes-and-shapes.md`).
- Ikony z adresów URL wymagają sieci; w piaskownicy kończą się błędem 403 i częściowym renderem.
  Używaj lokalnych plików SVG.
- W wyjściu `.txt` znaki z ogonkami rozsuwają tekst o spację („Zamó wienie”) — ASCII służy do kontroli
  struktury i do README w trybie zgodnym, nie do publikacji.
- PNG ma limit 32768 px na bok; bardzo szeroki diagram dziel na plansze albo generuj PDF.
- Czytelność: do około 20 węzłów na diagram, najwyżej dwa poziomy kontenerów, pismo w docelowym
  rozmiarze co najmniej 12 px na ekranie i 8 pt w druku. Po renderze obejrzyj PNG — `d2 validate`
  i kod 0 nie wykryją błędu opisanego w przepisie „Pułapka: etykieta i krawędź w jednym wierszu”.

## Pliki paczki

- `references/themes-and-shapes.md` — numery motywów, kształty i ich znaczenie, pola `style`, klasy,
  warstwy, scenariusze, kroki i ikony lokalne; sięgnij, gdy dobierasz wygląd albo budujesz kilka plansz.
- `assets/motyw-ciemny-marki.d2` — wzorzec nadpisania palety (przepis „Paleta marki zamiast gotowego motywu”); skopiuj i podmień kolory
  na wartości z księgi znaku.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `d2` · danaco-id-0543 · plik `SKILL.md`
