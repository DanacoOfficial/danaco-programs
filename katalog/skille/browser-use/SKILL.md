---
name: browser-use
description: "browser-use wykonuje kod Pythona ze standardowego wejścia w działającym Chrome przez DevTools Protocol, z gotowymi pomocnikami (new_tab, js, fill_input, click_at_xy, wait_for_element, capture_screenshot, cdp): klikanie, formularze, odczyt strony po JavaScript, drzewo dostępności, zrzuty, wiele kart. Demon łączy się z przeglądarką pod BU_CDP_URL, a sam CLI nie potrzebuje klucza API modelu, bo kroki pisze agent. Paczka daje start Chrome bez okna, uruchamianie plików z własnym demonem i jego zamknięciem, listę kontrolek strony ze współrzędnymi oraz pułapki (karta w tle nie renderuje, znacznik w tytule). Używaj zawsze, gdy strona wymaga klikania, logowania, wypełniania formularza albo JavaScriptu, a curl nie wystarcza, także gdy nikt nie wymienia browser-use. Jednorazowy zrzut to shot-scraper, powtarzalne testy to playwright, agent MCP to playwright-mcp."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1064
  program: browser-use
  dziedzina: web
  plik: SKILL.md
  wersja-programu: "0.13"
---

# browser-use

`browser-use` to wiersz poleceń (CLI 0.1.13, biblioteka browser-use 0.13), który czyta kod Pythona ze standardowego wejścia i wykonuje go z gotowymi pomocnikami w przeglądarce podłączonej przez DevTools Protocol. Demon uruchamia się sam przy pierwszym wywołaniu, zostaje w tle i trzyma połączenie z Chrome między wywołaniami, więc kolejne wywołania działają na tej samej karcie. Model językowy nie jest potrzebny: kroki pisze agent, który czyta ten skill.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/browser-use` (nakładka na środowisko `python-automatyzacja`) |
| przeglądarka | sam Chrome nie jest uruchamiany; podajesz go przez `BU_CDP_URL=http://127.0.0.1:PORT`, np. z `scripts/chrome.sh start PORT` |
| stan demona | `$XDG_STATE_HOME/browser-harness/runtime` (gniazdo `bu-NAZWA.sock`), konto, nie `~` |
| wywołanie | ok. 1 s na krok z rozgrzanym demonem |
| sprawdzanie wersji w sieci | wyłączone nakładką (`BH_UPDATE_CHECK=0`) |
| klucz API | tylko dla chmury Browser Use i biblioteki agenta; CLI działa bez niego |

## Przepływ pracy

1. **Przeglądarka**: `URL=$(sh $SKILL_DIR/scripts/chrome.sh start 20913)`; zamknięcie `sh $SKILL_DIR/scripts/chrome.sh stop 20913`. Port wybieraj powyżej 20000.
2. **Demon z własną nazwą**: zawsze ustaw `BU_NAME=krótka-nazwa-zadania`, aby nie przejąć cudzego demona i tabów. Wygodny wrapper: `scripts/uruchom.sh PORT NAZWA plik.py` ustawia `BU_NAME`, `BU_CDP_URL`, `BH_TAB_MARKER=0`, wykonuje plik i na końcu zatrzymuje demona.
3. **Pierwszy krok zadania**: `new_tab(url)`, potem `activate_tab(current_tab())` i `wait_for_load()`. Kolejne wywołania w tym samym demonie nie otwierają karty od nowa; sprawdzaj `current_tab()`.
4. **Znajdź element**: `scripts/kontrolki.py` wypisuje role, nazwy i środki kontrolek z drzewa dostępności; dopiero gdy elementu tam nie ma, czytaj HTML przez `js(...)`.
5. **Działaj i potwierdzaj**: `fill_input(selektor, tekst)`, `click_at_xy(x, y)`, potem `wait_for_element(...)` albo `js(...)` sprawdzające skutek, nie sam brak błędu.
6. **Zakończ**: `browser-use --reload` (z tym samym `BU_NAME`) zatrzymuje demona, `chrome.sh stop` zamyka przeglądarkę.

Pomocniki, ich sygnatury i wzorce: `references/pomocniki.md`. Drzewo dostępności, formularze, ramki i pułapki trafiające agenta: `references/formularze-i-dostepnosc.md`. Demon, nazwy, diagnoza i nagrywanie: `references/demon-i-diagnoza.md`.

## Przepisy

### Podłączenie i odczyt strony

```bash przepis
cp "$SKILL_DIR"/assets/formularz-zamowienia.html .
python3 -m http.server 20914 --bind 127.0.0.1 > /dev/null 2>&1 &
SERWER=$!
sh "$SKILL_DIR/scripts/chrome.sh" start 20915 > /dev/null
trap 'sh "$SKILL_DIR/scripts/chrome.sh" stop 20915 > /dev/null; kill $SERWER 2>/dev/null || true' EXIT
cat > krok.py <<'PY'
new_tab("http://127.0.0.1:20914/formularz-zamowienia.html")
activate_tab(current_tab())
wait_for_load()
info = page_info()
print(info["title"], info["url"].rsplit("/", 1)[-1])
print(js("document.querySelectorAll('input, select').length"))
PY
sh "$SKILL_DIR/scripts/uruchom.sh" 20915 przepis-odczyt krok.py
# oczekiwane: Zamówienie próbki formularz-zamowienia.html
# oczekiwane: 3
```

### Formularz: wpisanie, wybór, kliknięcie, potwierdzenie skutku

```bash przepis
cp "$SKILL_DIR"/assets/formularz-zamowienia.html .
python3 -m http.server 20916 --bind 127.0.0.1 > /dev/null 2>&1 &
SERWER=$!
sh "$SKILL_DIR/scripts/chrome.sh" start 20917 > /dev/null
trap 'sh "$SKILL_DIR/scripts/chrome.sh" stop 20917 > /dev/null; kill $SERWER 2>/dev/null || true' EXIT
cat > krok.py <<'PY'
new_tab("http://127.0.0.1:20916/formularz-zamowienia.html")
activate_tab(current_tab())
wait_for_load()
fill_input("#imie", "Zażółć Gęślą")
fill_input("#ilosc", "3")
js("const s = document.querySelector('#dostawa'); s.value = 'paczkomat'; s.dispatchEvent(new Event('change', {bubbles: true}))")
x, y = js("(() => { const b = document.querySelector('#wyslij').getBoundingClientRect(); return [b.x + b.width / 2, b.y + b.height / 2]; })()")
click_at_xy(x, y)
wait_for_element("#wynik:not(:empty)", timeout=5)
print(js("document.querySelector('#wynik').textContent"))
PY
sh "$SKILL_DIR/scripts/uruchom.sh" 20917 przepis-formularz krok.py
# oczekiwane: Dziękujemy, Zażółć Gęślą – 3 szt., paczkomat
```

### Kontrolki z drzewa dostępności

```bash przepis
cp "$SKILL_DIR"/assets/formularz-zamowienia.html .
python3 -m http.server 20918 --bind 127.0.0.1 > /dev/null 2>&1 &
SERWER=$!
sh "$SKILL_DIR/scripts/chrome.sh" start 20919 > /dev/null
trap 'sh "$SKILL_DIR/scripts/chrome.sh" stop 20919 > /dev/null; kill $SERWER 2>/dev/null || true' EXIT
cat > krok.py <<PY
new_tab("http://127.0.0.1:20918/formularz-zamowienia.html")
activate_tab(current_tab())
wait_for_load()
exec(open("$SKILL_DIR/scripts/kontrolki.py").read())
PY
sh "$SKILL_DIR/scripts/uruchom.sh" 20919 przepis-kontrolki krok.py
# oczekiwane: textbox	Imię i nazwisko
# oczekiwane: combobox	Dostawa
# oczekiwane: button	Wyślij zamówienie
```

### Zrzut ekranu karty i zamknięcie demona

```bash przepis
cp "$SKILL_DIR"/assets/formularz-zamowienia.html .
python3 -m http.server 20920 --bind 127.0.0.1 > /dev/null 2>&1 &
SERWER=$!
sh "$SKILL_DIR/scripts/chrome.sh" start 20921 > /dev/null
trap 'sh "$SKILL_DIR/scripts/chrome.sh" stop 20921 > /dev/null; kill $SERWER 2>/dev/null || true' EXIT
cat > krok.py <<PY
new_tab("http://127.0.0.1:20920/formularz-zamowienia.html")
activate_tab(current_tab())
wait_for_load()
capture_screenshot("$PWD/zrzut.png")
print("zrzut zapisany")
PY
sh "$SKILL_DIR/scripts/uruchom.sh" 20921 przepis-zrzut krok.py
python3 -c 'import struct; print("png", *struct.unpack(">II", open("zrzut.png", "rb").read(24)[16:24]))'
ls "$XDG_STATE_HOME/browser-harness/runtime" | grep -c przepis-zrzut || true
# oczekiwane: zrzut zapisany
# oczekiwane: png 780 437
# oczekiwane: 0
```

Po `uruchom.sh` nie zostaje gniazdo demona o tej nazwie.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `scroll` kończy się `timed out after 5s`, zrzut wisi 60 s i daje `RuntimeError` | karta otwarta przez `new_tab` jest w tle, a Chrome bez okna nie renderuje kart w tle | `activate_tab(current_tab())` zaraz po `new_tab`; po przełączeniu na inną kartę powtórz |
| tytuł zaczyna się od emoji konia | demon oznacza sterowaną kartę w `document.title` | nie bierz tytułu do raportu bez korekty; `BH_TAB_MARKER=0` przed startem demona wyłącza znacznik (robi to `uruchom.sh`) |
| polecenie nie znajduje przeglądarki | brak `BU_CDP_URL` albo zły port | `curl http://127.0.0.1:PORT/json/version`; zawsze przekazuj `BU_CDP_URL` |
| zmiany w jednym zadaniu psują drugie | wspólny demon `default` i wspólne karty | własne `BU_NAME` na zadanie |
| dwie karty tego samego adresu | `new_tab` w każdym wywołaniu | `list_tabs()`, `switch_tab()` albo sprawdź `current_tab()` |
| heredoc z `$PWD` nie podstawia ścieżki | `<<'PY'` w cudzysłowach wyłącza podstawienia | użyj `<<PY` bez cudzysłowów albo ścieżki bezwzględnej |
| po zadaniu zostaje proces demona | brak `--reload` | `BU_NAME=nazwa browser-use --reload`, a Chrome zamknij `chrome.sh stop` |

## Pliki paczki

- `references/pomocniki.md` — sygnatury wszystkich pomocników z uwagami o użyciu i wzorce kart; sięgnij, gdy piszesz kroki.
- `references/formularze-i-dostepnosc.md` — wybór elementu przez drzewo dostępności, formularze, czekanie na stan, ramki, pobieranie i wgrywanie plików; sięgnij przy strukturze strony poza prostym formularzem.
- `references/demon-i-diagnoza.md` — nazwy demonów, `--doctor`, zamykanie, nagrywanie, chmura Browser Use; sięgnij, gdy coś nie łączy się albo zostaje w tle.
- `scripts/chrome.sh` — start i stop Chrome bez okna na wskazanym porcie.
- `scripts/uruchom.sh` — wykonanie pliku kroków we własnym demonie z zamknięciem demona po pracy.
- `scripts/kontrolki.py` — lista kontrolek strony ze środkami do `click_at_xy`.
- `assets/formularz-zamowienia.html` — strona z formularzem do prób i wzorców kroków.
- `assets/ramka-i-plik.html` i `assets/ramka-wnetrze.html` — strona z ramką i polem pliku do prób ramek (też z innej witryny) oraz wgrywania.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `browser-use` · danaco-id-1064 · plik `SKILL.md`
