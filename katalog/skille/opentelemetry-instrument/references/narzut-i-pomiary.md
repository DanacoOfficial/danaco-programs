---
skill: opentelemetry-instrument
danaco-id: danaco-id-0315
program: opentelemetry-instrument
plik: references/narzut-i-pomiary.md
temat: "Koszt instrumentacji OpenTelemetry: pomiar ms na żądanie, interpretacja narzutu, liczenie spanów, kiedy instrumentację wyłączyć"
---

# Narzut instrumentacji i pomiary

**Kiedy czytać ten plik.** Sięgnij po niego, gdy musisz ocenić, ile kosztuje automatyczne śledzenie, zdecydować, czy włączać je w ciasnej pętli, albo sprawdzić, że liczba spanów zgadza się z liczbą operacji. Pomiary wykonano 02.10.2026 na danaco-nexus: 500 żądań `requests` do lokalnego `uvicorn`.

## Wynik pomiaru

| Wariant | Czas na żądanie | Narzut względem braku instrumentacji |
|---|---|---|
| bez instrumentacji | 0,256 ms | |
| instrumentacja, eksporter `none` | 0,289 ms | +13 % |
| instrumentacja, eksporter `console` | 0,333 ms | +30 % |

Jak to czytać:

- Narzut jest stały na wywołanie i wynosi około 0,03–0,08 ms.
- Przy żądaniach trwających milisekundy jest pomijalny, bo dodaje ułamek procenta.
- W ciasnych pętlach, gdzie jedno wywołanie trwa kilkadziesiąt mikrosekund, narzut procentowo rośnie i bywa istotny.
- Wzrost między `none` a `console` (z 13 % do 30 %) to koszt samego zapisu spanów na standardowe wyjście; eksport OTLP ma swój własny koszt, którego ten pomiar nie obejmuje.

## Jak wykonać pomiar

Pomiar potrzebuje trzech składników z paczki: serwera ASGI, klienta `requests` i skryptu czekającego na gotowość.

1. Skopiuj `scripts/minimalna.py`, `scripts/klient-http.py` i `scripts/czekaj-na-gotowosc.sh` do katalogu roboczego.
2. Uruchom `$S/python -m uvicorn minimalna:app --host 127.0.0.1 --port 20830 --log-level warning &` i zapamiętaj numer procesu.
3. Poczekaj na gotowość: `bash czekaj-na-gotowosc.sh 20830 /`.
4. Zmierz wariant bez instrumentacji: `$S/python klient-http.py 500 20830 /`.
5. Zmierz wariant z instrumentacją i wyłączonym eksporterem.
6. Zmierz wariant z eksporterem `console`, kierując wyjście do pliku.
7. Zatrzymaj serwer po numerze procesu.

`$S` oznacza katalog `bin` środowiska `semgrep`: `/danaco-nexus/danaco-programs/bezpieczenstwo/semgrep/srodowisko/bin`.
Skrypt `klient-http.py` wypisuje wiersz w postaci `500 żądań: 0.256 ms/żądanie`; porównuj te wiersze.

```bash przepis
# limit: 180
S=/danaco-nexus/danaco-programs/bezpieczenstwo/semgrep/srodowisko/bin
cp "$SKILL_DIR/scripts/minimalna.py" "$SKILL_DIR/scripts/klient-http.py" .
$S/python -m uvicorn minimalna:app --host 127.0.0.1 --port 20830 --log-level warning &
P=$!
bash "$SKILL_DIR/scripts/czekaj-na-gotowosc.sh" 20830 /
$S/python klient-http.py 50 20830 /
OTEL_SERVICE_NAME=pomiar OTEL_TRACES_EXPORTER=none OTEL_METRICS_EXPORTER=none OTEL_LOGS_EXPORTER=none \
  opentelemetry-instrument $S/python klient-http.py 50 20830 /
kill $P; wait $P 2>/dev/null || true
# oczekiwane: 50 żądań
```

Przepis wypisuje dwa wiersze z czasem na żądanie: bez instrumentacji i z instrumentacją. Same czasy zależą od obciążenia serwera, więc przepis sprawdza tylko, że oba przebiegi się wykonały.

## Liczenie spanów

Eksporter `console` drukuje każdy span jako blok JSON. Liczbę spanów policzysz tak:

```
grep -c '"trace_id"' wynik.txt
```

Zasady:

- Jedno żądanie `requests` daje jeden span.
- Dwadzieścia żądań to dwadzieścia spanów, pięćset żądań to pięćset.
- Różnica między liczbą żądań a liczbą spanów oznacza brak instrumentacji danej biblioteki albo żądania obsłużone poza śledzonym kodem.
- Przy eksporterze `none` liczba bloków `"trace_id"` wynosi 0, bo nic nie jest wypisywane.

## Atrybuty w spanie

Dla żądań `requests` span zawiera między innymi:

| Atrybut | Znaczenie |
|---|---|
| `trace_id` | identyfikator śladu |
| `service.name` | nazwa usługi z `OTEL_SERVICE_NAME` albo `unknown_service` |
| `http.method` | metoda żądania |
| `http.url` | adres żądania |
| `http.status_code` | kod odpowiedzi |

Obecność atrybutów HTTP potwierdza, że instrumentacja `requests` jest aktywna.

## Kiedy instrumentację ograniczyć

- Gdy jedno śledzone wywołanie trwa ułamki milisekundy i wykonujesz ich miliony: zmierz narzut na swoim kodzie jak wyżej.
- Gdy ślady nie są oglądane: ustaw `OTEL_TRACES_EXPORTER=none` albo uruchom bez `opentelemetry-instrument`.
- Gdy ruch jest duży: włącz próbkowanie (`parentbased_traceidratio` z argumentem, np. `0.1`), opisane w `references/konfiguracja-i-eksport.md`.
- Gdy chcesz tylko sprawdzić poprawność kodu: wystarczy próba z przepisu 6.1 w `SKILL.md`.

## Ograniczenia pomiaru

- Pomiar dotyczy lokalnego serwera na `127.0.0.1`, więc czas żądania jest bardzo mały; w sieci narzut jest relatywnie mniejszy.
- Pomiar nie obejmuje eksportu OTLP do kolektora.
- Wyniki zależą od obciążenia serwera; do decyzji powtórz pomiar na własnym kodzie.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `opentelemetry-instrument` · danaco-id-0315 · plik `references/narzut-i-pomiary.md`
