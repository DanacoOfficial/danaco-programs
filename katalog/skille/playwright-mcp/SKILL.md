---
name: playwright-mcp
description: "Serwer MCP Playwright 1.63 (`playwright-mcp`, stdio albo HTTP) — bezgłowy Chromium wystawiony agentowi jako 24 narzędzia (44 z `--caps vision,pdf,devtools`): nawigacja, drzewo dostępności z odnośnikami `ref`, klikanie, formularze, dialogi, czekanie na tekst, konsola, żądania sieciowe, zrzuty, JavaScript w stronie. Uczy pętli „migawka → akcja → weryfikacja” i testu dymnego strony po zmianie kodu. Sięgaj po ten skill, gdy agent ma przejść przez stronę jak człowiek (formularz, logowanie, SPA po renderze JS), sprawdzić stronę po wdrożeniu, zebrać błędy konsoli i 404, zrobić zrzut do raportu albo zdiagnozować podłączone narzędzia `mcp__playwright__*`. Statyczny HTML → `curl`; sam zrzut lub PDF → `shot-scraper`; poprawność HTML → `vnu`; dostępność → `achecker`/`pa11y`."
---

# playwright-mcp — przeglądarka jako narzędzie agenta

## 1. Do czego służy

`playwright-mcp` to długo żyjący serwer protokołu MCP (JSON-RPC 2.0 po stdio albo HTTP). Klient
(agent, host agenta, skrypt) łączy się raz i woła kolejne narzędzia w jednej sesji przeglądarki:
otwórz stronę, odczytaj jej strukturę, kliknij, wypełnij, poczekaj, sprawdź konsolę i sieć.
Narzędzia `mcp__playwright__*` w sesjach Claude to ten sam serwer, już podłączony — ten skill
opisuje, jak nimi pracować dobrze, oraz jak uruchomić drugą, niezależną instancję.

Najważniejsza cecha: **drzewo dostępności zamiast pikseli**. `browser_snapshot` zwraca YAML z rolami
i nazwami dostępnymi elementów oraz odnośnikami `[ref=eN]`; akcje wskazują element przez `ref`.
Agent „widzi” stronę bez modelu wizyjnego i bez zgadywania współrzędnych.

Kiedy NIE używać:

| Zadanie | Lepsze narzędzie |
|---|---|
| treść statycznej strony lub API | `curl`, `httpx`, `trafilatura` |
| jeden zrzut, PDF, wynik jednego wyrażenia JS | `shot-scraper` (prościej, bez sesji) |
| poprawność HTML | `vnu` |
| dostępność WCAG z raportem | `achecker`, `pa11y`, `axe` |
| wydajność, Core Web Vitals | `lighthouse`, `unlighthouse` |
| setki stron równolegle | własny skrypt Playwright (`/danaco-nexus/danaco-programs/kod/node/bin/playwright`, `python-web` z `playwright`) |
| przeglądarka człowieka z jego kontami | `claude-in-chrome` |

## 2. Uruchamianie na serwerze

| Element | Wartość (sprawdzone 02.10.2026) |
|---|---|
| Polecenie | `/danaco-nexus/danaco-programs/bin/playwright-mcp` (nakładka `sh`) |
| Silnik | `/danaco-nexus/danaco-programs/kod/node/bin/playwright mcp`, Playwright **1.63.0** |
| Przeglądarki | `/danaco-nexus/danaco-programs/web/playwright` (`PLAYWRIGHT_BROWSERS_PATH` ustawia nakładka) |
| Domyślne flagi nakładki | `--headless --isolated --output-dir "$TMPDIR/playwright-mcp" --browser=chromium` |
| Start do odpowiedzi `initialize` | 0,2 s (pierwsza nawigacja uruchamia Chromium: 0,3–0,5 s) |

Co robi nakładka i dlaczego:
- `--browser=chromium` — domyślny kanał `chrome` szuka `/opt/google/chrome/chrome`, którego tu nie ma
  (błąd `Chromium distribution 'chrome' is not found`). Nakładka pomija tę flagę, gdy sam podasz
  `--browser`, `--cdp-endpoint`, `--extension` albo `--executable-path`.
- Chromium zakłada gniazdo w `TMPDIR`; przy ścieżce dłuższej niż ok. 100 znaków kończy się błędem
  `Socket path too long`. Gdy `TMPDIR` ma więcej niż 40 znaków (np. katalog sesji Claude), nakładka
  daje przeglądarce krótki katalog `/tmp/playwright-mcp-<uid>` (prawa 700). Nie ustawiaj tego ręcznie.
- `--isolated` — profil w pamięci: każda sesja zaczyna bez ciasteczek i logowań.
- Pliki bez jawnej nazwy (migawki `page-*.yml`, logi `console-*.log`, zrzuty bez `filename`) trafiają
  do `$TMPDIR/playwright-mcp` — katalogu **wspólnego dla wszystkich sesji konta**. Do pracy
  równoległej podaj własny `--output-dir`; pliki z jawną nazwą (`filename`) zapisują się względem
  katalogu roboczego procesu, nie `--output-dir`.

Konfiguracja klienta MCP (stdio):

```json
{ "mcpServers": { "playwright": { "command": "/danaco-nexus/danaco-programs/bin/playwright-mcp", "args": [] } } }
```

## 3. Kontrakt narzędzi w wersji 1.63 (zmiany względem starszych opisów)

Sprawdzone `tools/list` i wywołaniami:

- **Element wskazuje pole `target`**, nie `ref`. Wartość to `eN` z migawki **albo unikalny selektor**
  (`#usun`, `text=Wyślij`, CSS). Stary zapis `{"ref": "e5"}` kończy się błędem
  `Invalid input: expected string, received undefined → at target`. Pole `element` to opis dla
  człowieka (zgoda na akcję) — podawaj zawsze, krótko.
- **Odpowiedź na akcję nie zawiera pełnej migawki w treści.** `browser_navigate`, `browser_click`,
  `browser_wait_for` zwracają kod Playwright, URL, tytuł, licznik błędów konsoli i **odnośnik do
  pliku** `page-<czas>.yml` w `--output-dir`. Migawkę w treści daje `browser_snapshot`
  (opcje: `depth` — płytsze drzewo, `target` — tylko poddrzewo, `boxes` — współrzędne).
- `browser_find text|regex` przeszukuje migawkę i zwraca pasujące węzły z kontekstem — tańsze niż
  czytanie całego drzewa dużej strony.
- `browser_network_requests` domyślnie **ukrywa udane zasoby statyczne** (obrazy, czcionki, skrypty);
  błędne (4xx/5xx) i żądania `fetch/XHR` pokazuje. `static: true` — pełna lista; `filter` — wyrażenie
  regularne na URL.
- Dialog (`alert`, `confirm`, `prompt`) blokuje stronę: odpowiedź akcji zawiera sekcję
  `### Modal state`. Dopiero wtedy działa `browser_handle_dialog accept=true|false [promptText]`;
  wywołane bez dialogu zwraca błąd `can only be used when there is related modal state present`.

| Grupa (`--caps`) | Dodatkowe narzędzia |
|---|---|
| domyślne (24) | navigate, navigate_back, snapshot, find, click, hover, drag, drop, type, press_key, fill_form, select_option, file_upload, handle_dialog, wait_for, evaluate, run_code_unsafe, take_screenshot, console_messages, network_requests, network_request, tabs, resize, close |
| `vision` | klik i ruch myszy po współrzędnych (`browser_mouse_*_xy`), adnotacje, podświetlenia |
| `pdf` | `browser_pdf_save` |
| `devtools` | śledzenie (`browser_start_tracing`), nagrania wideo, `browser_resume` |

Z `--caps vision,pdf,devtools` serwer wystawia 44 narzędzia. Włączaj tylko potrzebne grupy — każde
narzędzie to opis w kontekście modelu.

## 4. Jak prowadzić przeglądarkę dobrze

**Pętla pracy:** migawka → wybór elementu po roli i nazwie → akcja → weryfikacja skutku → nowa migawka.

1. **Najpierw `browser_snapshot`, nie zrzut ekranu.** Zrzut służy człowiekowi (raport, dowód
   wyglądu); decyzje o kliknięciach podejmuj na migawce. Zrzut nie daje `ref`.
2. **Wybieraj elementy po roli i nazwie dostępnej** (`textbox "E-mail"`, `button "Wyślij"`). Jeśli
   pole formularza w migawce nie ma nazwy (`textbox` bez cudzysłowu), strona ma błąd dostępności
   (brak `<label>`) — odnotuj to w raporcie, a element wskaż selektorem.
3. **`ref` żyje do następnej zmiany strony.** Po nawigacji lub przerenderowaniu stary odnośnik daje
   `Ref e12 not found in the current page snapshot. Try capturing new snapshot.` — weź nową migawkę,
   nie zgaduj numeru.
4. **Czekaj na stan, nie na czas.** `browser_wait_for text="Dziękujemy"` kończy się, gdy tekst
   jest widoczny (w próbie 1,3 s po kliknięciu, odpowiedź przychodziła po 1,5 s). `time=3` tylko
   wtedy, gdy nie ma czego obserwować. Domyślny limit akcji to 5 s (`--timeout-action`).
5. **Formularz jednym wywołaniem** `browser_fill_form` (pola `textbox`, `checkbox`, `radio`,
   `combobox`, `slider`) — jedna odpowiedź zamiast czterech; `browser_type` gdy trzeba wywołać
   obsługę klawiszy (`slowly: true`) albo zatwierdzić Enterem (`submit: true`).
6. **Weryfikuj skutek trzema źródłami:** tekst na stronie (`wait_for`/`find`), żądanie sieciowe
   (`network_requests` — czy poszło `POST /api/...` i jaki kod), konsola (`console_messages` —
   nowe błędy po akcji). Samo „kliknięcie się udało” nie znaczy, że funkcja działa.
7. **Sprawdzenia, których nie widać w migawce, rób `browser_evaluate`**: liczba obrazów bez `alt`,
   wartość pola, stan `localStorage`. Zwracaj liczby i krótkie napisy, nie całe drzewa DOM.
8. **Oszczędzaj kontekst:** na dużej stronie `browser_find` albo `browser_snapshot depth=3`, potem
   `target=` na interesujące poddrzewo. Pełna migawka sklepu potrafi mieć tysiące wierszy.

Dobry wynik pracy z przeglądarką to: każda teza poparta konkretnym dowodem (fragment migawki, kod
HTTP, treść błędu konsoli, plik zrzutu), stan końcowy sprawdzony po akcji, zamknięta sesja.

## 5. Przepisy (sprawdzone 02.10.2026, strona próbna na 127.0.0.1:18010)

Strona próbna: formularz zapisu (imię, e-mail, lista terminów, zgoda), odpowiedź `fetch('/api.json')`
po 1,5 s, przycisk z `confirm()`, obraz bez pliku. Serwowana `python3 -m http.server 18010 --bind 127.0.0.1`.

### Przepis 1. Klient JSON-RPC po stdio (diagnostyka bez hosta agenta)

```python
import json, subprocess
p = subprocess.Popen(["playwright-mcp"], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
n = 0
def call(method, params=None):
    global n; n += 1
    p.stdin.write(json.dumps({"jsonrpc": "2.0", "id": n, "method": method, "params": params or {}}) + "\n"); p.stdin.flush()
    while True:
        m = json.loads(p.stdout.readline())
        if m.get("id") == n: return m
def tool(name, **a):
    r = call("tools/call", {"name": name, "arguments": a})
    return "\n".join(c.get("text", "") for c in r["result"]["content"] if c["type"] == "text")
print(call("initialize", {"protocolVersion": "2025-06-18", "capabilities": {},
           "clientInfo": {"name": "test", "version": "1"}})["result"]["serverInfo"])
```

Wynik: `{'name': 'Playwright', 'version': '1.63.0'}` po 0,2 s; `tools/list` → 24 narzędzia.
Bez `initialize` żadne `tools/call` nie zadziała.

### Przepis 2. Test dymny formularza po zmianie kodu

```python
tool("browser_navigate", url="http://127.0.0.1:18010/")
print(tool("browser_snapshot"))   # textbox "Imię" [ref=e5], textbox "E-mail" [ref=e7],
                                  # combobox "Termin" [ref=e9], checkbox "Zgoda RODO" [ref=e11], button "Wyślij" [ref=e12]
tool("browser_fill_form", fields=[
  {"name": "Imię", "type": "textbox", "target": "e5", "value": "Anna"},
  {"name": "E-mail", "type": "textbox", "target": "e7", "value": "anna@example.com"},
  {"name": "Termin", "type": "combobox", "target": "e9", "value": "19.10"},
  {"name": "Zgoda", "type": "checkbox", "target": "e11", "value": "true"}])
tool("browser_click", element="Wyślij", target="e12")
tool("browser_wait_for", text="Dziękujemy")
print(tool("browser_network_requests"))   # 3. [GET] http://127.0.0.1:18010/api.json => [200] OK
print(tool("browser_console_messages"))   # [ERROR] test-blad-konsoli @ …:18
```

Wyniki: wypełnienie 0,07 s (Playwright przełożył `target` na `getByRole('textbox', { name: 'Imię' })`
i `getByLabel('Termin').selectOption('19.10')`), kliknięcie 0,54 s, czekanie 1,29 s. Raport testu
dymnego: co kliknięto, jaki tekst się pojawił, jakie żądania i kody, nowe błędy konsoli. Błąd konsoli
po wysłaniu formularza jest ustaleniem, nawet jeśli komunikat „Dziękujemy” się pokazał.

### Przepis 3. Błędy zasobów i konsoli strony (szybki audyt po wdrożeniu)

```python
tool("browser_navigate", url="http://127.0.0.1:18010/")   # odpowiedź: "Console: 2 errors, 0 warnings"
print(tool("browser_network_requests"))   # 2. [GET] …/brak.png => [404] File not found
print(tool("browser_console_messages"))   # Failed to load resource … 404 … brak.png; … favicon.ico
```

Licznik błędów konsoli stoi w każdej odpowiedzi akcji — czytaj go zawsze. Typowe ustalenia: 404 na
obrazach i czcionkach, brak `favicon.ico`, mieszana treść http/https, błąd JS przerywający skrypt.
Do pełnej listy z zasobami poprawnymi: `network_requests static=true`.

### Przepis 4. Dialog `confirm()`

```python
r = tool("browser_click", element="Usuń", target="#usun")   # selektor CSS zamiast ref też działa
# ### Modal state
# - ["confirm" dialog with message "Na pewno?"]: can be handled by browser_handle_dialog
tool("browser_handle_dialog", accept=False)                  # albo accept=True, promptText="…"
```

Dopóki dialog wisi, inne akcje czekają. Odpowiedź na akcję zawsze sprawdzaj pod kątem `Modal state`.

### Przepis 5. Nieaktualny odnośnik i brakujący element

```python
tool("browser_navigate", url="http://127.0.0.1:18010/api.json")
tool("browser_click", element="Wyślij", target="e12")
# Error: Ref e12 not found in the current page snapshot. Try capturing new snapshot.
tool("browser_click", element="x", target="text=Nie ma takiego")
# Error: "text=Nie ma takiego" does not match any elements.
```

Oba błędy są natychmiastowe (0,0 s) — sygnał do nowej migawki, nie do ponawiania tej samej akcji.

### Przepis 6. Sprawdzenia JavaScriptem

```python
tool("browser_evaluate", function="() => [...document.images].filter(i => !i.alt).length")   # 1
tool("browser_evaluate", element="pole", target="e5", function="(el) => el.validity.valid")
```

Funkcja bez argumentu działa na stronie, z `target` — na elemencie. `browser_run_code_unsafe`
wykonuje dowolny kod Playwright w procesie serwera — używaj tylko na zaufanych stronach i tylko gdy
narzędzia wyżej nie wystarczą.

### Przepis 7. Zrzut do raportu

```python
tool("browser_take_screenshot", filename="zrzut.png", fullPage=True)   # pełna strona
tool("browser_take_screenshot", element="formularz", target="e3", filename="formularz.png")
```

Plik z jawną nazwą ląduje w katalogu roboczym procesu serwera (u hosta agenta — w katalogu sesji).
Okno domyślne 1280×720 (`--viewport-size 390x844` dla widoku telefonu albo `--device "iPhone 15"`).
Sprawdź plik: `file zrzut.png` → `PNG image data, 1280 x 720`.

### Przepis 8. Hasła bez ujawniania w transkrypcie (`--secrets`)

```bash
printf 'HASLO_PANELU=…\n' > "$TMPDIR/sekrety.env"; chmod 600 "$TMPDIR/sekrety.env"
playwright-mcp --secrets "$TMPDIR/sekrety.env"
```

```python
tool("browser_type", element="Hasło", target="e7", text="HASLO_PANELU")
# kod: .fill(process.env['HASLO_PANELU']); odczyt pola zwraca "<secret>HASLO_PANELU</secret>"
```

Model podaje **nazwę** sekretu, serwer wstawia wartość i maskuje ją w odpowiedziach. Plik usuń po
pracy (`rm`). Sesję zalogowaną do kolejnych uruchomień zapisuje `--storage-state PLIK` (plik
z ciasteczkami — traktuj jak hasło; nie sprawdzano w tej wersji skilla).

### Przepis 9. Tryb HTTP dla wielu klientów

```bash
playwright-mcp --port 18011 --host 127.0.0.1 & PID=$!
curl -s -o /dev/null -w '%{http_code}\n' http://127.0.0.1:18011/mcp -H 'Accept: application/json, text/event-stream' \
  -H 'Content-Type: application/json' -d '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-06-18","capabilities":{},"clientInfo":{"name":"t","version":"1"}}}'
# 403  — nagłówek Host: 127.0.0.1 odrzucony
# z http://localhost:18011/mcp → 200
kill $PID
```

Serwer przyjmuje tylko nagłówek `Host` zgodny z `localhost:PORT` (ochrona przed DNS rebinding).
Łącz się przez `localhost`; `--allowed-hosts '*'` wyłącza tę ochronę — nie na serwerze współdzielonym.
`--shared-browser-context` daje wszystkim klientom HTTP jeden kontekst (wspólne ciasteczka).
Porty: wyłącznie wolne z przydzielonego zakresu, nasłuch tylko 127.0.0.1, zatrzymanie po PID.

## 6. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `expected string, received undefined → at target` | stary parametr `ref` | `target: "eN"` albo selektor |
| `Ref eN not found in the current page snapshot` | strona się zmieniła | nowa `browser_snapshot` |
| `"…" does not match any elements` | selektor nic nie znalazł | sprawdź migawkę/`browser_find` |
| `TimeoutError: Timeout 5000ms exceeded … waiting for getByText` | tekst nie pojawił się w 5 s | sprawdź sieć i konsolę; dłuższy `--timeout-action` tylko przy wolnym backendzie |
| akcje „wiszą”, odpowiedź z `Modal state` | dialog JS | `browser_handle_dialog` |
| `can only be used when there is related modal state present` | brak dialogu | nie wołaj `handle_dialog` na zapas |
| `Chromium distribution 'chrome' is not found` | uruchomiono `playwright mcp` bez nakładki | `playwright-mcp` albo `--browser chromium` |
| `Socket path too long` | długi `TMPDIR` przy uruchomieniu z pominięciem nakładki | używaj nakładki |
| `403` w trybie HTTP | Host `127.0.0.1` zamiast `localhost` | adres `http://localhost:PORT/mcp` |
| brak migawki w treści odpowiedzi | 1.63 zapisuje ją do `page-*.yml` | `browser_snapshot` albo odczyt pliku z `--output-dir` |
| w `$TMPDIR/playwright-mcp` przybywa plików | migawki i logi każdej akcji | własny `--output-dir` na zadanie, `--output-max-size`, `rm` po pracy |
| strona zewnętrzna nie ładuje się | sieć, pośrednik, blokada botów | sprawdź `curl -I`; `--proxy-server`, `--user-agent` |

## 7. Wydajność i zasoby

- `initialize` 0,2 s; nawigacja na stronę lokalną 0,3–0,5 s (pierwsza z uruchomieniem Chromium);
  `example.com` przez sieć 0,13 s; akcje bez nawigacji 0,02–0,07 s; zrzut 0,03 s.
- Jeden serwer = jedna przeglądarka i jeden kontekst. Chromium bez GPU zajmuje kilkadziesiąt do
  ponad 150 MB na kontekst — na współdzielonym serwerze jedna sesja naraz, zamykana po zadaniu
  (`browser_close` albo zakończenie procesu).
- Próba z rejestru (`initialize` z `timeout 10`) raz nie zdążyła przy dużym obciążeniu serwera;
  przy ponownych próbach odpowiadała w 0,2–0,3 s.

## 8. Łączenie z innymi programami

| Program | Rola |
|---|---|
| `vnu`, `achecker`, `pa11y` | poprawność HTML i dostępność tej samej strony; migawka pokazuje skutki (pola bez nazw) |
| `shot-scraper` | seria zrzutów z pliku YAML bez sesji interaktywnej |
| `lychee` | martwe odnośniki całej witryny (playwright-mcp widzi 404 tylko na odwiedzonej stronie) |
| `oxipng`, `magick` | optymalizacja i obróbka zrzutów do raportu |
| `vite preview`, `astro preview`, `frankenphp php-server` | lokalny podgląd budowanej strony jako cel testu dymnego |

Łańcuch kontroli strony po zmianie: build → podgląd na porcie lokalnym → `vnu` na wyniku →
playwright-mcp: migawka, kluczowe ścieżki (formularz, menu, koszyk), konsola i sieć → zrzut do
raportu → zatrzymanie serwerów.

## 9. Licencja

Playwright i `@playwright/mcp` — Apache-2.0 (Microsoft), użycie komercyjne bez ograniczeń.
Przeglądarki — licencje projektów źródłowych (Chromium: BSD i pokrewne).
