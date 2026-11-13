---
skill: shadcn
danaco-id: danaco-id-1102
program: shadcn
plik: references/diagnosis.md
temat: "Diagnoza: objaw, przyczyna, naprawa dla projektów z shadcn/ui (CLI, styl, układ, fokus, kontrast, motyw, build)"
---

# Diagnoza: objaw, przyczyna, naprawa

Kiedy czytać ten plik: gdy coś nie działa albo wygląda inaczej, niż zakładałeś. Tabele ułożone według
miejsca awarii.

## CLI i projekt

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `add` kończy się kodem 0, plików brak | brak `components.json` w katalogu (zły `-c`/cwd) albo pytanie bez odpowiedzi | `shadcn info`; uruchom w katalogu projektu; sprawdź istnienie plików |
| `init` kończy się kodem 0, katalogu brak | brak `-t`, `-b`, `-p` albo `-n` — czeka na wybór | pełny zestaw opcji i `</dev/null` |
| `add` wisi | pytanie o nadpisanie zmienionego pliku | `timeout`, `</dev/null`, `--overwrite` po `--dry-run --diff` |
| `Cannot find module '@/…'` | alias `@` w `tsconfig` i `vite.config.ts` (init robi oba) usunięty | przywróć alias w obu plikach |
| `tsc` zgłasza `asChild` / `onCloseAutoFocus` | projekt na bazie Base UI | `radix-or-base.md` |
| `npm` zbyt wolny, 279 MB | pierwsza instalacja | normalne (ok. 16 s z pamięcią podręczną) |

## Wygląd i układ

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| strona przewija się poziomo na telefonie | tabela w kontenerze bez `min-w-0` (`SidebarInset` jest `flex-1`) | `min-w-0` na `SidebarInset`, `overflow-x-auto` na opakowaniu tabeli |
| tabela ucięta na 768 px | `md:` liczone od okna, sidebar zabiera 256 px | `@container` + `@2xl:` |
| klasa Tailwind „nie działa” | brak `--color-nazwa` w `@theme inline` albo klasa składana dynamicznie | token w trzech miejscach; pełne nazwy klas w kodzie |
| kolor niezmieniony w trybie ciemnym | zmienna tylko w `:root` | dopisz w `.dark` |
| tryb ciemny się nie włącza | brak `ThemeProvider` w `main.tsx` albo `@custom-variant dark` usunięty | przywróć oba |
| tło za oknem nie jest rozmyte | `supports-backdrop-filter` niewspierane w silniku | normalne; sprawdź kontrast, nie rozmycie |
| polskie znaki w innym kroju | kroj bez `latin-ext` | `@fontsource-variable/*` (zawiera `latin-ext`) |
| kwoty bez spacji tysięcy | `Intl.NumberFormat("pl-PL")` | `useGrouping: "always"` |
| skeleton niewidoczny | `--muted` blisko `--background` | zmniejsz L `--muted` o 0,03–0,05 |
| tekst pod przyciskiem zamknięcia arkusza | `SheetContent` ma przycisk w rogu | `pr-12` w nagłówku |
| menu działań łamie etykiety | domyślna szerokość menu | `className="min-w-48"` |
| ikona w przycisku ma złą wielkość | `size-*` na ikonie nadpisuje regułę przycisku | zostaw domyślny `size-4` albo `data-icon="inline-start"` |

## Fokus i klawiatura

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| po zamknięciu okna fokus ginie (na `body`) | okno sterowane z kodu, brak `DialogTrigger` | `onCloseAutoFocus` + `przywrocFokus` |
| Escape nie zamyka | nadpisane `onKeyDown`/`onEscapeKeyDown` albo `AlertDialog` otwarty w `Sheet` | usuń przechwycenie; jedno okno naraz |
| Tab ucieka z okna | okno renderowane bez `Portal`/`Content` albo własny `div` zamiast `DialogContent` | użyj komponentów `ui/*` |
| ostrzeżenie Radix o `DialogTitle` w konsoli | okno bez tytułu | `DialogTitle` (opcjonalnie `sr-only`) |
| `Description` ostrzeżenie | brak opisu | `DialogDescription` albo `aria-describedby={undefined}` |
| `Select` nie łączy się z etykietą | `id` tylko na `SelectValue` | `id` na `SelectTrigger` |
| strzałki w menu nie działają | element menu poza `DropdownMenuContent` | struktura Radix: Trigger → Content → Item |

## Kontrast i dostępność

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `kontrast WCAG < 4.5` na nieaktywnej karcie | `text-foreground/60` | `text-muted-foreground` na `TabsTrigger` |
| `kontrast … destructive` | `--destructive` zbyt jasny na tle miękkim | L ≤ 0,46 (jasny) i `kontrast-tokenow.py` |
| `element interaktywny bez nazwy` | przycisk-ikona albo pole bez etykiety | `aria-label`, `Label htmlFor` |
| `cel dotyku < 24px` | checkbox, mała ikona | `after:-inset-*`, `min-h-10` |
| `animacji nieskończonych` | `animate-pulse` | reguła `prefers-reduced-motion` |
| `2 landmarków main` | `main` w `SidebarInset` | `div` |
| `lang="en" przy polskiej treści` | `index.html` z `init` | `lang="pl"` |

## Pomiar i skrypty

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `zrzuty-projektu.sh`: podgląd nie wystartował | port zajęty albo budowa nie powstała | sprawdź `wyniki/podglad.log`; uruchom `vite build` |
| `Błąd uruchomienia pomiaru: … element is not visible` | selektor trafia w ukryty wariant (zwarty/pełny układ) | `:visible` jest dodawane automatycznie; zawęź selektor tekstem |
| scenariusz bez wyniku | selektor w `--akcje` zawiera `\|` albo `::` | te znaki rozdzielają akcje i tekst; użyj atrybutu zamiast ich |
| pomiar 768 mylnie „zwarty” | breakpoint kontenera zbyt duży | `@xl`/`@2xl` dobierz do liczby kolumn |
| `kontrola-kodu-ui.py`: fałszywy `kolor-poza-tokenami` | ciąg `#abc` w tekście | zmień zapis; skrypt łapie `#` + 3–8 znaków szesnastkowych |
| `kontrast-tokenow.py`: kod 2 | nieobsługiwany zapis koloru (np. `color-mix`) | zapisz token w `oklch(…)` lub `#rrggbb` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `shadcn` · danaco-id-1102 · plik `references/diagnosis.md`
