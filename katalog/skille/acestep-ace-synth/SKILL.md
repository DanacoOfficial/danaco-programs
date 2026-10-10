---
name: acestep-ace-synth
description: "Drugi etap generowania muzyki ACE-Step 1.5 w silniku C++ acestep.cpp (GGUF, CPU, bez sieci): z wzbogaconego żądania z kodami audio (wynik acestep-ace-lm) renderuje dźwięk modelem DiT i dekoderem VAE do WAV 16/24/32 bit albo MP3; z --src-audio robi cover (nowa aranżacja) i repaint (przegenerowanie wybranego odcinka) gotowego nagrania bez etapu 1. Używaj zawsze, gdy trzeba zamienić żądanie z kodami na plik muzyki, poprawić jeden takt albo wers piosenki, dopisać wstęp lub zakończenie albo zrobić nową aranżację utworu. Opis i tekst na kody przygotowuje acestep-ace-lm, usługę HTTP daje acestep-ace-server, instrumentalne tła python-stable-audio."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0477
  program: acestep-ace-synth
  dziedzina: dzwiek
  plik: SKILL.md
  wersja-programu: "acestep.cpp b7ba6d9 (2026-09-24)"
---

# acestep-ace-synth — kody audio na dźwięk, cover i repaint

`acestep-ace-synth` (`/danaco-nexus/danaco-programs/bin/acestep-ace-synth`) to etap 2 potoku ACE-Step
1.5: koduje warunek tekstowy (Qwen3-Embedding), dekoduje kody audio, generuje latenty modelem DiT
(`synth_model`, domyślnie `acestep-v15-turbo-Q8_0.gguf`, 8 kroków) i dekoduje je VAE do 48 kHz stereo.
Wynik ma dopisane `0` przed rozszerzeniem (`podklad0.json` → `podklad00.wav`). Modele ładuje
i zwalnia pojedynczo (szczyt ok. 3,3 GB). Czas: ok. 15 s na 10 s muzyki przy wolnym serwerze, 43 s
przy obciążonym (DiT ok. 6 s, VAE ok. 5–12 s).

Modele DiT w `/danaco-nexus/danaco-programs/modele/muzyka/ace-step-1.5-gguf`: `acestep-v15-turbo`
(szybki), `-base`, `-sft`, warianty `xl-*` (do 5,3 GB, wyższa jakość, wolniej); `lego` wymaga `base`.

## Kiedy `acestep-ace-synth`, a kiedy inny program

| Zadanie | Program |
|---|---|
| render żądania z kodami audio | `acestep-ace-synth` |
| przygotowanie kodów z opisu i tekstu | `acestep-ace-lm` |
| poprawka odcinka, wstęp, zakończenie, nowa aranżacja | `acestep-ace-synth --src-audio` |
| wiele zadań bez ponownego ładowania | `acestep-ace-server` |
| instrumentalne tła | `python-stable-audio` |
| mastering, LUFS | `ffmpeg-normalize`, `python-dzwiek` |

## Pola żądania istotne dla syntezy

| Pole | Znaczenie |
|---|---|
| `output_format` | `wav16`, `wav24`, `wav32`, `mp3`; `wav` kończy się `FATAL: invalid output_format` |
| `synth_model`, `inference_steps`, `shift` | model DiT, liczba kroków (turbo 8), przesunięcie harmonogramu |
| `seed` | ziarno DiT |
| `task_type` | `text2music` (domyślnie), `repaint`, `cover`, `cover-nofsq`, `lego`, `extract`, `complete` |
| `repainting_start`, `repainting_end` | odcinek repaint w s; ujemny start dopisuje wstęp, koniec za długością — zakończenie |
| `audio_cover_strength` | siła cover 0–1 (0,5 to luźna struktura źródła) |

## Przepisy

### Przepis 1. Pełny potok: opis → kody → WAV

```bash przepis
M=/danaco-nexus/danaco-programs/modele/muzyka/ace-step-1.5-gguf
cat > p.json <<'EOF'
{"caption": "calm acoustic piano, slow tempo", "lyrics": "[Instrumental]", "duration": 6, "inference_steps": 8,
 "shift": 3.0, "use_cot_caption": false, "seed": 7, "lm_seed": 7, "bpm": 80, "keyscale": "C major",
 "lm_model": "acestep-5Hz-lm-1.7B-Q8_0.gguf", "synth_model": "acestep-v15-turbo-Q8_0.gguf", "output_format": "wav16"}
EOF
OMP_NUM_THREADS=4 nice -n 10 acestep-ace-lm --models $M --request p.json > lm.log 2>&1
OMP_NUM_THREADS=4 nice -n 10 acestep-ace-synth --models $M --request p0.json > syn.log 2>&1
grep -o 'All done' syn.log; ffprobe -v error -show_entries stream=sample_rate,channels -of csv=p=0 p00.wav
# oczekiwane: All done
# oczekiwane: 48000,2
# limit: 900
```

Dziennik podaje czas każdego etapu (warunek, DiT na krok, VAE, kodowanie MP3) — z niego planuj dłuższe
utwory, bo DiT i VAE rosną z długością. Kontrola wyniku: `ffprobe`, głośność (`ffmpeg -af ebur128`;
próba z polskim tekstem dała −13,6 LUFS, `max_volume` 0,0 dB — przed publikacją normalizuj
`ffmpeg-normalize`).

### Przepis 2. Nieprawidłowy format wyniku

```bash przepis
printf '{"caption": "test", "output_format": "wav"}\n' > zly.json
kod=0; acestep-ace-synth --models /danaco-nexus/danaco-programs/modele/muzyka/ace-step-1.5-gguf --request zly.json > blad.log 2>&1 || kod=$?
grep -o "invalid output_format 'wav'" blad.log; echo "kod=$kod"; test -e zly0.wav || echo "brak wyniku"
# oczekiwane: invalid output_format 'wav'
# oczekiwane: brak wyniku
```

### Przepis 3. Pomoc: tryby ze źródłem

```bash przepis
acestep-ace-synth --help > pomoc.txt 2>&1 || true
grep -o -e '--src-audio' -e '--request' pomoc.txt | sort -u
# oczekiwane: --request
# oczekiwane: --src-audio
```

## Repaint i cover gotowego nagrania

Oba tryby pomijają etap LM; długość wyniku = długość źródła. Źródło najlepiej WAV (`output_format: wav16`).

```bash
cat > repaint.json <<'EOF'
{"task_type": "repaint", "caption": "polish indie pop, female vocal, guitar solo", "lyrics": "[verse]\n…",
 "vocal_language": "pl", "repainting_start": 5.0, "repainting_end": 10.0, "inference_steps": 8,
 "shift": 3.0, "seed": 7, "synth_model": "acestep-v15-turbo-Q8_0.gguf", "output_format": "wav16"}
EOF
nice -n 10 timeout 900 acestep-ace-synth --models $M --src-audio piosenka.wav --request repaint.json
python-dzwiek "$SKILL_DIR/scripts/roznica.py" piosenka.wav repaint0.wav 0-4 6-9 11-14
```

Repaint (20,9 s, 3,3 GB): poza odcinkiem 5–10 s różnica −83…−86 dB (praktycznie identyczne), w odcinku
+0,9 dB (nowa treść) — tak poprawia się jeden nieudany takt albo wers. Cover (`"task_type": "cover"`,
`"audio_cover_strength": 0.5`, 20,6 s): różnica +0,4…+3 dB w całym utworze, nowa aranżacja z luźną
strukturą źródła.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `FATAL: invalid output_format 'wav'` | brak głębi w nazwie formatu | `wav16`, `wav24`, `wav32`, `mp3` |
| wynik pod inną nazwą | dopisane `0` | czytaj `Wrote …` z dziennika |
| przester przy 0 dBFS | wynik bez normalizacji | `ffmpeg-normalize` |
| `lego` nie działa | turbo i sft go nie obsługują | `acestep-v15-base` |
| repaint zmienia całe nagranie | źródło MP3 (straty kodowania ok. −34 dB) | źródło WAV |
| przeciążony serwer | kilka modeli naraz | jeden proces, `nice -n 10`, `timeout` |

## Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| `scripts/roznica.py` | gdy trzeba sprawdzić, że repaint zmienił tylko zaznaczony odcinek, albo ocenić siłę cover |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `acestep-ace-synth` · danaco-id-0477 · plik `SKILL.md`
