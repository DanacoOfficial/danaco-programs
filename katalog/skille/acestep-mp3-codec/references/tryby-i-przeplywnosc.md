---
skill: acestep-mp3-codec
danaco-id: danaco-id-0479
program: acestep-mp3-codec
plik: references/tryby-i-przeplywnosc.md
temat: "Tryby kodowania i dekodowania acestep-mp3-codec: wybór trybu po rozszerzeniu pliku wyjściowego, przepływność -b, format WAV --format, częstotliwość próbkowania"
---

# Tryby i przepływność acestep-mp3-codec

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy nie wiesz, dlaczego polecenie zakodowało zamiast zdekodować (albo odwrotnie), dobierasz
przepływność MP3, wybierasz głębię bitową WAV albo sprawdzasz, jaką częstotliwość próbkowania będzie miał wynik.

## Spis treści

1. Czym jest acestep-mp3-codec
2. Wybór trybu po rozszerzeniu
3. Kodowanie WAV do MP3
4. Dekodowanie MP3 do WAV
5. Częstotliwość próbkowania
6. Pomiary
7. Kontrola wyniku
8. Typowe błędy

## 1. Czym jest acestep-mp3-codec

Polecenie `acestep-mp3-codec` to koder i dekoder MP3 z zestawu ACE-Step C++. Zamienia WAV na MP3 z wybraną
przepływnością albo MP3 na WAV 16, 24 lub 32-bit. Nie wymaga ffmpeg i działa w milisekundach, bo jest tym samym
koderem, którego `acestep-ace-synth` używa do zapisu MP3.

## 2. Wybór trybu po rozszerzeniu

Tryb wynika wyłącznie z rozszerzenia pliku podanego w `-o`:

| Rozszerzenie wyjścia | Działanie |
|---|---|
| `.mp3` | kodowanie WAV do MP3 |
| `.wav` | dekodowanie MP3 do WAV |

Literówka w rozszerzeniu uruchamia nie ten tryb. Plik wejściowy podajesz opcją `-i`. Przed pracą sprawdź rozszerzenie
wyjścia, a po pracy rozmiar i parametry wyniku.

## 3. Kodowanie WAV do MP3

```
acestep-mp3-codec -i piosenka.wav -o piosenka.mp3 -b 192
```

Opcja `-b` ustawia przepływność w kb/s; domyślnie 128. Wyższa przepływność daje większy plik i lepszą jakość.
Polecenie nie zapisuje znaczników ID3 (tytuł, wykonawca), więc plik z polskimi znacznikami przygotuj programem `lame`
(`lame --id3v2-utf16`).

## 4. Dekodowanie MP3 do WAV

```
acestep-mp3-codec -i piosenka.mp3 -o piosenka.wav --format wav16
```

Opcja `--format` wybiera głębię bitową WAV (16, 24 lub 32-bit według wpisu rejestru). Wartość `wav16` potwierdzono
w praktyce; do miksu z materiałem 24-bit użyj wartości dla 24 bitów. Przy dekodowaniu bez `--format` powstaje WAV
w domyślnej głębi polecenia.

## 5. Częstotliwość próbkowania

Dekodowanie zachowuje częstotliwość źródła: MP3 44,1 kHz daje WAV 44,1 kHz, a MP3 z ACE-Step (48 kHz) daje WAV
48 kHz. Do przesamplowania (na przykład do 48 kHz) użyj osobno `sox`. Polecenie samo nie zmienia częstotliwości.

## 6. Pomiary

| Operacja | Wynik |
|---|---|
| WAV 44,1 kHz 16-bit do MP3 192 kb/s i z powrotem do WAV | oba kierunki w ułamku sekundy, WAV 44,1 kHz 16-bit |
| MP3 z ACE-Step (15,2 s, 48 kHz) do WAV 16-bit | 0,02 s |
| kodowanie MP3 wewnątrz `acestep-ace-synth` | ok. 30 razy szybciej niż czas rzeczywisty |

## 7. Kontrola wyniku

1. Plik wynikowy istnieje i nie jest pusty.
2. Rozszerzenie wyniku odpowiada zamierzonemu kierunkowi.
3. Częstotliwość i liczba kanałów zgadzają się ze źródłem (`scripts/parametry-audio.sh`).
4. Dla MP3 przepływność jest zgodna z zamówieniem (rozmiar rośnie z `-b`).
5. Wynik zapisano w katalogu projektu lub w `$TMPDIR`.

## 8. Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| zamiast WAV powstał MP3 | rozszerzenie `.mp3` w `-o` | zmień na `.wav` |
| brak tytułu i wykonawcy w MP3 | polecenie nie zapisuje ID3 | `lame --id3v2-utf16` |
| zła częstotliwość w miksie | dekodowanie zachowuje źródło | `sox` do przesamplowania |
| bardzo duży WAV | 32-bit | użyj `wav16` lub 24 bity |
| nadpisany plik | ta sama nazwa wyjścia | nowa nazwa w `-o` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `acestep-mp3-codec` · danaco-id-0479 · plik `references/tryby-i-przeplywnosc.md`
