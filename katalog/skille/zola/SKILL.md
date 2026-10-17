---
name: zola
description: "Buduje statyczne witryny, blogi i dokumentację z Markdown i szablonów Tera jedną binarką Zola 0.23 (bez Node, bez bazy danych): Sass, kanały Atom, mapa witryny, taksonomie, skalowanie obrazów, kontrola odnośników wewnętrznych. Używaj zawsze, gdy zadanie brzmi: postaw stronę statyczną, wizytówkę, blog, prostą dokumentację do hostowania, zamień Markdown na stronę WWW, zbuduj public/ do wdrożenia za Caddy, także gdy użytkownik nie wymienia Zoli."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1121
  program: zola
  dziedzina: web
  plik: SKILL.md
  wersja-programu: "0.23.6"
---

# zola — generator stron statycznych

Zola czyta Markdown z frontmatterem TOML (`+++`), renderuje go szablonami Tera (składnia jak Jinja2)
i zapisuje gotową witrynę do `public/`: HTML, CSS z Sass, `sitemap.xml`, `robots.txt`, `atom.xml`,
`404.html`. Jedna binarka, budowa małej witryny trwa kilkadziesiąt milisekund, więc pętla
„zmiana — build — sprawdzenie” jest praktycznie natychmiastowa.

## Kiedy zola, a kiedy inny program

- **zola** — wizytówka, blog, prosta dokumentacja; projekt bez `node_modules`, szablony w jednym
  spójnym języku (Tera).
- **hugo** — duża witryna, wielojęzyczność, potoki zasobów i obróbka obrazów na dużą skalę.
- **starlight-nowy** — portal dokumentacji z nawigacją, wyszukiwarką i trybem ciemnym od razu.
- **pagefind** — wyszukiwarka do gotowej witryny; wbudowany indeks Zoli nie obsługuje polskiego.
- Strona z kontami, formularzami przetwarzanymi na serwerze albo panelem redakcyjnym to nie zadanie
  dla generatora statycznego (CMS z bazą, np. `wagtail`, `ghost`).

## Zasady pracy

1. **Nie używaj `zola init`.** To kreator interaktywny: bez TTY kończy się błędem, a tekst podany
   na stdin bierze za kolejne odpowiedzi i po cichu tworzy projekt z przypadkowymi wartościami.
   Szkielet twórz skryptem `$SKILL_DIR/scripts/zola-szkielet.sh <katalog> [base_url]`.
2. **Kontrolą jakości jest `zola build` z kodem 0**, nie `zola check`. `check` wykrywa zepsute
   odnośniki `@/…`, ale nie renderuje szablonów, więc brak szablonu albo pętla po polu `undefined`
   wychodzi dopiero przy `build`.
3. **Witryna po polsku: `build_search_index = false`.** Przy `default_language = "pl"` i włączonym
   indeksie build kończy się błędem `Tried to build search index for language pl which is not
   supported`. Wyszukiwarkę dodaj programem `pagefind` po budowie.
4. **Adresy tylko przez `get_url(path=…)` i `page.permalink`.** Wtedy `--base-url` przełącza
   wszystkie odnośniki na adres podglądu bez edycji `zola.toml`.

## Przepisy

Szkielet i pierwsza budowa (skrypt tworzy `zola.toml`, treść, szablony `base`, `index`, `section`,
`wpis` i Sass):

```bash przepis
bash "$SKILL_DIR/scripts/zola-szkielet.sh" strona https://example.com
zola --root strona build
ls strona/public strona/public/blog
# oczekiwane: sitemap.xml
# oczekiwane: pierwszy-wpis
```

Kontrola odnośników wewnętrznych przed publikacją — zepsuty odnośnik daje kod 1:

```bash przepis
bash "$SKILL_DIR/scripts/zola-szkielet.sh" strona >/dev/null
printf '+++\ntitle = "Zły"\n+++\n[odnośnik](@/nie-ma.md)\n' > strona/content/zly.md
if zola --root strona check 2>bledy.txt; then echo "check przeszedł"; else echo "check zwrócił $?"; fi
grep -o 'Broken relative link[^`]*`[^`]*`' bledy.txt
# oczekiwane: check zwrócił 1
# oczekiwane: Broken relative link `@/nie-ma.md`
```

Budowa pod adres podglądu do innego katalogu (katalog wyjściowy nie może istnieć, inaczej `--force`):

```bash przepis
bash "$SKILL_DIR/scripts/zola-szkielet.sh" strona >/dev/null
cd strona && zola build --base-url http://127.0.0.1:1111 --output-dir ../podglad --minify
grep -o 'href=[^ >]*style.css' ../podglad/index.html
# oczekiwane: http://127.0.0.1:1111/style.css
```

Taksonomia bez szablonów: `check` przechodzi, `build` się przerywa — dlatego zawsze kończ na `build`:

```bash przepis
bash "$SKILL_DIR/scripts/zola-szkielet.sh" strona >/dev/null
printf '\n[[taxonomies]]\nname = "tags"\n' >> strona/zola.toml
sed -i 's/^date = 2026-01-15$/&\n[taxonomies]\ntags = ["start"]/' strona/content/blog/pierwszy-wpis.md
zola --root strona check >/dev/null && echo "check: kod 0"
zola --root strona build 2>&1 | grep -o 'Template `taxonomy_list.html` not found' || true
# oczekiwane: check: kod 0
# oczekiwane: taxonomy_list.html` not found
```

Podgląd na żywo z przebudową po zmianie plików (proces w tle, zawsze zakończ go sam):

```bash
zola serve --interface 127.0.0.1 --port 1111 > serve.log 2>&1 &
curl -s http://127.0.0.1:1111/ | grep -o '<title>[^<]*</title>'; kill %1
```

## Opcje używane na co dzień

| Polecenie | Działanie |
|---|---|
| `zola build` | kasuje `public/` i buduje całość; `--drafts` dołącza szkice, `--minify` zmniejsza HTML |
| `zola build -u URL -o KATALOG` | inny `base_url` i katalog wyjściowy (`-f`, gdy katalog nie jest pusty) |
| `zola check` | treść i odnośniki wewnętrzne bez renderowania |
| `zola serve --interface 127.0.0.1 --port N` | serwer podglądu z przebudową |
| `-r/--root`, `-c/--config` | katalog projektu i inny plik konfiguracji (opcje przed podpoleceniem) |

## Pułapki

- `[markdown] highlight_code = true` ze starych poradników daje `unknown field`; w 0.23 pole nazywa
  się `highlighting` i jest strukturą. Komunikat błędu TOML wylicza poprawne pola tej wersji.
- Pętla `{% for t in page.taxonomies.tags %}` na stronie bez tagów przerywa build; otaczaj pola
  opcjonalne `{% if … %}`.
- Po błędzie w połowie budowy w `public/` mogą leżeć pliki z wcześniejszych kroków — o sukcesie
  świadczy kod wyjścia, nie obecność katalogu.
- `resize_image` zmienia wymiary, ale nie optymalizuje kompresji; duże zdjęcia zmniejsz wcześniej
  (`vips`, `cwebp`), bo w piaskownicy pamięć `processed_images` nie przetrwa między zadaniami.

## Weryfikacja wyniku

`zola check` → `zola build` (kod 0) → `vnu` albo `html-validate` na `public/**/*.html` →
`lychee public` (odnośniki zewnętrzne) → zrzut ekranu `shot-scraper` z `zola serve`. Wdrożenie:
katalog `public/` za Caddy albo dowolnym hostingiem statycznym.

## Pliki paczki

- `scripts/zola-szkielet.sh` — tworzy kompletny szkielet projektu bez kreatora; użyj na początku
  każdej nowej witryny.
- `references/szablony-i-tresc.md` — czytaj, gdy piszesz szablony Tera, sekcje, taksonomie,
  paginację, skróty (shortcodes) albo obrabiasz obrazy w trakcie budowy.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `zola` · danaco-id-1121 · plik `SKILL.md`
