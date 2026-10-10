---
name: scrapy
description: "Scrapy 2.19 (polecenie scrapy, środowisko python-przegladarka): pająk, który przechodzi po wielu podstronach serwisu, wyciąga pola selektorami CSS lub XPath i zapisuje rekordy do JSON Lines, CSV albo JSON; obsługuje robots.txt, AutoThrottle, ponawianie, cache HTTP, wznawianie przerwanego crawlu, a ze scrapy-playwright także strony renderowane JavaScriptem. Sięgaj po ten skill zawsze, gdy zlecenie brzmi: pobierz dane z wielu podstron, katalog produktów albo cen ze sklepu, lista ogłoszeń lub artykułów z serwisu, pająk, crawler, scraping z paginacją, sprawdź selektor na stronie. Jedna strona jako Markdown dla modelu to crwl, główna treść artykułu to trafilatura, własny kod z Playwright i Protego to python-przegladarka."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0211
  program: scrapy
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "2.19.0"
---

# scrapy

Pająk Scrapy: wiele podstron jednego serwisu zamienionych na rekordy z polami. Ten plik opisuje użycie bez
projektu (`scrapy runspider`), które wystarcza w większości zleceń.

## 1. Kiedy scrapy, a kiedy inny program

| Zadanie | Program |
|---|---|
| dziesiątki lub tysiące podstron, te same pola z każdej (cena, nazwa, SKU) | `scrapy` |
| strona pusta bez JavaScriptu | `scrapy` ze scrapy-playwright (przepis 6) albo znaleziony endpoint JSON |
| jedna strona jako Markdown do streszczenia lub bazy wiedzy | `crwl` |
| główna treść artykułu bez menu i stopki | `trafilatura` |
| własny skrypt z Playwright, Protego, crawl4ai jako biblioteką | `python-przegladarka` |
| audyt SEO serwisu (title, canonical, statusy) | `advertools` |
| jeden plik JSON z API | `curl` i `jq` |

## 2. Na serwerze

| Element | Wartość |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/scrapy` (nakładka) |
| środowisko | `/danaco-nexus/danaco-programs/web/python-przegladarka/srodowisko`, Python 3.13.15 |
| wersje | Scrapy 2.19.0, lxml 6.1.3, parsel 1.12.0, Twisted 26.4.0, scrapy-playwright 0.0.48, Playwright 1.63 |
| przeglądarka | Chromium z `/danaco-nexus/danaco-programs/web/playwright` (nakładka ustawia `PLAYWRIGHT_BROWSERS_PATH`) |

Nie uruchamiaj `playwright install`: pobrałby drugą kopię przeglądarek do pamięci konta. Pająk zapisuje tylko to,
co wskażesz (`-O`, `HTTPCACHE_DIR`, `JOBDIR`), więc uruchamiaj go w katalogu projektu albo w `$TMPDIR`.

## 3. Polecenia

| Polecenie | Do czego |
|---|---|
| `scrapy runspider pajak.py -O wynik.jsonl` | uruchom pająka z pliku, wynik nadpisz |
| `scrapy runspider pajak.py -a nazwa=wartość` | argument pająka (trafia do `__init__`) |
| `scrapy runspider ... -s USTAWIENIE=wartość` | nadpisz ustawienie (`DOWNLOAD_DELAY`, `CLOSESPIDER_PAGECOUNT`) |
| `scrapy shell URL -c "WYRAŻENIE"` | sprawdź selektor i zakończ; `./plik.html` czyta plik lokalny |
| `scrapy fetch --nolog URL` | treść strony tak, jak widzi ją pająk; `--headers` same nagłówki |
| `scrapy startproject`, `genspider` | projekt z wieloma pająkami (zlecenia powtarzalne) |
| `-L WARNING`, `--nolog`, `--logfile PLIK` | ilość i miejsce logu |

Format eksportu wynika z rozszerzenia: `.jsonl` (JSON Lines), `.csv`, `.json`, `.xml`. Wybieraj `.jsonl`: każdy
rekord to osobny wiersz, przerwany crawl nie psuje pliku, a `jq` i `duckdb` czytają go wprost.

## 4. Zasady rzetelnego crawlu

1. **Rozlicz każdą stronę.** Zapisane + odrzucone przez walidację + zablokowane przez robots.txt + błędy HTTP
   muszą dać liczbę znalezionych odnośników. Bez `errback` błędy 404 giną w logu, a bez potoku walidacji rekord
   bez ceny trafia do pliku jako `null`. Wzór: `scripts/sklep_pajak.py`, przepis 3.
2. **Waliduj w potoku**, nie po fakcie: wymagane pola, typy, duplikaty klucza (`DropItem`).
3. **Bądź uprzejmy.** `ROBOTSTXT_OBEY = True` (domyślnie w szablonie projektu, w `runspider` ustaw sam),
   `AUTOTHROTTLE_ENABLED`, `CONCURRENT_REQUESTS_PER_DOMAIN` 2–4, opisowy `USER_AGENT` z kontaktem.
4. **Ogranicz zasięg**: `allowed_domains`, `DEPTH_LIMIT`, `CLOSESPIDER_PAGECOUNT` albo `CLOSESPIDER_TIMEOUT`.
5. **Selektory semantyczne** (`span.cena`, `[itemprop=price]`, JSON-LD), nie pozycyjne (`div[3]/span[2]`).
6. **Przy rozwijaniu pająka** włącz `HTTPCACHE_ENABLED=True`, żeby nie pobierać serwisu przy każdej poprawce;
   długi crawl uruchamiaj z `-s JOBDIR=stan/`, wtedy przerwany da się wznowić tym samym poleceniem.

Polskie ceny `76,49 zł` zamieniaj na liczbę przez usunięcie wszystkiego poza cyframi i przecinkiem i zamianę
przecinka na kropkę (`re.sub(r"[^\d,]", "", t).replace(",", ".")`). Dane osobowe pobieraj tylko z podstawą
prawną; dane z serwisu klienta albo publiczne, z poszanowaniem regulaminu.

## 5. Przepisy

Przepisy budują sklep testowy (`scripts/sklep-testowy.py`: 3 strony listy, 25 produktów, produkt 13 bez ceny,
produktu 7 brak, robots.txt blokuje p2) i serwują go lokalnie (`scripts/serwuj.sh`: wolny port na 127.0.0.1,
wypisuje `PORT PID`). Serwer zatrzymuje `kill` po PID — nigdy `pkill` po wzorcu, bo na serwerze działają procesy
innych sesji.

### Przepis 1: wersja

```bash przepis
scrapy version
# oczekiwane: Scrapy 2.19.0
```

### Przepis 2: sprawdzenie selektora na pliku lokalnym

```bash przepis
python3 "$SKILL_DIR/scripts/sklep-testowy.py" strona
scrapy shell ./strona/sklep/p10.html --nolog -c "(response.css('h1::text').get(), response.css('span.cena::text').get())"
# oczekiwane: ('Kubek Łódź nr 10', '76,49 zł')
```

`-c` przyjmuje jedno wyrażenie (wewnętrznie `eval`); kilka wartości zwracaj krotką.

### Przepis 3: pająk z paginacją, walidacją i rozliczeniem

```bash przepis
python3 "$SKILL_DIR/scripts/sklep-testowy.py" strona
read -r PORT PID < <(sh "$SKILL_DIR/scripts/serwuj.sh" strona)
scrapy runspider "$SKILL_DIR/scripts/sklep_pajak.py" -a start="http://127.0.0.1:$PORT/sklep/strona1.html" -O produkty.jsonl -L ERROR
kill "$PID"
wc -l < produkty.jsonl
# oczekiwane: zapisane=22 odrzucone=1 robots=1 bledy=1
# oczekiwane: 22
```

22 + 1 + 1 + 1 = 25 produktów: każdy rozliczony. Rekord: `{"url": ".../p10.html", "nazwa": "Kubek Łódź nr 10",
"cena": 76.49, "sku": "SKU-010"}`; `FEED_EXPORT_ENCODING = "utf-8"` zapisuje polskie litery wprost zamiast `Ł`.

### Przepis 4: eksport CSV

```bash przepis
python3 "$SKILL_DIR/scripts/sklep-testowy.py" strona
read -r PORT PID < <(sh "$SKILL_DIR/scripts/serwuj.sh" strona)
scrapy runspider "$SKILL_DIR/scripts/sklep_pajak.py" -a start="http://127.0.0.1:$PORT/sklep/strona1.html" -O produkty.csv -L ERROR
kill "$PID"
head -1 produkty.csv
# oczekiwane: url,nazwa,cena,sku
```

### Przepis 5: `-o` dopisuje i psuje plik JSON

```bash przepis
python3 "$SKILL_DIR/scripts/sklep-testowy.py" strona
read -r PORT PID < <(sh "$SKILL_DIR/scripts/serwuj.sh" strona)
for i in 1 2; do scrapy runspider "$SKILL_DIR/scripts/sklep_pajak.py" -a start="http://127.0.0.1:$PORT/sklep/strona1.html" -o p.json -L ERROR; done
kill "$PID"
python3 -c "import json; json.load(open('p.json'))" 2>/dev/null || echo json-uszkodzony
# oczekiwane: json-uszkodzony
```

Dwa przebiegi z `-o` sklejają dwie tablice JSON w jednym pliku. Nadpisuj przez `-O`; dopisywać można bezpiecznie
tylko do `.jsonl`.

### Przepis 6: strona renderowana JavaScriptem (scrapy-playwright)

```bash przepis
mkdir js
echo '<ul id="l"></ul><script>for (const n of ["A","B","C"]) { const e = document.createElement("li"); e.className = "produkt"; e.textContent = n; document.getElementById("l").appendChild(e); }</script>' > js/index.html
read -r PORT PID < <(sh "$SKILL_DIR/scripts/serwuj.sh" js)
scrapy runspider "$SKILL_DIR/scripts/pajak_js.py" -a adres="http://127.0.0.1:$PORT/" -a js=0 -L ERROR
scrapy runspider "$SKILL_DIR/scripts/pajak_js.py" -a adres="http://127.0.0.1:$PORT/" -L ERROR
kill "$PID"
# oczekiwane: elementow: 0
# oczekiwane: elementow: 3
```

Zwykłe pobieranie widzi 0 elementów, przeglądarka 3 (ok. 2 s). Renderowanie jest wielokrotnie droższe od
zwykłego pobierania: włączaj je przez `meta={"playwright": True}` tylko dla stron, które go wymagają. W Scrapy 2.19
nie trzeba ustawiać `TWISTED_REACTOR` — reaktor asyncio jest domyślny.

## 6. Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `TypeError: 'str' object is not callable` przy starcie | atrybut pająka `self.start` przesłonił metodę `start()` | inna nazwa argumentu (`adres`, `url`) |
| `ScrapyDeprecationWarning ... process_item() requires a spider argument` | stara sygnatura potoku | `def process_item(self, item)` |
| `SyntaxError` w `scrapy shell -c` | kilka instrukcji zamiast wyrażenia | krotka wyrażeń |
| mniej rekordów niż stron, brak śladu | brak `errback` i licznika walidacji | przepis 3 |
| `Forbidden by robots.txt` w logu | ścieżka zablokowana | uszanuj; uzgodnij z właścicielem serwisu |
| pusta lista elementów, w przeglądarce są | treść z JavaScriptu | przepis 6 albo endpoint JSON |
| `Ł` zamiast `Ł` w pliku | domyślne kodowanie eksportu | `FEED_EXPORT_ENCODING = "utf-8"` |
| 429 lub 503 od serwera | za szybko | AutoThrottle, `DOWNLOAD_DELAY`, mniejsza równoległość |
| crawl trwa godzinami | brak limitu | `CLOSESPIDER_PAGECOUNT`, `DEPTH_LIMIT`, `allowed_domains` |

## 7. Weryfikacja przed oddaniem

- Rozliczenie z przepisu 3 zgadza się z liczbą odnośników.
- Pięć losowych rekordów porównanych ręcznie ze stroną (cena, nazwa).
- Brak duplikatów klucza: `duckdb -c "SELECT sku, count(*) FROM 'produkty.jsonl' GROUP BY 1 HAVING count(*) > 1"`.
- Serwer testowy i własne procesy przeglądarki zatrzymane (`ps -o pid,args --ppid <PID>`).

Dalsza obróbka wyniku: `duckdb`, `jq`, `python-dane`; wyszukiwarka nad katalogiem: `meilisearch`.

## 8. Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/sklep_pajak.py` | wzór pająka z paginacją, walidacją w potoku, `errback` i wierszem rozliczenia; kopiuj i zmieniaj selektory |
| `scripts/pajak_js.py` | wzór żądania przez scrapy-playwright dla strony z JavaScriptem |
| `scripts/sklep-testowy.py` | gdy potrzebny jest lokalny serwis do prób pająka bez Internetu |
| `scripts/serwuj.sh` | gdy trzeba na chwilę wystawić katalog przez HTTP na wolnym porcie |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `scrapy` · danaco-id-0211 · plik `SKILL.md`
