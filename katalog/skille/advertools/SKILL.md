---
name: advertools
description: "Przeszukuje witrynę crawlerem Scrapy i zapisuje każdą podstronę jako wiersz tabeli (status HTTP, title, meta description, H1–H6, canonical, linki, obrazy, JSON-LD, Open Graph, nagłówki odpowiedzi), czyta mapy witryny do CSV i reguły robots.txt; skrypt paczki zamienia crawl w listę ustaleń SEO z wagami. Używaj zawsze, gdy zadanie brzmi: audyt SEO witryny, inwentarz podstron, duplikaty title i opisów, strony z noindex, sieroty z mapy witryny, co blokuje robots.txt, porównaj strukturę witryny konkurencji."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1061
  program: advertools
  dziedzina: web
  plik: SKILL.md
  wersja-programu: "0.18.0"
---

# advertools — crawl witryny, mapy witryny i robots.txt

`advertools crawl` uruchamia pająka Scrapy i zapisuje każdą odwiedzoną stronę jako wiersz JSON Lines:
`url`, `status`, `title`, `meta_desc`, `h1`…`h6` (kilka wartości łączonych `@@`), `canonical`,
`links_url`/`links_text`/`links_nofollow`, `img_src`, `body_text`, `depth`, `jsonld_*`, `og:*`,
`redirect_*`, nagłówki żądania i odpowiedzi. `advertools sitemaps` zamienia mapę witryny (także
indeks map) na CSV. Program działa w środowisku `/danaco-nexus/danaco-programs/web/seo/srodowisko`
(pandas 3.0), którego Pythona używasz do analiz i API (`robotstxt_test`).

## Kiedy advertools, a kiedy inny program

- **advertools** — obraz całej witryny: które strony istnieją, jak są powiązane linkami, co mają
  w title, opisie, H1, canonical i robots; audyt techniczny i on-page.
- **lychee** — same martwe linki i przekierowania w zbudowanych plikach lub pod adresami; szybszy
  i z kodem wyjścia do kontroli w CI.
- **extruct** — pełne, zagnieżdżone dane strukturalne pojedynczej strony.
- **gsc** — co Google faktycznie pokazuje i ile kliknięć daje każda strona (wymaga dostępu do Search Console).
- **copy-serp** — długość title i opisu w pikselach; progi znakowe audytu to tylko filtr wstępny.
- **copy-konkurencja**, **slowa-kluczowe**, **yake** — treść i frazy; advertools daje tylko surowy `body_text`.
- **shot-scraper**, **chrome** — witryna renderowana JavaScriptem (SPA bez SSR): crawler widzi pusty szablon.

## Zasady pracy

1. **Adresy podawaj przez stdin** (`echo URL | advertools crawl wynik.jl …`). CLI czyta argumenty
   tylko wtedy, gdy stdin jest terminalem; w skrypcie i w powłoce agenta adres w argumencie jest
   ignorowany — z otwartym stdin polecenie wisi, a z `</dev/null` wypisuje
   `error: please provide a value for url_list` i kończy się kodem 0. To samo dotyczy `sitemaps`.
2. **Zawsze `-d host` bez schematu i portu** (`-d 127.0.0.1`, `-d strona.pl`). Bez niego crawl
   adresu z portem zapisał pusty plik (start uznany za „offsite”).
3. **`-l 1` włącza śledzenie linków, nie ustala głębokości.** Głębokość ogranicza
   `--custom-settings DEPTH_LIMIT=2`, liczbę stron `CLOSESPIDER_PAGECOUNT=500` (liczy też robots.txt).
4. **Plik wyniku musi kończyć się `.jl` lub `.jsonl` i jest dopisywany.** Przed powtórnym crawlem
   usuń stary plik, inaczej wiersze się zdublują.
5. **Cudzy serwer traktuj grzecznie:** `DOWNLOAD_DELAY=0.5 CONCURRENT_REQUESTS_PER_DOMAIN=2
   "USER_AGENT=DanacoAudyt/1.0"`. Crawler respektuje robots.txt (`ROBOTSTXT_OBEY` domyślnie włączone).
6. **Kolumny `meta robots` i licznik obrazów bez `alt` dodaj selektorami XPath** (przepis 1) —
   domyślnie ich nie ma, a skrypt audytu bez nich nie wykryje `noindex` ani brakującego `alt`.

## Przepisy

Witrynę próbną z celowymi usterkami (404, `noindex`, dwa H1, zduplikowany title, obraz bez `alt`,
sierota w mapie) tworzy `$SKILL_DIR/scripts/witryna-proba.sh <katalog> <port>`.

Crawl lokalnej witryny z selektorami XPath i ograniczeniem głębokości:

```bash przepis
sh "$SKILL_DIR/scripts/witryna-proba.sh" site 18751 >/dev/null
python3 -m http.server 18751 --bind 127.0.0.1 -d site >/dev/null 2>&1 & S=$!; trap 'kill $S' EXIT; sleep 1
echo http://127.0.0.1:18751/ | advertools crawl crawl.jl -l 1 -d 127.0.0.1 \
  --xpath-selectors "meta_robots=//meta[@name='robots']/@content" "img_bez_alt=count(//img[not(@alt) or @alt=''])" \
  --custom-settings LOG_LEVEL=ERROR DEPTH_LIMIT=2
jq -r '[.status, .url, (.h1 // "-"), (.meta_robots // "-")] | @tsv' crawl.jl | sort
# oczekiwane: 404	http://127.0.0.1:18751/nie-ma.html
# oczekiwane: Oferta@@Promocje
# oczekiwane: noindex
```

Mapa witryny do CSV (indeksy map rozwija sam, `-r 0` wyłącza):

```bash przepis
sh "$SKILL_DIR/scripts/witryna-proba.sh" site 18752 >/dev/null
python3 -m http.server 18752 --bind 127.0.0.1 -d site >/dev/null 2>&1 & S=$!; trap 'kill $S' EXIT; sleep 1
echo http://127.0.0.1:18752/sitemap.xml | advertools sitemaps 2>/dev/null > mapa.csv
head -1 mapa.csv | cut -d, -f1-3
cut -d, -f1 mapa.csv | grep usunieta
# oczekiwane: loc,lastmod,sitemap
# oczekiwane: http://127.0.0.1:18752/usunieta.html
```

Pełny audyt: crawl, mapa i lista ustaleń z wagami (krytyczne, ważne, drobne):

```bash przepis
sh "$SKILL_DIR/scripts/witryna-proba.sh" site 18753 >/dev/null
python3 -m http.server 18753 --bind 127.0.0.1 -d site >/dev/null 2>&1 & S=$!; trap 'kill $S' EXIT; sleep 1
echo http://127.0.0.1:18753/ | advertools crawl crawl.jl -l 1 -d 127.0.0.1 \
  --xpath-selectors "meta_robots=//meta[@name='robots']/@content" "img_bez_alt=count(//img[not(@alt) or @alt=''])" \
  --custom-settings LOG_LEVEL=ERROR
echo http://127.0.0.1:18753/sitemap.xml | advertools sitemaps 2>/dev/null > mapa.csv
"$SKILL_DIR/scripts/audyt-crawl.py" crawl.jl --mapa mapa.csv --csv ustalenia.csv | head -1
grep -c 'noindex, a jest w mapie witryny' ustalenia.csv
# oczekiwane: krytyczne 1
# oczekiwane: 1
```

robots.txt przez API Pythona (podpolecenie CLI `advertools robots` w 0.18.0 kończy się
`UnboundLocalError`):

```bash przepis
sh "$SKILL_DIR/scripts/witryna-proba.sh" site 18754 >/dev/null
python3 -m http.server 18754 --bind 127.0.0.1 -d site >/dev/null 2>&1 & S=$!; trap 'kill $S' EXIT; sleep 1
/danaco-nexus/danaco-programs/web/seo/srodowisko/bin/python -W ignore -c "
import advertools as adv
t = adv.robotstxt_test('http://127.0.0.1:18754/robots.txt', user_agents=['*', 'Googlebot'], urls=['/koszyk/1', '/oferta.html'])
print(t[['user_agent', 'url_path', 'can_fetch']].to_string(index=False))" 2>/dev/null
# oczekiwane: Googlebot    /koszyk/1      False
```

Zła nazwa pliku wyniku kończy się błędem przed crawlem (kod 1):

```bash przepis
if echo http://127.0.0.1:1/ | advertools crawl wynik.json -d 127.0.0.1 2>blad.txt; then echo "kod 0"; else echo "kod $?"; fi
grep -o "output_file ends with '.jl' or '.jsonl'" blad.txt
# oczekiwane: kod 1
# oczekiwane: output_file ends with '.jl' or '.jsonl'
```

Crawl cudzej witryny (ruch do obcego serwera — tylko na zlecenie, z limitami):

```bash
echo https://strona.pl/ | advertools crawl strona.jl -l 1 -d strona.pl www.strona.pl \
  --custom-settings CLOSESPIDER_PAGECOUNT=500 DEPTH_LIMIT=4 DOWNLOAD_DELAY=0.5 \
  CONCURRENT_REQUESTS_PER_DOMAIN=2 "USER_AGENT=DanacoAudyt/1.0" LOG_LEVEL=WARNING
```

## Opcje używane na co dzień

| Polecenie / opcja | Działanie |
|---|---|
| `advertools crawl WYNIK.jl -l 1 -d HOST` | crawl od adresów ze stdin, śledzenie linków w obrębie hostów z `-d` |
| `--xpath-selectors "nazwa=XPATH" …` | dodatkowe kolumny (meta robots, `hreflang`, liczniki) |
| `--css-selectors "nazwa=SELEKTOR" …` | to samo selektorem CSS (`cena=.price::text`) |
| `--include-url-regex`, `--exclude-url-regex` | zawężenie śledzonych adresów (np. bez `/koszyk/`) |
| `--exclude-url-params utm_source …` | pomijanie adresów z parametrami (filtry, sortowanie) |
| `--custom-settings K=W …` | ustawienia Scrapy: `DEPTH_LIMIT`, `CLOSESPIDER_PAGECOUNT`, `DOWNLOAD_DELAY`, `USER_AGENT`, `LOG_LEVEL` |
| `advertools sitemaps [-r 0]` | mapa witryny ze stdin do CSV (`loc`, `lastmod`, `sitemap`, rozmiar, data pobrania) |
| `advertools headers WYNIK.jl` | same nagłówki odpowiedzi adresów ze stdin (bez treści) |

## Pułapki

- Kody wyjścia nie są wiarygodne: brak adresu kończy się kodem 0, a nieosiągalny serwer daje kod 0
  i wiersz bez `status`, za to z kolumną `errors` (`Connection refused`). O sukcesie świadczą wiersze
  w `.jl` ze statusem: `jq -r '.status // "błąd: \(.errors)"' crawl.jl`.
- Każde wywołanie trwa kilka sekund niezależnie od wielkości witryny (import pandas i start
  procesu Scrapy) — crawluj witrynę jednym poleceniem, nie stronę po stronie w pętli.
- Strona `/` i `/index.html` to dla crawlera dwa adresy z tą samą treścią; w audycie wyjdą jako
  duplikat title. Ujednolić linki albo dodać canonical.
- Przekierowanie do adresu już zaplanowanego crawler pomija (deduplikacja), więc pełną listę
  przekierowań w linkach daje `lychee -m 0`.
- Do 10.10.2026 każde wywołanie wypisywało na stderr `SyntaxWarning: invalid escape sequence` z
  pakietu; nakładka ustawia teraz `PYTHONWARNINGS=ignore::SyntaxWarning`.
- `advertools robots` (CLI) w 0.18.0 nie działa (`UnboundLocalError: … output_file`); używaj API
  `robotstxt_to_df` i `robotstxt_test`.

## Weryfikacja wyniku

`wc -l crawl.jl` > 0 → statusy (`jq -r .status crawl.jl | sort | uniq -c`) → audyt skryptem paczki →
każde ustalenie „krytyczne” sprawdzone ręcznie (`curl -I`) → raport z listą adresów i konkretną zmianą.

## Pliki paczki

- `scripts/witryna-proba.sh` — tworzy witrynę próbną z usterkami SEO dla podanego portu; użyj do
  przepisów i do sprawdzenia własnego potoku audytu przed crawlem witryny klienta.
- `scripts/audyt-crawl.py` — lista ustaleń z wagami z pliku `.jl` (statusy, `noindex`, title, opisy,
  H1, canonical, `alt`, cienka treść, rozjazdy z mapą); progi w nagłówku pliku. Uruchamiaj po crawlu
  z selektorami z przepisu 1.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `advertools` · danaco-id-1061 · plik `SKILL.md`
