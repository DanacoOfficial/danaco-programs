---
name: demucs
description: "Rozdziela nagranie muzyczne na ścieżki (stemy) modelem HTDemucs na CPU bez sieci (Demucs 4.1): wokal, perkusja, bas, reszta, modelem htdemucs_6s także gitara i fortepian; tryb dwóch ścieżek (wokal i podkład), wybór modelu (htdemucs szybki, htdemucs_ft dokładniejszy), jakość (--shifts, --overlap, --segment), zapis WAV 16/24 bit, FLAC, MP3, własne nazwy plików, wsad i API Pythona. Używaj zawsze, gdy pada: wyciągnij wokal z piosenki, wersja instrumentalna albo karaoke, odseparuj perkusję lub bas, stemy do remiksu, usuń muzykę spod mowy w nagraniu, podkład bez głosu do wersji językowej filmu. Szum tła w mowie usuwa deep-filter, modele Roformer daje audio-separator w python-dzwiek, transkrypcję whisperx i parakeet."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0493
  program: demucs
  dziedzina: dzwiek
  plik: SKILL.md
  wersja-programu: "4.1"
---

# demucs — rozdzielanie nagrania na ścieżki

`demucs` (`/danaco-nexus/danaco-programs/bin/demucs`) uruchamia Demucs 4.1 ze środowiska `whisperx`
(torch CPU). Nakładka ustawia `HF_HUB_CACHE=/danaco-nexus/danaco-programs/modele/muzyka/hf/hub`, gdzie
leżą modele `htdemucs`, `htdemucs_ft` i `htdemucs_6s` — dlatego zawsze wywołuj `demucs` z `bin/`.
Bez tej zmiennej program próbuje pobrać wagi z `dl.fbaipublicfiles.com` i kończy się błędem sieci
albo `PermissionError`.

## Kiedy `demucs`, a kiedy inny program

| Zadanie | Program |
|---|---|
| wokal i podkład, 4 albo 6 ścieżek | `demucs` |
| najczystszy wokal (dwie ścieżki), modele Roformer/MDX | `audio-separator` w `python-dzwiek` |
| szum tła w mowie (wentylator, ulica) | `deep-filter` |
| transkrypcja nagrania z głośną muzyką | `demucs --two-stems vocals`, potem `parakeet` albo `whisperx` |
| mastering i głośność | `ffmpeg-normalize`, `python-dzwiek` |

## Modele

| Model | Ścieżki | Charakter |
|---|---|---|
| `htdemucs` (domyślny) | vocals, drums, bass, other | szybki, bardzo dobry; próby i wsad |
| `htdemucs_ft` | jw. | osobny model na ścieżkę: ok. 3× wolniej, zwykle lepszy wokal; do publikacji |
| `htdemucs_6s` | + guitar, piano | gitara dobrze, fortepian słabiej (przecieki do other) |

Zmierzone 01.10.2026 (miks 6,74 s: lektor, bas, akordy, bęben): `htdemucs --two-stems vocals` 3,1 s
i 1,1 GB RAM, `htdemucs_ft` 8,7 s i 1,7 GB, `htdemucs_6s` 3,1 s, `--shifts 2` 4,9 s. Czasy obejmują
ok. 2 s ładowania modelu; na długich utworach separacja jest kilka razy szybsza niż czas nagrania.
3-minutowy utwór: `htdemucs` ok. 30–60 s, `htdemucs_ft` 1,5–3 min.

## Opcje (z `demucs --help`)

| Opcja | Znaczenie |
|---|---|
| `-n MODEL` | `htdemucs`, `htdemucs_ft`, `htdemucs_6s` |
| `--two-stems STEM` | wybrana ścieżka i suma reszty (`no_vocals`) |
| `-o KATALOG` | wyniki w `KATALOG/<model>/<utwór>/<ścieżka>.wav` (domyślnie `separated/`) |
| `--filename "{track}_{stem}.{ext}"` | własne nazwy (`{track}`, `{trackext}`, `{stem}`, `{ext}`), bez podkatalogu utworu |
| `--mp3 [--mp3-bitrate N]`, `--flac`, `--int24` | format wyniku |
| `--shifts N`, `--overlap 0.25`, `--segment S` | jakość kosztem czasu; mniejszy segment = mniej pamięci (HTDemucs do ok. 7,8 s) |
| `--clip-mode rescale\|clamp\|none` | ochrona przed przesterowaniem stemów (domyślnie `rescale`) |
| `-j N` | równoległe zadania (więcej pamięci) |

## Przepisy

Przepisy budują miks z mowy lektora (`piper`) i basu (`sox`), żeby znać źródło wokalu.

### Przepis 1. Wokal i podkład

```bash przepis
echo 'Dzień dobry, zapraszamy do biura w Warszawie.' | piper -q -m /danaco-nexus/danaco-programs/modele/piper/pl_PL-gosia-medium.onnx -f glos.wav
sox glos.wav -r 44100 -c 2 g.wav && sox -n -r 44100 -c 2 -b 16 bas.wav synth 3 sine 55 sine 110 vol 0.3
sox -m g.wav bas.wav miks.wav 2>/dev/null
OMP_NUM_THREADS=4 demucs --two-stems vocals -j 1 -o sep miks.wav 2>/dev/null
ls sep/htdemucs/miks
# oczekiwane: no_vocals.wav
# oczekiwane: vocals.wav
# limit: 600
```

Wejście: MP3, WAV, FLAC, M4A, OGG. Wynik: WAV stereo z częstotliwością modelu (44,1 kHz).
Do publikacji przelicz to samo z `-n htdemucs_ft` i porównaj odsłuchem gęsty fragment.

### Przepis 2. Jakość separacji, gdy znasz źródło (SDR)

```bash przepis
echo 'Dzień dobry, zapraszamy do biura w Warszawie.' | piper -q -m /danaco-nexus/danaco-programs/modele/piper/pl_PL-gosia-medium.onnx -f glos.wav
sox glos.wav -r 44100 -c 2 g.wav && sox -n -r 44100 -c 2 -b 16 bas.wav synth 3 sine 55 sine 110 vol 0.3
sox -m g.wav bas.wav miks.wav 2>/dev/null
OMP_NUM_THREADS=4 demucs --two-stems vocals -j 1 -o sep miks.wav 2>/dev/null
python-dzwiek "$SKILL_DIR/scripts/sdr.py" g.wav sep/htdemucs/miks/vocals.wav
# oczekiwane: SDR
# limit: 600
```

W próbie 5,9 dB (miks `sox -m` jest ściszony o połowę, więc wartość jest zaniżona — skala wokalu
różni się od źródła); na miksie testowym z 01.10.2026 9,0 dB dla `htdemucs` i `htdemucs_ft`.
Orientacyjnie: powyżej 8 dB bardzo dobrze, 5–8 dB drobne przecieki, poniżej 4 dB artefakty. Bez źródła
oceniasz odsłuchem i spektrogramem (`sox vocals.wav -n spectrogram -o v.png` — w wokalu nie powinno
być pionowych prążków perkusji).

### Przepis 3. Płaskie nazwy, MP3 i kontrola sumy stemów

```bash przepis
sox -n -r 44100 -c 2 -b 16 a.wav synth 3 pluck C3 vol 0.5 && sox -n -r 44100 -c 2 -b 16 b.wav synth 3 sine 880 vol 0.2
sox -m a.wav b.wav utwor.wav 2>/dev/null
OMP_NUM_THREADS=4 demucs -j 1 --filename "{track}_{stem}.{ext}" -o wyn utwor.wav 2>/dev/null
ls wyn/htdemucs
cd wyn/htdemucs && sox -m -v 1 utwor_vocals.wav -v 1 utwor_drums.wav -v 1 utwor_bass.wav -v 1 utwor_other.wav suma.wav
sox -m -v 1 suma.wav -v -1 ../../utwor.wav roznica.wav
sox roznica.wav -n stat 2>&1 | awk '/RMS     amplitude/ {print ($3 < 0.02) ? "suma zgodna" : "suma rozna"}'
# oczekiwane: utwor_bass.wav
# oczekiwane: suma zgodna
# limit: 600
```

`sox -m` bez `-v` ścisza każde wejście (przy czterech o 1/4), dlatego wagi `-v 1` są jawne; drugie `sox -m` odejmuje od sumy oryginał (`-v -1`). Suma stemów odtwarza miks (w próbie z 01.10.2026 różnica ok. −25 dB poniżej
sygnału). Duża różnica oznacza zmienioną częstotliwość, przycięcie albo osobno znormalizowane stemy —
sprawdź to przed wysłaniem stemów realizatorowi. `--mp3` albo `--flac` zmniejsza pliki do odsłuchu.

## Dobre praktyki

- Ustawienia (model, `--shifts 0/2/3`) wybieraj na 3–20 s najtrudniejszego fragmentu
  (`ffmpeg -ss 60 -t 15 -i utwor.wav fragment.wav`), dopiero potem całość.
- Wiele utworów — jedno wywołanie (`demucs … muzyka/*.mp3`) albo API w jednym procesie: model ładuje
  się raz. Na wspólnym serwerze `nice -n 10`, `-j 1–4`, jeden duży proces zamiast kilku.
- Stemy dla realizatora: `--int24 --filename "{track}_{stem}.{ext}"`, bez osobnej normalizacji
  (zmieniłaby proporcje miksu), w notatce model, `--shifts`, tempo i tonacja.
- Separacja cudzego utworu nie daje prawa do publikacji wokalu ani podkładu.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| pobieranie z `dl.fbaipublicfiles.com`, `PermissionError` | wywołanie spoza nakładki | `demucs` z `bin/` albo `HF_HUB_CACHE` jak wyżej |
| werble i talerze w wokalu | trudny miks, szybki model | `-n htdemucs_ft --shifts 2` |
| fortepian w `other` | ograniczenie `htdemucs_6s` | inny model albo akceptacja |
| własny skrypt `demucs.api` próbuje pobierać | zmienną ustawia tylko nakładka | `HF_HUB_CACHE` w skrypcie |
| katalog wyniku pod inną nazwą | ścieżka zawiera nazwę modelu | `wyn/<model>/<utwór>/` albo `--filename` |
| pasek postępu w dziennikach | stderr | `2>/dev/null` i kontrola plików |

## Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| `scripts/sdr.py` | gdy trzeba liczbowo ocenić separację względem znanego źródła (przepis 2) |
| `references/zastosowania.md` | gdy zadanie to usunięcie muzyki spod mowy, nowy podkład pod wokal, karaoke, analiza rytmu z perkusji, wersja językowa filmu albo wsad przez API Pythona |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `demucs` · danaco-id-0493 · plik `SKILL.md`
