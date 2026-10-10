---
name: tificc
description: "Przelicza obraz TIFF między profilami ICC (tificc z LittleCMS 2.17), także 16-bitowy i zmiennoprzecinkowy: separacja RGB do CMYK drukarni z osadzonym profilem, ograniczenie sumy farb (-k), zachowanie 16 bitów (-w16), profil device link, tablica CUBE, miękka próba z zaznaczeniem kolorów poza gamutem. Używaj zawsze, gdy pada: TIFF do druku w CMYK, plik dla drukarni z limitem farby 260 albo 300 procent, konwersja TIFF między profilami, zdjęcie 16-bitowe do CMYK, separacja do gazety — także gdy użytkownik nie wymienia tificc. JPEG: jpgicc; pojedynczy kolor marki: transicc; PDF: gs."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0616
  program: tificc
  dziedzina: grafika
  plik: SKILL.md
  wersja-programu: "LittleCMS 2.17"
---

# tificc — TIFF do druku przez profile ICC

TIFF to format, którego drukarnie i studia DTP oczekują dla zdjęć w CMYK: bez strat, z profilem,
w 8 albo 16 bitach. `tificc` wykonuje separację według profilu drukarni, pilnuje limitu sumy farb
i zachowuje głębię, czego `jpgicc` nie potrafi.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `tificc` (pakiet systemowy, LittleCMS 2.17) |
| profile | `/usr/share/color/icc` (tabela profili i podłoży w skillu `transicc`), wbudowane `*sRGB`, `*Lab` |
| wejście | TIFF RGB, CMYK, Lab, szarość, 8, 16 i 32 bity; inne formaty najpierw `magick plik -alpha off plik.tif` |

## Opcje

Opcje sklejone z wartością, bez spacji (`-w16`, `-k260`, `-i/usr/…/sRGB.icc`).

| Opcja | Działanie |
|---|---|
| `-i<profil>`, `-o<profil>` | profil wejściowy (domyślnie osadzony albo sRGB) i wyjściowy |
| `-t<n>`, `-b` | intencja (0–3, 10–15 z zachowaniem czerni dla wejścia CMYK) i kompensacja czarnego punktu |
| `-e` | osadza profil docelowy — wymagane dla drukarni |
| `-w8\|-w16\|-w32` | głębia wyniku; **domyślnie 8 bitów, nawet z wejścia 16-bitowego** |
| `-k<0..400>` | limit sumy farb w procentach (tylko CMYK) |
| `-l<link.icc>`, `-u<plik.cube>` | transformacja profilem device link (`collink`) albo tablicą CUBE |
| `-p<profil> -m<n> -g` | miękka próba i zaznaczenie kolorów poza gamutem |
| `-n`, `-a` | pomiń profil osadzony; kanały powyżej czterech traktuj jako alfę |

## Przepisy

### 1. Zdjęcie 16-bitowe do CMYK kredy, głębia zachowana

```bash przepis
cp /danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/podglad/00lywQVV1S8.jpg foto.jpg
magick foto.jpg -depth 16 foto16.tif
I=/usr/share/color/icc
tificc -e -b -t1 -i$I/sRGB.icc -o$I/ISOcoated_v2_bas.ICC foto16.tif cmyk8.tif 2>/dev/null
tificc -w16 -e -b -t1 -i$I/sRGB.icc -o$I/ISOcoated_v2_bas.ICC foto16.tif cmyk16.tif 2>/dev/null
magick identify -format '%f %[colorspace] %z bit %[icc:description]\n' cmyk8.tif cmyk16.tif
# oczekiwane: cmyk8.tif CMYK 8 bit ISO Coated v2 (basICColor)
# oczekiwane: cmyk16.tif CMYK 16 bit ISO Coated v2 (basICColor)
```

Bez `-w16` 16-bitowe zdjęcie po cichu traci głębię — gradienty nieba i skóry pasują się po retuszu.

### 2. Limit sumy farb dla drukarni

```bash przepis
cp /danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/podglad/00lywQVV1S8.jpg foto.jpg
magick foto.jpg foto.tif
I=/usr/share/color/icc
tificc -e -b -t1 -i$I/sRGB.icc -o$I/ISOcoated_v2_bas.ICC foto.tif pelny.tif 2>/dev/null
tificc -k260 -e -b -t1 -i$I/sRGB.icc -o$I/ISOcoated_v2_bas.ICC foto.tif limit.tif 2>/dev/null
for f in pelny.tif limit.tif; do
  magick "$f" -separate -evaluate-sequence mean -format "$f TAC %[fx:round(maxima*400)]%%\n" info:
done
# oczekiwane: pelny.tif TAC 323%
# oczekiwane: limit.tif TAC 260%
```

Profil ISO Coated v2 pozwala na 330%; drukarnia rotacyjna albo papier niepowlekany często wymaga 260–300%.
Lepiej wybrać profil właściwy dla podłoża (`PSO_Uncoated_ISO12647_bas.ICC`, 300%) niż ciąć farbę `-k`
na złym profilu — `-k` to poprawka, gdy drukarnia podaje limit niższy niż w jej profilu.

### 3. Obraz z przezroczystością

```bash przepis
magick -size 64x64 xc:'rgba(255,0,0,0.5)' alfa.tif
I=/usr/share/color/icc
tificc -i$I/sRGB.icc -o$I/ISOcoated_v2_bas.ICC alfa.tif alfa-cmyk.tif 2>/dev/null
magick identify -format 'z alfą: %[channels]\n' alfa-cmyk.tif
magick alfa.tif -background white -alpha remove -alpha off plaski.tif
tificc -i$I/sRGB.icc -o$I/ISOcoated_v2_bas.ICC plaski.tif plaski-cmyk.tif 2>/dev/null
magick identify -format 'spłaszczony: %[channels]\n' plaski-cmyk.tif
# oczekiwane: z alfą: cmyka
# oczekiwane: spłaszczony: cmyk
```

Piąty kanał (alfa) w CMYK odrzuca część RIP-ów i programów DTP. Spłaszcz obraz na tle, na którym
będzie drukowany, przed separacją.

## Pułapki

- Domyślna głębia to 8 bitów — przy materiale 16-bitowym zawsze `-w16`.
- Brak `-e` daje CMYK bez profilu; drukarnia zgaduje przestrzeń.
- Profil osadzony we wejściu ma pierwszeństwo przed `-i` — przy błędnym oznaczeniu `-n`.
- Kompresja wyniku: `tificc` zapisuje bez kompresji albo z kompresją wejścia; duży plik zmniejszysz
  `magick wynik.tif -compress lzw wynik-lzw.tif` (bezstratnie, profil zostaje).
- PDF ze zdjęciami i wektorami konwertuje się w całości `gs`, nie obraz po obrazie.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `tificc` · danaco-id-0616 · plik `SKILL.md`
