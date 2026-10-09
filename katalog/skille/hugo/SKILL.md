---
name: hugo
description: Generator stron statycznych Hugo (wydanie extended, z wbudowanym kompilatorem Sass/SCSS) — z plików Markdown i szablonów Go buduje gotową, szybką stronę HTML bez bazy danych ani serwera aplikacji. Sięgaj po ten skill przy blogu/witrynie firmowej klienta, dokumentacji, portfolio — gdy treść zmienia się rzadko i liczy się szybkość/prostota hostingu (sam katalog plików statycznych), zamiast pełnego CMS jak WordPress/Ghost.
license: Apache License 2.0 (Hugo). Motywy i moduły instalowane dodatkowo mogą mieć własne, odrębne licencje.
---

# hugo — generator stron statycznych

## 1. Do czego służy i kiedy sięgać

Hugo buduje **statyczną** stronę WWW (same pliki HTML/CSS/JS, zero bazy danych, zero procesu
serwerowego do utrzymania) z treści napisanej w Markdown i szablonów w języku Go. Wydanie
**extended** (potwierdzone na tym serwerze) ma wbudowany kompilator **Sass/SCSS** (libsass) oraz
biblioteki do obróbki obrazów (libwebp, dav1d/AV1) i matematyki (KaTeX) — bez doinstalowywania
niczego dodatkowego.

**Mocne strony potwierdzone w tej sesji:**
- Pełny cykl `new site` → treść → własny motyw → `build` → gotowa strona: **9 ms** budowy dla
  małej witryny testowej.
- Wbudowany kompilator SCSS (`css.Sass` w szablonie) — zagnieżdżone selektory, zmienne, minifikacja
  w locie, bez Node.js/`sass`/`dart-sass` jako osobnej zależności.
- Wielojęzyczność, taksonomie (tagi/kategorie), własne shortcody, serwer deweloperski z żywym
  podglądem — wszystko wbudowane, jedno polecenie.

**Kiedy NIE używać i czym zastąpić:**
- Treść zmieniana często przez osoby nietechniczne przez panel administracyjny → `wp-playground`/
  `frankenphp` (WordPress) albo `node24-i-ghost` (Ghost) — Hugo wymaga edycji plików źródłowych i
  ponownego budowania, nie ma wbudowanego panelu CMS.
- Sklep e-commerce, logowanie użytkowników, treści generowane dynamicznie per użytkownik — statyczna
  strona z natury nie ma backendu; potrzebna platforma z serwerem aplikacji.
- Newsletter/blog z wbudowaną wysyłką e-mail jako główna funkcja → `node24-i-ghost`.

## 2. Uruchamianie na serwerze Nexusa i warunki pracy agenta

```
hugo version
# hugo v0.166.0-78400b4de8adc99273d3e674ed6c4d14c3bdf669+extended linux/amd64
```

Polecenie `hugo` jest w `PATH` przez `/danaco-nexus/danaco-programs/bin/hugo`. Agent Nexusa uruchamia je przez
`run_program` w piaskownicy zadania. Budowanie strony (`hugo`/`hugo build`) jest **w pełni offline**
— zero zależności sieciowych dla motywu napisanego własnoręcznie (motyw pobierany z internetu
wymagałby sieci przez pośrednik, ale to nie jest konieczne — przepisy niżej budują motyw od zera).
`hugo server` uruchamia PRAWDZIWY serwer HTTP nasłuchujący lokalnie — **zawsze `--bind=127.0.0.1`
i port jawny wyższy niż 1024**, i zawsze zatrzymaj proces (`kill`) przed końcem zadania, dokładnie
jak przy innych serwerach deweloperskich tego serwera (`wp-playground`, `node24-i-ghost`).

## 3. Przegląd poleceń istotnych w praktyce

| Polecenie | Działanie |
|---|---|
| `hugo new site KATALOG` | zakłada szkielet nowego projektu (content/layouts/assets/static/...) |
| `hugo new content ŚCIEŻKA` | tworzy nowy plik treści z domyślnym front matter (z `archetypes/`) |
| `hugo new theme NAZWA` | szkielet nowego motywu w `themes/NAZWA/` |
| `hugo` / `hugo build` | buduje stronę do katalogu `public/` |
| `hugo server` | serwer deweloperski z żywym przeładowaniem przy zmianie plików |
| `hugo env` | wersje wbudowanych bibliotek (Sass, obrazy, Go) |
| `hugo config` | wypisuje efektywną, połączoną konfigurację projektu |
| `hugo mod` | zarządzanie modułami Hugo (zależności motywów/komponentów) |
| `--buildDrafts`/`-D` | dołącza treści oznaczone jako szkic (`draft = true`) |
| `--minify` | minifikuje HTML/CSS/JS/XML wynikowe |
| `--format=toml/yaml/json` | (przy `new site`) format pliku konfiguracyjnego |

## 4. Przepisy krok po kroku (przetestowane na ns341156)

Próby w `~/tmp/skille-proby/hugo/`.

### 4.1 Wersja i pomoc
```
hugo version
hugo help
```
**Wynik próby:** `hugo v0.166.0-...+extended`; pomoc potwierdza dwanaście podkomend (`build`,
`config`, `convert`, `env`, `gen`, `import`, `list`, `mod`, `new`, `server`, `version`,
`completion`) i kluczowe flagi globalne (`-D/--buildDrafts`, `-b/--baseURL`, `-E/--buildExpired`).

### 4.2 `hugo new site` — szkielet projektu z konfiguracją TOML
```bash
hugo new site strona --format=toml
```
**Wynik próby:** kod **0**, komunikat `Congratulations! Your new Hugo project was created`,
struktura katalogów: `content/`, `layouts/`, `assets/`, `static/`, `data/`, `i18n/`, `archetypes/`,
`themes/`, plik `hugo.toml` z `baseURL`/`locale`/`title` — pełny, gotowy do pracy szkielet
JEDNYM poleceniem.

### 4.3 `hugo new content` — nowa treść z domyślnym front matter TOML
```bash
hugo new content posts/pierwszy-wpis.md
```
**Wynik próby:** `Content ".../pierwszy-wpis.md" created` — plik z front matter `+++ date =
'...' draft = true title = 'Pierwszy Wpis' +++` — tytuł wygenerowany automatycznie z nazwy pliku
(myślniki zamienione na spacje, wielkie litery), **`draft = true` domyślnie** — nowa treść NIE
trafia do budowanej strony, dopóki ktoś świadomie nie zmieni na `false` (przepis 4.6).

### 4.4 Własny, minimalny motyw — dwa szablony HTML
```html
<!-- themes/minimalny/layouts/_default/single.html -->
<!DOCTYPE html><html><head><title>{{ .Title }}</title></head>
<body><h1>{{ .Title }}</h1>{{ .Content }}</body></html>
```
**Wynik próby:** motyw wpięty przez `theme = "minimalny"` w `hugo.toml`, poprawnie użyty przy
budowie (przepis 4.6) — szablon Go (`{{ .Title }}`/`{{ .Content }}`) renderuje pola strony wprost,
bez potrzeby instalowania gotowego motywu z internetu do samego przetestowania mechanizmu.

### 4.5 `hugo --minify` — build z pełnym podsumowaniem statystyk
```bash
hugo --minify
```
**Wynik próby:** **9 ms** (`Total in 9 ms`), tabela: `Pages: 9`, `Paginator pages: 0`, `Static
files: 0` — katalog `public/` z gotowymi plikami: `index.html`, `posts/index.html`,
`categories/index.xml`, `sitemap.xml` — pełna strona (w tym automatyczne kanały RSS/XML i mapa
witryny) wygenerowana AUTOMATYCZNIE bez ręcznej konfiguracji tych elementów.

### 4.6 Domyślne pominięcie szkiców i włączenie przez `--buildDrafts`
```bash
hugo                    # bez flagi - szkic pominiety
hugo --buildDrafts       # z flaga - szkic wlaczony
```
**Wynik próby:** bez flagi — treść oznaczona `draft = true` (przepis 4.3) NIE pojawia się nigdzie w
`public/` (`find public -iname "*szkic*"` puste); z `--buildDrafts` ten sam plik trafia do wyniku
(`public/posts/szkic/` istnieje) — potwierdzony, podstawowy mechanizm workflow redakcyjnego: pisz
szkice bezpiecznie w repozytorium, publikuj dopiero świadomą zmianą `draft = false` albo jawną flagą
przy podglądzie roboczym.

### 4.7 Taksonomie — tagi automatycznie z front matter
```toml
tags = ["nexus", "test"]
```
```bash
hugo --buildDrafts
```
**Wynik próby:** katalogi `public/tags/nexus/` i `public/tags/test/` wygenerowane AUTOMATYCZNIE z
samej obecności pola `tags` w front matter — strona tagu (przez motyw z przepisu 4.4, szablon
`list.html`) poprawnie wylistowała wpis: `<h1>Nexus</h1><ul><li><a href=/posts/pierwszy-wpis/>
Pierwszy Wpis</a></li></ul>` — mechanizm taksonomii (tagi, kategorie i własne) jest WBUDOWANY, nie
wymaga żadnej dodatkowej konfiguracji poza wypełnieniem pola w treści.

### 4.8 Sass/SCSS wbudowane w wydaniu extended — realna kompilacja z zagnieżdżeniem
```
$kolor: #2a6df4;
.naglowek { color: $kolor; .podelement { font-weight: bold; } }
```
```html
{{ with resources.Get "sass/styl.scss" | css.Sass | minify }}<style>{{ .Content | safeCSS }}</style>{{ end }}
```
**Wynik próby:** wygenerowany HTML zawiera DOSŁOWNIE `<style>.naglowek{color:#2a6df4}.naglowek
.podelement{font-weight:700}</style>` — zagnieżdżony selektor SCSS poprawnie spłaszczony, zmienna
`$kolor` podstawiona, `font-weight: bold` skonwertowane na `700` przez minifikator — **realna,
działająca kompilacja Sass BEZ jakiejkolwiek zewnętrznej zależności** (ani `sass`/`dart-sass`, ani
Node.js) — to jest właśnie różnica między wydaniem "extended" a zwykłym Hugo.

### 4.9 Własny shortcode — rozszerzenie składni Markdown
```html
<!-- layouts/shortcodes/ramka.html -->
<div class="ramka">{{ .Inner }}</div>
```
```markdown
{{< ramka >}}Tresc w ramce Nexus{{< /ramka >}}
```
**Wynik próby:** wygenerowany HTML zawiera dosłownie `<div class="ramka">Tresc w ramce
Nexus</div>` — shortcode pozwala redaktorowi treści (piszącemu zwykły Markdown) osadzać
gotowe, ostylowane komponenty (ramki, galerie, osadzone wideo) bez pisania HTML wprost w pliku
`.md`, przy zachowaniu pełnej kontroli projektanta nad wyglądem komponentu w warstwie szablonu.

### 4.10 Wielojęzyczność — dwie wersje językowe w jednej konfiguracji
```toml
[languages]
  [languages.en]
    weight = 1
  [languages.pl]
    weight = 2
```
```bash
hugo --buildDrafts
```
**Wynik próby:** tabela statystyk budowy pokazała DWIE kolumny: `EN: 16 stron`, `PL: 10 stron` —
plik `content/posts/pierwszy-wpis.pl.md` (przyrostek języka w nazwie pliku) rozpoznany automatycznie
jako polska wersja tej samej treści, osobne katalogi wynikowe per język w `public/` — mechanizm
wielojęzyczności WBUDOWANY, właściwy dla klienta potrzebującego strony w kilku językach bez osobnych
instalacji/baz danych per wersja językowa.

### 4.11 `hugo server` — serwer deweloperski z żywym podglądem, obie wersje językowe
```bash
hugo server --buildDrafts --port=18460 --bind=127.0.0.1
curl -s -o /dev/null -w "%{http_code}" http://127.0.0.1:18460/
curl -s -o /dev/null -w "%{http_code}" http://127.0.0.1:18460/pl/
```
**Wynik próby:** obie ścieżki odpowiedziały **kodem 200** — serwer deweloperski faktycznie działa i
serwuje OBIE wersje językowe strony testowej z przepisu 4.10 jednocześnie, bez osobnego budowania
`public/` (serwer renderuje w pamięci i przeładowuje przy zmianie plików źródłowych — funkcja nie
testowana osobno w tej krótkiej sesji, ale to standardowe zachowanie trybu `server`).

### 4.12 `hugo env` — wersje wbudowanych bibliotek wydania extended
```bash
hugo env
```
**Wynik próby:** pełna lista potwierdza realne wersje bibliotek WBUDOWANYCH w ten konkretny plik
wykonywalny: `github.com/sass/libsass 3.6.6` (kompilator Sass z przepisu 4.8),
`github.com/webmproject/libwebp v1.6.0`, `code.videolan.org/videolan/dav1d 1.5.3` (dekoder AV1),
`github.com/AOMediaCodec/libavif v1.4.1`, `github.com/KaTeX/KaTeX 0.18.4` (renderowanie wzorów
matematycznych) — sposób na SZYBKIE potwierdzenie, czy konkretna instalacja `hugo` na serwerze
klienta to wydanie "extended" z tymi funkcjami, czy zwykłe (bez tej listy bibliotek).

### 4.13 `hugo new theme` — szkielet nowego motywu do dalszej rozbudowy
```bash
hugo new theme motyw-testowy
```
**Wynik próby:** `Creating new theme in .../themes/motyw-testowy`, struktura identyczna do szkieletu
całego projektu (`layouts/`, `assets/`, `static/`, `content/`, `i18n/`, `archetypes/`,
`hugo.toml`) — gotowy punkt startowy do napisania motywu od zera zamiast ręcznego tworzenia
wszystkich podkatalogów, jak zrobiono ręcznie w przepisie 4.4 dla szybkości.

### 4.14 Polskie daty i responsywne obrazy WebP z pakietu strony (sprawdzone 01.10.2026 na danaco-nexus)

```toml
# hugo.toml
baseURL = "https://example.pl/"
languageCode = "pl-PL"
defaultContentLanguage = "pl"
title = "Blog Danaco"
```
```go-html-template
{{/* layouts/_default/single.html */}}
{{ define "main" }}<h1>{{ .Title }}</h1>
<p class="data">{{ .Date | time.Format ":date_long" }}</p>
{{ with .Resources.GetMatch "zdjecie.jpg" }}
  {{ $m := .Resize "400x webp q80" }}{{ $d := .Resize "800x webp q80" }}
  <img src="{{ $m.RelPermalink }}" srcset="{{ $m.RelPermalink }} 400w, {{ $d.RelPermalink }} 800w"
       width="{{ $m.Width }}" height="{{ $m.Height }}" alt="Zdjęcie">
{{ end }}
{{ .Content }}{{ end }}
```
Wpis jako **pakiet strony** (`content/posty/pierwszy/index.md` + `zdjecie.jpg` obok). `hugo --minify` (0,13 s):
`Pages 10`, `Processed images 2`, w HTML `<p class=data>1 października 2026` i
`srcset="…zdjecie_hu_….webp 400w, …zdjecie_hu_….webp 800w"`. Nazwy miesięcy po polsku działają zarówno
dla `":date_long"`, jak i dla własnego układu (`time.Format "2 January 2006"` → „6 stycznia 2026”) –
decyduje `languageCode`/język strony. Przetworzone obrazy trafiają do `resources/_gen/` (zatwierdzaj w
repozytorium, przyspiesza budowy w CI) i `public/`; `width`/`height` zapobiegają przeskakiwaniu układu (CLS).

### 4.15 Wydajność: 2000 wpisów z tagami

```bash
for i in $(seq 1 2000); do printf -- '---\ntitle: "Wpis %d"\ndate: 2026-01-%02dT10:00:00+01:00\ntags: ["t%d"]\n---\nTreść…\n' \
  $i $(( (i % 28) + 1 )) $(( i % 50 )) $i > content/posty/wpis-$i.md; done
hugo --minify            # Pages 2110, Total in 134 ms (0,16 s z uruchomieniem), public/ 20 MB
hugo --minify            # ponownie: Total in 123 ms
```
2000 wpisów + 50 tagów + listy i kanały RSS w ok. 0,13 s – Hugo nie jest wąskim gardłem nawet dla
dużych serwisów; czas zabierają obrazy (pierwsze przetworzenie) i wtyczki CSS/JS. `public/` zawiera też
`index.xml` (RSS) i `sitemap.xml` generowane automatycznie.

### 4.16 Pułapka: usunięta treść zostaje w `public/` – `--cleanDestinationDir`

```bash
rm content/posty/wpis-*.md && hugo --minify
ls public/posty | wc -l                          # 2003 – stare strony 2000 wpisów nadal w public/
hugo --minify --cleanDestinationDir
ls public/posty | wc -l                          # 3
```
Hugo domyślnie **dopisuje** do `public/`, nie usuwa plików, których źródło zniknęło – po wdrożeniu
usunięte strony dalej byłyby dostępne (i trafiłyby do wyszukiwarki, mapy itp.). W skryptach wdrożenia
zawsze `--cleanDestinationDir` albo budowa do świeżego katalogu (`-d build-$(date +%s)`).

### 4.17 Wyszukiwarka na statycznej stronie: Pagefind (przez uv)

```bash
uv run --no-project --no-progress --with 'pagefind[extended]' python -m pagefind --site public
# Discovered 1 language: pl-pl / Indexed 1 language / Indexed 5 pages      (0,2 s; pobranie przy 1. użyciu 50 MB)
ls public/pagefind      # fragment/ index/ pagefind-component-ui.css pagefind-component-ui.js pagefind-entry.json …
```
Polecenia `pagefind` nie ma w `PATH` – pakiet PyPI `pagefind[extended]` uruchamia się jako moduł
(`uvx --from 'pagefind[extended]' pagefind` kończy się `Package 'pagefind' does not provide any
executables`). Pagefind czyta `lang` z `<html>` (tu `pl-pl`) i dzieli polskie słowa; w szablonie wstaw
komponent `pagefind-component-ui.js` albo API `pagefind.js`. Indeks budujesz po każdym `hugo` (na
czystym `public/` – przepis 4.16, inaczej indeksuje usunięte strony: 2055 zamiast 5).

### 4.18 Wydanie przez Caddy: kompresja, długie cache dla zasobów, strona 404

```caddyfile
:18771 {
	bind 127.0.0.1
	root * public
	encode zstd gzip
	file_server
	@zasoby path *.webp *.css *.js *.woff2
	header @zasoby Cache-Control "public, max-age=31536000, immutable"
	handle_errors {
		rewrite * /404.html
		file_server
	}
}
```
```bash
caddy run --config Caddyfile --adapter caddyfile &
curl -s -o /dev/null -w '%{http_code} %{content_type}\n' 127.0.0.1:18771/posty/pierwszy/   # 200 text/html; charset=utf-8
curl -sI -H 'Accept-Encoding: zstd' 127.0.0.1:18771/index.xml | grep -i content-encoding   # zstd
curl -sI 127.0.0.1:18771/posty/pierwszy/zdjecie_hu_….webp | grep -i cache-control         # public, max-age=31536000, immutable
```
Pliki z odciskiem w nazwie (`_hu_<hash>.webp`, `resources.Fingerprint` dla CSS/JS) mogą mieć roczny
cache – nowa wersja dostaje nową nazwę. HTML – bez długiego cache. W produkcji domena zamiast portu i
TLS automatycznie (skill `caddy`).

## 5. Jakość, wydajność, limity, pułapki

- **Budowanie jest BARDZO szybkie** — 9 ms dla małej witryny testowej (przepis 4.5); nawet duże,
  realne witryny klienta (setki/tysiące stron) zwykle budują się w pojedyncze sekundy — jedna z
  głównych przewag generatorów statycznych nad CMS z bazą danych przy każdym żądaniu.
- **`draft = true` domyślne dla nowej treści** (przepis 4.3) — częsta pułapka "dlaczego mój nowy
  wpis się nie pojawia" — zawsze sprawdź pole `draft` w front matter przed szukaniem błędu gdzie
  indziej.
- **Format front matter zależy od formatu konfiguracji projektu** (TOML `+++`/YAML `---`/JSON) —
  ustalony przy `hugo new site --format=...`; skrypt modyfikujący front matter programowo musi
  rozpoznać WŁAŚCIWY format tego konkretnego projektu, nie zakładać jednego uniwersalnie.
- **Sass wymaga wydania "extended"** (przepis 4.8/4.12) — zwykłe (nie-extended) `hugo` nie ma
  wbudowanego `css.Sass`; zawsze sprawdź `hugo version`/`hugo env` na instalacji klienta przed
  zaprojektowaniem motywu zależnego od kompilacji SCSS.
- **`hugo server` do podglądu, nie do produkcji** — do faktycznego hostowania zbudowanej strony
  (katalog `public/`) właściwym narzędziem jest `caddy` (serwer plików statycznych) albo dowolny
  serwer WWW klienta, nigdy wbudowany serwer deweloperski Hugo wystawiony bezpośrednio do internetu.
- **Zawsze zatrzymaj `hugo server`** (`kill`) przed końcem zadania — proces nasłuchuje w
  nieskończoność, dokładnie jak inne serwery deweloperskie tego serwera.

## 6. Łączenie z innymi programami i weryfikacja wyniku

- **`caddy`** — hostowanie WŁAŚCIWEGO, zbudowanego katalogu `public/` w produkcji u klienta, z
  automatycznym HTTPS; Hugo generuje pliki, `caddy` je serwuje.
- **`git`** — typowy przepływ pracy treści: repozytorium z plikami `.md` i motywem, `hugo` budowany
  automatycznie w pipeline CI/CD przy każdym `push`, wynik wdrażany na serwer klienta.
- **`svgo`/`oxipng`/`cwebp`** (osobne narzędzia serwera) — optymalizacja obrazów PRZED umieszczeniem
  w `static`/`assets`, uzupełniająca wbudowane przetwarzanie obrazów Hugo (`resources.Get` +
  `.Resize`/`.Fit`, niewykorzystane osobno w tej sesji, ale standardowa funkcja Hugo Pipes).
- **`vnu`** — walidacja poprawności HTML wygenerowanego przez `hugo` przed publikacją, tak jak przy
  ręcznie pisanym HTML.
- **Weryfikacja wyniku:** kod wyjścia `hugo`/`hugo build` (0 = sukces), tabela statystyk budowy w
  logu (liczba stron/plików — nagła zmiana na 0 stron zwykle oznacza błąd konfiguracji/motywu),
  `curl` do `hugo server` albo do wdrożonej strony jako końcowe potwierdzenie działania.

## 7. Wybór formatu treści i motywu — decyzje praktyczne dla klienta

Trzy formaty front matter (TOML `+++`, YAML `---`, JSON) są RÓWNOWAŻNE funkcjonalnie — wybór to
kwestia preferencji zespołu redakcyjnego klienta: YAML czytelniejszy dla osób znających konfigurację
Kubernetesa/CI, TOML (domyślny w nowszych wersjach Hugo, potwierdzony w przepisie 4.2) bardziej
jednoznaczny składniowo (mniej podatny na błędy wcięć niż YAML). Dla motywu: pisanie WŁASNEGO od
zera (przepisy 4.4/4.13) ma sens przy prostej, unikalnej stronie klienta z pełną kontrolą nad każdym
elementem HTML; gotowy motyw ze `themes.gohugo.io` przyspiesza start kosztem elastyczności i
konieczności zrozumienia CUDZEJ struktury szablonów przy modyfikacji — dla szybkiej demonstracji
koncepcji klientowi własny, minimalny motyw (jak w tej sesji) jest zwykle szybszy niż nauka
gotowego, rozbudowanego motywu tylko po to, by zmienić jeden szczegół.

## Checklista

- [ ] `hugo.toml` z `languageCode = "pl-PL"` (polskie daty), `baseURL` docelowy.
- [ ] Obrazy w pakietach stron, przetwarzane `Resize "…x webp"` z `srcset`, `width`/`height`.
- [ ] Budowa wdrożeniowa: `hugo --minify --cleanDestinationDir`; potem indeks Pagefind, jeśli jest wyszukiwarka.
- [ ] Kontrola: liczba stron w podsumowaniu, linki (`lychee`), dostępność (`pa11y`), podgląd w przeglądarce.
- [ ] Serwowanie: Caddy z kompresją i długim cache tylko dla plików z odciskiem.

## Ścieżka nauki

1. Przepisy 4.1–4.5 – szkielet, treść, motyw, build.
2. Przepisy 4.6–4.10, 4.14 – szkice, taksonomie, SCSS, shortcode'y, wielojęzyczność, polskie daty, obrazy.
3. Przepisy 4.11–4.13, 4.15 – serwer deweloperski, środowisko, motywy, wydajność.
4. Przepisy 4.16–4.18 – czyste wdrożenie, wyszukiwarka, serwowanie.

## 8. Licencja

Hugo jest na licencji **Apache License 2.0** — bez ograniczeń użycia komercyjnego. Motywy pobrane
z `themes.gohugo.io` mają WŁASNE, niezależne licencje (zwykle MIT/Apache, ale nie zawsze) —
sprawdzaj licencję KONKRETNEGO motywu przed rekomendacją klientowi do użytku komercyjnego, dokładnie
jak przy motywach Ghost czy wtyczkach WordPress.
