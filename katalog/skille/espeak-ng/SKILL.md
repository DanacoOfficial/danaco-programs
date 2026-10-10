---
name: espeak-ng
description: "Syntezator formantowy eSpeak NG 1.52: robotyczna, natychmiastowa mowa w 142 głosach (także polski, 104 warianty barwy) do WAV, transkrypcja IPA i fonemy eSpeak, SSML i wejście fonemowe [[...]]. Używaj zawsze, gdy trzeba sprawdzić, jak lektor przeczyta liczby, kwoty, daty, skróty albo nazwy firm (Piper wymawia tymi samymi fonemami), zrobić zapis IPA słowa, szybki głos testowy, szkic czasów napisów albo komunikat do centrali telefonicznej. Nie na lektora dla klienta: naturalny głos daje piper albo python-lektor-*, fonemy całego pliku z separatorami – phonemize."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0494
  program: espeak-ng
  dziedzina: dzwiek
  plik: SKILL.md
  wersja-programu: "1.52.0"
---

# espeak-ng: szybka synteza mowy, IPA i kontrola wymowy

eSpeak NG generuje mowę z reguł języka, bez modelu AI i bez nagrań. Brzmi wyraźnie syntetycznie, ale
zdanie powstaje w około 0,01 s i kilku MB pamięci. Na serwerze to pakiet systemowy (`/usr/bin/espeak-ng`,
dane `/usr/lib/x86_64-linux-gnu/espeak-ng-data`), wersja 1.52.0.

Najważniejsze zastosowanie w Danaco: **Piper, lektor neuronowy, zamienia tekst na fonemy tą samą
biblioteką eSpeak NG 1.52**. `piper --debug` dla „Firma Danaco” pokazał `fˈirma danˈatsɔ`, identycznie
jak `espeak-ng -v pl --ipa`. Sprawdzenie i poprawienie wymowy w espeak-ng kosztuje ułamek sekundy,
zanim uruchomisz droższego lektora.

## Kiedy espeak-ng, a kiedy inny program

| Zadanie | Program |
|---|---|
| jak zostanie przeczytana kwota, data, skrót, nazwa | `espeak-ng --ipa` (ten skill) |
| robotyczny głos testowy, szkic czasów napisów, komunikat IVR | `espeak-ng` |
| fonemy całego pliku z separatorami głosek i słów, dane treningowe TTS | `phonemize` |
| naturalny lektor po polsku, szybko | `piper` |
| lektor dla klienta, klon głosu, głos z opisu | `python-lektor-voxcpm`, `python-lektor-chatterbox`, `lektor-audio8` |
| rozpoznawanie mowy (odwrotny kierunek) | `parakeet`, `whisperx` |

Głos `mb-pl1` (MBROLA) nie działa: `Cannot find MBROLA voice file 'pl1'`, na serwerze nie ma programu
`mbrola`. Używaj `-v pl` albo wariantów `pl+f3`, `pl+Andrea`.

## Najważniejsze opcje

| Opcja | Działanie |
|---|---|
| `-v GŁOS[+WARIANT]` | `pl`, `en-us`, `pl+f3` (żeński), `pl+klatt`; lista `--voices`, `--voices=pl`, `--voices=variant` |
| `-w PLIK.wav`, `--stdout` | zapis WAV do pliku albo na stdout; bez nich program próbuje grać na karcie dźwiękowej |
| `-q` z `--ipa`, `-x`, `-X` | tylko analiza: IPA, fonemy eSpeak, fonemy ze śladem reguł |
| `-s N`, `-p N`, `-a N`, `-g N` | tempo (słów/min, 175), wysokość (0–99), amplituda (0–200), przerwa między słowami (×10 ms) |
| `-z` | bez końcowej pauzy po zdaniu (sklejanie komunikatów) |
| `-m` | SSML: `<break>`, `<prosody>`, `<emphasis>`, `<say-as interpret-as="characters">` |
| `-f PLIK`, `--stdin` | tekst z pliku albo stdin |
| `--split=N` | podział długiego nagrania na pliki co około N minut |
| `--punct`, `-k N` | wymawianie interpunkcji, sygnalizacja wielkich liter |
| `-D` | tryb deterministyczny (powtarzalny wynik) |

Wynik: WAV `pcm_s16le`, 22 050 Hz, mono.

## Przepisy

**Wymowa w IPA bez nagrywania**

```bash przepis
espeak-ng -v pl -q --ipa "Dzień dobry"
espeak-ng -v pl -q -x "Danaco"
# oczekiwane: dʑˈɛɲ dˈɔbrɨ
# oczekiwane: dan'atsO
```

**Nagranie robocze do pliku WAV**

```bash przepis
espeak-ng -v pl -s 160 -w test.wav "Dzień dobry, to jest test syntezy mowy po polsku."
ffprobe -v error -show_entries stream=codec_name,sample_rate,channels -of csv=p=0 test.wav
# oczekiwane: pcm_s16le,22050,1
```

**Poprawienie wymowy nazwy: przepisanie albo fonemy w `[[…]]`**

```bash przepis
espeak-ng -v pl -q --ipa "Firma Danaco"
espeak-ng -v pl -q --ipa "Firma [[dan'ako]] Nexus"
# oczekiwane: fˈirma danˈatsɔ
# oczekiwane: fˈirma danˈako nˈɛksus
```

Najprościej zmienić zapis w tekście dla lektora („Danako”). Wejście `[[…]]` rozumie tylko espeak-ng;
Piper czyta zwykły tekst, więc dla niego zostaje przepisanie.

**SSML: pauza i literowanie**

```bash przepis
cat > ssml.xml <<'E'
<speak>Zwykły tekst. <break time="800ms"/> Po pauzie. <say-as interpret-as="characters">AGH</say-as></speak>
E
espeak-ng -v pl -m -f ssml.xml -w ssml.wav
ffprobe -v error -show_entries format=duration -of csv=p=0 ssml.wav | cut -c1-1
# oczekiwane: 3
```

Bez `-m` znaczniki zostałyby przeczytane jako tekst.

**Potok do MP3 bez pliku pośredniego, bez końcowej pauzy**

```bash przepis
espeak-ng -v pl+f3 -z --stdout "Dzień dobry, połączenie jest nagrywane." \
  | ffmpeg -v error -y -i - -c:a libmp3lame -b:a 64k komunikat.mp3
ffprobe -v error -show_entries stream=codec_name -of csv=p=0 komunikat.mp3
# oczekiwane: mp3
```

**Szkic napisów SRT z czasów wymowy**

```bash przepis
printf 'Witamy w materiale.\nPokażemy trzy zasady.\n' > napisy.txt
bash "$SKILL_DIR/scripts/szkic-srt.sh" napisy.txt 147 > szkic.srt
grep -c -- '-->' szkic.srt
# oczekiwane: 2
```

Tempo `-s 147` przybliża długość nagrania Pipera z głosem gosia (suma trzech linii 7,35 s wobec 7,44 s
przy `-s 145`), więc szkic nadaje się do planowania montażu. Ostateczne czasy wyznacz na nagraniu
lektora (`parakeet` albo `whisperx` z czasami słów).

## Ilustracje (bez uruchamiania w teście)

```bash
espeak-ng -v pl --split=1 -w seg.wav -f dlugi.txt          # seg_01.wav, seg_02.wav … co około minutę
espeak-ng -v pl+f3 -z --stdout "Tekst." | ffmpeg -v error -y -i - -ar 8000 -ac 1 -c:a pcm_mulaw ivr.wav
espeak-ng --voices=variant | awk 'NR>1{print $3}' | sort | uniq -c   # 104 warianty barwy
```

## Pułapki

- `--stdout` zapisuje w nagłówku WAV rozmiary zastępcze (RIFF `0x7ffff024`), bo program nie zna długości
  z góry. Moduł `wave` Pythona poda wtedy godziny zamiast sekund; ffmpeg i ffprobe liczą z rozmiaru
  pliku poprawnie. Długość licz z liczby bajtów albo zapisuj przez `-w`.
- Kwoty, daty, numery telefonów i skróty czyta dosłownie („zet eł”, „zero dziewięć”, „milionów”).
  Zapisz je słownie albo w formie czytanej poprawnie — tabela i reguły zamian w
  `references/wymowa-i-normalizacja.md`.
- Tekst `Cena: 12,50 zł` daje IPA w dwóch wierszach: dwukropek i przecinek kończą frazę. W skryptach
  łącz wynik (`tr '\n' ' '`).
- `--compile=pl` nie zadziała: na serwerze nie ma plików źródłowych słownika. Wymowę poprawiaj w tekście.
- Skrypty liczące czasy w `awk` i `printf` uruchamiaj z `LC_ALL=C`, bo polska lokalizacja daje przecinek
  dziesiętny.
- Rzeczywiste tempo to około 0,85–0,9 wartości `-s` (100 powtórzeń „słowo”: `-s 175` → 156 słów/min).

## Wydajność

Zdanie w około 0,01 s przy 7,5 MB pamięci (Piper: 0,6 s i 239 MB na to samo zdanie). 100 komunikatów
powstaje sekwencyjnie w około 1 s, więc ani `nice`, ani równoległość nie są potrzebne. WAV 22 kHz
mono zajmuje około 44 KB na sekundę — długie teksty dziel `--split` albo koduj od razu do MP3.

## Pliki paczki

- `references/wymowa-i-normalizacja.md` — czytaj przy przygotowaniu tekstu dla lektora: tabela wymowy
  liczb, dat, skrótów i nazw, bezpieczne reguły zamian `sed`, słownik wymowy, wejście `[[…]]`.
- `scripts/szkic-srt.sh` — uruchom, gdy potrzebny jest szkic napisów SRT z czasów wymowy przed nagraniem
  lektora (`bash "$SKILL_DIR/scripts/szkic-srt.sh" TEKST.txt [TEMPO]`).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `espeak-ng` · danaco-id-0494 · plik `SKILL.md`
