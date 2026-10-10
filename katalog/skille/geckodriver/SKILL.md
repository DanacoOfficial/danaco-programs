---
name: geckodriver
description: "Serwer WebDriver (W3C) i WebDriver BiDi dla Firefoksa (geckodriver 0.37.1): przyjmuje polecenia HTTP od Selenium, WebdriverIO albo własnego skryptu i steruje Firefoksem bez okna — sesja, nawigacja, odczyt i wypełnianie elementów, wykonywanie JavaScriptu, zrzuty ekranu, druk do PDF; na serwerze z Firefoksem 155 z pakietu Playwright. Używaj zawsze, gdy zadanie wymaga testów E2E Selenium lub WebdriverIO w Firefoksie, sterowania Firefoksem ze skryptu bez okna, diagnozy „session not created” albo uruchomienia serwera WebDriver na porcie — także gdy użytkownik nie wymienia geckodrivera. Obsługuje wyłącznie Firefoksa."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie geckodriver; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1015
  program: geckodriver
  dziedzina: testy
  plik: SKILL.md
  wersja-programu: "0.37.1"
---

# geckodriver — WebDriver dla Firefoksa

geckodriver to pośrednik: nasłuchuje na porcie HTTP i tłumaczy polecenia protokołu WebDriver W3C
(nowa sesja, otwórz adres, znajdź element, kliknij, zrzut) na protokół Marionette Firefoksa.
Selenium i WebdriverIO uruchamiają go same; ręcznie startujesz go do diagnozy, do testów z innej
maszyny albo do sterowania z dowolnego języka przez zwykłe HTTP.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `geckodriver` → nakładka `bin/geckodriver` → `web/python-automatyzacja/program/geckodriver` |
| wersja | 0.37.1 |
| Firefox | **brak systemowego** — Firefox 155 z Playwrighta: `/danaco-nexus/danaco-programs/web/playwright/firefox-1543/firefox/firefox` (w `python-automatyzacja` zmienna `FIREFOX_BIN`) |
| okno | zawsze `-headless` w `moz:firefoxOptions.args`; uruchamiaj `env -u DISPLAY` |
| profil | tymczasowy profil Firefoksa w `$TMPDIR` (`rust_mozprofile*`), usuwany po zamknięciu sesji |
| czas | start sesji i otwarcie strony ok. 3 s |

## Opcje (z `geckodriver --help`)

| Opcja | Znaczenie |
|---|---|
| `-p, --port PORT` | port serwera (domyślnie 4444) |
| `--host HOST` | adres nasłuchu (domyślnie 127.0.0.1 — nie wystawiaj na zewnątrz) |
| `-b, --binary PLIK` | Firefox dla wszystkich sesji (zamiast `moz:firefoxOptions.binary`) |
| `--log LEVEL` | `fatal` … `trace` — diagnostyka |
| `--connect-existing`, `--marionette-port` | podłączenie do działającego Firefoksa |
| `--allow-hosts`, `--allow-origins` | kto może łączyć się z serwerem |
| `--websocket-port` | port WebDriver BiDi |

## Protokół w skrócie

| Krok | Zapytanie HTTP (nagłówek `Content-Type: application/json`) |
|---|---|
| gotowość | `GET /status` → `{"value":{"ready":true}}` |
| sesja | `POST /session` z `{"capabilities":{"alwaysMatch":{"browserName":"firefox","moz:firefoxOptions":{"binary":…,"args":["-headless"]}}}}` |
| adres | `POST /session/{id}/url` z `{"url": …}` |
| element | `POST /session/{id}/element` z `{"using":"css selector","value":"h1"}` |
| tekst, wpisanie | `GET …/element/{e}/text`, `POST …/element/{e}/value` z `{"text": …}` |
| JavaScript | `POST /session/{id}/execute/sync` z `{"script": …, "args": []}` |
| zrzut, PDF | `GET /session/{id}/screenshot`, `POST /session/{id}/print` (base64) |
| koniec | `DELETE /session/{id}` — inaczej Firefox zostaje w tle |

## Przepisy

`scripts/uruchom-geckodriver.sh KATALOG` zakłada stronę `strona.html`, startuje geckodriver na
wolnym porcie 127.0.0.1 i czeka na gotowość. `scripts/sesja-w3c.py PORT ADRES` przechodzi całą
sesję protokołem HTTP bez Selenium.

### Wersja i gotowość serwera

```bash przepis
geckodriver --version | head -1
P=$(sh "$SKILL_DIR/scripts/uruchom-geckodriver.sh" s); trap 'kill "$(cat s/geckodriver.pid)"' EXIT
python3 -c "import urllib.request,json; print(json.load(urllib.request.urlopen('http://127.0.0.1:$P/status'))['value'])"
# oczekiwane: geckodriver 0.37.1
# oczekiwane: 'ready': True
```

### Pełna sesja protokołem W3C

```bash przepis
P=$(sh "$SKILL_DIR/scripts/uruchom-geckodriver.sh" s); trap 'kill "$(cat s/geckodriver.pid)"' EXIT
nice -n 10 python3 "$SKILL_DIR/scripts/sesja-w3c.py" "$P" "file://$PWD/s/strona.html" zrzut.png
# oczekiwane: przegladarka: firefox 155.0
# oczekiwane: tytul: Zamówienie
# oczekiwane: h1: Formularz zamówienia
# oczekiwane: pole: Zażółć
# oczekiwane: zrzut: zrzut.png True
# oczekiwane: sesja usunieta
```

Polskie znaki w wpisywanym tekście działają bez dodatkowych ustawień.

### Sesja bez wskazanego Firefoksa i zły nagłówek

```bash przepis
P=$(sh "$SKILL_DIR/scripts/uruchom-geckodriver.sh" s); trap 'kill "$(cat s/geckodriver.pid)"' EXIT
curl -s -X POST -H 'Content-Type: application/json' -d '{"capabilities":{"alwaysMatch":{"moz:firefoxOptions":{"args":["-headless"]}}}}' "http://127.0.0.1:$P/session" > bez-binarki.json
curl -s -X POST -d '{}' "http://127.0.0.1:$P/session" > bez-naglowka.json
python3 -c 'import json; [print(json.load(open(p))["value"]["message"][:60]) for p in ("bez-binarki.json","bez-naglowka.json")]'
# oczekiwane: Expected browser binary location, but unable to find binary
# oczekiwane: Invalid Content-Type
```

Na serwerze nie ma Firefoksa w domyślnym miejscu: podaj `moz:firefoxOptions.binary` w sesji albo
`--binary` przy starcie geckodrivera.

### Selenium z tym sterownikiem

```bash przepis
sh "$SKILL_DIR/scripts/uruchom-geckodriver.sh" s > /dev/null && kill "$(cat s/geckodriver.pid)"
printf '%s\n' 'import os, sys' 'from selenium import webdriver' 'from selenium.webdriver.firefox.service import Service' \
  'o = webdriver.FirefoxOptions(); o.add_argument("-headless"); o.binary_location = os.environ["FIREFOX_BIN"]' \
  'd = webdriver.Firefox(options=o, service=Service(os.environ["GECKODRIVER"]))' \
  'try:' '    d.get(sys.argv[1]); print("tytul:", d.title)' 'finally:' '    d.quit()' > test.py
env -u DISPLAY nice -n 10 python-automatyzacja test.py "file://$PWD/s/strona.html"
# oczekiwane: tytul: Zamówienie
```

`python-automatyzacja` ustawia `FIREFOX_BIN` i `GECKODRIVER`, a `SE_OFFLINE=true` blokuje pobieranie
sterowników przez Selenium Manager — sterownik musi przyjść z tej ścieżki.

## Pułapki

| Objaw | Przyczyna | Co zrobić |
|---|---|---|
| `session not created … Expected browser binary location` | brak systemowego Firefoksa | `moz:firefoxOptions.binary` albo `--binary` z Firefoksem Playwrighta |
| `Invalid Content-Type` | zapytanie bez nagłówka JSON | `-H 'Content-Type: application/json'` |
| sesja wisi albo Firefox nie startuje | zmienna DISPLAY wskazuje zawieszony wspólny ekran | `-headless` i `env -u DISPLAY` |
| procesy Firefoksa po teście | brak `DELETE /session` albo `quit()` | `try/finally`, zatrzymanie geckodrivera po PID |
| port zajęty | stały port 4444 u kilku agentów | wolny port wybrany przed startem (skrypt paczki) |
| testy Chrome | geckodriver obsługuje wyłącznie Firefoksa | chromedriver przez `python-automatyzacja` (`CHROMEDRIVER`) albo `playwright` |

## Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [scripts/uruchom-geckodriver.sh](scripts/uruchom-geckodriver.sh) | gdy potrzebujesz działającego geckodrivera na wolnym porcie (testy, diagnoza) |
| [scripts/sesja-w3c.py](scripts/sesja-w3c.py) | gdy sterujesz Firefoksem bez Selenium albo diagnozujesz, który krok protokołu zawodzi |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `geckodriver` · danaco-id-1015 · plik `SKILL.md`
