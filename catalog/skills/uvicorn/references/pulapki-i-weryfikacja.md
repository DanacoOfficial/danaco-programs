---
skill: uvicorn
danaco-id: danaco-id-0359
program: uvicorn
plik: references/pulapki-i-weryfikacja.md
temat: "Objaw, przyczyna, naprawa dla uvicorn oraz kryteria odbioru serwera"
---

# Pułapki i weryfikacja

**Kiedy czytać ten plik.** Sięgnij po niego, gdy `uvicorn` nie startuje, aplikacja nie widzi bibliotek, port jest zajęty, usługa zwalnia albo przed oddaniem wyniku, żeby sprawdzić serwer rzeczywistymi poleceniami.

## Objaw, przyczyna, naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| Błąd importu `fastapi`, `sqlalchemy` albo innej biblioteki projektu | `uvicorn` z `PATH` działa w środowisku `semgrep` i widzi tylko jego biblioteki (Starlette 1.6, `httpx`, bez FastAPI) | uruchom aplikację przez `uv run uvicorn` w venv projektu |
| Serwer nie startuje, port zajęty | domyślny port 8000 bywa zajęty przez inne projekty | podaj `--port` powyżej 20000 i `--host 127.0.0.1`; zajęte porty sprawdź przez `ss -ltn` |
| Duże opóźnienia pod obciążeniem, mediana wielokrotnie większa niż czas endpointu | blokujące wywołanie (`time.sleep`, `requests`, ciężkie obliczenia) w `async def` | użyj `await` na bibliotece asynchronicznej, zmień funkcję na `def` albo wywołaj ją przez `run_in_threadpool` |
| Po dodaniu `--workers` nadal wolno | procesy maskują blokowanie pętli, zamiast je usuwać (16 żądań na sekundę wobec 99 po naprawie) | najpierw napraw kod endpointu |
| Obliczenia CPU nie przyspieszają na wątkach | blokada GIL | użyj `--workers N` |
| Serwer obserwuje i restartuje się bez końca | `--reload` obserwuje cały katalog roboczy, w tym katalogi z danymi i logami | ogranicz przez `--reload-dir` albo wyłącz `--reload` |
| Polecenie `pkill -f` przerwało własną powłokę (kod 144) | wzorzec z wiersza poleceń pasuje także do wiersza poleceń powłoki | zatrzymuj serwer po numerze procesu: `kill $P` |
| Skrypt testowy rusza za wcześnie, żądanie kończy się odmową połączenia | stałe `sleep N` zamiast czekania na gotowość | użyj `scripts/czekaj-na-gotowosc.sh` |
| Aplikacja za `caddy` widzi adres 127.0.0.1 zamiast adresu klienta | brak zaufania nagłówkom proxy | `--proxy-headers --forwarded-allow-ips 127.0.0.1` |
| Aplikacja WSGI (Django) nie działa pod `uvicorn` | `uvicorn` jest serwerem ASGI | użyj `gunicorn` albo `granian` |
| `--workers` bez efektu albo błąd ładowania | aplikacja podana jako obiekt, a nie napis `moduł:zmienna` | podaj `moduł:zmienna` w wierszu poleceń |
| Po zatrzymaniu port nadal nasłuchuje | proces nie został zatrzymany albo `kill` trafił w inny proces | sprawdź `ss -ltn \| grep :PORT` i zatrzymaj właściwy numer procesu |

## Dłuższe omówienie dwóch kłopotów

**„Aplikacja nie widzi bibliotek.”** `uvicorn` z `PATH` jest poleceniem ze środowiska `semgrep` i ładuje aplikację tym samym interpreterem. Środowisko ma Starlette, `httpx` i `uvicorn`, ale nie ma FastAPI ani sterowników baz. Próba uruchomienia aplikacji FastAPI kończy się błędem importu zaraz po starcie. Rozwiązaniem nie jest instalowanie pakietów do środowiska współdzielonego, tylko uruchomienie aplikacji z jej własnego venv: `uv run uvicorn aplikacja:app --host 127.0.0.1 --port 20815`. Wtedy aplikacja ma własne, powtarzalne wersje bibliotek.

**„Usługa async jest wolna.”** Najczęstszą przyczyną jest pojedyncze wywołanie blokujące wewnątrz funkcji `async def`. Pod pojedynczym żądaniem nic nie widać, bo endpoint odpowiada w swoim zwykłym czasie. Dopiero równoległe żądania ustawiają się w kolejce za blokującym. Pomiar k6 z 20 użytkownikami pokazał to wprost: 99 żądań na sekundę przy `await asyncio.sleep` i 5 żądań na sekundę przy `time.sleep` w `async def`, a mediana urosła z 202 ms do 3,4 s. Szczegóły i naprawy: `references/serwer-i-petla-zdarzen.md`.

## Weryfikacja wyniku

Serwer albo aplikację uznaj za sprawdzone, gdy:

1. **Odpowiedź kontrolna.** Endpoint zdrowia (`/zdrowie`) odpowiada kodem 200 w mniej niż 3 s od startu. Sprawdza to `czekaj-na-gotowosc.sh`: kod wyjścia 0.
2. **Poprawna treść.** `curl -s` zwraca spodziewaną treść, a nie komunikat błędu serwera.
3. **Wydajność.** W podsumowaniu `k6` `http_req_failed` wynosi 0 %, a p95 mieści się w budżecie zlecenia. Mediana pod obciążeniem jest bliska czasowi pracy endpointu.
4. **Zatrzymanie.** Serwer zatrzymano po numerze procesu, a `ss -ltn | grep -c :PORT` wypisuje 0.
5. **Środowisko.** Wiadomo, którym `uvicorn` (z `PATH` czy z venv projektu) uruchomiono aplikację, i jest to zgodne z jej zależnościami.

Kontrola przed oddaniem:

- [ ] Nasłuch tylko na `127.0.0.1`, port jawny i powyżej 20000.
- [ ] Gotowość sprawdzana pętlą, nie stałym `sleep`.
- [ ] Brak blokujących wywołań w funkcjach `async def`.
- [ ] Liczba procesów dobrana do rodzaju obciążenia (CPU czy I/O).
- [ ] Serwer próbny zatrzymany, port wolny, pliki robocze z `$TMPDIR` usunięte przez `rm`.

```bash przepis
# limit: 120
cp "$SKILL_DIR/scripts/minimalna.py" .
uvicorn minimalna:app --host 127.0.0.1 --port 20824 --log-level warning &
P=$!
bash "$SKILL_DIR/scripts/czekaj-na-gotowosc.sh" 20824 / ; echo "gotowosc: $?"
kod=$(curl -s -o /dev/null -w '%{http_code}' http://127.0.0.1:20824/)
echo "http: $kod"
kill $P; wait $P 2>/dev/null || true
bash "$SKILL_DIR/scripts/czekaj-na-gotowosc.sh" 20824 / 3 || echo "po zatrzymaniu: $?"
# oczekiwane: gotowosc: 0
# oczekiwane: http: 200
# oczekiwane: po zatrzymaniu: 1
```

Przepis sprawdza cały cykl: serwer odpowiada kodem 200, a po zatrzymaniu skrypt czekający zgłasza brak odpowiedzi kodem 1 (komunikat o braku odpowiedzi trafia na stderr).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `uvicorn` · danaco-id-0359 · plik `references/pulapki-i-weryfikacja.md`
