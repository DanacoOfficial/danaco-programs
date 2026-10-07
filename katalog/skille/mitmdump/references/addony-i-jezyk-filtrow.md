---
skill: mitmdump
danaco-id: danaco-id-0071
program: mitmdump
plik: references/addony-i-jezyk-filtrow.md
temat: "Addony Pythona: hooki i wzorce, język filtrów, wiele addonów w jednym wywołaniu, eksport przepływów do tekstu"
---

# Addony Pythona i język filtrów

## Kiedy czytać ten plik

Czytaj go, gdy zadania nie da się zrealizować opcjami wiersza poleceń (`--map-local`, `--modify-headers`),
gdy trzeba napisać addon (`-s addon.py`) do awarii, opóźnień, zapisu treści lub statystyk, gdy filtr
przepływów ma być złożony albo gdy trzeba udostępnić nagranie jako zwykły tekst.

## Hooki addonu

Addon to moduł Pythona z funkcjami o zastrzeżonych nazwach. `mitmdump` wywołuje je w odpowiednim momencie
życia przepływu:

| Hook | Kiedy jest wywoływany |
|---|---|
| `request(flow)` | żądanie odebrane od klienta, przed wysłaniem do serwera; zmiana tutaj zmienia to, co dostanie serwer |
| `response(flow)` | odpowiedź odebrana od serwera, przed wysłaniem do klienta |
| `error(flow)` | błąd połączenia, na przykład serwer nieosiągalny |
| `load(loader)` | inicjalizacja addonu i rejestracja własnych opcji |
| `running()` | pośrednik w pełni uruchomiony |
| `done()` | zamknięcie pośrednika, sprzątanie zasobów addonu |
| `websocket_message(flow)` | wiadomość WebSocket; osobny hook, nie `request` ani `response` |

Hooki `request`, `response` i `error` mogą być `async`. W hooku `request` przypisanie
`flow.response = http.Response.make(...)` odpowiada klientowi bez kontaktu z celem.

## Wzorce addonów

### Blokada domeny

```python
from mitmproxy import http

def request(flow: http.HTTPFlow):
    if "zablokowana-domena.pl" in flow.request.pretty_host:
        flow.response = http.Response.make(403, b"Zablokowane przez addon testowy")
```

### Zapis treści żądań POST (audyt wysyłanych danych)

```python
def request(flow):
    if flow.request.method == "POST":
        with open(f"posty/{flow.id}.json", "wb") as plik:
            plik.write(flow.request.content or b"")
```

Katalog `posty` utwórz wcześniej. Pliki zawierają dane z żądań, więc traktuj je jak wrażliwe.

### Podmiana treści odpowiedzi

```python
import json

def response(flow):
    if "/api/dane" in flow.request.path and flow.response.status_code == 200:
        dane = json.loads(flow.response.content)
        dane["flaga_testowa"] = True
        flow.response.content = json.dumps(dane).encode()
```

### Statystyki czasu odpowiedzi

```python
czasy = {}

def response(flow):
    czas = flow.response.timestamp_end - flow.request.timestamp_start
    czasy.setdefault(flow.request.path, []).append(czas)

def done():
    for sciezka, lista in czasy.items():
        print(f"{sciezka}: srednio {sum(lista) / len(lista):.3f}s ({len(lista)} zadan)")
```

### Awarie i opóźnienia

Gotowy addon leży w `scripts/awarie.py`: ścieżki zaczynające się od `/awaria` dostają odpowiedź 503 z
nagłówkiem `Retry-After: 5`, a ścieżki od `/wolno` są opóźniane o 2 s przez `asyncio.sleep`, bez
blokowania innych połączeń.

### Maskowanie sekretów

Gotowy addon leży w `scripts/maskuj.py`. Używaj go offline na kopii nagrania. Addon włączony na żywo
zmieniłby również odpowiedzi widziane przez klienta.

## Wiele addonów w jednym wywołaniu

```bash
mitmdump -s addon1.py -s addon2.py --listen-port 10050
```

Flagę `-s` można powtórzyć. Addony wykonują się w kolejności podania, osobno dla każdego hooka. Gdy
jeden addon zależy od zmian drugiego, kolejność flag ma znaczenie, tak jak kolejność warstw
pośrednich we frameworku webowym. Własne opcje addonu rejestrujesz w hooku `load(loader)` i ustawiasz
przez `--set nazwa=wartość`.

## Język filtrów

Filtr podajesz jako ostatni argument pozycyjny. Flagi `--filter` i `--view-filter` nie istnieją w tej
wersji, mimo podpowiedzi w komunikacie błędu.

| Operator | Dopasowuje |
|---|---|
| `~u wzorzec` | adres URL (wyrażenie regularne) |
| `~d domena` | domena docelowa |
| `~m metoda` | metoda HTTP |
| `~c kod` | kod odpowiedzi |
| `~h`, `~hq`, `~hs` | nagłówki: wszystkie, żądania, odpowiedzi |
| `~b`, `~bq`, `~bs` | treść: wszystkie, żądania, odpowiedzi |
| `~t wzorzec` | typ treści |
| `~q` | żądanie bez odpowiedzi |
| `~s` | odpowiedź |
| `~a` | zasób |
| `~e` | błąd |
| `~all` | wszystkie przepływy |

Łączenie: `&` (i), `|` (lub), `!` (negacja), nawiasy do grupowania.

```text
"~m POST & ~c 500"
"~u api/klienci & ~m GET | ~u api/produkty & ~m GET"
```

## Eksport przepływów do tekstu

Plik `.flow` jest formatem binarnym mitmproxy. Do udostępnienia treści bez zainstalowanego narzędzia
przekieruj czytelne wyjście do pliku tekstowego:

```bash
mitmdump -nr przechwycone.flow --set flow_detail=1 > tekst.log
```

Przed przekazaniem tekstu zamaskuj sekrety (rozdział o maskowaniu w `SKILL.md`).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `mitmdump` · danaco-id-0071 · plik `references/addony-i-jezyk-filtrow.md`
