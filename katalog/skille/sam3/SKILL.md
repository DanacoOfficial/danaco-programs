---
name: sam3
description: "sam3.cpp (EdgeTAM i SAM 2.1 Hiera Tiny) na CPU: maska jednego obiektu na zdjęciu i śledzenie go przez cały film od kliknięcia (punkt), kilku punktów, punktu ujemnego albo ramki na pierwszej klatce; maski PNG 0/255 w rozmiarze źródła, podgląd PNG lub MP4 i ocena iou. Używaj zawsze, gdy zlecenie dotyczy maski obiektu, segmentacji, rotoskopii, wycięcia obiektu ze zdjęcia, śledzenia obiektu na filmie, rozmycia tła za wskazanym obiektem albo obiektu z przezroczystością, także bez słowa SAM. Paczka podaje zasady promptów, budżet czasu, kontrolę masek liczbami i efekty w ffmpeg."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie sam3 (CPU, bez sieci, ffmpeg z PATH dla trybu --video); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1167
  program: sam3
  dziedzina: wideo
  plik: SKILL.md
  wersja-programu: "sam3.cpp (EdgeTAM, SAM 2.1)"
---

# sam3 — maska obiektu na zdjęciu i na filmie

`sam3` (wiersz poleceń nad biblioteką sam3.cpp, C++/GGML) wyznacza maskę jednego wskazanego obiektu. Na obrazie
wystarczy kliknięcie albo ramka; na filmie wskazujesz obiekt tylko na klatce 0, a program śledzi go dalej i zapisuje
maskę każdej klatki. Działa na CPU, bez Pythona i bez sieci. Modele w
`/danaco-nexus/danaco-programs/modele/wideo/sam3/`: `edgetam_f16.ggml` (szybszy) i `sam2.1_hiera_tiny_f16.ggml` (dokładniejszy).

## 1. Kiedy sam3, a kiedy inny program

| Zadanie | Program |
|---|---|
| maska wskazanego obiektu, rotoskopia, śledzenie obiektu | `sam3` |
| usunięcie tła za osobą na filmie, bez wskazywania | `python-wideo` (RVM) |
| tło ze zdjęcia automatycznie | `rembg`, `transparent-background` |
| miękka alfa włosów i futra z trimapy | `pymatting` |
| keying zielonego ekranu, kompozycja węzłowa | `NatronRenderer` |
| wiele obiektów z opisu tekstowego | brak modelu SAM 3 na serwerze |
| montaż i render | `melt`, `ffmpeg` |

## 2. Koncepcja przed maską

1. **Co ma zrobić maska?** Rozmyć tło, wyciąć obiekt, podświetlić go, schować. Od tego zależy, czy liczy się
   krawędź (SAM 2.1) czy szybkość na długim filmie (EdgeTAM) i czy potrzebne jest piórko.
2. **Który obiekt, w którym miejscu?** Obejrzyj klatkę 0 i zdecyduj o punktach: dodatnie w kilku częściach obiektu,
   ujemne tylko na tle. Jedno kliknięcie to najczęściej niepełna maska.
3. **Budżet.** Klatki razy 4–9 s na obciążonym serwerze; film to kilkadziesiąt minut na 250 klatek. Test na
   5 klatkach i obejrzenie masek poprzedzają cały przebieg.
4. **Kontrola liczbami i oczami:** `iou`, udział maski, ramka obiektu, podgląd `--overlay`.

Banały: jedno kliknięcie bez oglądania maski, ramka przecinająca obiekt, punkt ujemny na obiekcie, całe śledzenie bez próby
na 5 klatkach, maski z innym klatkażem niż film.

## 3. Przebieg pracy

1. Zdjęcie: `sam3 --model M --image zdjecie.jpg --out wyn --point X,Y --overlay wyn/podglad.png -t 4`, ocena `iou`,
   poprawa promptu (`references/prompty-i-modele.md`).
2. Film: `FRAMES=5 bash $SKILL_DIR/scripts/sledz.sh film.mp4 maski-5 X,Y edgetam`, kontrola
   `python-dane $SKILL_DIR/scripts/kontrola-masek.py maski-5`, potem cały film (`references/film-i-maski.md`).
3. Efekt: `scripts/efekty-masek.sh` (rozmyte tło, alfa) albo `scripts/wytnij-obiekt.py` (zdjęcie z alfą).
4. Materiał próbny ze znanym ruchem: `scripts/film-probny.sh`.

## 4. Pułapki

- Współrzędne w pikselach oryginału; program nie sprawdza zakresu (punkt poza kadrem daje maskę i kod 0).
- `--neg` tylko na tle: punkt ujemny na obiekcie dał `iou=0.079`.
- Ramka przecinająca obiekt ogranicza maskę do fragmentu; rysuj ją z zapasem.
- EdgeTAM na klatce 0 bywa za szeroki (przeciek na tło); SAM 2.1 Tiny jest dokładniejszy i wolniejszy.
- Kod 2: model nie znalazł obiektu (zmień prompt); kod 1: błąd wejścia lub modelu.
- Domyślnie wszystkie rdzenie: `-t 4`–`-t 8`, `nice -n 10`.
- `-framerate` sekwencji masek równy klatkażowi filmu, inaczej maski rozjadą się w czasie.
- Modelu nie kopiuj i nie kwantyzuj do katalogu modeli; wyniki w `$TMPDIR` albo projekcie.

## 5. Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `references/prompty-i-modele.md` | punkty, punkty ujemne, ramka, `--multimask`, wybór modelu, kody wyjścia, wycięcie ze zdjęcia |
| `references/film-i-maski.md` | śledzenie na filmie, budżet czasu, kontrola masek, zgubienie obiektu, efekty |
| `scripts/sledz.sh` | śledzenie z ustawieniami serwera i kontrolą kodu wyjścia |
| `scripts/kontrola-masek.py` | udział i ramka maski na każdej klatce, ostrzeżenie o skokach |
| `scripts/efekty-masek.sh` | rozmyte tło albo WebM z alfą z masek |
| `scripts/wytnij-obiekt.py` | zdjęcie z alfą z maski, z piórkiem i zwężeniem |
| `scripts/film-probny.sh` | film z kołem o znanym ruchu do prób |

## 6. Przepisy

### Przepis 1: maska z jednego kliknięcia i z dwóch punktów

```bash przepis
M=/danaco-nexus/danaco-programs/modele/wideo/sam3
CAT=/danaco-nexus/danaco-programs/wideo/sam3/program/src/tests/cat.jpg
sam3 --model $M/edgetam_f16.ggml --image $CAT --out jeden --point 600,600 -t 4 2>/dev/null
sam3 --model $M/edgetam_f16.ggml --image $CAT --out dwa --point 600,400 --point 300,900 -t 4 2>/dev/null
# oczekiwane: iou=0.784
# oczekiwane: iou=0.973
```

### Przepis 2: punkt ujemny na obiekcie niszczy maskę

```bash przepis
M=/danaco-nexus/danaco-programs/modele/wideo/sam3
CAT=/danaco-nexus/danaco-programs/wideo/sam3/program/src/tests/cat.jpg
sam3 --model $M/edgetam_f16.ggml --image $CAT --out zle --point 600,600 --neg 600,300 -t 4 2>/dev/null
# oczekiwane: iou=0.079
```

### Przepis 3: wycięcie obiektu ze zdjęcia z kanałem alfa

```bash przepis
M=/danaco-nexus/danaco-programs/modele/wideo/sam3
CAT=/danaco-nexus/danaco-programs/wideo/sam3/program/src/tests/cat.jpg
sam3 --model $M/sam2.1_hiera_tiny_f16.ggml --image $CAT --out maska --point 600,600 -t 4 > /dev/null 2>&1
python-dane $SKILL_DIR/scripts/wytnij-obiekt.py $CAT maska/mask.png kot.png --piorko 2 --zwez 1
# oczekiwane: zapisano kot.png (1200x1198, krycie
```

### Przepis 4: śledzenie 3 klatek i kontrola masek

```bash przepis
# limit: 400
bash $SKILL_DIR/scripts/film-probny.sh kolo.mp4 > /dev/null
FRAMES=3 bash $SKILL_DIR/scripts/sledz.sh kolo.mp4 maski 60,120 edgetam
python-dane $SKILL_DIR/scripts/kontrola-masek.py maski
# oczekiwane: maski: 3
# oczekiwane: klatek: 3, uwag: 0
```

### Przepis 5: brak promptu jest zgłaszany

```bash przepis
M=/danaco-nexus/danaco-programs/modele/wideo/sam3
CAT=/danaco-nexus/danaco-programs/wideo/sam3/program/src/tests/cat.jpg
sam3 --model $M/edgetam_f16.ggml --image $CAT --out nic -t 4 > komunikat.txt 2>&1 || echo "kod=$?"
cat komunikat.txt
# oczekiwane: kod=1
# oczekiwane: give at least one --point or a --box
```

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `sam3` · danaco-id-1167 · plik `SKILL.md`
