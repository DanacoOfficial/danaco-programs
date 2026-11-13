---
name: logo3d
description: "Robi z logo w SVG albo z napisu firmowego fotorealistyczną bryłę 3D w Blenderze 5.2.1 Cycles: wyciągnięcie i faza, materiał PBR (złoto, chrom, srebro, miedź, stal szczotkowana, szkło, plastik w barwie marki, mat, neon), ciemne albo jasne studio z blendą, softboxami i odbiciem w podłodze albo PNG z przezroczystym tłem, eksport .blend i lekkiego GLB na stronę oraz animacja (błysk, kołysanie, wjazd, obrót) do MP4 i WebM. Sięgaj po ten skill przy zleceniach: logo 3D, logo ze złota, chromu albo szkła, render logo w studiu, przestrzenna wersja logotypu do księgi znaku, intro albo logo sting, obracające się logo, logo 3D w three.js lub model-viewer, a także gdy render logo wychodzi płaski, blady, prześwietlony albo tani. Płaskie warianty wektorowe robi inkscape, sceny produktowe blender-produkt."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (Blender 5.2.1, CPU, bez okna); pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-0021
  program: logo3d
  dziedzina: 3d
  plik: SKILL.md
  wersja-programu: "2.0 (Blender 5.2.1 LTS)"
---

# logo3d — logo 3D i jego animacja

`logo3d` robi z płaskiego znaku (SVG w krzywych) albo napisu bryłę z grubością i fazą, nadaje
materiał PBR i renderuje ją w studiu (Blender 5.2.1 Cycles na CPU, bez okna). Paczka dokłada to,
czego samo polecenie nie robi: przygotowanie SVG, planszę materiałów, animację, GLB na stronę,
pomiar jakości renderu i bezpieczne uruchamianie na współdzielonym serwerze.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| nakładka | `/danaco-nexus/danaco-programs/bin/logo3d` → Blender `-b --factory-startup` ze skryptem `/danaco-nexus/danaco-programs/graphics/logo3d/logo3d.py` |
| wątki | domyślnie 8 (`LOGO3D_WATKI`, 0 = wszystkie 32) |
| krój napisu | `--tekst` bez `--font` dostaje DINish Expanded Black z `assets/kroje` (zmienna `LOGO3D_FONT`); wbudowany krój Blendera wyglądał generycznie |
| czasy | podgląd 480×270 przy 8 próbkach około 2 s; finał 1920×1080 przy 256 próbkach około 5,5 min |
| kody wyjścia | 0 render zapisany; 2 błędne argumenty (np. brak `-o`, nieznany `--material`) |

## Kiedy logo3d, a kiedy inny program

| Zadanie | Program |
|---|---|
| logo lub napis jako bryła 3D, render, animacja, GLB | `logo3d` |
| płaskie warianty, favicon, tekst na krzywe | `inkscape` |
| płaska animacja logo do interfejsu | `lottie-narzedzia` |
| packshot, mockup, scena z produktem | `blender-produkt`, `blender` |
| dalsza kompresja i walidacja GLB | `gltfpack`, `gltf-transform` |
| kompozycja, cień, blask, WebP i AVIF | `magick` |

## Model mentalny

1. Metal pokazuje to, co odbija; dielektryk — światło, które na niego pada. Jakość metalu robią
   blenda, softboxy paskowe i HDRI, nie moc lamp (`references/materials-and-lighting.md`).
2. Najpierw geometria, potem materiał, na końcu światło: złe SVG (tekst, obrysy, nakładające się
   kształty) psuje każdy render — zawsze `przygotuj-svg-3d.sh` z wynikiem „OK”.
3. Tanie decyzje przed drogimi: podgląd w sekundach, plansza materiałów kilkanaście sekund,
   finał minuty, animacja w 1080p godziny. Klient wybiera na planszy.
4. Logo 3D to nadal logo: czytelność przed efektem, ciężkie kroje, jeden ruch naraz w animacji.
5. Mierz: prześwietlenia, szum, barwa lica wobec HEX marki, rozmiar GLB.

## Najważniejsze opcje

`logo3d (--svg PLIK.svg | --tekst "NAPIS" [--font PLIK]) -o WYNIK.png [opcje]`

| Opcja | Wartości |
|---|---|
| `--scena` | `studio` (domyślna, ciemne), `studio-jasne`, `przezroczysta` (PNG RGBA) |
| `--material` | `zloto`, `chrom`, `srebro`, `miedz`, `szczotkowany`, `szklo`, `plastik`, `mat`, `neon` |
| `--kolor #HEX` | barwa marki (plastik, mat, neon) |
| `--kamera` | `3/4` (domyślna), `front`, `nisko` |
| `--probki`, `--rozdzielczosc` | studio 256 i 1920x1080; podgląd 8–48 i 480x270 |
| `--tlo`, `--poswiata` | tło i poświata studia (`#0b1020`, `#3b5bdb`, `brak`) |
| `--hdri`, `--hdri-obrot` | oświetlenie otoczenia i jego obrót w stopniach |
| `--blend`, `--glb` | zapis sceny do edycji i surowy GLB |

Pełna tabela z wartościami domyślnymi: `references/parameters-and-script.md`.

## Przepisy

`bash $SKILL_DIR/scripts/l3d.sh …` przyjmuje te same argumenty co `logo3d` i dokłada `nice`,
`ionice` w klasie bezczynnej i `timeout` (`WATKI`, `LIMIT`). Na serwerze renderuj zawsze tak,
jeden render naraz.

### Napis w ciemnym studiu i kontrola renderu

```bash przepis
WATKI=4 bash "$SKILL_DIR/scripts/l3d.sh" --tekst "ŻÓŁW" --material zloto --probki 8 --rozdzielczosc 480x270 -o napis.png > render.log 2>&1
python3 -c 'import struct; d = open("napis.png", "rb").read(24); print("png", *struct.unpack(">II", d[16:24]))'
bash "$SKILL_DIR/scripts/kontrola-renderu.sh" napis.png > kontrola.txt; cat kontrola.txt
# oczekiwane: png 480 270
# oczekiwane: prześwietlone
# oczekiwane: szum tła
```

Bez `--font` napis dostaje DINish Expanded Black; własny krój marki podaj `--font plik.otf`
(z polskimi znakami). Finał: `--probki 256` bez `--rozdzielczosc` (1920×1080).

### SVG klienta: przygotowanie i PNG z przezroczystym tłem

```bash przepis
bash "$SKILL_DIR/scripts/przygotuj-svg-3d.sh" "$SKILL_DIR/assets/logo-3d.svg" logo-3d.svg > svg.txt; cat svg.txt
WATKI=4 bash "$SKILL_DIR/scripts/l3d.sh" --svg logo-3d.svg --scena przezroczysta --material chrom --probki 8 --rozdzielczosc 480x270 -o alfa.png > render.log 2>&1
python3 -c 'd = open("alfa.png", "rb").read(26); print("typ koloru", d[25])'
# oczekiwane: OK: brak nakładających się elementów
# oczekiwane: typ koloru 6
```

Typ koloru 6 to RGBA. Ostrzeżenie o nakładaniu się kształtów naprawiasz w Inkscape
(`path-union`, `path-difference`) przed renderem (`references/svg-preparation.md`).

### Lekki GLB na stronę

```bash przepis
# limit: 300
bash "$SKILL_DIR/scripts/glb-web.sh" "$SKILL_DIR/assets/logo-3d.svg" logo.glb 0.25 -- --material zloto > glb.txt 2>&1
grep -e '^wynik' -e RMSE glb.txt
test "$(wc -c < logo.glb)" -lt 250000 && echo "GLB ponizej 250 kB"
# oczekiwane: gltfpack -cc -si 0.25
# oczekiwane: GLB ponizej 250 kB
```

Skrypt eksportuje samą bryłę z materiałem, upraszcza ją i kompresuje meshopt (z 2,7 MB do około
128 kB) i porównuje podgląd z wersją pełną w `f3d`. Kod `<model-viewer>`:
`references/postproduction-and-ci.md`.

### Błędne wywołania

```bash przepis
logo3d --tekst A > bez-wyjscia.log 2>&1 || echo "kod=$?"
logo3d --tekst A -o x.png --material drewno > material.log 2>&1 || echo "kod=$?"
grep -h -o -e 'required: -o/--wyjscie' -e "invalid choice: 'drewno'" bez-wyjscia.log material.log
# oczekiwane: kod=2
# oczekiwane: required: -o/--wyjscie
# oczekiwane: invalid choice: 'drewno'
```

### Plansza materiałów i animacja

```bash przepis-bez-uruchomienia
# powód: plansza ośmiu materiałów i animacja to minuty do godzin renderu na CPU
bash "$SKILL_DIR/scripts/przeglad-materialow.sh" logo-3d.svg plansza
ROZ=480x270 PROBKI=16 bash "$SKILL_DIR/scripts/animuj.sh" logo-3d.svg anim blysk 24 -- --material zloto
```

Plansza (wzór: `assets/materialy-plansza.jpg`) pozwala klientowi wybrać kierunek przed finałem;
`TRYB=hdri` porównuje obroty HDRI dla jednego materiału. Animacja: `blysk` (sting 2–3 s),
`kolysanie` (pętla), `wjazd` (reveal), `obrot` (tylko symetryczne sygnety); wynik MP4 H.264
i WebM, przy `GIF=1` także GIF (`references/animation.md`).

## Kryteria jakości

| Kryterium | Próg i metoda |
|---|---|
| SVG wejściowe | `przygotuj-svg-3d.sh`: 0 tekstu, 0 obrysów, brak nakładania |
| prześwietlenia | poniżej 0,5% pikseli (`kontrola-renderu.sh`) |
| szum tła | poniżej 1,5% (finał 256 próbek: około 0,1%) |
| barwa marki (plastik, mat) | lico ±10 jednostek RGB od HEX |
| kadr | logo na 45–80% szerokości, nieucięte (`--margines`) |
| animacja | brak skoków różnicy klatek ponad 3× mediany; 0,7–1 s bezruchu na końcu intro |
| GLB na stronę | poniżej 250 kB, RMSE podglądu poniżej 1,5% |

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| lico metalu płaskie i jasne | `--kamera front` odbija środek blendy | `--kamera 3/4` albo `nisko` |
| plastik albo mat prześwietlony | moce świateł dobrane pod metal | mnożnik `LOGO3D_DIELEKTRYK` (domyślnie 0,05; ciemno → 0,08–0,12) |
| `SVG nie zawiera sciezek` | tekst albo same obrysy w SVG | `przygotuj-svg-3d.sh` |
| migoczące krawędzie | nakładające się kształty | `path-union` albo `path-difference` |
| `f3d`: „No files loaded” dla GLB | f3d nie czyta meshopt i kwantyzacji | podgląd z wersji bez kompresji (robi to `glb-web.sh`) |
| render trwa bez końca | brak `--probki` w podglądzie, wszystkie wątki | `l3d.sh` i podgląd 8–48 próbek |

Pełny katalog: `references/errors.md`.

## Lista kontrolna przed oddaniem

- [ ] SVG przygotowane (`OK`), materiał wybrany na planszy.
- [ ] Finał w docelowej rozdzielczości, `kontrola-renderu.sh` bez ostrzeżeń, obraz obejrzany w 100%.
- [ ] Barwa marki zmierzona (plastik, mat) albo świadomie metal.
- [ ] Animacja: podgląd zaakceptowany przed finałem; MP4 `yuv420p` z `faststart`.
- [ ] GLB przez `glb-web.sh`, nie surowy `--glb`.
- [ ] `.blend` zachowany w projekcie, podglądy w `$TMPDIR` usunięte przez `rm`.

## Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| `references/parameters-and-script.md` | pełna tabela opcji, nazwy obiektów sceny, edycja `.blend` |
| `references/materials-and-lighting.md` | wybór materiału, światła, HDRI i ujęcia; render „tani” albo płaski |
| `references/svg-preparation.md` | SVG klienta: tekst, obrysy, nakładanie, otwory liter, wybór kroju |
| `references/animation.md` | typy ruchu, czasy renderu, kodowanie i kontrola płynności animacji |
| `references/postproduction-and-ci.md` | cień, blask, tło, WebP i AVIF, GLB w `<model-viewer>`, księga znaku |
| `references/errors.md` | objaw, przyczyna, naprawa |
| `scripts/l3d.sh` | każdy render na serwerze: limit wątków, `nice`, `ionice`, `timeout` |
| `scripts/przygotuj-svg-3d.sh` | zawsze przed renderem SVG: tekst na krzywe, obrysy na wypełnienia, raport nakładania |
| `scripts/kontrola-renderu.sh` | ocena gotowego renderu: prześwietlenia, czerń, szum, kadr |
| `scripts/przeglad-materialow.sh` | plansza materiałów albo obrotów HDRI do wyboru przez klienta |
| `scripts/animuj.sh` | animacja logo do MP4, WebM i GIF |
| `scripts/animacja-logo.py` | ruch w scenie `.blend` dla `animuj.sh` (nie uruchamiaj osobno) |
| `scripts/glb-web.sh` | lekki GLB na stronę z porównaniem podglądu |
| `assets/logo-3d.svg` | wzorcowe logo w krzywych do prób i przepisów |
| `assets/sygnet-3d.svg` | wzorcowy sygnet do prób obrotu i favicon 3D |
| `assets/materialy-plansza.jpg` | jak wygląda plansza materiałów do pokazania klientowi |
| `assets/hero-zloto-podglad.jpg` | wzorzec finału: złoto w ciemnym studiu |
| `assets/animacja-blysk-klatki.jpg` | klatki animacji `blysk`: wędrówka smugi światła |
| `assets/dielektryki-przed-poprawka.jpg` | prześwietlony plastik i mat sprzed mnożnika `LOGO3D_DIELEKTRYK` |
| `assets/dielektryki-po-poprawce.jpg` | ten sam plastik i mat po poprawce |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `logo3d` · danaco-id-0021 · plik `SKILL.md`
