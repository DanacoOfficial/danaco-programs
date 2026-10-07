---
name: searxng
description: "Wyszukiwanie w internecie na potrzeby researchu, bez kluczy API, poleceniem `danaco-szukaj` (metawyszukiwarka SearXNG, instancja lokalna na żądanie na 127.0.0.1:8899). Zwraca tytuły, adresy i opisy z wielu wyszukiwarek naraz, też jako JSON. Sięgaj przy „poszukaj w sieci”, „znajdź źródła”, „sprawdź w internecie”, „research na temat”, „czego nie wiem – wyszukaj”, gdy agent zna tylko pobieranie znanych adresów (crawl4ai, trafilatura), a nie ma czym wyszukiwać. Usługą zarządza `danaco-searxng` (start/stop/status). Licencja AGPL-3.0 – użycie wewnętrzne."
license: AGPL-3.0 (SearXNG) — użycie wewnętrzne; wyniki pochodzą z zewnętrznych wyszukiwarek
---

# searxng — wyszukiwanie w sieci (danaco-szukaj)

## 1. Do czego i kiedy
`danaco-szukaj` to wejście do metawyszukiwarki SearXNG uruchamianej lokalnie na żądanie. Łączy
wyniki wielu wyszukiwarek (Google, DuckDuckGo, Wikipedia i inne) bez kluczy API i bez własnego
konta. Używaj do researchu, gdy trzeba dopiero znaleźć adresy — pozostałe narzędzia Nexusa
(crawl4ai, trafilatura, Scrapy, Playwright) pobierają treść z adresów już znanych.

Instancja działa tylko na pętli lokalnej (127.0.0.1:8899) i wstaje automatycznie przy pierwszym
zapytaniu; zarządzasz nią poleceniem `danaco-searxng start|stop|status|restart`.

## 2. Wywołanie
```sh
danaco-szukaj "infrastruktura jako kod OpenTofu"        # 10 wynikow, czytelnie
danaco-szukaj "EuroLLM translation" 5 --lang en          # 5 wynikow, po angielsku
danaco-szukaj "preflight PDF/X" --json                   # pelny JSON (do dalszego przetwarzania)
danaco-searxng status                                    # czy instancja dziala
```
Potok typowy: `danaco-szukaj` znajduje adresy -> `crwl`/`trafilatura` pobiera i oczyszcza treść
wskazanej strony.

## 3. Pułapki
- Część wyszukiwarek bywa czasowo blokowana (np. Brave zwraca błąd) — wyniki i tak przychodzą
  z pozostałych; to normalne.
- Instancja jest wspólna na porcie 8899: jeśli uruchomił ją inny użytkownik, `danaco-szukaj`
  korzysta z działającej (localhost), a `danaco-searxng stop` zatrzyma tylko instancję z pid tego konta.
- Licencja AGPL-3.0 obowiązuje przy udostępnianiu usługi na zewnątrz; tu instancja jest tylko
  lokalna (do researchu), więc obowiązek publikacji kodu nie powstaje.
- To nie jest klient płatnego API (Brave/Serp); do zastosowań wymagających gwarancji SLA rozważ
  klucz Brave Search API.

## 4. Powiązane
`crwl` (crawl4ai), `trafilatura`, `scrapy`, Playwright (pobieranie i oczyszczanie treści).
Instalacja: `web/searxng` (źródło + środowisko + settings.yml), port 127.0.0.1:8899.
