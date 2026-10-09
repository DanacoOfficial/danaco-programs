---
name: automatyzacja-przegladarki-i-pulpitu
description: Paczka pięciu narzędzi automatyzacji przeglądarki i pulpitu zdalnego — vncdo (sterowanie serwerem VNC z wiersza poleceń), single-file (zapis strony WWW do jednego pliku HTML z Chrome), geckodriver (WebDriver dla Firefoksa, Selenium/WebdriverIO), python-automatyzacja (środowisko Selenium/browser-use/vncdotool/WinRM) i browser-use (agent/CLI sterujący przeglądarką przez CDP). Sięgaj po tę paczkę przy automatyzacji przeglądarki (testy, zrzuty stron, wypełnianie formularzy), sterowaniu zdalnym pulpitem VNC programowo, albo łączeniu się z Windows przez WinRM.
license: vncdo/python-vncdotool (MIT), single-file (MIT/GPL-3.0 zależnie od komponentu), geckodriver (MPL-2.0), Selenium (Apache-2.0), browser-use (MIT) — bez ograniczeń użycia komercyjnego.
---

# automatyzacja-przegladarki-i-pulpitu — vncdo, single-file, geckodriver, python-automatyzacja, browser-use

## 1. Do czego służy i kiedy sięgać

Pięć narzędzi automatyzacji na styku przeglądarki i pulpitu zdalnego: `vncdo` (jednorazowe polecenia
do serwera VNC — ruch myszy, klik, zrzut ekranu), `single-file` (zapis CAŁEJ strony WWW, ze stylami
i obrazami osadzonymi inline, do jednego pliku HTML), `geckodriver` (most WebDriver do Firefoksa),
`python-automatyzacja` (środowisko Pythona z Selenium/`browser-use`/`vncdotool`/`pywinrm`/`pypsrp`
razem) i `browser-use` (CLI/agent sterujący prawdziwą, już uruchomioną przeglądarką przez CDP —
zadania w pełni agentowe wymagają klucza API modelu językowego).

**Mocne strony potwierdzone w tej sesji:**
- Pełny, realny test Selenium+`geckodriver`: uruchomienie Firefoksa headless, nawigacja do strony,
  odczyt tytułu i treści elementu — bez ŻADNEGO ręcznego zarządzania połączeniem WebDriver
  (Selenium samo odnalazło i uruchomiło `geckodriver`).
- `vncdo` faktycznie steruje serwerem VNC z paczki `pulpit-zdalny-x11` (`x11vnc`) — zrzut ekranu i
  kliknięcie potwierdzone na tym samym, współdzielonym środowisku testowym.
- `single-file` zachowuje RZECZYWISTĄ treść stylów CSS strony (potwierdzone `grep` po konkretnej
  regule stylu w pliku wynikowym) — nie tylko surowy HTML bez wyglądu.

**Kiedy NIE używać i czym zastąpić:**
- Sterowanie całym pulpitem X11 (nie samą przeglądarką) → `pulpit-zdalny-x11` (`xdotool`/`x11vnc`) —
  ta paczka skupia się na PRZEGLĄDARCE i moście do niej, nie na oknach/pulpicie ogólnie.
- Chrome zamiast Firefoksa jako cel automatyzacji WebDriver → `chrome-for-testing`/`playwright`
  (skille/programy osobne) zamiast `geckodriver`, który obsługuje WYŁĄCZNIE Firefoksa.
- Zadanie WYMAGAJĄCE pełnej autonomii agenta przeglądarkowego (nie tylko pojedynczych poleceń) →
  `browser-use` z kluczem API modelu — bez niego to narzędzie działa tylko diagnostycznie
  (`--doctor`), nie wykonuje samodzielnych zadań.

## 2. Uruchamianie na serwerze Nexusa i warunki pracy agenta

```
vncdo --help          # brak dedykowanej flagi wersji, sprawdzone przez pip
geckodriver --version # 0.37.1
browser-use --version # 0.1.13
```

Polecenia w `PATH`. Agent Nexusa uruchamia je przez `run_program`. **Przeglądarkę bez okna (Chrome
używany przez `single-file`, Firefox przez `geckodriver`) uruchamiaj BEZ zmiennej `DISPLAY`**
(`env -u DISPLAY polecenie ...`) — zgodnie z przypomnieniem koordynatora: wspólny ekran `:99` bywał
zawieszony i blokował renderowanie; `env -u DISPLAY` wymusza właściwy, wewnętrzny tryb headless
przeglądarki zamiast próby połączenia z (potencjalnie zawieszonym) współdzielonym wyświetlaczem.
`vncdo` wymaga DZIAŁAJĄCEGO serwera VNC jako celu (np. `x11vnc` z paczki `pulpit-zdalny-x11` na
WŁASNYM Xvfb, nigdy `:99`). `browser-use` w pełnym trybie agentowym wymaga klucza API modelu
językowego — bez niego ograniczaj się do `--doctor`/`--version`/diagnostyki.

## 3. Przegląd poleceń istotnych w praktyce

| Polecenie | Działanie |
|---|---|
| `vncdo -s HOST::PORT capture PLIK.png` | zrzut ekranu z serwera VNC |
| `vncdo -s HOST::PORT move X Y click N` | ruch myszy i kliknięcie |
| `single-file URL PLIK.html` | zapis strony do jednego pliku HTML (Chrome headless pod spodem) |
| `geckodriver --port N` | uruchamia serwer WebDriver dla Firefoksa na porcie N |
| `python-automatyzacja -c "..."` | interpreter środowiska z Selenium/`vncdotool`/`pywinrm`/`pypsrp` |
| `browser-use --doctor` | diagnostyka instalacji/demona/połączenia z przeglądarką |
| `browser-use auth login` | logowanie do Browser Use Cloud (tryb chmurowy, opcjonalny) |

## 4. Przepisy krok po kroku (przetestowane na ns341156)

Próby w `~/tmp/skille-proby/automatyzacja-przegladarki-i-pulpitu/`. Serwer VNC z paczki
`pulpit-zdalny-x11` (`x11vnc` na porcie 15900, Xvfb `:77`) reużyty jako cel `vncdo`.

### 4.1 `vncdo capture` — zrzut ekranu z serwera VNC
```bash
vncdo -s 127.0.0.1::15900 capture zrzut.png
```
**Wynik próby:** kod **0**, plik `zrzut.png` **3991 B** — prawdziwy zrzut aktualnego stanu
wirtualnego ekranu X przez protokół VNC, bez potrzeby interaktywnego klienta graficznego.

### 4.2 `vncdo move`/`click` — sterowanie myszą programowo
```bash
vncdo -s 127.0.0.1::15900 move 200 200 click 1
```
**Wynik próby:** kod **0** — polecenia VNC (ruch + kliknięcie lewym przyciskiem, `1`) wysłane i
zaakceptowane przez serwer w JEDNYM wywołaniu (kilka akcji jako kolejne argumenty pozycyjne) —
składnia pozwala budować dłuższe sekwencje interakcji (np. `move X Y click 1 type "tekst" key Return`)
jednym poleceniem powłoki.

### 4.3 `geckodriver --version`
```bash
geckodriver --version
```
**Wynik próby:** `geckodriver 0.37.1 (300705c65d1b 2026-07-17 09:25 +0000)`.

### 4.4 `geckodriver` jako serwer — potwierdzenie żywego WebDriver
```bash
geckodriver --port 15902 &
curl http://127.0.0.1:15902/status
```
**Wynik próby:** `{"value":{"message":"","ready":true}}` — endpoint `/status` standardu WebDriver
W3C potwierdza gotowość serwera do przyjmowania sesji, log `Listening on 127.0.0.1:15902` —
dokładnie ta sama zasada co `--doctor`/`/health` w innych narzędziach tej dokumentacji: dedykowany
endpoint stanu zamiast zgadywania z samego faktu, że port nasłuchuje.

### 4.5 Pełna sesja Selenium + `geckodriver` — nawigacja i odczyt treści strony
```python
from selenium import webdriver
from selenium.webdriver.firefox.options import Options
opts = Options(); opts.add_argument("--headless")
driver = webdriver.Firefox(options=opts)
driver.get("http://127.0.0.1:PORT/strona.html")
print(driver.title, driver.find_element("tag name", "h1").text)
```
**Wynik próby (`env -u DISPLAY`, bez zmiennej `DISPLAY`):** `TYTUL: Test Nexus`, `H1: Nexus
single-file` — DOKŁADNIE treść przygotowanej strony testowej, poprawnie odczytana przez prawdziwą
sesję Firefoksa headless — Selenium SAMO odnalazło i połączyło się z `geckodriver` (bez ręcznego
wskazywania portu/ścieżki binarki w tym wywołaniu), potwierdzając płynną integrację obu narzędzi w
środowisku `python-automatyzacja`.

### 4.6 `single-file` — zapis realnej strony do jednego pliku HTML
```bash
env -u DISPLAY single-file http://127.0.0.1:PORT/strona.html wynik-single.html
grep -c "background:#eef" wynik-single.html
```
**Wynik próby:** kod **0**, plik **799 B**; `grep` potwierdza **1** wystąpienie reguły stylu
`background:#eef` zdefiniowanej w oryginalnej stronie — CSS ze znacznika `<style>` ZACHOWANY w
pliku wynikowym (nie tylko goły tekst/struktura HTML bez wyglądu) — Chrome headless pod spodem
renderuje i zapisuje stronę wraz z jej PRAWDZIWYM wyglądem, gotową do otwarcia/archiwizacji jako
JEDEN, samodzielny plik bez zewnętrznych zasobów.

### 4.7 `python-automatyzacja` — potwierdzenie pakietów (poprawione 01.10.2026)
```bash
python-automatyzacja -c "import winrm, selenium, vncdotool, pypsrp, browser_use; print('ok', selenium.__version__)"
# ok 4.49.0
```
**Korekta**: wcześniejsza próba `import pywinrm` dawała `ModuleNotFoundError` i była błędnie opisana jako
brak pakietu – pakiet PyPI `pywinrm` importuje się jako **`winrm`** i jest w środowisku (sprawdzone
01.10.2026, razem z `pypsrp`, `vncdotool`, `selenium` 4.49.0 i `browser_use`). Zasada ogólna zostaje:
sprawdzaj import pod **nazwą modułu**, nie nazwą pakietu PyPI (`python-automatyzacja -m pip show pywinrm`
pokaże pakiet, `import winrm` – moduł).

### 4.8 `browser-use --version`/`--help`
```bash
browser-use --version
browser-use --help
```
**Wynik próby:** `0.1.13`; pomoc ujawnia architekturę INNĄ niż typowe CLI jednorazowego wywołania —
`browser-use` to interfejs REPL/demona: `browser-use <<'PY' ... PY` przyjmuje KOD PYTHON przez
`stdin` z pre-zaimportowanymi pomocnikami (`ensure_real_tab()`, `page_info()`), demon startuje
automatycznie i łączy się z JUŻ DZIAŁAJĄCĄ przeglądarką — model interakcji bliższy interaktywnej
powłoce niż jednorazowemu poleceniu z argumentami.

### 4.9 `browser-use --doctor` — diagnostyka bez potrzeby klucza API
```bash
browser-use --doctor
```
**Wynik próby:** raport diagnostyczny BEZ błędu krytycznego mimo braku pełnej konfiguracji:
`platform`/`python`/`version` potwierdzone, a następnie uczciwe `[FAIL] chrome running` (Chrome
niedziałający), `[FAIL] daemon alive`, `[FAIL] active browser connections — 0`, `[FAIL] Browser Use
cloud auth — optional` — **potwierdza, że `--doctor` działa i daje UŻYTECZNĄ diagnozę stanu SAMO W
SOBIE, bez klucza API modelu** — dopiero właściwe, agentowe zadania sterowania przeglądarką (poza
zakresem tej krótkiej sesji) wymagają pełnej konfiguracji (klucz API modelu i/lub działająca,
podłączona przeglądarka).

### 4.9b `single-file --help` — pełna kontrola nad silnikiem przeglądarki
```bash
single-file --help
```
**Wynik próby:** pomoc potwierdza `--browser-engine` (`chromium` DOMYŚLNIE, albo `firefox` — z
udokumentowanymi ograniczeniami trybu Firefox: brak `--create-browser-profile`,
`navigator.webdriver` pozostaje `true` w stronie), `--browser-headless` (domyślnie `true`),
`--browser-width`/`--browser-height` (domyślnie 1280×720), `--browser-profile` (użycie profilu z
zalogowaną sesją do zapisu stron wymagających logowania) — narzędzie zbudowane na PEŁNYM Chrome/
Chromium (albo Firefox przez WebDriver BiDi), nie na uproszczonym parserze HTML, stąd wierne
odwzorowanie wyglądu strony potwierdzone w przepisach 4.6/4.10.

### 4.10 `single-file --browser-wait-until` i zachowanie obrazów jako `data:` URI
```bash
single-file --browser-wait-until networkidle0 http://127.0.0.1:PORT/strona.html wynik.html
grep -c "data:image/png;base64" wynik.html
```
**Wynik próby:** kod **0**, ostrzeżenie uczciwie zgłoszone: `did not reach networkidle0 within
60000 ms, captured as it was at InteractiveTime` (strona testowa bez ruchu sieciowego w tle nigdy
nie osiągnie "pełnego bezruchu sieci", narzędzie NIE zawiesza się na tym w nieskończoność, tylko
przechwytuje stan po rozsądnym czasie); `grep` potwierdza **1** osadzony obraz jako `data:image/png;
base64,...` — obrazy strony (nie tylko CSS z przepisu 4.6) TAKŻE trafiają do pliku wynikowego jako
dane inline, potwierdzając obietnicę "jeden plik ze wszystkim" w pełni, nie tylko dla stylów.

### 4.11 `python-automatyzacja` — `vncdotool` użyty programowo (nie tylko zaimportowany)
```python
from vncdotool import api
c = api.connect("127.0.0.1::PORT")
c.captureScreen("zrzut.png")
c.disconnect()
```
**Wynik próby:** `OK vncdotool zrzut wykonany`, plik **1575 B** — potwierdza, że `vncdotool`
(biblioteka pod spodem `vncdo`, przepis 4.1) jest w pełni użyteczna PROGRAMOWO z poziomu Pythona
(nie tylko jako gotowe narzędzie wiersza poleceń) — właściwy wybór, gdy sterowanie VNC ma być
WBUDOWANE w większy skrypt automatyzacji Pythona (np. jako jeden krok w dłuższym scenariuszu
testowym), zamiast wywoływania osobnego procesu `vncdo` przez `subprocess`.

### 4.12 Formularz w Firefoksie: wpisywanie, lista wyboru, jawne czekanie, zrzut (sprawdzone 01.10.2026)
```python
import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.firefox.options import Options
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC
o = Options(); o.add_argument("--headless"); o.add_argument("--width=1280"); o.add_argument("--height=800")
d = webdriver.Firefox(options=o)
try:
    d.get("http://127.0.0.1:18765/strona.html")
    d.find_element(By.ID, "imie").send_keys("Zażółć")
    il = d.find_element(By.ID, "ilosc"); il.clear(); il.send_keys("3")
    Select(d.find_element(By.ID, "dostawa")).select_by_value("paczkomat")
    d.find_element(By.ID, "wyslij").click()
    WebDriverWait(d, 5).until(EC.text_to_be_present_in_element((By.ID, "wynik"), "Dziękujemy"))
    print(d.find_element(By.ID, "wynik").text)
    d.save_screenshot("formularz.png")
finally:
    d.quit()
```
```bash
python3 -m http.server 18765 --bind 127.0.0.1 &          # strona testowa z katalogu projektu
env -u DISPLAY python-automatyzacja formularz.py
# Dziękujemy, Zażółć – 3 szt., paczkomat     (2,3 s całej sesji; zrzut 1280×714 PNG)
kill %1
```
Strona wypisuje wynik po 800 ms (`setTimeout`) – bez `WebDriverWait` odczyt zaraz po kliknięciu dałby
pusty tekst. **Zawsze czekaj na warunek** (`text_to_be_present_in_element`, `element_to_be_clickable`,
`url_contains`), nie na `time.sleep`. Polskie znaki w `send_keys` działają bez dodatkowych ustawień.
`finally: d.quit()` – inaczej proces Firefoksa i `geckodriver` zostaje w tle. Serwer testowy zatrzymuj
przez `kill %1` albo PID z `ss -ltnp` – **nie** `pkill -f 'http.server 18765'` w tym samym poleceniu
powłoki, bo wzorzec pasuje też do wiersza poleceń samej powłoki i zabija ją (kod 144).

### 4.13 Druk strony do PDF przez WebDriver (Firefox, A4)
```python
import base64
from selenium.webdriver.common.print_page_options import PrintOptions
po = PrintOptions(); po.page_width = 21.0; po.page_height = 29.7; po.background = True
open("strona.pdf", "wb").write(base64.b64decode(d.print_page(po)))
```
Wynik: `pdfinfo strona.pdf` → `Pages: 1`, `Page size: 596 x 842 pts (A4)`. `background = True` drukuje
tła z CSS. Do dokumentów z precyzyjnym składem lepsze są `weasyprint`/`typst`; ten sposób – do „zdjęcia”
strony po zalogowaniu i interakcjach, których nie wykona narzędzie bez przeglądarki.

### 4.14 `single-file` na serwerze – czas i warunki
```bash
env -u DISPLAY single-file http://127.0.0.1:18765/strona.html zapis.html     # kod 0, 1007 B, 4,3 s
```
Ok. 4 s to głównie start Chrome (`/danaco-nexus/danaco-programs/bin/chrome`). Do wielu stron podaj listę adresów
(`--urls-file plik.txt`, domyślnie do 8 przeglądarek równolegle – `--max-parallel-workers`) zamiast
osobnego wywołania na stronę; nazwy plików ustawia `--filename-template` (np. `{page-title}.html`). Chromedrivera nie ma na
serwerze – Selenium z Chrome wymagałby pobrania sterownika przez Selenium Manager (sieć); do Chrome
używaj `playwright` (skill), do Selenium – Firefoksa z `geckodriver`.

### 4.15 Pobieranie pliku w Firefoksie bez okna (sprawdzone 01.10.2026)
```python
import os, time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.firefox.options import Options
kat = os.path.abspath("pobrane")
o = Options(); o.add_argument("--headless")
o.set_preference("browser.download.folderList", 2)          # 2 = własny katalog
o.set_preference("browser.download.dir", kat)
o.set_preference("browser.helperApps.neverAsk.saveToDisk", "text/csv,application/octet-stream")
d = webdriver.Firefox(options=o)
try:
    d.get("http://127.0.0.1:18766/pobierz.html")
    d.find_element(By.ID, "p").click()
    for _ in range(50):                                        # czekaj na koniec pobierania (brak *.part)
        pliki = os.listdir(kat)
        if pliki and not any(p.endswith(".part") for p in pliki): break
        time.sleep(0.1)
    print(os.listdir(kat))
finally:
    d.quit()
```
Wynik: `['raport.csv']` w katalogu `pobrane/` z poprawną treścią. Bez preferencji `browser.download.*`
Firefox bez okna zapisuje do domyślnego katalogu pobrań w profilu tymczasowym (plik ginie po `quit()`)
albo czeka na okno dialogowe. Pobieranie kończy się, gdy zniknie plik `*.part` – czekaj na to, zanim
odczytasz wynik. Typy MIME w `neverAsk.saveToDisk` dopasuj do pobieranego pliku (PDF: `application/pdf`
i dodatkowo `pdfjs.disabled = true`, żeby PDF nie otwierał się w przeglądarce).

## 5. Jakość, wydajność, limity, pułapki

- **Zawsze `env -u DISPLAY` dla Chrome/Firefox headless** (`single-file`, `geckodriver`+Selenium) —
  przypomnienie koordynatora o zawieszającym się współdzielonym ekranie `:99`.
- **`pywinrm` potwierdzone jako NIEOBECNY w `python-automatyzacja`** (przepis 4.7) mimo wzmianki w
  opisie pakietu — zawsze zweryfikuj importem przed poleganiem na konkretnym pakiecie do zadań
  WinRM/Windows.
- **`browser-use` to demon/REPL, nie jednorazowe CLI** (przepis 4.8) — inny model użycia niż
  pozostałe cztery narzędzia tej paczki; planując automatyzację, uwzględnij TEN wzorzec interakcji
  (kod Python przez stdin), nie szukaj klasycznych flag jednorazowego polecenia.
- **`geckodriver` obsługuje WYŁĄCZNIE Firefoksa** — dla Chrome potrzebny osobny sterownik
  (`chromedriver`, poza zakresem tej paczki) albo `playwright`.
- **Zrzuty/klawiatura VNC (`vncdo`) zależą od DZIAŁAJĄCEGO serwera VNC** (paczka
  `pulpit-zdalny-x11`) — bez niego `vncdo` nie ma z czym się połączyć; te dwie paczki są w praktyce
  UZUPEŁNIAJĄCE się (serwer w jednej, klient sterujący w drugiej), nie niezależne.

## 6. Łączenie z innymi programami i weryfikacja wyniku

- **`pulpit-zdalny-x11`** (skill osobny) — `x11vnc` jako serwer VNC, cel dla `vncdo` z tej paczki
  (przepisy 4.1/4.2 reużywają dokładnie tę instancję).
- **`playwright`** (program/skill osobny) — alternatywa dla `geckodriver`+Selenium z szerszym
  wsparciem przeglądarek (Chromium, Firefox, WebKit) w jednym API.
- **`kontrola-jakosci-stron-web`/`seo-tresc`** (skille osobne) — `single-file` jako narzędzie
  ARCHIWIZACJI stanu strony przed/po zmianie, uzupełniające narzędzia audytu jakości.
- **Weryfikacja wyniku:** kod wyjścia każdego narzędzia, endpoint `/status` `geckodriver`
  (przepis 4.4) jako bramka gotowości przed właściwą sesją WebDriver, `browser-use --doctor`
  (przepis 4.9) jako pierwszy krok diagnostyczny przed zadaniem agentowym.

## Checklista

- [ ] Wybór narzędzia: testy i automatyzacja stron w Chromium/Firefox/WebKit → `playwright` (osobny skill);
      Selenium + Firefox (`geckodriver` 0.37.1) → gdy projekt już ma testy Selenium; archiwum strony → `single-file`;
      pulpit zdalny (Windows, VNC) → `vncdo`/`maszyna-windows`; agent z modelem językowym → `browser-use` (wymaga klucza API).
- [ ] Bez okna: `env -u DISPLAY`, przeglądarka `--headless`, rozmiar okna jawnie (`--width/--height`).
- [ ] Czekanie na warunki (`WebDriverWait`), nie `sleep`; `try/finally: driver.quit()`.
- [ ] Wynik zapisany i sprawdzony: zrzut (narzędzie Read), PDF (`pdfinfo`), HTML (`grep` znanego fragmentu).
- [ ] Serwery testowe i przeglądarki zamknięte po pracy (PID, nie `pkill -f` z wzorcem w tej samej powłoce).
- [ ] Dane logowania i ciasteczka z plików 600 / zmiennych – nigdy w kodzie ani w dzienniku.
- [ ] Pobrane pliki w katalogu projektu (preferencje `browser.download.*`).

## Ścieżka nauki

1. 4.3–4.5 i 4.12 – WebDriver: sesja, odczyt, formularze, czekanie, zrzuty.
2. 4.6, 4.9b, 4.10, 4.14 – archiwizacja stron jednym plikiem, wiele adresów (`--urls-file`, do 8 przeglądarek równolegle).
3. 4.13 – druk do PDF po interakcji.
4. 4.1–4.2, 4.11 – VNC i pulpity zdalne; 4.7–4.9 – środowisko Python i `browser-use`; 4.15 – pobieranie plików.

Zasada: automatyzacja przeglądarki jest krucha – każdy krok potwierdzaj warunkiem (element, tekst, plik),
a wynik całości dowodem (zrzut, PDF, pobrany plik), nie samym kodem wyjścia skryptu.

## 7. Licencja

`vncdotool` (MIT), `single-file` (silnik CLI MIT, rdzeń rozszerzenia GPL-3.0 — sprawdź dokładny
komponent przy dystrybucji dalej), `geckodriver` (MPL-2.0), `Selenium` (Apache-2.0), `browser-use`
(MIT) — wszystkie bez ograniczeń użycia komercyjnego dla zastosowania jako narzędzie wewnętrzne
automatyzacji; MPL-2.0/GPL-3.0 dotyczą modyfikacji SAMEGO narzędzia, nie kodu klienta który go
jedynie wywołuje.
