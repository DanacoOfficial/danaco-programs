---
name: hyperframes
description: "HyperFrames v0.8.72 na serwerze Nexusa — to, co specyficzne dla tego serwera: instalacja i pamięci podręczne, praca offline (lokalny GSAP, czcionki), limity CPU, zmierzone czasy renderu, brakujące moduły (whisper-cpp, Kokoro) i ich zamienniki z katalogu (whisperx, piper, kokoro), import transkrypcji z whisperx do napisów, kontrola wyniku. Sięgaj po ten skill razem ze skillami pluginu (`hyperframes`, `hyperframes-core`, `hyperframes-cli`, `hyperframes-animation`), gdy kompozycja HTML/GSAP ma być wyrenderowana na tym serwerze do MP4/WebM/MOV/GIF, gdy render nie działa bez sieci, gdy potrzebne są napisy lub lektor z programów Danaco, albo gdy pada „hyperframes”, „animacja z HTML”, „render kompozycji”, „intro wideo”."
---

# HyperFrames na serwerze Nexusa

## 1. Źródła wiedzy o HyperFrames

Skille pluginu HyperFrames (`hyperframes`, `hyperframes-core`, `-animation`, `-creative`, `-cli`,
`-registry`, `-keyframes`, `-audio`, `media-use`) usunięto z kont 04.10.2026 na polecenie właściciela.
Kontrakt kompozycji (`data-start`, `class="clip"`, ścieżki), animację, rejestr bloków i pełną listę
poleceń opisuje sam program: `hyperframes --help`, `hyperframes <polecenie> --help` i dokumentacja
w `/danaco-nexus/danaco-programs/wideo/hyperframes`. Ten skill opisuje to, co dotyczy tego serwera: gdzie co leży, co działa bez sieci, czego brakuje i czym to zastąpić, ile co
trwa i jak sprawdzić wynik tutejszymi narzędziami.

**Kiedy NIE HyperFrames na tym serwerze:** montaż gotowego materiału (`kdenlive`, `melt`, `ffmpeg`),
napis na istniejącym wideo (`ffmpeg drawtext` – bez uruchamiania Chrome), animacja 3D (`blender`),
animacja wektorowa do aplikacji (Lottie: `lottie-narzedzia`), wideo z komponentów React (`remotion`).

## 2. Instalacja i ścieżki

```
hyperframes --version     # 0.8.72 (doctor: „latest” 02.10.2026)
hyperframes doctor        # stan zależności – wynik niżej
```
- Polecenie: `/danaco-nexus/danaco-programs/bin/hyperframes`, pakiet npm w `/danaco-nexus/danaco-programs/wideo/hyperframes/program/`.
  Używaj zawsze `hyperframes <komenda>`; **nie** `npm run render`/`npx hyperframes@…` z
  wygenerowanego `package.json` – to sięga do rejestru npm przy każdym wywołaniu.
- Chrome headless-shell 152 i czcionki: `~/.cache/hyperframes/` → dowiązanie do
  `/danaco-nexus/danaco-cache/konta/<konto>/xdg/hyperframes/{chrome,fonts}` (osobno dla admin i agent – oba konta
  mają je już pobrane).
- Klatki tymczasowe: `$TMPDIR/hyperframes-extract-cache-<uid>`; `/dev/shm` 64 GB.
- FFmpeg/FFprobe: `/danaco-nexus/danaco-programs/bin/ffmpeg` → ffmpeg 9.0.2 (od 02.10.2026; 7.0.2 static usunięto).
- `hyperframes init` próbuje doinstalować skille agentowe przez `npx skills` i kończy komunikatem
  „HyperFrames skills skipped” – nieszkodliwe; skilli pluginu na serwerze nie ma (usunięte 04.10.2026), opis daje ten skill i `hyperframes --help`.

**`hyperframes doctor` 02.10.2026:** Node 26.8.2, Chrome, FFmpeg, Docker ✓; **✗ whisper-cpp,
✗ TTS (Kokoro), ✗ MusicGen** – nie instaluj ich (`pip install …` w środowisku programu to zmiana
instalacji współdzielonej); zamienniki w sekcji 5.

## 3. Praca bez sieci – najważniejsza pułapka tego serwera

Szablony i przykłady ładują GSAP z CDN (`https://cdn.jsdelivr.net/npm/gsap@…`). Konto admin ma sieć,
ale środowiska agentów i zadania bez sieci – nie. Sprawdzone 02.10.2026 (`unshare -n`, tylko
pętla zwrotna): kompozycja z GSAP z CDN **nie renderuje się** – błąd
`sub_timeline_script_failure: A sub-composition timeline script failed to load (https://cdn.jsdelivr…)`.
Ta sama kompozycja z lokalną kopią GSAP – render poprawny, klatki identyczne z wersją CDN (RMSE 0).

**Zasada: każda biblioteka JS lokalnie w katalogu projektu.**
```bash
cp /danaco-nexus/danaco-programs/zasoby/web-biblioteki/inne/node_modules/.pnpm/gsap@3.15.0/node_modules/gsap/dist/gsap.min.js projekt/
# w index.html: <script src="gsap.min.js"></script>
```
Inne biblioteki (Lottie, Three.js, Anime.js) szukaj w `/danaco-nexus/danaco-programs/zasoby/web-biblioteki/`
(`find … -name '*.min.js'`). `hyperframes add` (rejestr 386 elementów) wymaga sieci – instaluj bloki
na koncie z siecią, a do projektu offline kopiuj gotowy katalog.

**Czcionki:** Inter jest w systemie (`fc-list : family | grep -i inter`) i w cache HyperFrames;
polskie znaki renderują się poprawnie (sprawdzone: „Przestrzeń”, „pamięta”, „Tobą”). Inne czcionki
Google pobierane są przy pierwszym renderze – bez sieci render użyje zastępczej bez błędu. Przed
renderem offline sprawdź czcionkę: `fc-list | grep -i NAZWA` albo dołącz plik `.woff2` do projektu
(`@font-face` ze ścieżką względną).

## 4. Wydajność na tym serwerze (zmierzone 02.10.2026)

Plansza 1920×1080, 4 s, 30 fps (`references/plansza-przykladowa.html`), jakość domyślna:

| Ustawienie | Czas ścienny | CPU (user) |
|---|---|---|
| pierwszy render po dłuższej przerwie (rozgrzewka Chrome) | 8,6 s | 8,8 s |
| `-w auto` | 2,6 s | 7,3 s |
| `-w 2` | 2,5 s | 5,9 s |
| `-w 1` | 3,4 s | 5,5 s |
| `hyperframes snapshot` (5 klatek + arkusz) | 3,6 s | 1,5 s |
| `hyperframes check` (lint + runtime + układ + kontrast WCAG) | 4,6 s | 1,2 s |

Wynik: h264, yuv420p, 1920×1080, 120 klatek, 432 KB. Wnioski: przy krótkich planszach dominuje start
Chrome; **`-w 2` jest równie szybkie jak `auto`, a zużywa mniej CPU** – na serwerze współdzielonym
używaj `-w 2` (dłuższe kompozycje: `-w 4`), uruchamiaj przez `nice -n 19`, jeden render naraz.
Każdy worker to osobny Chrome (~256 MB RAM).

## 5. Lektor, napisy i muzyka – programy katalogu zamiast brakujących modułów

| Potrzeba | Moduł HyperFrames (brak) | Na tym serwerze |
|---|---|---|
| lektor PL | `hyperframes tts` (Kokoro) | `piper` (szybki, głosy pl_PL), `python-lektor-*` (wyższa jakość, klonowanie), `kokoro` |
| transkrypcja / napisy | `hyperframes transcribe` (whisper-cpp) | `whisperx` + import (5.1) |
| muzyka w tle | MusicGen (modelu MusicGen na serwerze nie ma — wycofany 02.10.2026, CC-BY-NC) | `acestep-ace-lm` + `acestep-ace-synth` (skill `acestep-cpp`), `python-stable-audio` |

### 5.1 Napisy słowo po słowie z whisperx (sprawdzone)
```bash
echo 'Dzień dobry. Przestrzeń pracy Danaco Nexus pamięta kontekst i działa razem z Tobą.' \
  | piper -q -m /danaco-nexus/danaco-programs/modele/piper/pl_PL-gosia-medium.onnx -f glos.wav       # 5,5 s audio
OMP_NUM_THREADS=8 nice -n 19 whisperx glos.wav --model turbo --language pl --compute_type int8 \
  --threads 8 --output_dir tr --output_format json                                       # 17,5 s
python3 -c "
import json; d=json.load(open('tr/glos.json'))
w=[{'text':x['word'],'start':x['start'],'end':x['end']} for s in d['segments'] for x in s.get('words',[]) if 'start' in x]
json.dump(w, open('slowa.json','w'), ensure_ascii=False)"
hyperframes transcribe slowa.json        # Imported 15 words from words-json format → transcript.json
```
Pułapki sprawdzone 02.10.2026:
- **JSON whisperx nie jest rozpoznawany wprost** (`Unrecognized JSON transcript format. Expected
  whisper.cpp…, OpenAI API (words[]), or normalized ([{text, start, end}])`) – konwersja jak wyżej.
- **Import SRT traci czasy słów** – `glos.srt` dał „Imported 2 words” (całe frazy jako jedno „słowo”).
  Do napisów karaoke/podświetlania słów zawsze JSON ze słowami.
- **ASR myli nazwy własne**: „Danaco” → „da na co”. Przejrzyj `transcript.json` i popraw pola `text`
  (czasy zostaw) przed budową napisów.

Budowę warstwy napisów z `transcript.json` opisuje `hyperframes transcribe --help` i dokumentacja programu.

## 6. Kontrola wyniku – bramka przed oddaniem

1. `hyperframes lint .` i `hyperframes check .` – 0 błędów; `check` sprawdza też kontrast tekstu
   (próba: „13/13 text checks pass WCAG AA”).
2. `hyperframes snapshot . -o snap` – obejrzyj `contact-sheet.jpg` i 1–2 klatki w pełnej
   rozdzielczości (polskie znaki, ucięte teksty, kolejność warstw). Komunikat
   `--describe: GEMINI_API_KEY not set, skipping` jest oczekiwany – opis AI jest wyłączony.
3. Po renderze:
   ```bash
   ffprobe -v error -show_entries stream=codec_name,pix_fmt,width,height,nb_frames,r_frame_rate \
     -show_entries format=duration -of compact wynik.mp4
   ```
   Oczekuj: `h264`, `yuv420p`, wymiary i fps zgodne ze zleceniem, `nb_frames` = fps × czas.
4. Ruch zamiast klatek: arkusz co pół sekundy
   `ffmpeg -i wynik.mp4 -vf "fps=2,scale=480:-1,tile=4x2" -frames:v 1 arkusz.png` – szarpnięcia, elementy
   „wskakujące” bez animacji, puste końcówki.
5. Przezroczystość (tło `html, body` w kompozycji `transparent`), sprawdzone 02.10.2026:
   - WebM: `ffprobe -show_entries stream=codec_name,pix_fmt:stream_tags=alpha_mode` →
     `vp9|yuv420p|tag:ALPHA_MODE=1` – alfa jest w osobnym strumieniu VP9, sam `pix_fmt` jej nie pokazuje;
     decyduje znacznik `ALPHA_MODE=1`. Render 10,5 s (zamiast 2,5 s dla MP4 – tryb zrzutów ekranu);
   - MOV: `prores|profile=4444|pix_fmt=yuva444p12le` (8,2 s) – dla DaVinci/Premiere.

## 7. Pułapki specyficzne dla serwera

- **CDN w kompozycji** = render działa u admina, pada u agenta bez sieci (sekcja 3). Przed oddaniem
  projektu: `grep -n 'https://' index.html` – żadnych skryptów ani czcionek z sieci.
- **Pierwszy render wolniejszy** (rozgrzewka Chrome) – nie wyciągaj wniosków o wydajności z jednego
  pomiaru.
- **`publish`, `cloud`, `lambda`, `cloudrun`, `auth`, `--describe`** – wysyłają materiał do usług
  zewnętrznych (HeyGen, AWS, GCP, Google). Tylko za zgodą właściciela.
- **`hyperframes add` bez sieci** – nie zadziała; bloki kopiuj z projektu, w którym je zainstalowano.
- **Docker jest dostępny** (`--docker` w podpowiedziach błędów) – nie jest potrzebny do lokalnego
  renderu; nie używaj go jako obejścia błędów sieci (obraz też trzeba pobrać).

## 8. Łączenie z innymi programami

- Lektor → `piper`/`python-lektor-*` → `<audio>` w kompozycji; miks i ducking: skill `hyperframes-audio`.
- Materiał filmowy w kompozycji: przytnij i ustabilizuj wcześniej (`ffmpeg`, `gyroflow`), osadź jako
  `<video>`; HyperFrames go nie edytuje.
- Gotowy MP4 → `kdenlive`/`melt`/`ffmpeg concat` (intro/outro); WebM z alfą → `ffmpeg overlay`.
- Materiały marki Danaco Nexus: `/danaco/nexus/repozytorium/marka/` (`motion`, `design-tokens`, `logo`) –
  tylko do odczytu; przykładowa plansza w `references/` używa tła `#0b0d12`, akcentu `#635bff`/`#8b85ff`
  i Inter.

## 9. Licencja

Silnik i CLI HyperFrames (HeyGen) – lokalny render bez logowania. Funkcje chmurowe wymagają konta
HeyGen. Przed produkcją komercyjną dla klienta sprawdź aktualne warunki HeyGen dla CLI. GSAP 3.x –
od 2025 r. bezpłatny także do użytku komercyjnego (licencja „no charge” Webflow).
