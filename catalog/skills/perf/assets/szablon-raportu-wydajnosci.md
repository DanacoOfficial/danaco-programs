---
skill: perf
danaco-id: danaco-id-0812
program: perf
plik: assets/szablon-raportu-wydajnosci.md
temat: "Szablon raportu wydajności: objaw, pomiar, gorąca ścieżka, poprawka, zysk"
---

# Raport wydajności: <program lub usługa>

## Objaw
<Co użytkownik widzi, w liczbach: czas, wolumen, od kiedy. Polecenie, które go odtwarza.>

## Pomiar i hipoteza
| metryka | wartość (średnia ± błąd) |
|---|---|
| czas zegarowy | |
| czas procesora (task-clock) | |
| IPC | |
| chybienia pamięci podręcznej na 1000 instrukcji | |
| wykorzystanie procesora (task-clock / czas zegarowy) | |

Hipoteza (procesor, pamięć, czekanie): <jedno zdanie z liczbą, która ją uzasadnia>.

## Gorąca ścieżka
<Polecenie profilu (częstotliwość, tryb stosów), 3 najgorętsze funkcje z udziałem własnym i łącznym, przy kodzie z Pythona lub Node potwierdzenie, że nazwy funkcji programu są widoczne.>

## Poprawka
<Co zmieniono i dlaczego to usuwa gorącą ścieżkę; fragment różnicy (diff).>

## Zysk
| metryka | przed | po | zysk | wobec szumu |
|---|---|---|---|---|

<Zysk w czasie procesora i cyklach jest dowodem; czas zegarowy na obciążonym serwerze tylko uzupełnia. Wynik programu przed i po jest identyczny: <sposób sprawdzenia>.>

## Ograniczenia
<Czego nie zmierzono, jakie było obciążenie serwera (uptime), wersje i flagi kompilacji.>

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `perf` · danaco-id-0812 · plik `assets/szablon-raportu-wydajnosci.md`
