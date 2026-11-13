---
name: python-ocena
description: "Maszynowa ocena wyniku wizualnego na procesorze: agent iteruje obrazy, grafiki, strony, zrzuty ekranu, znaki i palety do progu jakości zamiast zgadywać. Metryki bez wzorca (NIQE, MUSIQ, CLIP-IQA, estetyka), zgodność obrazu z opisem (ImageReward, HPSv2, CLIP), ocena zrzutu strony (kontrast, kolory, hierarchia, przepełnienie), test znaku w 16 px, daltonizm, ΔE koloru marki, mapa uwagi widza UNISAL, regresja wizualna. Progi liczbowe zmierzone na wzorcach Nexusa i kontrprzykładach. Używaj zawsze, gdy pada „wybierz najlepszy wariant”, „czy to jest dobre”, „sprawdź zrzut”, „czy wzrok trafia w przycisk”, „czy kolor się zgadza”, także bez wzmianki o ocenie."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-0985
  program: python-ocena
  dziedzina: obraz
  plik: SKILL.md
  wersja-programu: "Python 3.12, pyiqa 0.1.16, torch 2.14.0+cpu"
---

# python-ocena: maszynowa ocena wyniku

Bez pomiaru agent zatrzymuje się na pierwszej wersji, która wygląda „w porządku”, albo poprawia na ślepo. Z pomiarem pętla ma kształt: **wygeneruj kilka wariantów, zmierz, popraw jedną wadę, wybierz**, a próg liczbowy mówi,
kiedy skończyć. Ta paczka daje skrypty oceny i progi **zmierzone** na wzorcach (strony i znaki Nexusa i e-kancelarii, 60 zdjęć z 360 pogorszeniami, znane palety) oraz na kontrprzykładach, a nie wzięte z pamięci.
Miary nie zastępują idei ani oka: najpierw koncepcja, potem wykonanie, potem pomiar, potem obejrzenie wyniku. Wykonanie poprawne technicznie, ale płaskie, przejdzie pomiar i nadal będzie złe.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `python-ocena` → `/danaco-nexus/danaco-programs/images/ocena/srodowisko/bin/python` (skrypt uruchamiający) |
| pakiety | pyiqa 0.1.16, torch 2.14.0+cpu, ImageReward, hpsv2, clip, daltonlens, colour, scikit-image, scipy, Pillow, numpy |
| wagi | `/danaco-nexus/danaco-programs/models/ocena/`; pyiqa w `/danaco-nexus/danaco-cache/models/torch/hub/pyiqa` |
| mapa uwagi | `/danaco-nexus/danaco-programs/images/unisal/program/run.py` (skrypty paczki wywołują ją same) |
| zrzuty stron | `scripts/zrzut-ramki.mjs` (Node i Playwright serwera) |
| zasady | `device='cpu'`, opisy po angielsku, `HF_HUB_OFFLINE=1`, `OMP_NUM_THREADS=4`, `nice -n 10`, jedna rodzina modeli na raz (ImageReward, HPS i LAION razem to ok. 12 GB) |

## Jak myśleć o zadaniu

1. **Kontrakt przed wykonaniem.** Zapisz, jakie miary i jakie progi uznajesz za gotowe, zanim zobaczysz pierwszy wariant (`references/evaluation-workflow.md`).
2. **Wady są różne, więc reguły są osobne.** Strona słaba jest słaba inaczej niż druga słaba: nie szukaj jednej liczby „ładne”, szukaj reguł na konkretne wady (kontrast, kolory, hierarchia, przepełnienie).
3. **Miara ma populację.** Progi dla zdjęć nie działają dla obrazów z generatora, a modele estetyki nie znają stron ani znaków. Wybierz miarę do materiału (tabela niżej).
4. **Tanio najpierw.** Odsiew całej serii tanimi miarami, drogie modele tylko dla ocalałych, oko dla finalistów.
5. **Jedna wada, jedna poprawka.** Dwie iteracje bez poprawy to powrót do koncepcji, nie do ustawień.
6. **Miara mierzy to, co jej wskażesz.** Gdy bohaterem ekranu nie jest nagłówek, wskaż go; gdy wynik miary przeczy oku, wygrywa oko.

## Droga pracy

1. **Koncepcja i kontrakt** (karta koncepcji, tabela progów dla materiału) → `references/evaluation-workflow.md`.
2. **Warianty** o różnych ideach (`comfyui`, `sd-cpp`, własny HTML, `inkscape`).
3. **Odsiew techniczny** serii jednym wywołaniem: obrazy `scripts/ocena-obrazu.py`, zrzuty `scripts/zrzut-ramki.mjs` i `scripts/ocena-ekranu.py`.
4. **Zgodność z zamówieniem** (obrazy): `scripts/zgodnosc.py` z krótkim opisem po angielsku.
5. **Miary specjalistyczne**: `kolor-marki.py`, `paleta-cvd.py`, `miejsce-na-tekst.py`, `kontrast-napisu.py`, `test-znaku.py`, `regresja-wizualna.py`.
6. **Oko**: obejrzyj PNG w pełnym rozmiarze i w miniaturze; strony w 1280 i 390 px.
7. **Poprawka jednej wady** i powrót do kroku 3, najwyżej trzy iteracje w kierunku.

## Wybór miar do materiału

| Materiał | Skrypty | Opis |
|---|---|---|
| zdjęcie, obraz z generatora | `ocena-obrazu.py`, `zgodnosc.py`, `ocena-estetyki` | `references/ocena-obrazow.md` |
| zrzut strony, sekcji, ekranu aplikacji | `zrzut-ramki.mjs`, `ocena-ekranu.py` | `references/ocena-ekranow.md` |
| baner z napisem | `miejsce-na-tekst.py`, `kontrast-napisu.py` | `references/mapa-uwagi.md` |
| znak, ikona | `test-znaku.py`, `kolor-marki.py` | `references/mark-and-icon.md` |
| paleta, wykres, kolor marki | `paleta-cvd.py`, `kolor-marki.py`, `daltonizm.py` | `references/kolor-i-daltonizm.md` |
| zmiana w istniejącej stronie | `regresja-wizualna.py` | `references/visual-regression.md` |

## Progi w skrócie

Pełna tabela ze źródłem każdego progu: `references/progi.md`.

| Miara | Dobry | Uwaga | Odpada |
|---|---|---|---|
| zdjęcie (dłuższy bok do 640 px): NIQE, MUSIQ, CLIP-IQA | żadna miara gorsza od progu (NIQE ≤ 6,6; MUSIQ ≥ 54; CLIP-IQA ≥ 0,54) | jedna miara gorsza | dwie miary gorsze albo rozstęp jasności poniżej 0,38 |
| zgodność z opisem, zdjęcia z krótkim opisem: ImageReward | powyżej −1,4 | −2,0…−1,4 | poniżej −2,0 |
| ekran: kontrast tekstu (10. percentyl, piksele) | co najmniej 4,5 | 3,0–4,5: sprawdź w DOM | poniżej 3,0 |
| ekran: kolory akcentu, przyciski w pierwszym ekranie (landing) | najwyżej 2 i najwyżej 3 | — | 3 i więcej, 4 i więcej |
| ekran: przepełnienie poziome | 0 px | — | powyżej 0 px |
| paleta: min ΔE2000 po symulacji daltonizmu | co najmniej 10 | 7–10 | poniżej 7 |
| kolor marki: ΔE2000 | do 2 | 2–5 | powyżej 5 |
| znak: zgodność sylwetki w 16 px (IoU) | co najmniej 0,80 i kontrast co najmniej 3,0 | — | poniżej |
| regresja: zmienione piksele | 0 identyczne, poniżej 0,2% drobna | 0,2–5% wyraźna | od 5% układ |

## Przepisy

### Ocena techniczna: ostre kontra rozmyte zdjęcie

```bash przepis
# limit: 900
magick /danaco-nexus/danaco-programs/assets/zdjecia/unsplash-lite/podglad/SJK01GnfZG4.jpg -resize 640x ostre.png
magick ostre.png -blur 0x4 rozmyte.png
OMP_NUM_THREADS=4 python-ocena "$SKILL_DIR/scripts/ocena-obrazu.py" ostre.png rozmyte.png 2> /dev/null | awk -F'\t' 'NR > 1 { print $1, $NF }'
# oczekiwane: ostre.png dobry
# oczekiwane: rozmyte.png odpada
```

### Zgodność z opisem: trafny i nietrafny opis

```bash przepis
# limit: 900
magick /danaco-nexus/danaco-programs/assets/zdjecia/unsplash-lite/podglad/SJK01GnfZG4.jpg -resize 640x liscie.png
printf 'liscie.png\tassorted dried leaves\nliscie.png\ta red sports car on a highway\n' > pary.tsv
OMP_NUM_THREADS=4 python-ocena "$SKILL_DIR/scripts/zgodnosc.py" pary.tsv --modele clip 2> /dev/null | awk -F'\t' 'NR == 2 { a = $3 } NR == 3 { b = $3 } END { print (a > b ? "trafny wyzszy" : "blad") }'
# oczekiwane: trafny wyzszy
```

### Ekran: słaba strona i strona z koncepcją

```bash przepis
# limit: 300
for s in petla-0-slaby petla-2-hierarchia; do
  node "$SKILL_DIR/scripts/zrzut-ramki.mjs" "file://$SKILL_DIR/assets/strony/$s.html" "$s.png" --szer 1280 --wys 800 > /dev/null
done
python-ocena "$SKILL_DIR/scripts/ocena-ekranu.py" petla-0-slaby.png petla-2-hierarchia.png 2> /dev/null | awk -F'\t' 'NR > 1 { print $1, $NF }' || true
# oczekiwane: petla-0-slaby.png kontrast,hierarchia,pustka
# oczekiwane: petla-2-hierarchia.png -
```

### Paleta: odróżnialność po symulacji daltonizmu

```bash przepis
python-ocena "$SKILL_DIR/scripts/paleta-cvd.py" "#1f77b4" "#ff7f0e" "#2ca02c" "#d62728" "#9467bd" "#8c564b" | awk -F'\t' 'NR > 1 { print $1, $4 }' || true
python-ocena "$SKILL_DIR/scripts/paleta-cvd.py" "#e69f00" "#56b4e9" "#009e73" "#0072b2" "#d55e00" "#cc79a7" > okabe.tsv && echo "Okabe-Ito: kod 0"
# oczekiwane: protanopia odpada
# oczekiwane: Okabe-Ito: kod 0
```

### Znak: sygnet i cienkie koła w 16 px

```bash przepis
python-ocena "$SKILL_DIR/scripts/test-znaku.py" "$SKILL_DIR/assets/znaki/znak-dobry.svg" "$SKILL_DIR/assets/znaki/znak-slaby.svg" | awk -F'\t' 'NR > 1 { print $1, $NF }' || true
# oczekiwane: znak-dobry.svg zalicza
# oczekiwane: znak-slaby.svg odpada
```

### Regresja wizualna i kolor marki

```bash przepis
# limit: 300
for s in petla-0-slaby petla-2-hierarchia; do
  node "$SKILL_DIR/scripts/zrzut-ramki.mjs" "file://$SKILL_DIR/assets/strony/$s.html" "$s.png" --szer 1280 --wys 800 > /dev/null
done
python-ocena "$SKILL_DIR/scripts/regresja-wizualna.py" petla-0-slaby.png petla-0-slaby.png | awk -F'\t' 'NR == 2 { print $NF }'
python-ocena "$SKILL_DIR/scripts/regresja-wizualna.py" petla-0-slaby.png petla-2-hierarchia.png | awk -F'\t' 'NR == 2 { print $NF }' || true
magick -size 200x100 xc:'#754df7' marka.png
python-ocena "$SKILL_DIR/scripts/kolor-marki.py" marka.png "#754DF7" | awk -F'\t' 'NR == 2 { print $4 }'
python-ocena "$SKILL_DIR/scripts/kolor-marki.py" marka.png "#06A869" | awk -F'\t' 'NR == 2 { print $4 }' || true
# oczekiwane: identyczne
# oczekiwane: układ
# oczekiwane: zgodny
# oczekiwane: inny kolor
```

### Kalibracja progu na własnych zbiorach

```bash przepis
grep -P 'plik\tniqe' "$SKILL_DIR/assets/kalibracja/foto-metryki.tsv" > dobre.tsv
grep -P 'plik\tniqe' "$SKILL_DIR/assets/kalibracja/foto-metryki.tsv" > slabe.tsv
grep '__ostre' "$SKILL_DIR/assets/kalibracja/foto-metryki.tsv" >> dobre.tsv
grep '__rozmycie5' "$SKILL_DIR/assets/kalibracja/foto-metryki.tsv" >> slabe.tsv
python-ocena "$SKILL_DIR/scripts/kalibruj-progi.py" dobre.tsv slabe.tsv --przepusc 0.95 | awk -F'\t' '$1 == "musiq" { print $1, $2 }'
# oczekiwane: musiq wyżej lepiej
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| błąd `cuda` albo cichy zły wynik | brak `device='cpu'` | skrypty paczki ustawiają procesor same; własny kod `pyiqa.create_metric(…, device='cpu')` |
| obraz z generatora „odpada” mimo dobrego wyglądu | progi zdjęć na populacji generatora | `references/ocena-obrazow.md`, ranking w serii zamiast progu |
| ten sam obraz ma inną notę po zmianie rozmiaru | miary zależą od rozmiaru (NIQE 8,6 w 256 px, 3,9 w 640 px) | porównuj w tym samym rozmiarze; `ocena-obrazu.py` zmniejsza do 640 px |
| wysokie `uwaga_cta` na pustej stronie | średnia mapy bliska zera | mapa uwagi tylko względnie, między wariantami |
| model estetyki nisko ocenia dobry znak albo stronę | model uczony na zdjęciach | dla znaków `test-znaku.py`, dla stron `ocena-ekranu.py` |
| CLIP, ImageReward, HPS mylą treść | opis po polsku albo za długi | krótki opis po angielsku; ImageReward czyta ok. 35 tokenów |
| ImageReward, HPS i LAION naraz kończą pamięć | ok. 12 GB razem | `zgodnosc.py` ładuje po kolei |
| `UNISAL:` błąd | brak katalogu `images` | skrypty paczki budują katalog tymczasowy |
| na początku TSV wiersze `Loading pretrained model` | pyiqa pisze na stdout | skrypty paczki kierują je na stderr |

## Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| `references/evaluation-workflow.md` | początek każdego zadania: kontrakt akceptacji, kroki, warunki stopu, wybór miar |
| `references/progi.md` | potrzebujesz liczby i jej źródła dla dowolnej miary |
| `references/ocena-obrazow.md` | zdjęcia i obrazy z generatora: miary, zgodność z opisem, ranking serii, estetyka |
| `references/ocena-ekranow.md` | zrzut strony lub ekranu aplikacji: reguły na wady, landing i aplikacja, pomiar kontrastu |
| `references/mapa-uwagi.md` | czy wzrok trafia w nagłówek i przycisk; gdzie położyć napis na obrazie |
| `references/kolor-i-daltonizm.md` | ΔE koloru marki, dryf po kompresji, paleta i daltonizm |
| `references/mark-and-icon.md` | znak i favicon w 16 i 32 px, minimalna kreska |
| `references/visual-regression.md` | porównanie zrzutów przed i po zmianie CSS |
| `references/integrations.md` | pętle z `comfyui`, `sd-cpp`, `tailwindcss`, `inkscape` |
| `references/example-page-iteration.md` | rozpracowana pętla na stronie w trzech iteracjach |
| `references/example-image-loop.md` | rozpracowana seria obrazów z generatora: pomiar, ranking, wybór |
| `references/common-agent-mistakes.md` | czego agent zwykle nie robi albo robi źle przy ocenie, z poprawkami |
| `references/kalibracja.md` | jak zmierzono progi, ograniczenia, powtórzenie na własnym materiale |
| `references/metrics-and-models.md` | własny kod w Pythonie, koszt i pamięć, co mierzy która miara |
| `references/diagnosis.md` | objaw, przyczyna, naprawa dla błędów skryptów |
| `scripts/ocena-obrazu.py` | techniczna ocena zdjęć i obrazów, werdykt i ranking |
| `scripts/rankinguj-warianty.py` | ranking serii obrazów z generatora względem siebie: miary techniczne i zgodność z opisem |
| `scripts/zgodnosc.py` | ImageReward, HPSv2.1 i CLIP: zgodność obrazu z opisem |
| `scripts/zrzut-ramki.mjs` | zrzut strony z ramkami elementów, pomiar przepełnienia |
| `scripts/ocena-ekranu.py` | miary i reguły dla zrzutów, mapa uwagi |
| `scripts/regresja-wizualna.py` | zmienione piksele, ramka zmiany, mapa różnic |
| `scripts/miejsce-na-tekst.py` | okna najspokojniejsze pod nagłówek w obrazie |
| `scripts/kontrast-napisu.py` | kontrast napisu z tłem w ramce obrazu |
| `scripts/kolor-marki.py` | ΔE2000 koloru w obrazie od koloru marki |
| `scripts/paleta-cvd.py` | odróżnialność kolorów palety po symulacji daltonizmu |
| `scripts/test-znaku.py` | znak w 16 i 32 px: IoU, zgubione elementy, kontrast |
| `scripts/kalibruj-progi.py` | próg miary z dwóch zbiorów: dobrego i słabego |
| `scripts/korpus-pogorszen.py` | z dobrych obrazów robi słabe do kalibracji |
| `scripts/metryki.py` | dowolne metryki pyiqa dla listy obrazów, TSV |
| `scripts/daltonizm.py` | PNG po symulacji protanopii, deuteranopii i tritanopii |
| `assets/strony/petla-0-slaby.html` | strona „z głowy” z przykładu pętli: kontrprzykład do pomiaru |
| `assets/strony/petla-1-kontrast.html` | ta sama strona po naprawie kontrastu i rozmiarów (przepełnienie na 390 px) |
| `assets/strony/petla-2-hierarchia.html` | strona z koncepcją (cyfra jako bohater): wzorzec bez uwag w 1280 i 390 px |
| `assets/strony/kontrprzyklad-szablon-ai.html` | gradient, emoji i trzy równe karty: wady `kontrast`, `kolory`, `przepelnienie` |
| `assets/strony/kontrprzyklad-szesc-przyciskow.html` | sześć przycisków o równej wadze: wady `przyciski`, `hierarchia`, `pustka` |
| `assets/znaki/znak-dobry.svg` | sygnet, który zalicza test znaku |
| `assets/znaki/znak-slaby.svg` | cienkie koła i promienie, które odpadają w 16 px |
| `assets/kalibracja/foto-metryki.tsv` | pomiar NIQE, BRISQUE, MUSIQ, CLIP-IQA, LAION i `v25` na 420 obrazach: dane progów zdjęć |
| `assets/kalibracja/zgodnosc.tsv` | ImageReward, HPS i CLIP dla 120 par obraz i opis: dane progów zgodności |
| `assets/kalibracja/ekrany-1280.tsv` | miary 11 stron w 1280 px z uwagami |
| `assets/kalibracja/ekrany-390.tsv` | miary 11 stron w 390 px z uwagami |
| `assets/kalibracja/petla-strona.tsv` | miary trzech wersji strony z przykładu pętli |
| `assets/kalibracja/regresja.tsv` | pomiar ośmiu zmian CSS: progi regresji wizualnej |
| `assets/kalibracja/szum-uwagi.tsv` | szum miar uwagi po JPEG 85 i przesunięciu |
| `assets/kalibracja/napis-na-zdjeciu.tsv` | kontrast napisu w oknie spokojnym i zajętym |
| `assets/kalibracja/generowane.tsv` | 12 obrazów z generatora: miary techniczne, estetyka, zgodność z opisem (dowód, że progi zdjęć mylą) |
| `assets/kalibracja/znaki.tsv` | test znaku na znakach Nexusa, e-kancelarii i kontrprzykładach |
| `assets/przyklady/ekrany-dobre-i-slabe.jpg` | plansza: 11 stron z uwagami skryptu, do oglądania |
| `assets/przyklady/seria-obrazow.jpg` | plansza: osiem obrazów z generatora z miarami, rankingiem i obrazem spoza zamówienia |
| `assets/przyklady/petla-strona.jpg` | plansza: trzy wersje strony w 1280 i 390 px |

## Powiązane programy

`ocena-estetyki` (ranking estetyki katalogu), `ssimulacra2`, `butteraugli` (jakość po kompresji), `comfyui`, `sd-cpp` (generowanie), `tailwindcss`, `shadcn` (strony i ekrany), `inkscape`, `resvg` (znaki), `magick`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-ocena` · danaco-id-0985 · plik `SKILL.md`
