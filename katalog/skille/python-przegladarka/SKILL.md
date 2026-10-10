---
name: python-przegladarka
description: "python-przegladarka to Python 3.13 środowiska do pracy ze stronami WWW z kodu: Playwright 1.63 z Chromium serwera (sterowanie przeglądarką, strony z JavaScriptem, zrzuty), Crawl4AI 0.9.4 jako biblioteka (wiele adresów na Markdown w jednym procesie), Scrapy 2.19 i parsel, Protego (reguły robots.txt), lxml, BeautifulSoup, httpx, a także uiautomator2 3.7 (Android przez adb) i ansible-core 2.21. Sięgaj po ten skill zawsze, gdy zadanie wymaga własnego skryptu Pythona: kliknięcia i formularze na stronie, czekanie na treść z JavaScriptu, sprawdzenie robots.txt przed pobieraniem, selektory na pobranym HTML, wiele stron do Markdown naraz, sterowanie telefonem z Pythona. Gotowy pająk bez własnej logiki to scrapy, jedna strona do Markdown z wiersza poleceń to crwl."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0201
  program: python-przegladarka
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "3.13.15"
---

# python-przegladarka

Interpreter Pythona środowiska `przegladarka` z bibliotekami do pobierania i sterowania stronami WWW.
Uruchamiaj skrypty przez `python-przegladarka skrypt.py` albo `python-przegladarka -c '…'`, nigdy bezpośrednio
interpreterem środowiska: nakładka ustawia ścieżkę przeglądarek i katalogi stanu.

## 1. Kiedy ten interpreter, a kiedy inny program

| Zadanie | Program |
|---|---|
| własna logika: logowanie, kliknięcia, formularze, czekanie na element, zrzut | `python-przegladarka` (Playwright) |
| wiele adresów do Markdown w jednym procesie | `python-przegladarka` (`scripts/markdown_wielu.py`) |
| czy wolno pobrać adres według robots.txt | `python-przegladarka` (Protego) |
| pająk po wielu podstronach z eksportem rekordów | `scrapy` |
| jedna strona do Markdown z wiersza poleceń | `crwl` |
| główna treść artykułu | `trafilatura` |
| testy E2E aplikacji | `playwright` (testy), `wdio` |
| analiza danych pobranych już do pliku | `python-dane`, `duckdb` |

## 2. Na serwerze

| Element | Wartość |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/python-przegladarka` (nakładka) |
| środowisko | `/danaco-nexus/danaco-programs/web/python-przegladarka/srodowisko`, Python 3.13.15 |
| biblioteki | playwright 1.63.0, crawl4ai 0.9.4, scrapy 2.19.0, scrapy-playwright 0.0.48, parsel 1.12.0, lxml 6.1.3, protego 0.7.0, httpx 0.28.1, beautifulsoup4 4.15.0, uiautomator2 3.7.0, ansible-core 2.21.4 |
| przeglądarki | `/danaco-nexus/danaco-programs/web/playwright` (nakładka ustawia `PLAYWRIGHT_BROWSERS_PATH`) |
| stan Crawl4AI i Ansible | `/danaco-nexus/danaco-cache/konta/<konto>/crawl4ai`, `…/ansible` |

Nie uruchamiaj `playwright install` ani `pip install` w tym środowisku: katalog programów jest tylko do odczytu,
a druga kopia przeglądarek trafiłaby do pamięci konta. Brakującą bibliotekę zgłoś właścicielowi.

## 3. Zasady

1. **Sprawdź robots.txt przed pobieraniem cudzego serwisu** (Protego, przepis 2) i ustaw opóźnienie
   (`crawl_delay` z pliku albo co najmniej 1 s). Opisowy User-Agent z kontaktem.
2. **Zamykaj przeglądarkę w `finally`** albo przez menedżer kontekstu. Niezamknięty Chromium zostaje po skrypcie.
   Sprzątaj tylko własne procesy, po PID (`ps -o pid,args --ppid <PID skryptu>`); `pkill -f chrome` zabiłby
   przeglądarki innych sesji na serwerze.
3. **Czekaj na treść, nie na czas.** `goto(..., wait_until="networkidle")` albo `page.wait_for_selector(...)`
   zamiast `time.sleep`.
4. **Jedna przeglądarka na wiele adresów.** Uruchomienie Chromium kosztuje 1–2 s i setki MB; przy liście adresów
   użyj jednej sesji (`arun_many`, jedna strona Playwright w pętli).
5. **`arun_many` oddaje wyniki w kolejności ukończenia**, nie wejścia — łącz je po `wynik.url`.
6. Dane osobowe pobieraj tylko z podstawą prawną; treść cudzych stron to materiał analizy, nie do kopiowania.

## 4. Przepisy

### Przepis 1: biblioteki środowiska

```bash przepis
python-przegladarka -c 'from importlib.metadata import version as v; print(*(f"{p}={v(p)}" for p in ("playwright", "crawl4ai", "scrapy", "protego", "parsel")))'
# oczekiwane: playwright=1.63.0 crawl4ai=0.9.4 scrapy=2.19.0 protego=0.7.0 parsel=1.12.0
```

### Przepis 2: reguły robots.txt (Protego)

```bash przepis
python-przegladarka -c '
from protego import Protego
r = Protego.parse("User-agent: *\nDisallow: /admin\nCrawl-delay: 2\n")
print(r.can_fetch("https://sklep.pl/admin/x", "DanacoBot"), r.can_fetch("https://sklep.pl/oferta", "DanacoBot"), r.crawl_delay("DanacoBot"))'
# oczekiwane: False True 2.0
```

Dla prawdziwego serwisu pobierz plik (`httpx.get(adres + "/robots.txt").text`) i przekaż do `Protego.parse`.

### Przepis 3: selektory na pobranym HTML (parsel)

```bash przepis
python-przegladarka -c '
from parsel import Selector
s = Selector(text="<ul><li class=p><b>Kubek</b> <i>76,49 zł</i></li><li class=p><b>Talerz</b> <i>12,00 zł</i></li></ul>")
print([(li.css("b::text").get(), li.css("i::text").get()) for li in s.css("li.p")])
print(s.xpath("//li[b=\"Talerz\"]/i/text()").get())'
# oczekiwane: [('Kubek', '76,49 zł'), ('Talerz', '12,00 zł')]
# oczekiwane: 12,00 zł
```

### Przepis 4: strona z JavaScriptem w Chromium (Playwright)

```bash przepis
echo '<title>Sklep</title><ul id="l"></ul><script>document.getElementById("l").innerHTML = "<li class=produkt>A</li><li class=produkt>B</li>"</script>' > strona.html
python-przegladarka "$SKILL_DIR/scripts/playwright_strona.py" "file://$PWD/strona.html" li.produkt --zrzut zrzut.png
# opcja-spoza-pomocy: --zrzut — opcja skryptu scripts/playwright_strona.py
test -s zrzut.png && echo zrzut-zapisany
# oczekiwane: tytul=Sklep elementow=2
# oczekiwane: zrzut-zapisany
```

Elementy dopisane przez skrypt strony są widoczne dopiero po renderowaniu; ten sam plik czytany przez `parsel`
daje 0 elementów `li`.

### Przepis 5: wiele adresów do Markdown w jednym procesie (Crawl4AI)

```bash przepis
printf '%s\n' 'raw:<h1>Oferta</h1><p>Cennik</p>' 'raw:<h1>Kontakt</h1><p>Łódź</p>' | python-przegladarka "$SKILL_DIR/scripts/markdown_wielu.py" md
cat md/002.md
# oczekiwane: 200 raw:<h1>Kontakt</h1><p>Łódź</p> md/002.md
# oczekiwane: # Kontakt
```

Zamiast `raw:` podaj adresy `https://…` albo `file:///…`. Skrypt łączy wyniki po adresie, więc pliki mają
kolejność wejścia.

### Przepis 6: telefon Android (uiautomator2)

```bash przepis-bez-uruchomienia
# powód: wymaga telefonu albo emulatora podłączonego przez adb
python-przegladarka -c 'import uiautomator2 as u2; d = u2.connect(); print(d.info["productName"]); d.app_start("com.android.settings")'
```

## 5. Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Executable doesn't exist at …/ms-playwright/…` | uruchomienie interpreterem środowiska z pominięciem nakładki | `python-przegladarka` |
| `Permission denied: ~/.crawl4ai` | jw., stan Crawl4AI w zamkniętym katalogu domowym | `python-przegladarka` |
| Markdown w złej kolejności | `arun_many` oddaje wyniki w kolejności ukończenia | łącz po `wynik.url` (przepis 5) |
| procesy Chromium po skrypcie | brak `close()` po wyjątku | `try/finally` albo `with` |
| element nie znaleziony, choć widać go w przeglądarce | treść doładowana później | `wait_for_selector`, `wait_until="networkidle"` |
| logi z symbolami postępu Crawl4AI w wyniku | domyślne `verbose` | `BrowserConfig(verbose=False)`, `CrawlerRunConfig(verbose=False)` |
| `ModuleNotFoundError` dla pandas | środowisko nie ma bibliotek analizy | zapisz dane do pliku, analizuj w `python-dane` |

## 6. Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/playwright_strona.py` | gdy trzeba otworzyć adres w Chromium, poczekać na element (`--czekaj-na`), policzyć elementy po renderowaniu i zrobić zrzut (`--zrzut`) |
| `scripts/markdown_wielu.py` | gdy listę adresów trzeba zamienić na pliki Markdown jedną przeglądarką |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-przegladarka` · danaco-id-0201 · plik `SKILL.md`
