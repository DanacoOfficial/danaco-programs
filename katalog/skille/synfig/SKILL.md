---
name: synfig
description: "Renderuje animacje wektorowe 2D ze scen Synfig (.sif, .sifz) do MP4 H.264 yuv420p, WebM z alfą, GIF-a i serii PNG bez okna, a paczka generuje sceny z kodu: animowany wykres słupkowy z danych i gotowe szablony (znak wchodzący, pętla obrotowa). Zawiera sprawdzone obejście błędu Synfig 1.5.3, który psuje napisy przy powtórzonej czcionce, oraz zasady kolorów i interpolacji. Używaj przy: animowany znak lub ikona 2D, prosta animacja objaśniająca, wykres animowany z liczb, pętla ładowania, scena od grafika z Synfig Studio do wideo. Animacja poklatkowa to pencil2d, wideo z kodu hyperframes, Lottie glaxnimate."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1173
  program: synfig
  dziedzina: wideo
  plik: SKILL.md
  wersja-programu: "1.5.3"
---

# synfig — animacja wektorowa 2D z interpolacją

Synfig opisuje scenę w pliku XML (`.sif`): warstwy (prostokąt, koło, gwiazda, grupa, obraz, gradient), parametry
i punkty zwrotne animacji z interpolacją. Agent nie rysuje w interfejsie; pisze lub generuje plik sceny i renderuje go
poleceniem `synfig` bez okna. Paczka daje generator wykresu, dwa szablony i skrypty renderu oraz kontroli.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `synfig` 1.5.3 (`/usr/bin/synfig`); domyślnie wszystkie rdzenie, więc zawsze `-T 4` i `nice` |
| render | `synfig -q -T 4 scena.sif -t png --sequence-separator=_ -o klatki/k.png`; film z klatek składa `ffmpeg` |
| czas końcowy | włączny: scena 2 s przy 24 kl./s ma 49 klatek (0–48) |
| parametry sceny | `synfig scena.sif --canvas-info=w,h,frame_rate,time_start,time_end,frame_end` |
| interpolacje | `halt` (łagodny start i koniec), `linear`, `constant`, `clamped`, `auto`; `ease` i `tcb` są błędne |
| skrypty paczki | `render.sh`, `kontrola-sceny.sh`, `kontrola-petli.sh`, `wykres-slupkowy-sif.py` |

## Pułapki, które psują wynik bez błędu

- **Napisy.** Druga i kolejne warstwy `text` z tą samą czcionką (rodzina, styl, wytłuszczenie) renderują się jako nieczytelne
  znaki; poprawna jest tylko pierwsza. Napisy rób obrazami PNG z `ffmpeg` (`drawtext`, kroje z `zasoby/kroje`) i warstwą
  `import`; sposób jest w `references/napisy-i-kolory.md`, a `wykres-slupkowy-sif.py` robi to sam.
- **Kolory.** Domyślne `gamma-r/g/b="2.2"` w płótnie traktuje kolory jako liniowe i rozjaśnia obraz. Ustaw gamma `1.0`
  i podawaj ułamki sRGB (`#d8452b` to 0.847, 0.271, 0.169); wynik trafia na piksel bez zmian.
- **Czas** zapisuj z jednostką (`"0.5s"`); sam numer jest liczony jako klatki i daje ostrzeżenia.
- **Wideo wprost** (`-t ffmpeg`) zapisuje MPEG-1 albo yuv444p; do dostawy użyj `scripts/render.sh` (H.264 yuv420p).
- **Pętla:** czas końcowy jest włączny, więc ostatnia klatka równa się pierwszej i pętla się zacina; `PETLA=1` ją pomija.
- Polskie nazwy zmiennych płótna z dawnych instrukcji (`fps`, `begin-time`) nie działają: użyj `frame_rate`, `time_start`.

## Koncepcja przed wykonaniem

Animacja wektorowa to rytm zmian czystych kształtów; pomysł jest ważniejszy niż liczba warstw.

1. **Co ma być zrozumiane lub poczute?** Jedna zmiana: liczba rośnie, znak się pojawia, coś się ładuje. Zapisz ją zdaniem.
2. **Trzy kierunki różniące się ideą:** wejście znaku (obrót i skala z łagodnym zatrzymaniem), pętla (ruch cykliczny bez początku),
   dane (kształty rosną do wartości). Każdy ma inne wymagania czasu: wejście 1,5–2 s, pętla 1 s, dane 3–5 s.
3. **Czas i rytm:** akcent na końcu ruchu (`halt`), stały ruch w pętli (`linear`), kolejność elementów rozłożona w czasie
   (przesunięcie 0,2–0,3 s między elementami), przytrzymanie końca 1–1,5 s.
4. **Test koncepcji:** `kontrola-sceny.sh` daje siatkę klatek w 320 px w kilka sekund.

Banały do ominięcia: wszystko wjeżdża naraz z tą samą interpolacją, liniowy ruch znaku wchodzącego, wykres bez kolejności
(słupki rosną jednocześnie), pętla z zacięciem na styku, zbyt długie wejście.

## Szybki start

```bash
python3 $SKILL_DIR/scripts/wykres-slupkowy-sif.py --dane "Q1:12,Q2:18,Q3:9,Q4:23" --tytul "Przychody" --jednostka " mln" --wynik wykres.sif
bash $SKILL_DIR/scripts/kontrola-sceny.sh wykres.sif kontrola 6
bash $SKILL_DIR/scripts/render.sh wykres.sif wykres.mp4
cp $SKILL_DIR/assets/petla-obrotowa.sif . && PETLA=1 bash $SKILL_DIR/scripts/render.sh petla-obrotowa.sif petla.mp4
```

`render.sh` wypisuje kodek, wymiary i liczbę klatek; `kontrola-sceny.sh` zapisuje `siatka.png` (obejrzyj ją narzędziem Read).
Format sceny i własne animacje: `references/format-sif.md`.

## Kiedy inny program

| Zadanie | Program |
|---|---|
| animacja rysowana klatka po klatce, projekty `.pclx` | `pencil2d` |
| animacja tekstu i danych w HTML | `hyperframes`, `remotion` |
| animacje Lottie | `glaxnimate` |
| ruch kamery ze zdjęcia | `depthflow` |
| sklejenie klatek PNG w film | `ffmpeg` |

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `references/format-sif.md` | struktura sceny, warstwy, animacja, grupy, przekształcenia, sprawdzone interpolacje |
| `references/napisy-i-kolory.md` | obejście błędu napisów, kolory sRGB i gamma, kroje, import obrazów |
| `references/render-i-diagnoza.md` | formaty wyjścia, wątki, pętle, objaw → przyczyna → naprawa, lista kontrolna |
| `assets/znak-wchodzi.sif` | gwiazda z otworem wchodząca z obrotem, skalą i pojawieniem się |
| `assets/petla-obrotowa.sif` | pętla ładowania z ośmiu kropek, obrót 360° w 1 s |
| `scripts/render.sh` | render sceny do mp4, webm, gif lub serii png z kontrolą wyniku |
| `scripts/kontrola-sceny.sh` | parametry sceny i siatka klatek bez pełnego renderu |
| `scripts/kontrola-petli.sh` | sprawdzenie zapętlenia gotowego filmu |
| `scripts/wykres-slupkowy-sif.py` | generator animowanego wykresu słupkowego z danych |

## Przepisy

### Wersja i lista warstw

```bash przepis
(synfig --version 2>&1 || true) | grep -o 'synfig 1\.[0-9.]*'
(synfig --layers 2>/dev/null || true) | grep -c -E '^(circle|rectangle|star|group|import|text)$'
# oczekiwane: synfig 1.5.3
# oczekiwane: 6
```

### Znak wchodzący: kontrola sceny i render do MP4

```bash przepis
cp $SKILL_DIR/assets/znak-wchodzi.sif .
bash $SKILL_DIR/scripts/kontrola-sceny.sh znak-wchodzi.sif kontrola 6
bash $SKILL_DIR/scripts/render.sh znak-wchodzi.sif znak.mp4 320 180
# oczekiwane: frame_rate=24 frame_end=48
# oczekiwane: h264,320,180,49
```

### Pętla bez zacięcia po pominięciu ostatniej klatki

```bash przepis
cp $SKILL_DIR/assets/petla-obrotowa.sif .
PETLA=1 bash $SKILL_DIR/scripts/render.sh petla-obrotowa.sif petla.mp4 320 180
bash $SKILL_DIR/scripts/kontrola-petli.sh petla.mp4 | tail -1
bash $SKILL_DIR/scripts/render.sh petla-obrotowa.sif petla-zla.mp4 320 180 >/dev/null
(bash $SKILL_DIR/scripts/kontrola-petli.sh petla-zla.mp4 || true) | tail -1
# oczekiwane: h264,320,180,24
# oczekiwane: petla-ok
# oczekiwane: petla-ze-zdublowana-klatka
```

### Wykres z danych z polskimi napisami

```bash przepis
python3 $SKILL_DIR/scripts/wykres-slupkowy-sif.py --dane "Styczeń:12,Luty:18,Marzec:9" --tytul "Sprzedaż, zażółć gęślą" --jednostka " szt." --szer 640 --wys 360 --wynik wykres.sif
bash $SKILL_DIR/scripts/render.sh wykres.sif wykres.gif
ls wykres-napisy | wc -l
# oczekiwane: scena wykres.sif: 640x360
# oczekiwane: gif,640,360
# oczekiwane: 7
```

### Błędne dane są odrzucane

```bash przepis
echo "to nie jest scena" > zla.sif
(bash $SKILL_DIR/scripts/render.sh zla.sif x.mp4 2>&1 || true) | tail -1
(bash $SKILL_DIR/scripts/render.sh brak.sif x.mp4 2>&1 || true) | tail -1
(python3 $SKILL_DIR/scripts/wykres-slupkowy-sif.py --dane "A:1" --kolor zz --wynik x.sif 2>&1 || true) | tail -1
# oczekiwane: synfig nie wczytał sceny
# oczekiwane: brak sceny
# oczekiwane: kolor 'zz'
```

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `synfig` · danaco-id-1173 · plik `SKILL.md`
