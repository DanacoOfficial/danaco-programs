---
name: natronrenderer
description: "NatronRenderer 2.5.0: kompozycja węzłowa OpenFX (Natron, wtyczki CImg, PIK, Merge, Read i Write) uruchamiana bez okna ze skryptu Pythona z createInstance albo z projektu .ntp; renderuje sekwencje PNG i EXR oraz wideo MP4. Używaj zawsze, gdy zlecenie dotyczy keyingu zielonego tła, maski, kluczowania, korekcji koloru i rozmycia w grafie węzłów, powtarzalnego renderu serii klatek z kompozycji albo wtopienia postaci w nowe tło, także bez słowa Natron. Paczka podaje pułapki serwera (Write nie zapisuje, ReadFFmpeg daje czerń, kod 0 po błędzie), skrypt renderu z kontrolą dziennika i pomiar jakości maski."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie NatronRenderer (bez X11, ścieżka CPU); pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-1123
  program: NatronRenderer
  dziedzina: wideo
  plik: SKILL.md
  wersja-programu: "2.5.0"
---

# NatronRenderer — kompozycja węzłowa bez okna

Natron składa obraz z grafu węzłów (generatory, rozmycie, korekcja koloru, keying, łączenie warstw) ze
standardowych wtyczek OpenFX. `NatronRenderer` robi to bez interfejsu: graf budujesz skryptem Pythona
(`createInstance(app, group)`) albo wczytujesz z projektu `.ntp`, a program renderuje wskazany węzeł zapisu dla
zakresu klatek. Wartość kompozytora to powtarzalny, parametryczny graf zamiast ręcznych poprawek.

## 1. Kiedy NatronRenderer, a kiedy inny program

| Zadanie | Program |
|---|---|
| keying zielonego tła, maska, wielowarstwowa kompozycja 2D, seria klatek z grafu | `NatronRenderer` |
| jedna operacja na jednym obrazie | `magick`, `vips` |
| montaż osi czasu: cięcia, przejścia, ścieżki | `melt`, `kdenlive`, `ffmpeg` |
| matting bez zielonego ekranu (osoba na zwykłym tle) | `rvm`, `transparent-background` |
| filtry obrazu z linii poleceń bez grafu | `gmic` |
| render 3D | `python-bpy`, `pbrt` |
| animacja z HTML | `hyperframes` |

## 2. Koncepcja przed grafem

Kompozycja ma coś zrobić z obrazem, a nie tylko go przepuścić. Zanim zbudujesz graf:

1. Opisz jednym zdaniem efekt, który widz ma zobaczyć (np. „postać stoi w tym świetle i w tym kolorze, bez śladu
   ekranu”). Efekt określa kolejność węzłów, nie odwrotnie.
2. Zbuduj najpierw graf minimalny (wejście, klucz, zapis) i wyrenderuj jedną klatkę; dopiero po obejrzeniu
   dodawaj węzły. Każdy węzeł ma mieć powód widoczny w obrazie.
3. Oceń klatkę na trzech tłach i w miniaturze (`references/keying-zielonego-tla.md`, rozdziały „Kontrola maski bez maski wzorcowej” i „Wtopienie postaci w nowe tło”).

Banały: zielona obwódka na krawędzi, postać bez ziarna i bez kontrastu tła („naklejka”), rozmycie całego kadru
zamiast krawędzi, jeden kolor klucza na nierównym ekranie.

## 3. Przebieg pracy

1. Skopiuj wzorzec z `assets/graf_obraz.py` (sekwencja PNG) albo `assets/graf_wideo.py` (MP4) i rozbuduj graf.
   Nazwa skryptu to nazwa modułu Pythona: podkreślenia, nie myślniki.
2. Nowy typ węzła zbadaj introspekcją (`references/skrypt-i-wezly.md`, rozdział „Parametry węzłów i introspekcja”), zamiast zgadywać parametry.
3. Renderuj przez `bash $SKILL_DIR/scripts/render-skryptu.sh skrypt.py Write1 ZAKRES`; parametry skrypt dostaje
   zmiennymi środowiska (`WY`, `KOLOR` itd.).
4. Wynik sprawdź: `ffprobe` (wideo) albo odczyt obrazu i porównanie z oczekiwaniem; sam fakt istnienia pliku
   nic nie znaczy (rozdział „Pułapki”).
5. Keying: `scripts/klucz_pik.py` i miara `scripts/ocen-maske.py` (`references/keying-zielonego-tla.md`).

## 4. Pułapki

- **Kod wyjścia 0 po błędzie.** Błąd renderu stoi w dzienniku (`Error while rendering`, `Persistent message`);
  `render-skryptu.sh` go sprawdza.
- **`fr.inria.built-in.Write` nie zapisuje pliku.** Używaj `fr.inria.openfx.WriteOIIO` (obrazy) albo
  `fr.inria.openfx.WriteFFmpeg` (wideo).
- **`WriteFFmpeg`**: jawnie `format = mp4` i `codec = libx264` (domyślny ProRes nie działa w MP4) oraz
  bezwzględna ścieżka pliku (względna kończy się „another active render”).
- **Odczyt**: tylko `fr.inria.openfx.ReadMisc`; `ReadFFmpeg` daje czarny obraz, `ReadPNG` zmienia jasność.
- **Rozdzielczość wyniku** wynika z `app.outputFormat`, nie z rozmiaru generatora.
- **Zakres klatek po skrypcie** (`skrypt.py 1-8:2`), nie przed nim; bez `-w` renderują się wszystkie writery.
- **`size` rozmycia i generatora** to dwa argumenty (`.set(8.0, 8.0)`), kolor generatora cztery.
- **Tryb `-t`** kończy się segfaultem przy wyjściu; po segfaulcie proces wisi, więc `timeout -k 10`.
- `NatronRenderer --version` wypisuje wersję, ale kończy się kodem 1; sprawdzaj tekst, nie kod.
- Komunikaty o OpenGL i X11 na starcie są informacją o ścieżce CPU.

## 5. Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `references/skrypt-i-wezly.md` | tryby wywołania, węzły zapisu i odczytu, parametry, format projektu, kodek, błędy z kodem 0 |
| `references/keying-zielonego-tla.md` | keying PIK, czysta plansza, pomiar maski, kontrola bez maski wzorcowej, wtopienie postaci |
| `scripts/render-skryptu.sh` | render skryptu z izolowanym `HOME`, niskim priorytetem i kontrolą dziennika |
| `scripts/klucz_pik.py` | gotowy graf keyingu PIK sterowany zmiennymi środowiska |
| `scripts/ocen-maske.py` | miary jakości maski wobec maski wzorcowej |
| `scripts/zielone-testowe.py` | kadr syntetyczny ze znaną maską do porównania ustawień klucza |
| `scripts/rmse-obrazow.py` | porównanie dwóch obrazów (RMSE, średnie RGB), np. wejścia z wynikiem przepisanym przez graf |
| `assets/graf_obraz.py` | wzorzec grafu zapisującego sekwencję PNG |
| `assets/graf_wideo.py` | wzorzec grafu zapisującego MP4 |
| `assets/graf_odczyt.py` | wzorzec grafu przepisującego obraz przez `ReadMisc` (kontrola wierności odczytu) |

## 6. Przepisy

### Przepis 1: wersja i zgłaszanie błędnego writera

```bash przepis
NatronRenderer --version > wersja.txt 2>&1 || echo "kod=$?"
grep -o 'Natron version 2.5' wersja.txt
WY=$PWD/x_####.png bash $SKILL_DIR/scripts/render-skryptu.sh $SKILL_DIR/assets/graf_obraz.py NieMa 1 2>&1 || echo "kod=$?"
# oczekiwane: kod=1
# oczekiwane: Natron version 2.5
# oczekiwane: does not belong to the project file
# oczekiwane: kod=1
```

### Przepis 2: sekwencja PNG z krokiem klatek

```bash przepis
mkdir wyn
WY=$PWD/wyn/k_####.png bash $SKILL_DIR/scripts/render-skryptu.sh $SKILL_DIR/assets/graf_obraz.py Write1 1-8:2
ls wyn
# oczekiwane: Write1 ==> Rendering finished
# oczekiwane: k_0007.png
```

### Przepis 3: wideo MP4 o rozdzielczości z formatu projektu

```bash przepis
mkdir wyn
WY=$PWD/wyn/film.mp4 bash $SKILL_DIR/scripts/render-skryptu.sh $SKILL_DIR/assets/graf_wideo.py Write1 1-10
ffprobe -v error -show_entries stream=codec_name,width,height,nb_frames -of compact wyn/film.mp4
# oczekiwane: codec_name=h264|width=512|height=512|nb_frames=10
```

### Przepis 4: keying zielonego tła z czystą planszą i pomiar maski

```bash przepis
# limit: 240
mkdir klucz
cd klucz
python-dane $SKILL_DIR/scripts/zielone-testowe.py
WE=$PWD/zielone.png WY=$PWD/klucz.png CP=$PWD/pusta-plansza.png FORMAT=HD CLIP=0.08,0.95 EKRAN=green \
  bash $SKILL_DIR/scripts/render-skryptu.sh $SKILL_DIR/scripts/klucz_pik.py Write1 1
python-dane $SKILL_DIR/scripts/ocen-maske.py klucz.png maska-prawdziwa.png
# oczekiwane: tło resztkowe 0.33%
# oczekiwane: przelanie zieleni 0.0000
```

### Przepis 5: odczyt wierny tylko przez ReadMisc

```bash przepis
mkdir klucz
cd klucz
python-dane $SKILL_DIR/scripts/zielone-testowe.py
WE=$PWD/zielone.png WY=$PWD/kopia.png bash $SKILL_DIR/scripts/render-skryptu.sh $SKILL_DIR/assets/graf_odczyt.py Write1 1
python-dane $SKILL_DIR/scripts/rmse-obrazow.py zielone.png kopia.png
# oczekiwane: RMSE 0.00
```

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `natronrenderer` · danaco-id-1123 · plik `SKILL.md`
