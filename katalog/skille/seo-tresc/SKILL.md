---
name: seo-tresc
description: "Audyt SEO witryny i analiza treści: `advertools` 0.18 (crawler Scrapy do tabeli: statusy, title, meta, H1, canonical, linki, JSON-LD, przekierowania; mapy witryny; robots.txt przez API Pythona), `trafilatura` 2.2 (główna treść strony do Markdown/JSON z metadanymi), `osadzenia-pl` (polskie osadzenia MMLW: grupowanie fraz, dopasowanie frazy do podstrony) oraz przetestowany skrypt `references/audyt_crawl.py` (ustalenia z wagami: statusy, noindex, canonical, duplikaty title i opisów, H1, alt, cienka treść, sieroty i rozjazdy z mapą witryny). Sięgaj po ten skill przy „audyt SEO strony klienta lub konkurencji”, „inwentarz podstron”, „duplikaty title”, „co jest w mapie witryny, a czego nie ma w linkach”, „wyciągnij treść artykułów konkurencji”, „przypisz frazy do podstron”. Dane z Google → `gsc`; title w pikselach i brief → `copy-seo-badanie`; martwe linki → `lychee`; dane strukturalne pojedynczej strony → `extruct` (`python-web`)."
---

# seo-tresc — crawl, audyt i treść

## 1. Co robi każde narzędzie i jak się łączą

| Narzędzie | Daje | Nie daje |
|---|---|---|
| `advertools crawl` | tabelę podstron: `url`, `status`, `title`, `meta_desc`, `h1`…`h6` (wiele wartości łączonych `@@`), `canonical`, `links_url/text/nofollow`, `img_src`, `jsonld_*`, `body_text`, `depth`, `redirect_*` (gdy było przekierowanie), nagłówki HTTP | renderowania JS; `meta robots` i `alt` tylko przez własne selektory XPath |
| `advertools sitemaps` | CSV z mapy witryny (`loc`, `lastmod`, indeksy map) | sprawdzenia statusów adresów |
| `advertools.robotstxt_to_df/_test` (Python) | dyrektywy robots.txt i test „czy wolno pobrać adres” | (podpolecenie CLI `robots` jest uszkodzone) |
| `trafilatura` | główną treść artykułu bez menu i stopki + tytuł, opis, data | dobrej ekstrakcji na bardzo krótkich stronach |
| `osadzenia-pl` | wektory MMLW (1024 wym.), grupy fraz, ranking tekstów wobec zapytania | wolumenów wyszukiwań |
| `references/audyt_crawl.py` | listę ustaleń z wagami z pliku crawla | — |

Łańcuch audytu: **crawl → audyt techniczny i on-page → treść stron → dopasowanie fraz**.

Kiedy NIE: strona renderowana wyłącznie JavaScriptem (SPA bez SSR) — crawler zobaczy pusty szablon;
użyj `playwright-mcp`/`shot-scraper html`. Dane o ruchu — `gsc`. Wydajność — `lighthouse`.

## 2. Na serwerze

| Program | Polecenie | Wersja / środowisko |
|---|---|---|
| advertools | `/danaco-nexus/danaco-programs/bin/advertools` | 0.18.0, Scrapy, środowisko `/danaco-nexus/danaco-programs/web/seo/srodowisko` (pandas 3.0.6) |
| trafilatura | `/danaco-nexus/danaco-programs/bin/trafilatura` | 2.2.0, to samo środowisko |
| osadzenia-pl | `/danaco-nexus/danaco-programs/bin/osadzenia-pl` | MMLW `mmlw-retrieval-roberta-large`, środowisko `wiedza`, offline |
| Python do analiz | `/danaco-nexus/danaco-programs/web/seo/srodowisko/bin/python` | pandas, advertools jako biblioteka |

## 3. Wiedza: co sprawdza dobry audyt i jak ważyć ustalenia

**Łańcuch indeksowalności** (każde ogniwo może wyłączyć stronę z Google):
status 200 → robots.txt nie blokuje → brak `noindex` (meta lub nagłówek `X-Robots-Tag`) →
`canonical` wskazuje samą stronę → strona osiągalna linkami wewnętrznymi → jest w mapie witryny.

| Waga | Przykłady | Dlaczego |
|---|---|---|
| krytyczne | 4xx/5xx na stronach z linków, ważne strony z `noindex`/blokadą robots, brak title, canonical wszystkich stron na stronę główną | strona wypada z wyników albo nie trafia do nich wcale |
| ważne | duplikaty title/opisów, brak H1, przekierowania w linkach wewnętrznych, strony z mapy nieosiągalne linkami (sieroty), `noindex` w mapie witryny, canonical na inny adres | rozmycie sygnałów, marnowanie budżetu indeksowania, sprzeczne sygnały |
| drobne | długość title/opisu, kilka H1, obrazy bez `alt`, mało treści, strony brak w mapie | jakość wyniku i dostępność; do poprawy w kolejnym cyklu |

Raport dla klienta: liczba stron i ustaleń wg wag, potem lista z adresem i konkretną zmianą
(„/oferta.html — title identyczny jak strony głównej → ‘Oferta ekspresów do kawy z serwisem | Kawa i
Spółka’”). Długości title/opisu oceniaj w pikselach (`copy-serp`, skill `copy-seo-badanie`);
progi znakowe w skrypcie to filtr wstępny.

## 4. Przepisy (sprawdzone 02.10.2026 na witrynie próbnej 127.0.0.1:18070)

Witryna próbna: 4 strony + adres 301 + odnośnik do 404, strona `noindex`, canonical „kontakt → /”,
dwa H1, obraz bez `alt`, zduplikowany title, mapa witryny z usuniętym adresem, robots.txt.

### Przepis 1. Crawl — adresy zawsze przez stdin, domena zawsze w `-d`

```bash
echo https://strona.pl/ | advertools crawl crawl.jl -l 1 -d strona.pl \
  --xpath-selectors "meta_robots=//meta[@name='robots']/@content" "img_bez_alt=count(//img[not(@alt) or @alt=''])" \
  --custom-settings CLOSESPIDER_PAGECOUNT=500 DOWNLOAD_DELAY=0.5 CONCURRENT_REQUESTS_PER_DOMAIN=2 "USER_AGENT=DanacoAudyt/1.0"
```

Wynik próby: 5 wierszy w 2,7 s (`/` 200, `kontakt`, `blog`, `oferta` 200, `nie-ma.html` 404 z
`depth 2`). Dlaczego tak:
- **CLI czyta adresy ze stdin, gdy stdin nie jest terminalem** (`advertools/cli.py`:
  `if sys.stdin.isatty(): …argumenty… else: …stdin…`). W skrypcie i w powłoce agenta adres podany
  jako argument jest ignorowany: z otwartym stdin polecenie **wisi**, z `</dev/null` kończy się
  `error: please provide a value for url_list`. To samo dotyczy `sitemaps` i `wordfreq`.
- Bez `-d` crawl pojedynczego adresu z przekierowaniem zapisał **pusty plik** (cel uznany za
  „offsite”); z `-d` — wiersz z `redirect_urls`, `redirect_reasons: 301`, `redirect_times: 1`.
- `meta robots` i `alt` nie są domyślnymi kolumnami — dodają je selektory XPath (`meta_robots:
  noindex` dla bloga, `img_bez_alt: 1.0` dla strony głównej).
- `CLOSESPIDER_PAGECOUNT` liczy także żądanie robots.txt — ustawiaj z zapasem; `DOWNLOAD_DELAY`
  i `CONCURRENT_REQUESTS_PER_DOMAIN` — grzecznie wobec cudzego serwera.
- Przekierowanie wewnętrzne do strony już zaplanowanej crawler pomija (deduplikacja), więc pełną
  listę przekierowań w linkach daje `lychee -m 0` (skill `lychee`).

### Przepis 2. Mapa witryny i robots.txt

```bash
echo https://strona.pl/sitemap.xml | advertools sitemaps > mapa.csv      # loc,lastmod,sitemap,…; indeksy map rozwija sam
/danaco-nexus/danaco-programs/web/seo/srodowisko/bin/python -c "
import advertools as adv
print(adv.robotstxt_to_df('https://strona.pl/robots.txt')[['directive','content']])
print(adv.robotstxt_test('https://strona.pl/robots.txt', user_agents=['*','Googlebot'], urls=['/koszyk/1','/oferta.html']))"
```

Wynik próby: dyrektywy `User-agent *`, `Disallow /koszyk/`, `Sitemap …`; test: `/koszyk/1` →
`can_fetch False`, `/oferta.html` → `True` dla obu agentów. Podpolecenie CLI `advertools robots`
kończy się `UnboundLocalError: cannot access local variable 'output_file'` (z `-o` i bez) — błąd
wersji 0.18.0, używaj API.

### Przepis 3. Audyt jednym poleceniem

```bash
/danaco-nexus/danaco-programs/web/seo/srodowisko/bin/python /danaco-nexus/danaco-programs/katalog/skille/seo-tresc/references/audyt_crawl.py \
  crawl.jl --mapa mapa.csv --csv ustalenia.csv
```

Wynik próby: `stron: 5 (200: 4, indeksowalnych: 3), ustaleń: 16 (krytyczne 1, ważne 7, drobne 8)` —
404 `nie-ma.html`; brak opisu `oferta`; canonical `kontakt → /`; `blog` z `noindex` i jednocześnie
w mapie; `usunieta.html` w mapie, nieosiągalna linkami; zduplikowany title `/` i `oferta`; dwa H1
(„Oferta | Promocje”); obraz bez `alt`; mało treści; title i opis za krótkie. Każde ustalenie
z wiersza zgadza się z tym, co celowo zepsuto w witrynie próbnej. Progi zmienisz w nagłówku pliku.

### Przepis 4. Treść stron: trafilatura

```bash
trafilatura -u https://strona.pl/artykul --output-format markdown --with-metadata    # 0,5 s
trafilatura -i lista_adresow.txt --output-format json --with-metadata --parallel 4 > tresci.jsonl
trafilatura --sitemap https://strona.pl/sitemap.xml --list                             # adresy z mapy
```

Front-matter z `title`, `url`, `description`, `sitename`; potem czysta treść. Ograniczenia
sprawdzone: na bardzo krótkiej stronie do treści trafia menu (`oferta.html`: „Oferta Promocje Start
Oferta Blog Kontakt … Krótko. Cennik”) — treści poniżej ~100 słów oceniaj ręcznie; `--sitemap`
odrzuca adresy bez domeny (`invalid URL: http://127.0.0.1:18070/sitemap.xml`) — na lokalnej kopii
użyj `advertools sitemaps`; `noindex` nie wpływa na ekstrakcję. `--json` bez `--with-metadata`
daje sam tekst.

### Przepis 5. Grupowanie fraz i dopasowanie frazy do podstrony

```bash
nice -n 19 osadzenia-pl grupuj frazy.txt --prog 0.9          # 7 s (ładowanie modelu)
nice -n 19 osadzenia-pl szukaj "kontakt z serwisem w Łodzi" strony.txt -k 2
nice -n 19 osadzenia-pl koduj frazy.txt -o wektory.json      # albo .npy
```

Próba na pięciu frazach jednej niszy (ekspres do kawy, ekspres ciśnieniowy do domu, młynek żarnowy,
odkamienianie ekspresu, serwis ekspresów Łódź): próg 0,85 i 0,88 → **jedna grupa**; 0,90 → dwie
(serwis osobno); 0,92 → pięć osobnych. W obrębie jednej branży podobieństwo tła jest wysokie —
dobierz próg na próbce (zwykle 0,9–0,92), a granice grup sprawdź po intencji (skill
`copy-seo-badanie`: informacyjna / komercyjna / transakcyjna / lokalna).

Dopasowanie frazy do strony: plik `strony.txt` z wierszem na stronę („title | H1 | początek treści”,
zbudowany z `crawl.jl` w pandas) → `szukaj` zwrócił `0.801 Kontakt – Kawa i Spółka …` przed
`0.629 … Oferta …`. Fraza bez strony z wynikiem ≳ 0,75 to luka treściowa; dwie strony z bliskim
wynikiem — ryzyko kanibalizacji (potwierdź w `gsc`).

`koduj -o *.json` do 01.10.2026 zapisywał same `NaN` (zaokrąglanie wektora `float16`); naprawione
02.10.2026 (rzutowanie na `float32`): 5 wektorów × 1024, 0 `NaN`, norma 1,0. Dla dużych zbiorów
`.npy` jest mniejszy i szybszy.

### Przepis 6. Treść konkurencji (analiza, nie kopiowanie)

```bash
echo https://konkurent.pl/sitemap.xml | advertools sitemaps > k-mapa.csv
cut -d, -f1 k-mapa.csv | tail -n +2 | grep '/blog/' | head -50 > k-adresy.txt
trafilatura -i k-adresy.txt --output-format json --with-metadata > k-tresci.jsonl
```

Potem: długość tekstów, tematy (grupy `osadzenia-pl`), daty (`lastmod`, `date`), frazy
(`slowa-kluczowe`). Treść konkurencji to materiał analizy — nie przenoś jej do tekstów klienta.

## 5. Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `advertools crawl URL plik.jl` wisi | stdin nie jest terminalem, CLI czeka na adresy | `echo URL \| advertools crawl plik.jl …` |
| `error: please provide a value for url_list` | stdin pusty (`</dev/null`) | jw. |
| pusty `plik.jl` | brak `-d`, przekierowanie poza „dozwolone” | `-d domena` |
| brak kolumn `meta_robots`, `img_bez_alt` | nie są domyślne | `--xpath-selectors` (przepis 1) |
| `UnboundLocalError … output_file` | błąd `advertools robots` 0.18.0 | API `robotstxt_to_df` |
| `invalid URL` w `trafilatura --sitemap` | adres bez domeny | `advertools sitemaps` |
| menu w treści z trafilatury | bardzo krótka strona | ocena ręczna |
| wszystkie frazy w jednej grupie | próg za niski dla jednej branży | `--prog 0.9`–`0.92` |
| `NaN` w JSON z `osadzenia-pl` | stara wersja programu | naprawione 02.10.2026 |
| crawl trwa godzinami | brak limitu na dużej witrynie | `CLOSESPIDER_PAGECOUNT`, `-l` |

## 6. Łączenie z innymi programami

| Program / skill | Rola |
|---|---|
| `gsc` | które z ustaleń dotyczą stron z ruchem (priorytet) |
| `copy-seo-badanie` (`copy-serp`, `copy-podpowiedzi`, `copy-konkurencja`) | nowe title/opisy w pikselach, frazy, brief |
| `lychee` | martwe linki i przekierowania w całej witrynie |
| `vnu`, `achecker` | poprawność HTML i dostępność stron z listy |
| `slowa-kluczowe` | frazy z treści wyciągniętej trafilaturą |
| `extruct` (`python-web`) | pełne dane strukturalne pojedynczej strony |

## 7. Licencje

advertools — MIT (Scrapy — BSD-3-Clause); trafilatura — Apache-2.0; model MMLW — Apache-2.0.
Treści pobierane z cudzych witryn podlegają prawu autorskiemu ich właścicieli.
