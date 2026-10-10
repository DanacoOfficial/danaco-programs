---
name: lutgen
description: "Buduje tablicę Hald CLUT z palety kolorów albo z obrazu wzorcowego i nakłada ją na zdjęcia (lutgen 1.1.1): przemapowanie każdego koloru na paletę marki z interpolacją (rozmycie gaussowskie, Gaussian RBF, metoda Sheparda, najbliższy sąsiad), zachowanie jasności oryginału (-P), wbudowane palety motywów i łatki kolorów w plikach tekstowych; ten sam plik LUT działa w ffmpeg haldclut i magick -hald-clut. Używaj zawsze, gdy sesję zdjęć, tapetę, ilustrację albo film promo trzeba ujednolicić pod paletę marki, zrobić duoton, odtworzyć wygląd zdjęcia wzorcowego albo przygotować LUT do wideo, także gdy użytkownik nie wymienia programu. Subtelną korektę zdjęcia robi darktable lub magick, paletę ze zdjęcia okolors, kolory pastel."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie, bez sieci; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0581
  program: lutgen
  dziedzina: grafika
  plik: SKILL.md
  wersja-programu: "1.1.1"
---

# lutgen — gradacja zdjęć paletą marki

`lutgen generate` liczy, na jaki kolor palety ma przejść każdy kolor sRGB, i zapisuje wynik jako
obraz Hald CLUT (poziom 10 = PNG 1000×1000). To motyw, a nie subtelna korekta: niebo na zdjęciu
z paletą fioletów staje się fioletowe. Subtelny efekt daje dopiero zmieszanie wyniku z oryginałem.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `lutgen` → `/danaco-nexus/danaco-programs/bin/lutgen` |
| wersja | 1.1.1 (`lutgen --version` wypisuje `Version: 1.1.1`) |
| czas | LUT z palety 0,2–0,6 s, nałożenie na zdjęcie kilkanaście ms |
| formaty | avif, bmp, exr, gif, hdr, jpg, png, qoi, tiff, webp i inne |

Kiedy co innego: subtelna korekta pojedynczego zdjęcia — `darktable`, `magick -modulate -level`;
paleta wyciągnięta ze zdjęcia — `okolors`; odcienie palety — `pastel`; LUT `.cube` dla wideo
i kolorymetrii — `ociocheck` i `oiiotool`.

## Polecenia

| Polecenie | Działanie |
|---|---|
| `generate -o lut.png [algorytm] -- KOLORY` | LUT z palety (kolory HEX po `--`); bez `-o` plik `custom.png` |
| `generate -p nord` | LUT z wbudowanej palety (`lutgen palette` wypisuje nazwy) |
| `apply --hald-clut=lut.png -o wy.png we.png` | nałożenie gotowego LUT; bez `-o` plik `we_hald-clut.png` |
| `apply [algorytm] -o wy.png we.png -- KOLORY` | LUT liczony w locie i nałożony |
| `extract --color-count=N -o lut.png wzor.jpg` | LUT z kolorów obrazu wzorcowego |
| `patch -p paleta plik.css` | łatka zamieniająca kolory w plikach tekstowych |

Algorytmy: domyślne rozmycie gaussowskie, `-R` Gaussian RBF (`-s` kształt, `-n` liczba sąsiadów),
`-S` Shepard (`-p` potęga), `-G` próbkowanie gaussowskie (wolne), `-N` bez interpolacji (posteryzacja).
Wspólne: `-P` zachowanie jasności, `-L` mnożnik jasności (mniej niż 1 = mniej nasycony wynik),
`-l 2–16` poziom LUT.

## Przepisy

### 1. LUT marki i nałożenie na obraz

```bash przepis
lutgen generate -P -o marka.png -- 0B0D14 2E2A5A 7C5CFF B9A8FF E8E6F0 > log.txt 2>&1
magick identify -format '%wx%h\n' marka.png
magick -size 200x100 gradient:'#2399C6'-'#F0E0C0' zdjecie.png
lutgen apply --hald-clut=marka.png -o wynik.png zdjecie.png > log.txt 2>&1
lutgen apply --hald-clut=marka.png zdjecie.png > log.txt 2>&1
ls wynik.png zdjecie_hald-clut.png
# oczekiwane: 1000x1000
# oczekiwane: wynik.png
# oczekiwane: zdjecie_hald-clut.png
```

### 2. Zachowanie jasności (-P)

Bez `-P` jasność obrazu wędruje do jasności kolorów palety, więc cienie i światła „pływają”.
Na gradiencie testowym (L* średnio 73,6) wynik z `-P` ma 71,8, bez `-P` — 79,9.

```bash przepis
magick -size 200x100 gradient:'#2399C6'-'#F0E0C0' zdjecie.png
lutgen generate -o bez.png -- 0B0D14 7C5CFF E8E6F0 > /dev/null 2>&1
lutgen generate -P -o z-p.png -- 0B0D14 7C5CFF E8E6F0 > /dev/null 2>&1
for lut in bez z-p; do lutgen apply --hald-clut=$lut.png -o w-$lut.png zdjecie.png > /dev/null 2>&1; done
python3 - <<'KONIEC'
import subprocess
def jasnosc(plik):
    return float(subprocess.check_output(["magick", plik, "-colorspace", "Lab", "-format", "%[fx:mean.r*100]", "info:"]))
z = jasnosc("zdjecie.png")
print("bliżej oryginału z -P:", abs(jasnosc("w-z-p.png") - z) < abs(jasnosc("w-bez.png") - z))
KONIEC
# oczekiwane: bliżej oryginału z -P: True
```

### 3. Delikatny odcień marki: wynik zmieszany z oryginałem

Pełne przemapowanie zostaw dla tapet i ilustracji. Do zdjęć, zwłaszcza z ludźmi (skóra zmienia
barwę), mieszaj wynik z oryginałem w 15–30%.

```bash przepis
magick -size 200x100 gradient:'#2399C6'-'#F0E0C0' zdjecie.png
lutgen apply -P -o motyw.png zdjecie.png -- 0B0D14 2E2A5A 7C5CFF B9A8FF E8E6F0 > /dev/null 2>&1
magick zdjecie.png motyw.png -compose blend -define compose:args=25 -composite delikatny.png
magick compare -metric MAE zdjecie.png motyw.png null: 2> pelny.txt || true
magick compare -metric MAE zdjecie.png delikatny.png null: 2> delikatny.txt || true
python3 -c "p=float(open('pelny.txt').read().split('(')[1].rstrip(')')); d=float(open('delikatny.txt').read().split('(')[1].rstrip(')')); print('mieszanie zmniejsza zmianę:', d < p / 2)"
# oczekiwane: mieszanie zmniejsza zmianę: True
```

### 4. Ten sam LUT w ImageMagick i wideo

Plik Hald CLUT z `lutgen` daje w `magick -hald-clut` praktycznie ten sam obraz (średnia różnica
około 0,3%), więc LUT przygotowany na zdjęciach nałożysz identycznie na film.

```bash przepis
magick -size 200x100 gradient:'#2399C6'-'#F0E0C0' zdjecie.png
lutgen generate -P -o marka.png -- 0B0D14 7C5CFF E8E6F0 > /dev/null 2>&1
lutgen apply --hald-clut=marka.png -o a.png zdjecie.png > /dev/null 2>&1
magick zdjecie.png marka.png -hald-clut b.png
magick compare -metric MAE a.png b.png null: 2> roznica.txt || true
python3 -c "print('różnica poniżej 1%:', float(open('roznica.txt').read().split('(')[1].rstrip(')')) < 0.01)"
# oczekiwane: różnica poniżej 1%: True
```

Wideo: `ffmpeg -i film.mp4 -i marka.png -filter_complex "[0][1]haldclut" -c:a copy film-marka.mp4`.

## Dobór palety

- 2–3 kolory dają duoton albo posteryzację; 5–10 kolorów z jasnymi i ciemnymi wariantami marki daje
  miękkie przejścia.
- `-L 0.5` z `-P` obniża nasycenie wyniku (pastelowy charakter).
- `extract` z obrazu wzorcowego („zrób jak na tym zdjęciu”) też przemapowuje kolory na paletę wzorca,
  nie kopiuje krzywych tonalnych.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| ``expected `COLORS` to be on the right side of `--` `` | brak `--` przed paletą | `-- 0B0D14 7C5CFF` (z `#` albo bez) |
| posteryzacja, plamy | 2–3 kolory, `-N` | więcej kolorów, interpolacja domyślna lub `-R` |
| skóra w kolorze marki | pełne przemapowanie zdjęcia ludzi | mieszanie 15–30% z oryginałem |
| plik `custom.png` albo `*_hald-clut.png` w katalogu | brak `-o` | zawsze `-o` |
| komunikaty z symbolem na stderr w logu | dziennik postępu | `> /dev/null 2>&1` w skryptach |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `lutgen` · danaco-id-0581 · plik `SKILL.md`
