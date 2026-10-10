---
name: python-automatyzacja
description: "Interpreter Pythona 3.13 ze środowiskiem automatyzacji (Selenium 4.49, vncdotool 1.4, pywinrm 0.5, pypsrp 0.9, browser-use 0.13): skrypty sterujące Firefoksem 155 i Chrome 153 bez okna (formularze, jawne czekanie na warunek, zrzuty, druk do PDF, pobieranie plików), ekranem przez VNC (mysz, klawisze, zrzut) oraz Windows przez WinRM i PowerShell Remoting; nakładka ustawia ścieżki przeglądarek i sterowników (FIREFOX_BIN, GECKODRIVER, CHROME_BIN, CHROMEDRIVER) i tryb offline Selenium. Używaj zawsze, gdy trzeba napisać lub uruchomić skrypt Selenium, test formularza w przeglądarce, zautomatyzować pulpit VNC albo wykonać polecenie PowerShell na Windows z Pythona — także gdy użytkownik nie wymienia tego środowiska."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie python-automatyzacja; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1050
  program: python-automatyzacja
  dziedzina: testy
  plik: SKILL.md
  wersja-programu: "3.13.15"
---

# python-automatyzacja — Selenium, VNC i WinRM z Pythona

`python-automatyzacja` to interpreter Pythona z gotowym środowiskiem bibliotek automatyzacji.
Nakładka eksportuje ścieżki przeglądarek i sterowników, więc skrypt Selenium nie musi niczego
pobierać ani szukać. Uruchamiasz go jak `python3`: `python-automatyzacja skrypt.py`,
`python-automatyzacja -c '…'`, `python-automatyzacja -m pip list`.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `python-automatyzacja` → `web/python-automatyzacja/srodowisko/bin/python` (Python 3.13.15) |
| biblioteki | selenium 4.49.0, vncdotool 1.4.2, pywinrm 0.5.0 (import `winrm`), pypsrp 0.9.1, browser-use 0.13.10, Pillow |
| Firefox | `FIREFOX_BIN` = Firefox 155 z Playwrighta; `GECKODRIVER` = geckodriver 0.37.1 |
| Chrome | `CHROME_BIN` = Chrome for Testing 153; `CHROMEDRIVER` = zgodny chromedriver |
| Selenium Manager | `SE_OFFLINE=true` — nic nie pobiera; sterownik przekazuj przez `Service(os.environ[…])` |
| okno | Firefox `-headless`, Chrome `--headless=new --no-sandbox`; uruchamiaj `env -u DISPLAY` |
| czas | sesja z formularzem i PDF: Chrome ok. 2 s, Firefox ok. 4 s |

## Zasady stabilnych skryptów

Automatyzacja przeglądarki jest krucha: strona ładuje się różnie szybko, elementy pojawiają się po
skryptach, a przeglądarka zostawiona w tle zajmuje pamięć wspólnego serwera. Dlatego każdy krok
potwierdzaj warunkiem (element widoczny, tekst obecny, plik pobrany), a wynik całości — dowodem
w pliku (zrzut, PDF, pobrany plik), nie samym kodem wyjścia skryptu. Sesję zawsze zamykaj w bloku
`finally`, serwery testowe uruchamiaj tylko na 127.0.0.1 i zatrzymuj po numerze procesu. Dane
logowania czytaj ze zmiennych środowiskowych albo plików z prawami 0600 — nigdy nie wpisuj ich do
kodu ani dziennika.

## Wybór narzędzia

| Zadanie | Program |
|---|---|
| własny skrypt Selenium, formularze, PDF, pobieranie; VNC i WinRM z Pythona | **python-automatyzacja** |
| testy E2E z raportem, wiele przeglądarek, nagrywanie śladu | `playwright` |
| WebdriverIO w JavaScript | `wdio` |
| sam serwer WebDriver Firefoksa | `geckodriver` |
| jednorazowe polecenia VNC z powłoki | `vncdo`; serwer VNC: `x11vnc` |
| zapis strony do jednego pliku HTML | `single-file` |
| agent przeglądarki sterowany modelem językowym | `browser-use` (wymaga klucza modelu) |
| pełna maszyna Windows | `maszyna-windows` |

## Przepisy

`scripts/strona-formularz.sh` zakłada stronę z formularzem, którego wynik pojawia się po 800 ms.
`scripts/formularz.py firefox|chrome ADRES` wypełnia go, czeka na wynik, zapisuje zrzut i PDF.

### Biblioteki środowiska

```bash przepis
python-automatyzacja -c "import importlib.metadata as m; print(*[p + ' ' + m.version(p) for p in ('selenium','vncdotool','pywinrm','pypsrp','browser-use')], sep='\n')"
python-automatyzacja -c "import winrm, pypsrp, vncdotool, selenium; print('importy ok')"
# oczekiwane: selenium 4.49.0
# oczekiwane: pywinrm 0.5.0
# oczekiwane: importy ok
```

Pakiet `pywinrm` importuje się jako `winrm` — sprawdzaj import pod nazwą modułu, nie pakietu.

### Formularz w Firefoksie: czekanie, zrzut, PDF

```bash przepis
U=$(sh "$SKILL_DIR/scripts/strona-formularz.sh" s)
env -u DISPLAY nice -n 10 python-automatyzacja "$SKILL_DIR/scripts/formularz.py" firefox "$U"
python3 -c 'print(open("firefox.png","rb").read(4) == b"\x89PNG", open("firefox.pdf","rb").read(5))'
# oczekiwane: firefox 155 | Dziękujemy, Zażółć – 3 szt., paczkomat
# oczekiwane: True b'%PDF-'
```

Wynik pojawia się z opóźnieniem — odczyt zaraz po kliknięciu dałby pusty tekst. Czekaj na warunek
(`WebDriverWait(...).until(EC.text_to_be_present_in_element(...))`), nie na `time.sleep`.

### Ten sam test w Chrome

```bash przepis
U=$(sh "$SKILL_DIR/scripts/strona-formularz.sh" s)
env -u DISPLAY nice -n 10 python-automatyzacja "$SKILL_DIR/scripts/formularz.py" chrome "$U"
# oczekiwane: chrome 153 | Dziękujemy, Zażółć – 3 szt., paczkomat
```

### Ekran przez VNC

```bash przepis
P=$(sh "$SKILL_DIR/scripts/ekran-vnc.sh" v); trap 'kill $(cat v/ekran.pid)' EXIT
timeout 60 python-automatyzacja "$SKILL_DIR/scripts/zrzut-vnc.py" "$P" ekran.png
# oczekiwane: zrzut: ekran.png (800, 600)
```

`scripts/ekran-vnc.sh` stawia prywatny Xvfb i `x11vnc` tylko na 127.0.0.1. Klient `vncdotool`
zamykaj `disconnect()` i `api.shutdown()`, inaczej wątek reaktora trzyma proces. Metody klienta:
`mouseMove`, `mousePress`, `keyPress`, `captureScreen`, `captureRegion`, `expectScreen`.

### WinRM: sesja i obsługa braku połączenia

```bash przepis
printf '%s\n' 'import winrm, requests' \
  's = winrm.Session("http://127.0.0.1:1/wsman", auth=("Administrator", "haslo"), transport="ntlm")' \
  'try:' '    s.run_ps("Get-Date")' 'except requests.exceptions.ConnectionError as e:' '    print("brak polaczenia:", type(e).__name__)' > winrm_proba.py
python-automatyzacja winrm_proba.py
# oczekiwane: brak polaczenia: ConnectionError
```

Na prawdziwej maszynie (`maszyna-windows`) `s.run_ps(...)` zwraca obiekt z `status_code`, `std_out`,
`std_err`. Hasła bierz ze zmiennej środowiskowej albo pliku 0600, nigdy z kodu.

```bash przepis-bez-uruchomienia
# powód: wymaga działającej maszyny Windows z włączonym WinRM (danaco-srodowisko windows start)
python-automatyzacja -c "import os, winrm; s = winrm.Session('http://127.0.0.1:5985/wsman', auth=('Administrator', os.environ['WIN_HASLO']), transport='ntlm'); r = s.run_ps('Get-ComputerInfo | Select-Object OsName'); print(r.status_code, r.std_out.decode())"
```

## Pułapki

| Objaw | Przyczyna | Co zrobić |
|---|---|---|
| `NoSuchDriverException` albo próba pobierania sterownika | `SE_OFFLINE=true`, sterownik nie wskazany | `Service(os.environ["GECKODRIVER"])` / `Service(os.environ["CHROMEDRIVER"])` |
| Firefox nie startuje | brak systemowego Firefoksa | `options.binary_location = os.environ["FIREFOX_BIN"]` |
| Chrome nie startuje albo pada przy renderowaniu | brak flag pracy na serwerze bez okna | `--headless=new --no-sandbox --disable-dev-shm-usage` |
| pusty tekst wyniku | odczyt przed zakończeniem skryptu strony | `WebDriverWait` z warunkiem |
| procesy przeglądarki zostają | brak `quit()` | `try/finally: d.quit()` |
| `ModuleNotFoundError: pywinrm` | nazwa pakietu ≠ nazwa modułu | `import winrm` |
| skrypt VNC nie kończy się | działający reaktor vncdotool | `api.shutdown()` |
| pobrany plik ginie po `quit()` | domyślny katalog w profilu tymczasowym | preferencje `browser.download.folderList=2`, `browser.download.dir` (Firefox) |

## Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [scripts/strona-formularz.sh](scripts/strona-formularz.sh) | gdy potrzebujesz strony z opóźnionym wynikiem do prób czekania w Selenium |
| [scripts/formularz.py](scripts/formularz.py) | gdy piszesz test formularza (wzór: wpisywanie, lista wyboru, czekanie, zrzut, PDF) w Firefoksie lub Chrome |
| [scripts/ekran-vnc.sh](scripts/ekran-vnc.sh) | gdy potrzebujesz lokalnego ekranu z serwerem VNC do prób |
| [scripts/zrzut-vnc.py](scripts/zrzut-vnc.py) | gdy sterujesz ekranem VNC z Pythona (mysz, klawisze, zrzut) |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-automatyzacja` · danaco-id-1050 · plik `SKILL.md`
