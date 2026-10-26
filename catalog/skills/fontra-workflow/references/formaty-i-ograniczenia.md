---
skill: fontra-workflow
danaco-id: danaco-id-0560
program: fontra-workflow
plik: references/formaty-i-ograniczenia.md
temat: "Formaty wejścia i wyjścia fontra-workflow oraz droga do binarnego kroju"
---

# Formaty wejścia i wyjścia fontra-workflow oraz droga do binarnego kroju

## Kiedy czytać ten plik

Czytaj go, gdy zapis do `.ttf` albo `.otf` kończy się błędem, gdy źródłem jest gotowy font binarny albo gdy trzeba zbudować wynik po obróbce. fontra-workflow pracuje na źródłach, nie na binarkach.

## Formaty

| Kierunek | Obsługiwane |
|---|---|
| odczyt (`fontra-read`) | `.fontra`, `.ufo`, `.designspace`, `.ttf`, `.otf` |
| zapis (`fontra-write`) | tylko `.fontra`, `.ufo`, `.designspace` |

Zapis do `.ttf` lub `.otf` kończy się `ValueError: Creating a new .ttf file is not supported`. Binarny krój zbuduj po obróbce: `fontc` ze źródeł `.designspace`/`.ufo`, a `.fontra` najpierw wyeksportuj.
Wczytany TTF traci hinting i część tabel OpenType po zapisie do `.ufo` lub `.fontra`.

## Zapis UFO a osie

Pojedynczy `.ufo` nie obsługuje osi zmienności: `ValueError: The single-UFO backend does not support variation axes`. Z kroju zmiennego zapisz `.fontra` albo `.designspace`, a do `.ufo` najpierw wykonaj
`instantiate` (po nim oś znika, `axes` jest puste i zapis UFO działa). Błędna nazwa osi w `location` (etykieta `Weight` zamiast nazwy `wght`) nie usuwa osi: sprawdź nazwy w `font-data.json`
wyniku `.fontra` (`axes[].name`).

## Układ wyniku .fontra

Katalog `nazwa.fontra` zawiera `font-data.json` (osie, źródła), `glyph-info.csv` i `glyphs/` z plikami `NAZWA^1.json` dla glifów zaczynających się wielką literą (znak `^` unika kolizji nazw na systemach bez
rozróżniania wielkości liter) oraz `space.json`, `uni0328.json` dla małych liter. Wartości, np. `"xAdvance": 662`, odczytasz `grep` lub `jq`.

## Kolejność pracy z krojem marki

1. `fontspector` i kontrola polskich znaków na binarce (przed obróbką).
2. Obróbka źródeł fontra-workflow (podzbiór, instancja, skalowanie, scalanie).
3. Kompilacja `fontc`, potem `hb-shape` i `hb-view` jako kontrola kształtowania.
4. Sam podzbiór gotowego pliku na stronę robią szybciej `hb-subset` i `glyphhanger`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `fontra-workflow` · danaco-id-0560 · plik `references/formaty-i-ograniczenia.md`