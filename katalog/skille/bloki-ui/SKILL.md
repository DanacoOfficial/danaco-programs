---
name: bloki-ui
description: "Wyszukuje i kopiuje gotowe bloki stron i komponenty z indeksu 17 605 pozycji w 51 aktualnych bibliotekach (shadcn, Tailark, Chakra, Origin UI, Magic UI, Mantine UI, Tremor i inne) po kategorii, frameworku (HTML z Tailwind, React, Vue, Svelte, Astro) i bibliotece, lokalnie bez sieci. Pięć przestarzałych bibliotek (daisyUI, Flowbite, HyperUI, Meraki UI, Tailblocks) jest wycofanych i nie zwraca wyników. Używaj zawsze, gdy zadanie brzmi: potrzebna sekcja hero, cennik, FAQ, stopka, nawigacja, formularz logowania, karta produktu, koszyk, dashboard, opinie albo pusty stan, znajdź gotowy blok do strony albo aplikacji, także gdy użytkownik nie wymienia bloki-ui."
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

`bloki-ui` przeszukuje `/danaco-nexus/danaco-programs/zasoby/web/bloki-ui/indeks.tsv` (19 727 wierszy, z czego
17 605 aktualnych; kolumny m.in. biblioteka, kategoria, framework, ścieżka, id, kategoria źródłowa, nazwa, ciemny, stan)
i wypisuje albo kopiuje kod bloku. Pliki leżą w kolekcji `zasoby/web/kolekcja/bloki` oraz
w `zasoby/web/bloki-ui/{chakra-ui,originui-mit}`. Działa bez sieci.

| Polecenie | Działanie |
|---|---|
| `szukaj <kategoria\|fraza> [opcje]` | lista: id, framework, nazwa, ścieżka; kod 1 przy braku wyników |
| `pokaz <id>` | kod bloku na stdout z nagłówkiem (id, framework) |
| `kopiuj <id> <katalog>` | plik bloku do projektu (nazwa z id) |
| `kategorie [--framework F]` | liczba bloków w każdej kategorii |
| `biblioteki` | biblioteki z liczbą bloków i frameworkiem |

Wycofane (stan `wycofany`, od 10.10.2026, decyzja właściciela): daisyUI, Flowbite, HyperUI, Meraki UI i Tailblocks —
przestarzały język wizualny (2 122 bloki). Pliki leżą na dysku, ale wyszukiwanie ich nie zwraca. Gotowce mają być
na współczesnym poziomie: po bloki HTML z Tailwindem sięgnij do Preline, Mamba UI lub Pines, a po React do
shadcn v4, Tailark i Launch UI. Opcja `--wycofane` odsłania wycofane pozycje (tylko do porównań).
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
bloki-ui kopiuj mamba-ui/pricing/pricing1 ./sekcje
ls sekcje
# oczekiwane: (2 z 5; kategoria: cennik)
# oczekiwane: mamba-ui/pricing/pricing1	HTML+Tailwind
# oczekiwane: mamba-ui-pricing-pricing1.html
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
bloki-ui pokaz mamba-ui/pricing/pricing1 > blok.html
head -1 blok.html | cut -d'|' -f1,2
bloki-ui kategorie --framework html > kategorie.tsv
grep -E '^(przycisk|formularz)' kategorie.tsv | cut -f1
# oczekiwane: # mamba-ui/pricing/pricing1 | HTML+Tailwind
# oczekiwane: przycisk
# oczekiwane: formularz
```

Wycofana biblioteka nie zwraca wyników, dopóki nie podasz `--wycofane`:

```bash przepis
bloki-ui szukaj cennik --biblioteka hyperui --limit 1 || echo "kod $?"
bloki-ui szukaj cennik --biblioteka hyperui --wycofane --limit 1 > wycofane.tsv
cut -f1 wycofane.tsv
# oczekiwane: (0 z 0; kategoria: cennik)
# oczekiwane: kod 1
# oczekiwane: hyperui/marketing-pricing/1
```

## Opcje `szukaj`

| Opcja | Działanie |
|---|---|
| `--framework html\|react\|vue\|svelte\|astro\|solid\|qwik` | framework bloku |
| `--biblioteka NAZWA` | jedna biblioteka (np. `tailark`, `preline`, `mantine-ui`) |
| `--wycofane` | dołącza wycofane biblioteki (daisyUI, Flowbite, HyperUI, Meraki UI, Tailblocks) |
| `--ciemny` | bloki z wariantem ciemnym |
| `--limit N` | liczba wyników (domyślnie 40) |
| `--sciezki` | tylko ścieżki plików (do skryptów) |

Kategorie, biblioteki i ich zależności oraz dostosowanie cennika do polskich wymogów:
`references/biblioteki-i-dostosowanie.md`.

## Pułapki

- Bloków HTML z Tailwindem jest po wycofaniu mało (cennik 5, hero 5, stopka 5); szerszy wybór mają React
  i Vue. Gdy potrzebny jest układ HTML, rozważ blok React jako wzór i przepisz go.
- Preline wymaga `preline.js`, Pines — Alpine.js; bez nich blok działa tylko częściowo.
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
