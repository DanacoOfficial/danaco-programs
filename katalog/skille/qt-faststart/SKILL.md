---
name: qt-faststart
description: "qt-faststart: przenosi indeks moov na początek pliku MP4 lub MOV bez ponownego kodowania, dzięki czemu film w przeglądarce i na telefonie startuje przed pobraniem całości (fast start). Na serwerze to nakładka na ffmpeg -map 0 -c copy -movflags +faststart, bo FFmpeg 9 nie ma osobnej binarki. Używaj zawsze, gdy gotowy MP4 lub MOV na stronę, do poczty albo do streamingu progresywnego długo startuje, gdy odtwarzacz czeka na pobranie całego pliku, albo gdy trzeba sprawdzić, czy plik ma fast start, także bez nazwy programu."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie qt-faststart (nakładka na ffmpeg 9.0.2); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1165
  program: qt-faststart
  dziedzina: wideo
  plik: SKILL.md
  wersja-programu: "nakładka na ffmpeg 9.0.2"
---

# qt-faststart — fast start dla MP4 i MOV

Plik MP4 zapisany w jednym przebiegu ma indeks `moov` (spis klatek i czasów) na końcu, za danymi `mdat`. Przeglądarka nie
zacznie odtwarzać, dopóki nie pobierze końca pliku. `qt-faststart WEJŚCIE WYJŚCIE` przepisuje kontener z `moov` na początku:
bez ponownego kodowania, więc w ułamku sekundy i bez straty jakości. To nakładka
(`/danaco-nexus/danaco-programs/bin/qt-faststart`) na `ffmpeg -hide_banner -loglevel error -y -i WEJŚCIE -map 0 -c copy
-movflags +faststart WYJŚCIE`.

## 1. Kiedy qt-faststart, a kiedy inny program

| Zadanie | Program |
|---|---|
| fast start dla pliku, który już istnieje | `qt-faststart` |
| nowe kodowanie do sieci | `ffmpeg` z `-movflags +faststart` w tym samym poleceniu |
| fragmentacja (fMP4), DASH, HLS, ścieżki napisów w MP4 | `MP4Box` |
| sprawdzenie parametrów pliku | `ffprobe` |

## 2. Przebieg pracy

1. Sprawdź stan: `python3 $SKILL_DIR/scripts/kolejnosc-atomow.py film.mp4` (`fast start: nie`, gdy `moov` stoi po `mdat`).
2. Przepisz do **innego** pliku: `qt-faststart film.mp4 film-web.mp4`.
3. Sprawdź wynik tym samym skryptem (`kolejność: ftyp moov free mdat`, `fast start: tak`) i `ffprobe` (czas, ścieżki).
4. Opublikuj `film-web.mp4`; oryginał zostaw. W nowym kodowaniu dodawaj `-movflags +faststart` od razu.

## 3. Pułapki

- Dokładnie dwa argumenty, inaczej wypisuje `uzycie: qt-faststart WEJSCIE.mp4 WYJSCIE.mp4` i kończy się kodem 2.
- Wejście i wyjście muszą być różnymi plikami: ten sam plik daje `Output … same as Input` i kod 234.
- Wyjście jest nadpisywane bez pytania (`-y`).
- Błąd ffmpeg (np. brak pliku, kod 254) stoi w komunikacie; sukces rozpoznaj po istnieniu pliku i kolejności atomów.
- Plik, który już ma fast start, przepisuje się bez zmian (wynik identyczny co do rozmiaru).
- Kopiuje wszystkie strumienie (`-map 0`) bez zmian: nie naprawia ani nie konwertuje kodeków.

## 4. Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/kolejnosc-atomow.py` | gdy trzeba sprawdzić kolejność atomów pliku przed i po przepisaniu (kod 0 = fast start) |

## 5. Przepisy

### Przepis 1: użycie bez argumentów

```bash przepis
qt-faststart > komunikat.txt 2>&1 || echo "kod=$?"
cat komunikat.txt
# oczekiwane: uzycie: qt-faststart WEJSCIE.mp4 WYJSCIE.mp4
# oczekiwane: kod=2
```

### Przepis 2: przeniesienie moov na początek

```bash przepis
ffmpeg -nostdin -v error -y -f lavfi -i testsrc2=s=320x180:r=25:d=3 -f lavfi -i sine=d=3 -c:v libx264 -pix_fmt yuv420p -c:a aac -shortest zwykly.mp4
python3 $SKILL_DIR/scripts/kolejnosc-atomow.py zwykly.mp4 || echo "kod=$?"
qt-faststart zwykly.mp4 szybki.mp4
python3 $SKILL_DIR/scripts/kolejnosc-atomow.py szybki.mp4
# oczekiwane: kolejność: ftyp free mdat moov
# oczekiwane: kod=1
# oczekiwane: kolejność: ftyp moov free mdat
# oczekiwane: fast start: tak
```

### Przepis 3: ten sam plik jako wejście i wyjście jest odrzucany

```bash przepis
ffmpeg -nostdin -v error -y -f lavfi -i testsrc2=s=160x90:r=25:d=1 -c:v libx264 -pix_fmt yuv420p maly.mp4
qt-faststart maly.mp4 maly.mp4 > komunikat.txt 2>&1 || echo "kod=$?"
cat komunikat.txt
# oczekiwane: same as Input
# oczekiwane: kod=234
```

### Przepis 4: fast start od razu przy kodowaniu

```bash przepis
ffmpeg -nostdin -v error -y -f lavfi -i testsrc2=s=320x180:r=25:d=2 -c:v libx264 -pix_fmt yuv420p -movflags +faststart od-razu.mp4
python3 $SKILL_DIR/scripts/kolejnosc-atomow.py od-razu.mp4
# oczekiwane: fast start: tak
```

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `qt-faststart` · danaco-id-1165 · plik `SKILL.md`
