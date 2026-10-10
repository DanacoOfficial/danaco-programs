---
name: piper
description: "Najszybszy lokalny lektor po polsku na CPU (Piper 1.2, modele VITS w ONNX, fonemy eSpeak NG): pięć głosów (gosia, darkman, mc_speech, bass, mls_6892), zdanie w ułamku sekundy, WAV albo surowe PCM do MP3 i Opus, wsad wielu komunikatów jednym procesem, powtarzalny wynik i piper_phonemize do kontroli wymowy. Używaj zawsze przy zleceniach: przeczytaj tekst na głos po polsku, komunikaty głosowe do aplikacji albo IVR, robocza ścieżka lektora do montażu, setki zdań naraz, próbka mowy do testu transkrypcji. Brzmienie czytelne, ale mniej naturalne niż python-lektor-voxcpm, lektor-audio8 czy python-lektor-chatterbox; bez klonowania głosu."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0518
  program: piper
  dziedzina: dzwiek
  plik: SKILL.md
  wersja-programu: "1.2.0"
---

# piper: szybka synteza mowy po polsku

Piper zamienia tekst na fonemy (biblioteka eSpeak NG 1.52 w katalogu programu) i generuje dźwięk
modelem VITS w ONNX Runtime 1.14.1. Działa lokalnie na CPU, bez sieci. Program z bibliotekami leży
w `/danaco-nexus/danaco-programs/dzwiek/lektor/piper/program/` (w `bin/` są dowiązania `piper`
i `piper_phonemize`), modele w `/danaco-nexus/danaco-programs/modele/piper/`. `piper --version` nie
istnieje; wersję 1.2.0 podaje biblioteka `libpiper_phonemize.so.1.2.0`.

## Kiedy piper, a kiedy inny program

| Zadanie | Program |
|---|---|
| szybki lektor po polsku, komunikaty, szkic do montażu, próbki do testów | `piper` (ten skill) |
| naturalny lektor dla klienta, 44–48 kHz | `lektor-audio8`, `python-lektor-voxcpm` |
| klon głosu z próbki | `python-lektor-chatterbox`, `lektor-moss-nano`, `python-lektor-voxcpm` |
| szybkie lektory ONNX w Pythonie (Supertonic 3, 10 głosów, 31 języków) | `python-lektor-lekkie` |
| wymowa i IPA bez dźwięku | `piper_phonemize`, `espeak-ng --ipa` |
| zmiana barwy gotowego nagrania | `python-glos-konwersja` |
| transkrypcja i kontrola, czy lektor przeczytał tekst | `parakeet`, `whisperx` |

## Głosy

Skróty w `/danaco-nexus/danaco-programs/modele/piper/`: `pl_PL-gosia-medium.onnx` (żeński),
`pl_PL-darkman-medium.onnx`, `pl_PL-mc_speech-medium.onnx` (męskie), wszystkie 22 050 Hz. Głosy
`bass` (high, wyższa jakość, około 3 razy wolniejszy) i `mls_6892` (low, 16 000 Hz) leżą tylko w
`modele/piper/wszystkie-pl/pl/pl_PL/<głos>/<jakość>/`. Tabela głosów z parametrami i próbkami:
`references/glosy-i-produkcja.md`.

## Opcje (z `piper --help`)

| Opcja | Działanie |
|---|---|
| `-m PLIK` | model `.onnx` (wymagany); konfiguracja `-c`, domyślnie model + `.json` |
| `-f PLIK` | plik WAV (`-` = WAV na stdout) |
| `-d KATALOG` | katalog wyników; nazwy ze znacznika czasu albo z `output_file` w JSON |
| `--output_raw` | surowe PCM s16le mono na stdout, w trakcie generowania |
| `--length_scale N` | długość głosek: większa = wolniej (1,0) |
| `--sentence_silence N` | cisza po każdym zdaniu w sekundach (0,2), także po ostatnim |
| `--noise_scale N`, `--noise_w N` | zmienność generatora (0,667 / 0,8); 0 i 0 = wynik bit w bit powtarzalny |
| `--json-input` | stdin to wiersze JSON: `text`, opcjonalnie `output_file` |
| `--debug`, `-q` | fonemy i współczynnik czasu rzeczywistego / bez komunikatów |

## Przepisy

Zmienna `M` wskazuje katalog modeli. Piper wypisuje nazwę zapisanego pliku na stdout także z `-q`,
dlatego w przepisach stdout idzie do `/dev/null`.

**Pierwsze nagranie i jego parametry**

```bash przepis
M=/danaco-nexus/danaco-programs/modele/piper
echo 'Dzień dobry, zapraszamy do biura w Warszawie.' | piper -q -m $M/pl_PL-gosia-medium.onnx -f gosia.wav >/dev/null
ffprobe -v error -show_entries stream=sample_rate,channels -of csv=p=0 gosia.wav
# oczekiwane: 22050,1
```

**Wiele komunikatów jednym procesem (`--json-input`)**

```bash przepis
M=/danaco-nexus/danaco-programs/modele/piper
printf '%s\n' '{"text": "Komunikat pierwszy.", "output_file": "k1.wav"}' \
  '{"text": "Komunikat drugi, trochę dłuższy.", "output_file": "k2.wav"}' > wsad.jsonl
piper -q -m $M/pl_PL-darkman-medium.onnx --json-input < wsad.jsonl >/dev/null
ls k1.wav k2.wav | wc -l
# oczekiwane: 2
```

Model ładuje się raz. `output_file` liczy się od katalogu bieżącego. JSONL z tekstu klienta generuj
skryptem (`json.dumps(…, ensure_ascii=False)`), żeby cudzysłowy i polskie znaki były poprawne.

**Surowe PCM do Opus bez pliku pośredniego**

```bash przepis
M=/danaco-nexus/danaco-programs/modele/piper
echo 'Test potoku do Opus.' | piper -q -m $M/pl_PL-gosia-medium.onnx --output_raw 2>/dev/null \
  | ffmpeg -v error -y -f s16le -ar 22050 -ac 1 -i - -c:a libopus -b:a 32k lektor.opus
ffprobe -v error -show_entries stream=codec_name -of csv=p=0 lektor.opus
# oczekiwane: opus
```

`-ar` musi równać się próbkowaniu modelu (`mls_6892`: 16000). Przy błędnym `-ar 44100` ffmpeg nie
zgłasza błędu, a nagranie jest dwa razy szybsze i wyższe — sprawdzaj `audio.sample_rate` w `.onnx.json`.

**Powtarzalny wynik do testów**

```bash przepis
M=/danaco-nexus/danaco-programs/modele/piper
for i in 1 2; do echo 'Powtarzalność syntezy.' | piper -q -m $M/pl_PL-gosia-medium.onnx --noise_scale 0 --noise_w 0 -f n$i.wav >/dev/null; done
cmp n1.wav n2.wav && echo identyczne
# oczekiwane: identyczne
```

Domyślnie każde wywołanie daje nieco inny sygnał. Z zerowym szumem pliki są identyczne co do bajtu
(testy regresji, pamięć podręczna komunikatów) kosztem odrobinę płaskiej intonacji.

**Jak zostanie wymówione: `piper --debug` i `piper_phonemize`**

```bash przepis
M=/danaco-nexus/danaco-programs/modele/piper
echo 'Firma Danaco' | piper --debug -m $M/pl_PL-gosia-medium.onnx -f d.wav 2>&1 | grep -o 'ids: .*'
echo 'Kwota 12,50 zł.' | piper_phonemize -l pl --espeak_data /danaco-nexus/danaco-programs/dzwiek/lektor/piper/program/espeak-ng-data | grep -c phoneme_ids
# oczekiwane: ids: fˈirma danˈatsɔ
# oczekiwane: 1
```

„Danaco” zostałoby przeczytane z polskim „c” (`danˈatsɔ`). Popraw zapis w tekście („Danako”), bo
Piper czyta zwykły tekst. Kwoty, daty i numery telefonów zapisuj słownie („dwanaście złotych
pięćdziesiąt groszy”). `piper_phonemize` wymaga `-l pl` i `--espeak_data`; wypisuje JSON na wiersz.

**Napisy SRT zsynchronizowane co do zdania**

```bash przepis
M=/danaco-nexus/danaco-programs/modele/piper
printf '%s\n' '{"text": "Witamy w biurze.", "output_file": "z1.wav"}' \
  '{"text": "Zadzwoń i umów konsultację.", "output_file": "z2.wav"}' > zdania.jsonl
piper -q -m $M/pl_PL-gosia-medium.onnx --json-input < zdania.jsonl >/dev/null
python3 "$SKILL_DIR/scripts/srt-z-wsadu.py" zdania.jsonl lektor.wav > lektor.srt
grep -c -- '-->' lektor.srt
# oczekiwane: 2
```

Skrypt skleja pliki zdań w `lektor.wav` i liczy czasy plansz z rzeczywistej długości każdego pliku.

## Ilustracje (bez uruchamiania w teście)

```bash
echo "$T" | piper -q -m $M/pl_PL-gosia-medium.onnx --length_scale 1.2 --sentence_silence 0.5 -f wolno.wav
taskset -c 0-3 piper -q -m $M/pl_PL-gosia-medium.onnx -f dlugi.wav < dlugi.txt     # długi tekst na 4 rdzeniach
```

## Pułapki

- Zła ścieżka `-m` albo brak `.onnx.json` kończy się wyjątkiem C++ i kodem 134 (`Model file doesn't
  exist`, `Model config doesn't exist`).
- Zupełnie puste wejście (`printf ''`) nie tworzy pliku; sam znak nowej linii daje 0,2 s ciszy.
  W skryptach sprawdzaj długość wyniku (`ffprobe`).
- `-d` bez `output_file` nadaje plikom nazwy ze znacznika czasu w nanosekundach.
- `--length_scale` nie zmienia ciszy między zdaniami; trzy zdania przy 0,8 / 1,0 / 1,2 trwały
  4,64 / 5,31 / 5,94 s.
- `--sentence_silence` dodaje ciszę także po ostatnim zdaniu — przy sklejaniu ustaw 0.
- Przed oddaniem nagrania sprawdź treść transkrypcją (`parakeet nagranie.wav`): 88 słów przeczytanych
  głosem gosia rozpoznało się 10.10.2026 z 2–4 błędami słów, głównie w końcówkach.

## Wydajność

Zdanie (3 s mowy) powstaje w 0,6 s łącznie ze startem; współczynnik czasu rzeczywistego około 0,08
(gosia), 0,24 (bass-high). Szczegóły pomiarów, ograniczanie rdzeni, spot z muzyką i normalizacja
głośności: `references/glosy-i-produkcja.md`.

## Pliki paczki

- `references/glosy-i-produkcja.md` — czytaj przy wyborze głosu, długich nagraniach, montażu z muzyką,
  wyrównaniu głośności LUFS i diagnozie błędów.
- `scripts/srt-z-wsadu.py` — uruchom, gdy lektor ma mieć napisy SRT co do zdania: skleja pliki z wsadu
  `--json-input` i wypisuje SRT.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `piper` · danaco-id-0518 · plik `SKILL.md`
