---
name: pyav
description: "PyAV 18.1 (biblioteka av z własnymi bibliotekami FFmpeg, libavcodec 62) i polecenie pyav do sprawdzania wersji, kodeków i urządzeń: dekodowanie klatek wideo do numpy i próbek dźwięku w skrypcie Pythona bez podprocesu ffmpeg, seek i miniatury, resampling dźwięku do 16 kHz mono dla modeli mowy, kodowanie wideo i dźwięku z tablic, remux bez ponownego kodowania, graf filtrów. Używaj zawsze, gdy skrypt Pythona ma czytać lub zapisywać klatki i próbki albo gdy pytanie brzmi, czy PyAV obsługuje dany kodek, także bez słowa PyAV. Biblioteka działa w środowiskach python-animacja i python-mowa."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: polecenie pyav oraz biblioteka av w python-animacja i python-mowa (CPU); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1152
  program: pyav
  dziedzina: wideo
  plik: SKILL.md
  wersja-programu: "18.1.0"
---

# pyav — klatki i próbki w skrypcie Pythona

Polecenie `pyav` to narzędzie diagnostyczne biblioteki PyAV: wypisuje wersję, listę kodeków (`--codecs`), urządzeń sprzętowych
(`--hwdevices`, `--hwconfigs`) i nic nie robi z plikami. Pracę na plikach wykonuje biblioteka `av` w skrypcie Pythona, a
interpretery z tą biblioteką to `python-animacja` (z numpy i Pillow) oraz `python-mowa`. PyAV ma własne biblioteki FFmpeg,
niezależne od polecenia `ffmpeg` serwera: kodek lub filtr dostępny w jednym nie musi być w drugim.

## 1. Kiedy PyAV, a kiedy inny program

| Zadanie | Program |
|---|---|
| klatki lub próbki w pętli Pythona: analiza, miniatury, generowanie wideo, dźwięk do modelu | `pyav` (biblioteka `av`) |
| czy PyAV obsługuje kodek | `pyav --codecs` |
| konwersja, cięcie, filtry, napisy wypalane, AV1 z dostrajaniem | `ffmpeg` |
| parametry pliku z linii poleceń | `ffprobe` |
| montaż i analiza wideo sterowane kodem | `python-wideo` |
| sceny Manim i skrypty animacji | `python-animacja` |

## 2. Koncepcja przed skryptem

1. **Zdecyduj, czy potrzebujesz pętli Pythona.** Jeśli to jedna konwersja, `ffmpeg` jest prostszy. PyAV jest właściwy, gdy
   każda klatka lub partia próbek przechodzi przez własny kod.
2. **Wybierz miarę próbkowania:** wszystkie klatki (dekodowanie całości) albo kilka w wybranych sekundach (seek do klatki kluczowej i
   dekodowanie do żądanego czasu).
3. **Zaplanuj format danych:** `rgb24` dla obrazu, mono 16 kHz dla modeli mowy, wymiary parzyste i `yuv420p` przy zapisie.

Banały: dekodowanie całego filmu dla trzech miniatur, zapis bez opróżnienia kodera, dźwięk w złej częstotliwości do modelu mowy.

## 3. Przebieg pracy

1. Rozpoznanie pliku: `python-animacja $SKILL_DIR/scripts/info-pliku.py plik`.
2. Odczyt: klatki do numpy, seek i miniatury, dźwięk do 16 kHz (`references/odczyt-klatek-i-dzwieku.md`).
3. Zapis: kodowanie z tablic, remux, filtry (`references/kodowanie-remux-filtry.md`).
4. Kontrola wyniku: `ffprobe` albo `scripts/info-pliku.py` (kodek, wymiary, czas, liczba ścieżek).

## 4. Pułapki

- `pyav` bez opcji nic nie robi; z plikiem się nie dogada (są tylko `--version`, `--codecs`, `--hwdevices`, `--hwconfigs`).
- Lista kodeków dotyczy bibliotek PyAV, nie `ffmpeg`; brak `libaom-av1` i filtra `drawtext` (kompilacja bez freetype).
- Seek ląduje na klatce kluczowej przed czasem: dekoduj do `klatka.time >= sekunda`.
- Koder trzeba opróżnić (`strumien.encode()` bez argumentu), inaczej końcówka klipu przepada.
- Resampler dźwięku też opróżnij (`resample(None)`); modele mowy wymagają 16 kHz mono.
- Wymiary parzyste dla `yuv420p`; tablica audio ma kształt `(kanały, próbki)`.
- Remux z cięciem zaczyna się od klatki kluczowej; liczba klatek w nagłówku MKV po remuksie bywa 0.
- Sprzęt (cuda, qsv, amf) jest wkompilowany, ale serwer nie ma GPU: nie używaj.

## 5. Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `references/odczyt-klatek-i-dzwieku.md` | dekodowanie klatek, seek, miniatury, dźwięk 16 kHz, błędy otwarcia |
| `references/kodowanie-remux-filtry.md` | kodowanie z tablic, remux, graf filtrów, polecenie `pyav`, wybór PyAV albo ffmpeg |
| `scripts/info-pliku.py` | kontener, czas, ścieżki i liczba klatek pliku |
| `scripts/miniatury.py` | miniatury co N sekund przez seek |
| `scripts/audio-16k.py` | dźwięk z pliku do WAV 16 kHz mono |
| `scripts/koduj-wideo-dzwiek.py` | MP4 z klatek numpy i sinusa (H.264 i AAC) |
| `scripts/remux.py` | przepisanie strumieni do innego kontenera, opcjonalnie z przycięciem |

## 6. Przepisy

### Przepis 1: polecenie diagnostyczne

```bash przepis
pyav --version > wersja.txt
pyav --codecs > kodeki.txt
grep -o 'PyAV v18.1.0' wersja.txt
grep -q 'libsvtav1' kodeki.txt && echo koder-av1-jest
# oczekiwane: PyAV v18.1.0
# oczekiwane: koder-av1-jest
```

### Przepis 2: zapis wideo z dźwiękiem i odczyt parametrów

```bash przepis
python-animacja $SKILL_DIR/scripts/koduj-wideo-dzwiek.py wynik.mp4 2
python-animacja $SKILL_DIR/scripts/info-pliku.py wynik.mp4
# oczekiwane: wideo h264 320x180 yuv420p 25.000 kl./s klatek 50
# oczekiwane: dźwięk aac 48000 Hz
```

### Przepis 3: miniatury przez seek

```bash przepis
python-animacja $SKILL_DIR/scripts/koduj-wideo-dzwiek.py film.mp4 6 > /dev/null
python-animacja $SKILL_DIR/scripts/miniatury.py film.mp4 mini 2 160
ls mini
# oczekiwane: zapisano 3 miniatur
# oczekiwane: m-0002.png
```

### Przepis 4: remux do MKV bez kodowania

```bash przepis
python-animacja $SKILL_DIR/scripts/koduj-wideo-dzwiek.py film.mp4 4 > /dev/null
python-animacja $SKILL_DIR/scripts/remux.py film.mp4 film.mkv
python-animacja $SKILL_DIR/scripts/info-pliku.py film.mkv
# oczekiwane: kontener matroska,webm
# oczekiwane: wideo h264
```

### Przepis 5: dźwięk 16 kHz mono dla modeli mowy

```bash przepis
python-animacja $SKILL_DIR/scripts/koduj-wideo-dzwiek.py film.mp4 3 > /dev/null
python-animacja $SKILL_DIR/scripts/audio-16k.py film.mp4 mowa16.wav
python-animacja $SKILL_DIR/scripts/info-pliku.py mowa16.wav
# oczekiwane: zapisano mowa16.wav: 3.0
# oczekiwane: 16000 Hz
```

### Przepis 6: plik nieczytelny jest zgłaszany

```bash przepis
echo 'to nie jest film' > zly.mp4
python-animacja $SKILL_DIR/scripts/info-pliku.py zly.mp4 > komunikat.txt 2>&1 || echo "kod=$?"
cat komunikat.txt
# oczekiwane: kod=1
# oczekiwane: Invalid data found when processing input
```

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pyav` · danaco-id-1152 · plik `SKILL.md`
