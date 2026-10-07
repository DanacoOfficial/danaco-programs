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

## 1. Kiedy Mitsuba, a kiedy inny program

`python-mitsuba` to Python 3.12 z biblioteką Mitsuba 3 w wersji 3.9.1, a pod spodem z silnikiem JIT Dr.Jit. Rysuje obrazy metodą śledzenia ścieżek, więc szkło załamuje światło, metal odbija otoczenie, a lakier ma prawdziwe odblaski. Scenę opisujesz w kodzie (słownik Pythona) albo wczytujesz z pliku XML.

| Zadanie | Wybór |
|---|---|
| wierny materiał: szkło (załamanie, kaustyki), metale wg danych spektralnych, plastik i lakier, scena z kodu | `python-mitsuba` |
| seria wariantów koloru lub materiału tego samego ujęcia | `python-mitsuba` z `mi.traverse` |
| packshot z modelem klienta, tło z łukiem, gotowe rigi światła, animacja | `blender` (Cycles) |
| wiele ujęć, dane syntetyczne | `blenderproc` |
| szybki podgląd modelu | `f3d` |
| inny fizyczny renderer scen w formacie pbrt | `pbrt` |

Wariant obliczeniowy to **`llvm_ad_rgb`** (JIT LLVM, wielowątkowy, CPU). Warianty `cuda_*` są wkompilowane, ale serwer nie ma GPU i przy ich użyciu pojawia się `ImportError … CUDA backend hasn't been initialized`. Wariant `scalar_rgb` jest jednowątkowy, służy do debugowania i jest około 2,5 raza wolniejszy. Dostępny jest też `llvm_ad_spectral` (dyspersja w szkle, metale spektralne) i warianty polaryzacyjne.

## 2. Uruchamianie

Polecenie `/danaco/programy/bin/python-mitsuba` to Python 3.12 z pakietami `mitsuba`, `drjit`, `numpy` i `pillow`. Uruchamiasz je po nazwie w Bash.

```bash
python-mitsuba -c "import mitsuba as mi; mi.set_variant('llvm_ad_rgb')"
python-mitsuba /danaco/programy/3d/mitsuba/program/przyklad-produkt.py llvm_ad_rgb wynik.png
nice -n 19 python-mitsuba "$SKILL_DIR/scripts/produkt.py" "plastik:#E30613:0.05" kula.png --spp 256
```

Pierwszy wiersz to test środowiska, drugi to scena z rejestru (około 0,9 s), trzeci to próba materiału (rozdział 3). Zasady pracy:

- `mi.set_variant(...)` wołaj przed jakimkolwiek `load_dict` i `load_file`.
- Wariant `llvm_ad_rgb` kompiluje kernel przy pierwszym uruchomieniu, więc pierwszy render trwa dłużej niż kolejne.
- Ciężki proces na współdzielonym serwerze uruchamiaj jako `nice -n 19 ionice -c3 timeout 600` i ustaw `dr.set_thread_count(8)`; domyślnie program bierze 32 wątki, czyli cały serwer. Czas skaluje się prawie liniowo z wątkami (tabela w `references/szum-i-wydajnosc.md`).
- Czas jest w przybliżeniu liniowy w liczbie próbek na piksel (spp) i liczbie pikseli: zmierz przy 16–64 spp i przeskaluj.
- Sceny XML Mitsuby są inne niż sceny Blendera; nie zamieniaj jednych na drugie bez konwersji.

## 3. Szybka próba materiału: scripts/produkt.py

Skrypt `$SKILL_DIR/scripts/produkt.py` renderuje kulę (albo model OBJ) na szarej podłodze w oświetleniu HDRI: `max_depth` 12, domyślnie 8 wątków, kolory hex przeliczane z sRGB na liniowe. Składnia:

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

Skrypt kończy działanie po zapisie pliku i drukuje jeden wiersz z rozmiarem, spp i czasem (czas liczony z wymuszeniem obliczeń, patrz `references/pulapki-api.md`). Wynik 400×300 przy 64 spp trwał 0,3 s. Przy seriach wariantów użyj `mi.traverse` zamiast wielokrotnego ładowania sceny.

## 4. Przegląd API istotnych w praktyce

| Wywołanie | Znaczenie |
|---|---|
| `mi.set_variant('llvm_ad_rgb')` | wybór backendu obliczeniowego, musi być pierwsze |
| `mi.variants()` | lista wkompilowanych wariantów (13 pozycji, także `cuda_*` mimo braku GPU) |
| `mi.load_dict({...})` | scena ze słownika Pythona, pełna kontrola programistyczna |
| `mi.load_file('scena.xml')` | scena z pliku XML w formacie Mitsuby |
| `mi.render(scene)` | render; zwraca leniwy tensor, patrz pułapka A |
| `mi.util.write_bitmap(sciezka, img)` | zapis do pliku (format wg rozszerzenia: `.png`, `.exr`); zapis jest asynchroniczny, patrz pułapka B |
| `mi.traverse(scene)` | obiekt podobny do słownika z parametrami sceny do odczytu i edycji bez przeładowania |
| `drjit.set_thread_count(n)`, `drjit.thread_count()` | liczba wątków puli JIT, duży wpływ na czas |
| `drjit.eval(x)`, `np.array(img)` | wymuszenie pełnej ewaluacji leniwego tensora |

Typy BSDF użyte w przykładach: `dielectric` (szkło), `roughconductor` (metal, `alpha` to chropowatość), `roughplastic` (plastik i lakier), `diffuse` (powierzchnia matowa). Integrator we wszystkich próbach to `path` (śledzenie ścieżek, `max_depth` to liczba odbić).

## 5. Przepisy

Przepisy uruchamiają się w pustym katalogu. Materiałowe używają oświetlenia z mapy HDRI z zasobów serwera, którą `produkt.py` wczytuje domyślnie. Dalsze przepisy (kolor, szkło, błędy wejścia) leżą w plikach tematycznych.

### 5.1. Środowisko i scena z rejestru

```bash przepis
# limit: 600
python-mitsuba -c "import mitsuba as mi; mi.set_variant('llvm_ad_rgb'); print('wariant ustawiony')"
python-mitsuba /danaco/programy/3d/mitsuba/program/przyklad-produkt.py llvm_ad_rgb wynik.png
test -s wynik.png && echo plik-utworzony
# oczekiwane: wariant ustawiony
# oczekiwane: plik-utworzony
```

Pierwszy wiersz sprawdza, że `mitsuba` się importuje i wariant `llvm_ad_rgb` jest dostępny. Drugi renderuje przykładową scenę produktu z rejestru.

### 5.2. Lakier w kolorze marki

```bash przepis
# limit: 600
python-mitsuba "$SKILL_DIR/scripts/produkt.py" "plastik:#E30613:0.05" kula.png --spp 64 --szer 400 --wys 300
test -s kula.png && echo plik-utworzony
# oczekiwane: kula.png: 400x300, 64 spp
# oczekiwane: plik-utworzony
```

`alpha` 0,05 to lakier o ostrych odbiciach. Proces Pythona kończy się przed sprawdzeniem pliku, więc zapis asynchroniczny jest już zakończony.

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

`produkt.py` ustawia `max_depth` 12, więc pełna kula ze szkła jest policzona poprawnie (uzasadnienie w `references/materialy-i-swiatlo.md`).

## 6. Najczęstsze pułapki

Pełne opisy z pomiarami są w `references/pulapki-api.md` i `references/szum-i-wydajnosc.md`. Najważniejsze:

- **`mi.render()` jest leniwy.** Pomiar czasu wokół samego `mi.render()` kłamie; ewaluację trzeba wymusić wewnątrz mierzonego bloku.
- **`write_bitmap` zapisuje w tle.** Plik może jeszcze nie istnieć w chwili, gdy funkcja wraca; przetwarzaj go dopiero po zakończeniu procesu Pythona.
- **Kolory RGB w `llvm_ad_rgb` są liniowe.** Podanie wprost wartości sRGB daje kolor jaśniejszy i różowy; hex trzeba przeliczyć.
- **`max_depth` poniżej 4 ucina szkło.** Górna połowa kuli wychodzi czarna.
- **Brak odszumiacza.** OptiX nie działa bez CUDA; szkło wymaga co najmniej 1024 spp.
- **Bardzo wysokie spp przy dużej rozdzielczości potrafi zakończyć się `RuntimeError`.** Obejście: kilka mniejszych renderów uśrednionych w numpy.
- **Nigdy nie zmniejszaj liczby wątków bez powodu.** Render jest związany obliczeniowo, 1 wątek to około 15 razy dłuższy czas niż 32.

## 7. Łączenie z innymi programami i weryfikacja wyniku

**Łańcuch packshotu produktowego:** opis materiału i koloru klienta, scena `mi.load_dict` (wzorzec: `scripts/produkt.py`), seria wariantów kolorystycznych przez `mi.traverse()` bez przeładowania geometrii, `magick` i `oxipng` (końcowa optymalizacja PNG), ocena podobieństwa metryką SSIMULACRA2 (dla szkła: co najmniej 75 względem renderu z czterokrotnie większą liczbą próbek).

**Łańcuch z docelową rozdzielczością:** mały render testowy (16–64 spp), decyzja o docelowym spp i rozdzielczości na podstawie zmierzonego skalowania, pełny render pod `nice` i `timeout` z limitem dobranym do szacunku.

**Weryfikacja wyniku bez okna:**

- `file wynik.png` potwierdza rozdzielczość i głębię bitową (na przykład „PNG image data, 960 x 640, 8-bit/color RGB”).
- Odczyt średniej jasności i zakresu wartości przez `python-mitsuba -c` z numpy (`arr.mean()`, `arr.min()`, `arr.max()`) wykrywa całkowicie czarną lub białą klatkę po błędzie sceny.
- Przed przekazaniem pliku dalej poczekaj na zakończenie procesu Pythona (albo `time.sleep(1)` po ostatnim `write_bitmap`).

## 8. Licencja programu

**Mitsuba 3** i **Dr.Jit** (silnik JIT pod spodem) mają licencję **BSD 3-Clause** (Wenzel Jakob, EPFL), potwierdzoną wprost z pliku `LICENSE` w obu pakietach. Pozwala ona na dowolne użycie, w tym komercyjne, modyfikację i redystrybucję, pod warunkiem zachowania noty o prawach autorskich i bez używania nazwy autora do promocji pochodnych produktów bez zgody. Renderów wygenerowanych tym narzędziem nie dotyczą żadne ograniczenia komercyjnego użycia.

## 9. Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| `references/materialy-i-swiatlo.md` | gdy dobierasz materiał (szkło, metal, plastik, lakier), kolor marki, oświetlenie HDRI i format wyniku |
| `references/szum-i-wydajnosc.md` | gdy planujesz liczbę próbek i wątków, szacujesz czas albo walczysz z szumem i błędem przy bardzo wysokim spp |
| `references/pulapki-api.md` | gdy mierzysz czas, zapisujesz plik, edytujesz parametry sceny przez `mi.traverse` albo analizujesz błąd wejścia |
| `scripts/produkt.py` | gdy potrzebujesz szybkiej próby materiału albo przeliczenia koloru hex na liniowy |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-mitsuba` · danaco-id-0029 · plik `SKILL.md`
