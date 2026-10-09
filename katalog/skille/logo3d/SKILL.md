---
name: logo3d
description: "Pakiet kompetencji: logo, sygnet albo napis firmowy jako bryła 3D na poziomie grafiki produktowej i jego animacja – SVG lub tekst → wyciągnięcie i faza → materiał PBR (złoto, chrom, srebro, miedź, stal, szkło, plastik w barwie marki, mat, neon) → ciemne/jasne studio albo PNG z alfą (Blender Cycles); skrypty: przygotowanie SVG do 3D, przegląd materiałów i obrotów HDRI na planszy, animacja (błysk światła, kołysanie, wjazd, obrót) do MP4/WebM/GIF, lekki GLB na stronę (model-viewer, three.js), kontrola jakości renderu; render z limitem wątków. Sięgaj po ten skill przy „logo 3D”, „logo ze złota / chromu / szkła”, „animacja logo 3D”, „intro z logo”, „logo sting”, „obracające się logo”, „logo z głębią”, „render logo w studiu”, „wersja przestrzenna logotypu do CI”, „logo do three.js / model-viewer”, a także gdy render logo wychodzi płaski, blady, prześwietlony albo „tani”. Nie służy do płaskich eksportów wektorowych (inkscape) ani złożonych scen produktowych (blender)."
license: Skrypt logo3d — wewnętrzny Danaco. Blender — GPL-2.0-or-later; wyrenderowane obrazy należą do autora, użycie komercyjne bez ograniczeń. HDRI Poly Haven — CC0.
---

# logo3d – logo 3D i jego animacja

## Kiedy i po co

`logo3d` robi z płaskiego znaku (SVG w krzywych) albo napisu fotorealistyczną bryłę: grubość, faza,
materiał PBR, studio z odbiciami (Blender 5.2.1 Cycles, CPU, bez okna). Pakiet dokłada to, czego
samo polecenie nie robi: przygotowanie SVG, wybór materiału na planszy, animację, GLB na stronę,
pomiar jakości i bezpieczne uruchamianie na współdzielonym serwerze.

Użyj, gdy klient chce logo „z głębią”, metaliczne, szklane, neonowe; wariant przestrzenny do księgi
znaku; hero strony, slajd, mockup; intro/outro wideo z logo; logo 3D obracane na stronie.
Nie używaj do płaskich wariantów, favicon (→ `inkscape`), animacji płaskiego logo (→
`lottie-narzedzia`, lżejsze i wektorowe), scen z produktem (→ `blender`), efektu „pseudo-3D” w CSS.

## Model mentalny specjalisty

1. **Metal pokazuje to, co odbija; dielektryk – światło, które pada.** Jakość metalu robią blenda,
   softboxy paskowe i HDRI – nie moc lamp. Plastik w barwie marki potrzebuje dużo słabszego światła
   niż metal (stąd mnożnik `LOGO3D_DIELEKTRYK`, `references/materialy-i-swiatlo.md`).
2. **Najpierw geometria, potem materiał, na końcu światło.** Złe SVG (nakładające się kształty,
   obrysy, tekst) psuje każdy render – zawsze `przygotuj-svg-3d.sh` z wynikiem „OK”.
3. **Tanie decyzje przed drogimi.** Plansza materiałów 17 s, podgląd 2 s, podgląd animacji 30 s;
   finał 1920×1080 to 5,5 min, animacja w 1080p – godziny. Klient wybiera na planszy.
4. **Logo 3D to nadal logo.** Czytelność > efekt: mniej detali, ciężkie kroje, bez deskryptora,
   jeden ruch naraz w animacji, czas na odczytanie na końcu.
5. **Mierz**: prześwietlenia, szum, barwa lica vs HEX marki, różnica klatek w animacji, rozmiar GLB.

## Uruchamianie

- `logo3d …` – nakładka (`/danaco-nexus/danaco-programs/bin/logo3d`); od 02.10.2026 domyślnie **8 wątków** (`LOGO3D_WATKI`, 0 = wszystkie 32).
- **`bash scripts/l3d.sh …`** – te same argumenty, 8 wątków, `nice 19`, `ionice idle`, `timeout`
  (`WATKI`, `LIMIT`). Na tym serwerze zawsze ta forma; jeden render naraz.
- Naprawione 01.10.2026: `--svg` kończyło się `TypeError` (`fill_mode "BOTH"`) w Blenderze 5.2 –
  działał tylko `--tekst`; plastik/mat były prześwietlone w studiu. Szczegóły:
  `references/parametry-i-skrypt.md`, `references/bledy.md`.

Najważniejsze parametry (pełna tabela: `references/parametry-i-skrypt.md`):
`--scena studio|studio-jasne|przezroczysta`, `--material zloto|chrom|srebro|miedz|szczotkowany|szklo|plastik|mat|neon`,
`--kolor #HEX`, `--kamera 3/4|front|nisko`, `--probki`, `--rozdzielczosc`, `--tlo`, `--poswiata`,
`--ekspozycja`, `--blend`, `--glb`.

## Przepisy

### A. Logo 3D na hero / prezentację (najczęstsze)
```bash
bash scripts/przygotuj-svg-3d.sh logo-krzywe.svg logo-3d.svg          # musi skończyć się „OK”
bash scripts/przeglad-materialow.sh logo-3d.svg $TMPDIR/mat            # 17 s, plansza do wyboru
bash scripts/l3d.sh --svg logo-3d.svg --material zloto --probki 16 --rozdzielczosc 640x360 -o podglad.png
bash scripts/l3d.sh --svg logo-3d.svg --material zloto --probki 256 -o wynik/logo-zloto-16x9-1920.png
bash scripts/kontrola-renderu.sh wynik/logo-zloto-16x9-1920.png
```
Decyzje: ostrzeżenia o nakładaniu → `path-union`/`path-difference` (`references/przygotowanie-svg.md`);
metal → kamera 3/4 (front daje płaskie, jasne lico); plastik/mat → `--kolor` z księgi znaku;
premium na granacie → `--tlo '#0b1020' --poswiata '#3b5bdb'`; e-commerce → `--scena studio-jasne`.
Wynik i liczby: `examples/01-hero-zloto.md` (333 s, prześwietlenia 0,30%, szum 0,09%).

### B. PNG z przezroczystym tłem (na własną grafikę, mockup)
```bash
bash scripts/l3d.sh --svg logo-3d.svg --scena przezroczysta --material chrom --hdri city -o logo-alfa.png
TRYB=hdri bash scripts/przeglad-materialow.sh logo-3d.svg $TMPDIR/hdri "0 60 120 180 240 300" -- --scena przezroczysta --material chrom
```
Obrót HDRI to najtańsza poprawa refleksu – wybierz kąt na planszy, potem finał.

### C. Animacja (intro, pętla, reveal)
```bash
ROZ=480x270 PROBKI=16 bash scripts/animuj.sh logo-3d.svg $TMPDIR/anim blysk 24 -- --material zloto   # podgląd ~30 s
ROZ=1920x1080 PROBKI=64 LIMIT=10800 bash scripts/animuj.sh logo-3d.svg wynik/anim blysk 48 -- --material zloto  # finał, godziny
```
Typy: `blysk` (sting, 2–3 s), `kolysanie` (pętla ±20°), `wjazd` (reveal z wyhamowaniem), `obrot`
(360°, tylko symetryczne sygnety). Wynik: MP4 H.264 + WebM (+ GIF przy `GIF=1`) i miara płynności
(skoki różnicy klatek). Zasady ruchu i czasy: `references/animacja.md`; przykład `examples/03-animacja-blysk.md`.

### D. Logo 3D na stronę
```bash
bash scripts/glb-web.sh logo-3d.svg brzoza.glb 0.25 -- --material zloto    # 128 kB zamiast 2,6 MB
```
Sama bryła bez kamer/świateł/paneli, uproszczenie `-si`, meshopt; kod `<model-viewer>`:
`references/postprodukcja-i-ci.md`; liczby: `examples/04-glb-na-strone.md`.

### E. Neon, szkło, materiały specjalne
`references/materialy-i-swiatlo.md` (przepisy), edycja `.blend` (lakier, anizotropia, opalizacja):
`references/parametry-i-skrypt.md`.

## Kryteria jakości efektu

| Kryterium | Próg / metoda |
|---|---|
| SVG wejściowe | `przygotuj-svg-3d.sh`: 0 tekstu, 0 obrysów, brak nakładania |
| prześwietlenia | < 0,5% pikseli (`kontrola-renderu.sh`) |
| szum tła | < 1,5% (finał 256 próbek: ~0,1%) |
| lico metalu | gradient tonalny ciemny dół → jasna góra, linie odblasków na fazach (oko) |
| barwa marki (plastik/mat) | lico ±10 jednostek RGB od HEX (zmierzone: #2E7D4F → 49,115,73) |
| kadr | logo 45–80% szerokości, nie ucięte (`--margines`) |
| animacja | brak skoków różnicy klatek > 3× mediany w środku ruchu; 0,7–1 s bezruchu na końcu intro |
| GLB na WWW | < 250 kB, RMSE podglądu vs pełny < 1,5% |

## Lista kontrolna przed oddaniem

- [ ] SVG przygotowane, deskryptor usunięty lub świadomie zostawiony.
- [ ] Materiał wybrany na planszy (klient widział alternatywy).
- [ ] Finał w docelowej rozdzielczości, `kontrola-renderu.sh` bez ostrzeżeń, obejrzany w 100%.
- [ ] Barwa marki sprawdzona pomiarem (plastik/mat) albo świadomie „metal”.
- [ ] Animacja: podgląd zaakceptowany przed finałem; MP4 `yuv420p` + `faststart`.
- [ ] GLB przez `glb-web.sh`, nie surowy `--glb`.
- [ ] `.blend` zachowany w projekcie (późniejsze poprawki), podglądy w `$TMPDIR` usunięte (`rm`).
- [ ] Renderowano przez `l3d.sh` (8 wątków), jeden naraz.

## Łańcuchy z innymi programami katalogu

`inkscape` (SVG w krzywych, warianty, `path-union/difference`) → **logo3d** → `magick`
(cień, blask, kompozycja, WebP/AVIF) → `ffmpeg` (montaż intro z dźwiękiem) / `lottie-narzedzia`
(płaska animacja tego samego logo do UI) / `blender` (makiety, sceny produktowe z PNG/`.blend`
logo) / `gltfpack`, `gltf-transform`, `f3d`, `model-viewer` (3D na stronę).

## Nawigacja po pakiecie

| Sytuacja | Plik |
|---|---|
| uruchomienie z limitem zasobów | `scripts/l3d.sh` |
| SVG nie działa / migocze / brak tekstu | `scripts/przygotuj-svg-3d.sh`, `references/przygotowanie-svg.md` |
| wybór materiału lub kąta HDRI | `scripts/przeglad-materialow.sh` → `examples/02-przeglad-materialow.md` |
| render „tani”, płaski, prześwietlony | `references/materialy-i-swiatlo.md`, `references/bledy.md` |
| ocena gotowego renderu | `scripts/kontrola-renderu.sh` |
| animacja logo | `scripts/animuj.sh`, `scripts/animacja-logo.py`, `references/animacja.md`, `examples/03-…` |
| logo 3D na stronie | `scripts/glb-web.sh`, `examples/04-glb-na-strone.md`, `references/postprodukcja-i-ci.md` |
| wszystkie parametry, nazwy obiektów, edycja `.blend` | `references/parametry-i-skrypt.md` |
| postprodukcja, księga znaku, mockupy | `references/postprodukcja-i-ci.md` |
| pliki wzorcowe | `examples/logo-3d.svg`, `examples/sygnet-3d.svg` |

Wszystkie skrypty i przykłady uruchomione na tym serwerze 01.10.2026.
