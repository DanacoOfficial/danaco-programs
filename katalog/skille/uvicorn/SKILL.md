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

## Spis treści

1. Do czego służy i kiedy go użyć
2. Kiedy inny program
3. Instalacja i ścieżki na serwerze
4. Składnia i najważniejsze opcje
5. Zasada pracy z serwerem w skrypcie
6. Przepisy
7. Najczęstsze pułapki
8. Weryfikacja wyniku
9. Licencja programu
10. Procedury krok po kroku
11. Słownik pojęć
12. Najczęstsze pytania
13. Lista kontrolna przed oddaniem
14. Pliki paczki

## 1. Do czego służy i kiedy go użyć

Polecenie `uvicorn` uruchamia aplikację ASGI, czyli asynchroniczną aplikację Pythona, jako serwer HTTP.
Obsługiwane aplikacje: Starlette, FastAPI albo gołe ASGI.

Wszystkie żądania jednego procesu obsługuje jedna pętla zdarzeń.
To decyduje o zachowaniu serwera pod obciążeniem (`references/serwer-i-petla-zdarzen.md`).

Wersja z `PATH` to `uvicorn` 0.53.0 ze środowiska `semgrep`.
To polecenie przyszło jako zależność tego środowiska, a nie jako celowa instalacja serwera.
Może więc zniknąć przy przebudowie środowiska.
Dla projektów właściwy jest `uvicorn` z ich własnego venv.

### Kiedy użyć `uvicorn` z `PATH`

- chcesz szybko obejrzeć aplikację Starlette albo czyste ASGI;
- potrzebujesz serwera ASGI na `127.0.0.1` z przeładowaniem po zmianie plików (`--reload`);
- testujesz aplikację ASGI bez dodatkowych zależności;
- badasz, dlaczego usługa `async` zwalnia;
- dobierasz liczbę procesów (`--workers`).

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
| Polecenie w `PATH` | `/danaco-nexus/danaco-programs/bin/uvicorn` |
| Środowisko, z którego pochodzi | `/danaco-nexus/danaco-programs/bezpieczenstwo/semgrep/srodowisko` (Starlette 1.6, `httpx`, bez FastAPI) |
| Interpreter tego środowiska | `/danaco-nexus/danaco-programs/bezpieczenstwo/semgrep/srodowisko/bin/python` |
| Wersja | 0.53.0 (`uvicorn --version`) |
| Opis w rejestrze | `danaco-id-0359`, dział `devops` |

### Gdzie działa

- Uvicorn działa wyłącznie na danaco-nexus.
- Uruchamiasz go bezpośrednio po nazwie w Bash albo przez narzędzie `uruchom` serwera MCP `danaco-devops`.

### Ograniczenie bibliotek

- Aplikacja ładowana przez `uvicorn` z `PATH` może używać tylko bibliotek środowiska `semgrep`.
- Import `fastapi` albo `sqlalchemy` kończy się błędem importu.
- Aplikację z własnymi zależnościami uruchom przez `uv run uvicorn` w venv projektu.

## 4. Składnia i najważniejsze opcje

```
uvicorn MODUŁ:ZMIENNA [opcje]
uvicorn aplikacja:app --host 127.0.0.1 --port 20815 --reload
```

`MODUŁ:ZMIENNA` to nazwa modułu Pythona w bieżącym katalogu i nazwa obiektu aplikacji w nim.
Zapis `aplikacja:app` ładuje obiekt `app` z pliku `aplikacja.py`.

Opcje używane w tej paczce:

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

Pełny opis zastosowań opcji, dyscyplina startu i zatrzymania oraz praca za serwerem WWW leżą w `references/opcje-i-uruchamianie.md`.

## 5. Zasada pracy z serwerem w skrypcie

Serwer próbny uruchamiaj efemerycznie:

- nasłuch tylko na `127.0.0.1`;
- port podany jawnie;
- czekanie na gotowość pętlą, a nie stałym `sleep`;
- zatrzymanie po numerze procesu;
- sprawdzenie, że port jest wolny.

Pętlę czekającą zapewnia skrypt `$SKILL_DIR/scripts/czekaj-na-gotowosc.sh PORT [SCIEZKA] [LICZBA_PROB]`.
Domyślna ścieżka to `/zdrowie`, a domyślnie wykonuje się 80 prób co 0,1 s.

```bash
uvicorn aplikacja:app --host 127.0.0.1 --port 20815 --log-level warning &
P=$!
bash "$SKILL_DIR/scripts/czekaj-na-gotowosc.sh" 20815 || { echo "nie wstał"; kill $P; }
kill $P; wait $P 2>/dev/null
ss -ltn | grep -c :20815
```

Ostatni wiersz powinien wypisać 0.

Nie zabijaj procesów przez `pkill -f` ani `pgrep -f` ze wzorcem z wiersza poleceń.
Wzorzec trafia też we własną powłokę; sprawdzono, że przerwało to bieżące polecenie kodem 144.

## 6. Przepisy

Przepisy uruchamiają się w pustym katalogu.
Aplikacje przykładowe pochodzą z `$SKILL_DIR/scripts` i są kopiowane do bieżącego katalogu.
Powód: `uvicorn` ładuje moduły z katalogu, w którym go uruchomiono.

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

Aplikacja z pliku `minimalna.py` odpowiada tekstem `asgi-ok` na każde żądanie.
Ostatni wiersz wypisuje liczbę nasłuchujących gniazd na porcie 20815 po zatrzymaniu serwera, czyli 0.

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

Endpoint `/sync` to zwykła funkcja uruchamiana w puli wątków.
Endpoint `/cpu` liczy sumę liczb od 0 do 1 999 999 w pętli.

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

Wynik przy 20 równoległych użytkownikach przez 5 s:

- endpoint z `await asyncio.sleep` obsłużył około 99 żądań na sekundę;
- endpoint z blokującym `time.sleep` w `async def` obsłużył około 5 żądań na sekundę.

Pełna tabela pomiarów leży w `references/serwer-i-petla-zdarzen.md`.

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

Opcja `--workers` wymaga podania aplikacji jako napisu `moduł:zmienna`, tak jak w przepisie.
Każdy proces ładuje moduł osobno i ma własną pamięć.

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

Pełna tabela jest w `references/pulapki-i-weryfikacja.md`.
Najważniejsze:

- `uvicorn` z `PATH` nie widzi bibliotek projektu; aplikację z własnymi zależnościami uruchamiaj przez `uv run uvicorn` w venv projektu.
- Port 8000 bywa zajęty przez inne projekty: podawaj `--port` powyżej 20000 i `--host 127.0.0.1`.
- `--reload` obserwuje cały katalog roboczy; w dużym projekcie ogranicz go przez `--reload-dir`.
- Jedno blokujące wywołanie w `async def` dzieli przepustowość przez około 20; dodanie procesów tylko to maskuje.

### Pętla zdarzeń: cztery zasady

Polecenie `uvicorn` obsługuje wszystkie żądania jednego procesu w jednej pętli zdarzeń.
Wynikają z tego cztery zasady:

1. **`async def` z wywołaniem blokującym zatrzymuje wszystkie żądania.**
   - Blokują pętlę: `time.sleep`, `requests.get`, ciężkie obliczenia, synchroniczny sterownik bazy.
   - Żadne inne żądanie nie jest obsługiwane, dopóki wywołanie się nie skończy.
2. **Zwykła funkcja `def` jako endpoint Starlette lub FastAPI idzie do puli wątków.**
   - Czekanie na I/O w takiej funkcji nie blokuje pętli.
3. **Obliczenia CPU skaluje tylko wiele procesów.**
   - Wątki nie pomagają z powodu blokady GIL.
   - Ciężki endpoint wymaga `--workers N`.
4. **Każdy proces ma osobną pamięć.**
   - Stanu współdzielonego (sesje, liczniki) nie trzymaj w zmiennej globalnej.
   - Każdy proces ma własną kopię.

### Jak rozpoznać blokowanie pętli w wyniku pomiaru

- Objaw: mediana czasu odpowiedzi jest wielokrotnie większa od czasu pracy endpointu i rośnie z liczbą równoczesnych użytkowników.
- Endpoint, który sam trwa 0,2 s, a odpowiada w 3,4 s, nie jest wolny, tylko czeka w kolejce za innymi blokującymi żądaniami.
- W poprawnej implementacji mediana jest bliska czasowi pracy endpointu (202 ms dla 0,2 s).
- Dodatkowy sygnał to bardzo duże p95 względem mediany (6,2 s wobec 3,4 s).
- Porównaj zawsze dwie liczby: czas pracy endpointu mierzony pojedynczym żądaniem i medianę pod obciążeniem.
- Duża różnica oznacza blokowanie pętli albo przeciążoną kolejkę.

### Naprawa blokowania

Trzy sposoby, od najlepszego:

- **`await` na bibliotece asynchronicznej.** `httpx.AsyncClient` zamiast `requests`, `asyncpg` zamiast synchronicznego sterownika. Pętla pozostaje wolna w czasie oczekiwania.
- **`def` zamiast `async def`.** Jeśli endpoint wywołuje kod blokujący, którego nie da się zastąpić, zadeklaruj go jako zwykłą funkcję. Starlette wykona ją w puli wątków.
- **`await run_in_threadpool(funkcja)`.** Gdy endpoint musi być `async def`, a tylko jedna jego część blokuje, wywołaj ją przez `starlette.concurrency.run_in_threadpool`. Przykład jest w `scripts/aplikacja.py` (endpoint `/cpu-pula`).

Ciężkie obliczenia CPU nie zyskują na puli wątków (GIL); dla nich właściwą odpowiedzią są procesy.

### Dobór liczby procesów

| Obciążenie | Zalecenie |
|---|---|
| zadania I/O (sieć, baza), kod poprawnie asynchroniczny | 1 proces wystarcza |
| obliczenia CPU | tyle procesów, ile rdzeni przeznaczonych dla usługi; na serwerze współdzielonym 2–4 |
| kod blokujący w `async def` | najpierw napraw kod; procesy go tylko maskują |

Każdy dodatkowy proces to osobna pamięć i osobny stan.
Aplikacja uruchomiona z `--workers N` ładuje moduł N razy, więc inicjalizacja (połączenia, wczytane modele) wykonuje się w każdym procesie.

### Szybka tabela objawów

| Objaw | Pierwsza rzecz do sprawdzenia |
|---|---|
| błąd importu `fastapi` lub `sqlalchemy` | uruchomiono `uvicorn` z `PATH`; użyj `uv run uvicorn` w venv projektu |
| `address already in use` | port zajęty; wybierz port powyżej 20000 |
| usługa `async` zwalnia pod obciążeniem | blokujące wywołanie w `async def` |
| `--workers` nie przyspiesza | blokowanie pętli, a nie brak procesów |
| serwer nie kończy pracy | zatrzymaj po numerze procesu, nie przez `pkill -f` |
| ciągłe przeładowania w dużym projekcie | `--reload` obserwuje cały katalog; dodaj `--reload-dir` |

## 8. Weryfikacja wyniku

Serwer jest sprawny, gdy:

- odpowiedź kontrolna zwraca 200 w mniej niż 3 s od startu;
- po zatrzymaniu port jest wolny.

Pod obciążeniem sprawdź, że:

- odsetek błędów wynosi 0;
- mediana czasu odpowiedzi nie jest wielokrotnie większa od czasu pracy endpointu.

Szczegółowe kryteria i polecenia: `references/pulapki-i-weryfikacja.md`.

## 9. Licencja programu

`uvicorn` jest udostępniany na licencji BSD-3-Clause.

Licencja pozwala na:

- dowolne użycie, także komercyjne;
- modyfikację;
- redystrybucję.

Warunki:

- zachowanie noty o prawach autorskich;
- brak używania nazwy autorów do promocji pochodnych produktów bez zgody.

Licencja dotyczy programu, nie aplikacji, które nim uruchamiasz.
Biblioteki środowiska `semgrep` (na przykład Starlette) mają własne licencje.

## 10. Procedury krok po kroku

### 10.1. Szybki podgląd aplikacji ASGI

1. Skopiuj plik aplikacji do bieżącego katalogu (moduły ładuje się z katalogu uruchomienia).
2. Uruchom `uvicorn modul:app --host 127.0.0.1 --port 20815 --log-level warning &` i zapamiętaj `P=$!`.
3. Poczekaj na gotowość skryptem `czekaj-na-gotowosc.sh`.
4. Wykonaj żądanie kontrolne `curl -s http://127.0.0.1:20815/`.
5. Zatrzymaj serwer: `kill $P; wait $P 2>/dev/null`.
6. Sprawdź, że port jest wolny: `ss -ltn | grep -c :20815`.

### 10.2. Diagnoza zwolnionej usługi `async`

1. Uruchom aplikację na jednym procesie.
2. Obciąż endpoint przez `k6` skryptem `obciazenie.js` (zmienne `PORT` i `SCIEZKA`).
3. Porównaj medianę czasu odpowiedzi z czasem pracy endpointu.
4. Gdy mediana jest wielokrotnie większa i rośnie z liczbą użytkowników, szukaj wywołania blokującego w `async def`.
5. Napraw: biblioteka asynchroniczna z `await`, zwykła funkcja `def` albo przeniesienie pracy do puli wątków.
6. Dopiero potem rozważ `--workers` dla obliczeń CPU.

### 10.3. Dobór liczby procesów

1. Ustal, czy obciążenie to CPU, czy czekanie na I/O.
2. Dla CPU ustaw `--workers` na liczbę rdzeni przeznaczonych dla usługi (na serwerze współdzielonym 2–4).
3. Dla I/O wystarczy 1 proces.
4. Pamiętaj, że każdy proces ma osobną pamięć i osobny stan.
5. Nie trzymaj sesji w zmiennej globalnej.

### 10.4. Praca za serwerem WWW

1. Uruchom `uvicorn` na `127.0.0.1` z jawnym portem.
2. Dodaj `--proxy-headers` i `--forwarded-allow-ips 127.0.0.1`.
3. Dodaj `--timeout-graceful-shutdown 10`.
4. Rozważ `--limit-concurrency N`, by nadmiar żądań dostawał 503.
5. Szczegóły: `references/opcje-i-uruchamianie.md`.

### 10.5. Pomiar wydajności endpointu

1. Skopiuj `scripts/aplikacja.py` i `scripts/obciazenie.js` do katalogu roboczego (`$TMPDIR`).
2. Uruchom serwer na `127.0.0.1` z portem powyżej 20000.
3. Poczekaj na gotowość skryptem `czekaj-na-gotowosc.sh`.
4. Wykonaj `PORT=... SCIEZKA=/async k6 run -q obciazenie.js` dla każdej mierzonej ścieżki.
5. Odczytaj z podsumowania `http_reqs` (liczba żądań i żądań na sekundę).
6. Odczytaj `http_req_duration` (mediana `med` i `p(95)`) oraz `http_req_failed`.
7. Zatrzymaj serwer po numerze procesu i sprawdź, że port jest wolny.

## 11. Słownik pojęć

| Pojęcie | Znaczenie |
|---|---|
| ASGI | asynchroniczny interfejs między serwerem a aplikacją Pythona |
| pętla zdarzeń | mechanizm obsługujący wszystkie żądania jednego procesu |
| `async def` | funkcja asynchroniczna; nie może blokować pętli |
| pula wątków | miejsce wykonania zwykłych funkcji `def` bez blokowania pętli |
| `--workers` | liczba procesów serwera |
| `semgrep` | środowisko Pythona, z którego pochodzi polecenie `uvicorn` |
| `venv` | własne środowisko wirtualne projektu |
| gotowość | stan, w którym serwer odpowiada na żądanie kontrolne |

## 12. Najczęstsze pytania

**Czy `uvicorn` z `PATH` uruchomi aplikację FastAPI?**
Nie. Środowisko `semgrep` nie ma FastAPI. Użyj `uv run uvicorn` w venv projektu.

**Jaki port wybrać?**
Powyżej 20000 i z `--host 127.0.0.1`. Domyślny 8000 bywa zajęty.

**Czy `--workers` naprawi wolną usługę?**
Tylko przy obliczeniach CPU. Blokowanie pętli maskuje, ale nie usuwa.

**Jak zatrzymać serwer w skrypcie?**
`kill $P; wait $P 2>/dev/null`, a potem sprawdź port poleceniem `ss -ltn`.

**Czy można używać `--reload` w dużym projekcie?**
Tak, ale ogranicz obserwację opcją `--reload-dir`.

**Czy to polecenie obsłuży aplikację WSGI?**
Nie. Dla Django i Flask służy `gunicorn` albo `granian`.

**Jak sprawdzić wersję?**
`uvicorn --version`; oczekiwany wynik zawiera 0.53.

## 13. Lista kontrolna przed oddaniem

- [ ] Serwer nasłuchuje wyłącznie na `127.0.0.1`.
- [ ] Port podano jawnie i jest powyżej 20000.
- [ ] Gotowość sprawdzono pętlą, nie stałym `sleep`.
- [ ] Serwer zatrzymano po numerze procesu.
- [ ] Port jest wolny po teście.
- [ ] Aplikacja nie wymaga bibliotek spoza środowiska `semgrep`, albo użyto `uv run uvicorn`.
- [ ] Pod obciążeniem odsetek błędów wynosi 0.
- [ ] Pliki próbne usunięto poleceniem `rm`.

## 14. Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [references/serwer-i-petla-zdarzen.md](references/serwer-i-petla-zdarzen.md) | gdy usługa `async` zwalnia, gdy dobierasz liczbę procesów albo planujesz pomiar wydajności |
| [references/opcje-i-uruchamianie.md](references/opcje-i-uruchamianie.md) | gdy uruchamiasz serwer w skrypcie, za `caddy`, z przeładowaniem albo pod limitami, i gdy wybierasz między `uvicorn` z `PATH` a `uv run uvicorn` |
| [references/pulapki-i-weryfikacja.md](references/pulapki-i-weryfikacja.md) | gdy coś nie działa (objaw, przyczyna, naprawa) i przed oddaniem wyniku |
| [scripts/czekaj-na-gotowosc.sh](scripts/czekaj-na-gotowosc.sh) | gdy skrypt ma poczekać, aż serwer odpowie na wskazanej ścieżce |
| [scripts/minimalna.py](scripts/minimalna.py) | gdy potrzebna jest najmniejsza działająca aplikacja ASGI do próby |
| [scripts/aplikacja.py](scripts/aplikacja.py) | gdy potrzebna jest aplikacja Starlette z endpointami asynchronicznym, blokującym, w puli wątków i obciążającym CPU |
| [scripts/obciazenie.js](scripts/obciazenie.js) | gdy chcesz obciążyć endpoint przez `k6` (zmienne `PORT` i `SCIEZKA`) |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `uvicorn` · danaco-id-0359 · plik `SKILL.md`
