# Metoda optymalizacji wydajności – jak myśli inżynier wydajności

## Pętla

1. **Cel w liczbach**: „raport < 1 s dla 50 tys. rekordów”, „p95 API < 200 ms przy 100 rps”. Bez celu
   optymalizacja nie ma końca.
2. **Linia bazowa**: `porownaj-czasy.sh`/`hyperfine` (czas), `autocannon`/`k6` (serwer), `skalowanie.sh`
   (jak rośnie z N). Zapisz liczby.
3. **Skalowanie przed profilem**: wykładnik ≈ 2 (zmierzone: 1,89 dla `in` na liście) oznacza błąd
   ALGORYTMU – żadna mikrooptymalizacja go nie uratuje; prognoza dla 10×N: 134 s.
4. **Profil** – gdzie naprawdę idzie czas (SELF – w samej funkcji; TOTAL – z wywołaniami).
   Intuicja myli się regularnie: w przykładzie Node 19% czasu to anonimowa strzałka w `find`, nie
   formatowanie kwot.
5. **Prawo Amdahla**: przyspieszenie całości ≤ 1/(1 − udział). Funkcja z 5% czasu – nawet
   nieskończenie szybka – da najwyżej 1,05×. Optymalizuj od góry tabeli SELF/TOTAL.
6. **Jedna zmiana naraz**, wynik identyczny (`porownaj-czasy.sh` porównuje sumy kontrolne wyjścia;
   Go: test równoważności z wersją wzorcową).
7. **Pomiar po** z niepewnością: przyspieszenie z przedziałem 95% i t Welcha; |t| < 2 = szum.
8. **Zatrzymaj się**, gdy cel osiągnięty – czytelność też jest wartością.

## Statystyka i szum na serwerze współdzielonym

- Serwer dzieli 32 wątki z innymi zadaniami: pojedynczy pomiar może się różnić o 10–30%.
  Minimum z przebiegów lepiej opisuje „czysty” koszt; średnia ± odchylenie – typowe doświadczenie.
- `hyperfine --warmup 3 --runs 15+`; rozrzut > 10% → więcej przebiegów albo inna pora.
- Benchmarki Go: `GOMAXPROCS=8`, `-count 10` i `benchstat` przy małych różnicach.
- Pomiar w procesie (np. `timeit`) wyklucza start interpretera (Python ~15 ms, Node ~30 ms) – przy
  krótkich zadaniach ten narzut dominuje (raport2.py: wykładnik 0,44 = „stały narzut”).

## Czytanie flame graph

Szerokość = udział czasu; oś pionowa = stos (wywołujący pod spodem). Szukaj szerokich „płaskowyżów”
na górze (czas własny). Wąskie, wysokie wieże to głęboka rekurencja, nie problem. Kolory nie
znaczą nic. `(garbage collector)`/`runtime.scanObject`/`runtime.memmove` wysoko = za dużo alokacji
lub kopiowania – patrz profil pamięci.

## Pamięć jako przyczyna wolności

Alokacje kosztują dwa razy: przy tworzeniu i przy sprzątaniu. W Go `runtime.memmove` 31% CPU +
1,79 GB alokacji na operację zdradziły `s += …` w pętli. W Pythonie memray pokazał 171 MB alokacji
w `suma_kwot` (składanie tekstu), mimo że czas tej funkcji był znikomy – przy większym N to ona
stałaby się problemem.
