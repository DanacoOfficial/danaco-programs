---
name: butteraugli
description: "Mierzy percepcyjną odległość obrazu od wzorca metodą Butteraugli z libjxl 0.12.0: maksimum lokalne (poniżej 1 różnica niewidoczna, powyżej 2 widoczna), p-normę całego obrazu i mapę różnic jako obraz. Używaj zawsze, gdy trzeba znaleźć najgorszy lokalny artefakt po kompresji, skalowaniu albo zmianie formatu — zwłaszcza na grafice z tekstem, logo i krawędziach — albo pokazać, gdzie dokładnie obraz się zepsuł, także gdy zlecenie mówi tylko „czy napisy są nadal ostre po kompresji” albo „gdzie widać artefakty”. Jedną liczbę do progu jakości całego zdjęcia daje ssimulacra2."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0949
  program: butteraugli
  dziedzina: obraz
  plik: SKILL.md
  wersja-programu: "libjxl 0.12.0"
---

# butteraugli

Metryka pełnego odniesienia z projektu JPEG XL, model ludzkiego widzenia w przestrzeni XYB. Zwraca
**maksimum** lokalnej różnicy w całym obrazie, więc jeden zepsuty fragment (rozmyty napis, pierścienie
przy krawędzi logo) podbija wynik, nawet gdy reszta jest idealna. To odwrotność `ssimulacra2`, która
uśrednia — dlatego oba programy się uzupełniają.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `butteraugli` → `/danaco-nexus/danaco-programs/grafika/libjxl/program/butteraugli` |
| wersja | libjxl 0.12.0 (brak `--version`; bez argumentów wypisuje składnię) |
| wejście | dwa obrazy tych samych wymiarów (PNG, JPEG, PPM, PFM, GIF, JPEG XL) |
| wyjście | wiersz 1: maksimum; wiersz 2: `3-norm: …` (albo `N-norm` przy `--pnorm N`); kod 1 przy błędzie |

Opcje: `--distmap PLIK.png` (mapa różnic do obejrzenia), `--rawdistmap PLIK.pfm` (mapa w liczbach
zmiennoprzecinkowych), `--pnorm N` (inna norma w drugim wierszu), `--intensity_target NITY`
(jasność ekranu, domyślnie 80 dla SDR), `--colorspace` (podpowiedź przestrzeni dla plików bez
profilu, np. `RGB_D65_SRG_Rel_Lin`). Obrazy są zamieniane na liniowe sRGB; PPM i PFM bez profilu
traktowane są jako nieliniowe sRGB.

## Skala

| Maksimum | Znaczenie |
|---|---|
| 0 | piksele identyczne |
| < 1,0 | różnica niewidoczna przy oglądaniu 1:1 |
| 1,0–2,0 | widoczna tylko przy uważnym porównaniu |
| > 2,0 | widoczna |
| > 4,0 | wyraźny artefakt (np. tekst po JPEG Q40) |

`3-norm` opisuje cały obraz; na zdjęciach wartości około 1 odpowiadają dobrej kompresji. Decyzję
o całym zdjęciu opieraj na 3-normie albo `ssimulacra2`, a maksimum traktuj jako alarm lokalny.

## Przepisy

### Kontrola zerowa i pomiar wariantu

```bash przepis
cp /danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/podglad/a-53lXH3huw.jpg z.jpg
magick z.jpg -resize 75% wzorzec.png
magick wzorzec.png -quality 60 q60.jpg
butteraugli wzorzec.png wzorzec.png
butteraugli wzorzec.png q60.jpg
# oczekiwane: 0.0000000000
# oczekiwane: 3-norm:
```

Wzorzec przeskalowany (nie zdekodowany JPEG tej samej siatki bloków), bo inaczej koder powtarza
artefakty wzorca i wynik wychodzi zaniżony. Kolejność: wzorzec, potem wariant — po zamianie wynik
jest inny (2,76 wobec 2,92).

### Tekst: dlaczego potrzebne jest maksimum

```bash przepis
magick -size 300x100 xc:white -font DejaVu-Sans -pointsize 40 -fill black -annotate +10+60 'Tekst' napis.png
magick napis.png -quality 40 napis.jpg
echo "butteraugli $(butteraugli napis.png napis.jpg | head -1)"
echo "ssimulacra2 $(ssimulacra2 napis.png napis.jpg)"
butteraugli napis.png napis.jpg | LC_ALL=C awk 'NR==1 && $1>2 {print "artefakt widoczny"}'
# oczekiwane: artefakt widoczny
```

Na tej parze `ssimulacra2` daje około 89 („wizualnie prawie bezstratnie”), a butteraugli 4,7 —
pierścienie wokół liter są wyraźne. Na grafice z tekstem i logo zawsze sprawdzaj maksimum.

### Mapa różnic: gdzie jest błąd

```bash przepis
cp /danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/podglad/a-53lXH3huw.jpg z.jpg
magick z.jpg -resize 75% wzorzec.png
magick wzorzec.png -quality 60 q60.jpg
butteraugli wzorzec.png q60.jpg --distmap mapa.png --rawdistmap mapa.pfm --pnorm 6
magick identify -format '%w %h\n' mapa.png
# oczekiwane: 6-norm:
# oczekiwane: 480 360
```

`mapa.png` ma wymiary wzorca: ciemne obszary są zgodne, jasne i kolorowe pokazują artefakty — obejrzyj
ją narzędziem Read. `mapa.pfm` zawiera wartości liczbowe do własnej analizy (np. odsetek pikseli
powyżej 2).

### Tabela kilku wariantów i błąd wymiarów

```bash przepis
magick -size 200x200 gradient:navy-orange wzorzec.png
magick wzorzec.png -quality 90 w90.jpg
magick wzorzec.png -quality 30 w30.jpg
magick -size 300x200 xc:gray inny.png
bash "$SKILL_DIR/scripts/porownaj.sh" wzorzec.png w90.jpg w30.jpg inny.png
# oczekiwane: w90.jpg
# oczekiwane: blad: Image size mismatch.
```

Porównanie różnych wymiarów kończy się błędem i kodem 1 (`Width mismatch: 200 300` w samym
butteraugli). Wariant przeskalowany porównuj z wzorcem zmniejszonym tym samym filtrem.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Width mismatch` / `Height mismatch`, kod 1 | różne wymiary | dopasuj wzorzec (`magick -resize`) |
| wynik zaskakująco niski przy słabym JPEG | wzorzec to zdekodowany JPEG tej samej siatki | wzorzec bezstratny albo przeskalowany |
| jedno zdjęcie odrzucone mimo dobrego wyglądu | maksimum z pojedynczego piksela szumu | decyduj 3-normą albo `ssimulacra2`, maksimum traktuj jako alarm |
| `awk` porównuje źle | polski separator dziesiętny w powłoce | `LC_ALL=C awk …` |
| długi czas na dużych obrazach | około 3 s na 5 Mpx | mierz na zmniejszonej kopii albo wybranym fragmencie |

## Pliki paczki

- `scripts/porownaj.sh` — uruchom, gdy porównujesz kilka wariantów jednego wzorca: tabela rozmiaru,
  `ssimulacra2`, maksimum butteraugli i 3-normy; wariant z błędem dostaje wiersz z opisem.

## Powiązane programy

`ssimulacra2` (jedna liczba do progu), `cjxl`, `cjpegli`, `mozjpeg-cjpeg`, `avifenc`, `cwebp` (kodery,
których wynik się mierzy), `magick` (przygotowanie wzorca), `benchmark_xl` (masowe porównania koderów
libjxl z tymi samymi metrykami).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `butteraugli` · danaco-id-0949 · plik `SKILL.md`
