---
name: vsk
description: "vsk (vsketch 1.2.0) to biblioteka Pythona do generatywnych szkiców wektorowych: koła, linie, siatki, pętle, szum Perlina i losowość z ziarnem, zapis do czystego SVG bez rastrów dla plotera pisakowego, lasera, plotera tnącego albo wzoru ozdobnego. Parametry szkicu stają się opcjami --param, więc jeden plik daje dziesiątki wariantów, a ziarno -s odtwarza wynik co do geometrii. Paczka daje skrypt nowy-szkic.sh (projekt bez sieci) i wzór szkicu. Używaj przy zleceniach wygeneruj wzór, ornament lub plakat wektorowo, szkic generatywny do plotera lub lasera, seria wariantów jednego wzoru. Obróbkę gotowych SVG pod ploter robi vpype-vsketch; rastry to magick, logo to inkscape."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0624
  program: vsk
  dziedzina: grafika
  plik: SKILL.md
  wersja-programu: "vsketch 1.2.0"
---

# vsk

`vsk` to interfejs wiersza poleceń biblioteki vsketch: kompozycje z linii, kół, łuków, tekstu i siatek budujesz kodem i parametrami, a wynikiem jest zawsze czysto wektorowe SVG. Pełna moc
Pythona (pętle, funkcje, biblioteki numeryczne) zamiast prymitywów generatora SVG, losowość z reprodukowalnym ziarnem i parametry zamieniane w opcje wiersza poleceń. Na końcu każdego szkicu vsketch
sam woła potok `vpype` (metoda `finalize`).

## Kiedy vsk, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| wzór, ornament, plakat liniowy z kodu, seria wariantów | `vsk` |
| optymalizacja trasy pisaka i skład SVG na arkusz | `vpype-vsketch` |
| rastry, zdjęcia, tekstury | `magick`, `gimp`, `krita` |
| logo i ikony rysowane ręcznie | `inkscape` |
| bitmapa do wektora | `potrace`, `autotrace` |
| animacja 2D, diagramy | `glaxnimate`, `d2`, `mmdc`, `dot` |

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `vsk` → nakładka `/danaco-nexus/danaco-programs/bin/vsk` → `…/grafika/vsketch/srodowisko/bin/vsk`; `vsk --version` → `vsk, version 1.2.0` |
| katalog projektu | `sketch_NAZWA.py`, `config/`, `output/` (wyniki SVG) |
| `vsk init` | pobiera szablon z GitHuba, więc bez sieci kończy się kodem 1; użyj `scripts/nowy-szkic.sh` |
| `vsk save` | renderuje bez okna; powyżej 4 plików włącza wszystkie rdzenie (`VSK_MULTIPROCESSING=0` wyłącza) |
| praca | tylko CPU, bez modeli; seria kilkudziesięciu wariantów trwa 1–2 s |

## Przepisy

### Nowy szkic bez sieci i zapis SVG z ziarnem

```bash przepis
$SKILL_DIR/scripts/nowy-szkic.sh kola_testowe .
cd kola_testowe
vsk save -s 0 . 2>&1 | grep -o 'output/kola_testowe_s0.svg'
head -c 200 output/kola_testowe_s0.svg | grep -o '<svg'
# oczekiwane: OK ./kola_testowe/sketch_kola_testowe.py (klasa KolaTestoweSketch)
# oczekiwane: output/kola_testowe_s0.svg
# oczekiwane: <svg
```

Nazwa pliku szkicu to `sketch_NAZWA.py`, klasa `NazwaSketch`. Wzór używa `pushMatrix`/`popMatrix`, `vsk.random` i parametrów `liczba` oraz `promien`.

### Seria wariantów jednym poleceniem

```bash przepis
$SKILL_DIR/scripts/nowy-szkic.sh kola_testowe . > /dev/null
cd kola_testowe
vsk save -s 0 --param liczba 10,40,80 . 2>&1 | grep -c 'Exporting SVG'
a=$(stat -c %s output/kola_testowe_liczba_10_s0.svg); b=$(stat -c %s output/kola_testowe_liczba_80_s0.svg)
[ "$b" -gt "$a" ] && echo "plik rośnie z liczbą elementów"
# oczekiwane: 3
# oczekiwane: plik rośnie z liczbą elementów
```

`-p liczba 10,40,80` daje po jednym pliku na wartość, `-p liczba 0..100..10` po jednym na krok, kilka `-p` naraz iloczyn kartezjański; `-s 1..20` zakres ziaren. `-n` to nazwa pliku, nie liczba wariantów.

### Powtarzalność: to samo ziarno, ta sama geometria

```bash przepis
$SKILL_DIR/scripts/nowy-szkic.sh kola_testowe . > /dev/null
cd kola_testowe
vsk save -s 0 -n dup1 . > /dev/null 2>&1
vsk save -s 0 -n dup2 . > /dev/null 2>&1
diff <(grep -v 'dc:date' output/dup1_s0.svg) <(grep -v 'dc:date' output/dup2_s0.svg) > /dev/null && echo identyczne
# oczekiwane: identyczne
```

Różni się tylko znacznik `<dc:date>`. Bez `-s` ziarno jest losowe i zmienia się też geometria.

### Podgląd rastrowy SVG przed przekazaniem

```bash przepis
$SKILL_DIR/scripts/nowy-szkic.sh kola_testowe . > /dev/null
cd kola_testowe && vsk save -s 0 . > /dev/null 2>&1
magick -background white output/kola_testowe_s0.svg -resize 400x podglad.png 2>/dev/null
magick identify -format '%wx%h\n' podglad.png
# oczekiwane: 400x568
```

Proporcje A5 zachowane przy szerokości 400 px. Razem z podglądem przekaż oryginalny SVG.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `vsk init` kończy się `CalledProcessError … 128` | brak sieci (klon z GitHuba) | `scripts/nowy-szkic.sh` |
| `-n 3` utworzyło plik `3_s1.svg` | `-n` to nazwa pliku | zakres ziaren `-s 1..20` albo `--param` |
| `Provided output path does not exist` | `-d` wymaga istniejącego katalogu | `mkdir` przed `vsk save -d` |
| wzór „ucieka” po kilku iteracjach | transformacje się kumulują | `pushMatrix()` i `popMatrix()` wokół lokalnych przekształceń |
| współrzędne w złej skali | domyślnie piksele SVG (96 DPI) | `vsk.scale("cm")` na starcie `draw()` |
| `vsk save` zajmuje wszystkie rdzenie | powyżej 4 plików włącza wieloprocesowość | `VSK_MULTIPROCESSING=0`, `nice -n 10` |
| wyniki różnią się między uruchomieniami | brak `-s` | zawsze podawaj ziarno |

API, jednostki, warstwy pisaków i `finalize`: `references/api-szkicu.md`. Opcje poleceń, serie, powtarzalność i praca bez sieci: `references/polecenia-i-powtarzalnosc.md`.

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/nowy-szkic.sh` | nowy projekt szkicu bez sieci (zastępuje `vsk init`) |
| `assets/sketch_szablon.py` | wzór pliku szkicu: parametry, `pushMatrix`, losowość, `finalize` z potokiem `vpype` |
| `references/api-szkicu.md` | prymitywy, transformacje, jednostki, warstwy pisaków, losowość, parametry, `finalize` |
| `references/polecenia-i-powtarzalnosc.md` | polecenia i opcje `vsk`, serie wariantów, powtarzalność, praca bez sieci |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `vsk` · danaco-id-0624 · plik `SKILL.md`
