---
name: bloki-ui
description: "Wyszukuje i kopiuje gotowe bloki stron i komponenty z indeksu 19 727 pozycji w 56 bibliotekach (shadcn, Tailark, HyperUI, Flowbite, Meraki UI, daisyUI, Chakra, Origin UI, Magic UI i inne) po kategorii, frameworku (HTML z Tailwind, React, Vue, Svelte, Astro) i bibliotece, lokalnie bez sieci. Używaj zawsze, gdy zadanie brzmi: potrzebna sekcja hero, cennik, FAQ, stopka, nawigacja, formularz logowania, karta produktu, koszyk, dashboard, opinie albo pusty stan, znajdź gotowy blok do strony albo aplikacji, także gdy użytkownik nie wymienia bloki-ui."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1063
  program: bloki-ui
  dziedzina: web
  plik: SKILL.md
  wersja-programu: "indeks 2026-09-29"
---

# bloki-ui — gotowe bloki stron i komponenty

`bloki-ui` przeszukuje `/danaco-nexus/danaco-programs/zasoby/web/bloki-ui/indeks.tsv` (19 727 bloków;
kolumny m.in. biblioteka, kategoria, framework, ścieżka, id, kategoria źródłowa, nazwa, ciemny)
i wypisuje albo kopiuje kod bloku. Pliki leżą w kolekcji `zasoby/web/kolekcja/bloki` oraz
w `zasoby/web/bloki-ui/{chakra-ui,originui-mit}`. Działa bez sieci.

| Polecenie | Działanie |
|---|---|
| `szukaj <kategoria\|fraza> [opcje]` | lista: id, framework, nazwa, ścieżka; kod 1 przy braku wyników |
| `pokaz <id>` | kod bloku na stdout z nagłówkiem (id, framework) |
| `kopiuj <id> <katalog>` | plik bloku do projektu (nazwa z id) |
| `kategorie [--framework F]` | liczba bloków w każdej kategorii |
| `biblioteki` | biblioteki z liczbą bloków i frameworkiem |

## Kiedy bloki-ui, a kiedy inny program

- **bloki-ui** — pojedyncza sekcja albo komponent do strony lub aplikacji z gotowego kodu.
- **shadcn** — komponenty shadcn/ui instalowane do projektu React z rejestru (z zależnościami).
- **email-szablon** — szablony wiadomości e-mail (MJML, HTML); bloki stron nie nadają się do poczty.
- **astro-nowy**, **starlight-nowy** — cała witryna z szablonu zamiast składania z bloków.
- **motyw-shadcn** — gotowe motywy kolorystyczne do bloków shadcn i Tailwind.

## Zasady pracy

1. **Framework docelowy w `--framework`.** Blok HTML z Tailwind nie wejdzie do projektu React bez
   przepisania, blok React bez jego zależności (`@radix-ui`, `@mantine/core`, `@chakra-ui/react`)
   się nie zbuduje. Wynik jest sortowany: najpierw dojrzałe biblioteki.
2. **Bloki Tailwind wymagają Tailwinda w projekcie** — skopiowany HTML bez arkusza wygląda jak surowy
   tekst. Na stronie bez Node zbuduj CSS programem `tailwindcss`.
3. **Kategorie po polsku albo angielsku** (`cennik` i `pricing` to ta sama kategoria); fraza spoza
   listy kategorii szuka w id i nazwie (`bento`, `testimonial`).
4. **Po skopiowaniu dostosuj blok:** kolory na tokeny marki, teksty po polsku, `lang="pl"`,
   kontrast 4,5:1, ceny w złotych.

## Przepisy

Wyszukanie cennika HTML i kopia do projektu:

```bash przepis
bloki-ui szukaj cennik --framework html --limit 2
bloki-ui kopiuj hyperui/marketing-pricing/1 ./sekcje
ls sekcje
# oczekiwane: (2 z 19; kategoria: cennik)
# oczekiwane: hyperui/marketing-pricing/1	HTML+Tailwind
# oczekiwane: hyperui-marketing-pricing-1.html
```

Ten sam cel w React i fraza spoza kategorii; brak wyników kończy się kodem 1:

```bash przepis
bloki-ui szukaj pricing --framework react --limit 1
bloki-ui szukaj bento --limit 1
bloki-ui szukaj nieistniejaca-fraza-xyz || echo "kod $?"
# oczekiwane: tailark/pricing/dusk-one	React
# oczekiwane: magicui/components/bento-grid	React
# oczekiwane: (0 z 0; kategoria: nieistniejaca-fraza-xyz)
# oczekiwane: kod 1
```

Kod bloku z nagłówkiem i liczba bloków HTML w kategoriach:

```bash przepis
bloki-ui pokaz hyperui/marketing-pricing/1 > blok.html
head -1 blok.html | cut -d'|' -f1,2
bloki-ui kategorie --framework html > kategorie.tsv
grep -E '^(przycisk|formularz)' kategorie.tsv | cut -f1
# oczekiwane: # hyperui/marketing-pricing/1 | HTML+Tailwind
# oczekiwane: przycisk
# oczekiwane: formularz
```

## Opcje `szukaj`

| Opcja | Działanie |
|---|---|
| `--framework html\|react\|vue\|svelte\|astro\|solid\|qwik` | framework bloku |
| `--biblioteka NAZWA` | jedna biblioteka (np. `hyperui`, `flowbite`, `tailark`) |
| `--ciemny` | bloki z wariantem ciemnym |
| `--limit N` | liczba wyników (domyślnie 40) |
| `--sciezki` | tylko ścieżki plików (do skryptów) |

Kategorie, biblioteki i ich zależności oraz dostosowanie cennika do polskich wymogów:
`references/biblioteki-i-dostosowanie.md`.

## Pułapki

- Bloki HyperUI mają w pliku pełny dokument HTML (`<html lang="en" class="dark">`); do projektu
  bierz tylko sekcję z `<body>` i popraw `lang`.
- daisyUI wymaga wtyczki `@plugin "daisyui"`, Preline — `preline.js`, Pines — Alpine.js, Tailblocks —
  klas Tailwind 3; bez nich blok działa tylko częściowo.
- Kolekcja jest stanem z 2026-09-29; po dodaniu biblioteki indeks przebudowuje `bloki-ui indeksuj`
  (zapis w katalogu programów — tylko administrator).

## Weryfikacja wyniku

Blok zbudowany w projekcie (Tailwind albo zależności React obecne), zrzut `shot-scraper` w szerokości
telefonu i komputera, kontrast i nawigacja klawiaturą sprawdzone (`pa11y`).

## Pliki paczki

- `references/biblioteki-i-dostosowanie.md` — czytaj, gdy wybierasz bibliotekę i framework albo
  dostosowujesz cennik, formularz lub stopkę do polskiego klienta.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `bloki-ui` · danaco-id-1063 · plik `SKILL.md`
