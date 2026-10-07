# Metoda: od objawu do przyczyny

## Pętla pracy

1. **Odtwórz** – jedno polecenie pokazujące błąd. Błąd „czasem” → `scripts/powtarzaj.sh` (częstość
   z przedziałem ufności) i, jeśli to możliwe, ziarno losowości w zmiennej środowiska (`SEED_ENV`) –
   wtedy porażka staje się deterministyczna (przykład: ziarno 23 odtwarzało porażkę 3/3).
2. **Zawęź** – mniejsze wejście (`scripts/minimalizuj.py`: 800 wierszy → 2 w 46 uruchomieniach),
   wcześniejsza rewizja (`scripts/bisect-auto.sh`: 40 commitów → 5 kroków), jeden test zamiast zestawu,
   logi z wartościami na granicach modułów (przeszukiwanie binarne po ścieżce wykonania).
3. **Obserwuj** – debugger, zrzut stosu (`scripts/zrzut-stosu.sh`), sanitizer. Co program ROBI.
4. **Hipoteza, która może upaść** – „jeśli przyczyną jest X, to zmiana Y usunie objaw, a Z nie”.
   Sprawdź obie. Pierwsza hipoteza bywa błędna – szukaj tego, co by ją obaliło.
5. **Test regresji czerwony przed poprawką.**
6. **Popraw przyczynę**, nie objaw (`try/except: pass`, `sleep` w teście, `if x is None: return`
   bez zrozumienia, skąd None – to objawy).
7. **Potwierdź pomiarem** – test zielony; dla błędów „czasem”: tyle przebiegów bez porażki, ile
   wypisał `powtarzaj.sh` (np. częstość 5% [2,7–9,0%] → ≥ 108 czystych przebiegów; zmierzone po
   poprawce: 0/120).
8. **Gdzie jeszcze?** – ten sam wzorzec w innych miejscach: `ast-grep run -p 'wzorzec' -l JĘZYK` (skill `ast-grep`).
9. **Wyjaśnij jednym zdaniem**: „X, bo Y, co powodowało Z”. Jeśli nie umiesz – nie skończyłeś.

## Który instrument do którego objawu

| Objaw | Najpierw | Dalej |
|---|---|---|
| segfault / abort C, C++, Rust | `scripts/awaria-natywna.sh --zrodlo plik.c -- ./prog` | gdb `watch -l`, `bt full` |
| program działa, ale wynik zły / „czasem” pamięć | valgrind, ASan (błąd bywa CICHY – off-by-one nie wywołał awarii, wykryły go valgrind i ASan) | gdb z warunkowym punktem przerwania |
| wartość zepsuta „gdzieś wcześniej” | gdb `watch -l pole` od startu (rr niedostępne) | ASan |
| wyjątek Pythona | ślad stosu od dołu; `python -X faulthandler`; `pytest --pdb` | `pdb` post-mortem |
| zawieszenie / 100% CPU (dowolny język) | `scripts/zrzut-stosu.sh PID` (2 zrzuty + CPU) | profil (skill `profilery-wydajnosci`) |
| panika Go | `GOTRACEBACK=all` | `dlv test`, `dlv core` |
| test „czasem” pada | `powtarzaj.sh`, `-race` (Go), TSan, helgrind | ziarno, izolacja testu |
| „wczoraj działało” | `bisect-auto.sh` | diff pierwszego złego commita |
| ogromne wejście wywołuje błąd | `minimalizuj.py` (z `--tekst` = ten sam błąd) | test regresji z minimalnym wejściem |

## Błędy niedeterministyczne

1. Zmierz częstość (`powtarzaj.sh N -j K`). Bez liczby nie wiadomo, czy poprawka działa.
2. Zwiększ częstość: równoległość (`-j`), obciążenie, `GOMAXPROCS`, krótsze limity, `-race`.
3. Ustal źródło niedeterminizmu: losowość (ziarno!), wątki, czas, kolejność testów, porty/pliki
   o stałych nazwach, iteracja po mapie (Go), zewnętrzne usługi.
4. Wykrywacze: `go test -race` (przykład: wyścig `suma += len(s)` wskazany w liniach 13/14),
   `-fsanitize=thread`, `valgrind --tool=helgrind`.
5. Poprawka + pomiar: Go – przed 96/100 porażek, po `atomic.Int64` 0/300.

## Czytanie śladów stosu

- **Python**: od dołu; „During handling of the above exception…” – pierwszy wyjątek bywa przyczyną.
- **Go**: `panic:` + `goroutine N [running]` – pierwsza ramka pod nią; `created by` – kto uruchomił.
- **Rust**: `panicked at src/x.rs:42:5`; `RUST_BACKTRACE=1`; pierwsza ramka z własnego crate.
- **C/C++**: `#0` w libc (`memcpy`, `free`, `malloc`) → błąd w ramce wywołującej albo wcześniejsze
  uszkodzenie sterty → valgrind/ASan.
- **Node/TS**: `node --enable-source-maps`.

## Pułapki metody

| Pułapka | Zamiast |
|---|---|
| poprawka bez odtworzenia | najpierw polecenie odtwarzające |
| „przeszło raz, więc naprawione” (błąd 5%) | liczba przebiegów z `powtarzaj.sh` |
| debugowanie binarki `-O2` | `-O0 -g`, Go `-gcflags='all=-N -l'` |
| `print` w pętli 10⁶ | warunkowy punkt przerwania, watchpoint |
| cache wyników (`go test` bez `-count=1`, stary `__pycache__`, stary build) | `-count=1`, czysty build |
| `kill -QUIT` na produkcyjnym Go | `dlv attach` / pprof (SIGQUIT kończy proces) |
| zostawione `breakpoint()`, `dbg!`, `console.log` | przegląd diffu przed commitem |
