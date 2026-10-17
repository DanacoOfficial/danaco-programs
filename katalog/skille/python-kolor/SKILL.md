---
name: python-kolor
description: "Interpreter Pythona 3.12 z biblioteką colour-science 0.4.7 (ΔE2000, ΔE76, CIELAB, OKLab i OKLCH, CAM16, przestrzenie barw i iluminanty) oraz inkex 1.4.1 (obiektowa edycja SVG jak rozszerzenia Inkscape), z numpy, scipy, Pillow, fontTools i scour; skrypty paczki kontrolują paletę (OKLCH, kontrast WCAG, pary zbyt podobne) i zamieniają kolor w SVG razem z gradientami i stylami. Używaj zawsze, gdy trzeba zmierzyć zgodność koloru wydruku, renderu lub ekranu z kolorem marki (ΔE2000), przeliczyć kolor do OKLCH lub CAM16, sprawdzić odróżnialność palety albo programowo zmienić kolory lub elementy pliku SVG, także gdy użytkownik nie wymienia programu. Szybkie konwersje i gradienty w terminalu robi pastel, profile ICC transicc, kontrast APCA apca-kontrast."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie, bez sieci; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0601
  program: python-kolor
  dziedzina: grafika
  plik: SKILL.md
  wersja-programu: "colour 0.4.7, inkex 1.4.1"
---

# python-kolor — obliczenia barwne i skrypty SVG

`python-kolor` to `python` z osobnego środowiska (`grafika/python-kolor/srodowisko`). Uruchamiasz nim
skrypt, `-c` albo `-` z heredoc. Biblioteki nie ma w systemowym `python3`.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `python-kolor` → `/danaco-nexus/danaco-programs/bin/python-kolor` → `grafika/python-kolor/srodowisko/bin/python` |
| wersje | Python 3.12.14, colour 0.4.7, inkex 1.4.1, numpy 2.5.3; także scipy, Pillow, fontTools, scour, lxml, matplotlib |
| `networkx` | doinstalowany 2026-10-12: `colour.convert()` działa (nazwy przestrzeni jak `'sRGB'`, `'CIE Lab'`; `'Linear sRGB'` nie jest nazwą grafu); funkcje bezpośrednie nadal są szybsze |

Kiedy co innego: konwersje i gradienty w terminalu — `pastel`; paleta ze zdjęcia — `okolors`; profile
ICC i CMYK — `transicc`, `collink`; kontrast APCA — `apca-kontrast`; render SVG i zapytania o geometrię
tekstu — `inkscape`, `resvg`.

## Funkcje colour-science, które działają bez convert()

| Cel | Wywołanie |
|---|---|
| sRGB 0–1 → XYZ → Lab | `colour.XYZ_to_Lab(colour.sRGB_to_XYZ(rgb))` |
| ΔE | `colour.delta_E(lab1, lab2, method="CIE 2000")` (także `"CIE 1976"`, `"CIE 1994"`, `"CAM16-UCS"`) |
| OKLCH | `colour.models.Oklab_to_Oklch(colour.XYZ_to_Oklab(colour.sRGB_to_XYZ(rgb)))` |
| z OKLCH do sRGB | `colour.XYZ_to_sRGB(colour.Oklab_to_XYZ(colour.models.Oklch_to_Oklab(lch)))` |
| CAM16 | `colour.XYZ_to_CAM16(XYZ*100, XYZ_w, L_A, Y_b)` → `J`, `C`, `h` |

`delta_E` przyjmuje Lab w skali 0–100; podanie sRGB lub HEX daje liczby bez sensu.

## Przepisy

### 1. Zgodność koloru z marką (ΔE2000)

Czerwień marki i ta sama czerwień odczytana z renderu wizytówki. Metodę podawaj zawsze — CIE76 dla
tej samej pary Lab daje więcej niż CIE2000.

```bash przepis
python-kolor - <<'KONIEC'
import colour, numpy as np
def lab(kod):
    rgb = np.array([int(kod[i:i + 2], 16) / 255 for i in (0, 2, 4)])
    return colour.XYZ_to_Lab(colour.sRGB_to_XYZ(rgb))
print("render:", round(float(colour.delta_E(lab("E30613"), lab("D21E24"), method="CIE 2000")), 2))
print("76 / 2000:", round(float(colour.delta_E([50, 20, -10], [52, 18, -8], method="CIE 1976")), 2),
      round(float(colour.delta_E([50, 20, -10], [52, 18, -8], method="CIE 2000")), 2))
KONIEC
# oczekiwane: render: 4.19
# oczekiwane: 76 / 2000: 3.46 2.53
```

Skala ΔE2000: poniżej 1 niewidoczne; 1–2 widoczne przy bezpośrednim porównaniu; 2–3,5 widoczne;
powyżej 5 inny kolor. Kontrola „kolor marki w materiale”: ΔE2000 ≤ 2 (druk wysokiej jakości ≤ 3).
Odczyt piksela z pliku: `magick plik.png -crop 20x20+X+Y -resize 1x1! -format '%[hex:p{0,0}]' info:`.

### 2. OKLCH tam i z powrotem oraz CAM16

```bash przepis
python-kolor - <<'KONIEC'
import colour, numpy as np
rgb = np.array([124, 92, 255]) / 255
lch = colour.models.Oklab_to_Oklch(colour.XYZ_to_Oklab(colour.sRGB_to_XYZ(rgb)))
print("OKLCH:", " ".join(f"{v:.4f}" for v in lch))
wstecz = colour.XYZ_to_sRGB(colour.Oklab_to_XYZ(colour.models.Oklch_to_Oklab(lch)))
print("sRGB:", np.round(wstecz * 255).astype(int).tolist()); bialy = colour.xy_to_XYZ(np.array([0.3127, 0.3290])) * 100
cam = colour.XYZ_to_CAM16(colour.sRGB_to_XYZ(rgb) * 100, bialy, 64 / np.pi / 5, 20)
print("CAM16 J C h:", round(float(cam.J), 1), round(float(cam.C), 1), round(float(cam.h), 1))
print("networkx:", colour.utilities.is_networkx_installed())
KONIEC
# oczekiwane: OKLCH: 0.5991 0.2300 286.2092
# oczekiwane: sRGB: [124, 92, 255]
# oczekiwane: CAM16 J C h: 41.9 74.3 294.0
# oczekiwane: networkx: True
```

### 3. Kontrola palety

`scripts/kontrola-palety.py` podaje OKLCH, kontrast WCAG 2 z bielą i czernią i pary o ΔE2000 < 10.

```bash przepis
python-kolor "$SKILL_DIR/scripts/kontrola-palety.py" 2399C6 3BA2CC 7c5cff 0B0D14
# oczekiwane: #7C5CFF  0.599 0.230  286.2    4.35   4.83  czarny
# oczekiwane: #2399C6 – #3BA2CC: ΔE2000 = 3.1
# oczekiwane: razem 1
```

Fiolet `#7C5CFF` ma z bielą 4,35 (poniżej 4,5), z czernią 4,83 — WCAG 2 wybiera czarny tekst, choć
APCA (`apca-kontrast`) wskazuje biały. Przyciemnij tło do OKLCH L ≤ 0,5, a biały spełni oba kryteria.

### 4. Zamiana koloru w SVG razem z gradientem i stylem

`scripts/zamien-kolor-svg.py` porównuje kolory po wartości (`#FF0000`, `red`, `#f00`) w `fill`, `stroke`,
`stop-color` i w `style`, a odwołania `url(#…)` pomija. Bez tego `inkex.Color('url(#g)')` kończy się
`ColorIdError`.

```bash przepis
printf '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 30 10"><defs><linearGradient id="g"><stop offset="0" stop-color="#FF0000"/></linearGradient></defs><rect width="10" height="10" fill="#ff0000"/><circle cx="15" cy="5" r="4" style="fill:#FF0000;stroke:red"/><rect x="20" width="10" height="10" fill="url(#g)"/></svg>' > ikona.svg
python-kolor "$SKILL_DIR/scripts/zamien-kolor-svg.py" ikona.svg ikona-marka.svg '#ff0000' '#7c5cff'
echo "czerwonych zostało: $(grep -o -i 'ff0000\|:red' ikona-marka.svg | wc -l)"
grep -o 'fill="url(#g)"' ikona-marka.svg
# oczekiwane: zmienionych wartości: 4
# oczekiwane: czerwonych zostało: 0
# oczekiwane: fill="url(#g)"
```

Po zmianie obejrzyj wynik (`resvg ikona-marka.svg podglad.png`).

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `NodeNotFound: Source … is not in G` | nazwa przestrzeni spoza grafu `colour.convert()` | nazwy z `colour.graph.describe_conversion_path` albo funkcje bezpośrednie z tabeli wyżej |
| ΔE rzędu setek | podane sRGB albo HEX zamiast Lab 0–100 | `sRGB_to_XYZ` → `XYZ_to_Lab` |
| `ColorIdError` w inkex | `fill="url(#gradient)"` | pomiń `url(`; zmieniaj `<stop>` (skrypt paczki) |
| kolor nie zmieniony | zapis w `style` albo nazwa koloru | porównuj `inkex.Color`, sprawdzaj też `element.style` |
| `import colour` w `python3` nie działa | biblioteki tylko w środowisku programu | `python-kolor` |
| bbox tekstu, eksport PNG | inkex bez Inkscape nie renderuje | `inkscape --query-all`, `resvg` |

## Pliki paczki

- `scripts/kontrola-palety.py` — OKLCH, kontrast WCAG i pary ΔE2000 < 10 dla listy kolorów HEX;
  uruchom przed oddaniem palety marki, wykresu albo statusów.
- `scripts/zamien-kolor-svg.py` — zamiana koloru w SVG (atrybuty, style, stopy gradientów); użyj przy
  przekolorowaniu ikon i ilustracji na kolory marki.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-kolor` · danaco-id-0601 · plik `SKILL.md`
