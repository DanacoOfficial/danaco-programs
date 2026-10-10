---
name: oiiotool
description: "Przetwarza obrazy HDR i zwykłe z wiersza poleceń narzędziem oiiotool z OpenImageIO 2.5.19 i OpenColorIO 2.5.1: informacje i statystyki pikseli (NaN, Inf, zakres), konwersje formatów i głębi (EXR, HDR, DPX, TIFF float, PNG), przestrzenie barw i widoki wyświetlania ACES 2.0 z mapowaniem tonów, skalowanie z filtrami, kanały i warstwy EXR, kompozycja, napisy, arkusze podglądów, sekwencje klatek, porównanie obrazów z progami. Używaj zawsze, gdy pada „przekonwertuj render EXR do PNG”, „HDR do sRGB bez przepaleń”, „ACES”, „NaN w renderze”, „porównaj dwa rendery”, „zmiana przestrzeni barw tekstury”, także gdy użytkownik nie wymienia OpenImageIO. Tekstury .tx z mipmapami robi maketx, zdjęcia na stronę vips, pliki RAW darktable-cli."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0981
  program: oiiotool
  dziedzina: obraz
  plik: SKILL.md
  wersja-programu: "2.5.19.1"
---

# oiiotool

Narzędzie branży VFX do obrazów wysokiej rozpiętości tonalnej. Najważniejsza zasada: dane liniowe
(EXR) są „negatywem”, a widok wyświetlania — „odbitką”. Korekty, skalowanie i kompozycję wykonuj na
danych liniowych; obraz dla człowieka twórz na końcu przez `--ociodisplay`, bo prosta konwersja
`--colorconvert` obcina światła powyżej 1,0.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `oiiotool` → `/usr/bin/oiiotool` (pakiet Ubuntu), obok `iinfo`, `maketx`, `ociocheck` |
| wersja | `oiiotool --version` → `2.5.19.1`; OpenColorIO 2.5.1 |
| konfiguracja kolorów | wbudowana `ocio://default` (ACES 2.0); studyjna w `/danaco-nexus/danaco-programs/zasoby/grafika/ocio/` |
| kroje do `--text` | `/usr/share/fonts/truetype/dejavu/DejaVuSans*.ttf` (ścieżka do pliku) |

Kiedy co innego: tekstury kafelkowe z mipmapami — `maketx`; zdjęcia na stronę, WebP, AVIF — `vips`;
pliki RAW — `darktable-cli`, `rawtherapee-cli`; profile ICC do druku — `transicc`; kompozycje
graficzne z ramkami i cieniami — `magick`.

## Stos i składnia

Argumenty czytane są od lewej: plik kładzie obraz na stos, operacja działa na szczycie, `-o` zapisuje
szczyt. `-d uint8` stoi przed `-o`, inaczej zapisze się typ wejścia. Opcje progów (`--fail`, `--warn`)
stoją **przed** `--diff`, bo działają tylko na następne porównanie.

## Przepisy

### Statystyki i kontrola renderu

```bash przepis
oiiotool --pattern fill:topleft=0,0,0:topright=8,8,8:bottomleft=0,0,0:bottomright=8,8,8 640x360 3 -d half -o render.exr
oiiotool -info render.exr
oiiotool render.exr --printstats | grep -E 'Max|NanCount|InfCount'
# oczekiwane: 640 x  360, 3 channel, half openexr
# oczekiwane: Stats Max: 8.000000 8.000000 8.000000
# oczekiwane: Stats NanCount: 0 0 0
```

NaN i Inf w renderze to błąd shadera albo sceny — po kompozycji dają czarne lub kolorowe piksele.
Max wyraźnie powyżej 1 oznacza światła HDR, które wymagają mapowania tonów.

### Render HDR do PNG: konwersja kontra widok ACES 2.0

```bash przepis
oiiotool --pattern fill:topleft=0,0,0:topright=8,8,8:bottomleft=0,0,0:bottomright=8,8,8 640x360 3 -d half -o render.exr
oiiotool render.exr --colorconvert lin_rec709 srgb_rec709_scene -d uint8 -o prosto.png
oiiotool render.exr --iscolorspace lin_rec709 --ociodisplay "sRGB - Display" "ACES 2.0 - SDR 100 nits (Rec.709)" -d uint8 -o podglad.png
echo "prosto: $(oiiotool prosto.png --colorcount 1,1,1 2>&1 | tail -1)"
echo "widok: $(oiiotool podglad.png --colorcount 1,1,1 2>&1 | tail -1)"
# oczekiwane: prosto:   201600  1,1,1
# oczekiwane: widok:        0  1,1,1
```

Prosta konwersja zrobiła 201 600 z 230 400 pikseli całkowicie białych, widok ACES 2.0 — żadnego.
`--iscolorspace` musi odpowiadać rendererowi: EXR z Blendera to zwykle `lin_rec709`, potok ACES —
`ACEScg`. Dobór wyświetlacza i widoku (P3, HDR PQ): `references/przestrzenie-i-widoki.md`.

### Skalowanie, kanały i napis na planszy

```bash przepis
oiiotool --pattern checker:width=40:height=40 1280x720 3 -d half -o wzor.exr
oiiotool wzor.exr --resize:filter=lanczos3 640x360 --clamp:min=0 -o maly.exr
oiiotool wzor.exr --ch R,G,B,A=1.0 -o rgba.exr
oiiotool -info maly.exr rgba.exr
oiiotool maly.exr -d uint8 --text:x=20:y=60:size=32:color=1,0,0:font=/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf "Wersja 2 — zażółć" -o plansza.png && echo napis-ok
# oczekiwane: 640 x  360, 3 channel
# oczekiwane: 1280 x  720, 4 channel
# oczekiwane: napis-ok
```

`--clamp:min=0` usuwa ujemne „dzwonienie” lanczos3 przy jasnych krawędziach HDR.

### Porównanie dwóch obrazów z progiem

```bash przepis
oiiotool --pattern fill:topleft=0,0,0:topright=8,8,8:bottomleft=0,0,0:bottomright=8,8,8 320x180 3 -d half -o r.exr
oiiotool r.exr --colorconvert lin_rec709 srgb_rec709_scene -d uint8 -o a.png
oiiotool r.exr --iscolorspace lin_rec709 --ociodisplay "sRGB - Display" "ACES 2.0 - SDR 100 nits (Rec.709)" -d uint8 -o b.png
oiiotool a.png a.png --diff | tail -1; echo "kod=$?"
oiiotool a.png b.png --fail 0.1 --diff | tail -1 || true
oiiotool a.png b.png --warn 0.5 --fail 0.5 --diff | tail -1; echo "kod=$?"
# oczekiwane: PASS
# oczekiwane: FAILURE
# oczekiwane: kod=0
```

Kod 0 przy PASS i WARNING, 1 przy FAILURE. Render z szumem Monte Carlo nigdy nie jest identyczny —
porównuj przy stałym ziarnie renderera albo z luźnymi progami (`--failpercent`).

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| białe plamy w światłach podglądu | `--colorconvert` bez mapowania tonów | `--ociodisplay … "ACES 2.0 - SDR 100 nits (Rec.709)"` |
| kolory wyprane albo przesycone | zła przestrzeń wejścia | `--iscolorspace` zgodne z rendererem |
| `--fail` nie działa | opcja po `--diff` | `--fail 0.5 --diff` |
| `-over : images must have alpha channels` | tło bez alfy | `--ch R,G,B,A=1.0` przed `--over` |
| napis się nie pojawia | nazwa rodziny kroju | `font=/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf` |
| `produced no output` przy sekwencji | nazwy klatek bez dopełnienia | `#` = 0001; `@` bez dopełnienia |
| mapy normalnych „przekolorowane” | konwersja kolorów na danych | mapy niekolorowe bez `--colorconvert` |
| opcja z dokumentacji 3.x nie istnieje | na serwerze wersja 2.5 | sprawdź `oiiotool --help` |

## Pliki paczki

- `references/przestrzenie-i-widoki.md` — czytaj przy wyborze przestrzeni wejścia, widoku dla ekranu
  sRGB, P3 lub HDR, pracy z konfiguracją studyjną ACES i konwersji tekstur do ACEScg.
- `references/operacje-i-formaty.md` — czytaj przy kanałach i warstwach EXR, kompozycji, arkuszu
  podglądów, sekwencjach klatek, klatkach z wideo, kompresji EXR i mapach HDRI.

## Powiązane programy

`maketx`, `vips`, `magick`, `blender`, `python-mitsuba`, `ffmpeg`, `f3d`, `transicc`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `oiiotool` · danaco-id-0981 · plik `SKILL.md`
