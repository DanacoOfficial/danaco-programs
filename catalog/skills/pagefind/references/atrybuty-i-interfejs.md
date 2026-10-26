---
skill: pagefind
danaco-id: danaco-id-1245
program: pagefind
plik: references/atrybuty-i-interfejs.md
temat: "Atrybuty data-pagefind-*, plik pagefind.yml, interfejs PagefindUI, strony wielojęzyczne i wdrożenie"
---

# Atrybuty, konfiguracja i interfejs Pagefind

Kiedy czytać ten plik: gdy trzeba sterować tym, co trafia do indeksu (atrybuty), ustawić sortowanie
albo wagi, wstawić interfejs wyszukiwarki do szablonu, obsłużyć stronę wielojęzyczną albo zapisać
opcje w pliku konfiguracji projektu.

## Atrybuty w HTML

| Atrybut | Działanie |
|---|---|
| `data-pagefind-body` | element z treścią do indeksu; gdy jest na którejkolwiek stronie, strony bez niego są pomijane |
| `data-pagefind-ignore` | element i jego dzieci poza indeksem (`="all"` usuwa też filtry i metadane z wnętrza) |
| `data-pagefind-meta="autor"` | metadana z tekstu elementu; `="autor[content]"` z atrybutu `content` |
| `data-pagefind-filter="kategoria"` | filtr z tekstu elementu (tekst trafia też do treści) |
| `data-pagefind-filter="kategoria[content]"` | filtr z atrybutu, np. w `<meta>` — bez śladu w treści |
| `data-pagefind-sort="data[content]"` | klucz sortowania (`pagefind.search("x", { sort: { data: "desc" } })`) |
| `data-pagefind-weight="10"` | waga elementu (nagłówki domyślnie mają wyższą) |
| `data-pagefind-index-attrs="title,alt"` | indeksuje wartości wskazanych atrybutów elementu |

Tytuł wyniku pochodzi z pierwszego `<h1>` w treści, a gdy go brak — z `<title>`; nadpisanie:
`data-pagefind-meta="title"`. Obraz wyniku: `data-pagefind-meta="image[src]"` na `<img>`.

## Plik konfiguracji

`pagefind.yml` (albo `.toml`, `.json`) w katalogu, z którego uruchamiasz program, zastępuje opcje
wiersza poleceń; sprawdzone 2026-10-10:

```yaml
site: public
force_language: pl
exclude_selectors:
  - ".reklama"
```

Każda opcja ma też zmienną środowiskową `PAGEFIND_<NAZWA>` (np. `PAGEFIND_SITE=public`).

## Strona wielojęzyczna

Pagefind tworzy osobny indeks dla każdej wartości `lang` (komunikat `Discovered 2 languages: en, pl`,
pliki `wasm.en.pagefind`, `wasm.pl.pagefind`). Interfejs wybiera indeks według `lang` strony, na
której działa, więc wyszukiwarka na stronie polskiej nie pokaże stron angielskich. Gdy jedna
wyszukiwarka ma obejmować wszystko, indeksuj z `--force-language` (kosztem odmiany słów).

## Interfejs PagefindUI

```html
<link href="/pagefind/pagefind-ui.css" rel="stylesheet">
<script src="/pagefind/pagefind-ui.js"></script>
<div id="szukaj"></div>
<script>
  new PagefindUI({
    element: "#szukaj",
    showSubResults: true,
    showImages: false,
    resetStyles: false,
    translations: { placeholder: "Szukaj w serwisie", zero_results: "Brak wyników dla [SEARCH_TERM]" }
  });
</script>
```

- Wygląd zmieniaj zmiennymi CSS `--pagefind-ui-primary`, `--pagefind-ui-text`,
  `--pagefind-ui-background`, `--pagefind-ui-border`, `--pagefind-ui-font`.
- Interfejs bez gotowego wyglądu: `pagefind-modular-ui.js` albo `pagefind-component-ui.js`;
  własny interfejs: `const pagefind = await import("/pagefind/pagefind.js")`, potem
  `pagefind.search(fraza)` i `await wynik.data()` dla każdego wyniku.
- Strona pod podkatalogiem (`https://domena/docs/`): `baseUrl: "/docs/"` w `PagefindUI`.

## Wdrożenie

1. Budowa strony (`zola build`, `hugo --minify`, `npx astro build`).
2. `pagefind --site <katalog>` — kod różny od 0 zatrzymuje wdrożenie.
3. Kontrola kilku zapytań skryptem `scripts/pagefind-szukaj.mjs`.
4. Wysyłka całego katalogu razem z `pagefind/`; pliki indeksu mają w nazwach skróty, więc można je
   cache'ować długo, a `pagefind-entry.json` krótko.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pagefind` · danaco-id-1245 · plik `references/atrybuty-i-interfejs.md`
