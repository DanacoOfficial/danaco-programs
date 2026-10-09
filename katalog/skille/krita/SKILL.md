---
name: krita
description: "Krita 6.0.4 (AppImage) na serwerze Danaco — tylko eksport i konwersja plików bez okna: natywny warstwowy .kra (ilustracje, concept art od grafika) oraz PNG, JPEG, TIFF, WebP, PSD i OpenRaster (.ora) do formatów dostawy, zawsze przez `xvfb-run -a` (brak wtyczki Qt offscreen); PSD z warstwami → .kra z zachowaniem warstw; kontrola integralności pliku .kra od grafika. Nie maluje i nie generuje treści (do malowania przez agenta — krita-mcp), a zwykłe konwersje formatów szybciej robią magick i vips. Sięgaj po ten skill przy „wyeksportuj plik .kra do PNG”, „przekonwertuj ilustrację z Krity”, „sprawdź, czy plik od grafika się otwiera”, „PSD na .kra dla ilustratora”, „spłaszcz warstwy .kra”."
---

# Krita 6.0.4 — eksport i konwersja plików bez okna

Krita to okienkowy program do malarstwa cyfrowego. Na serwerze Danaco korzystamy wyłącznie z jego trybu
wiersza poleceń: otwórz plik, wyeksportuj do wskazanego formatu, zakończ. Każde wywołanie uruchamia
cały program (ok. 1,3 s) w wirtualnym serwerze X.

## 1. Do czego służy i kiedy go używać

- **Pliki `.kra` od grafika** → PNG/JPEG/TIFF/WebP do dostawy; tylko Krita renderuje `.kra` z pełnym
  zestawem warstw, masek i trybów mieszania (w archiwum jest też gotowy `mergedimage.png` — sekcja 6).
- **Kontrola integralności** `.kra` przed dalszą pracą (otwiera się i eksportuje — przepis 3).
- **Przygotowanie pliku dla ilustratora**: PSD z warstwami albo PNG → `.kra` (przepisy 4–5).
- **OpenRaster (`.ora`)** — wymiana warstw z innymi programami malarskimi.

### Kiedy NIE używać — alternatywy na tym serwerze

| Zadanie | Lepsze narzędzie |
|---|---|
| Malowanie, rysowanie, edycja treści przez agenta | `krita-mcp` z `krita-mcp-krita` (osobny skill/program) |
| Konwersja PNG/JPEG/TIFF/WebP bez `.kra` | `magick`, `vips` — milisekundy zamiast 1,3 s |
| Warstwy PSD programowo | `python-druk` (psd-tools 1.19.0) |
| Kompozycje i filtry skryptem | `gimp` (Script-Fu, XCF) |
| RAW i retusz zdjęć | `darktable-cli`, `rawtherapee-cli` |
| Nowy obraz z treścią | `magick`, `python-obrazy` — `--new-image` w Kricie kończy się naruszeniem ochrony pamięci (przepis 8) |

## 2. Ścieżki na serwerze

| Element | Wartość |
|---|---|
| Polecenie | `krita` → `/danaco-nexus/danaco-programs/bin/krita` → `/danaco-nexus/danaco-programs/grafika/krita/program/app/AppRun` (binarny uruchamiacz AppImage — nie wypisuj go `cat`) |
| Wersja | `xvfb-run -a krita --version` → `krita 6.0.4 (git 57db7cd)` |
| Rejestr | `/danaco-nexus/danaco-programs/katalog/rejestr/grafika.json`, wpis `krita`; wywołanie: `xvfb-run -a krita ilustracja.kra --export --export-filename ilustracja.png`; `kiedy_NIE_uzywac`: malowanie — krita-mcp, konwersje — magick/vips |
| Szablony `.kra` w paczce | `…/program/app/usr/share/krita/templates/` (np. `dslr/.source/Canon_5Dmk3_5760x3840.kra`) — przydatne do prób |
| Platformy Qt | tylko `wayland`, `xcb` — brak `offscreen`, dlatego `xvfb-run -a` |
| Ekran `:99` | wymaga odczytu `/etc/danaco/ekran/ekran.xauth` (sesje agentów bez grupy `ekran`) — do eksportu niepotrzebny |
| Pokrewne | `krita-mcp`, `krita-mcp-krita` (`/danaco-nexus/danaco-programs/grafika/krita-mcp`) |

## 3. Pliki tymczasowe i pamięć podręczna

- Pierwsze uruchomienie kopiuje zasoby (pędzle, pakiety `.bundle`, palety) do `$XDG_DATA_HOME/krita` —
  na serwerze `/danaco-nexus/danaco-cache/konta/$USER/local/share/krita`, **145 MB**. Katalog konta, poza `~`; nie usuwaj
  go przy każdym przebiegu (kolejne starty go używają).
- Ustawienia: `~/.config/kritarc` i `~/.config/kritadisplayrc` (kilkaset bajtów, nadpisywane przy każdym
  starcie; `~/.config` pozostaje zapisywalny). Katalog `krita` powstaje też w `$XDG_CACHE_HOME`.
- Pliki wynikowe zapisuj w `$TMPDIR` (`/danaco-nexus/danaco-cache/konta/$USER/tmp`) przy próbach albo w katalogu
  projektu; pliki `.kra` od grafika traktuj jako oryginały — nie eksportuj „w miejscu” do tej samej nazwy.

## 4. Przegląd opcji i podkomend

| Opcja | Działanie (sprawdzone na 6.0.4) |
|---|---|
| `PLIK` | plik wejściowy: `.kra`, PNG, JPEG, TIFF, PSD, ORA, WebP i inne formaty importu |
| `--export` | wyeksportuj otwarty plik i zakończ (bez okna) |
| `--export-filename PLIK` | cel; format wynika z rozszerzenia (`.png`, `.jpg`, `.tiff`, `.webp`, `.psd`, `.kra`, `.ora`) |
| `--export-sequence` | eksport animacji do sekwencji plików — tylko z animowanego `.kra` (GIF: `This file has no animation.`, kod 1) |
| `--new-image PRZESTRZEŃ,GŁĘBIA,SZER,WYS` | nowy obraz — z `--export` kończy się kodem 139 (segfault) |
| `--file-layer PLIK` | warstwa z pliku — w trybie `--export` nie dodała warstwy (przepis 9) |
| `--resource-location KATALOG` | inny katalog zasobów |
| `--nosplash`, `--canvasonly`, `--fullscreen`, `--workspace`, `--windowlayout` | opcje okna — bez znaczenia przy eksporcie |
| `-v`, `--version`, `-h`, `--help` | wersja, pomoc (też wymagają `xvfb-run`) |

Kody wyjścia: `0` — zwykle sukces, ale **zawsze sprawdzaj, czy plik powstał**; `134` — przerwanie
(abort) przy starcie, zaobserwowane sporadycznie (sekcja 8); `139` — `--new-image` z `--export`;
`1` — np. brak animacji przy `--export-sequence`.

## 5. Przepisy krok po kroku

Sprawdzone 29.09.2026 w `$TMPDIR/krita` na PNG 800×600 (gradient z napisem, 8 bit), PSD z trzema warstwami
(z `magick`) i szablonie `.kra` 5760×3840 z paczki Krity.

### Przepis 1. Uruchomienie bez ekranu

```bash
krita --version                                   # Available platform plugins are: wayland, xcb.
QT_QPA_PLATFORM=offscreen krita --version         # to samo — brak wtyczki offscreen
xvfb-run -a krita --version                       # krita 6.0.4 (git 57db7cd), 0,23 s
```

Bez serwera X Krita nie startuje nawet po wersję. `xvfb-run -a` uruchamia tymczasowy Xvfb na wolnym numerze
ekranu i zamyka go po zakończeniu programu.

### Przepis 2. Eksport do formatów dostawy

```bash
for o in wynik.jpg wynik.tiff wynik.webp projekt.kra wynik.psd wynik.ora; do
  timeout 90 xvfb-run -a krita we.png --export --export-filename $o >/dev/null 2>&1
  echo "$o kod=$? $( [ -s $o ] && echo zapisany || echo BRAK )"
done
```

| Cel | Czas | Wynik |
|---|---|---|
| JPEG | 1,37 s | 800×600, 8 bit, 21 872 B |
| TIFF | 1,26 s | 800×600, 8 bit, 1 449 290 B |
| WebP | 1,40 s | 800×600, 13 630 B |
| KRA | 1,36 s | ZIP `application/x-krita` |
| PSD | 1,29 s | 800×600, 8 bit, 49 056 B |
| ORA | 1,38 s | ZIP z `stack.xml`, `data/layer0.png` |

Głębia bitowa wyniku odpowiada źródłu: z 8-bitowego PNG powstał 8-bitowy TIFF (poprzednia wersja skilla
podawała 16 bit — dotyczyło to 16-bitowego źródła). Szczegóły kompresji JPEG/WebP ustawia Krita domyślnie;
precyzyjną jakość ustawisz później `cwebp`/`jpegoptim` na PNG z Krity.

### Przepis 3. Kontrola pliku `.kra` od grafika

```bash
xvfb-run -a krita projekt.kra --export --export-filename kontrola.png >/dev/null 2>&1
[ -s kontrola.png ] && magick identify kontrola.png && magick compare -metric AE we.png kontrola.png null:
unzip -l projekt.kra | awk '{print $4}'
```

Wynik: PNG 800×600, 0 pikseli różnicy względem obrazu, z którego powstał `.kra`. Archiwum `.kra` zawiera
`mimetype`, `maindoc.xml` (drzewo warstw), `documentinfo.xml`, `preview.png`, `mergedimage.png` (spłaszczony
obraz), katalog warstw (`Nienazwany/layers/layer2`, `.icc`). Uszkodzony plik zdradza brak wyniku albo błąd
otwarcia w dzienniku.

### Przepis 4. PSD z warstwami → `.kra` z warstwami

```bash
magick -size 400x300 xc:'#2e7d32' \( -size 400x300 xc:none -fill 'rgba(255,255,255,0.8)' -draw 'circle 200,150 200,60' \) \
  \( -size 400x300 xc:none -fill '#c62828' -draw 'rectangle 20,20 120,80' \) warstwy.psd
xvfb-run -a krita warstwy.psd --export --export-filename warstwy.kra >/dev/null 2>&1
unzip -p warstwy.kra maindoc.xml | tr '<' '\n' | grep -a '^layer ' | grep -ao 'name="[^"]*"'
```

Wynik: w `maindoc.xml` dwie warstwy (`layer2`, `layer3`) w przestrzeni `RGBA16` — Krita zachowała warstwy PSD
i 16-bitową głębię (magick zapisał PSD w 16 bitach). 13 plików w archiwum, 2,0 s. Tak przygotujesz plik do
dalszej pracy ilustratora w Kricie.

### Przepis 5. PNG → `.kra` jako punkt startowy

```bash
xvfb-run -a krita szkic.png --export --export-filename szkic.kra >/dev/null 2>&1
```

Powstaje dokument z jedną warstwą malarską (nazwa `Tło` przy polskich ustawieniach, typ `paintlayer`),
gotowy do otwarcia w Kricie na komputerze grafika.

### Przepis 6. Duży plik `.kra`

```bash
/usr/bin/time -f '%e s %M KB' xvfb-run -a krita \
  /danaco-nexus/danaco-programs/grafika/krita/program/app/usr/share/krita/templates/dslr/.source/Canon_5Dmk3_5760x3840.kra \
  --export --export-filename szablon.jpg
```

Wynik: 2,05 s, ok. 400 MB pamięci, JPEG 5760×3840 sRGB. Czas eksportu rośnie wolno z rozmiarem — dominuje
start programu.

### Przepis 7. Odporny eksport w skrypcie (sprawdzenie pliku i ponowienie)

```bash
eksport_krita() {   # eksport_krita WEJŚCIE WYJŚCIE
  for proba in 1 2 3; do
    rm -f "$2"
    timeout 120 xvfb-run -a krita "$1" --export --export-filename "$2" >/dev/null 2>&1
    k=$?
    [ -s "$2" ] && return 0
    echo "proba $proba: kod $k, brak pliku $2" >&2; sleep 2
  done
  return 1
}
eksport_krita projekt.kra projekt.png
```

W próbach część uruchomień kończyła się kodem 134 bez pliku (w jednej serii 5 z 6, w innej 1 z 6), a kolejne
serie po 10 wywołań przechodziły bez błędu — zależnie od tego, co jeszcze działało na serwerze. Sam kod wyjścia
nie wystarcza: sprawdzaj istnienie i niezerowy rozmiar pliku, ponawiaj.

### Przepis 8. Czego nie robić: `--new-image` z eksportem

```bash
timeout 50 xvfb-run -a krita --new-image RGBA,U8,400,300 --export --export-filename nowy.png; echo $?   # 139
```

Naruszenie ochrony pamięci (kod 139) i brak pliku — tak samo jak w poprzedniej wersji skilla. Nowy obraz
twórz w `magick` (`magick -size 400x300 xc:none nowy.png`) i dopiero go eksportuj Kritą, jeśli potrzebny jest
`.kra`.

### Przepis 9. `--file-layer` i `--export-sequence` — ograniczenia trybu wsadowego

```bash
xvfb-run -a krita we.png --file-layer tlo.png --export --export-filename z-warstwa.kra     # kod 0, ale 1 warstwa
xvfb-run -a krita anim.gif --export-sequence --export-filename sek/k.png                  # This file has no animation., kod 1
```

`--file-layer` w trybie eksportu nie dodał warstwy (w `maindoc.xml` tylko `Tło`, `paintlayer`). Import GIF nie
tworzy animacji, więc `--export-sequence` działa wyłącznie na animowanych plikach `.kra` przygotowanych w oknie
Krity (na serwerze takiego pliku nie było — niesprawdzone). Klatki GIF rozbijesz `magick 'anim.gif' -coalesce k-%03d.png`.

### Przepis 10. Wiele plików — po kolei, nie równolegle

```bash
for f in projekty/*.kra; do
  eksport_krita "$f" "eksport/$(basename "${f%.kra}").png" || echo "NIEUDANY: $f"
done
```

Równoległe uruchamianie zawodzi: `xargs -P 2` z `xvfb-run -a` dał 5 z 6 plików, a z osobnymi numerami ekranów
(`xvfb-run -n 301…306`) jedno wywołanie zawisło do `timeout` (60 s) — kilka instancji Krity jednocześnie się
zakłóca. Seryjnie: ok. 1,4 s na plik.

### Przepis 11. OpenRaster do wymiany z innymi programami

```bash
xvfb-run -a krita warstwy.kra --export --export-filename warstwy.ora >/dev/null 2>&1
unzip -l warstwy.ora | awk '{print $4}'        # mimetype, stack.xml, data/*.png
```

ORA to otwarty format warstw (ZIP ze `stack.xml` i PNG na warstwę) — przydatny, gdy grafik pracuje w innym
programie malarskim, a warstwy mają przetrwać wymianę.

### Przepis 12. Szybki podgląd bez uruchamiania Krity

```bash
unzip -p projekt.kra mergedimage.png > podglad.png     # spłaszczony obraz zapisany przez Kritę
unzip -p projekt.kra preview.png > miniatura.png       # mała miniatura
```

`.kra` to ZIP — gdy potrzebny jest tylko podgląd albo spłaszczony obraz zapisany przy ostatnim zapisie pliku,
wystarczy `unzip` (ułamek sekundy, bez Xvfb). Pełny render przez Kritę rób, gdy liczy się zgodność
z aktualnym stanem warstw i efektów.

### Przepis 13. Drzewo warstw i metadane bez uruchamiania Krity

```python
#!/usr/bin/env python3
"""warstwy_kra.py PLIK.kra - drzewo warstw pliku Krity bez uruchamiania Krity (maindoc.xml w archiwum ZIP)."""
import re, sys, zipfile, xml.etree.ElementTree as ET
with zipfile.ZipFile(sys.argv[1]) as z:
    tekst = z.read("maindoc.xml").decode("utf-8", "replace")
# nazwy warstw z PSD potrafią zawierać bajty NUL - usuń znaki sterujące niedozwolone w XML
root = ET.fromstring(re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", "", tekst))
ns = {"k": root.tag.split("}")[0].strip("{")} if root.tag.startswith("{") else {}
obraz = root.find("k:IMAGE", ns) if ns else root.find("IMAGE")
print(f"obraz: {obraz.get('width')}x{obraz.get('height')} {obraz.get('colorspacename')} profil={obraz.get('profile')}")
for l in obraz.iter():
    if l.tag.endswith("layer"):
        print(f"- {l.get('name')!r} typ={l.get('nodetype')} widoczna={l.get('visible')} "
              f"krycie={l.get('opacity')} tryb={l.get('compositeop')}")
```

```bash
python3 warstwy_kra.py warstwy2.kra
unzip -p projekt.kra documentinfo.xml | tr '>' '>\n' | grep -o '<[a-z-]*>[^<]\+'
```

Wynik: `obraz: 400x300 RGBA16 profil=sRGB-elle-V2-g10.icc` i trzy warstwy (`'Tlo'`, `'Kolo'`, `'Prostokat'`,
`typ=paintlayer widoczna=1 krycie=255 tryb=normal`); z `documentinfo.xml` m.in. `initial-creator`, `editing-cycles`,
`date`, `creation-date`. Tak sprawdzisz plik od grafika (ukryte warstwy, tryby mieszania, profil barw) w ułamku sekundy.

### Przepis 14. PSD z ImageMagick → `.kra`, którego Krita nie otworzy — i naprawa

```bash
xvfb-run -a krita warstwy2.psd --export --export-filename warstwy2.kra      # zapis się udaje
xvfb-run -a krita warstwy2.kra --export --export-filename x.png             # kod 1:
#   krita.general: Could not load ".../warstwy2.kra" : "Błąd analizy składni w root w wierszu 6, kolumna 172 …"
unzip -p warstwy2.kra maindoc.xml | sed -n 6p | cat -v | grep -o 'name="[^"]*"'   # name="Kolo^@^@^@"
python3 napraw_kra.py warstwy2.kra naprawiony.kra
xvfb-run -a krita naprawiony.kra --export --export-filename x.png          # plik powstał
```

`magick` zapisuje w PSD nazwy warstw dopełnione bajtami NUL; Krita przenosi je do `maindoc.xml`, a potem sama nie
umie przeczytać takiego XML. `napraw_kra.py` przepisuje archiwum, usuwając znaki sterujące z `maindoc.xml`
(plik `mimetype` zostaje pierwszy i nieskompresowany, jak wymaga format):

```python
#!/usr/bin/env python3
"""napraw_kra.py WE.kra WY.kra - usuwa znaki sterujące z maindoc.xml (np. NUL z nazw warstw PSD)."""
import re, sys, zipfile
with zipfile.ZipFile(sys.argv[1]) as zi, zipfile.ZipFile(sys.argv[2], "w") as zo:
    for info in zi.infolist():
        dane = zi.read(info.filename)
        if info.filename == "maindoc.xml":
            dane = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", "", dane.decode("utf-8", "replace")).encode("utf-8")
        zo.writestr(info.filename, dane,
                    compress_type=zipfile.ZIP_STORED if info.filename == "mimetype" else zipfile.ZIP_DEFLATED)
```

Pliki PSD z Photoshopa tego problemu w próbach nie miały (nie było ich na serwerze — niesprawdzone); przy PSD
z generatorów sprawdzaj powrót `.kra` → PNG, zanim oddasz plik grafikowi.

### Przepis 15. Eksport przy mocno obciążonym serwerze

```bash
for i in 1 2 3 4 5; do
  rm -f t.png
  timeout 60 xvfb-run -a krita we.png --export --export-filename t.png >/dev/null 2>&1; k=$?
  echo "$(date +%T) load=$(cut -d' ' -f1 /proc/loadavg) kod=$k"
  [ $k = 0 ] && [ -s t.png ] && break
  sleep 20
done
```

Zapis z próby: `12:35:02 load=98.72 kod=134`, `12:35:23 load=99.50 kod=134`, `12:35:45 load=96.28 kod=134`,
`12:36:06 load=94.54 kod=134`, `12:36:29 load=89.72 kod=0`. Kiedy inne zadania dławią serwer, Krita nie zdąży
nawiązać połączenia z Xvfb — pętla z przerwami i odczytem `/proc/loadavg` pozwala przeczekać szczyt zamiast
zgłaszać fałszywą awarię pliku.

## 6. Integracja z innymi programami serwera

- **`magick`/`vips`**: przygotowanie wejścia (`-depth 8`, nowe obrazy), kontrola wyniku (`identify`, `compare`),
  dalsza obróbka PNG z Krity (skalowanie, kadrowanie).
- **`cwebp`, `avifenc`, `jpegoptim`, `oxipng`**: kompresja wyników eksportu do sieci z kontrolą jakości.
- **`python-druk`** (psd-tools): odczyt warstw PSD w Pythonie; Krita — gdy wynikiem ma być `.kra` lub render.
- **`gimp`**: skryptowe kompozycje i filtry (XCF); Krita — pliki malarskie `.kra`.
- **`krita-mcp`/`krita-mcp-krita`**: malowanie i edycja przez agenta (osobny skill).
- **`unzip`**: podgląd zawartości `.kra`/`.ora` bez uruchamiania Krity (przepis 12).
- `bramka` nie dotyczy (to nie narzędzie do kodu).

## 7. Wydajność

| Pomiar (29.09.2026) | Wynik |
|---|---|
| `xvfb-run -a krita --version` | 0,23 s |
| eksport PNG 800×600 do JPEG/TIFF/WebP/KRA/PSD/ORA | 1,26–1,40 s |
| PSD 400×300 z warstwami → KRA | 2,0 s |
| KRA 5760×3840 → JPEG | 2,05 s, ok. 400 MB RAM |
| pierwszy start (kopiowanie zasobów) | +145 MB w `$XDG_DATA_HOME/krita` |

- Start programu dominuje — setki plików to minuty; jeśli potrzebny jest tylko spłaszczony obraz, użyj
  `mergedimage.png` z archiwum (przepis 12).
- Nie uruchamiaj kilku Krit naraz (przepis 10).

## 8. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Available platform plugins are: wayland, xcb.`, program się nie uruchamia | brak serwera X, brak wtyczki offscreen | `xvfb-run -a krita …` |
| Kod 134, brak pliku; w dzienniku `From 6.5.0, xcb-cursor0 … is needed`, `Could not load the Qt platform plugin "xcb" … even though it was found`, `Aborted (core dumped)` | wtyczka xcb nie połączyła się z Xvfb — w próbach przy obciążeniu serwera (load average 90–99) zawodziło prawie każde wywołanie, przy niższym obciążeniu 10 z 10 przeszło | ponawiaj z przerwą (przepis 7), pracuj seryjnie, przy dużym obciążeniu odczekaj; dla samego podglądu `mergedimage.png` (przepis 12) |
| Kod 1: `Could not load … Błąd analizy składni w root w wierszu N` | znaki NUL w nazwach warstw (PSD z `magick`) | `napraw_kra.py` (przepis 14) |
| Kod 0, a pliku brak | jak wyżej — kod nie jest wiarygodny | `[ -s plik ]` po każdym eksporcie |
| Kod 139 przy `--new-image` | błąd tej wersji | nowy obraz z `magick`, potem eksport |
| `This file has no animation.`, kod 1 | `--export-sequence` na pliku bez animacji (np. GIF) | animowany `.kra` z okna Krity; klatki GIF — `magick -coalesce` |
| `--file-layer` bez efektu | ograniczenie trybu `--export` | złóż warstwy w `magick`/`gimp` albo w oknie Krity |
| W dzienniku `QDomDocument called with unopened QIODevice`, `some tiles have leaked`, `Fontconfig error: Cannot load default config file` | szum diagnostyczny tej wersji | pomiń — wynik był poprawny |
| TIFF „tylko” 8-bitowy | źródło było 8-bitowe | głębia wyniku = głębia dokumentu |
| Jedno z równoległych wywołań wisi | kilka instancji Krity naraz | przetwarzaj seryjnie, z `timeout` |

## 9. Checklista

- [ ] Zadanie to eksport/konwersja (malowanie — `krita-mcp`; zwykła konwersja — `magick`/`vips`).
- [ ] Każde wywołanie przez `xvfb-run -a` i z `timeout`.
- [ ] Po eksporcie sprawdzony plik (`[ -s ]`, `magick identify`), przy błędzie ponowienie.
- [ ] Pliki przetwarzane po kolei, nie równolegle.
- [ ] Oryginały `.kra` nietknięte; wyniki w `$TMPDIR` albo projekcie.
- [ ] Głębia bitowa i przestrzeń barw sprawdzone w wyniku (`identify`, `maindoc.xml`).
- [ ] Kompresja dostawy (`cwebp`, `jpegoptim`, `oxipng`) jako osobny krok.

## 10. Ścieżka nauki

1. **Start.** Przepis 1: błąd bez ekranu, `xvfb-run -a`, wersja.
2. **Formaty.** Przepis 2: jeden obraz do sześciu formatów, porównanie rozmiarów i głębi.
3. **Plik `.kra`.** Przepisy 3 i 12: budowa archiwum, render kontra `mergedimage.png`, porównanie `compare`.
4. **Warstwy.** Przepisy 4, 5 i 11: PSD → KRA z warstwami, PNG → KRA, KRA → ORA; odczyt `maindoc.xml`.
5. **Niezawodność.** Przepisy 7 i 10: funkcja z ponowieniem, przetwarzanie seryjne katalogu, dziennik nieudanych.
6. **Granice.** Przepisy 8–9: `--new-image`, `--file-layer`, `--export-sequence` — co zrobić innymi narzędziami.

## 11. Licencja

Krita — GNU GPL w wersji 3 (lub późniejszej), paczka AppImage z wydania Krity (informacja z projektu, plik licencji
w AppImage niesprawdzany w tej sesji). Pliki tworzone Kritą należą do ich autorów; licencja programu ich nie obejmuje.
