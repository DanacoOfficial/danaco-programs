---
skill: python-brand-yml
danaco-id: danaco-id-0599
program: python-brand-yml
plik: references/dtcg-and-css-token-pipeline.md
temat: "Potok tokenów: _brand.yml do W3C DTCG i zmiennych CSS przez style-dictionary, architektura warstw tokenów i porządkowanie palety"
---

# Potok tokenów: DTCG i CSS

## Kiedy czytać ten plik

Czytaj go, gdy z pliku `_brand.yml` trzeba wygenerować tokeny projektowe (JSON w formacie W3C DTCG, zmienne CSS),
gdy trzeba zaprojektować warstwy tokenów tak, by zmiana marki była zmianą jednego odwołania, albo gdy paleta
wyciągnięta ze strony programem `dembrandt` wymaga uporządkowania przed zapisaniem w `_brand.yml`.

## Spis treści

1. Architektura tokenów
2. Potok krok po kroku
3. Wynik potoku
4. Konfiguracja style-dictionary
5. Porządkowanie palety wyciągniętej ze strony
6. Inne formaty wyjścia
7. Kontrola potoku

## 1. Architektura tokenów

1. Prymitywy: surowe wartości bez znaczenia, na przykład `color.palette.fiolet = #7c5cff`, skala odstępów
   4, 8, 12, 16, 24, 32, rozmiary pisma.
2. Semantyka, czyli role: `color.role.primary = {color.palette.fiolet}`, `background`, `foreground`, `danger`. Tego
   używa kod i projekt; zmiana marki to zmiana odwołania, a nie wartości w dwustu miejscach.
3. Opcjonalnie komponenty: `button.primary.bg = {color.role.primary}`.

Plik `_brand.yml` ma od razu warstwy 1 i 2 (`palette` i role). Ekstrakcja ze strony programem `dembrandt` daje
warstwę 1 „jak jest”, z szumem; warstwy 2 i 3 projektuje człowiek albo agent.

## 2. Potok krok po kroku

```bash
python-brand-yml SKILL_DIR/scripts/brand-na-dtcg.py _brand.yml tokeny.json
style-dictionary build --config sd.config.json
```

1. Skrypt `scripts/brand-na-dtcg.py` waliduje cały plik i zapisuje tokeny DTCG: prymitywy z odwołaniami w rolach.
2. `style-dictionary` buduje zmienne CSS z konfiguracji (sekcja 4).
3. Wynik trafia do `build/tokeny.css`.

## 3. Wynik potoku

Dla `assets/przyklad-brand.yml` powstają zmienne:

- `--color-palette-fiolet: #7c5cff;`
- `--color-role-primary: var(--color-palette-fiolet);`
- `--font-base-size: 16px;`
- `--font-headings-weight: 700;`

Role zachowują odwołania (`var(--color-palette-...)`). Plik `tokeny.json` w formacie DTCG przyjmą także Penpot (`penpot-mcp`,
tokeny) i inne narzędzia zgodne z W3C DTCG.

## 4. Konfiguracja style-dictionary

Minimalna konfiguracja `sd.config.json` dla zmiennych CSS z zachowaniem odwołań:

```json
{"source": ["tokeny.json"],
 "platforms": {"css": {"transformGroup": "css", "buildPath": "build/",
   "files": [{"destination": "tokeny.css", "format": "css/variables",
              "options": {"outputReferences": true}}]}}}
```

Opcja `outputReferences` powoduje, że role w CSS wskazują zmienne palety (`var(...)`) zamiast kopiować wartości.

## 5. Porządkowanie palety wyciągniętej ze strony

Ekstrakcja z prawdziwej strony to materiał do porządkowania. Przykład: strona python.org dała w 9,3 s role
semantyczne trafnie (tło `#FFFFFF`, tekst `#444444`, główny `#FFD343`, akcent `#75A8D3`), ale paleta miała 21
kolorów (pewność wysoka 9, średnia 7, niska 5), a kontrola różnicy barw ΔE2000 pokazała 12 par bliższych niż 10,
w tym praktycznie identyczne: `#3776AB` i `#3673A5` (1,3), `#E6E8EA` i `#F2F4F6` (2,5), `#FFFFFF` i `#F2F4F6` (2,6),
`#101010` i `#1A1A1A` (2,8).

Zasady porządkowania:

- pary o ΔE2000 poniżej 3 scal, zostawiając częściej używany kolor (pole `count`);
- odcienie jednego koloru ułóż w skalę (`blue-500` do `blue-900`) według jasności OKLCH L, zamiast trzymać je jako
  osobne kolory;
- kolory o pewności `low` traktuj jako szum, chyba że to akcent marki;
- dla każdej roli tekst i tło sprawdź kontrast (WCAG co najmniej 4,5 oraz APCA); dla średnio jasnych nasyconych
  kolorów WCAG i APCA potrafią wskazać różny kolor tekstu.

## 6. Inne formaty wyjścia

Zmienne SCSS, JS, Android i iOS z tych samych tokenów generuje `style-dictionary` (osobny skill). Walidację pliku
`tokens.json` w formacie DTCG wykonuje `terrazzo`. Kolory przeliczysz programami `pastel` i `python-kolor`.

## 7. Kontrola potoku

- Skrypt wypisuje liczbę kolorów palety i ról; liczby zgadzają się z plikiem źródłowym.
- `tokeny.json` jest poprawnym JSON (`json.load` w interpreterze `python-brand-yml`).
- `build/tokeny.css` zawiera `var(--color-palette-...)` w rolach.
- Kontrast par tekst i tło spełnia WCAG 4,5 dla zwykłego tekstu.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-brand-yml` · danaco-id-0599 · plik `references/dtcg-and-css-token-pipeline.md`
