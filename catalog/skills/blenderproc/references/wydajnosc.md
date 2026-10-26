---
skill: blenderproc
danaco-id: danaco-id-0011
program: blenderproc
plik: references/wydajnosc.md
temat: "Koszt czasu renderu: start Blendera, serie w jednym przebiegu, wątki, nice i limit czasu"
---

# Wydajność i koszt czasu

## Kiedy czytać ten plik

Czytaj go przed uruchomieniem serii renderów, gdy render trwa dłużej, niż się spodziewasz, gdy
planujesz wiele wariantów tej samej sceny albo gdy na serwerze pracuje już inny ciężki proces.

## Pomiary

| Przypadek | Czas całkowity |
|---|---|
| `blenderproc --help`, `mockup`, `mockup X --help` | 0,002 do 0,07 s (bez Blendera) |
| błąd argumentu w scenie (`argparse` przed `bproc.init()`) | około 1,4 s |
| prosta scena, 1 ujęcie | 3,35 s (render 0,13 s, reszta to start Blendera) |
| ta sama scena, 8 ujęć w jednym `render()` | 4,32 s (render 0,83 s) |
| `mockup wizytowka`, 64 próbki, 1600x1067 | około 6,2 do 7 s renderu i około 1,5 s startu |
| `mockup wizytowka --probki 24 --szer 800 --wys 533` | około 1 s renderu |

## Co z tego wynika

Start Blendera (około 3 s) dominuje przy prostych scenach. Samo renderowanie ujęcia kosztuje
ułamek sekundy. Dlatego:

1. Warianty tej samej sceny (inne pozy kamery, inne kolory, inne grafiki) buduj w jednym skrypcie
   i jednym wywołaniu `blenderproc run`. Osiem wariantów w jednym przebiegu to 4,3 s, osiem
   osobnych wywołań to około 27 s.
2. Błędy argumentów wyłapuj przed `bproc.init()`: `argparse` zgłasza błąd po około 1,4 s, a nie po
   pełnym starcie silnika.
3. Pomocy i listy scen szukaj poleceniami, które nie uruchamiają Blendera: `blenderproc --help`,
   `mockup`, `mockup X --help`.

## Liczba próbek i szum

- `bproc.renderer.set_max_amount_of_samples(n)` ustala górny limit próbek.
- `bproc.renderer.set_noise_threshold(0.01)` włącza próbkowanie adaptacyjne: na gładkich
  płaszczyznach render kończy się wcześniej. Scena wizytówki używa progu szumu 0,02.
- Podgląd kompozycji rób na 24 próbkach i w połowie rozdzielczości (około 1 s renderu), pełną
  jakość dopiero po zatwierdzeniu kadru.
- Plamy w cieniach i na folii w powiększeniu oznaczają za mało próbek.

## Wątki i priorytet

Cycles używa wszystkich rdzeni. Gdy serwer ma inne zadania, ogranicz wątki w skrypcie:

```python
bpy.context.scene.render.threads_mode = "FIXED"
bpy.context.scene.render.threads = 8
```

Ciężki render uruchamiaj z niskim priorytetem i limitem czasu, po jednym naraz:

```bash
env -u DISPLAY nice -n 19 ionice -c3 timeout 900 blenderproc run skrypt.py
```

- `env -u DISPLAY` omija współdzielony ekran `:99`, który bywa zawieszony.
- `nice -n 19` i `ionice -c3` oddają zasoby innym procesom.
- `timeout 900` zatrzymuje render, który się zawiesił.

## Decyzja: ile próbek i jaka rozdzielczość

| Cel | Próbki | Rozdzielczość | Uwaga |
|---|---|---|---|
| sprawdzenie kompozycji | 24 | połowa docelowej | około 1 s renderu w scenie wizytówki |
| wynik do prezentacji | 64 do 96 | docelowa | wartości domyślne sceny wizytówki: 96 |
| zbiór danych syntetycznych | tyle, ile potrzeba modelowi | zwykle mała | liczą się ilość i różnorodność ujęć |

## Typowe błędy kosztowe

- Osobne wywołanie na wariant: wielokrotnie dłuższy czas serii.
- Dwa ciężkie rendery naraz: oba zwalniają, bo Cycles zajmuje wszystkie rdzenie.
- Render pełnej jakości bez podglądu: poprawka kadru oznacza powtórzenie całego kosztu.
- Włączenie `blenderproc debug`: otwiera okno graficzne, na serwerze bezużyteczne.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `blenderproc` · danaco-id-0011 · plik `references/wydajnosc.md`
