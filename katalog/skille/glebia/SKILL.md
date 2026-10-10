---
name: glebia
description: "Tworzy mapę głębi z jednego zdjęcia lub grafiki modelem Depth Anything V2 Small na CPU: PNG w skali szarości 8 albo 16 bit w rozdzielczości wejścia, jasne = blisko (albo odwrotnie z --odwroc), wiele plików w jednym wywołaniu. Używaj zawsze, gdy zadanie brzmi „efekt 3D albo paralaksa ze zdjęcia”, „ożyw zdjęcie”, „rozmyj tło według odległości”, „sztuczny bokeh”, „oddziel pierwszy plan od tła według głębi”, „mapa wysokości do reliefu, tłoczenia albo Blendera” — przed depthflow, magick albo Blenderem. Nie mierzy odległości w metrach i nie wycina obiektu z precyzyjną krawędzią (do tego rembg)."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0967
  program: glebia
  dziedzina: obraz
  plik: SKILL.md
  wersja-programu: "Depth Anything V2 Small (transformers 5.17.0, torch 2.14.0+cpu)"
---

# glebia

Monokularna estymacja głębi: z jednego zdjęcia model przewiduje, które piksele są bliżej, a które
dalej od aparatu. Wynik to mapa w skali szarości o rozmiarze zdjęcia, znormalizowana do pełnego zakresu
(najbliższy piksel = biały, najdalszy = czarny). Mapa jest materiałem pośrednim: maską do rozmycia tła,
podziału na plany, paralaksy w `depthflow` albo mapą wysokości w Blenderze.

## Kiedy `glebia`, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| paralaksa 2.5D, „ożywione” zdjęcie | `glebia --16bit`, potem `depthflow` |
| rozmycie tła według odległości (sztuczny bokeh) | `glebia`, potem `magick` z mapą jako maską (przepis 4) |
| podział kadru na plany, maska pierwszego planu | `glebia` + próg `magick -threshold` (przepis 5) |
| wycięcie osoby albo produktu z czystą krawędzią | `rembg`, `transparent-background` — głębia ma miękkie krawędzie |
| maska obiektu wskazanego punktem albo opisem | `sam3` |
| pomiar odległości w metrach, chmura punktów | fotogrametria (`colmap`), nie `glebia` — głębia jest względna |
| usunięcie obiektu z kadru | `iopaint` |

## Instalacja i wywołanie

| Element | Wartość |
|---|---|
| polecenie | `glebia` (`/danaco-nexus/danaco-programs/bin/glebia`, nakładka `sh`) |
| skrypt | `/danaco-nexus/danaco-programs/obraz/depth-anything/program/glebia.py` |
| środowisko | `/danaco-nexus/danaco-programs/kod/python/srodowiska/wiedza` (transformers 5.17.0, torch 2.14.0+cpu) |
| model | `/danaco-nexus/danaco-programs/modele/obraz/depth-anything-v2-small` (Depth-Anything-V2-Small-hf, 95 MB) |
| tryb | CPU, bez sieci (nakładka ustawia `HF_HUB_OFFLINE=1`, `TRANSFORMERS_OFFLINE=1`) |

```bash
glebia WEJSCIE... [-o PLIK|KATALOG] [--16bit] [--odwroc]
```

| Opcja | Działanie |
|---|---|
| `-o`, `--wyjscie` | jeden obraz: plik PNG; kilka obrazów albo istniejący katalog: katalog, pliki `<nazwa>-glebia.png` |
| bez `-o` | `<nazwa>-glebia.png` obok każdego zdjęcia |
| `--16bit` | PNG 16 bit — płynna gradacja bez schodków (paralaksa, dolly, relief w Blenderze) |
| `--odwroc` | jasne = daleko (flaga bez polskiej litery; `--odwróc` kończy się błędem `unrecognized arguments`) |

Na wyjściu standardowym każdy obraz daje wiersz `ścieżka<TAB>SZERxWYS<TAB>czas`.

## Zasady i pułapki

1. **Wiele zdjęć podawaj w jednym wywołaniu.** Wczytanie modelu i bibliotek to większość czasu
   procesu; w pętli powłoki płacisz ten koszt za każdy plik.
2. **Głębia jest względna i normalizowana osobno dla każdego obrazu.** Ten sam obiekt na dwóch
   zdjęciach może mieć różną jasność, a mapy kolejnych klatek filmu „migoczą”. Nie porównuj wartości
   między plikami i nie licz z nich odległości.
3. **Jasne = blisko.** Narzędzia, które oczekują „jasne = daleko” (część efektów rozmycia, mgły),
   dostają mapę z `--odwroc` albo po `magick -negate`.
4. **Krawędzie są miękkie.** Model działa w obniżonej rozdzielczości, a wynik jest skalowany
   bikubicznie. Próg daje maskę z poszarpanym brzegiem (liście, włosy). Do czystego wycięcia użyj
   `rembg`, a głębi tylko do podziału na plany.
5. **Do paralaksy i Blendera używaj `--16bit`.** Mapa 8-bitowa ma 256 poziomów; przy powolnym ruchu
   kamery widać schodki.
6. **Nie nadają się:** płaska grafika, tekst, zrzuty ekranu, produkt na jednolitym tle bez podłoża,
   lustra, szyby i niebo z odbiciami — mapa jest wtedy płaska albo przypadkowa.
7. **Rozmycie według głębi rób złożeniem z maską** (przepis 4): `magick ROZMYTE OSTRE MASKA -composite`.
   Wariant `-compose blur` z mapą jako mapą rozmycia w próbie rozmazał też pierwszy plan.
   Na granicy pierwszego planu zostaje lekka poświata z rozmytego tła; mniejsza, gdy
   zawęzisz przejście maski (`-level 35%,65%`).

## Przepisy

Przepisy kopiują zdjęcie z zasobu `unsplash-lite` i zmniejszają je do 320 px,
żeby przy obciążonym serwerze zmieściły się w limicie.

### 1. Mapa głębi jednego zdjęcia i kontrola orientacji

```bash przepis
# limit: 600
magick /danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/podglad/J-qS7KbOHWY.jpg -resize 320x foto.jpg
glebia foto.jpg -o glebia.png
magick identify -format '%wx%h %[type]\n' glebia.png
osoba=$(magick glebia.png -crop 40x40+150+300 +repage -format '%[fx:mean]' info:)
niebo=$(magick glebia.png -crop 40x40+150+20 +repage -format '%[fx:mean]' info:)
python3 -c "print('osoba blizej niz niebo' if $osoba > $niebo else 'blad orientacji')"
# oczekiwane: 320x480 Grayscale
# oczekiwane: osoba blizej niz niebo
```

Na tym zdjęciu (mężczyzna na tle pola i nieba) średnia mapy na sylwetce wyniosła 0,89, na niebie 0,09.

### 2. Wiele zdjęć jednym wywołaniem, mapa 16-bitowa

```bash przepis
# limit: 600
Z=/danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/podglad
magick $Z/vb0Q-P9T3r0.jpg -resize 256x ulica.jpg
magick $Z/U6VJTsimGy4.jpg -resize 256x pies.jpg
glebia ulica.jpg pies.jpg --16bit -o mapy/
magick identify -format '%f %z bit\n' mapy/*.png
# oczekiwane: pies-glebia.png 16 bit
# oczekiwane: ulica-glebia.png 16 bit
```

Przy podanym katalogu nazwy wyników to `<nazwa>-glebia.png`, także dla jednego pliku wejściowego,
jeśli katalog już istnieje.

### 3. Odwrócona mapa (jasne = daleko)

```bash przepis
# limit: 600
magick /danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/podglad/U6VJTsimGy4.jpg -resize 256x foto.jpg
glebia foto.jpg -o zwykla.png
glebia foto.jpg --odwroc -o odwrocona.png
magick zwykla.png -negate zwykla-neg.png
{ magick compare -metric MAE zwykla-neg.png odwrocona.png null: 2>&1 || true; } | python3 -c "import sys; v=float(sys.stdin.read().split('(')[1].split(')')[0]); print('zgodne z -negate' if v < 0.01 else v)"
# oczekiwane: zgodne z -negate
```

`--odwroc` daje to samo co `magick -negate` na zwykłej mapie (różnica w granicach zaokrągleń); użyj
go, gdy nie chcesz dodatkowego kroku.

### 4. Rozmycie tła według odległości (sztuczny bokeh)

```bash przepis
# limit: 600
magick /danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/podglad/J-qS7KbOHWY.jpg -resize 320x foto.jpg
glebia foto.jpg -o glebia.png
magick \( foto.jpg -blur 0x6 \) foto.jpg \( glebia.png -level 35%,65% \) -composite bokeh.jpg
ostrosc() { magick "$1" -crop 60x60+130+150 +repage -define convolve:scale='!' -morphology Convolve Laplacian:0 -format '%[fx:standard_deviation]' info:; }
tlo() { magick "$1" -crop 60x60+20+20 +repage -format '%[fx:standard_deviation]' info:; }
python3 -c "print('twarz ostra' if abs($(ostrosc bokeh.jpg)-$(ostrosc foto.jpg)) < 0.01 else 'twarz zmieniona')"
magick identify -format '%wx%h\n' bokeh.jpg
# oczekiwane: twarz ostra
# oczekiwane: 320x480
```

Kolejność obrazów w `-composite` z trzema wejściami: tło (rozmyte), nakładka (ostra), maska — biel
maski pokazuje nakładkę. `-level 35%,65%` zawęża strefę przejścia; szersze wartości dają łagodniejszy,
ale bardziej „mleczny” brzeg. Siłę rozmycia ustawiasz sigmą w `-blur 0x6` (dla zdjęcia 1920 px
zacznij od 0x15).

### 5. Maska pierwszego planu progiem i wycięcie planu

```bash przepis
# limit: 600
magick /danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/podglad/J-qS7KbOHWY.jpg -resize 320x foto.jpg
glebia foto.jpg -o glebia.png
magick glebia.png -threshold 55% -morphology Open Disk:2 maska.png
magick foto.jpg maska.png -alpha off -compose CopyOpacity -composite plan1.png
magick maska.png -format 'pierwszy plan %[fx:round(mean*100)]%% kadru\n' info:
magick identify -format '%[channels]\n' plan1.png
# oczekiwane: pierwszy plan
# oczekiwane: srgba
```

Próg dobierz po obejrzeniu mapy (narzędzie Read pokazuje PNG): 50–60% odcina zwykle osobę od tła,
niższy próg dołącza bliską część podłoża. `-morphology Open` usuwa drobne wyspy.

## Wydajność

Pomiary 2026-10-10 na danaco-nexus (32 rdzenie) przy skrajnym obciążeniu serwera przez inne zadania
(load average 120–230): zdjęcie 640×960 — 57 s procesu (34,5 s samej estymacji), trzy zdjęcia
640×960, 640×403 i 640×960 w jednym wywołaniu z `--16bit` — 209 s, 930 MB RAM. Na nieobciążonym
serwerze (pomiar z 01.10.2026) klatka 1920×1080 zajmowała 4,0 s procesu, z czego 0,5 s estymacji,
a każde kolejne zdjęcie w tym samym wywołaniu 0,1–0,5 s. Przy wsadach dodaj `nice -n 10`.

Jakość obejrzana 2026-10-10 na trzech zdjęciach: osoba przy samochodzie na ulicy (samochód najjaśniejszy,
osoba średnia, budynki ciemne), pies w legowisku (legowisko i pies jasne, kominek w tle ciemny),
mężczyzna na polu (sylwetka z ostrym konturem, pole stopniowo ciemniejsze, niebo czarne). Kolejność
planów była poprawna na wszystkich trzech.

## Pliki paczki

Paczka nie ma plików dodatkowych — całość opisu jest w tym pliku.

## Powiązane programy

`depthflow` (paralaksa 2.5D ze zdjęcia i mapy), `magick` i `vips` (maski, rozmycie, progi),
`rembg`, `transparent-background` (wycięcie obiektu z czystą krawędzią), `sam3` (maska obiektu
wskazanego punktem), `iopaint` (usunięcie obiektu), `blender` (mapa 16-bitowa jako relief
w modyfikatorze Displace).

Skrypt `glebia.py` napisano na serwerze Danaco.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `glebia` · danaco-id-0967 · plik `SKILL.md`
