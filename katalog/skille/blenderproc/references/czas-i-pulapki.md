---
skill: blenderproc
danaco-id: danaco-id-0011
program: blenderproc
plik: references/czas-i-pulapki.md
temat: "Koszt czasu renderu, ograniczanie zasobów oraz tablica objawów i napraw w blenderproc i mockup"
---

# Koszt czasu, zasoby i typowe błędy

## Kiedy czytać ten plik

Czytaj ten plik przed zleceniem dłuższej serii renderów, gdy render trwa dłużej, niż wynika z oczekiwań,
albo gdy wynik odbiega od zamierzonego (kolor, blat, tłoczenie, pusty podgląd głębi, błąd wyodrębniania
map). Zawiera pomiary czasów z 02.10.2026 i tablicę objaw–przyczyna–naprawa.

## Spis treści

1. Pomiary czasu
2. Wnioski dla planowania
3. Ograniczanie zasobów
4. Tablica objawów
5. Polecenia, których nie używać

## 1. Pomiary czasu

Zmierzono 02.10.2026:

| Przypadek | Czas całkowity |
|---|---|
| `blenderproc --help`, `mockup`, `mockup X --help` | 0,002–0,07 s (bez Blendera) |
| błąd argumentu w scenie (`argparse` przed `bproc.init()`) | około 1,4 s |
| prosta scena, 1 ujęcie | 3,35 s (render 0,13 s, reszta to start Blendera) |
| ta sama scena, 8 ujęć w jednym `render()` | 4,32 s (render 0,83 s) |
| `mockup wizytowka`, 64 próbki, 1600×1067 | około 6,2–7 s renderu plus około 1,5 s startu |
| `mockup wizytowka --probki 24 --szer 800 --wys 533` | około 1 s renderu |
| `blenderproc quickstart` | około 2,5 s |

## 2. Wnioski dla planowania

Start Blendera, około 3 s, dominuje przy prostych scenach. Z tego wynikają trzy zasady.

1. **Serię wariantów rób w jednym skrypcie.** Osiem ujęć w jednym przebiegu to 4,3 s, osiem osobnych
   wywołań to około 27 s.
2. **Sprawdzaj argumenty przed startem sceny.** Błąd wykryty przez `argparse` przed `bproc.init()` kosztuje
   około 1,4 s, a nie pełny start.
3. **Podgląd rób małym kosztem, finał dużym.** Podgląd kompozycji w `mockup wizytowka` z 24 próbkami i
   rozdzielczością 800×533 trwa około 1 s renderu; pełny render w 1600×1067 to kilka sekund.
   Wszystkie ustawienia kadru i koloru ustal na podglądzie.

Jeżeli czas renderu własnej sceny rośnie ponad miarę, zacznij od obniżenia
`set_max_amount_of_samples` i podniesienia `set_noise_threshold`: render adaptacyjny przestaje
liczyć piksele, które już są czyste.

## 3. Ograniczanie zasobów

- Render ciężkiej sceny uruchamiaj jako `nice -n 19 ionice -c3 timeout 900 …`, a ciężki proces
  trzymaj w jednym egzemplarzu.
- Cycles bierze wszystkie rdzenie; ogranicz je w skrypcie:
  `scena.render.threads_mode = "FIXED"` i `scena.render.threads = 8`.
- Wywołuj z `env -u DISPLAY`, żeby nie zależeć od współdzielonego ekranu `:99`, który bywa zawieszony.
- Render działa na CPU (Cycles); program nie korzysta z GPU.
- Katalog Blendera `blenderproc` jest tylko do odczytu, więc dodawanie pakietów Pythona
  (`blenderproc pip install`) wykonuje wyłącznie administrator.

## 4. Tablica objawów

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| kolory marki przesunięte (różowa czerwień, oliwkowy żółty) | domyślny `Filmic` | `view_transform = "Standard"` i ekspozycja według bieli (`references/kolor-i-ekspozycja.md`) |
| biały papier bez faktury, tekst rozmyty | przepalenie przy `Standard` | ujemna `--ekspozycja` |
| płaski jasny blat zamiast drewna | literówka w `--blat`, bez komunikatu błędu | sprawdź nazwę poleceniem `ls` w `zasoby/3d/ambientcg` |
| `vis hdf5 --save x.jpg` nie zostawia pliku | `--save` tworzy katalog, w nim `0_colors.png` | szukaj pliku w katalogu |
| `extract hdf5` kończy się `FileNotFoundError` | brak katalogu wyjściowego | `mkdir -p` przed wywołaniem |
| bardzo długi czas serii | osobne wywołanie dla każdego wariantu | jeden skrypt, wiele póz kamery |
| tłoczenie widoczne na całej karcie | mapa normalnych z kolorowej grafiki | mapa normalnych z maski folii |
| czarny podgląd głębi | tło ma wartość 1e10 | maska `depth < 1e9` |
| `material.make_emissive` bez efektu | metoda nie dała emisji na nowym materiale | węzeł `ShaderNodeEmission` |
| pozy kamery kumulują się w pętli | brak czyszczenia między iteracjami | `bproc.utility.reset_keyframes()` |
| zbiór danych ma więcej plików niż oczekiwano | numeracja z `append_to_existing_output=True` trwa między uruchomieniami | nowy katalog dla nowego zbioru |
| skrypt nie uruchamia się zwykłym Pythonem | skrypt wymaga środowiska Blendera | `blenderproc run skrypt.py` |

## 5. Polecenia, których nie używać

- `blenderproc debug` otwiera okno graficzne Blendera, a na serwerze jest bezużyteczne.
- `blenderproc pip install` zmienia katalog Blendera używanego przez `blenderproc`, który jest tylko do
  odczytu; instalacje należą do administratora.

Szybkie sprawdzenie, czy program w ogóle odpowiada, bez uruchamiania Blendera:

```bash przepis
blenderproc --help >/dev/null 2>&1 && echo program-odpowiada
mockup >/dev/null 2>&1 && echo biblioteka-odpowiada
# oczekiwane: program-odpowiada
# oczekiwane: biblioteka-odpowiada
```

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `blenderproc` · danaco-id-0011 · plik `references/czas-i-pulapki.md`
