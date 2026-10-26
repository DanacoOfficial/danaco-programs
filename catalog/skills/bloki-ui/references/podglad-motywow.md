---
skill: bloki-ui
danaco-id: danaco-id-1063
program: bloki-ui
plik: references/podglad-motywow.md
temat: "Podgląd bloku w motywie jasnym i ciemnym: pola indeksu, polecenia, jak powstały miniatury, jak rozpoznać blok bez ciemnego motywu i jak zrobić własny podgląd w obu motywach"
---

# Podgląd w obu motywach

Kiedy czytać ten plik: gdy wybierasz blok, który ma zagrać w jasnym i w ciemnym wariancie strony, gdy `bloki-ui miniatura` zwraca
`brak: blok bez ciemnego motywu`, albo gdy sprawdzasz własną sekcję HTML w obu motywach. Wygląd w ciemnym motywie rozstrzyga o wyborze
równie często jak układ: blok z białym tłem na sztywno zepsuje stronę z ciemnym trybem, a blok na tokenach kolorystycznych przejdzie bez poprawek.

## Gdzie leżą podglądy

| Co | Gdzie |
|---|---|
| miniatura jasna (WebP 480 px) | `zasoby/web/kolekcja/bloki/<biblioteka>/miniatury/<id bez biblioteki>.webp` |
| miniatura ciemna (WebP 480 px) | `zasoby/web/kolekcja/bloki/<biblioteka>/miniatury-ciemne/<id bez biblioteki>.webp` (`chakra-ui` i `originui-mit`: w ich katalogach w `zasoby/web/bloki-ui/`) |
| pola indeksu `indeks.tsv` | `podglad` i `podglad_ciemny`: ścieżka względem `zasoby/` albo opis `blad: <przyczyna>` / `brak: <przyczyna>` |
| indeks rodzaju | `zasoby/kategorie/podglady/bloki.json`: id → `[jasny, ciemny]` albo `blad: <przyczyna>` |
| arkusze po kategorii | `zasoby/kategorie/arkusze/bloki/`: w każdej komórce miniatura jasna i ciemna obok siebie |

Wartość `brak: blok bez ciemnego motywu` znaczy, że blok po przełączeniu na motyw ciemny pozostał głównie jasny (średnia jasność zrzutu powyżej 0,70):
ma kolory wpisane na sztywno albo nie ma wariantów `dark:`. Od 13.10.2026 takie bloki (35) mają w indeksie ciemną miniaturę równą jasnej,
bo w motywie ciemnym wyglądają tak samo; rozpoznasz je po identycznych plikach obu miniatur (`cmp`). Skrypt `podglad-motywow.sh` nadal zgłasza ten stan dla własnych sekcji.
Wartość `blad: …` podaje przyczynę, dla której blok nie dał się wyrenderować (brak elementów potomnych, zależność, inny framework).

## Jak wybierać

1. `danaco-assets arkusz bloki <kategoria>` albo `bloki-ui arkusz <kategoria>`: pierwszy pokazuje w komórce oba motywy obok siebie, drugi
   z opcją `--motyw ciemny` składa arkusz miniatur ciemnych. Obejrzyj arkusz narzędziem Read.
2. `bloki-ui miniatura <id> --motyw oba` wypisuje obie ścieżki (kod 1 i powód na stderr, gdy któregoś motywu brak).
3. Blok z `brak:` bierz tylko wtedy, gdy strona nie ma ciemnego motywu albo gdy ciemny wariant dopiszesz sam (tokeny `paper`, `ink`, `accent`
   zamiast kolorów z palety, patrz `adaptacja-na-marke.md`).

## Jak powstały miniatury

Każdy blok oglądany jest w przeglądarce w oknie 1280 × 800 px, najpierw w motywie jasnym, potem po przełączeniu motywu bez przeładowania strony.
Motyw przełącza klasa `dark` na `html` (Tailwind 4: `@custom-variant dark`), a dla bibliotek z własnym mechanizmem także atrybuty:

| Biblioteka | Przełączenie |
|---|---|
| shadcn/ui i pochodne (Kibo UI, Origin UI, Tailark, shadcn-studio i inne) | klasa `dark` na `html`, tokeny `--background`, `--foreground` itd. w `:root` i `.dark` |
| HeroUI 3, Skeleton | klasa `dark` i atrybuty `data-theme` oraz `data-mode` na `html` |
| Chakra UI 3 | klasa `dark` na `html` (system `defaultSystem`) |
| Mantine | `data-mantine-color-scheme` na `html` i `MantineProvider` z `forceColorScheme` |
| Flowbite Svelte | klasa `dark` (wariant `dark:` z wtyczką `flowbite/plugin`) |
| bloki HTML z Tailwind 4 | `podglad-motywow.sh`: `colorScheme: dark` i klasa `dark` |

Małe komponenty (wysokość poniżej 300 px) są wyśrodkowane i powiększone do 2,4 ×, żeby miniatura była czytelna. Obrazy zewnętrzne zastępuje szary
znacznik, więc zdjęcia w blokach są symboliczne. Blok, który po renderze jest jednolity (odchylenie jasności poniżej 2,5), dostaje `blad: pusty wynik renderu`:
zwykle jest to element bazowy bez przykładu użycia, który wymaga elementów potomnych.

## Własny blok HTML w obu motywach

```bash
scripts/podglad-motywow.sh sekcje/hero.html --tokeny css/tokeny.css --katalog podglad
```

Skrypt buduje arkusz z tokenów (`podglad-bloku.sh`), robi zrzut w 1280 px w motywie jasnym i ciemnym, składa je obok siebie (`hero-motywy.png`)
i pisze `ciemny: brak: blok bez ciemnego motywu`, gdy ciemny zrzut jest nadal głównie jasny. Obejrzyj `hero-motywy.png` narzędziem Read:
liczba nie zastępuje oka (obraz na jasnym tle, który ma ciemną wersję w innym pliku, wyjdzie jako `brak`). Tokeny marki z dwoma zestawami wartości
(`:root` i `.dark`) dają blokowi ciemny motyw bez zmiany klas.

## Generator dla nowych bibliotek

Gdy dochodzi biblioteka bloków, miniatury w obu motywach wytwarza generator z `zasoby/web/bloki-ui/generator-podgladow/` (opis w jego `README.md`):
serwer Vite z jednym blokiem na stronę, Playwright, miniatury WebP i zapis do indeksu. Zapis w `zasoby/` wykonuje administrator (`sudo`).

## Pułapki

- Miniatura ciemna nie jest dowodem na jakość kontrastu: pomiar WCAG robi `podglad-bloku.sh --ciemny` na zbudowanej stronie.
- Blok bez miniatury ciemnej może mieć ciemny wariant w kodzie, którego harness nie wywołał (np. `prefers-color-scheme` zamiast klasy): sprawdź kod.
- Biblioteki Astro, Qwik, Solid i React Native oraz przykłady Nuxt UI nie mają podglądów (`blad:` z przyczyną w indeksie); obejrzyj je po zbudowaniu własnego projektu.
- Przeniesienie bloku do projektu bez zmiany tokenów kolorów daje w obu motywach barwy biblioteki, nie marki.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `bloki-ui` · danaco-id-1063 · plik `references/podglad-motywow.md`
