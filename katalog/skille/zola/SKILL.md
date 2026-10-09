---
name: zola
description: "Zola — generator stron statycznych w jednej binarce Rust (bez Node, bez zależności): Markdown z frontmatter TOML, szablony Tera, kompilacja Sass, wbudowana wyszukiwarka (elasticlunr), taksonomie (tagi/kategorie), kanały Atom, przetwarzanie obrazów, walidacja linków. Sięgaj po ten skill, gdy trzeba szybko postawić statyczną witrynę, blog albo dokumentację dla klienta bez frameworku JS i bez bazy danych — słowa kluczowe: „strona statyczna\", „blog\", „generator stron\", „Markdown na stronę WWW\", „dokumentacja techniczna do hostowania\", „szybka wizytówka\"."
license: Zola — EUPL-1.2 (kod istniejący przed wersją 0.22 — MIT); wolna, użycie komercyjne bez ograniczeń.
---

# zola — generator stron statycznych

## 1. Do czego służy i kiedy sięgać

`zola` to generator stron statycznych napisany w Rust i dystrybuowany jako **jedna binarka bez
zależności zewnętrznych** — bez Node.js, bez menedżera pakietów, bez instalacji wtyczek. Czyta
treść w Markdown z metadanymi TOML we frontmatter, renderuje ją przez szablony w języku Tera
(składniowo bliski Jinja2/Nunjucks), kompiluje Sass do CSS, buduje indeks wyszukiwania w
przeglądarce (bez serwera), generuje kanały Atom, mapę strony (`sitemap.xml`) i `robots.txt`
automatycznie, oraz potrafi przetwarzać obrazy (skalowanie, przycinanie) podczas budowania.

**Mocne strony:**
- **Zero zależności instalacyjnych** — jeden plik binarny, żadnego `npm install`, żadnych
  problemów z wersjami pakietów węzłowych psującymi się między projektami (pułapka opisana w
  skillach `vite`/`playwright`/`eslint` tego serwera nie dotyczy zoli w ogóle).
- **Szybkość budowania rzędu pojedynczych milisekund** dla małych i średnich witryn (sekcja 4:
  5–9 ms w testach na tym serwerze) — praktycznie natychmiastowa pętla zwrotna przy pracy
  iteracyjnej.
- **Wbudowana wyszukiwarka** (indeks `elasticlunr` budowany przy `zola build`, bez zewnętrznej
  usługi typu Algolia) — działa w pełni po stronie przeglądarki klienta.
- **Taksonomie, kanały Atom, mapa strony i `robots.txt` generowane automatycznie** — nie trzeba
  pisać tego ręcznie ani dorzucać osobnych narzędzi.
- **Przetwarzanie obrazów wbudowane** (`resize_image` w szablonach) — nie trzeba osobnego kroku
  `magick`/`vips` tylko po to, żeby dopasować rozmiar miniatur w treści.
- **Kontrola linków wewnętrznych** (`zola check`) — łapie odnośniki do nieistniejących stron
  jeszcze przed publikacją.

**Kiedy NIE używać / czym zastąpić:**
- **Aplikacja z logiką po stronie serwera, kontami użytkowników, bazą danych** — to zupełnie inna
  kategoria zadania; zola generuje wyłącznie pliki statyczne HTML/CSS/JS, nie ma backendu ani
  sesji. Do pełnego zarządzania treścią z panelem administracyjnym i bazą danych bliżej do
  `leantime`/`matomo`/`suitecrm` (inne zadania), a do prostego CMS-a z bazą — poza zakresem tego
  narzędzia.
- **Strona z rozbudowaną interaktywnością po stronie klienta (SPA, komponenty React/Vue z
  własnym stanem)** — zola wygeneruje statyczny szkielet HTML, ale całą logikę JS trzeba dopisać
  ręcznie lub osadzić zbudowany bundel z `vite`; do pełnej aplikacji frontendowej sięgnij od razu
  po ekosystem `node`/`vite`.
- **Częste zmiany treści przez osoby niepodatkowe** — zola nie ma panelu redakcyjnego; treść to
  pliki Markdown w repozytorium. Jeśli klient chce sam edytować treść przez przeglądarkę, to inny
  typ rozwiązania (CMS z bazą danych).
- Do porównania: `hugo` (Go) rozwiązuje bardzo podobny problem, ale nie jest zainstalowany w tej
  partii programów serwera — jeśli oba są dostępne, zola ma prostszy, bardziej spójny system
  szablonów (Tera) niż mieszanka Go template/Hugo shortcodes.

## 2. Uruchamianie na serwerze Nexusa

```
zola --version   →   zola 0.23.6
```
Polecenie `zola` jest w `PATH` przez `/danaco-nexus/danaco-programs/bin/zola` (katalog programu:
`/danaco-nexus/danaco-programs/web/zola/program/zola`, obok `program/artifacts` ze stronami podręcznika).
Licencja: **EUPL-1.2** (kod sprzed wersji 0.22 — MIT) — wolna, użycie komercyjne bez ograniczeń;
konsekwencja praktyczna: obowiązek udostępnienia zmodyfikowanego **kodu źródłowego samej zoli**
przy jej dystrybucji, co nie dotyczy stron zbudowanych tym narzędziem (te są Twoją własnością,
zola tylko je generuje).

**Warunki pracy agenta w piaskownicy** (`srodowisko-pracy-agenta.txt`): to jeden z najbardziej
przyjaznych piaskownicy programów w tej partii. Cały cykl pracy — inicjalizacja projektu, treść,
szablony, budowanie, podgląd, walidacja — odbywa się **lokalnie, bez sieci zewnętrznej i bez
bazy danych**, więc mieści się w pełni w limicie `run_program` (600 s domyślnie, budowanie trwa
pojedyncze milisekundy nawet dla wielu stron). Jeśli agent chce użyć `zola serve` do podglądu,
uruchamia go w tle (`&`) na `127.0.0.1` i dowolnym wolnym porcie, sprawdza przez `curl`, i **musi
sam zakończyć proces** (`kill`) przed końcem zadania — proces nie przeżyje zakończenia zadania w
piaskownicy, ale higieniczne, jawne zamknięcie jest dobrą praktyką i pozwala odczytać log przed
zabiciem procesu. Sieć pośrednika (127.0.0.1:3128, porty 80/443) **nie jest tu potrzebna** — cała
praca dzieje się na plikach lokalnych i `localhost`. Praca bez okna (nie ma potrzeby `xvfb-run`),
wyłącznie CPU (nieistotne, zola nie korzysta z GPU do niczego).

## 3. Przegląd poleceń i opcji istotnych w praktyce

`zola` ma pięć podkomend (`zola --help`): `init`, `build`, `serve`, `check`, `completion`.

| Polecenie/opcja | Działanie |
|---|---|
| `zola init KATALOG` | **Kreator interaktywny** — zadaje pytania (URL, Sass, wyszukiwarka) i wymaga TTY. **W skrypcie/automatyzacji agenta nie używaj go** (patrz pułapka w sekcji 5) — buduj `zola.toml` i strukturę katalogów wprost. |
| `zola build` | Kasuje katalog wyjściowy (domyślnie `public/`) i buduje całą witrynę od zera. |
| `zola build --base-url URL` | Nadpisuje `base_url` z configu dla tego jednego builda (przydatne do podglądu lokalnego pod innym adresem niż produkcyjny, patrz przepis 9). |
| `zola build --output-dir KATALOG` | Zmienia katalog wyjściowy (domyślnie `public`). |
| `zola serve --interface ADRES --port PORT` | Serwer deweloperski z automatycznym przebudowaniem i odświeżeniem przy zmianie plików; domyślnie `127.0.0.1:1111`. |
| `zola check` | Buduje **bez renderowania** plików wyjściowych — tylko sprawdza, czy strony/szablony/linki wewnętrzne są poprawne. **Uwaga: nie łapie błędów w samych szablonach Tera** (błąd typu „brak template'u" albo „iteracja po undefined" wychodzi dopiero przy `zola build`, bo `check` nie renderuje treści przez szablony — patrz przepis 6). |
| `zola completion bash\|zsh\|fish` | Generuje skrypt autouzupełniania dla powłoki. |
| `-r, --root KATALOG` | Katalog projektu, jeśli inny niż bieżący. |
| `-c, --config PLIK` | Inny plik configu niż domyślny `zola.toml`/`config.toml`. |

**Kluczowe pola `zola.toml`:** `base_url` (wymagane — adres finalnej witryny, wpływa na
wszystkie generowane linki bezwzględne), `title`, `compile_sass` (bool), `build_search_index`
(bool — generuje indeks `elasticlunr`), `generate_feeds` (bool — Atom), `default_language`
(domyślnie `en` — wpływa na nazwę pliku indeksu wyszukiwania, `search_index.<jezyk>.js`),
`[[taxonomies]]` (lista tabel `name`/`feed`/`paginate_by` — **każda zdefiniowana taksonomia
wymaga własnych szablonów**, patrz pułapka 5.2), `[markdown]` (podsekcja renderowania Markdown —
**pole do podświetlania składni zmieniło nazwę i typ między wersjami**, patrz pułapka 5.1),
`[search]` (strojenie indeksu — `include_title`, `include_content` itd.).

Struktura katalogów, której zola oczekuje: `content/` (Markdown, `_index.md` definiuje sekcję),
`templates/` (pliki `.html` Tera), `sass/` (kompilowane do CSS w katalogu wyjściowym), `static/`
(kopiowane bez zmian), `zola.toml` w katalogu głównym.

## 4. Przepisy krok po kroku (przetestowane na serwerze, 28.09.2026)

Wszystkie próby w `~/tmp/skille-proby/zola/projekt/` na ns341156. Wersja: **zola 0.23.6**.

### Przepis 1 — dlaczego NIE używać `zola init` w automatyzacji, i co zamiast tego

```bash
timeout 5 zola init .
```
**Wynik potwierdzony testem:** `zola init` to kreator **interaktywny** — zadaje pytania (URL
witryny, kompilacja Sass, indeks wyszukiwania) i czyta odpowiedzi ze stdin. Bez TTY (np. w
potoku `ssh ... 'bash -s' < skrypt.sh`) kończy się błędem `ERROR unable to read from stdin for
confirmation`, kod wyjścia 1. **Gorsza pułapka niż sam błąd**: jeśli do procesu trafi na stdin
jakikolwiek tekst (np. reszta skryptu przez pomyłkę w przekierowaniu), `zola init` **zinterpretuje
każdą linię jako odpowiedź na kolejne pytanie** i utworzy projekt z przypadkowymi wartościami bez
żadnego ostrzeżenia — potwierdzone empirycznie (pierwsza nieudana próba tego testu wygenerowała
projekt z URL-em ustawionym na dosłowną treść linii poleceń powłoki). **Rozwiązanie: nigdy nie
używaj `zola init` w skrypcie agenta — twórz `zola.toml` i strukturę katalogów wprost przez
`mkdir`/`cat > plik <<'EOF'`** (przepis 2), tak jak w prawdziwej automatyzacji CI/CD.

### Przepis 2 — struktura projektu i konfiguracja wprost (bez kreatora)

```bash
mkdir -p projekt/content/blog projekt/templates projekt/sass projekt/static
cd projekt
cat > zola.toml <<'EOF'
base_url = "https://przyklad-nexus.pl"
title = "Danaco Nexus - przyklad"
compile_sass = true
build_search_index = true
generate_feeds = true

[search]
include_title = true

[[taxonomies]]
name = "tags"
feed = true
EOF
```
Ten sposób jest **jedyny sensowny w pracy agenta** — deterministyczny, powtarzalny, bez
interakcji. Zawsze zaczynaj od tego szkieletu zamiast `zola init`.

### Przepis 3 — treść: sekcje i strony z frontmatter TOML

```bash
cat > content/_index.md <<'EOF'
+++
title = "Strona glowna"
sort_by = "date"
template = "index.html"
paginate_by = 5
+++
Witaj na przykladowej stronie zbudowanej Zola dla Danaco Nexus.
EOF
cat > content/blog/_index.md <<'EOF'
+++
title = "Blog"
sort_by = "date"
template = "blog.html"
page_template = "post.html"
+++
EOF
cat > content/blog/pierwszy-wpis.md <<'EOF'
+++
title = "Pierwszy wpis"
date = 2026-09-28
[taxonomies]
tags = ["wprowadzenie", "danaco"]
+++
To jest **pierwszy** wpis na blogu z polskimi znakami: zazolc gesla jazn.

```python
print("kod z podswietlaniem skladni")
```
EOF
```
`_index.md` definiuje **sekcję** (katalog), zwykłe pliki `.md` to **strony**. Front matter TOML
między `+++` ustawia metadane; `[taxonomies]` przypisuje stronę do wcześniej zadeklarowanych
taksonomii z `zola.toml`.

### Przepis 4 — pierwszy build i struktura wyjściowa

```bash
time zola build
```
**Wynik potwierdzony testem:** `Building site... -> Creating 1 pages (0 orphan) and 1 sections.
Done in 6ms.` — po dodaniu szablonów (przepis 5) build z jedną stroną bloga zajął **5–9 ms**.
Katalog `public/` po pełnym, poprawnym buildzie zawiera m.in.: `index.html`, `blog/index.html`,
`blog/pierwszy-wpis/index.html`, `style.css` (skompilowany Sass), `search_index.en.js` +
`elasticlunr.min.js` (wyszukiwarka), `atom.xml` (kanał główny), `sitemap.xml`, `robots.txt`,
`404.html`, `tags/` (strony taksonomii) — **wszystko generowane automatycznie**, żadnego z tych
plików nie trzeba pisać ręcznie. Rozmiar całej wygenerowanej, minimalnej witryny testowej: **44 KB
przed dodaniem obrazów, 120 KB po dodaniu jednego przetworzonego zdjęcia i sześciu dodatkowych
wpisów** (przepis 10).

### Przepis 5 — szablony Tera z dziedziczeniem bloków

```bash
cat > templates/base.html <<'EOF'
<!DOCTYPE html>
<html lang="pl">
<head><meta charset="utf-8"><title>{% block title %}{{ config.title }}{% endblock title %}</title>
<link rel="stylesheet" href="{{ get_url(path="style.css") }}"></head>
<body><header><a href="{{ get_url(path="@/_index.md") }}">Danaco Nexus</a></header>
<main>{% block content %}{% endblock content %}</main></body></html>
EOF
cat > templates/index.html <<'EOF'
{% extends "base.html" %}
{% block content %}<h1>{{ section.title }}</h1>{{ section.content | safe }}
<p><a href="{{ get_url(path="@/blog/_index.md") }}">Blog</a></p>{% endblock content %}
EOF
cat > templates/blog.html <<'EOF'
{% extends "base.html" %}
{% block content %}<h1>{{ section.title }}</h1><ul>
{% for page in section.pages %}<li><a href="{{ page.permalink }}">{{ page.title }}</a></li>{% endfor %}
</ul>{% endblock content %}
EOF
cat > templates/post.html <<'EOF'
{% extends "base.html" %}
{% block title %}{{ page.title }} - {{ config.title }}{% endblock title %}
{% block content %}<h1>{{ page.title }}</h1>{{ page.content | safe }}
<p>Tagi: {% if page.taxonomies.tags %}{% for tag in page.taxonomies.tags %}{{ tag }} {% endfor %}{% endif %}</p>{% endblock content %}
EOF
```
`{% extends %}`/`{% block %}` działa jak w Jinja2. `get_url(path=...)` rozwiązuje ścieżki
względem `base_url` (i respektuje `--base-url` z wiersza poleceń, przepis 9) zamiast wpisywać
adresy na sztywno — **zawsze używaj `get_url`, nie surowych ścieżek**, inaczej podgląd lokalny
(`zola serve`) i produkcja rozjadą się linkami. **Pułapka potwierdzona testem**: pole opcjonalne
takie jak `page.taxonomies.tags` jest `undefined`, gdy strona nie ma przypisanej żadnej
taksonomii — bezpośrednia pętla `{% for tag in page.taxonomies.tags %}` bez otoczenia w
`{% if page.taxonomies.tags %}` kończy się błędem budowania `error: Iteration not possible on
type 'undefined'` **dopiero przy `zola build`** (nie przy `zola check`, bo ten nie renderuje
szablonów) — zawsze zabezpieczaj pętle po polach, które mogą nie istnieć na każdej stronie.

### Przepis 6 — dlaczego `zola check` NIE wystarcza jako jedyna bramka jakości

```bash
zola check
# → Checking site... -> Site content: 1 pages (0 orphan), 1 sections. Done in 5ms.
```
**Wynik potwierdzony testem:** z configem deklarującym taksonomię `tags`, ale **bez** szablonów
`taxonomy_list.html`/`taxonomy_single.html`, `zola check` **kończy się sukcesem** (nie renderuje
stron, więc brak szablonu nie ma znaczenia), ale `zola build` **kończy się błędem**: `ERROR
Failed to render taxonomy list 'tags' — Reason: Template 'taxonomy_list.html' not found`.
**Wniosek dla bramki jakości agenta: `zola check` sprawdza tylko treść i linki, `zola build`
(zakończony kodem 0) jest jedyną pełną gwarancją, że cała witryna faktycznie się renderuje** —
używaj obu, nigdy samego `check` jako ostatecznego potwierdzenia.

### Przepis 7 — szablony taksonomii (tagi) — wymagane, jeśli `zola.toml` je deklaruje

```bash
cat > templates/taxonomy_list.html <<'EOF'
{% extends "base.html" %}
{% block content %}<h1>{{ taxonomy.name }}</h1><ul>
{% for term in terms %}<li><a href="{{ term.permalink }}">{{ term.name }}</a> ({{ term.pages | length }})</li>{% endfor %}
</ul>{% endblock content %}
EOF
cat > templates/taxonomy_single.html <<'EOF'
{% extends "base.html" %}
{% block content %}<h1>Tag: {{ term.name }}</h1><ul>
{% for page in term.pages %}<li><a href="{{ page.permalink }}">{{ page.title }}</a></li>{% endfor %}
</ul>{% endblock content %}
EOF
zola build
```
**Wynik potwierdzony testem:** po dodaniu obu szablonów build kończy się sukcesem (`Done in
6ms`), a `public/tags/` zawiera `index.html` (lista wszystkich tagów), oraz po jednym katalogu na
każdy tag (`tags/danaco/`, `tags/wprowadzenie/`) z własnym `index.html` **i własnym
`atom.xml`** — kanał Atom generuje się automatycznie osobno dla każdej wartości taksonomii, nie
trzeba tego konfigurować dodatkowo.

### Przepis 8 — podgląd na żywo i weryfikacja przez HTTP

```bash
zola serve --interface 127.0.0.1 --port 1111 > serve.log 2>&1 &
SPID=$!
sleep 2
curl -s -o /dev/null -w "kod HTTP index: %{http_code}\n" http://127.0.0.1:1111/
curl -s http://127.0.0.1:1111/ | grep -o "<title>[^<]*</title>"
kill $SPID; wait $SPID 2>/dev/null
```
**Wynik potwierdzony testem:** `kod HTTP index: 200`, tytuł strony
`<title>Danaco Nexus - przyklad</title>` z poprawnie zachowanymi polskimi znakami. Log serwera
potwierdza `Listening for changes in .../{zola.toml,content,sass,static,templates}` —
`zola serve` obserwuje wszystkie te katalogi i przebudowuje automatycznie przy zmianie, przydatne
przy iteracyjnej pracy nad treścią, ale w pracy agenta w piaskownicy zwykle wystarcza pojedynczy
`zola build` + serwowanie statyczne, bez potrzeby trybu obserwacji.

### Przepis 9 — nadpisanie `base_url` dla lokalnego podglądu

```bash
zola build --base-url http://localhost:1111
grep -o 'href="[^"]*style.css"' public/index.html
# → href="http://localhost:1111/style.css"
```
**Wynik potwierdzony testem:** wszystkie linki bezwzględne w wygenerowanym HTML poprawnie
przełączyły się na adres podany w `--base-url`, bez edycji `zola.toml` — przydatne, gdy chcesz
zbudować wersję do lokalnego podglądu/testu automatycznego pod innym adresem niż docelowy
produkcyjny, bez tymczasowej edycji configu.

### Przepis 10 — przetwarzanie obrazów wbudowanym `resize_image`

```bash
magick -size 800x600 xc:'#e0662a' static/zdjecie.jpg
cat > content/blog/z-obrazkiem.md <<'EOF'
+++
title = "Wpis z obrazkiem"
date = 2026-09-28
+++
{{ resize_image(path="static/zdjecie.jpg", width=200, height=150, op="fit") }}
EOF
zola build
find public/processed_images -maxdepth 1
```
**Wynik potwierdzony testem:** `public/processed_images/zdjecie.7be5a73b00a72bb9.jpg` —
przeskalowany do 200×150 (dopasowanie `fit`, proporcje zachowane), z nazwą pliku zahaszowaną od
zawartości/parametrów (cache trwały między buildami: ten sam obraz z tymi samymi parametrami nie
zostanie przetworzony ponownie). Oznacza to, że **nie trzeba osobnego kroku `magick`/`vips` do
miniatur w treści** — zola robi to podczas budowania. Dla precyzyjniejszej kontroli jakości
kompresji finalnego JPEG/WebP nadal warto przepuścić `static/` przez `jpegoptim`/`cwebp` jako
krok po buildzie (sekcja 8), bo `resize_image` optymalizuje pod kątem wymiarów, nie pod kątem
maksymalnej kompresji.

### Przepis 11 — walidacja celowo zepsutego linku wewnętrznego

```bash
cat > content/zly-link.md <<'EOF'
+++
title = "Zly link"
+++
[nieistniejaca strona](@/nie-ma-takiej.md)
EOF
zola check; echo "kod: $?"
```
**Wynik potwierdzony testem:** `ERROR Failed to render content of .../zly-link.md — Reason:
Broken relative link '@/nie-ma-takiej.md' in zly-link.md`, kod wyjścia **1** — `zola check` łapie
linki wewnętrzne w składni `@/sciezka.md` prowadzące donikąd, jeszcze zanim strona trafi do
produkcji. To dobra automatyczna bramka jakości przed publikacją (sekcja 8).

### Przepis 12 — pole podświetlania składni zmieniło strukturę między wersjami (pułapka konfiguracji)

```bash
cat >> zola.toml <<'EOF'
[markdown]
highlight_code = true
EOF
zola build
```
**Wynik potwierdzony testem:** `ERROR TOML parse error ... unknown field 'highlight_code',
expected one of 'highlighting', 'render_emoji', ...` — w wersji 0.23.6 stare pole boolowskie
`highlight_code` (z wcześniejszych wersji/starszych poradników w sieci) zostało zastąpione polem
`highlighting`, które samo w sobie **nie jest już boolem, tylko zagnieżdżoną strukturą**: próba
`highlighting = true` daje kolejny błąd, `invalid type: boolean 'true', expected struct
Highlighting`. **Wniosek praktyczny: nie kopiuj configu podświetlania składni ze starych
poradników Zoli bez sprawdzenia bieżącej wersji** — komunikat błędu TOML **sam wylicza
poprawne nazwy pól** dla zainstalowanej wersji (`zola --version` → 0.23.6 na tym serwerze),
używaj tej listy jako źródła prawdy zamiast dokumentacji internetowej, która może opisywać inną
wersję.

### Przepis 13 — paginacja przy większej liczbie wpisów

```bash
for i in 1 2 3 4 5 6; do
cat > content/blog/wpis-$i.md <<EOF
+++
title = "Wpis numer $i"
date = 2026-01-0$i
+++
Tresc wpisu $i.
EOF
done
zola build
find public -maxdepth 2 -iname "page*"
```
**Wynik potwierdzony testem:** z `paginate_by = 5` ustawionym na sekcji głównej i siedmioma
stronami łącznie, katalog `public/page/` pojawił się w wyniku budowania — zola dzieli listę
stron na podstrony `/page/2/`, `/page/3/` itd. automatycznie, gdy liczba elementów przekracza
`paginate_by`; szablon sekcji ma wtedy dostęp do zmiennej `paginator` z linkami do sąsiednich
stron (`paginator.previous`/`paginator.next`) — nie trzeba tego liczyć ręcznie w treści.

### Przepis 14 — `robots.txt` i `sitemap.xml` generowane automatycznie

```bash
cat public/robots.txt
```
**Wynik potwierdzony testem:**
```
User-agent: *
Disallow:
Allow: /
Sitemap: https://przyklad-nexus.pl/sitemap.xml
```
Oba pliki (`robots.txt` i `sitemap.xml`) powstają automatycznie z każdym `zola build`, z
poprawnym `base_url` wpisanym w `Sitemap:` — nie trzeba ich pisać ręcznie ani utrzymywać osobno
przy dodawaniu nowych stron.

## 5. Jakość studyjna, wydajność, limity, pułapki

- **Poziom studyjny:** dla materiałów marki Nexus dbaj o spójną hierarchię nagłówków w
  szablonach, `get_url()`/`get_image_metadata()` zamiast twardych ścieżek, `resize_image` z
  jawnym `op` (`fit`/`fill`/`scale`) zamiast pozostawiania obrazów w oryginalnym rozmiarze
  (waga strony), oraz jawne `lang="pl"` w `<html>` i `default_language = "pl"` w `zola.toml`, gdy
  cała witryna jest po polsku (wpływa też na nazwę pliku indeksu wyszukiwania:
  `search_index.pl.js` zamiast domyślnego `search_index.en.js`).
- **Wydajność:** budowanie małej/średniej witryny to pojedyncze milisekundy (4–9 ms w testach) —
  nawet przy dziesiątkach stron narzut jest znikomy w porównaniu do limitu `run_program` (600 s).
  Jedyny realnie kosztowny krok to przetwarzanie dużej liczby dużych obrazów przez
  `resize_image` — dla katalogów z setkami zdjęć rozważ wstępne przeskalowanie przez `magick
  mogrify`/`vips` przed umieszczeniem w `static/`, żeby nie przetwarzać tych samych dużych plików
  źródłowych przy każdym starcie od zera (cache `processed_images` działa między buildami
  **tego samego katalogu roboczego**, ale w piaskownicy katalog roboczy zadania nie przetrwa
  między osobnymi wywołaniami `run_program`).
- **Pułapka `zola init` w automatyzacji** (przepis 1) — nigdy nie używaj w skrypcie agenta.
- **Pułapka nazw/typów pól configu między wersjami** (przepis 12) — czytaj komunikat błędu TOML,
  nie stare poradniki.
- **Pułapka taksonomii bez szablonów** (przepisy 6–7) — zadeklarowanie `[[taxonomies]]` bez
  `taxonomy_list.html`/`taxonomy_single.html` wywala CAŁY build, nie tylko stronę taksonomii.
- **Pułapka pól opcjonalnych w szablonach** (przepis 5) — zawsze `{% if pole %}` przed pętlą po
  polu, które może nie istnieć na każdej stronie/sekcji.
- **`zola check` to nie pełna bramka jakości** (przepis 6) — błędy szablonów wychodzą dopiero
  przy `zola build`.
- **Limity:** brak logiki serwerowej, brak formularzy z przetwarzaniem po stronie serwera (do
  tego trzeba zewnętrznej usługi/formspree-podobnej), brak wielojęzyczności bez ręcznej
  konfiguracji `languages` w `zola.toml` (nieprzetestowane w tej sesji — sprawdź osobno, jeśli
  zadanie tego wymaga).

## 6. Łączenie z innymi programami serwera i weryfikacja wyniku

- **Przygotowanie obrazów przed umieszczeniem w `static/`**: `magick`/`oxipng`/`cwebp` do
  wstępnej kompresji, potem `resize_image` w szablonie tylko do dopasowania wymiarów w
  konkretnym miejscu treści (przepis 10) — dwuetapowe podejście daje mniejszą wagę końcową niż
  poleganie wyłącznie na `resize_image`.
- **SVG w `static/`**: `svgo` do optymalizacji przed publikacją, tak jak w każdej innej statycznej
  witrynie na tym serwerze.
- **Walidacja wyniku**: `zola check` (linki wewnętrzne, treść) → `zola build` zakończony kodem 0
  (pełna gwarancja renderowania, przepis 6) → `vnu public/*.html` (poprawność HTML, narzędzie
  Nu Html Checker) → `lychee public` (linki zewnętrzne działają) → `lighthouse`/`unlighthouse`
  (wydajność/SEO/dostępność wygenerowanej witryny).
- **Podgląd bez przeglądarki graficznej**: `zola serve` + `curl` (przepis 8) do sprawdzenia kodu
  HTTP i obecności oczekiwanej treści; do zrzutu wizualnego — `chrome`/`playwright` w trybie
  headless wskazane na lokalny adres `zola serve`.
- **Wdrożenie**: `public/` to gotowy katalog plików statycznych — dalej rolą Operatora jest
  skopiowanie go za `caddy` (serwer WWW z automatycznym HTTPS opisany w rejestrze programów) albo
  inny hosting statyczny; poza zakresem pojedynczego wywołania agenta w piaskownicy.
- **Weryfikacja, że build faktycznie się powiódł**: sprawdzaj **kod wyjścia** `zola build` (0 =
  sukces), nie tylko obecność katalogu `public/` (błąd renderowania jednej strony przerywa cały
  build, ale częściowo wygenerowane pliki z wcześniejszych, poprawnych kroków mogą już leżeć w
  `public/` — potwierdzone w przepisie 6, gdzie mimo błędu taksonomii `public/style.css` i
  `public/404.html` powstały, zanim build się przerwał).

## 7. Licencja

Zola: **EUPL-1.2** dla kodu od wersji 0.22, **MIT** dla kodu istniejącego przed tą wersją — wolna
licencja, kompatybilna z GPL, użycie komercyjne w pełni dozwolone. Obowiązek udostępnienia
zmodyfikowanego kodu źródłowego dotyczy wyłącznie sytuacji, w której **modyfikuje się i
dystrybuuje samą zolę** — nie dotyczy stron internetowych zbudowanych tym narzędziem, które
pozostają w całości własnością autora treści/szablonów.
