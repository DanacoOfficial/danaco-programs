---
skill: browser-use
danaco-id: danaco-id-1064
program: browser-use
plik: references/pomocniki.md
temat: "Pomocniki dostępne w kodzie browser-use: sygnatury, uwagi o użyciu i wzorce pracy z kartami"
---

# Pomocniki

## Kiedy czytać ten plik

Gdy piszesz kroki dla `browser-use` i potrzebujesz właściwego pomocnika, jego parametrów albo zasad pracy z kartami. Pomocniki są zaimportowane z góry; osobnych `import` nie dopisuj.

## Karty i nawigacja

| Pomocnik | Sygnatura | Uwagi |
|---|---|---|
| `new_tab` | `new_tab(url='about:blank')` | pierwsza nawigacja zadania; podłącza demona do nowej karty |
| `goto_url` | `goto_url(url)` | nawigacja w bieżącej karcie |
| `current_tab` | `current_tab()` | słownik z `targetId`, `url`, `title` |
| `list_tabs` | `list_tabs(include_chrome=True)` | `include_chrome=False` pomija karty wewnętrzne przeglądarki |
| `switch_tab` | `switch_tab(target, activate=False)` | przełącza demona bez zmiany widocznej karty |
| `activate_tab` | `activate_tab(target)` | wysuwa kartę; w trybie bez okna konieczne przed zrzutem i przewijaniem |
| `close_tab` | `close_tab(target=None)` | bez argumentu zamyka kartę bieżącą |
| `ensure_real_tab` | `ensure_real_tab()` | przechodzi na zwykłą kartę, gdy bieżąca jest wewnętrzna lub nieaktualna |

## Odczyt i czekanie

| Pomocnik | Sygnatura | Uwagi |
|---|---|---|
| `page_info` | `page_info()` | słownik: `url`, `title`, `w`, `h` (okno), `sx`, `sy` (przewinięcie), `pw`, `ph` (rozmiar strony) |
| `js` | `js(expression, target_id=None)` | wynik wyrażenia JavaScript; `target_id` kieruje do ramki z `iframe_target` |
| `wait_for_load` | `wait_for_load(timeout=15.0)` | czeka na `document.readyState == 'complete'` |
| `wait_for_element` | `wait_for_element(selector, timeout=10.0, visible=False)` | sonduje `querySelector`; `visible=True` wymaga widoczności |
| `wait_for_network_idle` | `wait_for_network_idle(timeout=10.0, idle_ms=500)` | ciszy w sieci przez `idle_ms` |
| `wait` | `wait(seconds=1.0)` | stałe opóźnienie; używaj tylko, gdy nie ma warunku do sprawdzenia |
| `http_get` | `http_get(url, headers=None, timeout=20.0)` | zwykłe żądanie HTTP bez przeglądarki, do stron statycznych i API |
| `drain_events` | `drain_events()` | zdarzenia zebrane przez demona |
| `capture_screenshot` | `capture_screenshot(path=None, full=False, max_dim=None)` | PNG widoku; `full=True` całej strony; `max_dim` zmniejsza zrzut z wyświetlacza 2× |

## Działanie

| Pomocnik | Sygnatura | Uwagi |
|---|---|---|
| `click_at_xy` | `click_at_xy(x, y, button='left', clicks=1)` | współrzędne w pikselach widoku; przechodzi przez ramki i shadow DOM |
| `fill_input` | `fill_input(selector, text, clear_first=True, timeout=0.0)` | wpisuje tekst tak, by zauważyły go frameworki (React, Vue) |
| `type_text` | `type_text(text)` | wpisuje znaki w aktywny element |
| `press_key` | `press_key(key, modifiers=0)` | `modifiers`: 1 Alt, 2 Ctrl, 4 Meta, 8 Shift |
| `dispatch_key` | `dispatch_key(selector, key='Enter', event='keypress')` | zdarzenie klawiatury na elemencie |
| `scroll` | `scroll(x, y, dy=-300, dx=0)` | koło myszy w punkcie; wymaga aktywnej karty |
| `upload_file` | `upload_file(selector, path)` | ustawia plik w polu `input[type=file]` (ścieżka bezwzględna) |
| `iframe_target` | `iframe_target(url_substr)` | cel ramki z innej witryny, do `js(..., target_id=...)` |
| `cdp` | `cdp(method, session_id=None, _response_timeout=5.0, **params)` | surowa metoda DevTools Protocol, np. `cdp('Page.navigate', url=...)` |

## Wzorce pracy z kartami

- Jedna karta robocza na zadanie. Przed `new_tab` sprawdź `current_tab()` i `list_tabs(include_chrome=False)`; nie zamykaj kart, których nie otworzyłeś.
- Demon zapamiętuje podłączoną kartę między wywołaniami CLI, więc drugi plik kroków zaczyna od `current_tab()`, nie od `new_tab`.
- W trybie bez okna po `new_tab` wywołaj `activate_tab(current_tab())`; bez tego `scroll` kończy się po 5 s błędem, a `capture_screenshot` po 60 s (zmierzone).
- Zakończenie kroku sprawdzaj skutkiem: `js(...)` na tekście lub atrybucie, adres w `page_info()`, obecność elementu. Brak wyjątku nie oznacza, że kliknięcie zadziałało.
- Wartości z `js` są serializowane do Pythona; element DOM zwrócisz tylko jako dane (tekst, współrzędne), nie jako uchwyt.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `browser-use` · danaco-id-1064 · plik `references/pomocniki.md`
