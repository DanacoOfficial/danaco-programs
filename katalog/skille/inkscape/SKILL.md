---
name: inkscape
description: "Pakiet kompetencji grafika wektorowego: Inkscape 1.4.3 bez okna na serwerze Nexusa plus gotowe skrypty – komplet plików logo z jednego SVG (krzywe, SVG na WWW, PDF, PNG 1x/2x/3x, favicony i .ico z kontrolą jakości), warianty kolorystyczne z kontrolą kontrastu WCAG, wektoryzacja logo z PNG (potrace, paleta marki), PDF do druku w CMYK ze spadem i pomiarem TAC, audyt SVG, eksport obiektów po id. Sięgaj po ten skill zawsze, gdy zadanie dotyczy grafiki wektorowej: logo, sygnet, favicon, ikony, plansze SVG, wizytówki i druk z SVG, czyszczenie SVG pod stronę, zamiana tekstu na krzywe, odtworzenie wektora z rastra – samo słowo „SVG”, „logo”, „favicon”, „wektor” wystarczy jako sygnał."
---

# Inkscape – pakiet grafika wektorowego

## Kiedy i po co

Inkscape działa tu wyłącznie bez okna, jako silnik edycji i eksportu SVG. Sięgaj po ten pakiet, gdy
trzeba **przygotować logo lub grafikę wektorową do użycia** (strona, druk, aplikacja, klient):
zamiana tekstu na krzywe, przycięcie do rysunku, eksport po id, PDF wektorowy, favicony, warianty
barwne, druk CMYK, odtworzenie wektora z rastra.

Nie używaj Inkscape, gdy wystarczy sam render SVG→PNG (→ `resvg`, 5× szybszy: 0,03 s vs 0,14 s),
optymalizacja SVG na WWW (→ `svgo`, po Inkscape), retusz rastrów (→ `magick`, GIMP), logo 3D
i animacja (→ skille `logo3d`, `lottie-narzedzia`, `blender`).

## Model mentalny specjalisty

1. **Jeden wzorzec, wiele wyjść.** Źródłem prawdy jest jeden SVG (z tekstem edytowalnym); wszystko
   inne – krzywe, PNG, PDF, favicony, warianty – generuje się skryptem, nigdy ręcznie. Zmiana w logo
   = ponowne uruchomienie skryptu.
2. **Plik oddany na zewnątrz nie zależy od niczego**: tekst w krzywych, brak fontów, brak odwołań
   http, brak rozszerzeń edytorów, viewBox obecny, strona przycięta do rysunku.
3. **Kontrola to pomiar, nie oglądanie**: liczba `<text>`, `pdffonts`, wymiary PNG, RMSE przed/po
   tym samym silnikiem, kontrast WCAG, TAC. Oko – na końcu, na planszy podglądu.
4. **Logo musi działać w 1 kolorze i w 16 px** – inaczej to ilustracja, nie znak (szczegóły:
   `references/rzemioslo-logo.md`).
5. **Inkscape milczy przy błędach**: brakujący krój podmienia bez komunikatu, zły id pomija z kodem 0,
   `--export-margin` ignoruje. Każdy eksport kończ sprawdzeniem pliku wynikowego.

## Uruchamianie

`inkscape` (nakładka `/danaco-nexus/danaco-programs/bin/inkscape`, Inkscape 1.4.3, pakiet systemowy). Zawsze
`inkscape WEJ [opcje] -o WYJ`; bez `-o`/`--export-*`/`--actions` próbuje otworzyć okno. Ostrzeżenia
`PangoFT2FontMap`/`GtkRecentManager` na stderr są nieszkodliwe – oceniaj kod wyjścia i plik
(`2>/dev/null` w skryptach). Kroje: fontconfig (3284 pliki z `/danaco-nexus/danaco-programs/zasoby/kroje`);
`fc-match "Nazwa"` musi zwrócić tę samą nazwę.

| Opcja | Działanie |
|---|---|
| `-o PLIK` / `--export-type=png,pdf,svg,eps,ps` | wyjście, kilka typów naraz |
| `-w N` / `-h N` / `--export-dpi=N` | rozmiar PNG (jeden wymiar zachowuje proporcje; oba – rozciągają) |
| `-T` (`--export-text-to-path`) | tekst → krzywe (SVG/PDF/EPS; w PNG bez znaczenia) |
| `-l` (`--export-plain-svg`) | SVG bez `inkscape:`/`sodipodi:` |
| `--export-area-drawing` | strona = rysunek (usuwa puste pole; zmienia viewBox w SVG) |
| `--export-id=ID --export-id-only` | jeden obiekt, bez reszty |
| `--vacuum-defs` | usuwa nieużywane gradienty/filtry z `<defs>` |
| `--query-all` / `--query-id=ID --query-width` | geometria: `id,x,y,w,h` |
| `--export-pdf-version=1.4\|1.5`, `--export-png-color-mode=RGBA_8\|Gray_8…` | szczegóły formatu |
| `--actions="a;b:arg;export-do"` | łańcuch operacji w jednym procesie (`references/akcje-i-zaawansowane.md`) |
| ~~`--export-margin`~~ | **ignorowane w 1.4.3** (sprawdzone dla PDF i PNG) – margines przez magick/viewBox |

## Przepisy

### A. Komplet plików logo (najczęstsze zlecenie)
```bash
inkscape logo.svg --query-all 2>/dev/null          # znajdź id sygnetu (grupa ze znakiem)
bash scripts/zestaw-logo.sh logo.svg wyjscie/ sygnet 240
```
Decyzje: ID_SYGNETU podaj zawsze, gdy logo ma znak – favicon z całego poziomego logo jest
nieczytelny. SZEROKOSC_CSS = szerokość, w jakiej logo stoi w nagłówku strony (zwykle 160–280 px).
Skrypt kończy się kodem 1, gdy którakolwiek kontrola nie przejdzie – nie oddawaj wtedy plików.
Wynik i liczby: `examples/01-zestaw-logo.md` (1,35 s, 12 kontroli, SVG na WWW 6 kB).

### B. Warianty barwne + kontrast
```bash
python3 scripts/warianty-logo.py wyjscie/logo-krzywe.svg wyjscie/warianty \
  --jasne "#F4F1EA" --ciemne "#1E2A23" --akcent "#2E7D4F" --detal "#FFFFFF"
```
`--detal` = barwy elementów wewnątrz znaku (prześwity); bez tego w mono znikają. „SŁABO” (< 3:1)
to sygnał dla projektu, nie dla skryptu – zaproponuj korektę barwy z liczbą
(`examples/02-warianty-kolorystyczne.md`: gradient 2,8:1 → przystanek #548F35 = 3,48:1).

### C. Tekst na krzywe / czysty SVG do przekazania
```bash
inkscape wej.svg -T -l --vacuum-defs --export-area-drawing -o wyj.svg
/usr/bin/grep -c '<text' wyj.svg           # musi być 0
svgo --multipass wyj.svg -o wyj-web.svg   # tylko dla WWW
```
Jeśli krój nie jest dostępny (`fc-match` zwraca inną nazwę), NIE zamieniaj na krzywe – utrwalisz
krój zastępczy. Najpierw zdobądź krój (kroje Google/fontsource są w `zasoby/kroje`).

### D. PNG o zadanym rozmiarze
- Na ekran: `-w` = szerokość CSS × 1, 2, 3. DPI dla ekranu nie ma znaczenia – liczą się piksele.
- Do druku z rastra: `--export-dpi=300` przy wymiarach SVG w mm (`width="85mm"`).
- Margines: `magick wyj.png -bordercolor none -border 20 wyj-m.png` (bo `--export-margin` nie działa).
- Tło pełne (apple-touch-icon, JPG): `-b "#FFFFFF" -y 1` albo `magick … -background X -alpha remove`.

### E. Eksport wielu obiektów (plansza wariantów, sprite ikon)
```bash
bash scripts/eksport-po-id.sh plansza.svg wyj/ 256 '^(ikona|wariant)-'
```
Skrypt pomija id o zerowej geometrii (gradienty z `<defs>`) i raportuje brakujące pliki.

### F. Druk (wizytówka, ulotka, naklejka)
Źródło w mm (`viewBox` w mm), tło od −spad, potem:
```bash
PROFIL=/usr/share/color/icc/ISOcoated_v2_bas.ICC bash scripts/druk-cmyk.sh wizytowka.svg wizytowka-cmyk.pdf 3
```
Profil wg papieru: powlekany `ISOcoated_v2_bas.ICC`, niepowlekany `PSO_Uncoated_ISO12647_bas.ICC`
(TAC tła wizytówki 273% → 256% – mieści się w normie bez korekty).
Czytaj wynik: fonty 0, format = netto + 2×spad, TAC ≤ 300% (powlekany), „spad zadrukowany”.
Szczegóły i progi: `references/druk.md`; przykład: `examples/04-wizytowka-druk.md`.

### G. Klient ma tylko PNG/JPG logo
```bash
bash scripts/wektoryzuj-kolory.sh logo.png logo.svg '#FFFFFF,#2E7D4F,#1E2A23' 6   # paleta marki z tłem na początku listy
bash scripts/wektoryzuj.sh skan.png znak.svg 55 '#000000' 4                      # jedna barwa
```
Decyzje: znane barwy marki → paleta (dokładne barwy, 2× mniej ścieżek niż tryb automatyczny);
drobny tekst → nie wektoryzuj, złóż krojem; gradienty i cienie → odtwórz ręcznie w SVG.
Zawsze oglądaj `*-porownanie.png` (`examples/03-wektoryzacja-logo-klienta.md`).

### H. Audyt cudzego SVG przed publikacją / wgraniem do CMS
```bash
bash scripts/kontrola-svg.sh plik.svg
```
Wykrywa: brak viewBox, `<text>` i brakujące kroje, osadzone rastry, odwołania http, `<script>`
i `on*=` (XSS w SVG wgrywanym na stronę!), foreignObject, filtry, śmieci edytorów, nadmiar precyzji.

### I. Operacje na ścieżkach jednym procesem
Sygnet jako jeden kontur (grawer, wycinarka, maska CSS, font ikon) – łańcuch
`object-stroke-to-path;selection-ungroup;path-union;page-fit-to-selection` w
`references/akcje-i-zaawansowane.md` (sprawdzony: 1 `<path>`, 0 obrysów).

## Kryteria jakości efektu

| Kryterium | Próg / metoda |
|---|---|
| tekst w plikach oddawanych | 0 `<text>` w SVG, 0 fontów w `pdffonts` |
| wierność po przekształceniach | RMSE < 1% tym samym silnikiem (resvg przed/po) |
| SVG na WWW | viewBox jest, < 10 kB dla logo, brak `inkscape:`/`sodipodi:`, brak skryptów |
| PNG | dokładne wymiary 1x/2x/3x, kanał alfa (`srgba`), sRGB 8 bit |
| favicon | z sygnetu, kwadrat, 16/32/48 w .ico; wypełnienie favicon-16 15–70% pikseli |
| kontrast wariantów | grafika ≥ 3:1, tekst deskryptora ≥ 4,5:1 do tła |
| druk | format netto + spad, TAC ≤ 300% (powlekany), tekst ≥ 6 pt, linie ≥ 0,25 pt |

## Lista kontrolna przed oddaniem

- [ ] `fc-match` dla każdego kroju zwraca ten krój (inaczej Inkscape po cichu podmienił).
- [ ] Skrypt zakończył się „WYNIK: wszystkie kontrole przeszły” / „bez błędów”.
- [ ] Obejrzana plansza podglądu (logo, favicon 32 powiększony, warianty na tłach).
- [ ] Warianty: pozytyw, negatyw, mono czarne/białe, sam sygnet; „SŁABO” opisane klientowi z propozycją.
- [ ] apple-touch-icon z tłem pełnym; `favicon.ico` 3 rozmiary.
- [ ] Druk: PDF CMYK, spad, TAC, fonty 0; uprzedzenie o barwach poza gamutem.
- [ ] Nazwy plików: małe litery, bez spacji/polskich znaków, układ-wariant-format.
- [ ] Do klienta trafia też źródło (SVG z tekstem edytowalnym), a pliki próbne usunięte (`rm`).

## Łańcuchy z innymi programami katalogu

- `svgo` – kompresja SVG na WWW (po Inkscape). `resvg` – szybki, wierny render i porównania.
- `magick` (skill `magick`) – marginesy, dopełnienie do kwadratu, .ico, plansze, `compare`.
- `potrace` – wektoryzacja (skrypty G). `gs`, `pdfinfo`, `pdffonts`, `pdfimages`, `qpdf` – druk i kontrola PDF.
- `oxipng`/`pngquant` – kompresja PNG po eksporcie (`pngquant` stratny – nie dla logo z gradientem bez sprawdzenia).
- `logo3d` – logo w krzywych z tego pakietu jest wejściem do wyciągnięcia w 3D; `lottie-narzedzia` –
  animacja logo (SVG w krzywych, rozbite na warstwy po id); `blender` – makiety z logo.
- `zasoby/logotypy` (simple-icons, indeks Wikidata) – logotypy innych marek do zestawień (uwaga na prawa do znaków).

## Nawigacja po pakiecie

| Sytuacja | Plik |
|---|---|
| komplet plików logo | `scripts/zestaw-logo.sh` → `examples/01-zestaw-logo.md` |
| warianty barwne, kontrast | `scripts/warianty-logo.py` → `examples/02-warianty-kolorystyczne.md` |
| projektujesz / oceniasz logo, paczka dla klienta, favicony | `references/rzemioslo-logo.md` |
| PNG/JPG klienta → wektor | `scripts/wektoryzuj-kolory.sh`, `scripts/wektoryzuj.sh` → `examples/03-…` |
| druk, CMYK, spad, TAC | `scripts/druk-cmyk.sh`, `references/druk.md` → `examples/04-wizytowka-druk.md` |
| audyt SVG (WWW, CMS, bezpieczeństwo) | `scripts/kontrola-svg.sh` |
| wiele obiektów z planszy | `scripts/eksport-po-id.sh` |
| łańcuchy `--actions`, PDF wielostronicowe, wybór silnika | `references/akcje-i-zaawansowane.md` |
| coś nie działa / dziwny wynik | `references/bledy.md` |
| pliki wzorcowe do prób | `examples/logo-wzor.svg` (tekst Figtree, gradient, id `sygnet`), `examples/wizytowka.svg` |

Wszystkie skrypty i przykłady uruchomione na tym serwerze 01.10.2026.

## Licencja

Inkscape – GPL-2.0-or-later; użycie komercyjne bez ograniczeń, pliki wynikowe należą do autora.
potrace – GPL-2.0; Ghostscript – AGPL-3.0 (użycie jako narzędzie – bez obowiązków wobec plików wynikowych).
