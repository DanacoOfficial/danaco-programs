---
name: python-mitsuba
description: "Mitsuba 3.9.1 w Pythonie (wariant llvm_ad_rgb na CPU): fizycznie poprawny render produktu ze szkła, metalu i tworzyw sztucznych, scena jako słownik Pythona (mi.load_dict) albo plik XML (mi.load_file). Sięgaj po python-mitsuba przy „packshot szkła”, „render metalu z realistycznymi odbiciami”, „lakier, plastik, materiał marki w kolorze #HEX”, „render kontrolny materiału”, „seria wariantów koloru tego samego ujęcia”, „oświetlenie HDRI w renderze z kodu”. Nie do scen z gotowymi dodatkami produktowymi i animacją (to blender), nie do samego podglądu modelu (to f3d)."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program python-mitsuba (Mitsuba 3 i Dr.Jit): BSD-3-Clause"
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-3d, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0029
  program: python-mitsuba
  dziedzina: 3d
  plik: SKILL.md
  wersja-programu: "3.9.1"
---

# python-mitsuba — fizyczny render produktu (Mitsuba 3, CPU)

## Spis treści

1. Kiedy Mitsuba, a kiedy inny program
2. Uruchamianie
3. Szybka próba materiału: scripts/produkt.py
4. Przegląd API istotnych w praktyce
5. Przepisy
6. Najczęstsze pułapki
7. Łączenie z innymi programami i weryfikacja wyniku
8. Licencja programu
9. Procedury krok po kroku
10. Słownik pojęć
11. Najczęstsze pytania
12. Lista kontrolna przed oddaniem
13. Pliki paczki

## 1. Kiedy Mitsuba, a kiedy inny program

`python-mitsuba` to Python 3.12 z biblioteką Mitsuba 3 w wersji 3.9.1.
Pod spodem pracuje silnik JIT Dr.Jit.
Program rysuje obrazy metodą śledzenia ścieżek.
Dzięki temu szkło załamuje światło, metal odbija otoczenie, a lakier ma prawdziwe odblaski.
Scenę opisujesz w kodzie (słownik Pythona) albo wczytujesz z pliku XML.

| Zadanie | Wybór |
|---|---|
| wierny materiał: szkło (załamanie, kaustyki), metale wg danych spektralnych, plastik i lakier, scena z kodu | `python-mitsuba` |
| seria wariantów koloru lub materiału tego samego ujęcia | `python-mitsuba` z `mi.traverse` |
| packshot z modelem klienta, tło z łukiem, gotowe rigi światła, animacja | `blender` (Cycles) |
| wiele ujęć, dane syntetyczne | `blenderproc` |
| szybki podgląd modelu | `f3d` |
| inny fizyczny renderer scen w formacie pbrt | `pbrt` |

### Warianty obliczeniowe

- Wariant obliczeniowy to **`llvm_ad_rgb`** (JIT LLVM, wielowątkowy, CPU).
- Warianty `cuda_*` są wkompilowane, ale serwer nie ma GPU.
- Użycie wariantu `cuda_*` kończy się błędem `ImportError … CUDA backend hasn't been initialized`.
- Wariant `scalar_rgb` jest jednowątkowy, służy do debugowania i jest około 2,5 raza wolniejszy.
- Dostępny jest też `llvm_ad_spectral` (dyspersja w szkle, metale spektralne) i warianty polaryzacyjne.

## 2. Uruchamianie

Polecenie `/danaco-nexus/danaco-programs/bin/python-mitsuba` to Python 3.12 z pakietami `mitsuba`, `drjit`, `numpy` i `pillow`.
Uruchamiasz je po nazwie w Bash.

```bash
python-mitsuba -c "import mitsuba as mi; mi.set_variant('llvm_ad_rgb')"
python-mitsuba /danaco-nexus/danaco-programs/3d/mitsuba/program/przyklad-produkt.py llvm_ad_rgb wynik.png
nice -n 19 python-mitsuba "$SKILL_DIR/scripts/produkt.py" "plastik:#E30613:0.05" kula.png --spp 256
```

Znaczenie wierszy:

- pierwszy wiersz to test środowiska;
- drugi to scena z rejestru (około 0,9 s);
- trzeci to próba materiału (rozdział 3).

### Wątki: render jest związany obliczeniowo

Ta sama scena (512 spp, 960×640), zmienna tylko liczba wątków:

| Wątki | Czas |
|---|---|
| 1 | 41,222 s |
| 16 | 3,579 s |
| 32 (domyślnie na serwerze) | 2,689 s |

- Przyspieszenie między 1 a 32 wątkami to około 15 razy.
- Nie zmniejszaj `drjit.set_thread_count()` bez powodu.
- Zmniejszaj liczbę wątków tylko po to, by oddać rdzenie równoległemu zadaniu kosztem czasu renderu.
- Na współdzielonym serwerze ustaw 8 wątków: `dr.set_thread_count(8)`, w `produkt.py` opcja `--watki`.
- Uruchamiaj pod `nice -n 19`.
- Aktualną liczbę wątków sprawdzisz poleceniem `python-mitsuba -c "import drjit as dr; print(dr.thread_count())"`.

### Szacowanie czasu

Czas jest w przybliżeniu liniowy w spp i w liczbie pikseli.
Postępowanie:

1. Wyrenderuj mały test: 16–64 spp, ewentualnie połowa rozdzielczości.
2. Zmierz czas z wymuszeniem ewaluacji w mierzonym bloku, inaczej wynik jest bezwartościowy (patrz `references/pulapki-api.md`).
3. Przeskaluj: czas finału ≈ czas testu × (spp finału / spp testu) × (piksele finału / piksele testu).
4. Uruchom finał pod `nice -n 19 ionice -c3 timeout …` z limitem większym od szacunku.

Przykład: scena tej samej klasy (512 spp, 960×640, 32 wątki) zmierzona poprawnie, ze stoperem zatrzymanym po `np.array(img).mean()`, dała 2,616 s.

```bash przepis
# limit: 600
python-mitsuba "$SKILL_DIR/scripts/produkt.py" metal:Cu:0.2 miedz.png --spp 32 --szer 320 --wys 240 --watki 4
test -s miedz.png && echo plik-utworzony
# oczekiwane: miedz.png: 320x240, 32 spp
# oczekiwane: plik-utworzony
```

Przepis pokazuje ustawienie liczby wątków opcją `--watki` przy małym teście.
Jego czas zależy od obciążenia serwera i nie jest wzorcem do skalowania.

### Zasady pracy

- `mi.set_variant(...)` wołaj przed jakimkolwiek `load_dict` i `load_file`.
- Wariant `llvm_ad_rgb` kompiluje kernel przy pierwszym uruchomieniu, więc pierwszy render trwa dłużej niż kolejne.
- Ciężki proces na współdzielonym serwerze uruchamiaj jako `nice -n 19 ionice -c3 timeout 600`.
- Ustaw `dr.set_thread_count(8)`; domyślnie program bierze 32 wątki, czyli cały serwer.
- Czas skaluje się prawie liniowo z wątkami (tabela w `references/szum-i-wydajnosc.md`).
- Czas jest w przybliżeniu liniowy w liczbie próbek na piksel (spp) i liczbie pikseli.
- Zmierz czas przy 16–64 spp i przeskaluj na docelową liczbę próbek.
- Sceny XML Mitsuby są inne niż sceny Blendera; nie zamieniaj jednych na drugie bez konwersji.

## 3. Szybka próba materiału: scripts/produkt.py

Skrypt `$SKILL_DIR/scripts/produkt.py` renderuje kulę (albo model OBJ) na szarej podłodze w oświetleniu HDRI.

Ustawienia skryptu:

- `max_depth` równe 12;
- domyślnie 8 wątków;
- kolory hex przeliczane z sRGB na liniowe.

Składnia:

```
python-mitsuba $SKILL_DIR/scripts/produkt.py MATERIAL WYJSCIE.png [--spp 256] [--szer 800] [--wys 600] [--hdri plik.hdr] [--obj model.obj] [--watki 8]
python-mitsuba $SKILL_DIR/scripts/produkt.py --kolor-liniowy '#E30613'
```

| MATERIAL | Znaczenie | Typ BSDF w Mitsubie |
|---|---|---|
| `szklo` albo `szklo:1.33` | szkło, opcjonalnie z podanym współczynnikiem załamania (domyślnie 1,5) | `dielectric` |
| `metal:Au` albo `metal:Cu:0.15` | metal ze spektralnej tabeli (`Au`, `Ag`, `Cu`, `Al`, `Cr`), opcjonalnie z chropowatością `alpha` (domyślnie 0,1) | `roughconductor` |
| `plastik:#E30613:0.05` | plastik lub lakier w kolorze hex, opcjonalnie z `alpha` (domyślnie 0,1) | `roughplastic` |
| `mat:#7C5CFF` | powierzchnia matowa w kolorze hex | `diffuse` |

### Zachowanie skryptu

- Skrypt kończy działanie po zapisie pliku.
- Drukuje jeden wiersz z rozmiarem, spp i czasem.
- Czas jest liczony z wymuszeniem obliczeń (patrz `references/pulapki-api.md`).
- Wynik 400×300 przy 64 spp trwał 0,3 s.
- Przy seriach wariantów użyj `mi.traverse` zamiast wielokrotnego ładowania sceny.

## 4. Przegląd API istotnych w praktyce

| Wywołanie | Znaczenie |
|---|---|
| `mi.set_variant('llvm_ad_rgb')` | wybór backendu obliczeniowego, musi być pierwsze |
| `mi.variants()` | lista wkompilowanych wariantów (13 pozycji, także `cuda_*` mimo braku GPU) |
| `mi.load_dict({...})` | scena ze słownika Pythona, pełna kontrola programistyczna |
| `mi.load_file('scena.xml')` | scena z pliku XML w formacie Mitsuby |
| `mi.render(scene)` | render; zwraca leniwy tensor, patrz pułapka w rozdziale 6 |
| `mi.util.write_bitmap(sciezka, img)` | zapis do pliku (format wg rozszerzenia: `.png`, `.exr`); zapis jest asynchroniczny |
| `mi.traverse(scene)` | obiekt podobny do słownika z parametrami sceny do odczytu i edycji bez przeładowania |
| `drjit.set_thread_count(n)`, `drjit.thread_count()` | liczba wątków puli JIT, duży wpływ na czas |
| `drjit.eval(x)`, `np.array(img)` | wymuszenie pełnej ewaluacji leniwego tensora |

### Typy BSDF użyte w przykładach

- `dielectric` — szkło;
- `roughconductor` — metal, `alpha` to chropowatość;
- `roughplastic` — plastik i lakier;
- `diffuse` — powierzchnia matowa.

Integrator we wszystkich próbach to `path` (śledzenie ścieżek).
Parametr `max_depth` oznacza liczbę odbić.

### 4.1. Ściągawka parametrów według materiału

Wartości poniżej zmierzono i oceniono wzrokowo na tym serwerze; uzasadnienie i liczby są w plikach tematycznych.

Szkło (`dielectric`):

- `max_depth` 12–16, bo butelka i szklanka mają cztery granice na przejście;
- współczynniki załamania: szkło 1,5, woda 1,33, akryl 1,49, diament 2,42;
- cienka szyba bez przesunięcia obrazu: `thindielectric`;
- co najmniej 1024 spp, do druku co najmniej 2048 z podziałem na przebiegi.

Metal (`roughconductor`):

- `max_depth` 8;
- materiały spektralne `Au`, `Ag`, `Cu`, `Al`, `Cr`;
- `alpha` 0,01–0,05: polerowany lub chrom;
- `alpha` 0,1–0,2: szczotkowany lub satyna;
- `alpha` 0,3–0,5: mat;
- własny kolor metalu: `material: "none"` i `specular_reflectance` w wartościach liniowych;
- 256–512 spp.

Plastik i lakier (`roughplastic`):

- `max_depth` 8;
- `alpha` 0,02: lakier fortepianowy z ostrymi odbiciami;
- `alpha` 0,15: satyna;
- `alpha` 0,4: plastik matowy;
- 256–512 spp.

Powierzchnie matowe, tkaniny, skóra, papier:

- BSDF `diffuse`, ewentualnie z mapą normalnych;
- Mitsuba nie ma gotowego modelu tkaniny.

### 4.2. Oświetlenie i format wyniku

- Do połyskliwych materiałów użyj emitera `envmap` z mapą HDRI zamiast świateł punktowych.
- Mapy HDRI Poly Haven 2K (licencja CC0) leżą w `/danaco-nexus/danaco-programs/zasoby/media/blender/polyhaven-hdri-pelne/`.
- Film `hdrfilm` daje liniowy obraz HDR.
- `write_bitmap("x.exr", img)` zachowuje cały zakres, więc nadaje się do korekty i kompozycji.
- `.png` to sRGB 8-bitowy z przycięciem jasnych miejsc, więc odblaski mogą się prześwietlić.
- Do kompozycji z tłem zapisuj EXR, do podglądu PNG.

## 5. Przepisy

Przepisy uruchamiają się w pustym katalogu.
Materiałowe używają oświetlenia z mapy HDRI z zasobów serwera, którą `produkt.py` wczytuje domyślnie.
Dalsze przepisy (kolor, szkło, błędy wejścia) leżą w plikach tematycznych.

### 5.1. Środowisko i scena z rejestru

```bash przepis
# limit: 600
python-mitsuba -c "import mitsuba as mi; mi.set_variant('llvm_ad_rgb'); print('wariant ustawiony')"
python-mitsuba /danaco-nexus/danaco-programs/3d/mitsuba/program/przyklad-produkt.py llvm_ad_rgb wynik.png
test -s wynik.png && echo plik-utworzony
# oczekiwane: wariant ustawiony
# oczekiwane: plik-utworzony
```

Pierwszy wiersz sprawdza, że `mitsuba` się importuje i wariant `llvm_ad_rgb` jest dostępny.
Drugi renderuje przykładową scenę produktu z rejestru.

### 5.2. Lakier w kolorze marki

```bash przepis
# limit: 600
python-mitsuba "$SKILL_DIR/scripts/produkt.py" "plastik:#E30613:0.05" kula.png --spp 64 --szer 400 --wys 300
test -s kula.png && echo plik-utworzony
# oczekiwane: kula.png: 400x300, 64 spp
# oczekiwane: plik-utworzony
```

Wartość `alpha` równa 0,05 to lakier o ostrych odbiciach.
Proces Pythona kończy się przed sprawdzeniem pliku, więc zapis asynchroniczny jest już zakończony.

### 5.3. Złoto szczotkowane

```bash przepis
# limit: 600
python-mitsuba "$SKILL_DIR/scripts/produkt.py" metal:Au:0.15 zloto.png --spp 64 --szer 400 --wys 300
test -s zloto.png && echo plik-utworzony
# oczekiwane: plik-utworzony
```

Kolor metalu wynika z tabeli spektralnej `Au`, nie z podanego RGB.

### 5.4. Szkło o współczynniku załamania wody

```bash przepis
# limit: 600
python-mitsuba "$SKILL_DIR/scripts/produkt.py" szklo:1.33 woda.png --spp 128 --szer 400 --wys 300
test -s woda.png && echo plik-utworzony
# oczekiwane: woda.png: 400x300, 128 spp
# oczekiwane: plik-utworzony
```

Skrypt `produkt.py` ustawia `max_depth` 12, więc pełna kula ze szkła jest policzona poprawnie.
Uzasadnienie leży w `references/materialy-i-swiatlo.md`.

### 5.5. Pozostałe przepisy paczki

Kolejne przepisy leżą przy tematach, których dotyczą:

- materiały, kolor i oświetlenie: `references/materialy-i-swiatlo.md`;
- szum, liczba próbek, wątki i czas: `references/szum-i-wydajnosc.md`;
- czas mierzony poprawnie, zapis pliku, `mi.traverse`, błędy wejścia: `references/pulapki-api.md`.

## 6. Najczęstsze pułapki

Pełne opisy z pomiarami są w `references/pulapki-api.md` i `references/szum-i-wydajnosc.md`.
Najważniejsze:

- **`mi.render()` jest leniwy.** Pomiar czasu wokół samego `mi.render()` kłamie; ewaluację trzeba wymusić wewnątrz mierzonego bloku.
- **`write_bitmap` zapisuje w tle.** Plik może jeszcze nie istnieć w chwili, gdy funkcja wraca; przetwarzaj go dopiero po zakończeniu procesu Pythona.
- **Kolory RGB w `llvm_ad_rgb` są liniowe.** Podanie wprost wartości sRGB daje kolor jaśniejszy i różowy; hex trzeba przeliczyć.
- **`max_depth` poniżej 4 ucina szkło.** Górna połowa kuli wychodzi czarna.
- **Brak odszumiacza.** OptiX nie działa bez CUDA; szkło wymaga co najmniej 1024 spp.
- **Bardzo wysokie spp przy dużej rozdzielczości potrafi zakończyć się `RuntimeError`.** Obejście: kilka mniejszych renderów uśrednionych w numpy.
- **Nie zmniejszaj liczby wątków bez powodu.** Render jest związany obliczeniowo, 1 wątek to około 15 razy dłuższy czas niż 32.

### Szybka tabela objawów

| Objaw | Pierwsza rzecz do sprawdzenia |
|---|---|
| czas renderu bliski zeru | pomiar bez wymuszenia ewaluacji (`drjit.eval`) |
| brak pliku tuż po zapisie | zapis asynchroniczny; poczekaj na koniec procesu |
| kolor różowy i jasny | wartości sRGB zamiast liniowych |
| czarna górna połowa szklanej kuli | `max_depth` poniżej 4 |
| `ImportError … CUDA backend` | wybrany wariant `cuda_*` na serwerze bez GPU |
| render zajmuje cały serwer | brak `dr.set_thread_count(8)` i `nice` |

## 7. Łączenie z innymi programami i weryfikacja wyniku

### Łańcuch packshotu produktowego

1. Opis materiału i koloru klienta.
2. Scena `mi.load_dict` (wzorzec: `scripts/produkt.py`).
3. Seria wariantów kolorystycznych przez `mi.traverse()` bez przeładowania geometrii.
4. `magick` i `oxipng` (końcowa optymalizacja PNG).
5. Ocena podobieństwa metryką SSIMULACRA2: dla szkła co najmniej 75 względem renderu z czterokrotnie większą liczbą próbek.

### Łańcuch z docelową rozdzielczością

1. Mały render testowy (16–64 spp).
2. Decyzja o docelowym spp i rozdzielczości na podstawie zmierzonego skalowania.
3. Pełny render pod `nice` i `timeout` z limitem dobranym do szacunku.

### Weryfikacja wyniku bez okna

- `file wynik.png` potwierdza rozdzielczość i głębię bitową (na przykład „PNG image data, 960 x 640, 8-bit/color RGB”).
- Odczyt średniej jasności i zakresu wartości przez `python-mitsuba -c` z numpy (`arr.mean()`, `arr.min()`, `arr.max()`) wykrywa całkowicie czarną lub białą klatkę po błędzie sceny.
- Przed przekazaniem pliku dalej poczekaj na zakończenie procesu Pythona (albo `time.sleep(1)` po ostatnim `write_bitmap`).

## 8. Licencja programu

**Mitsuba 3** i **Dr.Jit** (silnik JIT pod spodem) mają licencję **BSD 3-Clause** (Wenzel Jakob, EPFL).
Licencję potwierdzono wprost z pliku `LICENSE` w obu pakietach.

Licencja pozwala na:

- dowolne użycie, w tym komercyjne;
- modyfikację;
- redystrybucję.

Warunki:

- zachowanie noty o prawach autorskich;
- brak używania nazwy autora do promocji pochodnych produktów bez zgody.

Renderów wygenerowanych tym narzędziem nie dotyczą żadne ograniczenia komercyjnego użycia.

## 9. Procedury krok po kroku

### 9.1. Próba materiału

1. Wybierz materiał z tabeli w rozdziale 3 (`szklo`, `metal`, `plastik`, `mat`).
2. Uruchom `python-mitsuba "$SKILL_DIR/scripts/produkt.py" MATERIAL wynik.png --spp 64 --szer 400 --wys 300`.
3. Odczytaj wiersz z rozmiarem, spp i czasem.
4. Sprawdź `test -s wynik.png` i `file wynik.png`.
5. Obejrzyj obraz; dopiero potem zwiększ spp.

### 9.2. Kolor marki w lakierze

1. Przelicz kolor hex na liniowy: `python-mitsuba "$SKILL_DIR/scripts/produkt.py" --kolor-liniowy '#E30613'`.
2. Użyj `plastik:#E30613:0.05` w skrypcie albo wartości liniowych we własnej scenie `load_dict`.
3. Porównaj wynik z wzorem kolorystycznym klienta.

### 9.3. Szacowanie czasu finału

1. Wyrenderuj próbę przy 16–64 spp i zmierz czas z wymuszeniem ewaluacji.
2. Przeskaluj czas liniowo do docelowej liczby próbek i pikseli.
3. Dobierz `timeout` z zapasem.
4. Uruchom finał pod `nice -n 19 ionice -c3`.

### 9.4. Seria wariantów koloru

1. Załaduj scenę raz przez `mi.load_dict`.
2. Pobierz parametry przez `mi.traverse(scene)`.
3. Zmieniaj kolor w parametrach i renderuj kolejne obrazy bez przeładowania geometrii.
4. Zapisuj każdy obraz osobnym `write_bitmap` i poczekaj na koniec procesu.

### 9.5. Szkło bez szumu

1. Ustaw `max_depth` na co najmniej 12.
2. Użyj co najmniej 1024 spp, bo odszumiacza nie ma.
3. Przy błędzie `RuntimeError` dla bardzo wysokiego spp zrób kilka mniejszych renderów i uśrednij je w numpy.

### 9.6. Diagnoza nieudanego renderu

1. Obraz całkowicie czarny albo biały: policz `arr.mean()`, `arr.min()`, `arr.max()` i sprawdź scenę.
2. Górna połowa szklanej kuli czarna: podnieś `max_depth` do 12.
3. Kolor jaśniejszy i różowy niż wzór: przelicz wartości sRGB na liniowe.
4. Plik nie istnieje tuż po zapisie: poczekaj na koniec procesu Pythona.
5. Czas zbliżony do zera: zmierz ponownie z wymuszeniem ewaluacji.
6. `ImportError … CUDA backend`: ustaw wariant `llvm_ad_rgb`.
7. `RuntimeError` przy bardzo wysokim spp: podziel render na kilka mniejszych i uśrednij w numpy.
8. Ziarnistość szkła: zwiększ spp do 1024 lub więcej, odszumiacza nie ma.

## 10. Słownik pojęć

| Pojęcie | Znaczenie |
|---|---|
| spp | liczba próbek na piksel |
| wariant | backend obliczeniowy Mitsuby, np. `llvm_ad_rgb` |
| BSDF | opis odbicia światła od powierzchni (materiał) |
| `max_depth` | największa liczba odbić śledzonej ścieżki |
| `alpha` | chropowatość powierzchni w BSDF `roughconductor` i `roughplastic` |
| HDRI | mapa otoczenia dająca światło i odbicia |
| leniwy tensor | wynik `mi.render()`, obliczany dopiero przy ewaluacji |
| `mi.traverse` | dostęp do parametrów załadowanej sceny |

## 11. Najczęstsze pytania

**Czy mogę użyć GPU?**
Nie. Warianty `cuda_*` są wkompilowane, ale serwer nie ma GPU.

**Jaki wariant wybrać?**
`llvm_ad_rgb`. Do dyspersji w szkle i metali spektralnych służy `llvm_ad_spectral`.

**Dlaczego pierwszy render trwa dłużej?**
Wariant `llvm_ad_rgb` kompiluje kernel przy pierwszym uruchomieniu.

**Dlaczego kolor wyszedł blady i różowy?**
W `llvm_ad_rgb` kolory są liniowe; hex trzeba przeliczyć z sRGB.

**Ile wątków ustawić?**
8 na serwerze współdzielonym. Domyślne 32 zajmuje cały serwer.

**Czy sceny z Blendera zadziałają?**
Nie bez konwersji. Sceny XML Mitsuby są inne niż sceny Blendera.

**Do czego użyć Blendera, a do czego Mitsuby?**
Packshot z gotowymi rigami światła i animacja to `blender`; wierny materiał z kodu to `python-mitsuba`.

## 12. Lista kontrolna przed oddaniem

- [ ] Wariant ustawiony przed `load_dict` i `load_file`.
- [ ] Liczba wątków ograniczona, proces pod `nice` i `timeout`.
- [ ] Kolory przeliczone na liniowe.
- [ ] `max_depth` co najmniej 12 dla szkła.
- [ ] Czas mierzony z wymuszeniem ewaluacji.
- [ ] Plik sprawdzony po zakończeniu procesu: `test -s` i `file`.
- [ ] Obraz obejrzany, a nie tylko zmierzony.
- [ ] Pliki próbne usunięte poleceniem `rm`.

## 13. Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [references/materialy-i-swiatlo.md](references/materialy-i-swiatlo.md) | gdy dobierasz materiał (szkło, metal, plastik, lakier), kolor marki, oświetlenie HDRI i format wyniku |
| [references/szum-i-wydajnosc.md](references/szum-i-wydajnosc.md) | gdy planujesz liczbę próbek, walczysz z szumem w szkle albo z błędem przy bardzo wysokim spp |
| [references/pulapki-api.md](references/pulapki-api.md) | gdy mierzysz czas, zapisujesz plik, edytujesz parametry sceny przez `mi.traverse` albo analizujesz błąd wejścia |
| [scripts/produkt.py](scripts/produkt.py) | gdy potrzebujesz szybkiej próby materiału albo przeliczenia koloru hex na liniowy |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-mitsuba` · danaco-id-0029 · plik `SKILL.md`
