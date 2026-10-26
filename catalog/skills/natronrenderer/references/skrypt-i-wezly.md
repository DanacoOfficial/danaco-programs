---
skill: natronrenderer
danaco-id: danaco-id-1123
program: NatronRenderer
plik: references/skrypt-i-wezly.md
temat: "NatronRenderer: tryby wywołania, węzły zapisu i odczytu, parametry węzłów, format projektu, kodek wideo, błędy zgłaszane kodem 0"
---

# Skrypt, węzły zapisu i odczytu

## Kiedy czytać ten plik

Czytaj, gdy piszesz skrypt grafu od zera, plik wyniku nie powstaje mimo „Rendering finished”, rozdzielczość
wyniku jest inna niż zaplanowana, albo trzeba wczytać obraz lub sekwencję. Wszystkie opisane zachowania
sprawdzono 10.10.2026 na Natronie 2.5.0 na tym serwerze.

## 1. Tryby wywołania

| Tryb | Wywołanie | Uwagi |
|---|---|---|
| skrypt z `createInstance(app, group)` | `NatronRenderer -w Write1 skrypt.py 1-10` | główny tryb bez okna; graf budujesz kodem |
| projekt `.ntp` | `NatronRenderer -w NazwaWritera projekt.ntp 1-100` | plik zwykle pochodzi z edytora z interfejsem |
| interpreter `-t` | `NatronRenderer -t` | w środowisku bez X11 kończy się segfaultem przy wyjściu; tylko do krótkiej introspekcji |

Zakres klatek podawaj zawsze **po** ścieżce skryptu albo projektu. Zakres z krokiem (`1-8:2`) wstawiony między
`-w Writer` a skrypt jest połykany jako opcjonalna nazwa pliku wyjściowego writera, więc renderuje się tylko
domyślna klatka. Proste zakresy (`1-5`, `1,3,5`) działają w obu pozycjach, ale tylko pozycja „po skrypcie” jest
bezpieczna dla każdej składni. Bez `-w` Natron renderuje wszystkie writery w domyślnym zakresie projektu
(1–250 klatek), więc zawsze podawaj `-w Writer ZAKRES`. Kilka writerów w jednym przebiegu: `-w Write1 -w Write2`.

Nazwa pliku skryptu jest nazwą modułu Pythona: `klucz-pik.py` kończy się `invalid syntax`, używaj
`klucz_pik.py`.

## 2. Środowisko uruchomienia

- Na starcie bez okna pojawiają się `Error while loading OpenGL: X11: Failed to open display` i `OpenGL
  rendering is disabled`. To informacja o ścieżce CPU, nie błąd.
- Natron zapisuje `$HOME/.config/INRIA/Natron.conf` i `$HOME/.Natron`; nadpisuj `HOME` na katalog roboczy zadania
  (`scripts/render-skryptu.sh` robi to sam).
- Po segfaulcie w wątku renderu (np. brak pliku wejściowego) proces wisi i ignoruje SIGTERM, więc zawsze
  `timeout -k 10 …`.
- **Kod wyjścia 0 nie dowodzi sukcesu.** Błąd renderu kończy się kodem 0, a błąd stoi w dzienniku
  (`Error while rendering`, `Persistent message`, `ERROR:`). Skrypt `scripts/render-skryptu.sh` sprawdza dziennik.
  Nazwa nieistniejącego writera daje czytelne `ERROR: Natron: X does not belong to the project file`.
- Kolejność wierszy dziennika (C++) i `print()` z Pythona (buforowany) bywa odwrócona: oceniaj treść.

## 3. Węzły zapisu

| Węzeł | Wynik |
|---|---|
| `fr.inria.openfx.WriteOIIO` | obrazy PNG, JPG, TIFF, EXR; rozszerzenie w `filename` wybiera format |
| `fr.inria.openfx.WriteFFmpeg` | wideo; wymaga zgodnego kontenera i kodeka |
| `fr.inria.built-in.Write` | **renderuje bez błędu, ale nie zapisuje pliku** — nie używaj |

Sekwencja klatek: `filename` ze znakami `####` (`klatka_####.png` daje `klatka_0001.png`).

`WriteFFmpeg`: domyślny kodek to ProRes, którego MP4 nie przyjmuje (błąd „The codec prores_ks is not supported in
container mp4”, brak pliku). Ustaw jawnie:

```python
zapis.getParam("format").set("mp4")
zapis.getParam("codec").set("libx264")
```

Lista kodeków: `zapis.getParam("codec").getOptions()` (m.in. `libx264`, `libx265`, `libvpx-vp9`, `libaom-av1`, `ffv1`,
`png`, `mjpeg`). `filename` dla `WriteFFmpeg` podawaj **bezwzględny**: ścieżka względna kończy się komunikatem
„another active render is rendering …” i brakiem pliku (z `WriteOIIO` ścieżka względna działa).

## 4. Węzły odczytu

Porównanie na PNG 640x480 przepuszczonym bez zmian przez graf (RMSE wobec wejścia):

| Węzeł | Wynik |
|---|---|
| `fr.inria.openfx.ReadMisc` | RMSE 0 — kopia wierna |
| `fr.inria.openfx.ReadPNG` | obraz wyraźnie ciemniejszy (RMSE 63; średnie RGB 65/64/26 zamiast 124/129/90) |
| `fr.inria.openfx.ReadFFmpeg` | obraz całkowicie czarny (także dla MP4); plik powstaje, render „finished” |
| `fr.inria.openfx.ReadOIIO`, `fr.inria.built-in.Read` | zgłaszały brak warstwy albo zawieszały render (wcześniejsze pomiary) |

Do wczytywania używaj wyłącznie `ReadMisc`, a wynik zawsze porównuj z wejściem, nie tylko sprawdzaj istnienie pliku.
Wideo na wejściu rozpakuj do klatek: `ffmpeg -nostdin -i we.mp4 -start_number 0 klatki/k_%04d.png`. `ReadMisc`
z nazwą ustawioną skryptem czyta dla klatki N plik o numerze N−1, więc numeruj od 0 (przy numeracji od 0001 pierwsza
klatka kończy się `Cannot load frame` i segfaultem).

## 5. Parametry węzłów i introspekcja

- `net.sf.openfx.ConstantPlugin`: `color` (`.set(r, g, b, a)`, cztery argumenty 0–1), `size` (`Double2DParam`,
  `.set(szerokość, wysokość)`), `extent` (`format`, `size`, `project`, `default`).
- `net.sf.cimg.CImgBlur`: `size` to też `Double2DParam` — dwa argumenty (`.set(8.0)` rzuca „expected at least 2
  arguments, got 1”).
- Parametry koloru węzłów z trzema składowymi ustawiaj składowymi: `p.setValue(v, i)` dla `i` = 0, 1, 2.
- Nazwy i typy parametrów nowego węzła ustalaj introspekcją, nie zgadywaniem:

```python
def createInstance(app, group):
    wezel = app.createNode("net.sf.openfx.ConstantPlugin")
    print("PARAMS:", [p.getScriptName() for p in wezel.getParams()])
```

Wywołanie bez `-w` i bez writera nie uruchamia renderu (bezpieczne do samej introspekcji):
`NatronRenderer skrypt.py < /dev/null`. Opcje parametru wyboru: `parametr.getOptions()`.

## 6. Format projektu i rozdzielczość wyniku

Rozmiar pliku wynikowego wynika z formatu projektu (`app.outputFormat`, domyślnie 1920x1080), a nie z `size`
czy `extent` węzła generatora. Ustaw format przed budową grafu:

```python
app.outputFormat.set("square_512")
```

Dostępne nazwy (`app.outputFormat.getOptions()`): `PC_Video` (640x480), `NTSC`, `PAL`, `NTSC_16:9`, `PAL_16:9`,
`HD_720`, `HD` (1920x1080), `UHD_4K`, `1K/2K/4K_Super_35`, `1K/2K_Cinemascope`, `2K/4K_DCP`, `square_256/512/1K/2K`.
`app.newFormat` to przycisk (`ButtonParam`), nie funkcja: wywołanie z argumentami rzuca „object is not callable”.
Dla własnych rozmiarów wejścia (np. zdjęcie 960x540) wybierz format o tym samym rozmiarze albo przeskaluj przed
grafem; format o innym rozmiarze zmienia rozmiar wyniku (sprawdzone: wejście 640x360 w formacie `PC_Video` dało wynik 640x480).

## 7. Statystyki, EXR, łączenie z innymi programami

- `-s` (`--render-stats`) obok każdej klatki obrazu zapisuje `klatka_0001-stats.txt` z czasem na węzeł; dla
  `WriteFFmpeg` nie działa (opisane w `--help`).
- EXR: ta sama ścieżka co PNG, wystarczy `.exr` w `filename` (wynik dalszej kompozycji HDR z `pbrt` albo `python-bpy`).
- Wynik sprawdzaj `ffprobe` (wideo) albo `magick identify` (obraz); porównanie z wejściem — RMSE w `python-dane`.
- Przygotowanie wejścia i składanie klatek w film: `ffmpeg`. Matting bez zielonego ekranu: `rvm`,
  `transparent-background`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `natronrenderer` · danaco-id-1123 · plik `references/skrypt-i-wezly.md`
