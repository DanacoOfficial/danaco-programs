---
skill: browser-use
danaco-id: danaco-id-1064
program: browser-use
plik: references/demon-i-diagnoza.md
temat: "Demon browser-use: nazwy, połączenie z przeglądarką, diagnoza, zamykanie, nagrywanie i chmura"
---

# Demon i diagnoza

## Kiedy czytać ten plik

Gdy `browser-use` nie łączy się z przeglądarką, po zadaniu zostają procesy, dwa zadania wchodzą sobie w drogę albo potrzebujesz nagrania przebiegu.

## Model działania

`browser-use` uruchamia demona (proces w tle) przy pierwszym wywołaniu, a każde kolejne wywołanie CLI łączy się z nim przez gniazdo Unix w `$XDG_STATE_HOME/browser-harness/runtime` (`bu-NAZWA.sock`, `bu-NAZWA.pid`). Demon trzyma połączenie CDP z przeglądarką i pamięta podłączoną kartę, dzięki czemu stan przetrwa między wywołaniami.

| Zmienna | Znaczenie |
|---|---|
| `BU_NAME` | nazwa demona; bez niej jest to `default`, wspólny dla wszystkich zadań konta |
| `BU_CDP_URL` | adres HTTP DevTools przeglądarki (`http://127.0.0.1:PORT`); demon sam wyznacza WebSocket |
| `BU_CDP_WS` | adres WebSocket wprost, gdy `BU_CDP_URL` nie wystarcza |
| `BH_TAB_MARKER=0` | wyłącza dopisywanie emoji do tytułu sterowanej karty (ustaw przed startem demona) |
| `BH_RECORD=1` lub `0` | włącza albo wyłącza nagrywanie dla jednego procesu |
| `BH_DOMAIN_SKILLS=1` | włącza dodatkowe wskazówki dla konkretnych witryn (domyślnie wyłączone) |

Nakładka serwera ustawia katalog stanu na koncie, wyłącza sprawdzanie nowej wersji w sieci i wskazuje lokalne `chromedriver`, `geckodriver` i Firefoksa.

## Diagnoza

1. `curl -s http://127.0.0.1:PORT/json/version` — czy przeglądarka odpowiada.
2. `BU_NAME=nazwa BU_CDP_URL=http://127.0.0.1:PORT browser-use --doctor` — raport: platforma, wersja, `chrome running`, `daemon alive`, aktywne połączenia i aktywna strona. Brak klucza chmury jest oznaczony `FAIL`, ale to pole opcjonalne.
3. Demon z nieaktualnym kodem albo zawieszony: `BU_NAME=nazwa browser-use --reload` zatrzymuje go, a następne wywołanie startuje świeżego.
4. Bez `BU_CDP_URL` narzędzie szuka lokalnego Chrome zamiast przeglądarki z `scripts/chrome.sh`; zawsze przekazuj jej adres.

## Zamykanie po pracy

W jednym skrypcie: `uruchom.sh` zatrzymuje demona po wykonaniu pliku, a `chrome.sh stop PORT` zamyka przeglądarkę i usuwa profil. Przy własnym przebiegu użyj `trap`: `trap 'BU_NAME=nazwa browser-use --reload; sh chrome.sh stop PORT' EXIT`. Pliki gniazd demona `default` mogą pozostać po cudzym zadaniu; ich nie usuwaj.

## Nagrywanie

`browser-use recordings` pokazuje stan nagrywania (domyślnie wyłączone). `recordings enable` włącza zapis działań lokalnie, `recordings --latest` wypisuje katalog ostatniego nagrania. Wewnątrz kroków `start_recording(nazwa, title=...)` i `stop_recording()` obejmują wybrany fragment; zapamiętaj katalog zwrócony przez `start_recording`. Nagrywaj tylko, gdy zadanie tego wymaga (pokaz, nagranie przebiegu).

## Chmura Browser Use

`browser-use auth login` (albo klucz przez standardowe wejście: `printf '%s' "$KLUCZ" | browser-use auth login --api-key-stdin`) pozwala uruchamiać zdalne przeglądarki: `start_remote_daemon("nazwa")` i potem `BU_NAME=nazwa browser-use`. Zdalna przeglądarka działa i jest rozliczana, dopóki nie wywołasz `stop_remote_daemon(nazwa)`, więc zawsze zatrzymaj ją po pracy. Do prac lokalnych na serwerze chmura nie jest potrzebna. Klucz trzymaj w pliku 600 lub zmiennej środowiska, nigdy w kodzie kroków.

## Komunikaty, które się powtarzają

| Komunikat | Przyczyna | Co zrobić |
|---|---|---|
| `Input.dispatchMouseEvent timed out after 5s waiting for the daemon` | karta w tle w przeglądarce bez okna | `activate_tab(current_tab())` |
| `Page.captureScreenshot timed out after 60s` | jak wyżej | jak wyżej |
| `JavaScript evaluation failed ... Cannot set properties of null` | selektor nie pasuje w tym kontekście (np. element jest w ramce) | `iframe_target` albo `contentDocument` |
| `daemon stopped — will restart fresh on next call` | wynik `--reload` | to oczekiwany komunikat |
| `[FAIL] Browser Use cloud auth — optional` | brak logowania do chmury | pomiń przy pracy lokalnej |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `browser-use` · danaco-id-1064 · plik `references/demon-i-diagnoza.md`
