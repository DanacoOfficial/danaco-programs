---
skill: uvicorn
danaco-id: danaco-id-0359
program: uvicorn
plik: references/serwer-i-petla-zdarzen.md
temat: "Pętla zdarzeń uvicorn, blokowanie, pomiary k6 i dobór liczby procesów"
---

# Pętla zdarzeń, blokowanie i liczba procesów

**Kiedy czytać ten plik.** Sięgnij po niego, gdy usługa na `uvicorn` zwalnia pod równoległym obciążeniem, gdy wybierasz między `async def` a zwykłą funkcją w endpoincie, gdy decydujesz o `--workers` albo gdy musisz zmierzyć wydajność aplikacji ASGI i odczytać wynik. Pomiary wykonano 02.10.2026 na danaco-nexus, jednym procesem `uvicorn`, z aplikacją z `scripts/aplikacja.py` i obciążeniem z `scripts/obciazenie.js` (k6, 20 użytkowników wirtualnych przez 5 s).

Zasady pętli zdarzeń, rozpoznanie blokowania, jego naprawa i dobór liczby procesów opisuje `SKILL.md`; ten plik zawiera pomiary i sposób ich wykonania.

## Pomiar: endpointy w jednym procesie i w czterech

Endpointy z opóźnieniem 0,2 s (aplikacja `scripts/aplikacja.py`):

| Endpoint | Proces | Żądań na sekundę | Mediana | p95 |
|---|---|---|---|---|
| `async def` z `await asyncio.sleep` (`/async`) | 1 | 98,9 | 202 ms | 203 ms |
| `async def` z `time.sleep` (`/blok`), błąd | 1 | 5,0 | 3,4 s | 6,2 s |
| `def` z `time.sleep`, pula wątków (`/sync`) | 1 | 98,2 | 202 ms | 203 ms |
| obliczenia CPU, pętla 2 mln (`/cpu`) | 1 | 31 | 606 ms | 868 ms |
| obliczenia CPU, `--workers 4` | 4 | 125 | 157 ms | 220 ms |
| `time.sleep` w `async def`, `--workers 4` | 4 | 16 | 602 ms | 2,44 s |

Wnioski z tabeli:

- Jedno blokujące wywołanie w `async def` dzieli przepustowość przez około 20: z 99 żądań na sekundę zostaje 5.
- Dodanie procesów tylko maskuje błąd: cztery procesy dały 16 żądań na sekundę zamiast 99, które daje poprawna implementacja w jednym procesie.
- Zwykła funkcja `def` jest odporna na to samo czekanie, bo pula wątków oddaje pętlę.
- Obliczenia CPU skalują się z liczbą procesów: cztery procesy dały prawie czterokrotnie więcej żądań na sekundę (125 wobec 31) i krótsze opóźnienia.

## Opcje chroniące przed przeciążeniem

- `--limit-concurrency N` odrzuca nadmiar żądań kodem 503, zamiast kolejkować je w nieskończoność. Daje szybką, jawną porażkę i chroni pamięć.
- `--timeout-graceful-shutdown 10` daje dziesięć sekund na dokończenie żądań przy zatrzymaniu serwera.
- `--proxy-headers` z `--forwarded-allow-ips 127.0.0.1` jest potrzebne za `caddy`, żeby aplikacja widziała prawdziwy adres klienta i schemat.

## Przeprowadzenie pomiaru

Kroki pomiaru leżą w `SKILL.md`, w procedurze 10.5. Poniższy przepis wykonuje jeden pomiar.

```bash przepis
# limit: 180
cp "$SKILL_DIR/scripts/aplikacja.py" "$SKILL_DIR/scripts/obciazenie.js" .
uvicorn aplikacja:app --host 127.0.0.1 --port 20821 --log-level warning &
P=$!
bash "$SKILL_DIR/scripts/czekaj-na-gotowosc.sh" 20821
PORT=20821 SCIEZKA=/sync k6 run -q obciazenie.js 2>&1 | grep -o 'http_req_failed'
kill $P; wait $P 2>/dev/null || true
# oczekiwane: http_req_failed
```

Przepis uruchamia obciążenie na endpoincie `/sync` (zwykła funkcja w puli wątków) i potwierdza, że podsumowanie zawiera metrykę odsetka błędów. Wartości liczbowe zależą od obciążenia serwera i nie są wzorcem.

## Obliczenia w puli wątków i w procesach

```bash przepis
# limit: 120
cp "$SKILL_DIR/scripts/aplikacja.py" .
uvicorn aplikacja:app --host 127.0.0.1 --port 20822 --log-level warning &
P=$!
bash "$SKILL_DIR/scripts/czekaj-na-gotowosc.sh" 20822
curl -s http://127.0.0.1:20822/cpu-pula; echo
kill $P; wait $P 2>/dev/null || true
# oczekiwane: "s":1999999000000
```

Endpoint `/cpu-pula` wykonuje to samo obliczenie co `/cpu`, ale przez `run_in_threadpool`: wynik jest taki sam, a pętla zdarzeń pozostaje wolna dla innych żądań. Przyspieszenia obliczeń to nie daje; do tego służą procesy.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `uvicorn` · danaco-id-0359 · plik `references/serwer-i-petla-zdarzen.md`
