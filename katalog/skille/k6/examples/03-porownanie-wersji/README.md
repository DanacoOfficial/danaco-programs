# Przykład 03: porównanie wersji tym samym scenariuszem (przed/po optymalizacji)

**Zadanie.** Programista twierdzi, że wersja 2 (pamięć podręczna, 5 ms zamiast 20 ms pracy) „jest
szybsza”. Udowodnić liczbami przy ruchu zwykłym (150/s) i podwojonym (stres 150 → 300/s).

**Polecenia (sprawdzone 02.10.2026).**
```bash
K=/danaco-nexus/danaco-programs/katalog/skille/k6
python3 $K/examples/serwer_pojemnosc.py 19020 & A=$!
WERSJA=2 python3 $K/examples/serwer_pojemnosc.py 19021 & B=$!
for p in 19020 19021; do
  $K/scripts/bramka-k6.sh http://127.0.0.1:$p --wyniki obc-$p -e TYP=obciazenie -e RPS=150 -e CZAS=20s -e P95=100
  $K/scripts/bramka-k6.sh http://127.0.0.1:$p --wyniki str-$p -e TYP=stres -e RPS=150 -e CZAS=15s -e P95=100
done
kill $A $B
```

**Wyniki.**
| Test | Wersja | Żądania (śr./s) | p50 | p95 | p99 | Pominięte | Maks. VU | Kod |
|---|---|---|---|---|---|---|---|---|
| obciążenie 150/s | 1 | 4129 (118,0) | 20,9 ms | 22,4 ms | 29,5 ms | 0 | 15 | 0 |
| obciążenie 150/s | 2 | 4129 (118,0) | 5,9 ms | 6,6 ms | 7,5 ms | 0 | 15 | 0 |
| stres 150 → 300/s | 1 | 9139 (162,3) | 474,8 ms | **3025,9 ms** | 3040,8 ms | **1365** | **600** (limit) | **1** (99) |
| stres 150 → 300/s | 2 | 10504 (191,0) | 5,6 ms | 7,7 ms | 10,4 ms | 0 | 30 | 0 |

**Wnioski.** Przy 150/s obie wersje spełniają próg (wersja 2 ma 3,4× krótsze p95) – sam test
obciążenia nie pokazałby różnicy ryzyka. Dopiero stres ujawnia, że wersja 1 przy 300/s się zatyka
(`Insufficient VUs, reached 600 active VUs`, 1365 pominiętych iteracji, p95 3 s), a wersja 2 ma
zapas. Porównuj zawsze: ten sam scenariusz, ta sama maszyna i pora, kilka przebiegów; raportuj p95/p99
i pominięte iteracje, nie średnią.
