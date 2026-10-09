# Profilowanie – objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `py-spy … --pid`: Permission Denied | ptrace_scope=1 | `py-spy record -- python …` (rodzic) albo `sudo /danaco-nexus/danaco-programs/bin/py-spy` |
| profil prawie pusty (kilkadziesiąt próbek) | program działa < 0,5 s | większe N / pętla powtórzeń, `-r 200` |
| `scalene skrypt.py` – błąd argumentów | wersja 2.x wymaga podkomendy | `scalene run …`, `scalene view …` |
| tabela scalene pełna `[1;34m` | kody kolorów w pliku/potoku | `sed -E 's/\x1b\[[0-9;]*m//g'` (skrypt robi to sam) |
| `perf`/`samply` odmawia | perf_event_paranoid=4 | `sudo /usr/bin/perf …` albo valgrind callgrind |
| brak `.cpuprofile` po serwerze Node | proces zabity bez wyjścia (`kill -9`, brak obsługi SIGINT) | `process.on('SIGINT', () => process.exit(0))` |
| 0x zostawił wiele MB plików | surowe logi V8 | usuń `isolate-*.log*` po wygenerowaniu HTML |
| benchmark Go bierze 32 rdzenie, wyniki skaczą | domyślne GOMAXPROCS | `GOMAXPROCS=8` (`profil-go.sh`) |
| zmienna skryptu „nieustawiona” po `. /etc/profile.d/51-danaco-cache.sh` | profil.d używa i usuwa własne zmienne (np. `K`) | nie nazywaj zmiennych `K` w skryptach źródłujących profil |
| „przyspieszenie” 1,05× | szum | `porownaj-czasy.sh` – t Welcha, więcej przebiegów |
| szybciej, ale inny wynik | optymalizacja zmieniła semantykę (zaokrąglenia, kolejność) | porównanie sum kontrolnych / test równoważności |
| optymalizacja funkcji z 3% czasu | brak profilu przed zmianą | Amdahl – zacznij od góry tabeli |
