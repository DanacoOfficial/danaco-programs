---
skill: perf
danaco-id: danaco-id-0812
program: perf
plik: references/wykres-plomieniowy.md
temat: "Wykres płomieniowy i zwinięte stosy: flamegraph z perf.data, czytanie szerokości, ranking tekstowy, różnica profili"
---

# Wykres płomieniowy i zwinięte stosy

## Kiedy czytać ten plik

Gdy profil ma trafić do raportu jako obraz, gdy chcesz policzyć udziały skryptem albo porównać dwa
profile. Narzędzia nie dublujemy: wykres robi program `flamegraph` (osobny wpis katalogu), a ta paczka
dodaje to, czego on nie ma — ranking tekstowy i różnicę profili.

## Wykres z `perf.data`

`profil.sh -w wykres.svg` robi cały przebieg. Ręcznie (plik musi należeć do konta, nie do roota):

```bash
sudo chown "$USER:" perf.data
flamegraph --perfdata perf.data --post-process 'tee stosy.folded' -o wykres.svg
```

`--post-process 'tee stosy.folded'` zapisuje zwinięte stosy: jeden wiersz to stos z ramkami po średniku,
spacja i waga (u nas waga to cykle). To wejście obu skryptów paczki.

## Jak czytać wykres

| Cecha | Znaczenie |
|---|---|
| szerokość ramki | udział łączny funkcji w próbkach |
| wolna przestrzeń nad ramką | czas własny funkcji (to, czego nie zajmują wołani) |
| szeroka ramka bez nic nad sobą | gorący liść: tu liczy procesor |
| wiele wąskich ramek obok siebie | rozproszony koszt; poszukaj wspólnego wołającego |
| kolory | tylko dla czytelności, bez znaczenia |

Wykres nie rozróżnia „często wołana krótka funkcja” od „rzadko wołana długa”. Liczbę wywołań daje
dopiero licznik w kodzie albo `uprobe` (`bpftrace`).

## Ranking tekstowy (bez przeglądarki)

```bash przepis-bez-uruchomienia
# powód: ilustracja z własnym plikiem stosy.folded z profil.sh
python3 "$SKILL_DIR/scripts/ranking-stosow.py" stosy.folded --ile 8 --pomin '^(\[unknown\]|0x)'
python3 "$SKILL_DIR/scripts/ranking-stosow.py" stosy.folded --lacznie --filtr py::
```

Sortowanie domyślne po czasie własnym; `--lacznie` po łącznym; `--pomin` odrzuca ramki szumu.

## Różnica dwóch profili

```bash przepis-bez-uruchomienia
# powód: ilustracja; działający przykład na plikach z assets jest w SKILL.md (przepis 4)
python3 "$SKILL_DIR/scripts/porownaj-profile.py" przed/stosy.folded po/stosy.folded
```

Wagi dwóch profili porównuj tylko przy tym samym obciążeniu i tej samej częstotliwości. Funkcja
oznaczona `[zniknęła]` to dowód, że poprawka usunęła gorącą ścieżkę (w próbie: `suma_kolumnami`
93,2% → 0, zamiast niej `suma_wierszami` 50,6%, całkowita waga 8,4 raza mniejsza). Dla
dwóch nagrań tego samego programu z tą samą funkcją działa też `perf diff przed.data po.data`;
przy zmienionych nazwach funkcji lepszy jest skrypt.

## Granice

- Nazwy ramek Pythona i Node (`py::funkcja:plik`, `JS:*funkcja`) generator wykresu gubi lub zniekształca
  (w próbie `[perf-PID.map]` zamiast funkcji). Dla Pythona czytaj `perf report --children` albo użyj
  `py-spy record` (gotowy SVG), dla Node `0x` (osobny wpis).
- Wykres z DWARF jest dokładniejszy, ale nagranie rośnie ponad 100 razy.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `perf` · danaco-id-0812 · plik `references/wykres-plomieniowy.md`
