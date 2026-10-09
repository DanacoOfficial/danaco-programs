---
name: python-przegladarka
description: "Pobieranie i ekstrakcja danych ze stron WWW w środowisku `python-przegladarka`: Scrapy 2.19 (pająki, paginacja, potoki walidacji, eksport JSON Lines/CSV, robots.txt, AutoThrottle, statystyki), scrapy-playwright (strony z JavaScriptem), crawl4ai 0.9.4 / `crwl` (strona → czysty Markdown dla modeli językowych). Uczy etycznego i kompletnego crawlowania: rozliczenie każdej strony (zapisane + odrzucone + zablokowane przez robots + błędy = wszystkie), walidacja pól w potoku, przecinek dziesiętny w cenach, unikanie duplikatów, ostrożność przy sprzątaniu przeglądarek na współdzielonym serwerze. Sięgaj, gdy pada: scraping, crawler, pająk, Scrapy, pobierz dane ze strony, lista produktów ze sklepu, strona do Markdown, crawl4ai, robots.txt."
license: "Scrapy — BSD-3-Clause; scrapy-playwright — BSD-3-Clause; crawl4ai — Apache-2.0; Protego — BSD-3-Clause; Playwright — Apache-2.0."
---

# python-przegladarka — Scrapy, scrapy-playwright, crawl4ai

## 1. Do czego służy i kiedy sięgać

| Zadanie | Wybór |
|---|---|
| wiele stron jednego serwisu, strukturalne dane (produkty, ogłoszenia, artykuły) | **Scrapy** (pająk) |
| strony, które bez JavaScriptu są puste | **scrapy-playwright** (`meta={"playwright": True}`) |
| treść strony jako Markdown do streszczenia / RAG | **`crwl`** (crawl4ai) |
| jeden plik JSON z API | `curl` + `jq` (bez pająka) |
| sprawdzenie linków, dostępności | `analiza-tresci-i-stron-www` (linkinator, achecker) |
| klikanie w aplikacji, logowanie, formularze | `wdio`, `playwright` |

Zasady prawne i etyczne: dane z serwisu klienta albo publiczne dane z poszanowaniem regulaminu
i `robots.txt`; bez danych osobowych bez podstawy prawnej (RODO); ograniczona szybkość; opisowy
`USER_AGENT` z kontaktem.

## 2. Na serwerze (sprawdzone 02.10.2026)

- Polecenia `scrapy`, `crwl`, `python-przegladarka` — jedno środowisko
  `/danaco-nexus/danaco-programs/web/python-przegladarka/srodowisko` (Python 3.13.15): Scrapy 2.19.0
  (lxml 6.1.3, Twisted 26.4.0), scrapy-playwright, crawl4ai 0.9.4, playwright, parsel,
  BeautifulSoup, httpx, Protego; dodatkowo uiautomator2 i ansible-core.
- Sieć bezpośrednia (bez pośrednika). Przeglądarka działa bez ekranu; `env -u DISPLAY` jako nawyk.
- **Sprzątanie przeglądarek: tylko własne procesy, po PID.** Na serwerze działają m.in. serwery
  `playwright mcp` innych sesji — `pkill -f playwright` czy `pkill -f chrome` zabiłby cudze
  procesy. Sprawdzenie: `ps -o pid,etimes,args --ppid <PID twojego skryptu>`; po zakończeniu
  `crwl` i pająka z playwright w teście 02.10.2026 nie zostały procesy przeglądarki.

## 3. Co odróżnia rzetelny crawl

1. **Pełne rozliczenie**: każdy znaleziony adres kończy jako zapisany rekord, odrzucony przez
   walidację, zablokowany przez `robots.txt` albo błąd HTTP — liczby z `stats` sumują się do
   liczby odnośników (§4.1).
2. **Walidacja w potoku** (wymagane pola, typy, duplikaty) zamiast poprawiania danych potem.
3. **Uprzejmość**: `ROBOTSTXT_OBEY`, AutoThrottle, limit równoległości na domenę, cache HTTP
   przy rozwoju pająka (nie pobieraj 100 razy tego samego).
4. **Selektory odporne**: klasy i atrybuty semantyczne (`span.cena`, `[itemprop=price]`),
   dane strukturalne JSON-LD, gdy są; nie ścieżki po pozycji (`div[3]/span[2]`).
5. **Wynik w formacie strumieniowym** (JSON Lines) z kodowaniem UTF-8 — da się dopisywać,
   czytać `duckdb`/`jq`, a przerwany crawl nie psuje pliku.

## 4. Przepisy (sprawdzone 02.10.2026 na lokalnym sklepie testowym)

Sklep na `127.0.0.1:17010`: 3 strony listy (paginacja „Następna”), 25 produktów; produkt 13 bez
ceny, strony produktu 7 brak (404), `robots.txt` blokuje `/sklep/p2.html`.

### 4.1 Pająk z paginacją, walidacją i statystykami

```python
# sklep_pajak.py — uruchom: scrapy runspider sklep_pajak.py
import re, scrapy
from scrapy.exceptions import DropItem

class Walidacja:
    def __init__(self): self.widziane = set()
    def process_item(self, item, spider):
        if not item.get('cena'):
            spider.crawler.stats.inc_value('walidacja/brak_ceny')
            raise DropItem(f"brak ceny: {item['url']}")
        if item['sku'] in self.widziane:
            raise DropItem(f"duplikat {item['sku']}")
        self.widziane.add(item['sku'])
        return item

class SklepSpider(scrapy.Spider):
    name = 'sklep'
    start_urls = ['http://127.0.0.1:17010/sklep/strona1.html']
    custom_settings = {
        'ROBOTSTXT_OBEY': True, 'USER_AGENT': 'DanacoBot/1.0 (+kontakt@przyklad.pl)',
        'AUTOTHROTTLE_ENABLED': True, 'AUTOTHROTTLE_START_DELAY': 0.2, 'AUTOTHROTTLE_TARGET_CONCURRENCY': 2,
        'CONCURRENT_REQUESTS_PER_DOMAIN': 4, 'RETRY_TIMES': 2, 'DEPTH_LIMIT': 5,
        'ITEM_PIPELINES': {__name__ + '.Walidacja': 100},
        'FEEDS': {'produkty.jsonl': {'format': 'jsonlines', 'encoding': 'utf8', 'overwrite': True}},
        'LOG_LEVEL': 'INFO',
    }
    def parse(self, response):
        for a in response.css('li.produkt a'):
            yield response.follow(a, self.produkt, errback=self.blad)
        yield from response.follow_all(css='a.dalej', callback=self.parse)
    def produkt(self, response):
        cena_txt = response.css('span.cena::text').get()          # "76,49 zł"
        cena = float(re.sub(r'[^\d,]', '', cena_txt).replace(',', '.')) if cena_txt else None
        yield {'url': response.url, 'nazwa': response.css('h1::text').get('').strip(),
               'cena': cena, 'sku': response.css('p.sku::text').get()}
    def blad(self, failure):
        self.crawler.stats.inc_value('bledy/' + type(failure.value).__name__)
```

Wynik (1,0 s): `produkty.jsonl` — 22 rekordy, np.
`{"url": ".../p10.html", "nazwa": "Kubek Łódź nr 10", "cena": 76.49, "sku": "SKU-010"}`.
Statystyki z końca logu (`Dumping Scrapy stats`):

| Klucz | Wartość | Znaczenie |
|---|---|---|
| `item_scraped_count` | 22 | zapisane |
| `item_dropped_count`, `walidacja/brak_ceny` | 1 | produkt 13 bez ceny |
| `robotstxt/forbidden`, `bledy/IgnoreRequest` | 1 | p2 zablokowany przez robots.txt |
| `downloader/response_status_count/404`, `bledy/HttpError` | 1 | p7 nie istnieje |
| `request_depth_max` | 3 | trzy strony listy |

22 + 1 + 1 + 1 = 25 — każdy produkt rozliczony. Bez `errback` błędy 404 giną w logu; bez potoku
rekord bez ceny trafiłby do pliku jako `null`. `FEEDS` z `encoding: utf8` zapisuje polskie
znaki wprost (domyślny JSON zapisuje `Ł`).

### 4.2 Strony z JavaScriptem: scrapy-playwright

```python
custom_settings = {
    'DOWNLOAD_HANDLERS': {'http': 'scrapy_playwright.handler.ScrapyPlaywrightDownloadHandler',
                          'https': 'scrapy_playwright.handler.ScrapyPlaywrightDownloadHandler'},
    'TWISTED_REACTOR': 'twisted.internet.asyncioreactor.AsyncioSelectorReactor',
    'PLAYWRIGHT_LAUNCH_OPTIONS': {'headless': True},
}
def start_requests(self):
    yield scrapy.Request(url, meta={'playwright': True})
```

Sprawdzone 28.09: strona przez przeglądarkę w 1,0 s, ten sam eksport co §4.1. Używaj tylko dla
stron, które tego wymagają (sprawdź `scrapy shell URL -c "len(response.css('li.produkt'))"` —
0 przy pełnej stronie w przeglądarce = treść z JS); renderowanie jest 10–100× droższe niż HTTP.
Często lepiej znaleźć endpoint JSON, z którego strona pobiera dane (zakładka sieci w
przeglądarce), i pobierać go bezpośrednio.

### 4.3 Strona jako Markdown (crawl4ai)

```bash
env -u DISPLAY crwl crawl http://127.0.0.1:17010/sklep/p10.html -o markdown     # 2,8 s
# # Kubek Łódź nr 10
# 76,49 zł
# SKU-010
crwl crawl URL -o all                         # pełny JSON (url, html, markdown, linki…)
crwl crawl URL --deep-crawl bfs --max-pages 10 -o markdown   # kilka podstron (max-pages to górny limit)
crwl crawl URL -c "word_count_threshold=5" -o markdown       # bez krótkich bloków (menu, stopki)
```

**`-o json` nadal nie działa w 0.9.4** (sprawdzone 02.10.2026: `Error: the JSON object must be
str, bytes or bytearray, not NoneType`, na wyjściu `None`) — używaj `-o all`. Markdown z crawl4ai
nadaje się do streszczeń i bazy wiedzy; do danych strukturalnych (cena, SKU) używaj selektorów
Scrapy — Markdown gubi strukturę.

### 4.4 Eksploracja selektorów

```bash
scrapy shell http://127.0.0.1:17010/sklep/p10.html -c "(response.status, response.css('span.cena::text').get())"
```

`-c` przyjmuje **jedno wyrażenie** (wewnętrznie `eval`); `print(…); print(…)` daje
`SyntaxError` — zwracaj krotkę. Dane JSON-LD: `response.css('script[type="application/ld+json"]::text').getall()`
→ `json.loads` — często pełna cena, waluta i dostępność bez parsowania HTML.

### 4.5 Ustawienia na produkcyjny crawl

| Ustawienie | Po co |
|---|---|
| `HTTPCACHE_ENABLED = True`, `HTTPCACHE_DIR` w katalogu roboczym | rozwój pająka bez ponownego pobierania |
| `AUTOTHROTTLE_ENABLED`, `CONCURRENT_REQUESTS_PER_DOMAIN` | tempo dopasowane do serwera docelowego |
| `CLOSESPIDER_PAGECOUNT` / `CLOSESPIDER_TIMEOUT` | twardy limit na próbę |
| `JOBDIR=stan/` | wznawianie przerwanego crawlu |
| `DEPTH_LIMIT`, `allowed_domains` | brak ucieczki poza serwis |
| `FEEDS` JSON Lines, `encoding: utf8` | strumieniowy, poprawny UTF-8 wynik |

## 5. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| mniej rekordów niż stron, brak śladu dlaczego | brak `errback`, brak statystyk walidacji | §4.1 |
| `null` w polach | selektor nie trafił (inna struktura strony) | walidacja w potoku + licznik |
| ceny `76,49` jako tekst / zła liczba | przecinek dziesiętny, spacje, „zł” | `re.sub` + zamiana przecinka (§4.1) |
| `Forbidden by robots.txt` | ścieżka zablokowana | uszanuj; uzgodnij z właścicielem serwisu |
| pusta lista elementów, a w przeglądarce są | treść z JavaScriptu | scrapy-playwright lub endpoint JSON |
| `crwl -o json` → `None` | błąd w crawl4ai 0.9.4 | `-o all` |
| `SyntaxError` w `scrapy shell -c` | kilka instrukcji zamiast wyrażenia | krotka wyrażeń |
| `Ł` zamiast „Ł” w pliku | domyślne kodowanie eksportu | `encoding: utf8` w `FEEDS` |
| 429/503 od serwera | za szybko | AutoThrottle, mniejsza równoległość, `DOWNLOAD_DELAY` |

## 6. Weryfikacja przed oddaniem

- [ ] Rozliczenie z §4.1: zapisane + odrzucone + robots + błędy = znalezione adresy.
- [ ] Losowa próbka 5 rekordów porównana ręcznie ze stroną (cena, nazwa).
- [ ] Brak duplikatów klucza (`duckdb -c "SELECT sku, count(*) FROM 'produkty.jsonl' GROUP BY 1 HAVING count(*)>1"`).
- [ ] Brak własnych procesów przeglądarki po pracy; serwer testowy zatrzymany.

## 7. Łączenie z innymi programami

- `duckdb`, `jq`, `python-dane` — analiza i czyszczenie `produkty.jsonl`.
- `meilisearch` — wyszukiwarka nad pobranym katalogiem; `qdrant` — Markdown z `crwl` jako baza wiedzy.
- `analiza-tresci-i-stron-www` — linkinator (zepsute linki), achecker (dostępność), yake (słowa kluczowe).
- `wdio` — gdy dane są za logowaniem i wymagają scenariusza kliknięć.
