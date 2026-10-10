---
skill: bloki-ui
danaco-id: danaco-id-1063
program: bloki-ui
plik: references/katalog-bibliotek.md
temat: "Aktualne biblioteki bloków po modernizacji z 10.10.2026: co daje która, framework, miniatury, zależności; lista usuniętych i sposób rozpoznania przestarzałego bloku"
---

# Katalog bibliotek bloków

Kiedy czytać ten plik: gdy wybierasz bibliotekę albo framework, gdy blok z pamięci („flowbite”, „daisyUI”, „hyperui”) nie
zwraca wyników, i gdy trzeba ocenić, czy znaleziony blok nie jest przestarzały. Stan po modernizacji z 10.10.2026:
13 405 pozycji w 45 bibliotekach (w tym 20 bloków HTML z Tailwind 4); w sekcjach głównych: 105 hero, 52 cenniki, 83 stopki.
Aktualny wykaz z liczbami: `bloki-ui biblioteki` (ostatnia kolumna to liczba bloków z miniaturą).

## Biblioteki pierwszego wyboru (obejrzane na miniaturach)

| Biblioteka | Framework | Co daje | Miniatury | Kiedy |
|---|---|---|---|---|
| `bloki-html-tailwind-4` | HTML + Tailwind 4 | 15 bloków Danaco: 5 hero, 5 cenników, 5 stopek, polskie teksty, tokeny ról | tak | strona statyczna, szybki start (`bloki-html-tailwind-4.md`) |
| `shadcn-space` | React, shadcn, base-ui | duża typografia i fotografia: hero z foto, cenniki, stopki, CTA, panel, tabele, sklep | tak | marka z fotografią, wyrazisty charakter |
| `shadcn-ui-blocks` | React, shadcn, Radix | czyste, spokojne układy: 8 hero, 10 cenników, 7 stopek, FAQ, opinie, logowanie, puste stany, strony błędów | tak | aplikacja i strona w stylu shadcn, mało ozdób |
| `tailark` | React, shadcn | sekcje marketingowe w trzech motywach: hero, cenniki, stopki, strony | częściowo (po modernizacji dla kategorii głównych) | strona produktu SaaS |
| `launch-ui` | React, shadcn | kompaktowy zestaw sekcji strony produktu | częściowo | prototyp strony SaaS |
| `shadcn-studio` | React, shadcn | wersje komponentów (formularz, tabela, data) i 37 bloków marketingowych i panelowych | część | szukasz wariantu komponentu |
| `ephraimduncan-blocks` | React, shadcn, base-ui | bloki aplikacji: czat i AI, okna dialogowe, formularze, tabele, logowanie, onboarding, wgrywanie plików | tak | ekran aplikacji, nie strona marketingowa |
| `shadcn-ui-v4`, `shadcn-ui` | React, Radix | oficjalne bloki shadcn: logowanie, panele, paski boczne | część | aplikacja z shadcn |
| `kibo-ui`, `originui-mit`, `heroui`, `mantine-ui`, `chakra-ui`, `park-ui` | React | komponenty i przykłady systemów | zwykle brak | gdy projekt już używa tego systemu |
| `magicui`, `aceternity`, `animate-ui`, `react-bits`, `motion-primitives` | React | efekty, tła, animowane teksty | brak | pojedynczy efekt, nie układ strony |
| `nuxt-ui`, `shadcn-vue`, `ui-thing`, `inspira-ui` | Vue, Nuxt | komponenty i bloki Vue | brak | projekt Vue |
| `shadcn-svelte`, `skeleton`, `flowbite-svelte` | Svelte | komponenty Svelte 5 | brak | projekt Svelte |
| `starwind-ui`, `bearnie`, `webcoreui` | Astro | sekcje Astro | brak | projekt Astro |
| `preline` | HTML + Tailwind | 5 szablonów stron (panele, sklep, AI) z kodem i skryptami Preline | brak | szablon panelu; wymaga `preline.js` |

Bloki z miniaturą ogląda się jednym poleceniem (`bloki-ui arkusz <kategoria>`); pozostałe zbuduj lokalnie
(`podglad-bloku.sh` dla HTML, `podglad-react.md` dla React).

## Co zmieniło się 10.10.2026

Decyzja właściciela: komponenty przestarzałe wobec dostępnego nowoczesnego odpowiednika usuwa się z kolekcji i pobiera
nowoczesne. Usunięto 16 bibliotek bloków i 215 szablonów stron; wykaz z powodami i dowodami leży w pliku stanu zadania
(`bloki-modernizacja.tsv`), a skrót w `kolekcja/README.md`.

| Usunięta biblioteka | Powód | Czym zastąpiona |
|---|---|---|
| `daisyui`, `flowbite`, `hyperui` | kity fragmentów z tekstem zastępczym i obrazami zastępczymi, wygląd szablonów 2021–2023 | `bloki-html-tailwind-4`, `shadcn-space`, `shadcn-ui-blocks` |
| `merakiui`, `tailblocks`, `pines`, `sailboatui` | Tailwind 3, wygląd 2020–2023 | `bloki-html-tailwind-4` |
| `mamba-ui` | szablony Angulara (`{{ }}`, `ngClass`), nie czysty HTML; tekst lorem; cennik z niewypełnionymi polami | `bloki-html-tailwind-4` (cennik, hero, stopka) |
| `tremor-blocks` | Tailwind 3.4, Next 14, `@tremor/react` 3 | `tremor` (Tailwind 4), panel w `shadcn-space` i `shadcn-studio` |
| `floatui`, `syntaxui`, `material-tailwind`, `shadcn-ui-expansions`, `solid-ui`, `svelte-animations` | Tailwind 3 (w części Next 13–14, Svelte 4) | `shadcn-ui-blocks`, `shadcn-space`, `park-ui`, `shadcn-svelte` |
| `uiverse` | 3084 efektowne fragmenty bez systemu, ostatnia zmiana 2024-09 | `shadcn-ui-blocks`, `shadcn-studio` |

Szablony stron: usunięto wszystkie oparte na Bootstrapie, jQuery i Tailwind 2, szablony Tailwind 3 bez zmian od ponad 12 miesięcy,
szablony archiwalne oraz bez zmian od ponad 24 miesięcy. Dodano cztery nowoczesne szablony panelu i SaaS (Next 16, Tailwind 4).

## Jak rozpoznać blok przestarzały

| Sygnał | Gdzie | Co znaczy |
|---|---|---|
| `bg-gradient-to-*`, `bg-opacity-*`, `flex-shrink-*` | kod bloku | Tailwind 3: w wersji 4 bez efektu; `kontrola-gotowca.py` zgłasza błąd |
| `tailwind.config.js`, `tailwindcss-animate` | repozytorium źródła | stos wersji 3; nowa wersja używa `@theme` i `tw-animate-css` |
| łaciński tekst zastępczy, `460×500`, „Raw Denim Heirloom” | treść | kit demonstracyjny, nie sekcja do użycia |
| obrazy zastępcze o stałych wymiarach | podgląd | blok bez projektu wizualnego |
| ostatnia zmiana źródła starsza niż 12 miesięcy | `meta.json` biblioteki | wymaga sprawdzenia, czy autor przeszedł na Tailwind 4 |
| `{{ }}`, `*ngIf`, `v-if` w „HTML” | kod bloku | szablon frameworka, nie czysty HTML |

Pola `ostatnia_zmiana`, `stos` i `gwiazdki` leżą w `kolekcja/bloki/<biblioteka>/meta.json`.

## Zależności według frameworka

| Framework | Wymaga | Sprawdź |
|---|---|---|
| HTML + Tailwind 4 | arkusz z `tailwindcss` (tokeny + `@source`) | `podglad-bloku.sh` |
| React z shadcn | komponenty `@/components/ui/*`, `lucide-react`, `motion`, `@/lib/utils` | `zaleznosci-bloku.py` |
| base-ui (`shadcn-space`, `ephraimduncan-blocks`) | `@base-ui/react`, komponenty bazowe projektu w stylu base | `shadcn init` z bazą base |
| Next | `next/image`, `next/link` | zastąp w projekcie Vite zwykłymi znacznikami |
| Vue, Svelte, Astro | pakiety frameworka (Reka UI, Bits UI, Astro) | importy w kodzie bloku |

Wykaz zależności pojedynczego bloku: `zaleznosci-bloku.py`; instalacja komponentów i motywów: programy `shadcn` i `motyw-shadcn`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `bloki-ui` · danaco-id-1063 · plik `references/katalog-bibliotek.md`
