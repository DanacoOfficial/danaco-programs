# Przykład 3: proces „wisi” – zawieszenie czy pętla? (Python, C, Go)

```bash
python3 pliki/zakleszczenie.py & bash scripts/zrzut-stosu.sh $! 2
python3 pliki/petla.py & bash scripts/zrzut-stosu.sh $! 2
gcc -g -O0 -pthread pliki/zawis.c -o zawis && ./zawis & bash scripts/zrzut-stosu.sh $! 2
```
**Wyniki (02.10.2026; procesy nie są potomkami skryptu → skrypt użył `sudo -n` z pełną ścieżką):**

| Program | Stos (2 zrzuty co 2 s) | CPU | Ocena skryptu |
|---|---|---|---|
| zakleszczenie.py | oba wątki `przelew (zakleszczenie.py:6)`, `idle` | 0% | ZAWIESZENIE |
| petla.py | `szukaj (petla.py:5)`, `active+gil` | 102% | PĘTLA / długie obliczenie |
| zawis.c | `w1`/`w2` w `pthread_mutex_lock`, main w `pthread_join` | 0% | ZAWIESZENIE |
| Go (gozaw) | gorutyny w `sync.(*Mutex).Lock` z `main.przelew` (dlv attach) | 0% | ZAWIESZENIE |

Lekcja z budowy skryptu: pierwsza wersja oceniała tylko „te same stosy = zawieszenie” i pętlę
obliczeniową też nazwała zawieszeniem – rozstrzyga dopiero zużycie CPU między zrzutami.
Przyczyna zakleszczeń: dwie blokady brane w odwrotnej kolejności (`A→B` i `B→A`); poprawka – stała
globalna kolejność blokad albo jedna blokada.
**Pułapka Go:** `kill -QUIT` też drukuje stosy, ale kończy proces (kod 2) – nie na produkcji.
