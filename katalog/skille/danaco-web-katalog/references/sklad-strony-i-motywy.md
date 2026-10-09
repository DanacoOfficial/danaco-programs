---
skill: danaco-web-katalog
danaco-id: danaco-id-0099
program: danaco-web-katalog
plik: references/sklad-strony-i-motywy.md
temat: "Decyzje Kit czy kolekcja czy od zera, skład strony głównej, dobór motywu i podmiana treści presetu"
---

# Skład strony, motywy i decyzje o źródle sekcji

## Kiedy czytać ten plik

Czytaj go, gdy po wyszukaniu przez `danaco-web-katalog` trzeba zdecydować, z którego zbioru wziąć sekcję
(Kit, kolekcja zewnętrzna czy pisanie od zera), gdy układasz kolejność sekcji strony głównej, dobierasz
motyw do branży i marki klienta albo przygotowujesz witrynę z presetu do oddania.

## Dwa zbiory przeszukiwane przez `danaco-web-katalog`

| Zbiór | Położenie | Zawartość |
|---|---|---|
| Danaco Web Kit | `/danaco-nexus/danaco-programs/zasoby/web/kit` | własny system Astro i Tailwind 4: 261 sekcji, 51 motywów, 12 presetów branżowych, 65 typów podstron |
| kolekcja zewnętrzna | `/danaco-nexus/danaco-programs/zasoby/web/kolekcja` | 1029 szablonów stron i 17 649 bloków z 54 bibliotek, każdy z licencją |

Cechy sekcji Kitu: sekcje nie znają motywu (znają tylko tokeny), mają schemat Zod, przykładowe dane po
polsku, działają bez JavaScriptu i spełniają WCAG 2.2 AA (kontrakt: `kit/KONTRAKT.md`).

## Decyzja: Kit, kolekcja czy od zera

1. **Kit pierwszy.** Sekcje są spójne: te same tokeny, odstępy i dostępność, więc strona złożona z Kitu
   wygląda jak jeden projekt. Gdy sekcja istnieje w kilku wariantach (pole `warianty`), wybierz wariant,
   zamiast pisać nową.
2. **Kolekcja, gdy Kit nie ma odpowiednika.** Blok z kolekcji traktuj jako wzór: przepisz go na kontrakt
   Kitu (tokeny zamiast kolorów, `props` ze schematem, bez zewnętrznych skryptów). Wklejony bez zmian blok
   daisyUI lub flowbite w witrynie z Kitu to drugi system stylów.
3. **Licencja przed użyciem.** Licencje MIT, Apache-2.0, ISC i CC0-1.0 nie nakładają warunków. Na liście
   poleceniem `biblioteki` są też licencje restrykcyjne: `aceternity` (zakaz redystrybucji plików
   źródłowych) i `animate-ui` (MIT z Commons Clause). Wpis `[brak licencji]` oznacza wszystkie prawa
   zastrzeżone, a nie „wolne”.
4. **Od zera dopiero, gdy nic nie pasuje.** Nowa sekcja według `KONTRAKT.md` (pliki `Section.astro`,
   `schema.ts`, `example.json`, `meta.json`), żeby dało się ją dodać do Kitu.

## Skład strony głównej

Kolejność sekcji odpowiada pytaniom odwiedzającego:

1. hero: co to jest i dla kogo, jedno główne wezwanie (CTA);
2. dowód: logotypy klientów, liczby, opinie (czy inni ufają);
3. problem i korzyści: po co mi to, 3 do 6 punktów, nie lista funkcji;
4. jak to działa albo funkcje: czy to dla mnie;
5. cennik albo „od czego zależy cena”: ile to kosztuje;
6. FAQ: obiekcje;
7. końcowe CTA i stopka z danymi kontaktowymi.

Zasady:

- jedno główne CTA w kilku miejscach strony, z tą samą etykietą,
- drugie CTA (na przykład „Zobacz cennik”) wizualnie słabsze,
- jedna sekcja `hero` z jednym `h1` na stronę (sekcje `hero` mają pole `headingLevel`).

## Dobór motywu

- Wybieraj według branży i charakteru marki klienta, nie według ulubionego koloru. Pomagają polecenia
  `danaco-web-katalog motywy` i `presety` oraz pole `recommendedThemes` w `meta.json` presetu.
- Zmiana motywu to zmiana jednej linii `site.theme`. Dlatego najpierw zbuduj witrynę, potem porównaj 2 do 3
  motywy na zrzutach (`danaco-web-katalog sciezka` albo `shot-scraper`).
- Kolory marki klienta wprowadzaj, kopiując motyw i zmieniając `tokens.css`. Kontrakt wymaga kontrastu co
  najmniej 4,5:1 w trybie jasnym i ciemnym; po zmianie sprawdź go (`pa11y`).
- Przy wyszukiwaniu motywu na zrzutach użyj `--tryb light` lub `--tryb dark` oraz `--urzadzenie desktop` lub
  `phone`.

## Treść presetu

Preset zawiera realistyczną treść przykładową z fikcyjną firmą (w presecie `saas`: „Planora”,
`planora-przyklad.pl`). Przed oddaniem witryny sprawdź:

```bash
grep -ri planora content site.yaml
```

Wynik musi być pusty. Po zbudowaniu sprawdź także `dist`: `grep -rli planora dist | wc -l` ma dać 0.

## Sekcja na stronie

Sekcję dodajesz do `site.yaml` jako wpis strony:

```yaml
pages:
  - { path: /, type: home, sections: [{ use: pricing/tiers, props: {variant: cards} }] }
```

Pełne `props` bierz z polecenia `danaco-web-katalog pokaz ID --json`, pole `przyklad_props`. Pole `uzycie`
w wyniku wyszukiwania zawiera gotowy fragment `{use: ..., props: {...}}`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `danaco-web-katalog` · danaco-id-0099 · plik `references/sklad-strony-i-motywy.md`
