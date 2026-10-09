---
name: piper
description: "Piper 1.2 (C++, ONNX Runtime, espeak-ng) na serwerze Danaco — najszybsza lokalna synteza mowy po polsku na CPU, bez sieci: pięć głosów (gosia, darkman, mc_speech — medium 22 kHz; bass — high; mls_6892 — low 16 kHz), tempo (--length_scale), przerwy między zdaniami, wynik WAV, surowe PCM do ffmpeg (MP3, Opus), wsad wielu komunikatów (--json-input), powtarzalny wynik (noise 0) oraz piper_phonemize do sprawdzania wymowy liczb, dat i skrótów. Brzmienie czytelne, mniej naturalne niż python-lektor-*, bez klonowania głosu. Sięgaj po ten skill przy „lektor po polsku szybko”, „przeczytaj ten tekst na głos do pliku WAV/MP3”, „komunikaty głosowe do aplikacji albo IVR”, „robocza ścieżka lektora do montażu”, „jak piper wymówi tę kwotę albo datę”."
---

# Piper 1.2 — szybka synteza mowy po polsku

Piper zamienia tekst na fonemy (espeak-ng) i generuje dźwięk modelem VITS w ONNX. Na serwerze Danaco działa
lokalnie na CPU — długi tekst czyta kilkanaście razy szybciej niż czas nagrania. Program leży w katalogu
z własnymi bibliotekami, a modele głosów w `/danaco-nexus/danaco-programs/modele/piper`.

## 1. Do czego służy i kiedy go używać

- **Robocza albo użytkowa ścieżka lektora**: komunikaty w aplikacji, powiadomienia, podpowiedzi,
  szkic lektora do montażu — liczy się szybkość (zdanie w ułamku sekundy, RTF 0,07 głosem gosia).
- **Wiele komunikatów naraz**: `--json-input` — jeden proces, wiele plików (przepis 7).
- **Potok do formatów dystrybucyjnych**: surowe PCM → ffmpeg → MP3/Opus bez pliku pośredniego (przepis 6).
- **Kontrola wymowy**: `piper_phonemize` pokazuje, jak espeak-ng rozwinie liczby, daty, skróty — zanim
  wygenerujesz dźwięk (przepis 9).
- **Testy automatyczne**: z `--noise_scale 0 --noise_w 0` wynik jest bit w bit powtarzalny (przepis 10).

### Kiedy NIE używać — alternatywy na tym serwerze

| Zadanie | Lepsze narzędzie |
|---|---|
| Naturalny lektor do materiału dla klienta, 48 kHz | `python-lektor-voxcpm` (VoxCPM2), `python-lektor-chatterbox` (MIT) |
| Klon głosu z próbki | `python-lektor-chatterbox`, `python-lektor-voxcpm`, `python-lektor-f5` (barwa „Marek”, obcych głosów nie przenosi) |
| Bardzo lekkie modele do wielu języków | `python-lektor-lekkie` |
| Transkrypcja nagrania z powrotem na tekst | `whisperx` |
| Tylko fonemy/wymowa bez dźwięku | `piper_phonemize` albo `espeak-ng` |
| Głośność LUFS, miks z muzyką | `ffmpeg-normalize`, `sox`, `ffmpeg` |
| Odszumianie nagrań mowy | `deep-filter` (Piper generuje czysty sygnał, tego nie potrzebuje) |

## 2. Ścieżki na serwerze

| Element | Wartość |
|---|---|
| Polecenia | `piper`, `piper_phonemize` → `/danaco-nexus/danaco-programs/dzwiek/lektor/piper/program/` (katalog w PATH z `sciezki.sh`; w `/danaco-nexus/danaco-programs/bin` ich nie ma) |
| Biblioteki | w tym samym katalogu: `libonnxruntime.so.1.14.1`, `libespeak-ng.so.1.52.0.1`, `libpiper_phonemize.so.1.2.0`, `espeak-ng-data/` — binarki nie kopiuj osobno |
| Modele (skróty) | `/danaco-nexus/danaco-programs/modele/piper/pl_PL-{gosia,darkman,mc_speech}-medium.onnx` + `.onnx.json` |
| Wszystkie polskie głosy | `/danaco-nexus/danaco-programs/modele/piper/wszystkie-pl/pl/pl_PL/{bass/high,darkman/medium,gosia/medium,mc_speech/medium,mls_6892/low}/` z `MODEL_CARD` i przykładami `samples/` (razem 532 MB) |
| Rejestr | `/danaco-nexus/danaco-programs/katalog/rejestr/dzwiek.json`: `piper` (wywołanie `echo 'Dzień dobry, zapraszamy.' \| piper -m /danaco-nexus/danaco-programs/modele/piper/pl_PL-gosia-medium.onnx -f lektor.wav`) i `piper_phonemize` (wymaga `-l pl` i `--espeak_data`) |
| Wersja | `piper --version` nie istnieje; wersję 1.2 podaje rejestr i nazwa `libpiper_phonemize.so.1.2.0` |

| Głos | Jakość | Próbkowanie | Mówcy | Licencja zbioru (MODEL_CARD) |
|---|---|---|---|---|
| gosia | medium | 22 050 Hz | 1 | CC0 |
| darkman | medium | 22 050 Hz | 1 | CC0 |
| mc_speech | medium | 22 050 Hz | 1 | CC0 |
| bass | high | 22 050 Hz | 1 | model: Apache 2.0 |
| mls_6892 | low | 16 000 Hz | 1 | CC BY 4.0 |

Wszystkie modele są jednogłosowe (`num_speakers: 1`), więc `-s/--speaker` nie ma tu zastosowania.

## 3. Pliki tymczasowe i pamięć podręczna

- Piper nie ma pamięci podręcznej i konfiguracji — pisze tylko plik z `-f` albo pliki w katalogu `-d`.
- **Nazwy plików przy `-d`** (bez `-f`) to znaczniki czasu w nanosekundach (`1790686271828126733.wav`),
  po jednym pliku na linię tekstu; ścieżki wypisuje na stdout. Do produkcji używaj `-f` albo `--json-input`
  z `output_file`.
- Piper wypisuje ścieżkę utworzonego pliku na stdout także z `-q` — w skryptach przekieruj stdout, jeśli ma
  nie trafić do logu.
- Pliki robocze i próby w `$TMPDIR` (`/danaco-nexus/danaco-cache/konta/$USER/tmp`); gotowe nagrania w projekcie. WAV 22 kHz
  mono to ok. 44 KB na sekundę — długie teksty od razu kompresuj (przepis 6).

## 4. Przegląd opcji i podkomend

| Opcja `piper` | Działanie (z `--help`) |
|---|---|
| `-m, --model PLIK` | model `.onnx` (wymagany) |
| `-c, --config PLIK` | konfiguracja; domyślnie ścieżka modelu + `.json` |
| `-f, --output_file PLIK` | plik WAV (`-` = stdout jako WAV) |
| `-d, --output_dir KATALOG` | katalog wyników (nazwy z czasu albo z `output_file` w JSON) |
| `--output_raw` | surowe PCM s16le mono na stdout, w trakcie generowania |
| `--length_scale N` | długość fonemów: > 1 wolniej, < 1 szybciej (domyślnie 1,0) |
| `--noise_scale N`, `--noise_w N` | zmienność generatora i długości fonemów (0,667 / 0,8) |
| `--sentence_silence N` | cisza po każdym zdaniu w sekundach (0,2) |
| `-s, --speaker N` | mówca w modelach wielogłosowych (tu nieużywane) |
| `--espeak_data KATALOG` | dane espeak-ng (domyślnie te obok programu) |
| `--json-input` | stdin to linie JSON: `text`, opcjonalnie `output_file`, `speaker_id` |
| `--debug`, `-q/--quiet` | więcej / mniej komunikatów |

`piper_phonemize -l pl --espeak_data /danaco-nexus/danaco-programs/dzwiek/lektor/piper/program/espeak-ng-data` — tekst ze stdin,
na wyjściu JSON na linię (`text`, `phonemes`, identyfikatory fonemów). Bez `--espeak_data` kończy się
`--espeak_data is required with path to espeak-ng-data directory`.

## 5. Przepisy krok po kroku

Sprawdzone 29.09.2026 w `$TMPDIR/piper`, przy bardzo dużym obciążeniu serwera (load average 50–155).
`M=/danaco-nexus/danaco-programs/modele/piper`.

### Przepis 1. Pierwsze nagranie

```bash
echo 'Dzień dobry, zapraszamy do biura Danaco w Warszawie.' | piper -q -m $M/pl_PL-gosia-medium.onnx -f gosia.wav
soxi -D gosia.wav; soxi -r gosia.wav
```

Wynik: 0,64 s, 173 MB RAM, nagranie 3,47 s, 22 050 Hz mono. Piper czyta tekst ze stdin; każda linia to osobny
akapit (zdania dzieli espeak).

### Przepis 2. Porównanie pięciu głosów

```bash
A=$M/wszystkie-pl/pl/pl_PL
for m in $M/pl_PL-gosia-medium.onnx $M/pl_PL-darkman-medium.onnx $M/pl_PL-mc_speech-medium.onnx \
         $A/bass/high/pl_PL-bass-high.onnx $A/mls_6892/low/pl_PL-mls_6892-low.onnx; do
  echo 'Dzień dobry, zapraszamy do biura Danaco w Warszawie. Zażółć gęślą jaźń.' | piper -q -m $m -f $(basename $m .onnx).wav >/dev/null
done
```

| Głos | Czas generowania | Długość nagrania | Rozmiar WAV |
|---|---|---|---|
| gosia (medium) | 0,79 s | 5,38 s | 237 KB |
| darkman (medium) | 0,86 s | 5,47 s | 241 KB |
| mc_speech (medium) | 0,84 s | 4,61 s | 204 KB |
| bass (high) | 2,18 s | 6,39 s | 282 KB |
| mls_6892 (low, 16 kHz) | 0,76 s | 5,62 s | 180 KB |

Głosy różnią się tempem naturalnym (mc_speech najszybszy). `bass-high` ma model wyższej jakości i jest ok. 3×
wolniejszy. Posłuchaj też próbek z `wszystkie-pl/…/samples/speaker_0.mp3` przed wyborem.

### Przepis 3. Tempo mowy

```bash
T='Pierwsze zdanie oferty. Drugie zdanie oferty. Trzecie zdanie oferty.'
for s in 0.8 1.0 1.2; do echo "$T" | piper -q -m $M/pl_PL-gosia-medium.onnx --length_scale $s -f t.wav >/dev/null; soxi -D t.wav; done
```

Wynik: 4,64 s / 5,31 s / 5,94 s. `--length_scale` wydłuża fonemy, ale nie zmienia ciszy między zdaniami,
dlatego zmiana czasu jest mniejsza niż proporcjonalna.

### Przepis 4. Przerwy między zdaniami

```bash
echo "$T" | piper -q -m $M/pl_PL-gosia-medium.onnx --sentence_silence 0 -f t.wav      # 4,76 s
echo "$T" | piper -q -m $M/pl_PL-gosia-medium.onnx --sentence_silence 0.8 -f t.wav    # 7,14 s
```

Trzy zdania, różnica 2,38 s = 3 × 0,8 s — cisza jest dodawana po każdym zdaniu, także po ostatnim. Do IVR
i komunikatów krótsze przerwy (0–0,2 s), do lektora edukacyjnego dłuższe (0,5–0,8 s).

### Przepis 5. Parametry z pliku konfiguracyjnego i model bez konfiguracji

```bash
python3 -c "import json; d=json.load(open('$M/pl_PL-gosia-medium.onnx.json')); print(d['audio']['sample_rate'], d['num_speakers'], d['inference'])"
echo test | piper -q -m bez-json.onnx -f x.wav                         # Model config doesn't exist, kod 134
echo test | piper -q -m bez-json.onnx -c $M/pl_PL-gosia-medium.onnx.json -f x.wav   # 0,71 s nagrania
```

Konfiguracja podaje częstotliwość (`22050`), liczbę mówców (`1`) i domyślne `noise_scale 0.667`, `length_scale 1`,
`noise_w 0.8`. Model skopiowany bez `.onnx.json` nie ruszy — wskaż konfigurację `-c`.

### Przepis 6. Surowe PCM do MP3 i Opus

```bash
echo 'Test potoku do MP3.' | piper -q -m $M/pl_PL-gosia-medium.onnx --output_raw 2>/dev/null \
  | ffmpeg -v error -y -f s16le -ar 22050 -ac 1 -i - -c:a libmp3lame -b:a 64k lektor.mp3
echo 'Test potoku do MP3.' | piper -q -m $M/pl_PL-gosia-medium.onnx --output_raw 2>/dev/null \
  | ffmpeg -v error -y -f s16le -ar 22050 -ac 1 -i - -c:a libopus -b:a 32k lektor.opus
```

Wynik: MP3 22 050 Hz, 2,19 s; Opus 8,3 KB. `-ar` musi być równe częstotliwości modelu (`mls_6892`: 16000). Z błędnym
`-ar 44100` ffmpeg nie zgłosił błędu, a nagranie trwało 1,05 s zamiast 2,19 s (przyspieszone i podwyższone) —
zawsze sprawdzaj `sample_rate` w `.onnx.json`.

### Przepis 7. Wiele komunikatów w jednym procesie

```bash
mkdir -p wsad
printf '%s\n' '{"text": "Komunikat pierwszy.", "output_file": "wsad/k1.wav"}' \
  '{"text": "Komunikat drugi, trochę dłuższy od pierwszego.", "output_file": "wsad/k2.wav"}' \
  '{"text": "Bez nazwy pliku."}' > wsad.jsonl
piper -q -m $M/pl_PL-gosia-medium.onnx --json-input -d wsad < wsad.jsonl
```

Wynik: `wsad/k1.wav` (1,59 s), `wsad/k2.wav` (3,57 s) i `wsad/1790686271174089425.wav` (1,43 s) dla linii bez
`output_file`; model ładuje się raz. `output_file` jest liczone od katalogu bieżącego. Plik JSONL generuj skryptem
(`json.dumps(…, ensure_ascii=False)`), żeby cudzysłowy i polskie znaki w tekście były poprawnie zakodowane.

### Przepis 8. Katalog wyników bez nazw

```bash
printf 'Linia pierwsza.\nLinia druga.\n' | piper -q -m $M/pl_PL-gosia-medium.onnx -d katalog
```

Wynik: dwa pliki o nazwach ze znacznika czasu, ścieżki wypisane na stdout. Wygodne do jednorazowych prób;
w produkcji nazwy nadawaj w JSON (przepis 7).

### Przepis 9. Jak zostanie wymówione — piper_phonemize

```bash
printf '%s\n' 'Kwota 1250,50 zł.' 'Termin 29.09.2026.' 'ul. Marszałkowska 10, tel. 22 123 45 67' 'Szczebrzeszyn i Wrocław.' \
  | piper_phonemize -l pl --espeak_data /danaco-nexus/danaco-programs/dzwiek/lektor/piper/program/espeak-ng-data \
  | python3 -c "import sys,json
for l in sys.stdin:
    d=json.loads(l); print(d['text'], '=>', ''.join(''.join(z) for z in d['phonemes']))"
```

Co pokazała próba (fonemy IPA):

| Tekst | Wymowa espeak-ng | Zapisz zamiast tego |
|---|---|---|
| `1250,50 zł` | „tysiąc dwieście pięćdziesiąt przecinek pięćdziesiąt **zet eł**” | „tysiąc dwieście pięćdziesiąt złotych pięćdziesiąt groszy” |
| `29.09.2026` | „dwadzieścia dziewięć **zero** dziewięć dwa tysiące dwadzieścia sześć” | „dwudziestego dziewiątego września dwa tysiące dwudziestego szóstego roku” |
| `tel. 22 123 45 67` | „tel” i „**dwadzieścia dwa tysiące sto dwadzieścia trzy** czterdzieści pięć sześćdziesiąt siedem” | „telefon dwadzieścia dwa, sto dwadzieścia trzy, czterdzieści pięć, sześćdziesiąt siedem” |
| `ul.` | „ul” | „ulica” |
| `Szczebrzeszyn`, `Wrocław` | poprawnie | — |

Kwoty, daty, numery telefonów i skróty przepisuj słownie przed syntezą; sprawdzaj fonemizacją nazwy własne
klienta.

### Przepis 10. Powtarzalny wynik do testów

```bash
for i in 1 2; do echo 'Powtarzalność syntezy mowy.' | piper -q -m $M/pl_PL-gosia-medium.onnx -f n$i.wav >/dev/null; done
md5sum n1.wav n2.wav                  # różne sumy (domyślne noise 0,667 / 0,8)
for i in 1 2; do echo 'Powtarzalność syntezy mowy.' | piper -q -m $M/pl_PL-gosia-medium.onnx --noise_scale 0 --noise_w 0 -f n$i.wav >/dev/null; done
md5sum n1.wav n2.wav                  # identyczne
```

Domyślnie każde wywołanie daje nieco inny sygnał (ta sama długość, inne próbki). Z zerowym szumem wynik jest
identyczny co do bajtu — przydatne w testach regresji i pamięci podręcznej komunikatów (kosztem odrobinę bardziej
„płaskiej” intonacji).

### Przepis 11. Długi tekst: czas i obciążenie

```bash
time piper -q -m $M/pl_PL-gosia-medium.onnx -f dl.wav < dlugi.txt           # 1040 słów
taskset -c 0-3 piper -q -m $M/pl_PL-gosia-medium.onnx -f sr.wav < sredni.txt
```

Wynik przy load average ok. 155: gosia — 530,5 s nagrania w 39,0 s (RTF 0,074); bass-high — 546,6 s w 129,5 s
(RTF 0,237). ONNX Runtime bierze wszystkie rdzenie (w `ps` ok. 2000% CPU); z `taskset -c 0-3` tekst ok. 2000 znaków
syntezował się w 8,24 s wobec 8,05 s bez ograniczenia — przy obciążonym serwerze ograniczenie do 4 rdzeni nic
nie kosztuje, a odciąża inne zadania.

### Przepis 12. Błędy wejścia

```bash
echo test | piper -q -m $M/nie-ma.onnx -f x.wav; echo $?     # what(): Model file doesn't exist, kod 134
printf '' | piper -q -m $M/pl_PL-gosia-medium.onnx -f pusty.wav; ls pusty.wav   # pliku brak
```

Brak modelu kończy się wyjątkiem C++ (`terminate called after throwing an instance of 'std::runtime_error'`)
i kodem 134. Pusty tekst nie tworzy pliku — w skryptach sprawdzaj istnienie i długość wyniku (`soxi -D`).

### Przepis 13. Spot: lektor na tle muzyki z automatycznym przyciszaniem

```bash
echo 'Zapraszamy na jesienną promocję w biurze Danaco. Szczegóły na naszej stronie internetowej.' \
  | piper -q -m $M/pl_PL-darkman-medium.onnx -f lektor.wav
MUZ="/danaco-nexus/danaco-programs/zasoby/media/muzyka/incompetech-kevin-macleod/korporacyjny/Cloud Dancer.mp3"
ffmpeg -v error -y -i lektor.wav -i "$MUZ" -filter_complex \
  '[0:a]aresample=44100,apad=pad_dur=1,asplit=2[l1][l2];[1:a]atrim=0:9,volume=0.35[m];[m][l1]sidechaincompress=threshold=0.05:ratio=8:attack=20:release=300[md];[md][l2]amix=inputs=2:duration=shortest:normalize=0' \
  -c:a libmp3lame -b:a 128k spot.mp3
```

Wynik: lektor 5,76 s, spot 6,79 s (lektor + sekunda wybrzmienia muzyki), głośność zintegrowana −17,6 LUFS.
Muzyka jest ściszana tylko wtedy, gdy mówi lektor (`sidechaincompress` sterowany głosem). Głos trzeba rozdzielić
`asplit` — ta sama etykieta użyta dwa razy daje `Invalid stream specifier` i kod 234. Muzyka z katalogu zasobów
ma licencję CC BY 4.0 — w publikacji podaj autora (plik `ATRYBUCJA.md`).

### Przepis 14. Głośność: pomiar i normalizacja

```bash
ffmpeg -hide_banner -i lektor.wav -af ebur128 -f null - 2>&1 | grep -E '^\s+I:' | tail -1      # I: -16.5 LUFS
ffmpeg -v error -y -i lektor.wav -af loudnorm=I=-16:TP=-1.5:LRA=11 -ar 44100 lektor-16.wav
ffmpeg -hide_banner -i lektor-16.wav -af ebur128 -f null - 2>&1 | grep -E '^\s+I:' | tail -1   # I: -16.1 LUFS
```

Piper daje ok. −16,5 LUFS (głos darkman) — blisko typowego celu −16 LUFS dla internetu. Po `loudnorm` −16,1 LUFS;
filtr podnosi częstotliwość próbkowania, więc podaj `-ar`. Dla całych serii nagrań wygodniejszy jest
`ffmpeg-normalize` (dwuprzebiegowy loudnorm).

### Przepis 15. Lektor z napisami SRT zsynchronizowanymi co do zdania

```bash
python3 - <<'PY'
import json
zdania = ["Witamy w biurze Danaco.", "Prowadzimy księgowość firm od piętnastu lat.", "Zadzwoń i umów bezpłatną konsultację."]
with open("zdania.jsonl", "w") as f:
    for i, z in enumerate(zdania, 1):
        f.write(json.dumps({"text": z, "output_file": f"z{i:02d}.wav"}, ensure_ascii=False) + "\n")
PY
piper -q -m $M/pl_PL-gosia-medium.onnx --json-input < zdania.jsonl > /dev/null
sox z01.wav z02.wav z03.wav lektor.wav          # 8,19 s
python3 srt.py zdania.jsonl > lektor.srt
```

```python
#!/usr/bin/env python3
"""srt.py zdania.jsonl > lektor.srt - napisy z długości plików WAV wygenerowanych przez piper --json-input."""
import json, subprocess, sys

def czas(s):
    ms = int(round(s * 1000))
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"

t = 0.0
for i, linia in enumerate(open(sys.argv[1], encoding="utf-8"), 1):
    d = json.loads(linia)
    dl = float(subprocess.check_output(["soxi", "-D", d["output_file"]]))
    print(f"{i}\n{czas(t)} --> {czas(t + dl)}\n{d['text']}\n")
    t += dl
```

Wynik: `1 / 00:00:00,000 --> 00:00:02,000 / Witamy w biurze Danaco.`, `2 / 00:00:02,000 --> 00:00:04,928 / Prowadzimy…`.
Czasy liczone z rzeczywistej długości każdego pliku, więc napisy nie „rozjeżdżają się”. Pierwsza wersja z osobnym
zaokrąglaniem milisekund dała niepoprawne `00:00:01,1000` — zaokrąglaj całość do milisekund, jak wyżej. Napisy
wypalisz filtrem `subtitle` w `melt` albo `subtitles` w `ffmpeg9`.

## 6. Integracja z innymi programami serwera

- **`ffmpeg`/`sox`**: potok PCM (przepis 6), zmiana formatu, miks z muzyką (`ffmpeg -i lektor.wav -i muzyka.mp3
  -filter_complex amix …`), kontrola długości (`soxi -D`).
- **`ffmpeg-normalize`**: wyrównanie głośności lektora do LUFS przed publikacją.
- **`whisperx`**: kontrola, czy synteza wymówiła trudne słowa — transkrypcja wyniku i porównanie z tekstem.
- **`melt`** (skill `shotcut`), **`python-wideo`**: lektor jako ścieżka dźwiękowa filmu.
- **`python-lektor-*`**: gdy jakość Pipera nie wystarcza (materiał dla klienta, klon głosu).
- **`listmonk`**, aplikacje: pliki komunikatów generowane wsadowo (przepis 7) do systemów powiadomień.
- `bramka` nie dotyczy (to nie narzędzie do kodu).

## 7. Wydajność

| Pomiar (29.09.2026, load average 50–155) | Wynik |
|---|---|
| jedno zdanie, gosia | 0,6–0,8 s, 173 MB RAM |
| jedno zdanie, bass-high | 2,2 s |
| 1040 słów, gosia / bass-high | 39 s / 129,5 s (RTF 0,074 / 0,237) |
| ok. 2000 znaków, 4 rdzenie / bez limitu | 8,24 s / 8,05 s |

- Start programu i ładowanie modelu to ok. 0,3–0,5 s — wiele komunikatów generuj w jednym procesie (`--json-input`).
- Na współdzielonym serwerze uruchamiaj przez `taskset -c 0-3` (albo `nice -n 10`).
- Rozmiar wyniku: WAV 22 kHz ok. 2,6 MB na minutę; Opus 32 kb/s — ok. 0,24 MB na minutę.

## 8. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `piper: command not found` | sesja bez `sciezki.sh` (katalog programu nie w PATH) | `. /danaco-nexus/danaco-programs/katalog/sciezki.sh` albo pełna ścieżka `/danaco-nexus/danaco-programs/dzwiek/lektor/piper/program/piper` |
| `Model file doesn't exist`, kod 134 | zła ścieżka `-m` | pełna ścieżka do `.onnx` |
| `Model config doesn't exist`, kod 134 | brak `.onnx.json` obok modelu | `-c ścieżka/do/.onnx.json` |
| `--espeak_data is required …` | `piper_phonemize` bez danych espeak | `--espeak_data …/program/espeak-ng-data` |
| Nagranie za szybkie i za wysokie po ffmpeg | `-ar` inne niż `sample_rate` modelu | 22050 (16000 dla `mls_6892`) |
| „zet eł”, „zero dziewięć”, zlane numery telefonu | liczby i skróty czytane dosłownie | zapis słowny (przepis 9) |
| Pliki o dziwnych nazwach-liczbach | `-d` bez `-f` ani `output_file` | nazwy w `--json-input` |
| Brak pliku przy pustym tekście | nic do przeczytania | sprawdzaj wejście i wynik |
| Każde uruchomienie daje inny plik | domyślny szum generatora | `--noise_scale 0 --noise_w 0` (przepis 10) |
| `-s 1` nic nie zmienia | modele jednogłosowe | wybierz inny model |

## 9. Checklista

- [ ] Głos wybrany na próbce (przepis 2, `samples/`); do materiałów dla klienta rozważ `python-lektor-*`.
- [ ] Tekst znormalizowany: kwoty, daty, telefony, skróty słownie; sprawdzone `piper_phonemize`.
- [ ] Tempo i przerwy ustawione (`--length_scale`, `--sentence_silence`).
- [ ] Wsad przez `--json-input` z jawnymi `output_file`.
- [ ] `-ar` w ffmpeg = częstotliwość modelu; wynik skompresowany (Opus/MP3) i sprawdzony `soxi`/`ffprobe`.
- [ ] Na obciążonym serwerze `taskset -c 0-3`.
- [ ] Pliki robocze w `$TMPDIR`, nagrania docelowe w projekcie.

## 10. Ścieżka nauki

1. **Start.** Przepisy 1–2: pierwsze nagranie i porównanie głosów (odsłuch próbek z `samples/`).
2. **Brzmienie.** Przepisy 3–4 i 10: tempo, przerwy, szum generatora.
3. **Tekst.** Przepis 9: fonemizacja trudnych fragmentów; przygotuj listę zamian słownych dla klienta (kwoty,
   daty, adresy).
4. **Formaty.** Przepisy 5–6: konfiguracja modelu, potok PCM do MP3/Opus.
5. **Produkcja.** Przepisy 7–8 i 11: wsad JSONL, nazwy plików, czasy i ograniczenie rdzeni; skrypt, który z arkusza
   komunikatów robi komplet plików Opus.
6. **Kontrola jakości.** Przepis 12 i `whisperx`: automatyczne porównanie transkrypcji z tekstem źródłowym.

## 11. Licencja

Piper — licencja MIT (projekt rhasspy/piper; plik licencji w katalogu programu niesprawdzany). espeak-ng — GPL-3.0.
Głosy: zbiory gosia, darkman, mc_speech — CC0; mls_6892 — CC BY 4.0 (wymaga podania źródła); bass — model na licencji
Apache 2.0 (według plików `MODEL_CARD` w `/danaco-nexus/danaco-programs/modele/piper/wszystkie-pl/…`).
