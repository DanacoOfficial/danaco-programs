---
name: pagefind
description: "Dodaje wyszukiwarkę do gotowej strony statycznej (Pagefind 1.5 extended, jedna binarka Rust): indeksuje zbudowany HTML z Hugo, Zoli, Astro, Starlight albo czystego HTML, z odmianą polskich słów, filtrami i metadanymi, a wynik działa w przeglądarce bez serwera i bez bazy. Używaj zawsze, gdy zadanie brzmi: dodaj wyszukiwarkę do strony statycznej, szukajka do bloga albo dokumentacji, indeks wyszukiwania po polsku, filtrowanie wpisów po kategorii, sprawdź, co znajduje wyszukiwarka witryny, także gdy użytkownik nie wymienia Pagefind."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1245
  program: pagefind
  dziedzina: web
  plik: SKILL.md
  wersja-programu: "1.5.2"
---

# pagefind — wyszukiwarka dla strony statycznej

Pagefind czyta zbudowane pliki HTML (`public/`, `dist/`), dzieli treść na słowa z odmianą dla języka
strony (atrybut `lang`; polski ma własny moduł `wasm.pl.pagefind`) i zapisuje do `<witryna>/pagefind/`
indeks w kawałkach oraz gotowy interfejs (`pagefind-ui.js`, `pagefind-ui.css`, komponenty).
Przeglądarka pobiera tylko potrzebne fragmenty indeksu, więc wyszukiwarka działa na hostingu
statycznym bez serwera aplikacji. Na serwerze jest wariant extended (także języki CJK).

## Kiedy pagefind, a kiedy inny program

- **pagefind** — wyszukiwarka do witryny z `zola`, `hugo`, `astro-nowy` albo ręcznego HTML; zawsze
  po budowie strony, jako ostatni krok przed wdrożeniem.
- **starlight-nowy** — portal dokumentacji ma Pagefind wbudowany; nie uruchamiaj go drugi raz.
- **meilisearch** — wyszukiwanie z serwerem: duży katalog produktów, literówki na żywo, dane zmieniane
  bez przebudowy strony.
- Wbudowany indeks Zoli nie obsługuje polskiego (`build_search_index = false`), dlatego tam pagefind.

## Zasady pracy

1. **Indeksuj zbudowaną stronę, nie źródła.** `pagefind --site public` po `zola build` albo
   `hugo`; każda przebudowa kasuje `pagefind/` w `public/`, więc pagefind uruchamiaj po każdej budowie.
2. **Oznacz treść atrybutem `data-pagefind-body`.** Gdy choć jedna strona go ma, strony bez niego
   są pomijane, a menu, stopka i baner nie trafiają do wyników. Bez atrybutu indeksowany jest cały
   `<body>`. Fragmenty do pominięcia: `data-pagefind-ignore`.
3. **`lang` w `<html>` decyduje o odmianie słów.** `lang="pl"` sprawia, że zapytanie `kawa` znajduje
   `kawę` i `kawy`. Brak `lang` daje indeks `unknown` bez odmiany; `--force-language pl` naprawia to
   bez zmiany szablonów.
4. **Filtry i metadane podawaj w `<meta>`.** Tekst elementu z `data-pagefind-filter` trafia też do
   treści i wycinka wyniku; forma `<meta data-pagefind-filter="kategoria[content]" content="...">`
   dodaje filtr bez zaśmiecania treści.
5. **Sprawdź wyszukiwanie przed wdrożeniem** skryptem `$SKILL_DIR/scripts/pagefind-szukaj.mjs`
   (Node, serwer na 127.0.0.1, ten sam moduł `pagefind.js`, którego używa przeglądarka).

## Przepisy

Indeks polskiej strony z `data-pagefind-body` i odmianą słów:

```bash przepis
mkdir -p public/blog
printf '<!doctype html><html lang="pl"><head><meta charset="utf-8"><title>Kawiarnia</title></head><body><nav>Menu</nav><main data-pagefind-body><h1>Kawiarnia Aroma</h1><p>Parzymy kawę z Etiopii.</p></main></body></html>\n' > public/index.html
printf '<!doctype html><html lang="pl"><head><meta charset="utf-8"><title>Blog</title></head><body><main data-pagefind-body><h1>Jak parzyć kawy</h1><p data-pagefind-ignore>Reklama</p><p>Drip krok po kroku.</p></main></body></html>\n' > public/blog/index.html
pagefind --site public | grep -E 'Discovered|Indexed [0-9]+ pages'
node "$SKILL_DIR/scripts/pagefind-szukaj.mjs" public kawa > wyniki.txt
head -1 wyniki.txt
node "$SKILL_DIR/scripts/pagefind-szukaj.mjs" public reklama
# oczekiwane: Discovered 1 language: pl
# oczekiwane: Indexed 2 pages
# oczekiwane: wyniki: 2
# oczekiwane: wyniki: 0
```

Filtr kategorii z `<meta>` i wyszukiwanie po samym filtrze:

```bash przepis
mkdir -p public/porady
printf '<!doctype html><html lang="pl"><head><meta charset="utf-8"><title>Porada</title><meta data-pagefind-filter="kategoria[content]" content="poradnik"></head><body><main data-pagefind-body><p>Mielenie ziaren.</p></main></body></html>\n' > public/porady/index.html
printf '<!doctype html><html lang="pl"><head><meta charset="utf-8"><title>Start</title></head><body><main data-pagefind-body><p>Mielenie kawy.</p></main></body></html>\n' > public/index.html
pagefind --site public --quiet
node "$SKILL_DIR/scripts/pagefind-szukaj.mjs" public - kategoria=poradnik
# oczekiwane: wyniki: 1
# oczekiwane: /porady/	Porada	Mielenie ziaren.
```

Strona bez `lang`, wymuszony język i pusty katalog (kod 1, budowa wdrożenia musi się zatrzymać):

```bash przepis
mkdir -p public puste
printf '<html><body><p>Kawy parzone w dripie.</p></body></html>\n' > public/index.html
pagefind --site public | grep -o 'Discovered 1 language: unknown'
pagefind --site public --force-language pl | grep -o 'Discovered 1 language: pl'
pagefind --site puste > log.txt 2>&1 || echo "kod $?"
grep -o 'not able to build an index' log.txt | head -1
# oczekiwane: language: unknown
# oczekiwane: language: pl
# oczekiwane: kod 1
# oczekiwane: not able to build an index
```

Witryna Zoli i interfejs wyszukiwania w szablonie (fragment do `templates/base.html` i budowa):

```bash
zola build && pagefind --site public
```

```html
<link href="/pagefind/pagefind-ui.css" rel="stylesheet">
<script src="/pagefind/pagefind-ui.js"></script>
<div id="szukaj"></div>
<script>new PagefindUI({ element: "#szukaj", showSubResults: true, translations: { placeholder: "Szukaj" } });</script>
```

## Opcje używane na co dzień

| Opcja | Działanie |
|---|---|
| `--site KATALOG` | katalog zbudowanej strony (wymagany) |
| `--output-subdir NAZWA` | inny podkatalog indeksu zamiast `pagefind/` |
| `--glob WZORZEC` | pliki do indeksu, domyślnie `**/*.{html}` |
| `--force-language KOD` | jeden język dla całej strony (ISO 639-1) |
| `--root-selector`, `--exclude-selectors` | zakres treści bez zmiany szablonów |
| `--serve` | podgląd strony z indeksem (proces w tle — zakończ go sam) |
| `--quiet`, `--silent`, `--logfile PLIK` | mniej komunikatów, dziennik do pliku |

Atrybuty HTML, interfejs, wiele języków i wdrożenie: `references/atrybuty-i-interfejs.md`.

## Pułapki

- Ponowne uruchomienie z innymi opcjami (`--glob`, `--force-language`) nadpisuje cały indeks;
  zawsze indeksuj całą stronę jednym poleceniem.
- Wyniki niosą adresy względem katalogu witryny; strona publikowana pod podkatalogiem wymaga
  `baseUrl` w `PagefindUI` albo `pagefind.options({ basePath })`.
- `pagefind/` w źródłach (np. `static/`) trafi do witryny i zostanie zastąpiony przy indeksowaniu;
  nie kopiuj indeksu ręcznie.

## Weryfikacja wyniku

Kod 0, komunikat `Discovered … language: pl` dla polskiej strony, liczba stron zgodna z liczbą
podstron z treścią, zapytania kontrolne skryptem paczki zwracają oczekiwane strony, a fraza z menu
albo reklamy — zero wyników.

## Pliki paczki

- `scripts/pagefind-szukaj.mjs` — zapytanie do gotowego indeksu z Node (fraza albo `-` i filtry
  `nazwa=wartość`); użyj do kontroli przed wdrożeniem i w testach.
- `references/atrybuty-i-interfejs.md` — czytaj, gdy konfigurujesz atrybuty `data-pagefind-*`,
  sortowanie, wagi, interfejs `PagefindUI`, stronę wielojęzyczną albo plik `pagefind.yml`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pagefind` · danaco-id-1245 · plik `SKILL.md`
