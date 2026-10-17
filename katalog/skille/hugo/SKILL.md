---
name: hugo
description: "Buduje statyczne witryny, blogi, serwisy firmowe i dokumentację z Markdown i szablonów Go programem Hugo 0.166 extended (jedna binarka, bez Node): wbudowany Sass, obróbka obrazów do WebP z srcset, wielojęzyczność, taksonomie, kanały RSS, mapa witryny, minifikacja, serwer podglądu z przeładowaniem. Używaj zawsze, gdy zadanie brzmi: postaw stronę statyczną, duża witryna z tysiącami wpisów, strona w kilku językach, blog z obrazami do przeskalowania, zbuduj public/ do wdrożenia za Caddy, przenieś stronę z Hugo, także gdy użytkownik nie wymienia Hugo."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1085
  program: hugo
  dziedzina: web
  plik: SKILL.md
  wersja-programu: "0.166.0"
---

# hugo — generator stron statycznych

Hugo czyta treść Markdown z frontmatterem (TOML `+++`, YAML `---` albo JSON), renderuje ją szablonami
Go i zapisuje gotową witrynę do `public/`: HTML, RSS (`index.xml`), `sitemap.xml`, strony taksonomii.
Wydanie extended na serwerze ma wbudowany kompilator Sass, przetwarzanie obrazów (WebP, AVIF),
esbuild do JS i minifikator, więc projekt nie potrzebuje `node_modules`. Mała witryna buduje się
w kilkadziesiąt milisekund, 2000 wpisów — w ok. 0,13 s.

## Kiedy hugo, a kiedy inny program

- **hugo** — duża witryna (setki i tysiące stron), kilka języków, obrazy skalowane przy budowie,
  potoki zasobów (Sass, JS, odciski w nazwach plików).
- **zola** — mała wizytówka lub blog, szablony Tera zamiast składni Go; prostszy start.
- **starlight-nowy** — portal dokumentacji z paskiem bocznym i wyszukiwarką od razu.
- **astro-nowy** — strona z komponentami JS (wyspy React/Svelte) i własnym układem.
- **pagefind** — wyszukiwarka do gotowego `public/` (Hugo nie ma własnej); **tailwindcss** — CSS
  użytkowy z klas w szablonach; **sveltia-cms** — panel redakcyjny nad plikami Markdown.
- Strona z kontami, koszykiem albo formularzami przetwarzanymi na serwerze to nie zadanie dla
  generatora statycznego (`wagtail`, `ghost`, `wordpress`).

## Zasady pracy

1. **Szkielet twórz skryptem** `$SKILL_DIR/scripts/hugo-szkielet.sh <katalog> [baseURL]`. Samo
   `hugo new site` działa bez pytań, ale daje projekt bez szablonów: budowa „przechodzi”, a strony są
   puste (ostrzeżenie `found no layout file`). Skrypt dopisuje polską konfigurację, szablony w nowym
   układzie (`layouts/baseof.html`, `home.html`, `list.html`, `page.html`), Sass i pierwszy wpis.
2. **Kontrola jakości: `hugo --panicOnWarning`** w CI. Bez niej brak szablonu, przestarzałe funkcje
   i błędy tłumaczeń są tylko ostrzeżeniami, a kod wyjścia wynosi 0.
3. **Wdrożenie: `hugo --minify --cleanDestinationDir`** albo budowa do świeżego katalogu `-d`. Hugo
   domyślnie dopisuje do `public/` i nie usuwa stron, których źródło zniknęło.
4. **Polski interfejs: `locale = "pl-PL"`** — daty `":date_long"` wychodzą jako „15 stycznia 2026”,
   `<html lang>` bierz z `site.Language.Locale` (`.Language.LanguageCode` jest przestarzałe od 0.158).
5. **Odnośniki wewnętrzne przez `{{< ref "/sciezka" >}}`** — zepsuty odnośnik przerywa budowę błędem
   `REF_NOT_FOUND` (kod 1), zamiast trafić do publikacji.
6. **`hugo server` zawsze na 127.0.0.1, z wolnym portem i zatrzymaniem procesu** — serwer nie kończy
   się sam; do publikacji służy `public/` za Caddy, nie serwer podglądu.

## Przepisy

Szkielet, budowa i polska data (skrypt tworzy treść, szablony, Sass i taksonomię `tagi`):

```bash przepis
sh "$SKILL_DIR/scripts/hugo-szkielet.sh" strona https://example.com/
hugo -s strona --minify
ls strona/public strona/public/tagi
grep -o 'class=data>[^<]*' strona/public/blog/pierwszy-wpis/index.html
# oczekiwane: sitemap.xml
# oczekiwane: start
# oczekiwane: 15 stycznia 2026
```

Zepsuty odnośnik `ref` przerywa budowę kodem 1 — kontrola przed publikacją:

```bash przepis
sh "$SKILL_DIR/scripts/hugo-szkielet.sh" strona >/dev/null
printf '+++\ntitle = "Zły"\n+++\n[odnośnik]({{< ref "/nie-ma" >}})\n' > strona/content/zly.md
if hugo -s strona > log.txt 2>&1; then echo "budowa przeszła"; else echo "budowa zwróciła $?"; fi
grep -o 'REF_NOT_FOUND: Ref "/nie-ma"' log.txt
# oczekiwane: budowa zwróciła 1
# oczekiwane: REF_NOT_FOUND: Ref "/nie-ma"
```

Szkic widoczny tylko z `-D`, a usunięta strona zostaje w `public/` aż do `--cleanDestinationDir`:

```bash przepis
sh "$SKILL_DIR/scripts/hugo-szkielet.sh" strona >/dev/null
printf '+++\ntitle = "Szkic"\ndraft = true\n+++\nTreść robocza.\n' > strona/content/blog/szkic.md
hugo -s strona --quiet && test ! -e strona/public/blog/szkic && echo "bez -D: brak szkicu"
hugo -s strona -D --quiet && test -e strona/public/blog/szkic && echo "z -D: szkic jest"
rm strona/content/blog/szkic.md
hugo -s strona --quiet && test -e strona/public/blog/szkic && echo "po usunięciu źródła: nadal w public"
hugo -s strona --quiet --cleanDestinationDir && test ! -e strona/public/blog/szkic && echo "po --cleanDestinationDir: usunięty"
# oczekiwane: bez -D: brak szkicu
# oczekiwane: nadal w public
# oczekiwane: po --cleanDestinationDir: usunięty
```

Brak szablonu to tylko ostrzeżenie (kod 0); `--panicOnWarning` zamienia je w błąd:

```bash przepis
hugo new site gola >/dev/null
printf '+++\ntitle = "Strona"\n+++\nTreść.\n' > gola/content/strona.md
hugo -s gola > log1.txt 2>&1 && echo "zwykła budowa: kod 0"
if hugo -s gola --panicOnWarning > log2.txt 2>&1; then echo "kod 0"; else echo "panicOnWarning: kod $?"; fi
grep -a -o 'found no layout file for "html" for kind "home"' log1.txt
# oczekiwane: zwykła budowa: kod 0
# oczekiwane: panicOnWarning: kod 2
```

Obraz z pakietu strony skalowany do WebP z `srcset` i wymiarami (bez osobnego `cwebp`):

```bash przepis
sh "$SKILL_DIR/scripts/hugo-szkielet.sh" strona >/dev/null
mkdir -p strona/content/blog/z-obrazem
cp "$SKILL_DIR/assets/zdjecie-testowe.png" strona/content/blog/z-obrazem/zdjecie.png
printf '+++\ntitle = "Z obrazem"\ndate = 2026-02-01\n+++\nTekst.\n' > strona/content/blog/z-obrazem/index.md
cat > strona/layouts/page.html <<'SZABLON'
{{ define "main" }}<article><h1>{{ .Title }}</h1>
{{ with .Resources.GetMatch "zdjecie.*" }}{{ $m := .Resize "400x webp q80" }}{{ $d := .Resize "800x webp q80" }}
<img src="{{ $m.RelPermalink }}" srcset="{{ $m.RelPermalink }} 400w, {{ $d.RelPermalink }} 800w" width="{{ $m.Width }}" height="{{ $m.Height }}" alt="">{{ end }}
{{ .Content }}</article>{{ end }}
SZABLON
hugo -s strona --minify | grep 'Processed images'
grep -o 'width=400 height=250' strona/public/blog/z-obrazem/index.html
# oczekiwane: 2
# oczekiwane: width=400 height=250
```

Serwer podglądu w tle na wolnym porcie, sprawdzenie odpowiedzi i zatrzymanie:

```bash przepis
sh "$SKILL_DIR/scripts/hugo-szkielet.sh" strona >/dev/null
port=$(python3 -c 'import socket; s=socket.socket(); s.bind(("127.0.0.1", 0)); print(s.getsockname()[1])')
hugo server -s strona --bind 127.0.0.1 --port "$port" --baseURL "http://127.0.0.1:$port/" > serwer.log 2>&1 &
pid=$!
for i in $(seq 1 40); do curl -s -o /dev/null "http://127.0.0.1:$port/" && break; sleep 0.25; done
curl -s "http://127.0.0.1:$port/blog/pierwszy-wpis/" | grep -o '<title>[^<]*'
kill "$pid"; wait "$pid" 2>/dev/null || true
# oczekiwane: <title>Pierwszy wpis | Nowa witryna
```

## Opcje używane na co dzień

| Polecenie | Działanie |
|---|---|
| `hugo -s KATALOG` | buduje projekt z katalogu (bez `cd`) do `public/` |
| `hugo --minify --cleanDestinationDir` | budowa wdrożeniowa: mniejsze pliki, usunięte sieroty |
| `hugo -d KATALOG -b URL` | inny katalog wyjściowy i `baseURL` (np. podgląd pod innym adresem) |
| `hugo -D`, `-F`, `-E` | dołącza szkice, daty przyszłe, treść wygasłą |
| `hugo --panicOnWarning` | ostrzeżenie kończy budowę błędem (kod 2) |
| `hugo --printPathWarnings --printUnusedTemplates` | podwójne ścieżki wyjściowe, martwe szablony |
| `hugo server --bind 127.0.0.1 -p N` | podgląd z przeładowaniem; `--disableFastRender` przy dziwnych odświeżeniach |
| `hugo new content blog/wpis.md` | nowy plik z archetypu — domyślnie `draft = true` |
| `hugo env`, `hugo config` | wersje bibliotek wbudowanych (Sass, WebP), konfiguracja wynikowa |

## Pułapki

- `hugo new content` tworzy plik z `draft = true` — wpis nie trafia do `public/`, dopóki nie zmienisz
  pola albo nie budujesz z `-D`; to najczęstsza odpowiedź na „mój wpis się nie pokazuje”.
- Przestarzałe w 0.166: `.Site.Data` (zamiast niego `hugo.Data`), `.Language.LanguageCode`
  (zamiast `.Language.Locale`). Działają, ale dają ostrzeżenia, które z `--panicOnWarning` przerwą
  budowę — poprawiaj szablony ze starych poradników.
- Szablony w podkatalogu `layouts/_default/` to układ sprzed Hugo 0.146; obecny kładzie `baseof.html`,
  `home.html`, `list.html`, `page.html` wprost w `layouts/`, a częściowe w `layouts/_partials/`.
- Obrazy przetworzone lądują w `resources/_gen/`; zachowaj ten katalog w repozytorium albo pamięci
  CI, bo pierwsze przetworzenie dużej galerii trwa wielokrotnie dłużej niż sama budowa.
- Bez `--bind 127.0.0.1` i własnego portu serwer próbuje domyślnego 1313, który na wspólnym serwerze
  bywa zajęty; wtedy Hugo sam wybiera inny port i skrypt łączy się z niewłaściwym adresem.
- Motywy z `themes.gohugo.io` wymagają sieci (`git` lub `hugo mod`); dla
  klienta częściej szybszy jest własny, mały zestaw szablonów jak w skrypcie paczki.

## Weryfikacja wyniku

`hugo --panicOnWarning --minify --cleanDestinationDir` (kod 0, liczba stron w tabeli zgodna
z oczekiwaną) → `html-validate` albo `vnu` na `public/**/*.html` → `lychee public` (odnośniki
zewnętrzne) → `pagefind --site public` (wyszukiwarka) → zrzut `shot-scraper` z `hugo server`.
Publikacja: katalog `public/` za Caddy z kompresją i długim cache dla plików z odciskiem w nazwie.

## Pliki paczki

- `scripts/hugo-szkielet.sh` — tworzy projekt po polsku z szablonami, Sass i wpisem; użyj na
  początku każdej nowej witryny zamiast samego `hugo new site`.
- `assets/zdjecie-testowe.png` — obraz 800×500 do prób obróbki obrazów (przepis z `srcset`).
- `references/szablony-zasoby-wdrozenie.md` — czytaj, gdy piszesz szablony Go, pakiety stron,
  dane z `data/`, JS przez `js.Build`, wielojęzyczność albo konfigurujesz Caddy do publikacji.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `hugo` · danaco-id-1085 · plik `SKILL.md`
