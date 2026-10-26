---
skill: dembrandt
danaco-id: danaco-id-1073
program: dembrandt
plik: references/system-tokenow-ze-strony.md
temat: "Od ekstrakcji do systemu tokenów: warstwy, porządkowanie palety, łańcuchy audytu i monitoringu, weryfikacja wyniku"
---

# System tokenów ze strony

## Kiedy czytać ten plik

Czytaj go, gdy wynik `dembrandt` ma stać się utrzymywalnym systemem tokenów marki, gdy trzeba zaplanować audyt
identyfikacji istniejącej strony, monitoring zmian wyglądu w czasie albo gdy trzeba sprawdzić, czy wyciągnięte
wartości są wiarygodne.

## Spis treści

1. Warstwy tokenów
2. Porządkowanie palety
3. Łańcuch audytu identyfikacji
4. Łańcuch monitoringu
5. Weryfikacja wyniku
6. Kiedy nie używać dembrandt

## 1. Warstwy tokenów

1. Prymitywy: surowe wartości (`color.palette.fiolet = #7c5cff`, skala odstępów 4, 8, 12, 16, 24, 32, rozmiary pisma).
2. Role: znaczenie (`color.role.primary = {color.palette.fiolet}`, `background`, `foreground`, `danger`); tego używa
   kod i projekt.
3. Komponenty (opcjonalnie): `button.primary.bg = {color.role.primary}`.

Ekstrakcja `dembrandt` daje warstwę 1 „jak jest”, z szumem. Warstwy 2 i 3 projektuje człowiek albo agent. Docelowy
plik marki: `_brand.yml` odczytywany programem `python-brand-yml`.

## 2. Porządkowanie palety

Przykład: python.org (9,3 s) dał role trafne (tło `#FFFFFF`, tekst `#444444`, główny `#FFD343`, akcent `#75A8D3`), ale
paleta miała 21 kolorów (pewność wysoka 9, średnia 7, niska 5), a kontrola ΔE2000 wykazała 12 par bliższych niż 10.

- Pary poniżej ΔE2000 równego 3 scal, zostawiając kolor częściej używany (pole `count`).
- Odcienie jednego koloru ułóż w skalę według jasności OKLCH L, zamiast trzymać jako osobne kolory.
- Kolory o pewności `low` to zwykle szum; usuń je, chyba że to akcent marki.
- Dla każdej roli tekst i tło sprawdź kontrast (WCAG co najmniej 4,5 oraz APCA).
- Eksport Tailwind i shadcn traktuj jako szkic: narzędzie samo to zaznacza w komentarzach plików.

## 3. Łańcuch audytu identyfikacji

1. `dembrandt URL --crawl 5 --design-md --screenshot podglad.png`: ekstrakcja, podgląd i raport dla człowieka.
2. Przegląd `DESIGN.md` przez zespół.
3. Zapis docelowej marki w `_brand.yml` (`python-brand-yml`).
4. Dopracowanie palety programami `pastel` i `python-kolor`.

## 4. Łańcuch monitoringu

1. `dembrandt URL --json-only > baza.json` po akceptacji wyglądu.
2. Okresowo `dembrandt URL --compare baza.json` jako zadanie zaplanowane.
3. Alarm przy niezerowym kodzie wyjścia.
4. Ręczna decyzja: `--approve` dla świadomej zmiany albo przywrócenie wyglądu po niezamierzonym dryfie.

## 5. Weryfikacja wyniku

- `json.tool` albo `json.load` potwierdza poprawność JSON (wyłapuje pomieszane strumienie).
- Porównaj wykryte wartości HEX z CSS strony testowej: najprostsza kontrola trafności na znanym materiale.
- `--compare` to wbudowany, ilościowy mechanizm porównania zamiast ręcznego porównywania plików.
- Zrzut `--screenshot` potwierdza, że przeglądarka wyrenderowała stronę, zanim zaufasz wyciągniętym tokenom.
- Notacja OKLCH (`--color-format oklch`) daje wartości gotowe dla Tailwind v4 bez osobnej konwersji.

## 6. Kiedy nie używać dembrandt

| Sytuacja | Zamiast |
|---|---|
| marka bez żadnej strony | `_brand.yml` i `pastel`, `okolors` |
| paleta ze zdjęcia lub zrzutu | `okolors` |
| nowa grafika wektorowa w stylu marki | `inkscape` albo raster zwektoryzowany |
| pełny audyt systemu z komponentami, ruchem i dostępnością | `designlang` |
| audyt dostępności całej strony | `pa11y`, `axe` |
| ten sam silnik jako narzędzie agenta | `dembrandt-mcp` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `dembrandt` · danaco-id-1073 · plik `references/system-tokenow-ze-strony.md`
