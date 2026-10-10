---
name: verthor
description: "Zamienia film poziomy 16:9 na pionowy 9:16, 4:5 lub 1:1 (Reels, TikTok, Shorts, posty) z automatycznym kadrem, który śledzi osobę lub obiekt (verthor 0.1: segmentacja YOLO11, śledzenie ByteTrack, mapa uwagi, podział na sceny, kadr dla dwóch osób, wygładzanie ruchu) na CPU bez GPU. Paczka ma skrypt z oceną jakości śledzenia, kontrolę rolki, film próbny i dwie drogi bez śledzenia: rozmyte tło i dzielony ekran. Zmierzone: 1,5 s w 480×270 do 360×640 w 18 s. Używaj przy: zrób wersję pionową wywiadu, rolka z nagrania, Shorts z webinaru, kadr śledzący mówcę, 4:5 do posta. Stały kadr to ffmpeg, napisy whisperx."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1174
  program: verthor
  dziedzina: wideo
  plik: SKILL.md
  wersja-programu: "0.1"
---

# verthor — automatyczne kadrowanie poziomego filmu do pionu

`verthor` dzieli film na sceny, w każdej klatce wykrywa obiekty (YOLO11n-seg), śledzi główny (ByteTrack), a gdy go nie ma,
prowadzi kadr mapą uwagi. Wylicza okno o docelowych proporcjach, wygładza jego ruch sprężyną z tłumieniem i koduje wynik z
oryginalnym dźwiękiem. Nie tnie filmu i nie robi napisów.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `verthor WEJŚCIE WYJŚCIE [opcje]`; nakładka dokłada model `yolo11n-seg.pt`, `--saliency-model handcrafted`, `--video-encoder libx264` |
| domyślnie | wynik 1080×1920 także z materiału 360p (skaluje w górę), `--conf 0.30`, `--crf 18`, preset `talking_head`, dźwięk 192 kb/s |
| czas | 1,5 s 480×270 → 360×640 w 18 s; 3 s 640×360 → 1080×1920 w 36 s (4 wątki, serwer obciążony); ok. 3 s pracy na 1 s materiału 720p |
| pamięć | ok. 1,6 GB na proces |
| skrypty paczki | `rolka.sh` (uruchomienie z oceną), `kontrola-rolki.sh`, `film-testowy.sh`, `rozmyte-tlo.sh` |
| dziennik | ostrzeżenia TensorFlow Lite i MediaPipe są nieszkodliwe; podsumowanie JSON jest w wierszu `Summary:` przy `--log-level INFO` |

## Koncepcja przed wykonaniem

Rolka zyskuje przez to, co kadr zostawia, więc zaczyna się od wyboru, co widz ma zobaczyć w pionie.

1. **Co jest bohaterem kadru?** Mówca, zwierzę, pojazd, produkt, cała plansza. Od tego zależy droga.
2. **Cztery drogi różniące się ideą:**
   - kadr śledzący (`verthor`): ruchomy bohater, kamera idzie za nim;
   - stały kadr (`ffmpeg crop`): statyczna kamera i bohater w jednym miejscu, zero ryzyka pływania;
   - cały obraz na rozmytym tle (`rozmyte-tlo.sh`): slajdy, plansze, produkt na stole; pasy mieszczą tytuł i napisy;
   - dzielony ekran (dwa wycinki jeden nad drugim): dwie osoby daleko od siebie.
3. **Układ pionu:** oczy w górnej jednej trzeciej, mały zapas nad głową, dół (15–20%) wolny na napisy i interfejs aplikacji.
4. **Test koncepcji:** wycinek 3–10 s w małym rozmiarze (`--output-width 360 --output-height 640`), podgląd diagnostyczny, ocena śledzenia.

Banały do ominięcia: śledzenie tam, gdzie wystarcza stały kadr, kadr tnący slajd lub tekst, głowa przy samej górnej krawędzi,
napisy zasłonięte przez interfejs, cała godzina materiału zamiast kilku wybranych fragmentów.

## Szybki start

```bash
bash $SKILL_DIR/scripts/rolka.sh wywiad.mp4 wywiad-9x16.mp4 --preset talking_head --crf 20
bash $SKILL_DIR/scripts/kontrola-rolki.sh wywiad-9x16.mp4
bash $SKILL_DIR/scripts/rozmyte-tlo.sh prezentacja.mp4 prezentacja-9x16.mp4
```

`rolka.sh` dokłada `--conf 0.2`, ogranicza wątki, wypisuje liczbę klatek z obiektem i przełączeń oraz werdykt `sledzenie-ok`
albo `sledzenie-slabe` (kod 3). Parametry i dostrajanie: `references/parametry.md`; dalszy tok pracy nad rolką: `references/rolka-od-poczatku-do-konca.md`.

## Pułapki

- **Domyślne `--conf 0.30` gubi osoby** w szerokich ujęciach; kadr ucieka między ludzi. Zaczynaj od `0.2`, przy fałszywych
  wykryciach (plakaty, ekrany z ludźmi) podnieś do 0,3–0,4.
- **Podsumowanie rozstrzyga o jakości:** `frames_with_subject` zbliżone do `frames_processed`; mała liczba oznacza kadr prowadzony mapą uwagi.
- **Zawsze 1080×1920**, jeśli nie podasz `--output-width` i `--output-height`; do prób zmniejsz.
- **Cały film jest przetwarzany:** długi materiał tnij wcześniej `ffmpeg`, bo godzina to godziny CPU.
- **Slajdy i tekst na całą szerokość** śledzenie ucina; użyj rozmytego tła.
- Źródła w pełnym zakresie (`yuvj420p`, np. z obrazu JPEG) po przekodowaniu mogą zostać oznaczone jako `yuvj420p`; do dostawy `scale=out_range=tv,format=yuv420p`.

## Kiedy inny program

| Zadanie | Program |
|---|---|
| stały kadr środka bez śledzenia | `ffmpeg -vf crop=ih*9/16:ih` |
| napisy do rolki | `whisperx`, potem `ffmpeg` (`subtitles`) |
| maska konkretnego obiektu | `sam3` |
| usuwanie ciszy, cięcie | `auto-editor` |
| animowane napisy i plansze | `pycaps`, `hyperframes` |

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `references/parametry.md` | presety, wszystkie opcje z domyślnymi wartościami, dostrajanie wykrywania, ruchu i przełączania |
| `references/rolka-od-poczatku-do-konca.md` | wybór fragmentów, formaty 9:16, 4:5, 1:1, dzielony ekran, napisy, głośność, tytuł, sklejanie, wymagania platform |
| `references/diagnoza.md` | objaw → przyczyna → naprawa, lista kontrolna |
| `scripts/rolka.sh` | kadrowanie z oceną jakości śledzenia |
| `scripts/kontrola-rolki.sh` | kontrola techniczna wyniku |
| `scripts/film-testowy.sh` | poziomy film próbny z osobami |
| `scripts/rozmyte-tlo.sh` | pion z całego obrazu na rozmytym tle |

## Przepisy

### Opcje i presety programu

```bash przepis
verthor --help | grep -o -E -- '--(conf|preset|two-person-framing|lock-first-subject|save-debug-preview)' | sort -u | wc -l
verthor --help | grep -o 'talking_head,sports,pets,cars'
# oczekiwane: 5
# oczekiwane: talking_head,sports,pets,cars
```

### Kadr śledzący z oceną jakości

```bash przepis
# limit: 300
bash $SKILL_DIR/scripts/film-testowy.sh wej.mp4 2 480
bash $SKILL_DIR/scripts/rolka.sh wej.mp4 rolka.mp4 --output-width 360 --output-height 640 --crf 28
bash $SKILL_DIR/scripts/kontrola-rolki.sh rolka.mp4
# oczekiwane: 480,270
# oczekiwane: sledzenie-ok
# oczekiwane: rolka-ok
```

### Format 4:5 i podgląd diagnostyczny

```bash przepis
# limit: 300
bash $SKILL_DIR/scripts/film-testowy.sh wej.mp4 2 480 >/dev/null
bash $SKILL_DIR/scripts/rolka.sh wej.mp4 post.mp4 --output-width 360 --output-height 450 --crf 28 --save-debug-preview --debug-path debug.mp4
bash $SKILL_DIR/scripts/kontrola-rolki.sh post.mp4 4:5 | tail -1
ffprobe -v error -select_streams v:0 -show_entries stream=width,height -of csv=p=0 debug.mp4
# oczekiwane: wyjscie 360x450
# oczekiwane: rolka-ok
# oczekiwane: 360,450
```

### Drogi bez śledzenia: rozmyte tło, stały kadr i dzielony ekran

```bash przepis
bash $SKILL_DIR/scripts/film-testowy.sh wej.mp4 2 480 >/dev/null
bash $SKILL_DIR/scripts/rozmyte-tlo.sh wej.mp4 tlo.mp4 360 640
ffmpeg -nostdin -v error -y -i wej.mp4 -vf "crop=ih*9/16:ih,scale=out_range=tv,format=yuv420p" -c:v libx264 stala.mp4
ffmpeg -nostdin -v error -y -i wej.mp4 -filter_complex "[0]crop=ih*9/8:ih:0:0,scale=360:320[g];[0]crop=ih*9/8:ih:iw-ih*9/8:0,scale=360:320[d];[g][d]vstack,scale=out_range=tv,format=yuv420p" -c:v libx264 dzielony.mp4
for f in stala tlo dzielony; do ffprobe -v error -select_streams v:0 -show_entries stream=width,height -of csv=p=0 $f.mp4 | head -1; done
# oczekiwane: 152,270
# oczekiwane: 360,640
```

### Kontrola odrzuca zły format

```bash przepis
bash $SKILL_DIR/scripts/film-testowy.sh wej.mp4 2 480 >/dev/null
(bash $SKILL_DIR/scripts/kontrola-rolki.sh wej.mp4 2>&1 || true) | tail -2
(bash $SKILL_DIR/scripts/rolka.sh brak.mp4 x.mp4 2>&1 || true) | tail -1
# oczekiwane: rolka-niezgodna
# oczekiwane: brak pliku wejściowego
```

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `verthor` · danaco-id-1174 · plik `SKILL.md`
