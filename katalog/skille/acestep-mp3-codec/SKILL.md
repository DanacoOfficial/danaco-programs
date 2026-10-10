---
name: acestep-mp3-codec
description: "acestep-mp3-codec (zestaw ACE-Step C++): koder i dekoder MP3 bez ffmpeg — WAV do MP3 ze stałą przepływnością (-b, domyślnie 128 kb/s) albo MP3 do WAV 16, 24 lub 32-bit (--format); kierunek wynika z rozszerzenia pliku wyjściowego, praca w ułamku sekundy. Ten sam koder zapisuje MP3 z acestep-ace-synth. Używaj, gdy trzeba szybko zamienić WAV na MP3 albo MP3 z wygenerowanej muzyki na WAV do miksu, bez znaczników i filtrów. MP3 ze znacznikami ID3 i VBR robi lame, konwersje z filtrami i przesamplowaniem ffmpeg i sox, a archiwum bez straty flac."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0479
  program: acestep-mp3-codec
  dziedzina: dzwiek
  plik: SKILL.md
  wersja-programu: "acestep.cpp b7ba6d9"
---

# acestep-mp3-codec

Mały koder i dekoder MP3 z zestawu ACE-Step C++. Kierunek pracy wynika wyłącznie z rozszerzenia pliku
podanego w `-o`: `.mp3` koduje, `.wav` dekoduje. Nie zapisuje znaczników, nie filtruje i nie zmienia
częstotliwości próbkowania — do tego są `lame`, `ffmpeg` i `sox`.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `acestep-mp3-codec` → `bin/acestep-mp3-codec` (acestep.cpp b7ba6d9) |
| modele | niepotrzebne |
| opcje | `-i`, `-o`, `-b KBPS` (domyślnie 128), `--format` z wartością `wav16` (domyślnie), `wav24` albo `wav32` |

Kiedy co innego: MP3 z polskimi znacznikami ID3 i VBR — `lame`; wiele formatów, filtry — `ffmpeg`;
przesamplowanie — `sox`; Opus i Ogg do sieci — `opusenc`, `oggenc`; archiwum — `flac`; neuronowa
kompresja latentem ACE-Step — `acestep-neural-codec`.

## Przepisy

### Pomoc i opcje

```bash przepis
acestep-mp3-codec --help > pomoc.txt 2>&1 || true
grep -o -E 'Bitrate|--format' pomoc.txt | sort -u
# oczekiwane: Bitrate
```

### WAV do MP3 i z powrotem

```bash przepis
sox -n -r 44100 -c 2 -b 16 ton.wav synth 3 sine 440 vol 0.5
bash "$SKILL_DIR/scripts/obieg-mp3.sh" ton.wav wyniki 192
bash "$SKILL_DIR/scripts/parametry-audio.sh" wyniki/ton-z-mp3.wav | grep -E 'sample_rate|channels'
# oczekiwane: mp3:
# oczekiwane: sample_rate=44100
# oczekiwane: channels=2
```

`obieg-mp3.sh` koduje WAV do MP3 z podaną przepływnością, dekoduje z powrotem i wypisuje rozmiary;
odmawia nadpisania istniejących plików. Dekodowanie zachowuje częstotliwość źródła.

### Przepływność a rozmiar

```bash przepis
sox -n -r 44100 -c 2 -b 16 ton.wav synth 5 pinknoise vol 0.3
acestep-mp3-codec -i ton.wav -o b96.mp3 -b 96 > /dev/null 2>&1
acestep-mp3-codec -i ton.wav -o b256.mp3 -b 256 > /dev/null 2>&1
test "$(wc -c < b256.mp3)" -gt "$(wc -c < b96.mp3)" && echo "256 kb/s większy niż 96 kb/s"
# oczekiwane: 256 kb/s większy niż 96 kb/s
```

### Głębia bitowa przy dekodowaniu

```bash przepis
sox -n -r 48000 -c 2 -b 16 ton.wav synth 2 sine 330 vol 0.5
acestep-mp3-codec -i ton.wav -o ton.mp3 > /dev/null 2>&1
acestep-mp3-codec -i ton.mp3 -o ton16.wav --format wav16 > /dev/null 2>&1
bash "$SKILL_DIR/scripts/parametry-audio.sh" ton16.wav | grep -E 'sample_rate|bits_per_sample'
# oczekiwane: sample_rate=48000
# oczekiwane: bits_per_sample=16
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| powstał MP3 zamiast WAV | rozszerzenie `.mp3` w `-o` | rozszerzenie wyznacza kierunek |
| brak tytułu i wykonawcy | polecenie nie zapisuje ID3 | `lame --id3v2-utf16` |
| zła częstotliwość w miksie | dekodowanie zachowuje źródło | `sox … rate 48000` |
| nadpisany plik | ta sama nazwa wyjścia | nowa nazwa w `-o`; skrypt paczki odmawia nadpisania |

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/obieg-mp3.sh` | kodowanie WAV do MP3 i powrót do WAV z kontrolą nadpisania i rozmiarami |
| `scripts/parametry-audio.sh` | kontrola wyniku: kodek, częstotliwość, kanały, głębia, czas, rozmiar |
| `references/tryby-i-przeplywnosc.md` | kierunek pracy, przepływność, głębia WAV, częstotliwość, pomiary |
| `references/ograniczenia-i-alternatywy.md` | czego polecenie nie robi i kiedy wybrać `lame`, `ffmpeg`, `sox`, `flac` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `acestep-mp3-codec` · danaco-id-0479 · plik `SKILL.md`
