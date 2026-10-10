---
name: ocena-estetyki
description: "Ocenia estetykę obrazów w skali ok. 1–10 bez wzorca: Aesthetic Predictor V2.5 na SigLIP (domyślny, do zdjęć i grafiki) albo predyktor LAION na CLIP ViT-L/14, oba naraz do porównania; wagi z dysku, CPU, pliki i całe katalogi jednym wywołaniem, wynik jako tabela albo JSON. Używaj zawsze, gdy pada „wybierz najlepszy z wariantów”, „odsiej słabe generacje z AI”, „ranking zdjęć albo miniatur”, „która wersja grafiki ładniejsza”, także gdy użytkownik nie wymienia modeli estetyki. Ocena jest względna i nie mówi o poprawności technicznej ani zgodności z briefem. Różnicę względem wzorca po kompresji mierzą ssimulacra2 i butteraugli, zgodność obrazu z opisem (ImageReward, HPS) i metryki pyiqa liczy python-ocena."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0980
  program: ocena-estetyki
  dziedzina: obraz
  plik: SKILL.md
  wersja-programu: "Aesthetic Predictor v2.5 2024.12.18.1"
---

# ocena-estetyki — ranking obrazów według estetyki

Model przewiduje, jak atrakcyjny wizualnie jest obraz, na podstawie fotografii i sztuki cyfrowej,
na których go uczono. Liczba służy do porównania wariantów tego samego materiału i odsiewu słabych,
nie do bezwzględnej decyzji o publikacji.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `ocena-estetyki` → `/danaco-nexus/danaco-programs/obraz/estetyka/program/ocena_estetyki.py` (własne środowisko Pythona) |
| modele | `v25` — Aesthetic Predictor V2.5 na SigLIP so400m; `laion` — LAION aesthetic na CLIP ViT-L/14; wagi w `/danaco-nexus/danaco-programs/modele/ocena/`, praca bez sieci |
| opcje | `--model v25\|laion\|oba`, `--json`, `--paczka N`, `--watki N`, pliki i katalogi |
| czas | 2 obrazy: `v25` ok. 12 s, `oba` ok. 48 s — głównie ładowanie sieci |

| Zadanie | Program |
|---|---|
| ranking wariantów, odsiew słabych generacji | `ocena-estetyki` |
| różnica względem wzorca po kompresji | `ssimulacra2`, `butteraugli` |
| zgodność obrazu z opisem, metryki pyiqa, mapa uwagi | `python-ocena` |
| generowanie wariantów | `sd-cpp`, `comfyui` |

## Przepisy

### Przepis 1. Zdjęcie kontra jego zepsuta wersja

```bash przepis
# limit: 600
mkdir kat
magick /danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/podglad/-3qSsolbivo.jpg -resize 384x kat/zdjecie.jpg
magick -seed 1 kat/zdjecie.jpg -blur 0x6 -attenuate 0.6 +noise Gaussian kat/zepsute.jpg
OMP_NUM_THREADS=4 nice -n 10 ocena-estetyki --model v25 --watki 4 kat/zdjecie.jpg kat/zepsute.jpg 2> log.txt | tee oceny.txt
awk -F'[=\t]' '{v[NR]=$2} END {print (v[1] > v[2] + 1) ? "zdjęcie wyżej o ponad 1 punkt" : "bez wyraźnej różnicy"}' oceny.txt
# oczekiwane: v25=5.82	kat/zdjecie.jpg
# oczekiwane: zdjęcie wyżej o ponad 1 punkt
```

Rozmycie i szum obniżyły notę z 5,8 do ok. 3 — model wyraźnie karze techniczną degradację zdjęcia.

### Przepis 2. Najlepszy wariant z katalogu (JSON)

```bash przepis
# limit: 600
mkdir warianty
magick /danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/podglad/-3qSsolbivo.jpg -resize 384x warianty/a.jpg
magick -seed 1 warianty/a.jpg -blur 0x6 -attenuate 0.6 +noise Gaussian warianty/b.jpg
OMP_NUM_THREADS=4 nice -n 10 ocena-estetyki --model v25 --json --watki 4 warianty/ > oceny.json 2> log.txt
jq -r 'max_by(.v25) | "najlepszy: \(.plik)"' oceny.json
jq length oceny.json
# oczekiwane: najlepszy: warianty/a.jpg
# oczekiwane: 2
```

Katalog przekazuj w całości — model ładuje się raz na wywołanie, a każdy kolejny obraz to ułamek sekundy.

### Przepis 3. Brakujący plik

```bash przepis
kod=0; ocena-estetyki --json brak.png > wynik.txt 2>&1 || kod=$?
echo "kod=$kod"; grep -o 'brak pliku: brak.png' wynik.txt
# oczekiwane: kod=1
# oczekiwane: brak pliku: brak.png
```

Brak pliku przerywa wywołanie przed ładowaniem modeli — sprawdzaj kod wyjścia w skryptach.

### Przepis 4. Pliki inne niż obrazy w katalogu są pomijane

```bash przepis
# limit: 600
mkdir kat
magick /danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/podglad/-3qSsolbivo.jpg -resize 256x kat/a.jpg
cp kat/a.jpg kat/b.jpg
echo notatka > kat/opis.txt
OMP_NUM_THREADS=4 nice -n 10 ocena-estetyki --json --watki 4 kat/ 2> log.txt | jq length
# oczekiwane: 2
```

## Dobre praktyki

- Najpierw odsiej wady techniczne (`ssimulacra2` względem wzorca), potem oceniaj estetykę.
- Przy ważnej decyzji `--model oba`: zgodny kierunek obu modeli wzmacnia ranking, rozbieżność oznacza
  decyzję człowieka.
- Próg odrzucenia kalibruj na grafikach zaakceptowanych wcześniej przez klienta — szczegóły i pomiary
  w `references/interpretacja-i-progi.md`.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| logo i płaskie grafiki z niską notą | model uczony na fotografii i sztuce | porównuj tylko warianty tej samej klasy |
| v25 i laion wskazują różne zwycięzców | materiał spoza rozkładu uczenia | decyzja człowieka |
| wysoka nota, a grafika niezgodna z briefem | model nie zna briefu | przegląd zgodności z marką |
| bardzo długi czas | osobne wywołanie na plik, `--model oba` | jeden katalog, `v25` do odsiewu |
| brak pamięci przy dużych obrazach | za duża paczka | `--paczka` mniejsze |

## Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| `references/interpretacja-i-progi.md` | interpretacja ocen i rozbieżności modeli, kalibracja progu, kolejność z metrykami technicznymi, czasy |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ocena-estetyki` · danaco-id-0980 · plik `SKILL.md`
