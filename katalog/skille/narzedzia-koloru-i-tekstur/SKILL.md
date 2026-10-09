---
name: narzedzia-koloru-i-tekstur
description: "Pięć małych, szybkich narzędzi CLI do pracy z kolorem i teksturą bez otwierania edytora graficznego — deepbump (mapa normalnych/wysokości/krzywizny z tekstury, ONNX na CPU), okolors (dominująca paleta ze zdjęcia w przestrzeni OKLab), pastel (konwersje i manipulacje kolorem HEX/RGB/HSL/Lab/OKLCh, gradienty), lutgen (tablice Hald CLUT z palety, nakładane na zdjęcia/wideo) i python-kolor (colour-science do DeltaE/OKLCH/CAM16 oraz inkex do skryptowej edycji SVG), plus przetestowane skrypty: kontrola palety (ΔE2000, kontrast WCAG) i mapa normalnych z maski logo. Sięgaj po tę paczkę, gdy trzeba: wyciągnąć paletę marki ze zdjęcia, sprawdzić odróżnialność i kontrast kolorów, zgodność koloru (DeltaE), zbudować gradację (LUT) pod markę, przygotować mapę normalnych do tłoczenia/folii na mockupie albo zmienić kolor w SVG programowo."
---

# narzedzia-koloru-i-tekstur — deepbump, okolors, pastel, lutgen, python-kolor

## 1. Co jest w paczce i do czego

| Program | Wersja | Zadanie | Czas |
|---|---|---|---|
| `okolors` | 0.9.0 | paleta dominujących kolorów zdjęcia (k-średnie w OKLab) | ~6 ms |
| `pastel` | 0.12.0 | konwersje (hex/rgb/hsl/lab/oklch), gradienty, mieszanie, `distinct`, `textcolor` | ms |
| `lutgen` | 1.1.1 | Hald CLUT z palety (przemapowanie zdjęcia na paletę), `extract`, `apply` | 20–50 ms |
| `python-kolor` | colour 0.4.7, inkex 1.4.1 | ΔE2000, OKLCH, CAM16, kontrast; edycja SVG skryptem | — |
| `deepbump` | commit fad19ba (ONNX, CPU) | mapa normalnych z koloru tekstury → wysokość/krzywizna | 0,2–0,7 s/obraz |
| `apca-kontrast` | (biblioteki-dodatki) | kontrast APCA tekst/tło | ms |

Skrypty sprawdzone 02.10.2026 w `references/`:
- `paleta_kontrola.py` — OKLCH, kontrast WCAG z bielą/czernią, pary zbyt podobne (ΔE2000);
- `normal_z_maski.py` — mapa normalnych (OpenGL) z maski logo/mapy wysokości, bez sieci.

Czego tu nie ma: profili ICC i kalibracji druku (`transicc`, `tificc`, skill `transicc`), retuszu
(`gimp`/`krita`), korekty pojedynczego zdjęcia (`darktable`), nakładania map na model (Blender).

## 2. Paleta ze zdjęcia — `okolors` + kontrola

### Jak działa i czego się spodziewać
k-średnie w OKLab zwracają **średnie skupisk pikseli**, nie „ładną paletę”. Na zdjęciu z dominującym
tłem większość kolorów to odcienie tła, a mały akcent (logo, produkt) ginie. Pomiar 02.10.2026 na
zdjęciu palmy na tle nieba (`zasoby/zdjecia/unsplash-lite/podglad/-3qSsolbivo.jpg`):

| Wywołanie | Wynik (sort. wg liczby pikseli) | Ocena |
|---|---|---|
| `-k 6` | 2399C6 3BA1CC 4C7C8A 232A20 646955 B8AE9E | dwa niebieskie to ten sam kolor (ΔE2000 = 2,8) |
| `-k 6 -w 0.1` (mniejsza waga jasności) | 2399C7 3BA1CC 333827 A29883 457F94 506B6B | więcej odcieni, nadal duplikat nieba |
| `-k 10` | +1B1F14 3E839B 8A866B 51513D C9BDB0 59736F 2A4D56 6F98A3 | więcej zieleni/brązów palmy |

Przepis:
```bash
okolors zdjecie.jpg -k 8 -s n -o hex                    # -s n: od najczęstszego
python-kolor references/paleta_kontrola.py $(okolors zdjecie.jpg -k 8 -s n -o hex)
```
Decyzje:
- Bierz **więcej kolorów niż potrzeba** (`-k 8–10`), potem odrzuć pary z ΔE2000 < 10 (skrypt je
  wypisuje) — zostaje 4–6 rzeczywiście różnych.
- Akcent ginie w tle → wytnij fragment z akcentem (`magick -crop`) i licz paletę osobno.
- `-w` (domyślnie 0,325): mniejsze = więcej różnych odcieni kosztem zlewania bieli/czerni w szarość.
- Paleta ze zdjęcia to **materiał wyjściowy**: kolory zdjęć są zwykle mało nasycone i średnio jasne;
  kolor marki zwykle trzeba podnieść w nasyceniu (`pastel saturate 0.2`) i dobrać jasność pod
  kontrast tekstu.

### Kontrola palety (skrypt `paleta_kontrola.py`)
```
kolor   OKLCH(L C h)            biel   czerń  tekst
#2399C6  0.641 0.118  229.7    3.26   6.44  czarny
#3BA1CC  0.669 0.112  230.0    2.93   7.16  czarny
...
Pary o ΔE2000 < 10:
  #2399C6 – #3BA1CC: ΔE2000 = 2.8  (praktycznie ten sam kolor)
```
Progi: ΔE2000 < 3 — ten sam kolor; < 10 — za blisko na kategorie (wykres, statusy);
WCAG ≥ 4,5 tekst zwykły, ≥ 3 tekst duży i elementy graficzne.

### WCAG 2 vs APCA — pułapka kolorów średnio jasnych (sprawdzone 02.10.2026)
Dla fioletu marki #7C5CFF: WCAG 2 daje biel 4,35 i czerń 4,83 (wygrywa czerń; tak też wybiera
`pastel textcolor`), a APCA: biały tekst **Lc −75** („tekst ciągły”), czarny **Lc 34,6** („tylko
pomocniczy”). W praktyce biały na nasyconym fiolecie czyta się znacznie lepiej. Dla kolorów o OKLCH
L ≈ 0,5–0,65 i dużym nasyceniu rozstrzygaj **APCA** (`apca-kontrast '#FFFFFF' '#7C5CFF'`), a WCAG
traktuj jako wymóg formalny (np. audyt dostępności) — gdy oba się nie zgadzają, przyciemnij tło
(OKLCH L ≤ 0,5), wtedy biały spełnia oba.

## 3. Gradienty i mieszanie — `pastel`

```bash
pastel gradient -n 5 '#0057B8' '#FFD100' | pastel format hex              # domyślnie Lab
pastel gradient -n 5 -s OkLab '#0057B8' '#FFD100' | pastel format hex
pastel gradient -n 5 -s LCh '#0057B8' '#FFD100' | pastel format hex
```
Wynik (sprawdzone 02.10.2026):

| Przestrzeń | Kroki | Charakter |
|---|---|---|
| Lab (domyślna) | 0056b8 7b719b af8f7c d9b057 ffd000 | środek szarobrązowy |
| OkLab | 0056b8 4f7ca9 8a9b92 c4b76f ffd000 | środek szary (#8a9b92) |
| LCh | 0056b8 b54db5 ff4f87 ff8848 ffd000 | nasycony, ale przez magentę i róż |

Wniosek: kolory dopełniające w przestrzeniach „prostych” (Lab/OkLab) przechodzą przez szarość, w LCh
zachowują nasycenie, ale odcień idzie najkrótszą drogą po kole (tu przez czerwień). Chcesz przejścia
przez zieleń/turkus → dodaj przystanek: `pastel gradient -s LCh -n 7 '#0057B8' '#00A8A8' '#FFD100'`.
Te same reguły dotyczą CSS: `linear-gradient(in oklch, …)`.

Inne przydatne:
```bash
pastel format oklch '#7c5cff'          # OkLCh(0.5991, 0.2300, 286.2092) — token do CSS oklch()
pastel lighten 0.1 '#7c5cff' | pastel format hex
pastel mix '#7c5cff' white -f 0.8 | pastel format hex   # ~20% bieli; -f to udział PIERWSZEGO koloru
                                                       # (-f 0.2 dało #eaddff — prawie biel)
pastel distinct 5 | pastel format hex  # #230025 #ffff00 #ff0000 #0000ff #00ffff — maksymalnie różne, ale
                                       # brzydkie; do wykresów lepiej paleta z marki sprawdzona skryptem
```

## 4. Gradacja pod markę — `lutgen`

### Co LUT z `lutgen` robi naprawdę (zmierzone 02.10.2026)
`lutgen generate` przemapowuje **każdy kolor zdjęcia na najbliższe kolory palety** — to motyw
(„themowanie”), nie subtelna korekta. Zdjęcie palmy (niebo cyjan), paleta marki 0B0D14 7C5CFF E8E6F0:

| Wariant | ΔE2000 śr. od oryginału | Korelacja L* | Nasycenie C* (śr.) |
|---|---|---|---|
| `generate -- …` (domyślny) | 23,9 | 0,955 | 32,8 → **75,1** (niebo całe fioletowe) |
| `-P` (zachowaj jasność) | 23,8 | 0,997 | 32,8 → 74,8 |
| `-P -L 0.5` | 22,4 | 0,999 | 32,8 → 36,1 (pastelowy fiolet) |
| 6 kolorów marki, `-P` | 24,1 | 0,999 | 32,8 → 60,9 |
| `-P` zmieszany z oryginałem 25% | **8,5** | 0,999 | 32,8 → 38,7 (delikatny odcień marki) |

Reguły:
- **Zawsze `-P`** (`--preserve`) — bez niego zmienia się jasność, cienie i światła „pływają”.
- Ujednolicenie sesji pod markę = LUT z `-P` zmieszany z oryginałem w 15–30%:
  ```bash
  lutgen generate -P -o marka.png -- 0B0D14 2E2A5A 7C5CFF B9A8FF E8E6F0
  lutgen apply --hald-clut=marka.png -o temp.png zdjecie.png
  magick zdjecie.png temp.png -compose blend -define compose:args=25 -composite wynik.jpg
  ```
- Pełne przemapowanie (sam LUT) — tylko dla grafik stylizowanych, tapet, ilustracji, nie zdjęć ludzi
  (skóra zmienia barwę na kolor palety).
- Paleta 2–3 kolorów daje efekt duotonu; 6–10 kolorów (z jasnymi i ciemnymi wariantami marki) — miękkie
  przejścia.
- `lutgen extract -o lut.png referencja.jpg` wyciąga paletę z referencji (128 kolorów) — do „zrób jak na
  tym zdjęciu”; wynik też przemapowuje kolory, nie kopiuje krzywych.
- Ten sam plik LUT działa w `ffmpeg9 -i wideo.mp4 -i marka.png -filter_complex "[0][1]haldclut"` —
  wynik zgodny z `lutgen apply` (średnio 0,8/255, maks. 10/255 różnicy; sprawdzone).

## 5. Mapy normalnych — `deepbump` vs mapa z maski

### Kiedy który (zmierzone 02.10.2026)

| Wejście | Narzędzie | Dlaczego |
|---|---|---|
| logo, maska wektorowa, tekst do tłoczenia | **`references/normal_z_maski.py`** | deterministyczne, płaskie tło bez szumu |
| mapa wysokości (Displacement) | **`normal_z_maski.py`** (rozmycie 0,5, siła 8–16) | dokładne: 7,1° błędu przy sile 16 |
| zdjęcie faktury bez mapy wysokości (tkanina, papier, kamień) | `deepbump color_to_normals` | jedyna opcja, ale przybliżona |

Pomiary:
- Maska logo 1024×512: deepbump zostawia na płaskim tle szum kafli (odchylenie 2,5/255, widoczne
  poziome pasy po oświetleniu); skrypt z maski — tło dokładnie (128,128,255), odchylenie 0.
  (Dlatego scena `mockup wizytowka` przepuszcza normalne tylko pod maską folii.)
- deepbump względem prawdziwych map ambientCG (błąd kątowy): Bricks076C 16,6° (płaska normalna 19,6°),
  Fabric062 8,9° (płaska 11,6°) — niewiele lepiej niż brak mapy. Z koloru nie da się odtworzyć
  prawdziwej geometrii; jeśli materiał jest w `zasoby/3d/ambientcg`, użyj jego `NormalGL`.
- deepbump zwraca konwencję **OpenGL** (+Y w górę; błąd względem NormalDX wyższy: 24,5°) — Blender
  OK; dla DirectX/Unreal odwróć zielony: `magick n.png -channel G -negate n_dx.png`.

### Przepisy
```bash
R=/danaco-nexus/danaco-programs/katalog/skille/narzedzia-koloru-i-tekstur/references
# tłoczenie logo: biel = wypukłe; rozmycie = szerokość zbocza w px; siła = głębokość
python-kolor $R/normal_z_maski.py logo_maska.png logo_normal.png 4 6
# faktura ze zdjęcia (wejście MUSI być RGB — patrz pułapka)
magick faktura.jpg PNG24:faktura.png
deepbump faktura.png normal.png color_to_normals --color_to_normals-overlap LARGE
deepbump normal.png wysokosc.png normals_to_height --normals_to_height-seamless TRUE
deepbump normal.png krzywizna.png normals_to_curvature
```
Rozmycie zbocza ≈ 0,3–0,5% szerokości mapy (przy 1700 px wizytówki: 5–8 px); za ostre zbocze daje
aliasing na krawędziach tłoczenia w renderze. Siłę dobieraj renderem próbnym — tłoczenie papieru
to subtelny efekt.

**Pułapka: deepbump wymaga 3 kanałów.** PNG w skali szarości kończy się
`ValueError: axes don't match array`. `magick … -type TrueColor` **nie wystarcza** (koder PNG i tak
zapisuje Grayscale — sprawdzone); działa `PNG24:plik.png` albo `-define png:color-type=2`.

## 6. Zgodność koloru — ΔE (python-kolor)

```bash
python-kolor -c "
import colour, numpy as np
def lab(h): return colour.XYZ_to_Lab(colour.sRGB_to_XYZ(np.array([int(h[i:i+2],16)/255 for i in (0,2,4)])))
print(colour.delta_E(lab('E30613'), lab('D21E24'), method='CIE 2000'))"   # 4.19
```
(Para z przykładu: czerwień marki i ta sama czerwień na wyrenderowanej wizytówce — ΔE 4,2, różnica
widoczna, wynikająca ze światła sceny; skill `blenderproc`.)
Skala ΔE2000: < 1 niewidoczne; 1–2 widoczne przy bezpośrednim porównaniu; 2–3,5 widoczne;
> 5 inny kolor. Bramka „kolor marki w materiale”: ≤ 2 (druk wysokiej jakości ≤ 3, ekran–druk bez
profili nie da się zagwarantować). Zawsze podawaj metodę — CIE76 dla tej samej pary daje więcej
(przykład Lab (50,20,−10) vs (52,18,−8): ΔE76 3,46, ΔE2000 2,53). Odczyt piksela z pliku:
`magick plik.png -format '%[hex:p{X,Y}]' info:` (próbkuj płaski fragment, uśrednij obszar
`-crop 20x20+X+Y -resize 1x1!`).

## 7. Edycja SVG skryptem (inkex)

```bash
python-kolor -c "
import inkex
doc = inkex.load_svg('ikona.svg'); root = doc.getroot()
for el in root.iter():
    st = el.get('fill')
    if st and st.lower() in ('#ff0000', 'red'): el.set('fill', '#7c5cff')
    if hasattr(el, 'style') and str(el.style.get('fill', '')).lower() == '#ff0000': el.style['fill'] = '#7c5cff'
doc.write('ikona_marka.svg')"
```
Sprawdzone 02.10.2026: zmienia zarówno atrybut `fill`, jak i `style="fill:…"`. Kolor bywa też w
`<stop stop-color>` gradientów i w `stroke` — dopisz analogiczne warunki. Po zmianie:
`resvg ikona_marka.svg podglad.png` i obejrzyj.

## 8. Łączenie z innymi programami

- Tokeny marki (OKLCH do CSS, brand.yml): skill `tokeny-projektowe`, `style-dictionary`.
- Tłoczenie/folia: maska → `normal_z_maski.py` → `mockup wizytowka --normal` (skill `blenderproc`)
  lub węzeł Normal Map w `blender-produkt`.
- Gradacja wideo: LUT → `ffmpeg9 … haldclut`.
- Druk i profile ICC: skill `transicc`; kontrast i dostępność całej strony: `kontrola-jakosci`.

## 9. Licencje

deepbump: GPL-3.0 (mapy wynikowe bez ograniczeń); okolors, pastel: MIT/Apache-2.0; lutgen: MIT;
colour-science: BSD-3-Clause; inkex: GPL-2.0+ (własne skrypty wewnętrzne bez obowiązków). Skrypty
w `references/` — Danaco. Zdjęcia Unsplash Lite: licencja Unsplash (użycie komercyjne, bez sprzedaży
samych zdjęć).
