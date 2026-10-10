---
name: debugowanie
description: "Pakiet kompetencji debugowania: metoda od objawu do przyczyny (odtworzenie, zawężenie, hipoteza, test regresji, potwierdzenie pomiarem) i narzędzia na serwerze Danaco – gdb i lldb (C, C++, Rust, watchpointy zamiast niedostępnego rr), valgrind i AddressSanitizer z symbolizerem, dlv i detektor wyścigów (Go), py-spy i pdb (Python); gotowe skrypty: pomiar częstości błędu niedeterministycznego z przedziałem ufności i powtarzalnym ziarnem, zrzut stosów działającego procesu z oceną „zawieszenie czy pętla” (Python, Go, natywne, z obejściem ptrace_scope), minimalizacja wejścia wywołującego błąd (delta debugging), automatyczna bisekcja git z pomijaniem niebudujących się commitów, analiza awarii natywnej trzema instrumentami. Stosuj, gdy program się wysypuje (segfault, panic, wyjątek), zawiesza, zjada 100% CPU, cieknie pamięcią, daje zły wynik, test pada „czasem”, „wczoraj działało”, ogromne wejście wywołuje błąd, a także przy „dlaczego to nie działa”, „gdzie to się wiesza”, „core dump”, „zrzut stosu”, „podłącz debugger”, „wyścig”."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
---

# Debugowanie – metoda i narzędzia

## Kiedy i po co

Gdy program robi coś innego, niż powinien: pada, wisi, liczy źle, czasem przechodzi, czasem nie.
Ten pakiet prowadzi do PRZYCZYNY potwierdzonej pomiarem – nie do poprawki objawu. Wydajność
(„działa, ale wolno”) – skill `profilery-wydajnosci`; refaktoryzacja wzorca w wielu miejscach – `ast-grep`.

## Model mentalny specjalisty

1. **Bez odtworzenia nie ma debugowania.** Jedno polecenie; dla błędów „czasem” – częstość z
   przedziałem ufności i, jeśli się da, ziarno losowości, które robi z błędu błąd deterministyczny.
2. **Miejsce objawu ≠ miejsce błędu.** Zła wartość wykryta w `main` została zapisana w innej funkcji;
   awaria w `free()` to uszkodzenie sterty wcześniej. Szukaj ZAPISU (watchpoint, ASan), nie odczytu.
3. **Najpierw zawęź, potem czytaj kod**: mniejsze wejście (ddmin), mniej commitów (bisekcja),
   jeden test, połowa ścieżki wykonania.
4. **Obserwuj, nie zgaduj; hipoteza ma móc upaść.**
5. **Błędy pamięci i wyścigi są często ciche** – wykrywa je instrument (valgrind, ASan, `-race`),
   nie test funkcjonalny (off-by-one: program zwracał 0).
6. **Koniec = przyczyna w jednym zdaniu + test regresji czerwony→zielony + pomiar** (dla błędów
   „czasem”: wyliczona liczba czystych przebiegów).

## Środowisko serwera (przeczytaj raz)

`ptrace_scope=1` – podłączenie tylko do procesów potomnych (inaczej sudo z pełną ścieżką narzędzia);
`perf_event_paranoid=4` – **rr nie działa**; zrzuty pamięci przechwytuje apport; `~` zamknięty do
zapisu; Go wymaga `. /etc/profile.d/51-danaco-cache.sh`; ASan potrzebuje `ASAN_SYMBOLIZER_PATH`.
Szczegóły i obejścia: `references/srodowisko-serwera.md`. Narzędzia: gdb 17.1, lldb 21, dlv, py-spy
0.4.2, valgrind 3.26, clang 21 (sanitizery), memray, heaptrack, gcore.

## Przepisy

### A. Program pada (C/C++/Rust) albo „dziwne znaki/wartości”
```bash
bash scripts/awaria-natywna.sh --zrodlo prog.c -- ./prog args     # gdb → valgrind → ASan
gdb -q -batch -ex 'break main' -ex run -ex 'watch -l obiekt.pole' -ex continue -ex bt --args ./prog
```
Decyzje: gdb pokazuje awarię w libc → przyczyna wcześniej (valgrind/ASan); zła wartość bez awarii →
watchpoint na jej adresie od startu (zamiast `rr reverse-continue`). `examples/01-…`, `02-…`,
`references/natywne.md`.

### B. Proces wisi / zjada CPU (dowolny język)
```bash
bash scripts/zrzut-stosu.sh PID 3
```
Dwa zrzuty + zużycie CPU: te same stosy i 0% CPU → zawieszenie (szukaj wzajemnego czekania),
te same stosy i ~100% → pętla, różne stosy → praca (profiluj). `examples/03-…`.

### C. Test / błąd „czasem”
```bash
SEED_ENV=ZIARNO bash scripts/powtarzaj.sh 200 -j 6 -- polecenie_testu
```
Częstość z przedziałem 95%, log i ziarno pierwszej porażki, liczba przebiegów potrzebna po poprawce.
Go: `go test -race -count=1`; C: `-fsanitize=thread`; Python: wątki/asyncio – stan współdzielony.
`references/metoda.md` (sekcja niedeterminizm), `examples/04-…` A–B.

### D. Ogromne wejście wywołuje błąd
```bash
python3 scripts/minimalizuj.py wejscie.txt min.txt --tekst "TenSamBłąd" -- program {}
```
`--tekst`/`--kod` – minimalizacja trzyma się TEGO SAMEGO błędu. 800 wierszy → 2 w 46 uruchomieniach.

### E. „Wczoraj działało”
```bash
bash scripts/bisect-auto.sh DOBRY_TAG -- "polecenie budowania" "polecenie testu"
```
Niebudujące się commity pomijane (125); wynik nierozstrzygnięty zgłaszany uczciwie.

### F. Python i Go – narzędzia dnia codziennego
`py-spy dump/top/record`, `pdb`, `pytest --pdb`, `memray`; `dlv debug/test/attach/core`,
`GOTRACEBACK`, `-race` – `references/python-i-go.md`. Uwaga: `kill -QUIT` na Go kończy proces.

## Kryteria jakości efektu (kiedy debugowanie jest skończone)

| Kryterium | Dowód |
|---|---|
| odtworzenie | polecenie (i ziarno) w opisie poprawki |
| przyczyna | jedno zdanie „X, bo Y, więc Z” + miejsce w kodzie (plik:linia) |
| test regresji | czerwony przed poprawką, zielony po (dla pamięci: pod ASan/valgrind) |
| błąd „czasem” | 0 porażek w liczbie przebiegów z `powtarzaj.sh` |
| zasięg | ten sam wzorzec sprawdzony w reszcie kodu (`ast-grep run -p … -l …`) |
| porządek | brak `breakpoint()`, `dbg!`, `console.log`, plików z `$TMPDIR` w repozytorium |

## Lista kontrolna

- [ ] Mam polecenie odtwarzające (albo pomiar częstości i ziarno).
- [ ] Zawęziłem: minimalne wejście / commit / jeden test.
- [ ] Obserwacja instrumentem, nie domysł; hipoteza sprawdzona także „na obalenie”.
- [ ] Poprawiona przyczyna, nie objaw; test regresji czerwony→zielony.
- [ ] Pomiar po poprawce (przebiegi, `-race`, ASan) czysty.
- [ ] Ten sam wzorzec gdzie indziej sprawdzony; ślady debugowania usunięte.

## Łańcuchy z innymi programami katalogu

`ast-grep` (ten sam błąd w innych miejscach, reguła zakazująca wzorca), `profilery-wydajnosci`
(gdy „wisi” okazuje się „wolno”), `semgrep`/`eslint` (reguła zapobiegająca), testy: `vitest`,
`pytest`, `testy-mutacyjne-i-pokrycie` (czy test regresji naprawdę łapie błąd), `hyperfine`
(czy poprawka nie spowolniła), `serena` (nawigacja do definicji/odwołań w dużym kodzie).

## Nawigacja po pakiecie

| Sytuacja | Plik |
|---|---|
| od czego zacząć, wybór narzędzia, czytanie stosów, pułapki | `references/metoda.md` |
| ograniczenia serwera (ptrace, rr, apport, sudo) | `references/srodowisko-serwera.md` |
| C/C++/Rust: gdb, watchpoint, valgrind, ASan, wątki | `references/natywne.md`, `scripts/awaria-natywna.sh` |
| Python i Go | `references/python-i-go.md` |
| proces wisi / CPU 100% | `scripts/zrzut-stosu.sh`, `examples/03-…` |
| błąd „czasem” | `scripts/powtarzaj.sh`, `examples/04-…` |
| minimalne wejście | `scripts/minimalizuj.py` |
| regresja w historii | `scripts/bisect-auto.sh` |
| programy z błędami do ćwiczeń | `examples/pliki/` (bufor.c, nadpis.c, zawis.c, zakleszczenie.py, petla.py, parsuj.py, test_kolejka_wyscig.py, licznik_test.go) |

Wszystkie skrypty i przykłady uruchomione na tym serwerze 02.10.2026.
