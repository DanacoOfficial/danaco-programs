---
skill: tailwindcss
danaco-id: danaco-id-1246
program: tailwindcss
plik: references/diagnoza.md
temat: "Objaw, przyczyna, naprawa: klasy nie działają, styl nie wygląda jak zaprojektowany, pomiar zgłasza błędy"
---

# Diagnoza

Kiedy czytać ten plik: gdy coś nie działa albo wygląda inaczej niż zaplanowano. Tabele mają
postać objaw → przyczyna → naprawa; najpierw sprawdź część „Budowa”, potem „Wygląd”, na końcu „Pomiar”.

## Budowa CSS

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| klasy nie mają stylu | CSS nie zbudowany lub nie podłączony | `tailwindcss -i … -o …`, `<link rel="stylesheet">` do wyniku |
| tylko niektóre klasy działają | skaner nie widzi pliku (poza katalogiem roboczym, w `.gitignore`) | uruchom z katalogu projektu; `@source "./index.html"` lub `source(none)` + `@source` |
| klasa składana w kodzie nie działa | `"bg-" + kolor` | pełne nazwy w źródle albo `@source inline("bg-red-500")` |
| kolory z `tailwind.config.js` zniknęły | v4 ignoruje konfigurację v3 | przenieś do `@theme` albo `@config` |
| `Done in 40ms`, a wynik pusty | brak `@import "tailwindcss"` w pliku wejściowym | dodaj import |
| klasa z `@theme` nie istnieje | token w złym przedrostku | `--color-*`, `--text-*`, `--spacing-*` (`tokeny-theme.md`) |
| `bg-tlo` nie zmienia się w ciemnym motywie | `@theme` bez `inline` przy `var(--…)` | `@theme inline` |
| `@import "../../podstawy.css"` nie znaleziony | ścieżka względem pliku CSS | popraw ścieżkę; CLI rozwiązuje względem pliku wejściowego |
| `@import` po innych regułach | import musi być pierwszy | przenieś na początek |
| `vite build` bez stylów | brak `@tailwindcss/vite` w `plugins` | dodaj wtyczkę, import CSS w pliku wejściowym |
| `Could not resolve 'vite'` | konfiguracja importuje `vite`, brak lokalnej instalacji | `npm install -D vite` |
| CSS za duży | skanowanie katalogu z cudzymi plikami | `source(none)` i jawne `@source` |

## Wygląd

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| marginesy i nagłówki „zniknęły” | preflight zeruje style przeglądarki | klasy `text-*`, `mt-*` na elementach; `prose` dla treści z Markdown |
| listy bez punktorów | preflight (`list-style: none`) | `list-disc pl-5` albo `<ol>` z własnym znacznikiem |
| obrazy zniekształcone | `h-*` bez `w-*` i `object-cover` | `aspect-*` + `object-cover`, atrybuty `width` i `height` |
| cień i zaokrąglenia inne niż w v3 | skala przesunięta o stopień | `shadow-xs` = dawny `shadow-sm` |
| `ring` cieńszy | v4: 1 px | `ring-3` |
| obramowanie w kolorze tekstu | v4: `border` ma `currentcolor` | `border-obrys` |
| fokus niewidoczny | `outline-none` | `outline-hidden` + `focus-visible:` (`stany-komponentow.md`) |
| `hover:` nie działa na telefonie | v4 wymaga urządzenia z hoverem | nie polegaj na hoverze |
| nagłówek 3-wierszowy za ciasny | domyślna interlinia `text-5xl`+ to 1 | `--text-X--line-height: 1.05–1.15` w tokenie |
| pole formularza przybliża stronę (iOS) | font < 16 px | `text-base` na telefonie |
| tekst w przycisku nie mieści się | `whitespace-nowrap` + wąskie okno | pozwól zawijać na wąskich: `whitespace-normal sm:whitespace-nowrap` |
| flex nie kurczy dziecka | brak `min-w-0` | `min-w-0` |
| sticky nie działa | rodzic z `overflow` | usuń `overflow` rodzica lub użyj `overflow-clip` |
| `h-dvh` ucięty w zrzucie | zrzut całej strony zmienia okno | artefakt zrzutu; sprawdź w rzeczywistym oknie |
| `placeholder` za jasny | domyślnie `currentcolor` 50% | `placeholder:text-przygaszony`, zmierz |
| polskie znaki w innym kroju | krój bez ą, ę, ł | `fc-list :lang=pl family`; przytnij z `--no-ignore-missing-unicodes` |
| czcionka nie załadowana | ścieżka `@font-face` względna do CSS | popraw `url()`; sprawdź w konsoli (pomiar zgłasza HTTP 404) |

## Pomiar paczki

| Komunikat | Przyczyna | Naprawa |
|---|---|---|
| `poziome przewijanie: strona szersza o N px` | element szerszy niż okno albo `absolute` w kontenerze przewijanym | wskazany element; `min-w-0`, `relative` na `overflow-x-auto`, `break-words` |
| `treść przycięta przez overflow` | `overflow-hidden` ucina treść | `overflow-x-auto` albo zmniejsz treść; `text-overflow: ellipsis` pomijane |
| `kontrast WCAG X:1 < 4.5:1` | para za słaba | zmień kolor wg `kolor-i-kontrast.md`; wskazany element i para |
| `tło złożone … sprawdź wzrokiem` | obraz lub gradient pod tekstem | zmierz najgorsze miejsce; nakładka 50–70% |
| `kontrast APCA Lc < próg` (ostrzeżenie) | tekst za słaby względem rozmiaru i grubości | ciemniejszy tekst lub większa grubość |
| `cel dotyku < 24px` | link lub przycisk za mały | `min-h-11`, `min-h-6` dla linków w komórkach |
| `brak widocznego fokusu klawiatury` | `outline-none` | `outline-hidden` + obrys lub cień |
| `element interaktywny bez nazwy dostępnej` | ikona-przycisk bez tekstu | `aria-label`, `sr-only` |
| `obraz bez atrybutu alt` | brak `alt` | `alt="…"` lub `alt=""` dla ozdobnych |
| `nagłówków h1: 0` | strona bez `h1` (poza `--sekcja`) | jeden `h1` |
| `animacji nieskończonych działa mimo prefers-reduced-motion` | `animate-spin`/`pulse` bez wariantu | `motion-safe:` |
| `konsola: … 404` | brakujący plik (font, obraz, API) | popraw ścieżkę; w próbach statycznych API może zwracać 404 |
| `Access to script … from origin 'null'` | moduł ES z `file://` | serwuj przez HTTP |
| `Executable doesn't exist` | zła `PLAYWRIGHT_BROWSERS_PATH` | skrypt ustawia ją sam; nie uruchamiaj `playwright install` |
| pomiar bardzo długi | strona ciężka lub wiele elementów | `--szerokosci 375,1280`, `--bez-fokusu` |

## Fałszywe trafienia znane z praktyki

| Trafienie | Dlaczego bywa fałszywe |
|---|---|
| kontrast 1:1 na tekście | tekst leży na obrazie lub w warstwie niewidocznej dla łańcucha przodków; skrypt sprawdza obraz pod środkiem i oznacza „tło złożone” |
| element `sr-only` jako błąd | tylko gdy poszerza stronę; sam `sr-only` jest poprawny |
| ostrzeżenie o rozmiarze 12 px | metadane w interfejsach gęstych bywają dozwolone: decyzja i wpis w raporcie |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `tailwindcss` · danaco-id-1246 · plik `references/diagnoza.md`
