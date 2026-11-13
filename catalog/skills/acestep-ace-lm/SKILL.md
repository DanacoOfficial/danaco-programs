---
name: acestep-ace-lm
description: "Pierwszy etap generowania muzyki ACE-Step 1.5 w silniku C++ acestep.cpp (GGUF, CPU, bez sieci): z żądania JSON z opisem stylu, tekstem piosenki, tempem i tonacją model językowy 5Hz tworzy wzbogacone żądanie z kodami audio dla acestep-ace-synth. Używaj zawsze, gdy trzeba wygenerować piosenkę albo podkład z opisu (także z polskim tekstem), ustalić tempo, tonację i ziarno, sprawdzić przed kosztowną syntezą, co model zrozumiał z opisu. Dźwięk z kodów renderuje acestep-ace-synth, stałą usługę HTTP daje acestep-ace-server, instrumentalne tła python-stable-audio, nuty i dokładne melodie musescore z sfizz_render."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-0475
  program: acestep-ace-lm
  dziedzina: dzwiek
  plik: SKILL.md
  wersja-programu: "acestep.cpp b7ba6d9 (2026-09-24)"
---

# acestep-ace-lm — opis i tekst na kody audio

`acestep-ace-lm` (`/danaco-nexus/danaco-programs/bin/acestep-ace-lm`, acestep.cpp na ggml) to krok kodów audio
dwukrokowego potoku ACE-Step 1.5: czyta żądanie JSON, uruchamia model językowy 5Hz i zapisuje obok
**wzbogacone żądanie** z dopisanym `0` przed rozszerzeniem (`podklad.json` → `podklad0.json`) —
z tekstem piosenki, tempem, tonacją i kodami audio. Plik wejściowy zostaje bez zmian. Krok syntezy dźwięku to
`acestep-ace-synth` (`podklad0.json` → `podklad00.wav`).

Modele: `/danaco-nexus/danaco-programs/models/muzyka/ace-step-1.5-gguf` (`--models`):
`acestep-5Hz-lm-1.7B-Q8_0.gguf` (2,0 GB, domyślny wybór) i `acestep-5Hz-lm-4B-Q8_0.gguf` (4,5 GB).
CPU, bez sieci; szczyt pamięci ok. 4 GB. Czas: 6–14 s przy wolnym serwerze, 56 s przy obciążonym
(8 s podkładu, 38 kodów).

## Kiedy `acestep-ace-lm`, a kiedy inny program

| Zadanie | Program |
|---|---|
| piosenka albo podkład z opisu (krok kodów audio) | `acestep-ace-lm`, potem `acestep-ace-synth` |
| wiele zamówień pod rząd bez ponownego ładowania modeli | `acestep-ace-server` |
| cover i repaint gotowego nagrania (bez kroku kodów audio) | `acestep-ace-synth --src-audio` |
| instrumentalne tło, efekty | `python-stable-audio` |
| dokładna melodia i akordy | `musescore`, `lilypond` + `sfizz_render` |
| lektor | `python-lektor-voxcpm`, `piper` |

## Pola żądania

| Pole | Znaczenie |
|---|---|
| `caption` | opis stylu (jedyne pole konieczne) |
| `lyrics` | tekst z sekcjami `[verse]`, `[chorus]`; podkład: `[Instrumental]` — bez pola model sam dopisze tekst |
| `duration` | długość w sekundach; 15 s mieści tylko refren, zwrotka z refrenem to 30–60 s |
| `vocal_language` | `pl` dla polskiego śpiewu |
| `use_cot_caption` | **zawsze `false`** — domyślne `true` przepisuje opis na inny styl i język |
| `bpm`, `keyscale` | wiążące tempo i tonacja; tempo z `caption` nie jest wiążące |
| `seed`, `lm_seed` | ziarna syntezy i etapu LM — do powtarzalności oba |
| `lm_model`, `synth_model` | nazwy plików GGUF w `--models` |
| `inference_steps`, `shift`, `output_format` | parametry kroku syntezy dźwięku (`wav16`, `wav24`, `wav32`, `mp3`) |

Z `use_cot_caption: true` opis „spokojny instrumentalny podkład fortepianowy, wolne tempo” został
przepisany na „energetic… Balkan… 125 bpm”; bez pól `bpm`/`keyscale` model wybrał 136 bpm i A-moll
mimo „100 bpm” w opisie.

## Przepisy

### Przepis 1. Podkład instrumentalny z zachowanym opisem

```bash przepis
cat > podklad.json <<'EOF'
{"caption": "calm acoustic piano, slow tempo, warm", "lyrics": "[Instrumental]", "duration": 8,
 "inference_steps": 8, "shift": 3.0, "use_cot_caption": false, "seed": 42, "lm_seed": 42,
 "bpm": 80, "keyscale": "C major", "lm_model": "acestep-5Hz-lm-1.7B-Q8_0.gguf",
 "synth_model": "acestep-v15-turbo-Q8_0.gguf", "output_format": "wav16"}
EOF
OMP_NUM_THREADS=4 nice -n 10 acestep-ace-lm --models /danaco-nexus/danaco-programs/models/muzyka/ace-step-1.5-gguf --request podklad.json > lm.log 2>&1
jq -r '"\(.caption) | \(.bpm) | \(.keyscale) | kody=\(.audio_codes | length > 0)"' podklad0.json
grep -o 'Wrote [^ ]*' lm.log
# oczekiwane: calm acoustic piano, slow tempo, warm | 80 | C major | kody=true
# oczekiwane: Wrote podklad0.json
# limit: 900
```

Przed syntezą zawsze przeczytaj `podklad0.json`: `caption`, `lyrics`, `bpm`, `keyscale` to dokładnie
to, co zagra krok syntezy dźwięku. Nazwę wyniku czytaj z wiersza `Wrote …` dziennika.

### Przepis 2. Pomoc i obowiązkowe argumenty

```bash przepis
acestep-ace-lm --help > pomoc.txt 2>&1 || true
grep -o -e '--request' -e '--models' pomoc.txt | sort -u
# oczekiwane: --models
# oczekiwane: --request
```

### Przepis 3. Brak pliku żądania

```bash przepis
kod=0; acestep-ace-lm --models /danaco-nexus/danaco-programs/models/muzyka/ace-step-1.5-gguf --request brak.json > blad.log 2>&1 || kod=$?
echo "kod=$kod"; test -e brak0.json || echo "brak wyniku"
# oczekiwane: brak wyniku
```

W skryptach sprawdzaj kod wyjścia i istnienie `…0.json`, zanim uruchomisz syntezę.

## Piosenka z polskim tekstem

```bash
cat > piosenka.json <<'EOF'
{"caption": "polish indie pop, female vocal, acoustic guitar, warm",
 "lyrics": "[verse]\nRano kawa i deszcz za oknem\n[chorus]\nŚpiewamy razem, nie boimy się\n",
 "duration": 30, "vocal_language": "pl", "use_cot_caption": false, "seed": 42, "lm_seed": 42,
 "bpm": 100, "keyscale": "C major", "inference_steps": 8, "shift": 3.0,
 "lm_model": "acestep-5Hz-lm-1.7B-Q8_0.gguf", "synth_model": "acestep-v15-turbo-Q8_0.gguf", "output_format": "mp3"}
EOF
nice -n 10 timeout 900 acestep-ace-lm --models $M --request piosenka.json && nice -n 10 timeout 900 acestep-ace-synth --models $M --request piosenka0.json
```

Na 15 s model zaśpiewał wyraźnie tylko refren (transkrypcja: „Śpiewamy razem, nie bójmy się”).
Treść wokalu sprawdzaj transkrypcją `parakeet` albo `whisperx`; polską wymowę zawsze odsłuchuje człowiek.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| inny gatunek i język niż w opisie | `use_cot_caption` domyślnie `true` | `"use_cot_caption": false` |
| inne tempo i tonacja | tempo tylko w `caption` | pola `bpm`, `keyscale` |
| model dopisał własny tekst | brak `lyrics` | `[Instrumental]` albo własny tekst |
| tekst ucięty | `duration` za krótkie | 30–60 s na zwrotkę z refrenem |
| inny wynik przy powtórce | losowe ziarna | `seed` i `lm_seed` |
| serwer przeciążony | kilka procesów modeli naraz | jeden proces, `nice -n 10`, `timeout` |

Wygenerowana muzyka podlega zasadom platform dotyczącym treści z AI; w opisie nie naśladuj chronionych
utworów ani głosów konkretnych wykonawców.

## Pliki paczki

Paczka składa się wyłącznie z tego pliku `SKILL.md`; wszystkie przepisy są powyżej.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `acestep-ace-lm` · danaco-id-0475 · plik `SKILL.md`
