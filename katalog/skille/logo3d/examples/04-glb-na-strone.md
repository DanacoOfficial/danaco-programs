# Przykład 4: logo 3D na stronę (model-viewer / three.js)

**Zadanie.** Obracalne logo 3D w nagłówku strony, plik możliwie lekki.

**Polecenia.**
```bash
for si in 0.5 0.25 0.1; do bash scripts/glb-web.sh examples/logo-3d.svg brzoza-$si.glb $si -- --material zloto; done
```
**Wynik (01.10.2026):** eksport surowy 2 746 164 B, 113 224 trójkątów.

| `-si` | plik | trójkąty | RMSE podglądu vs bez uproszczenia |
|---|---|---|---|
| 0,5 | 231 672 B | 56 612 | 0,06% |
| 0,25 | 127 592 B | 28 306 | 0,15% |
| 0,1 | 59 168 B | 11 322 | 0,27% |

**Ocena i decyzja.** Wszystkie warianty wizualnie nieodróżnialne od pełnej siatki w podglądzie
800×450 (RMSE < 0,3%). Na stronę: `-si 0.25` (128 kB – 21× mniej niż surowy eksport); 0,1 tylko,
gdy logo jest małe (< 300 px), bo wąskie detale (wycięta żyłka 3/60 szerokości) upraszczają się
pierwsze. Uwaga przy weryfikacji: pierwsza wersja skryptu porównywała z surowym eksportem i
pokazywała 1,95% dla każdego `-si` – to różnica wnoszona przez sam gltfpack (materiał/normalne),
nie uproszczenie; baza porównania musi przejść ten sam proces.
