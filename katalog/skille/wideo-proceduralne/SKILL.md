---
name: wideo-proceduralne
description: "Krótkie wideo bez kamery: glebia (mapa głębi ze zdjęcia, Depth Anything V2 Small, CPU), depthflow 1.0.1 (paralaksa 2.5D: zdjęcie + mapa głębi → MP4, OpenGL llvmpipe) i scena-wideo (scena three.js z bloomem i winietą renderowana w Chrome wprost do MP4). Ważne: polecenie depthflow renderuje obraz NIERUCHOMY – ruch kamery daje skrypt references/ruch_paralaksa.py (poziomo, pionowo, okrąg, orbita, dolly, najazd, odjazd, z regulowaną siłą). Skill uczy doboru siły ruchu (0,2–0,4; przy 0,6 rozmazane krawędzie pierwszego planu), pętli bez szwu, kontroli ruchu i artefaktów na siatce klatek. Sięgaj przy „ożyw zdjęcie produktu”, „efekt 3D/paralaksy ze zdjęcia”, „animowane tło marki”, „pętla do strony”. Pełne 3D → blender; animacja z danymi i tekstem → remotion/hyperframes/manim."
---

# wideo-proceduralne — glebia, depthflow, scena-wideo

Dwie drogi do kilkusekundowego wideo bez nagrywania:
- **zdjęcie → `glebia` (mapa głębi) → paralaksa `depthflow`** — „ożywione” zdjęcie produktu,
  portretu, wnętrza, kadru z filmu;
- **kod sceny → `scena-wideo`** — abstrakcyjne tło marki, pętla z logo, „kosmiczny” kształt.

Wszystkie wyniki sprawdzono 01–02.10.2026 na danaco-nexus (CPU, bez GPU) na klatce 1920×1080
ze zwiastuna „Big Buck Bunny” (Blender Foundation, CC BY 3.0): trzy postacie na pierwszym planie,
las w tle — typowy przypadek wielu planów.

## 1. Polecenia

| Program | Polecenie | Uwagi |
|---|---|---|
| `glebia` | `glebia WEJ… [-o PLIK/KATALOG] [--16bit] [--odwroc]` | Depth Anything V2 Small, środowisko `wiedza`, offline; **flaga bez polskiej litery: `--odwroc`** |
| `depthflow` | nakładka ustawia `WINDOW_BACKEND=headless` i ffmpeg w PATH | 1.0.1, OpenGL przez Mesa llvmpipe |
| ruch paralaksy | `/danaco-nexus/danaco-programs/wideo/depthflow/srodowisko/bin/python references/ruch_paralaksa.py RUCH SIŁA input … main …` | skrypt tego skilla |
| `scena-wideo` | `scena-wideo SCENA.html [-o KATALOG] [-p '{"sekundy":N,"fps":N}'] [--limit S] [--gl BACKEND]` | Node + Chrome bez okna, three.js, postprocessing, mediabunny |
| szablon sceny | `/danaco-nexus/danaco-programs/web/biblioteki-scen/program/szablon/scena.html` | torus knot, bloom, aberracja, winieta; 1280×720 w `<canvas>` |

Uruchamiaj z `env -u DISPLAY nice -n 19 timeout …`.

## 2. Mapa głębi (glebia)

```bash
glebia foto.jpg -o foto-glebia.png                    # 8 bit, jasne = blisko
glebia a.jpg b.jpg c.jpg -o glebie/                   # wiele zdjęć: model ładuje się raz
glebia foto.jpg --16bit -o foto-glebia16.png          # płynniejsza gradacja (dolly, najazd, Blender)
```

Czas: klatka 1920×1080 — 4,0 s procesu (estymacja 0,5 s, reszta to wczytanie modelu); kolejne zdjęcia
w tym samym wywołaniu kosztują ok. 0,1–0,5 s. Wynik ma rozmiar zdjęcia.

Ocena mapy przed renderem (obejrzyj obok zdjęcia, np. `ffmpeg9 … hstack`, narzędzie Read pokazuje PNG):
- obiekty pierwszego planu jasne i z ostrym konturem, tło ciemne i gładkie — dobra mapa;
- „dziury” (ciemne plamy w środku obiektu), jasne niebo, odbicia i szyby — miejsca, które w ruchu
  zafalują. W próbie kontury trzech postaci były czyste, trawa na pierwszym planie poszarpana;
- zdjęcia, które się nie nadają: płaska grafika, tekst, zrzuty ekranu, produkt na jednolitym tle bez
  podłoża (głębia nie ma różnic — ruch będzie zwykłym przesunięciem obrazu).

## 3. Paralaksa z ruchem (depthflow)

### Pułapka nr 1: samo `depthflow` daje film bez ruchu

W wersji 1.0.1 scena ma pustą metodę animacji. `depthflow input -i foto.jpg -d glebia.png main -o
ruch.mp4` i to samo z `state --height 0.1/0.2/0.35` dały filmy, w których **średnia różnica klatki 75
od klatki 0 wynosi 0,0** (obraz nieruchomy, tylko zakodowany jako wideo). Gotowe ruchy są w
`examples/presets.py` pakietu; skrypt `references/ruch_paralaksa.py` udostępnia je z regulowaną siłą.

### Przepis 1. Ożywione zdjęcie, ruch po okręgu

```bash
R=/danaco-nexus/danaco-programs/katalog/skille/wideo-proceduralne/references
PY=/danaco-nexus/danaco-programs/wideo/depthflow/srodowisko/bin/python
glebia foto.jpg -o foto-glebia.png
env -u DISPLAY WINDOW_BACKEND=headless nice -n 19 timeout 900 $PY $R/ruch_paralaksa.py okrag 0.3 \
  input -i foto.jpg -d foto-glebia.png main -o ruch.mp4 -w 1920 -h 1080 -t 6 -f 30 2>log.txt
```

Wynik w próbie (1280×720, 5 s, 30 kl/s): 4,4 s renderu (ok. 43 kl/s). Ruchy i do czego:

| `RUCH` | Charakter | Pętla bez szwu | Zastosowanie |
|---|---|---|---|
| `okrag` | kamera krąży, głębia „oddycha” | tak | tło, produkt, portret |
| `poziomo` / `pionowo` | kołysanie w jednej osi | tak | kadry szerokie / wysokie |
| `orbita` | obrót wokół punktu ostrości | tak | produkt w centrum |
| `dolly` | efekt „vertigo” (zmiana perspektywy) | tak | dramatyczne ujęcie, wnętrze |
| `najazd` / `odjazd` | jednokierunkowe zbliżenie / oddalenie | **nie** (koniec ≠ początek) | początek/koniec filmu, przejście |

Zmierzony ruch (średnia różnica jasności klatki względem pierwszej, 0–255) i szew pętli
(różnica ostatniej klatki od pierwszej):

| Wariant | Najdalej od startu | Szew |
|---|---|---|
| `okrag 0.25` | 2,9 | 0,43 |
| `okrag 0.6` | 4,7 | 0,54 |
| `dolly 0.5` | 5,0 | 0,37 |
| `najazd 0.6` | 6,3 | **6,34** |
| `depthflow` bez skryptu | 0,0 | — |

### Siła ruchu — kryterium jakości

Paralaksa z jednego zdjęcia nie ma informacji o tym, co jest za obiektem. Przy przesunięciu kamery
piksele na krawędzi pierwszego planu są rozciągane. Na siatce klatek `okrag 0.6` krawędzie postaci
były wyraźnie rozmazane i zdublowane (ogon wiewiórki, lewa krawędź postaci); przy 0,25–0,3 artefakty
są na granicy widoczności. Zasady:
- **0,2–0,4** dla zdjęć z wyraźnym pierwszym planem (ludzie, produkty, zwierzęta);
- do 0,6 tylko dla krajobrazów i scen bez ostrych krawędzi blisko kamery;
- dłuższy film z tą samą siłą = wolniejszy, spokojniejszy ruch (cykl trwa całe `-t`); 6–10 s
  wygląda naturalnie, 3 s przy dużej sile — nerwowo.

### Przepis 2. Kontrola: czy jest ruch i jakie artefakty

```bash
ffmpeg9 -nostdin -v error -i ruch.mp4 -vf "select='eq(n,0)+eq(n,45)+eq(n,90)+eq(n,135)',scale=640:-1,tile=2x2" \
  -frames:v 1 -update 1 siatka.png          # obejrzyj: krawędzie pierwszego planu, tło przy brzegach kadru
python-dzwiek -c "
import subprocess, numpy as np
r = subprocess.run(['ffmpeg9','-nostdin','-v','error','-i','ruch.mp4','-vf','scale=320:180,format=gray','-f','rawvideo','-'], capture_output=True).stdout
a = np.frombuffer(r, np.uint8).reshape(-1,180,320).astype(float)
print('ruch', round(max(abs(a[0]-a[i]).mean() for i in range(len(a))),2), 'szew', round(abs(a[0]-a[-1]).mean(),2))"
```

Ruch < 0,5 = film praktycznie nieruchomy (zapomniany skrypt ruchu); szew > 1 = pętla przeskoczy
(dla `<video loop>` wybierz ruch cykliczny). Ciemne zdjęcia przy podglądzie rozjaśnij
(`eq=brightness=0.2:gamma=1.6`) — artefakty łatwiej zobaczyć.

### Przepis 3. Format pionowy i jakość

```bash
$PY $R/ruch_paralaksa.py pionowo 0.3 input -i foto.jpg -d foto-glebia16.png main -o pion.mp4 -w 1080 -h 1920 -t 8 -f 30
```

- Podawaj **zawsze oba wymiary** `-w` i `-h`. Samo `--ratio 16:9 -w 320` dało render 1920×1080
  (0,35× czasu rzeczywistego) zamiast małego podglądu.
- Mapa 16-bit (`--16bit`) usuwa schodki głębokości przy powolnych `dolly`/`najazd`; depthflow ją
  przyjmuje (sprawdzone: 150 klatek bez błędu).
- Zdjęcie pionowe w kadrze poziomym (lub odwrotnie) zostanie przycięte/rozciągnięte — przygotuj
  zdjęcie w proporcjach wyniku (np. `ffmpeg9 -vf crop=…` albo uzupełnij tło w `iopaint`).
- Na CPU `--raw` przyspiesza (pomija wygładzanie krawędzi); do dostawy zostaw domyślne.
- Dodatki w `state` (przed `main`, jeśli nie nadpisuje ich ruch): `--vignette.intensity 30`,
  `--blur.intensity 1 --blur.start 0.6` (rozmycie tła jak z obiektywu), `--color.saturation 110`.

## 4. Scena three.js (scena-wideo)

### Przepis 4. Tło marki z szablonu

```bash
cp /danaco-nexus/danaco-programs/web/biblioteki-scen/program/szablon/scena.html moja-scena.html
# edycja: kolory "#8b7cf6"/"#5b3cf0" (materiał), "#0b0a1f" (tło), geometria, width/height w <canvas>
env -u DISPLAY nice -n 19 timeout 600 scena-wideo moja-scena.html -o wynik/ -p '{"sekundy": 6}'
# wynik/scena.mp4 + wynik/kadr.png (pierwsza klatka); na wyjściu JSON {"kodek":"avc","klatki":…,"ms":…}
```

Sprawdzone: 3 s (90 klatek, 1280×720, H.264 przez WebCodecs) w 2,8 s renderu, 4 s procesu.
Rozdzielczości nie ustawia się z wiersza poleceń — tylko w `<canvas width height>` i zmiennych
`W`, `H` w skrypcie sceny.

Zasady dobrej sceny tła:
- **Pętla**: obrót w szablonie (`t * 0.9`, `t * 1.3` rad/s) nie wraca do pozycji startowej — film nie
  zapętli się płynnie. Do pętli długości `T` użyj obrotu `t * 2 * Math.PI * k / T` (k całkowite).
- **Kolor marki** w materiale i tle; bloom (`intensity` 1–2,5) podbija jasne elementy — przy jasnym
  tle zmniejsz, inaczej obraz „wybieli”.
- **Tekst/logo na tle** dokładaj później (`ffmpeg9 drawtext`, `overlay`), nie w scenie — łatwiej
  zmienić hasło bez ponownego renderu.
- Dźwięku nie ma (pliki nieme) — podkład dołóż `ffmpeg` (`-shortest`).

## 5. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| wideo z depthflow stoi | brak animacji w 1.0.1 | `ruch_paralaksa.py` (przepis 1), kontrola przepisem 2 |
| `unrecognized arguments: --odwróc` | flaga bez polskiej litery | `--odwroc` |
| rozmazane, zdublowane krawędzie postaci | za duża siła ruchu | 0,2–0,4, krótszy zakres ruchu |
| przeskok przy zapętleniu | ruch jednokierunkowy | `okrag`/`poziomo`/`orbita`/`dolly` |
| render nagle 1080p i bardzo wolny | `--ratio` z jednym wymiarem | oba `-w` i `-h` |
| depthflow próbuje pobierać model | brak `-d` | zawsze mapa z `glebia` |
| scena zawsze 1280×720 | rozmiar w HTML | edytuj `<canvas>` i `W`, `H` |
| zapętlona scena „skacze” | obrót nie jest wielokrotnością 2π w czasie filmu | przepis 4, zasada pętli |
| konsola pełna pasków postępu | depthflow pisze postęp na stderr | `2>log.txt` |

## 6. Łączenie z innymi programami

Zdjęcie: wycięcie tła `rembg`, uzupełnienie `iopaint`, podniesienie rozdzielczości przed paralaksą ·
wynik: napisy i logo `ffmpeg9` (skill `ffmpeg-9`), format pionowy, dźwięk (`stable-audio`,
`python-dawdreamer`, mastering `python-dzwiek`) · montaż wielu ujęć `melt` (skill `shotcut`) ·
pełne 3D z modelem produktu: `blender`.

## 7. Licencje

Depth Anything V2 Small — Apache-2.0; DepthFlow (Broken Source Software) — AGPL-3.0 (użycie na
serwerze; wynikowe filmy nie są objęte); three.js MIT, postprocessing Zlib, mediabunny MPL-2.0.
Zdjęcie wejściowe — tylko materiał, do którego klient ma prawa; ożywiony wizerunek osoby wymaga
jej zgody.
