---
skill: playwright-mcp
danaco-id: danaco-id-1096
program: playwright-mcp
plik: references/praca-z-przegladarka.md
temat: "Kontrakt narzędzi Playwright MCP 1.63, grupy --caps, formularze i logowanie z sekretami, tryb HTTP, wydajność, tabela błędów"
---

# Praca z przeglądarką przez playwright-mcp

Kiedy czytać ten plik: przy formularzach, logowaniu i aplikacjach z JavaScriptem, gdy narzędzie
zwraca błąd, przy uruchamianiu serwera w trybie HTTP dla kilku klientów, przy hasłach w sesji
i przy wyborze grup `--caps`.

## Kontrakt narzędzi w wersji 1.63

| Grupa | Narzędzia |
|---|---|
| domyślne (24) | navigate, navigate_back, snapshot, find, click, hover, drag, drop, type, press_key, fill_form, select_option, file_upload, handle_dialog, wait_for, evaluate, run_code_unsafe, take_screenshot, console_messages, network_requests, network_request, tabs, resize, close (z przedrostkiem `browser_`) |
| `--caps vision` | klik i ruch myszy po współrzędnych, adnotacje, podświetlenia |
| `--caps pdf` | `browser_pdf_save` |
| `--caps devtools` | śledzenie, nagrania wideo, `browser_resume` |

Z `--caps vision,pdf,devtools` serwer wystawia 44 narzędzia. Każde narzędzie to opis w kontekście
modelu — włączaj tylko potrzebne grupy.

- `target` przyjmuje `eN` z migawki albo selektor Playwright (`#id`, `text=…`, CSS). Playwright
  przekłada `target` z migawki na lokator po roli (`getByRole('textbox', { name: 'Imię' })`).
- `browser_snapshot`: `depth` (płytsze drzewo), `target` (poddrzewo), `boxes` (współrzędne).
- `browser_find text|regex` przeszukuje migawkę — tańsze niż czytanie całego drzewa dużej strony.
- `browser_fill_form` obsługuje `textbox`, `checkbox`, `radio`, `combobox`, `slider` jednym
  wywołaniem; `browser_type` z `slowly: true` wywołuje obsługę klawiszy, z `submit: true` — Enter.
- `browser_evaluate` bez `target` działa na stronie, z `target` — funkcja dostaje element.
  Zwracaj liczby i krótkie napisy, nie całe drzewa DOM.
- `browser_network_requests`: `static: true` — także udane zasoby statyczne; `filter` — wyrażenie
  regularne na URL.

## Formularze i logowanie

1. `browser_snapshot` → pola po roli i nazwie. Pole bez nazwy (`textbox` bez cudzysłowu) to błąd
   dostępności strony (brak `<label>`) — odnotuj w raporcie, a element wskaż selektorem.
2. `browser_fill_form`, potem `browser_click` przycisku wysyłki.
3. `browser_wait_for text=…` na komunikat sukcesu, równolegle sprawdź `network_requests` (POST, kod)
   i `console_messages`. Błąd konsoli po wysłaniu jest ustaleniem, nawet gdy komunikat sukcesu się
   pokazał.

Hasła bez ujawniania w transkrypcie:

```bash
printf 'HASLO_PANELU=…\n' > "$TMPDIR/sekrety.env"; chmod 600 "$TMPDIR/sekrety.env"
playwright-mcp --secrets "$TMPDIR/sekrety.env"
```

W `browser_type` model podaje `text: "HASLO_PANELU"`; serwer wpisuje wartość
(`.fill(process.env['HASLO_PANELU'])`), a odczyt pola zwraca `<secret>HASLO_PANELU</secret>`.
Plik usuń po pracy. Stan zalogowania do kolejnych sesji zapisuje `--storage-state PLIK` (ciasteczka —
chroń jak hasło).

## Tryb HTTP dla wielu klientów

```bash
playwright-mcp --port 18011 --host 127.0.0.1 & PID=$!
# klient łączy się z http://localhost:18011/mcp
kill $PID
```

Serwer przyjmuje tylko nagłówek `Host` zgodny z `localhost:PORT` (ochrona przed DNS rebinding):
adres `http://127.0.0.1:18011/mcp` daje 403. `--allowed-hosts '*'` wyłącza tę ochronę — nie na
serwerze współdzielonym. `--shared-browser-context` daje wszystkim klientom jeden kontekst (wspólne
ciasteczka). Nasłuch tylko na 127.0.0.1, zatrzymanie po PID.

## Wydajność

Pomiary z 10.10.2026 (strona lokalna): uścisk dłoni i pierwsza nawigacja z uruchomieniem Chromium
ok. 2,5 s, cała sesja testu dymnego (10 narzędzi) ok. 4 s; akcje bez nawigacji 0,02–0,07 s. Przy
dużym obciążeniu serwera `initialize` potrafi przekroczyć 10 s — limity w skryptach ustawiaj z zapasem.

## Błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `expected string, received undefined → at target` | stary parametr `ref` | `target: "eN"` albo selektor |
| `Ref eN not found in the current page snapshot` | strona się zmieniła | nowa `browser_snapshot` |
| `"…" does not match any elements` | selektor nic nie znalazł | migawka albo `browser_find` |
| `TimeoutError: Timeout 5000ms exceeded` | stan nie pojawił się w 5 s | sieć i konsola; dłuższy `--timeout-action` tylko przy wolnym backendzie |
| odpowiedź z `### Modal state` | dialog JS | `browser_handle_dialog` |
| `can only be used when there is related modal state present` | brak dialogu | nie wołaj `handle_dialog` na zapas |
| `Chromium distribution 'chrome' is not found` | `playwright mcp` bez nakładki | `playwright-mcp` albo `--browser chromium` |
| `Socket path too long` | długi `TMPDIR` bez nakładki | używaj nakładki |
| 403 w trybie HTTP | Host `127.0.0.1` | `http://localhost:PORT/mcp` |
| strona zewnętrzna się nie ładuje | sieć, pośrednik, blokada automatów | `curl -I`; `--proxy-server`, `--user-agent` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `playwright-mcp` · danaco-id-1096 · plik `references/praca-z-przegladarka.md`
