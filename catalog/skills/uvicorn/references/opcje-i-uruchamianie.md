---
skill: uvicorn
danaco-id: danaco-id-0359
program: uvicorn
plik: references/opcje-i-uruchamianie.md
temat: "Uruchamianie uvicorn: wybór środowiska, opcje, dyscyplina startu i zatrzymania, praca za caddy, przeładowanie"
---

# Opcje i uruchamianie

**Kiedy czytać ten plik.** Sięgnij po niego, gdy musisz zdecydować, którym `uvicorn` uruchomić aplikację (z `PATH` czy z venv projektu), gdy piszesz skrypt, który startuje i zatrzymuje serwer, gdy stawiasz usługę za `caddy` albo gdy chcesz ustawić przeładowanie i limity. Wszystkie wartości dotyczą `uvicorn` 0.53.0 ze środowiska `semgrep` na danaco-nexus.

## Którego uvicorn użyć

`uvicorn` z `/danaco-nexus/danaco-programs/bin` to polecenie ze środowiska `semgrep` (Starlette 1.6, `httpx`, bez FastAPI). Ładuje aplikację w interpreterze tego środowiska, więc aplikacja widzi tylko jego biblioteki.

| Sytuacja | Postępowanie |
|---|---|
| aplikacja Starlette albo czyste ASGI bez zewnętrznych bibliotek | `uvicorn` z `PATH` |
| szybka próba, test aplikacji ASGI, pomiar pętli zdarzeń | `uvicorn` z `PATH` |
| aplikacja z FastAPI, SQLAlchemy albo innymi zależnościami | `uv run uvicorn` w venv projektu |
| aplikacja WSGI (Django) | `gunicorn` albo `granian` |

Powód jest praktyczny: `uvicorn` z `PATH` jest zależnością środowiska `semgrep`, a nie celową instalacją serwera. Przy przebudowie tego środowiska polecenie może zniknąć, a aplikacja projektu nie może zależeć od cudzego środowiska. Własny venv projektu daje powtarzalne wersje bibliotek.

## Składnia

```
uvicorn MODUŁ:ZMIENNA [opcje]
```

- `MODUŁ` to nazwa pliku Pythona bez rozszerzenia, w bieżącym katalogu (`aplikacja` dla `aplikacja.py`).
- `ZMIENNA` to nazwa obiektu ASGI w tym module (`app`).
- Uruchamiaj polecenie w katalogu, w którym leży moduł; kopiuj pliki przykładowe do katalogu roboczego, zamiast uruchamiać je z katalogu paczki.

## Opcje i ich zastosowanie

| Opcja | Zastosowanie | Uwagi |
|---|---|---|
| `--host 127.0.0.1` | nasłuch lokalny | podawaj zawsze jawnie; nie wystawiaj próbnych serwerów na zewnątrz |
| `--port N` | port nasłuchu | domyślny 8000 bywa zajęty przez inne projekty; używaj portów powyżej 20000 |
| `--reload` | przeładowanie po zmianie plików | tylko do pracy interaktywnej; obserwuje cały katalog roboczy |
| `--reload-dir KATALOG` | zawężenie obserwowanych plików | w dużym projekcie obowiązkowe, inaczej obserwacja obejmuje wszystko |
| `--workers N` | liczba procesów | wymaga aplikacji podanej jako napis `moduł:zmienna`; nie łącz z `--reload` w pracy produkcyjnej |
| `--log-level warning` | poziom logu | mniej szumu w skryptach i pomiarach |
| `--proxy-headers` | zaufanie nagłówkom `X-Forwarded-*` | używaj razem z `--forwarded-allow-ips` |
| `--forwarded-allow-ips 127.0.0.1` | lista zaufanych adresów proxy | tylko adres lokalny, gdy proxy to `caddy` na tej samej maszynie |
| `--timeout-graceful-shutdown 10` | czas na dokończenie żądań przy zatrzymaniu | po upływie proces kończy się mimo trwających żądań |
| `--limit-concurrency N` | maksimum równoległych połączeń | nadmiar dostaje 503 |
| `--version` | wersja programu | polecenie bezpieczne w skryptach |

## Dyscyplina startu i zatrzymania w skrypcie

Serwer próbny w skrypcie przechodzi zawsze ten sam cykl.

1. **Port.** Wybierz port powyżej 20000 i nie używaj domyślnego 8000.
2. **Start w tle.** `uvicorn aplikacja:app --host 127.0.0.1 --port 20815 --log-level warning &`, a zaraz potem `P=$!`.
3. **Gotowość.** `bash "$SKILL_DIR/scripts/czekaj-na-gotowosc.sh" 20815 [ścieżka]`. Skrypt odpytuje `http://127.0.0.1:PORT/ścieżka` co 0,1 s, domyślnie 80 razy, i kończy się kodem 0 po pierwszej odpowiedzi 2xx, kodem 1 po wyczerpaniu prób, kodem 2 przy błędnym wywołaniu. Stałe `sleep N` są złe: za krótkie dają losowe porażki, za długie marnują czas.
4. **Test.** Wykonaj właściwe żądania.
5. **Zatrzymanie po numerze procesu.** `kill $P; wait $P 2>/dev/null`.
6. **Kontrola zwolnienia portu.** `ss -ltn | grep -c :20815` powinno wypisać 0.

Nie zatrzymuj serwera przez `pkill -f` ani `pgrep -f` ze wzorcem z wiersza poleceń. Wzorzec pasuje także do wiersza poleceń własnej powłoki, więc polecenie potrafi przerwać samo siebie (sprawdzono: kod wyjścia 144 i przerwane bieżące polecenie).

Gdy serwer nie wstaje, sprawdź kolejno: czy moduł leży w bieżącym katalogu, czy aplikacja nie importuje biblioteki spoza środowiska `semgrep`, czy port nie jest zajęty (`ss -ltn | grep :PORT`), i uruchom `uvicorn` bez `--log-level warning`, żeby zobaczyć komunikat błędu.

## Praca za caddy

Produkcyjnym serwerem WWW jest `caddy`; `uvicorn` stoi za nim na `127.0.0.1`. Zestaw opcji:

```
uvicorn aplikacja:app --host 127.0.0.1 --port 20815 --proxy-headers --forwarded-allow-ips 127.0.0.1 --timeout-graceful-shutdown 10 --limit-concurrency 200
```

`--proxy-headers` z `--forwarded-allow-ips 127.0.0.1` sprawia, że aplikacja widzi adres klienta i schemat zgłoszone przez `caddy`, a nie adres lokalny. `--limit-concurrency` chroni pamięć przy gwałtownym wzroście ruchu: nadmiar dostaje szybkie 503. Wartość 200 w przykładzie jest ilustracją; dobierz ją do pamięci i czasu odpowiedzi usługi. Trwała usługa pod nadzorem systemu (systemd) jest poza zakresem tej paczki.

## Przeładowanie po zmianie plików

`--reload` uruchamia obserwatora, który restartuje proces po zmianie plików. Obserwuje cały katalog roboczy, więc w dużym projekcie (katalogi z danymi, logami, `node_modules`) obciąża procesor i restartuje serwer bez potrzeby. Ogranicz obserwację przez `--reload-dir`, wskazując katalog z kodem. `--reload` służy do pracy interaktywnej; w skryptach testowych i w pomiarach wydajności go nie używaj, bo obserwator zmienia obciążenie.

```bash przepis
# limit: 120
cp "$SKILL_DIR/scripts/minimalna.py" .
mkdir kod
cp minimalna.py kod/
uvicorn minimalna:app --host 127.0.0.1 --port 20823 --reload --reload-dir kod --log-level warning &
P=$!
bash "$SKILL_DIR/scripts/czekaj-na-gotowosc.sh" 20823 /
curl -s http://127.0.0.1:20823/; echo
kill $P; wait $P 2>/dev/null || true
# oczekiwane: asgi-ok
```

Przepis uruchamia serwer z `--reload` ograniczonym do katalogu `kod` i sprawdza, że aplikacja odpowiada. Samo przeładowanie po zmianie pliku opisuje przepis w `SKILL.md`.

## Szybka kontrola aplikacji z PATH przed pracą

```bash przepis
uvicorn --version
echo "kod: $?"
# oczekiwane: kod: 0
```

Polecenie `uvicorn --version` jest też próbą działania zapisaną w rejestrze: jeśli kończy się kodem 0, program jest dostępny.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `uvicorn` · danaco-id-0359 · plik `references/opcje-i-uruchamianie.md`
