---
skill: colmap
danaco-id: danaco-id-0012
program: colmap
plik: references/potok-krok-po-kroku.md
temat: "Potok ręczny: ekstrakcja cech, dopasowanie, mapper, kontrola, eksport i diagnoza niepowodzeń"
---

# colmap: potok ręczny krok po kroku

## Kiedy czytać ten plik

Czytaj ten plik, gdy `automatic_reconstructor` nie dał modelu albo dał model niekompletny, gdy chcesz
sterować liczbą wątków i kolejnością etapów, gdy trzeba sprawdzić zestaw zdjęć przed kosztowną rekonstrukcją
albo gdy odczytujesz komunikaty programu. Potok ręczny składa się z tych samych etapów co automatyczny, lecz
po każdym etapie można zatrzymać pracę i obejrzeć stan bazy.

## Spis treści

1. Układ katalogów
2. Etap pierwszy: ekstrakcja cech
3. Etap drugi: dopasowanie
4. Etap trzeci: mapper
5. Etap czwarty: kontrola i eksport
6. Komunikaty programu i ich znaczenie
7. Zasady uruchamiania ciężkich etapów

## 1. Układ katalogów

Przyjmij jeden katalog roboczy na jedną serię zdjęć. W środku: katalog `zdjecia` z plikami wejściowymi,
plik bazy `db.db` i katalog `sparse` na modele. Baza danych rośnie wraz z liczbą zdjęć i par dopasowań.
Nie przenoś zdjęć po utworzeniu bazy: baza zapamiętuje nazwy plików względem `--image_path`, więc zmiana
nazw albo katalogu psuje późniejsze etapy. Gdy zestaw się zmienia (dochodzą zdjęcia), najprościej
założyć nowy katalog roboczy i powtórzyć etapy od początku. Skrypt `scripts/rekonstrukcja-sparse.sh`
wykonuje wszystkie trzy etapy z zachowaniem ograniczeń zasobów i przyjmuje dwa argumenty: katalog zdjęć
i katalog roboczy.

## 2. Etap pierwszy: ekstrakcja cech

```bash
mkdir -p praca
colmap feature_extractor --database_path praca/db.db --image_path zdjecia \
  --ImageReader.single_camera 1 --SiftExtraction.use_gpu 0
```

Etap jest szybki. W pomiarze na małym zestawie (13 obrazów 640x480) zajął 0,42 s i dał od 400 do 700
cech SIFT na obraz. Liczba cech to pierwszy wskaźnik przydatności zdjęć: obrazy z jednolitymi
powierzchniami, mgłą albo rozmyciem ruchu dają kilkadziesiąt cech i rekonstrukcja z nich zwykle się
rozpada. Dlatego przy dużej serii warto uruchomić sam ten etap na próbce kilku zdjęć i przeczytać w logu
liczbę cech (`Features: N`) przed zleceniem pełnego przebiegu. Opcję `--ImageReader.single_camera 1` dodaj
tylko wtedy, gdy wszystkie zdjęcia pochodzą z tego samego aparatu i obiektywu o stałej ogniskowej.

## 3. Etap drugi: dopasowanie

```bash
colmap exhaustive_matcher --database_path praca/db.db --SiftMatching.use_gpu 0
```

Dla serii uporządkowanej w kolejności fotografowania zamień pierwszą linię na `sequential_matcher` z tymi
samymi opcjami. Dopasowanie jest najcięższym etapem: w pomiarze `exhaustive_matcher` na 13 małych obrazach
zajął 2,4 s czasu rzeczywistego, ale 42,7 s łącznego czasu procesora, co oznacza pełne użycie wielu rdzeni.
Przy 24 zdjęciach jeden obrót i przy 48 zdjęciach dwa obroty całe przebiegi trwały odpowiednio 58 s i 131 s.
Wzrost jest szybszy niż liniowy, bo każde zdjęcie jest porównywane z każdym innym. Powyżej około 100 do
200 zdjęć przejdź na `sequential_matcher`, jeśli kolejność zdjęć na to pozwala.

Po dopasowaniu liczba par z wystarczającą liczbą zgodnych cech decyduje o powodzeniu mappera. W pomiarze
na gładkim obiekcie 18 par z 24 obrazów nie wystarczyło: mapper nie znalazł dobrej pary inicjalizującej.
Powód był w ubogiej fakturze i zbyt dużym kroku kątowym, a nie w błędzie programu.

## 4. Etap trzeci: mapper

```bash
mkdir -p praca/sparse
colmap mapper --database_path praca/db.db --image_path zdjecia --output_path praca/sparse
```

Mapper wybiera parę początkową, dokłada kolejne zdjęcia i dopracowuje pozycje kamer oraz punkty. Gdy
nie może dołożyć kolejnych zdjęć do bieżącego modelu, zapisuje go i zaczyna nowy od innej pary. Stąd
bierze się kilka katalogów w `praca/sparse`. Mapper próbuje wielu par początkowych po kolei, dlatego
komunikaty o odrzuconych próbach w logu nie świadczą jeszcze o porażce. Rozstrzyga końcowy stan
katalogu `praca/sparse` i wynik `model_analyzer`.

## 5. Etap czwarty: kontrola i eksport

```bash
colmap model_analyzer --path praca/sparse/0
colmap model_converter --input_path praca/sparse/0 --output_path chmura.ply --output_type PLY
```

Z `model_analyzer` odczytaj liczbę zarejestrowanych obrazów, liczbę punktów, średnią długość śladu i
średni błąd reprojekcji. Skrypt `scripts/ocena-modeli.sh` drukuje te liczby dla każdego modelu z katalogu
`sparse`, żeby od razu porównać modele. Progi akceptacji leżą w `references/jakosc-i-pomiary.md`.
Eksport PLY nadaje się do podglądu w `f3d`. Katalog modelu z niepustymi plikami `cameras.bin`,
`images.bin` i `points3D.bin` potwierdza, że cokolwiek zrekonstruowano; ich rozmiar to zwykle kilka do
kilkudziesięciu kilobajtów dla małych scen. Pusty albo nieistniejący katalog oznacza całkowitą porażkę.

## 6. Komunikaty programu i ich znaczenie

| Komunikat | Znaczenie | Co zrobić |
|---|---|---|
| `No good initial image pair found` | żadna para nie ma dość mocnej geometrii początkowej | zagęść pokrycie kątowe, dodaj zdjęcia z teksturą |
| `Discarding reconstruction` | model zbyt mały, żeby go zapisać | sprawdź, czy zestaw ma pokrycie 60 do 80% |
| `Failed to parse options - unrecognised option` | nazwa opcji nie istnieje w tej wersji | sprawdź pomoc podpolecenia (`-h`) |
| baner `without CUDA` | build bez GPU | zawsze podawaj opcje CPU |

Program potrafi zakończyć się kodem 0 mimo pustego wyniku. Powtarzające się komunikaty o braku pary
początkowej oznaczają porażkę nawet przy zerowym kodzie wyjścia, więc zawsze potwierdzaj wynik
poleceniem `model_analyzer`, a nie samym kodem wyjścia.

## 7. Zasady uruchamiania ciężkich etapów

Dopasowywanie i mapper są intensywne obliczeniowo, bo SIFT jest wielowątkowy z natury. Serwer jest
produkcyjny, więc stosuj trzy ograniczenia jednocześnie: `nice -n 19`, `ionice -c3` i `timeout 900`.
Uruchamiaj najwyżej jeden proces `colmap` naraz. Liczbę wątków ograniczają opcje
`--SiftExtraction.num_threads`, `--SiftMatching.num_threads` i `--Mapper.num_threads`; w pomiarach
z tabeli jakości użyto wartości 8. Przy przekroczeniu limitu czasu nie podnoś go bez zmniejszenia
zestawu: obniż jakość, skróć serię albo przejdź na `sequential_matcher`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `colmap` · danaco-id-0012 · plik `references/potok-krok-po-kroku.md`
