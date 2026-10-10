---
name: resvg
description: "Renderuje SVG do PNG wiernie wobec specyfikacji (resvg 0.48, Rust): gradienty, maski, filtry, tekst krojami z fontconfig, wymiar w pikselach, skali albo DPI, przezroczyste tło lub kolor, wycięcie elementu po id, lista elementów z ramkami (--query-all). Używaj zawsze, gdy trzeba zobaczyć SVG jako obraz albo oddać PNG: render kontrolny logo i ikon, eksport znaku w wielu rozmiarach (favicony, PWA, social media), podgląd SVG wygenerowanego skryptem, porównanie przed i po optymalizacji, także gdy użytkownik nie wymienia resvg. PDF, EPS i wielostronicowy dokument: rsvg-convert; masowy render geometrii bez tekstu: tvg-svg2png."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (/danaco-nexus/danaco-programs/bin/resvg, plik binarny bez zależności); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0604
  program: resvg
  dziedzina: grafika
  plik: SKILL.md
  wersja-programu: "0.48.1"
---

# resvg — SVG do PNG

`resvg` czyta SVG, buduje z niego drzewo (biblioteka `usvg`: style, `use`, tekst zamieniony na
krzywe) i rysuje je do PNG. Jest jednym plikiem binarnym bez przeglądarki, na serwerze render logo
trwa 20–60 ms. Wynik jest tylko PNG, za to najdokładniejszy z rendererów na serwerze przy filtrach,
maskach i gradientach.

## Kiedy sięgać, a kiedy po sąsiada

| Zadanie | Narzędzie |
|---|---|
| PNG z logo, ikony, ilustracji; render kontrolny po każdej zmianie SVG | **resvg** |
| lista elementów i ich ramek, wycięcie jednego elementu po `id` | **resvg** (`--query-all`, `--export-id`) |
| PDF, PS, EPS, kilka SVG w jeden PDF, strona A4, wymiary w mm | `rsvg-convert` |
| tysiące ikon bez tekstu, cały katalog jednym procesem | `tvg-svg2png` (gubi `<text>`) |
| SVG z animacją, JavaScriptem albo fontami webowymi `@font-face url()` | przeglądarka (`chrome --headless --screenshot`) |
| zmniejszenie pliku SVG | `svgo`; edycja geometrii i tekst na krzywe: `inkscape` |

## Miejsce w ścieżce logo

Krok 5 ścieżki logo, kontrola i eksport. Przychodzi SVG złożony w `inkscape` i zoptymalizowany
przez `svgo` (napis już jako krzywe z `hb-view` albo `inkscape --export-text-to-path`). resvg robi
z niego render kontrolny (porównanie z wersją przed `svgo`, przepis 4) i PNG w docelowych rozmiarach
(przepis 2), które idą dalej do `favicons`, `pwa-asset-generator`, `oxipng` i mockupu. Ręczne
rysowanie SVG w kodzie nie zastępuje tej ścieżki: resvg tylko pokazuje, co zostało zaprojektowane.

## Najważniejsze opcje

`resvg [OPCJE] wejście.svg wyjście.png` (`-` zamiast wejścia czyta stdin, `-c` pisze PNG na stdout)

| Opcja | Znaczenie |
|---|---|
| `-w N`, `-h N`, `-z N` | szerokość, wysokość w px (druga proporcjonalnie) albo mnożnik rozmiaru z pliku |
| `--dpi N` | DPI dla jednostek fizycznych (`mm`, `cm`, `in`) w pliku; przy samym `viewBox` nic nie zmienia |
| `--background KOLOR` | tło zamiast przezroczystości (`white`, `#0b0d14`) |
| `--query-all` | wypisuje `id,x,y,szer,wys` każdego elementu z `id`; nie renderuje |
| `--export-id ID` | renderuje jeden element przycięty do jego ramki; `--export-area-page` zostawia całe płótno |
| `--export-area-drawing` | przycina render całej sceny do narysowanej treści (nie działa z `--export-id`) |
| `--sans-serif-family`, `--serif-family`, `--font-family` | na jaki krój mapować nazwy ogólne i brak `font-family` |
| `--use-font-file`, `--use-fonts-dir`, `--skip-system-fonts` | kroje spoza fontconfig; render deterministyczny |
| `--stylesheet PLIK.css` | dodatkowy CSS (warianty kolorów bez edycji pliku) |
| `--resources-dir KAT` | katalog dla ścieżek względnych przy czytaniu ze stdin |
| `--list-fonts`, `--perf`, `--quiet` | diagnostyka kroju i czasu; `--quiet` ukrywa ostrzeżenia, więc nie używaj go przy nowym pliku |

Pełna tabela z wartościami domyślnymi i lista kontrolna „napis zniknął”: `references/flagi-i-diagnostyka.md`.

## Przepisy

Każdy przepis tworzy własne dane. Ostrzeżenia `fontdb ... malformed font` o czterech plikach
open-sauce-sans z `zasoby/kroje` są szumem przy każdym uruchomieniu; przepisy je odfiltrowują.

### 1. Napis znika bez błędu — i jak go odzyskać

resvg nie pyta fontconfig o kroje ogólne: `sans-serif` to dla niego Arial, `serif` Times New Roman,
a żadnego z nich na serwerze nie ma. Element `<text>` wypada wtedy z drzewa: nie ma go w PNG ani
w `--query-all`, kod wyjścia jest 0, zostaje tylko ostrzeżenie na stderr.

```bash przepis
cat > logo.svg <<'EOF'
<svg xmlns="http://www.w3.org/2000/svg" width="400" height="200" viewBox="0 0 400 200">
<rect id="tlo" width="400" height="200" rx="24" fill="#1d4ed8"/>
<text id="napis" x="40" y="120" font-family="sans-serif" font-size="56" fill="#fff">Żółć</text></svg>
EOF
echo "bez mapowania: $(resvg --query-all logo.svg 2>/dev/null | cut -d, -f1 | tr '\n' ' ')"
echo "z Noto Sans: $(resvg --sans-serif-family 'Noto Sans' --query-all logo.svg 2>/dev/null | cut -d, -f1 | tr '\n' ' ')"
resvg logo.svg -w 400 brak.png 2>&1 | grep -o "No match for 'sans-serif'" || true
# oczekiwane: bez mapowania: tlo
# oczekiwane: z Noto Sans: tlo napis
# oczekiwane: No match for 'sans-serif'
```

W pliku podawaj prawdziwą nazwę kroju z `fc-list` (np. `Inter`, `Noto Sans`), a w logo zamieniaj
napis na krzywe. Uwaga: gdy ustawisz `--serif-family` na istniejący krój, każdy nieznaleziony krój
(literówka w nazwie, brak kroju marki) zostaje po cichu zastąpiony nim — bez ostrzeżenia.

### 2. Eksport znaku w wielu rozmiarach z kontrolą kroju

Skrypt renderuje każdy rozmiar z wektora (ostrzej niż skalowanie jednego PNG) i przerywa, gdy
resvg zgłosi brak kroju.

```bash przepis
printf '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"><rect width="100" height="100" rx="20" fill="#1d4ed8"/><circle cx="50" cy="50" r="28" fill="#f59e0b"/></svg>' > znak.svg
"$SKILL_DIR/scripts/eksport-png.sh" znak.svg png 16 32 180 512 >/dev/null
for f in png/*.png; do magick identify -format '%f %wx%h %[channels]\n' "$f"; done
# oczekiwane: znak-512.png 512x512 srgba
# oczekiwane: znak-16.png 16x16
```

Tło zostaje przezroczyste (`srgba`). Ikonę `apple-touch-icon` i JPEG renderuj z `--background`,
bo iOS i JPEG zamieniają przezroczystość na czerń. Po eksporcie dociśnij PNG `oxipng -o 3`
(PNG z resvg jest słabo skompresowany, zwykle 3–4 razy większy).

### 3. Arkusz ikon: lista elementów i wycięcie jednego

```bash przepis
cat > arkusz.svg <<'EOF'
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 96 32">
<g id="ikona-kolo"><circle cx="16" cy="16" r="12" fill="#1d4ed8"/></g>
<g id="ikona-kwadrat"><rect x="40" y="4" width="24" height="24" fill="#f59e0b"/></g></svg>
EOF
resvg --query-all arkusz.svg
resvg --export-id ikona-kwadrat -w 48 arkusz.svg kwadrat.png
resvg --export-id ikona-kwadrat --export-area-page arkusz.svg strona.png
magick identify -format '%f %wx%h\n' kwadrat.png strona.png
# oczekiwane: ikona-kwadrat,40,4,24,24
# oczekiwane: kwadrat.png 48x48
# oczekiwane: strona.png 96x32
```

Cały arkusz naraz: `"$SKILL_DIR/scripts/wytnij-ikony.sh" arkusz.svg ikony 64 ikona-` (prefiks
odcina tło i grupy pomocnicze).

### 4. Render kontrolny: czy optymalizacja nie zmieniła obrazu

Renderuj oryginał i wersję po `svgo` w tym samym rozmiarze i licz różne piksele. Zero albo
pojedyncze piksele to zgodność; setki to zmieniona geometria (zbyt niska precyzja `svgo -p`).

```bash przepis
cat > znak.svg <<'EOF'
<svg xmlns="http://www.w3.org/2000/svg" width="240" height="240" viewBox="0 0 24 24"><path fill="#1d4ed8" d="M12 2.25C17.3848 2.25 21.75 6.6152 21.75 12S17.3848 21.75 12 21.75 2.25 17.3848 2.25 12 6.6152 2.25 12 2.25ZM12 6.375C8.8934 6.375 6.375 8.8934 6.375 12S8.8934 17.625 12 17.625 17.625 15.1066 17.625 12 15.1066 6.375 12 6.375Z"/></svg>
EOF
svgo znak.svg -o domyslnie.svg -q
svgo znak.svg -o p1.svg -p 1 -q
for f in znak domyslnie p1; do resvg -w 240 "$f.svg" "$f.png" 2>/dev/null; done
echo "domyślnie: $(magick compare -metric AE -fuzz 2% znak.png domyslnie.png null: 2>&1 | cut -d' ' -f1)"
echo "-p 1: $(magick compare -metric AE -fuzz 2% znak.png p1.png null: 2>&1 | cut -d' ' -f1)"
# oczekiwane: domyślnie: 0
```

Przy `-p 1` i `viewBox` 24 jednostek zmienia się ok. 2% pikseli (1300 z 57 600) — przy logo to
widoczne zniekształcenie krzywych.

### 5. Ostrość ikony w małym rozmiarze

Linia 1 px na współrzędnej całkowitej leży na granicy pikseli i rozmywa się na dwie szare kolumny;
na `.5` trafia w środek piksela. Licz piksele półprzezroczyste w kanale alfa.

```bash przepis
for x in 4 4.5; do
  printf '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 16 16"><path d="M%s 2V14" stroke="#000" stroke-width="1"/></svg>' "$x" > l.svg
  resvg -w 16 l.svg l.png 2>/dev/null
  echo "x=$x: półprzezroczystych $(magick l.png -alpha extract -fx 'u>0.02&&u<0.98' -format '%[fx:int(mean*w*h)]' info:)"
done
# oczekiwane: x=4.5: półprzezroczystych 0
```

Ikony rysuj na siatce rozmiaru docelowego i eksportuj w całkowitych wielokrotnościach siatki
(16 → 16, 32, 48). Ikona 16 renderowana na 24 zawsze będzie miękka; dla 16 px przygotuj osobny,
uproszczony wariant.

## Pułapki

- Napis znika bez błędu (przepis 1); po każdym renderze pliku z tekstem sprawdź `--query-all`
  albo przeglądaj stderr. Krzywe zamiast tekstu usuwają problem całkowicie.
- Błędny kolor (`fill="#82711"`) daje czarny kształt i tylko ostrzeżenie „Failed to parse fill value”.
- Ze stdin resvg nie zna katalogu pliku: `<image href="obraz.png">` się nie wczyta bez `--resources-dir`.
- `-w` i `-h` naraz nie rozciągają obrazu ani nie dają płótna o tych wymiarach: resvg mieści
  rysunek w ramce i oddaje PNG o jego proporcjach (plik 2:1 z `-w 400 -h 400` daje 400×200).
  Stały kadr (Open Graph 1200×630) składaj w `magick` na tle o dokładnym wymiarze.
- `--dpi` działa tylko na wymiary w `mm`, `cm`, `in`; plik z samym `viewBox` skaluj `-w` albo `-z`.
- resvg nie odtwarza animacji SMIL ani CSS i nie uruchamia skryptów — rysuje stan początkowy.
- Każdy plik to osobny proces z ładowaniem bazy krojów (ok. 12 ms); przy setkach plików użyj
  `parallel` albo `tvg-svg2png` dla katalogu bez tekstu.

## Pliki paczki

- `scripts/eksport-png.sh` — PNG w wielu szerokościach z przerwaniem przy braku kroju (przepis 2);
  użyj przy eksporcie logo i ikon do wdrożenia.
- `scripts/wytnij-ikony.sh` — każdy element z `id` (opcjonalnie z prefiksem) do osobnego PNG;
  użyj przy arkuszu ikon z jednego pliku.
- `references/flagi-i-diagnostyka.md` — pełna tabela opcji z wartościami domyślnymi, lista
  kontrolna „napis zniknął”, porównanie rendererów i kompresja PNG; sięgnij przy nietypowym pliku
  albo rozbieżności między rendererami.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `resvg` · danaco-id-0604 · plik `SKILL.md`
