---
name: odiff
description: "Porównuje dwa obrazy piksel po pikselu (odiff 4.5.0, SIMD, AVX-512), zapisuje obraz różnic, maskę albo nakładkę i kończy się kodem wyjścia 0, 21 lub 22 gotowym do kontroli w CI; ignoruje wskazane regiony i antyaliasing, ma tryb serwera JSON do wielu porównań. Używaj zawsze, gdy pada „regresja wizualna”, „porównaj dwa zrzuty ekranu”, „czy wygląd się zmienił po wdrożeniu”, „obraz różnic”, „czy te obrazy są identyczne”, także gdy użytkownik nie wymienia odiff. Ocena percepcyjna to dssim, całe katalogi zrzutów z raportem HTML to reg-cli, zrzuty stron w wielu szerokościach to backstop."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1041
  program: odiff
  dziedzina: testy
  plik: SKILL.md
  wersja-programu: "4.5.0"
---

# odiff

Najszybsza na serwerze odpowiedź na pytanie „czy obraz B różni się od wzorca A i gdzie”. Wynik
jest binarny (kod wyjścia), więc odiff nadaje się do kontroli w skryptach i CI; nie ocenia, czy
różnica jest widoczna dla człowieka.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `odiff` → `/danaco-nexus/danaco-programs/bin/odiff` → `web/odiff/program/node_modules/.bin/odiff` (binarka `@odiff/linux-x64`) |
| wersja | odiff 4.5.0 (`odiff --version`) |
| procesor | AVX-512 dostępny; ścieżka asemblerowa włącza `--enable-asm` |
| kody wyjścia | 0 obrazy zgodne; 22 różne piksele; 21 inny rozmiar, ale tylko z `--fail-on-layout`; 1 błąd użycia |
| formaty | PNG, JPEG, WebP, TIFF na wejściu; obraz różnic zawsze PNG RGBA |

Kiedy co innego: „czy różnica jest widoczna dla oka”, dobór jakości kompresji — `dssim`; dwa
katalogi zrzutów z raportem HTML i zatwierdzaniem wzorca — `reg-cli`; scenariusze stron w kilku
szerokościach — `backstop`; samo wykonanie zrzutu — `playwright` albo `shot-scraper`.

## Przepisy

### Kontrola: identyczne, różne, obraz różnic

```bash przepis
magick -size 200x100 xc:white -fill '#1f4e78' -draw 'rectangle 20,20 80,60' wzorzec.png
magick wzorzec.png -fill red -draw 'rectangle 150,70 160,80' nowy.png
odiff wzorzec.png wzorzec.png && echo "kod=0"
odiff wzorzec.png nowy.png roznica.png || echo "kod=$?"
magick identify -format '%w x %h %[channels]\n' roznica.png
# oczekiwane: Images are identical
# oczekiwane: kod=0
# oczekiwane: Found 121 different pixels (0.61%)
# oczekiwane: kod=22
# oczekiwane: 200 x 100 srgba
```

Plik różnic powstaje tylko wtedy, gdy różnice są; przy zgodnych obrazach go nie ma, więc nie
sprawdzaj jego istnienia jako dowodu porównania.

### Wynik do skryptu i lokalizacja zmiany

```bash przepis
magick -size 200x100 xc:white -fill '#1f4e78' -draw 'rectangle 20,20 80,60' a.png
magick a.png -fill red -draw 'rectangle 150,70 160,80' b.png
odiff --parsable-stdout a.png b.png r.png || echo "kod=$?"
{ odiff --output-diff-lines a.png b.png r.png || true; } | tail -1
# oczekiwane: 121;0.61
# oczekiwane: kod=22
# oczekiwane: Different lines: 70, 71
```

`--parsable-stdout` daje `piksele;procent` (`cut -d';' -f2`). `--output-diff-lines` i
`--output-diff-cols` podają numery wierszy i kolumn z różnicą — od nich zacznij opis „gdzie”.

### Inny rozmiar: kod 21 tylko z `--fail-on-layout`

```bash przepis
magick -size 200x100 xc:white a.png
magick -size 100x100 xc:white c.png
odiff --fail-on-layout a.png c.png r1.png || echo "kod=$?"
odiff a.png c.png r2.png || echo "kod=$?"
# oczekiwane: Images have different dimensions
# oczekiwane: kod=21
# oczekiwane: kod=22
```

Bez `--fail-on-layout` inny rozmiar to zwykła różnica pikseli (tu 62,51%, kod 22). W kontroli w CI
dawaj tę opcję zawsze, żeby „zmienił się układ” dało się odróżnić od „zmieniła się treść”.

### Regiony dynamiczne, maska i nakładka

```bash przepis
magick -size 200x100 xc:white -fill '#1f4e78' -draw 'rectangle 20,20 80,60' a.png
magick a.png -fill red -draw 'rectangle 150,70 160,80' b.png
odiff -i 145:65-165:85 a.png b.png r.png && echo "kod=0"
odiff --diff-mask a.png b.png maska.png >/dev/null || echo "maska=$?"
odiff a.png b.png nakladka.png --diff-overlay 0.3 >/dev/null || ls nakladka.png
# oczekiwane: Images are identical
# oczekiwane: kod=0
# oczekiwane: maska=22
# oczekiwane: nakladka.png
```

Region to `x1:y1-x2:y2` (dwukropek w parze, przecinek między regionami:
`-i 0:0-200:40,300:10-390:50`); zapis z przecinkiem w parze kończy się błędem formatu. Maska
zostawia tylko zmienione piksele na przezroczystym tle (do nałożenia `magick … -composite`).
`--diff-overlay` przyjmuje opcjonalną wartość, więc stawiaj go **za** plikami — przed plikami
pochłania pierwszy z nich i kończy się „Missing required arguments”.

### Tryb serwera: wiele porównań bez startu procesu

```bash przepis
magick -size 200x100 xc:white a.png
magick a.png -fill red -draw 'rectangle 150,70 160,80' b.png
echo '{"requestId":1,"base":"a.png","compare":"b.png","output":"s.png","options":{"threshold":0.1}}' | timeout 10 odiff --server
# oczekiwane: {"ready":true}
# oczekiwane: "match":false,"reason":"pixel-diff","diffCount":121
```

Każdy wiersz JSON na wejściu to jedno porównanie, odpowiedź przychodzi wierszem z tym samym
`requestId`. Przy setkach zrzutów oszczędza start procesu; proces kończy się po zamknięciu wejścia.

## Progi: co liczby naprawdę wykrywają

Pomiar na karcie produktu 800×500 (zrzut Chrome, 02.10.2026), `odiff --parsable-stdout`:

| Wariant | domyślnie | `--aa` | `-t 0.3` |
|---|---|---|---|
| ten sam render drugi raz | 0 | 0 | 0 |
| zapis przez JPEG q85 | 0,69% | 0,69% | 0 |
| kolor przycisku `#1f4e78`→`#1f4e7a` | 0 | 0 | 0 |
| cena 39,99 → 34,99 zł | 0,02% | 0,01% | 0,02% |
| przesunięcie treści o 1 px | 2,69% | 1,19% | 1,58% |
| inna czcionka | 3,51% | 1,82% | 2,39% |

Wnioski: zmiana ceny, najważniejsza biznesowo, daje najmniejszy sygnał, a próg procentowy („błąd
powyżej 0,1%”) ją przepuści. Dlatego rób zrzuty deterministyczne (stałe okno, skala, czcionki,
zamrożone animacje), porównuj z progiem `-t` domyślnym albo niższym i traktuj każdą różnicę jako
do przeglądu; treści krytyczne (ceny, kwoty) sprawdzaj dodatkowo asercją tekstową w teście e2e.
`-t` (0–1) to czułość koloru pojedynczego piksela, nie dopuszczalny odsetek pikseli. Porównuj PNG
z PNG — zrzut choć raz zapisany jako JPEG różni się od wzorca.

Wydajność: zrzut 3840×2160 porównuje się w ok. 0,1 s; `--reduce-ram-usage` przy bardzo dużych
obrazach na obciążonym serwerze.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| skrypt z `set -e` przerywa się na porównaniu | kod 22 przy różnicy | `odiff … \|\| kod=$?` i jawna obsługa 21/22 |
| obrazy różnych rozmiarów dają „różnicę” zamiast błędu | brak `--fail-on-layout` | dodaj opcję, oczekuj kodu 21 |
| `Invalid ignore regions format` | przecinek w parze współrzędnych | `x1:y1-x2:y2` |
| `Missing required arguments` | `--diff-overlay` przed plikami | opcja za plikami |
| brak pliku różnic | obrazy zgodne | sprawdzaj kod wyjścia, nie plik |
| fałszywe alarmy między maszynami | inny antyaliasing czcionek | `--aa` albo wzorce z tej samej maszyny |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `odiff` · danaco-id-1041 · plik `SKILL.md`
