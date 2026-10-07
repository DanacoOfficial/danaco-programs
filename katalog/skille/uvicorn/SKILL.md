---
name: uvicorn
description: "Serwer ASGI uvicorn 0.53 ze środowiska semgrep (Starlette 1.6, bez FastAPI): uruchamia aplikacje Pythona z opcjami --reload i --workers na 127.0.0.1. Sięgaj po uvicorn przy „szybki podgląd aplikacji Starlette albo czystego ASGI”, „serwer ASGI z przeładowaniem po zmianie”, „test aplikacji ASGI bez dodatkowych zależności”, „dlaczego usługa async zwalnia”, „ile procesów serwera”. Działa tylko z bibliotekami tego środowiska: projekt FastAPI albo z własnymi zależnościami uruchamiaj przez uv run uvicorn w jego venv, aplikacje WSGI (Django) przez gunicorn albo granian."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program uvicorn: BSD-3-Clause"
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-devops, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0359
  program: uvicorn
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "0.53.0"
---

# uvicorn — serwer ASGI dla aplikacji Pythona

## 1. Do czego służy i kiedy go użyć

`uvicorn` uruchamia aplikację ASGI, czyli asynchroniczną aplikację Pythona (Starlette, FastAPI albo gołe ASGI), jako serwer HTTP. Wszystkie żądania jednego procesu obsługuje jedna pętla zdarzeń, co decyduje o jego zachowaniu pod obciążeniem (`references/serwer-i-petla-zdarzen.md`). Wersja z `PATH` to `uvicorn` 0.53.0 ze środowiska `semgrep`; to polecenie przyszło jako zależność tego środowiska, a nie jako celowa instalacja serwera, i może zniknąć przy jego przebudowie. Dla projektów właściwy jest `uvicorn` z ich własnego venv.

Używaj `uvicorn` z `PATH`, gdy:

- chcesz szybko obejrzeć aplikację Starlette albo czyste ASGI;
- potrzebujesz serwera ASGI na `127.0.0.1` z przeładowaniem po zmianie plików (`--reload`);
- testujesz aplikację ASGI bez dodatkowych zależności;
- badasz, dlaczego usługa `async` zwalnia, albo dobierasz liczbę procesów (`--workers`).

## 2. Kiedy inny program

| Zadanie | Narzędzie | Uwaga |
|---|---|---|
| Aplikacja z własnymi zależnościami (FastAPI, SQLAlchemy) | `uv run uvicorn` w venv projektu | `uvicorn` z `PATH` nie widzi bibliotek projektu |
| Aplikacja WSGI (Django, Flask) | `gunicorn` albo `granian` | `uvicorn` jest serwerem ASGI |
| Produkcyjny serwer WWW przed aplikacją | `caddy` | `uvicorn` stawiaj za nim na `127.0.0.1` |
| Ślady OpenTelemetry aplikacji bez zmian w kodzie | `opentelemetry-instrument` | działa tylko z interpreterem środowiska `semgrep` |
| Test obciążeniowy z rozbudowanym scenariuszem | `k6`, `locust` | osobne skille |
| Trwała usługa pod nadzorem systemu | systemd | poza zakresem tej paczki |

## 3. Instalacja i ścieżki na serwerze

| Co | Wartość |
|---|---|
| Polecenie w `PATH` | `/danaco/programy/bin/uvicorn` |
| Środowisko, z którego pochodzi | `/danaco/programy/bezpieczenstwo/semgrep/srodowisko` (Starlette 1.6, `httpx`, bez FastAPI) |
| Interpreter tego środowiska | `/danaco/programy/bezpieczenstwo/semgrep/srodowisko/bin/python` |
| Wersja | 0.53.0 (`uvicorn --version`) |
| Opis w rejestrze | `danaco-id-0359`, dział `devops` |

Uvicorn działa wyłącznie na danaco-nexus: bezpośrednio po nazwie w Bash albo przez narzędzie `uruchom` serwera MCP `danaco-devops`. Aplikacja ładowana przez `uvicorn` z `PATH` może używać tylko bibliotek środowiska `semgrep`; import `fastapi` albo `sqlalchemy` kończy się błędem importu.

## 4. Składnia i najważniejsze opcje

```
uvicorn MODUŁ:ZMIENNA [opcje]
uvicorn aplikacja:app --host 127.0.0.1 --port 20815 --reload
```

`MODUŁ:ZMIENNA` to nazwa modułu Pythona w bieżącym katalogu i nazwa obiektu aplikacji w nim (`aplikacja:app` ładuje obiekt `app` z pliku `aplikacja.py`). Opcje używane w tej paczce:

| Opcja | Znaczenie |
|---|---|
| `--host 127.0.0.1` | nasłuch tylko na lokalnym interfejsie; zawsze podawaj jawnie |
| `--port N` | port; domyślny 8000 bywa zajęty, używaj portów powyżej 20000 |
| `--reload` | przeładowanie po zmianie plików; obserwuje cały katalog roboczy |
| `--reload-dir KATALOG` | zawęża obserwację do wskazanego katalogu |
| `--workers N` | liczba procesów; skaluje obliczenia CPU, nie naprawia blokowania pętli |
| `--log-level warning` | mniej komunikatów w logu |
| `--proxy-headers` z `--forwarded-allow-ips 127.0.0.1` | zaufanie nagłówkom proxy (praca za `caddy`) |
| `--timeout-graceful-shutdown 10` | czas na dokończenie żądań przy zatrzymaniu |
| `--limit-concurrency N` | odrzuca nadmiar żądań kodem 503 zamiast kolejkować bez końca |
| `--version` | wypisuje wersję |

Pełny opis zastosowań opcji, dyscyplina startu i zatrzymania oraz praca za serwerem WWW: `references/opcje-i-uruchamianie.md`.

## 5. Zasada pracy z serwerem w skrypcie

Serwer próbny uruchamiaj efemerycznie: nasłuch tylko na `127.0.0.1`, port jawnie, czekanie na gotowość pętlą (nie stałym `sleep`), zatrzymanie po numerze procesu i sprawdzenie, że port jest wolny. Pętlę czekającą zapewnia skrypt `$SKILL_DIR/scripts/czekaj-na-gotowosc.sh PORT [SCIEZKA] [LICZBA_PROB]` (domyślnie ścieżka `/zdrowie`, 80 prób co 0,1 s).

```bash
uvicorn aplikacja:app --host 127.0.0.1 --port 20815 --log-level warning &
P=$!
bash "$SKILL_DIR/scripts/czekaj-na-gotowosc.sh" 20815 || { echo "nie wstał"; kill $P; }
kill $P; wait $P 2>/dev/null
ss -ltn | grep -c :20815
```

Ostatni wiersz powinien wypisać 0. Nie zabijaj procesów przez `pkill -f` ani `pgrep -f` ze wzorcem z wiersza poleceń: wzorzec trafia też we własną powłokę (sprawdzono: przerwało bieżące polecenie kodem 144).

## 6. Przepisy

Przepisy uruchamiają się w pustym katalogu. Aplikacje przykładowe pochodzą z `$SKILL_DIR/scripts` i są kopiowane do bieżącego katalogu, bo `uvicorn` ładuje moduły z katalogu, w którym go uruchomiono.

### 6.1. Minimalna aplikacja ASGI i zwolnienie portu

```bash przepis
# limit: 120
cp "$SKILL_DIR/scripts/minimalna.py" .
uvicorn minimalna:app --host 127.0.0.1 --port 20815 --log-level warning &
P=$!
bash "$SKILL_DIR/scripts/czekaj-na-gotowosc.sh" 20815 /
curl -s http://127.0.0.1:20815/
echo
kill $P; wait $P 2>/dev/null
ss -ltn | grep -c :20815 || true
# oczekiwane: asgi-ok
```

Aplikacja z pliku `minimalna.py` odpowiada tekstem `asgi-ok` na każde żądanie. Ostatni wiersz wypisuje liczbę nasłuchujących gniazd na porcie 20815 po zatrzymaniu serwera, czyli 0.

### 6.2. Aplikacja Starlette z kilkoma endpointami

```bash przepis
# limit: 120
cp "$SKILL_DIR/scripts/aplikacja.py" .
uvicorn aplikacja:app --host 127.0.0.1 --port 20816 --log-level warning &
P=$!
bash "$SKILL_DIR/scripts/czekaj-na-gotowosc.sh" 20816
curl -s http://127.0.0.1:20816/zdrowie; echo
curl -s http://127.0.0.1:20816/sync; echo
curl -s http://127.0.0.1:20816/cpu; echo
kill $P; wait $P 2>/dev/null
# oczekiwane: "status":"ok"
# oczekiwane: "t":0.2
# oczekiwane: 1999999000000
```

Endpoint `/sync` to zwykła funkcja uruchamiana w puli wątków, `/cpu` liczy sumę liczb od 0 do 1 999 999 w pętli.

### 6.3. Blokowanie pętli zdarzeń pod obciążeniem

```bash przepis
# limit: 180
cp "$SKILL_DIR/scripts/aplikacja.py" "$SKILL_DIR/scripts/obciazenie.js" .
uvicorn aplikacja:app --host 127.0.0.1 --port 20817 --log-level warning &
P=$!
bash "$SKILL_DIR/scripts/czekaj-na-gotowosc.sh" 20817
dobre=$(PORT=20817 SCIEZKA=/async k6 run -q obciazenie.js 2>&1 | awk '/http_reqs/ {print $2; exit}')
zle=$(PORT=20817 SCIEZKA=/blok k6 run -q obciazenie.js 2>&1 | awk '/http_reqs/ {print $2; exit}')
kill $P; wait $P 2>/dev/null
[ "$dobre" -gt "$((zle * 5))" ] && echo "async-wielokrotnie-szybszy"
# oczekiwane: async-wielokrotnie-szybszy
```

Przy 20 równoległych użytkownikach przez 5 s endpoint z `await asyncio.sleep` obsłużył około 99 żądań na sekundę, a ten z blokującym `time.sleep` w `async def` około 5 (tabela w `references/serwer-i-petla-zdarzen.md`).

### 6.4. Kilka procesów

```bash przepis
# limit: 120
cp "$SKILL_DIR/scripts/aplikacja.py" .
uvicorn aplikacja:app --host 127.0.0.1 --port 20818 --workers 4 --log-level warning &
P=$!
bash "$SKILL_DIR/scripts/czekaj-na-gotowosc.sh" 20818
curl -s http://127.0.0.1:20818/zdrowie; echo
kill $P; wait $P 2>/dev/null
# oczekiwane: "status":"ok"
```

Opcja `--workers` wymaga podania aplikacji jako napisu `moduł:zmienna`, tak jak w przepisie; każdy proces ładuje moduł osobno i ma własną pamięć.

### 6.5. Wersja

```bash przepis
uvicorn --version
# oczekiwane: 0.53
```

### 6.6. Przeładowanie po zmianie pliku

```bash przepis-bez-uruchomienia
# powód: zależy od czasu wykrycia zmiany przez obserwatora plików i od obciążenia serwera
cp "$SKILL_DIR/scripts/minimalna.py" .
uvicorn minimalna:app --host 127.0.0.1 --port 20819 --reload --log-level warning &
P=$!
bash "$SKILL_DIR/scripts/czekaj-na-gotowosc.sh" 20819 /
sed -i 's/asgi-ok/po-zmianie/' minimalna.py
sleep 3
curl -s http://127.0.0.1:20819/
kill $P; wait $P 2>/dev/null
```

## 7. Najczęstsze pułapki

Pełna tabela jest w `references/pulapki-i-weryfikacja.md`. Najważniejsze:

- `uvicorn` z `PATH` nie widzi bibliotek projektu; aplikację z własnymi zależnościami uruchamiaj przez `uv run uvicorn` w venv projektu.
- Port 8000 bywa zajęty przez inne projekty: podawaj `--port` powyżej 20000 i `--host 127.0.0.1`.
- `--reload` obserwuje cały katalog roboczy; w dużym projekcie ogranicz go przez `--reload-dir`.
- Jedno blokujące wywołanie w `async def` dzieli przepustowość przez około 20; dodanie procesów tylko to maskuje.

## 8. Weryfikacja wyniku

Serwer jest sprawny, gdy odpowiedź kontrolna zwraca 200 w mniej niż 3 s od startu, a po zatrzymaniu port jest wolny. Pod obciążeniem sprawdź, że odsetek błędów wynosi 0 i że mediana czasu odpowiedzi nie jest wielokrotnie większa od czasu pracy endpointu. Szczegółowe kryteria i polecenia: `references/pulapki-i-weryfikacja.md`.

## 9. Licencja programu

`uvicorn` jest udostępniany na licencji BSD-3-Clause. Pozwala ona na dowolne użycie, także komercyjne, modyfikację i redystrybucję, pod warunkiem zachowania noty o prawach autorskich i bez używania nazwy autorów do promocji pochodnych produktów bez zgody. Licencja dotyczy programu, nie aplikacji, które nim uruchamiasz. Biblioteki środowiska `semgrep` (na przykład Starlette) mają własne licencje.

## 10. Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| `references/serwer-i-petla-zdarzen.md` | gdy usługa `async` zwalnia, gdy dobierasz liczbę procesów albo planujesz pomiar wydajności |
| `references/opcje-i-uruchamianie.md` | gdy uruchamiasz serwer w skrypcie, za `caddy`, z przeładowaniem albo pod limitami, i gdy wybierasz między `uvicorn` z `PATH` a `uv run uvicorn` |
| `references/pulapki-i-weryfikacja.md` | gdy coś nie działa (objaw, przyczyna, naprawa) i przed oddaniem wyniku |
| `scripts/czekaj-na-gotowosc.sh` | gdy skrypt ma poczekać, aż serwer odpowie na wskazanej ścieżce |
| `scripts/minimalna.py` | gdy potrzebna jest najmniejsza działająca aplikacja ASGI do próby |
| `scripts/aplikacja.py` | gdy potrzebna jest aplikacja Starlette z endpointami asynchronicznym, blokującym, w puli wątków i obciążającym CPU |
| `scripts/obciazenie.js` | gdy chcesz obciążyć endpoint przez `k6` (zmienne `PORT` i `SCIEZKA`) |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `uvicorn` · danaco-id-0359 · plik `SKILL.md`
