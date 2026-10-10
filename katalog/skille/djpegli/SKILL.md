---
name: djpegli
description: "Dekoduje JPEG dekoderem jpegli z libjxl do PNG, APNG, PPM, PFM, PAM albo JPEG z dokładnością do 16 bitów na kanał (--bitdepth=16) albo w liczbach zmiennoprzecinkowych (PFM), dzięki czemu gradienty po kompresji mają więcej poziomów niż po zwykłym 8-bitowym dekoderze; mierzy też szybkość dekodowania (--num_reps, --disable_output). Używaj zawsze, gdy JPEG ma trafić do retuszu, korekty tonalnej, gradacji koloru albo powiększania i liczy się płynność przejść tonalnych, także gdy zlecenie mówi tylko „wyciągnij jak najwięcej z tego JPEG-a” albo „bez pasm na niebie”. Zwykłą konwersję 8-bitową i skalowanie robią magick i vips, kodowanie JPEG cjpegli."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0959
  program: djpegli
  dziedzina: obraz
  plik: SKILL.md
  wersja-programu: "libjxl 0.12.0"
---

# djpegli

Dekoder JPEG z projektu JPEG XL. JPEG przechowuje współczynniki DCT z większą precyzją niż 8 bitów
wyniku; zwykłe dekodery zaokrąglają je do 8 bitów, a `djpegli --bitdepth=16` zachowuje pośrednie
poziomy. Na ciemnym, łagodnym gradiencie po kompresji dało to 25 różnych kolorów zamiast 16
(`magick` i `djpegli` w 8 bitach) — mniej widocznych pasm po podbiciu kontrastu.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `djpegli` → `/danaco-nexus/danaco-programs/grafika/libjxl/program/djpegli` |
| wersja | kompilacja libjxl 0.12.0 z 28.09.2026 (jak `cjxl`); brak `--version` (`Unknown argument`) |
| wyjście | PPM, PNM, PFM, PAM, PGX, PNG, APNG, JPEG — po rozszerzeniu |
| opcje | `--bitdepth=8\|16` (domyślnie 8), `--num_reps=N`, `--disable_output`, `--quiet` — to wszystkie |

Kiedy co innego: zwykła konwersja 8-bitowa, skalowanie, kadrowanie — `vips`, `magick`; kodowanie
JPEG — `cjpegli`; dekodowanie JPEG XL — `djxl`; pliki RAW z aparatu (prawdziwe 12–14 bitów) —
`rawtherapee-cli`, `darktable-cli`.

## Przepisy

### JPEG do 16-bitowego PNG przed korektą

```bash przepis
magick -size 600x200 gradient:'#202830'-'#303840' -depth 16 gradient.png
cjpegli gradient.png gradient.jpg -q 80 --quiet
djpegli gradient.jpg g16.png --bitdepth=16 --quiet
djpegli gradient.jpg g8.png --quiet
magick gradient.jpg gm.png
for f in g16.png g8.png gm.png; do echo "$f $(magick identify -format '%z bit, %k kolorow' $f)"; done
# oczekiwane: g16.png 16 bit, 25 kolorow
# oczekiwane: g8.png 8 bit, 16 kolorow
```

Korektę (krzywe, rozjaśnienie cieni) wykonuj na pliku 16-bitowym i dopiero na końcu zapisz wynik
w 8 bitach — wtedy zaokrąglenie następuje raz, a nie po każdej operacji.

### Wyjście zmiennoprzecinkowe PFM i PPM

```bash przepis
cp /danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/podglad/a-53lXH3huw.jpg z.jpg
djpegli z.jpg z.pfm --quiet
djpegli z.jpg z.ppm --quiet
magick identify -format '%m %wx%h %z\n' z.pfm
head -c 2 z.ppm; echo
# oczekiwane: PFM 640x480 32
# oczekiwane: P6
```

PFM (32 bity zmiennoprzecinkowe na kanał) przyjmują programy HDR i `oiiotool`; jest około
dziesięciokrotnie większy od JPEG-a.

### Pomiar szybkości dekodowania

```bash przepis
cp /danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/podglad/a-53lXH3huw.jpg z.jpg
djpegli z.jpg --disable_output --num_reps=5 2>&1 | tail -1
# oczekiwane: 5 reps, 1 threads
```

Wynik podaje średnią geometryczną Mpx/s; na wolnym serwerze około 60 Mpx/s dla zdjęcia 640×480.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| brak zysku nad zwykłym dekoderem | domyślne `--bitdepth=8` | `--bitdepth=16` przy PNG, PPM, PAM |
| `Unknown argument: --version` | opcja nie istnieje | `djpegli -h` pokazuje całą pomoc |
| PNG 16-bitowy kilkanaście razy większy od JPEG | 6 bajtów na piksel bez strat | plik roboczy; wynik końcowy zakoduj ponownie |
| pasma nadal widoczne | zbyt mocna kompresja źródła | 16 bit łagodzi, ale nie odtworzy utraconych danych; zastosuj delikatny szum przy zapisie |

## Powiązane programy

`cjpegli`, `magick`, `vips`, `oiiotool`, `djxl`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `djpegli` · danaco-id-0959 · plik `SKILL.md`
