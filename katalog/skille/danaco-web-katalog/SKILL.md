---
name: danaco-web-katalog
description: "danaco-web-katalog — wyszukiwarka Danaco Web Kit (261 sekcji, 51 motywów, 12 presetów, 65 typów podstron) i kolekcji zewnętrznej (1029 szablonów, 17 649 bloków z 54 bibliotek jak shadcn/ui, daisyUI, flowbite, hyperui) z licencjami i zrzutami ekranu. Sięgaj po ten skill ZAWSZE przed napisaniem od zera jakiejkolwiek sekcji strony (hero, cennik, stopka, formularz, siatka produktów itd.) — najpierw sprawdź, czy gotowy komponent już istnieje w katalogu, zamiast tworzyć duplikat; też gdy trzeba dobrać motyw kolorystyczny/typograficzny do nowego projektu, znaleźć preset całej witryny do konkretnej branży, złożyć witrynę z Kitu i sprawdzić jej jakość, albo znaleźć gotowy blok UI z konkretnej biblioteki (shadcn, daisyUI, flowbite...) razem z jego licencją."
---

# danaco-web-katalog — wybór klocków i złożenie witryny z Danaco Web Kit

Katalog przeszukuje dwa zbiory:
- **Danaco Web Kit** (`/danaco/programy/zasoby/web/kit`) — własny system Astro + Tailwind 4:
  261 sekcji, 51 motywów (tokeny kolorów, krojów, promieni, ruchu), 12 presetów branżowych (cała
  mapa strony z treścią), 65 typów podstron. Sekcje nie znają motywu (tylko tokeny), mają schemat
  Zod, przykładowe dane po polsku, działają bez JS, WCAG 2.2 AA (kontrakt: `kit/KONTRAKT.md`).
- **Kolekcja zewnętrzna** (`/danaco/programy/zasoby/web/kolekcja`) — 1029 szablonów stron i
  17 649 bloków z 54 bibliotek, każdy z licencją.

Sprawdzone 02.10.2026 na danaco-nexus: wyszukiwanie natychmiastowe; złożenie witryny z presetu
`saas` z motywem `saas-bright` według przepisu Kitu — 96 stron, instalacja 3,2 s, budowa 9,8 s;
kontrola wyniku vnu, lychee, pa11y (sekcja 5).

## 1. Polecenia

```
danaco-web-katalog szukaj FRAZA… [--kolekcja] [--rodzaj sekcja|motyw|preset|typ|szablon|blok]
                   [--kategoria K] [--tag T] [--motyw M] [--tryb light|dark] [--urzadzenie desktop|phone]
                   [--biblioteka B] [--licencja MIT|Apache-2.0|ISC|CC0-1.0] [--limit N] [--json]
danaco-web-katalog pokaz ID [--json]       # pola: id, nazwa, opis, kategoria, warianty, tagi, pliki, przyklad_props, uzycie, zrzuty
danaco-web-katalog sekcje|motywy|presety|typy|szablony|bloki|biblioteki|kategorie|statystyki
danaco-web-katalog sciezka                  # przeglądarka HTML katalogu (zrzuty wszystkich sekcji)
```
- `szukaj` bez `--kolekcja`/`--rodzaj blok|szablon` przeszukuje **tylko Kit** — pusty wynik nie
  znaczy, że nic nie ma.
- Wynik tekstowy skraca opisy; do skryptu zawsze `--json` (pełne ścieżki).
- Szablony archiwalne ukryte (`--wszystkie`, `--tier`).
- `odswiez` przebudowuje indeks i miniatury w katalogu programów — tylko na zlecenie koordynatora.

Przykład: `szukaj cennik --limit 4` → `pricing/billing-toggle` (przełącznik miesięcznie/rocznie bez
JS, `:has()`), `pricing/legal-fees` (widełki kancelarii), `pricing/tiers`, `pricing/price-list`; każda
pozycja z gotowym `użycie: {use: pricing/tiers, props: {variant: cards}}` do `site.yaml`.

## 2. Decyzje: Kit, kolekcja czy od zera

1. **Kit pierwszy.** Sekcje są spójne (te same tokeny, odstępy, dostępność); strona złożona z Kitu
   wygląda jak jeden projekt. Gdy sekcja istnieje w kilku wariantach (`warianty`), wybierz wariant,
   zamiast pisać nową.
2. **Kolekcja — gdy Kit nie ma odpowiednika.** Blok z kolekcji traktuj jako wzór: przepisz go na
   kontrakt Kitu (tokeny zamiast kolorów, props ze schematem, bez zewnętrznych skryptów). Wklejony
   bez zmian blok daisyUI/flowbite w witrynie z Kitu to drugi system stylów.
3. **Licencja przed użyciem.** MIT/Apache/ISC/CC0 — bez warunków. Na liście `biblioteki` są licencje
   restrykcyjne (np. `aceternity` — zakaz redystrybucji plików źródłowych, `animate-ui` — MIT +
   Commons Clause). `[brak licencji]` = wszystkie prawa zastrzeżone, nie „wolne”.
4. **Od zera** — dopiero gdy nic nie pasuje; nowa sekcja według `KONTRAKT.md` (Section.astro,
   schema.ts, example.json, meta.json) — wtedy da się ją dodać do Kitu.

## 3. Skład strony — co odróżnia dobrą witrynę od zlepka sekcji

**Strona główna / landing — kolejność odpowiadająca pytaniom odwiedzającego:**
1. hero — co to jest i dla kogo, jedno główne wezwanie (CTA);
2. dowód — logotypy klientów, liczby, opinie (czy inni ufają);
3. problem → korzyści (po co mi to), 3–6 punktów, nie lista funkcji;
4. jak to działa / funkcje (czy to dla mnie);
5. cennik albo „od czego zależy cena” (ile kosztuje);
6. FAQ (obiekcje);
7. końcowe CTA i stopka z danymi kontaktowymi.
Jedno główne CTA w kilku miejscach strony, ta sama etykieta; drugie (np. „Zobacz cennik”) wizualnie
słabsze. Jedna sekcja `hero` z `h1` na stronę (sekcje hero mają `headingLevel`).

**Motyw:** wybieraj według branży (`motywy`, `presety` → `recommendedThemes` w `meta.json` presetu)
i charakteru marki klienta, nie według ulubionego koloru. Zmiana motywu = zmiana jednej linii
`site.theme` — dlatego najpierw zbuduj, potem porównaj 2–3 motywy na zrzutach (`sciezka` albo
`shot-scraper`). Kolory marki klienta wprowadzaj, kopiując motyw i zmieniając `tokens.css` —
kontrakt wymaga kontrastu ≥ 4,5:1 w trybie jasnym i ciemnym; po zmianie sprawdź (sekcja 5).

**Treść:** preset zawiera realistyczną treść przykładową z fikcyjną firmą (w `saas`: „Planora”,
`planora-przyklad.pl`). Przed oddaniem: `grep -ri planora content site.yaml` = 0 trafień.

## 4. Przepis — witryna z presetu (sprawdzony)

Według `kit/core/README.md`, z jedną poprawką (instalacja):
```bash
K=/danaco/programy/zasoby/web/kit; W="$PROJEKTY/klient-www"; M=saas-bright
mkdir -p "$W"
rsync -a --exclude node_modules --exclude demo --exclude src/pages/preview \
  --exclude README.md --exclude SZKIELET-GOTOWY.md "$K/core/" "$W/"
cp -r "$K/sections" "$W/sections"; mkdir -p "$W/themes" && cp -r "$K/themes/$M" "$W/themes/$M"
cp "$K/presets/saas/site.yaml" "$W/" && cp -r "$K/presets/saas/content" "$W/content"
cd "$W"
cat > danaco.config.mjs <<EOF
export default { sectionsDir: "./sections", themesDir: "./themes", contentDir: "./content",
  siteFile: "./site.yaml", defaultTheme: "$M", themes: ["$M"], preview: false };
EOF
sed -i 's#@source "../../../sections";#@source "../../sections";#' src/styles/global.css
sed -i 's#\.\./sections#sections#g; s#\.\./themes#themes#g' tsconfig.json
pnpm install --prefer-offline      # 3,2 s; README Kitu podaje --offline — kończy się „Failed to resolve … package mirror”
pnpm build                         # 96 stron w 9,8 s → dist/
```
Potem: `site.yaml` (nazwa, adres, kontakt, `site.theme`), `package.json` (`name`), treść w `content/`.
Podgląd: `pnpm dev --host 127.0.0.1 --port PORT` (port z puli zadania; zatrzymaj po teście).
Sekcja na stronie: `pages: - { path: /, type: home, sections: [{ use: pricing/tiers, props: {variant: cards, …} }] }`
— pełne `props` bierz z `pokaz ID --json` → `przyklad_props`.

Kit i kolekcja są tylko do odczytu — zawsze kopiuj do projektu.

## 5. Kontrola jakości witryny

| Kontrola | Polecenie | Wynik na witrynie testowej |
|---|---|---|
| budowa bez błędów | `pnpm build; echo $?` | 0, 96 stron |
| poprawność HTML | `vnu --errors-only --skip-non-html dist 2>&1 \| grep -v 'CSS:'` | 866 zgłoszeń CSS to fałszywe alarmy (vnu nie zna `animation-timeline`, `animation-range` — animacji przewijania); poza CSS: 12 × „h3 not allowed as child of span” na `/integracje` (błąd w typie podstrony Kitu `integrations.astro`) |
| linki wewnętrzne | `lychee --offline --root-dir "$PWD/dist" --no-progress dist` | 9024 linki, 0 błędów, 0,2 s |
| dostępność | `pa11y --standard WCAG2AA "file://$PWD/dist/index.html"` | „No issues found!” |
| resztki presetu | `grep -rli NAZWA_Z_PRESETU dist \| wc -l` | 0 po podmianie treści |
| wygląd | `shot-scraper` / Playwright: zrzut 360 px i 1440 px, tryb jasny i ciemny | brak poziomego przewijania, czytelne CTA |
| wydajność | `lighthouse` (skill), cel ≥ 90 dla wydajności i dostępności | — |

Błędy znalezione w samym Kicie zgłaszaj koordynatorowi (Kit jest wspólny) — w projekcie popraw kopię.

## 6. Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `szukaj` nic nie znajduje | przeszukuje tylko Kit | `--kolekcja` lub `--rodzaj blok` |
| `pnpm install --offline`: `Failed to resolve … package mirror` | brak metadanych w pamięci podręcznej | `--prefer-offline` |
| budowa nie widzi sekcji / motywu | nie poprawione ścieżki w `global.css`, `tsconfig.json`, `danaco.config.mjs` | przepis z sekcji 4 |
| strona wygląda jak kilka różnych stron | bloki z kolekcji bez przepisania na tokeny | przepisz na kontrakt Kitu |
| w witrynie klienta nazwa „Planora” | treść presetu nie podmieniona | `grep -ri` przed oddaniem |
| blok z licencją restrykcyjną u klienta | nie sprawdzono `biblioteki` | `--licencja MIT` przy szukaniu |
| setki błędów CSS w vnu | nowoczesne właściwości CSS | filtruj `CSS:`; oceniaj błędy HTML |

## 7. Łączenie z innymi programami

`danaco-zasoby` (biblioteki npm, kroje, ilustracje, 3D, Lottie), `danaco-ikona` (ikony do sekcji),
`danaco-kroj` (Google Fonts), `vnu`, `lychee`, `pa11y`, `axe`, `lighthouse` (kontrola), `shot-scraper`
(zrzuty), `pagefind` (wyszukiwarka — w Kicie wbudowana).

Licencja: narzędzie i Kit — własność Danaco; kolekcja — licencja per pozycja (`pokaz`, `biblioteki`).
