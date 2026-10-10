---
name: krita
description: "Krita 6.0.4 (AppImage) do eksportu i konwersji plików bez okna: natywny warstwowy .kra (ilustracje i concept art od grafika) do PNG, JPEG, TIFF, WebP, PSD i OpenRaster, zawsze przez xvfb-run -a (brak wtyczki Qt offscreen). Paczka daje eksport z kontrolą pliku i ponowieniem, odczyt drzewa warstw .kra bez uruchamiania Krity, podgląd z archiwum, naprawę plików .kra po PSD z ImageMagick i przetwarzanie serii. Używaj przy wyeksportuj plik .kra do PNG, przekonwertuj ilustrację z Krity, sprawdź, czy plik od grafika się otwiera, PSD na .kra dla ilustratora, spłaszcz warstwy. Nie maluje: malowanie przez agenta to krita-mcp, zwykłe konwersje robią magick i vips."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0575
  program: krita
  dziedzina: grafika
  plik: SKILL.md
  wersja-programu: "6.0.4"
---

# krita

Krita to okienkowy program do malarstwa cyfrowego. Na serwerze służy wyłącznie jako silnik wiersza poleceń: otwórz plik, wyeksportuj
do wskazanego formatu, zakończ. Każde wywołanie uruchamia cały program (około 1,3 s) w wirtualnym serwerze X. Tylko Krita renderuje `.kra`
z pełnym zestawem warstw, masek i trybów mieszania.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `krita` → `/danaco-nexus/danaco-programs/bin/krita` → AppImage w `…/grafika/krita/program/app/AppRun` (plik binarny, nie wypisuj go) |
| wersja | `xvfb-run -a krita --version` → `krita 6.0.4` |
| wywołanie | zawsze `xvfb-run -a -s "-noreset -screen 0 1920x1080x24" krita WE --export --export-filename WY`; bez `-noreset` pada (xcb) |
| zasoby | `$XDG_DATA_HOME/krita` (145 MB, poza `~`), ustawienia `~/.config/kritarc` |
| szablony `.kra` | `…/program/app/usr/share/krita/templates/` (np. `dslr/.source/Canon_5Dmk3_5760x3840.kra`) |

Kiedy co innego: malowanie i edycja treści przez agenta — `krita-mcp` z `krita-mcp-krita`; konwersje PNG, JPEG, TIFF, WebP bez `.kra` — `magick`, `vips`
(milisekundy zamiast 1,3 s); warstwy PSD programowo — `python-druk`; kompozycje i filtry skryptem — `gimp`; RAW — `darktable-cli`; nowy obraz — `magick`
(`--new-image` w Kricie kończy się segfaultem).

## Zasady

1. Kod wyjścia Krity nie jest wiarygodny (0 bez pliku, 134 sporadycznie przy obciążeniu). Po każdym eksporcie sprawdź istnienie i rozmiar pliku;
   `scripts/eksport-krita.sh` robi to i ponawia z rosnącą przerwą.
2. Pliki przetwarzaj po kolei, nie równolegle: kilka instancji Krity zakłóca się (`scripts/partia-krita.sh`).
3. Oryginałów `.kra` od grafika nie nadpisuj; wyniki do osobnego katalogu.
4. Gdy potrzebny jest tylko spłaszczony obraz zapisany przez grafika, wystarczy `unzip -p plik.kra mergedimage.png`, bez Xvfb.
5. Głębia wyniku równa się głębi dokumentu: z PSD z `magick` powstaje 16 bitów, na stronę zmniejsz `magick … -depth 8`.

## Przepisy

### Eksport do formatów dostawy

```bash przepis
magick -size 400x300 gradient:'#1e3a8a-#f59e0b' we.png
for o in wynik.jpg wynik.tiff wynik.webp wynik.psd wynik.ora projekt.kra; do $SKILL_DIR/scripts/eksport-krita.sh we.png $o; done
magick identify -format '%wx%h %m\n' wynik.jpg wynik.tiff
# oczekiwane: OK wynik.webp
# oczekiwane: OK projekt.kra
# oczekiwane: 400x300 JPEG
```

Format wynika z rozszerzenia. Czasy i rozmiary po formatach oraz opcje wiersza poleceń: `references/formaty-i-eksport.md`.

### Podgląd i drzewo warstw pliku .kra bez uruchamiania Krity

```bash przepis
magick -size 400x300 gradient:'#0f766e-#fde68a' we.png
$SKILL_DIR/scripts/eksport-krita.sh we.png projekt.kra
unzip -p projekt.kra mergedimage.png > podglad.png
magick identify -format '%wx%h\n' podglad.png
python3 $SKILL_DIR/scripts/warstwy-kra.py projekt.kra
# oczekiwane: 400x300
# oczekiwane: obraz: 400x300
# oczekiwane: typ=paintlayer widoczna=1
```

`.kra` to ZIP z `maindoc.xml`, `documentinfo.xml`, `preview.png` i `mergedimage.png`. Szczegóły: `references/plik-kra.md`.

### PSD z warstwami do .kra i naprawa nazw warstw

```bash przepis
magick -size 400x300 xc:'#2e7d32' \( -size 400x300 xc:none -fill 'rgba(255,255,255,0.8)' -draw 'circle 200,150 200,60' \) \( -size 400x300 xc:none -fill '#c62828' -draw 'rectangle 20,20 120,80' \) warstwy.psd
$SKILL_DIR/scripts/eksport-krita.sh warstwy.psd warstwy.kra
python3 $SKILL_DIR/scripts/warstwy-kra.py warstwy.kra
$SKILL_DIR/scripts/eksport-krita.sh warstwy.kra x.png 1 || true
python3 $SKILL_DIR/scripts/napraw-kra.py warstwy.kra naprawiony.kra
$SKILL_DIR/scripts/eksport-krita.sh naprawiony.kra x.png
# oczekiwane: RGBA16
# oczekiwane: BŁĄD: Krita nie zapisała x.png po 1 próbach
# oczekiwane: OK x.png
```

Krita zachowuje warstwy PSD i głębię 16 bitów, ale `magick` zapisuje w PSD nazwy warstw z bajtami NUL, po których Krita nie otwiera własnego pliku
(`Błąd analizy składni w root`, kod 1). `napraw-kra.py` usuwa znaki sterujące z `maindoc.xml`.

### Seria plików

```bash przepis
mkdir wejscia
for n in 1 2; do magick -size 300x200 plasma:fractal wejscia/p$n.png; $SKILL_DIR/scripts/eksport-krita.sh wejscia/p$n.png wejscia/p$n.kra > /dev/null; rm wejscia/p$n.png; done
$SKILL_DIR/scripts/partia-krita.sh wejscia wyniki png
ls wyniki
# oczekiwane: p1.png
# oczekiwane: p2.png
```

Około 1,4 s na plik. Wynik kończy się kodem 1 i listą `NIEUDANY: …`, gdy choć jeden eksport zawiódł.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Available platform plugins are: wayland, xcb.` | brak serwera X | `xvfb-run -a krita …` |
| kod 134, brak pliku | wtyczka xcb nie połączyła się z Xvfb przy obciążeniu serwera | ponowienie z przerwą (`eksport-krita.sh`), praca seryjna |
| kod 0, pliku brak | kod nie jest wiarygodny | `[ -s plik ]` po każdym eksporcie |
| kod 139 przy `--new-image` | błąd tej wersji | nowy obraz z `magick`, potem eksport |
| `--file-layer` bez efektu, `--export-sequence` kończy się kodem 1 | ograniczenia trybu wsadowego | złóż warstwy w `magick` lub `gimp`; sekwencje tylko z animowanego `.kra` |

Pełna tabela objawów, zapisy z prób przy obciążeniu i szum diagnostyczny do pominięcia: `references/niezawodnosc-i-ograniczenia.md`.

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/eksport-krita.sh` | każdy eksport: kontrola pliku, ponowienie, `nice`, `timeout` |
| `scripts/partia-krita.sh` | seria `.kra` i `.psd` z katalogu, po kolei |
| `scripts/warstwy-kra.py` | drzewo warstw, tryby mieszania, profil barw `.kra` bez uruchamiania Krity |
| `scripts/napraw-kra.py` | plik `.kra` po PSD z `magick`, którego Krita nie otwiera |
| `references/formaty-i-eksport.md` | opcje, formaty dostawy z czasami, PSD i PNG do `.kra`, OpenRaster, duże pliki |
| `references/plik-kra.md` | budowa archiwum, podgląd z `mergedimage.png`, kontrola integralności, naprawa nazw warstw |
| `references/niezawodnosc-i-ograniczenia.md` | obciążony serwer, praca seryjna, `--new-image`, `--file-layer`, `--export-sequence`, tabela błędów |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `krita` · danaco-id-0575 · plik `SKILL.md`
