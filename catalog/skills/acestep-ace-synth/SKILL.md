---
name: acestep-ace-synth
description: "Muzyka i piosenki z tekstem po polsku na CPU, od koncepcji do utworu w celu dostawy: ACE-Step 1.5 (acestep.cpp, GGUF) — krok syntezy dźwięku renderuje kody audio modelem DiT i VAE do WAV 48 kHz, z --src-audio robi repaint odcinka i cover. Paczka uczy pętli: koncepcja brzmienia (nastrój, tempo, instrumentarium, struktura, związek z marką lub filmem), caption i tekst z sekcjami, warianty krótkie 10–20 s, ocena miarami (Audiobox CE/PQ, LUFS, widmo, cisza na końcu), wybór, pełny utwór, mastering do −14 LUFS (sieć) lub −23 LUFS (film). Używaj zawsze, gdy pada: muzyka do filmu lub reklamy, piosenka z tekstem, dżingiel, podkład, motyw marki, zrób utwór, popraw jeden takt. Podkład instrumentalny, pętla i efekt to python-stable-audio, lektor python-lektor-voxcpm."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-0477
  program: acestep-ace-synth
  dziedzina: dzwiek
  plik: SKILL.md
  wersja-programu: "acestep.cpp b7ba6d9 (2026-09-24)"
---

# acestep-ace-synth — muzyka od koncepcji do dostawy

`acestep-ace-synth` to krok syntezy dźwięku w potoku ACE-Step 1.5 (silnik C++ `acestep.cpp`, modele GGUF, CPU, bez sieci). Krok kodów audio (`acestep-ace-lm`)
zamienia opis i tekst na kody audio, krok syntezy dźwięku koduje warunek tekstowy, generuje latenty modelem DiT i dekoduje VAE do 48 kHz stereo.
Daje to, czego agent nie zrobi z głowy: piosenkę z wokalem, także po polsku, i utwór z formą (wstęp, zwrotka, refren, wybrzmienie).

Model nie ma jednak pomysłu ani gustu. Wynik jest tak dobry, jak koncepcja, którą mu dasz, i jak ocena, którą zrobisz po generowaniu.
Pierwsze losowanie jest zwykle poprawne i anonimowe. Ta paczka uczy całej pętli, a samo uruchomienie programu to jej najmniejsza część.

## Jak myśleć o zadaniu

1. **Koncepcja przed tagami.** Rdzeń w jednym zdaniu, złoża znaczeń marki lub filmu przełożone na brzmienie, trzy kierunki
   o różnych ideach, test (`references/sound-concept.md`, karta `assets/karta-brzmienia.yaml`). Błąd typowy: poprawna
   technicznie muzyka „epic cinematic”, która pasuje do każdej marki i do żadnej.
2. **Krótko, potem długo.** Warianty 10–20 s (jeden na kierunek), wybór, dopiero potem pełny utwór. Czas rośnie z długością
   (`references/measurements.md`), więc pełny utwór z niewybranego kierunku to najdroższy błąd.
3. **Miara uzupełnia słuch, której nie masz.** Nie odsłuchasz pliku, ale zmierzysz: Audiobox (CE, PQ), głośność LUFS, true peak, udział
   pasm, krawędź widma, ciszę na końcu (`scripts/ocena-wariantow.sh`). Miary odsiewają wady; o idei decydujesz Ty.
4. **Mastering na końcu i do celu.** Surowy wynik generatora jest blisko 0 dBFS. Do sieci −14 LUFS, do filmu −23 LUFS,
   pod lektorem −22 LUFS, z sufitem true peak mierzonym po limiterze (`scripts/dostawa.sh`).

## Kiedy `acestep-ace-synth`, a kiedy inny program

| Zadanie | Program |
|---|---|
| piosenka z tekstem, wokal, utwór z formą | `acestep-ace-lm` (krok kodów audio) i `acestep-ace-synth` (krok syntezy dźwięku) |
| poprawka jednego taktu lub wersu, wstęp, zakończenie, nowa aranżacja gotowego nagrania | `acestep-ace-synth --src-audio` |
| wiele zamówień bez ponownego ładowania modeli | `acestep-ace-server` |
| opis nagrania (tempo, tonacja, tekst) | `acestep-ace-understand` |
| podkład instrumentalny, pętla, efekt dźwiękowy | `python-stable-audio` |
| dokładna, powtarzalna melodia | `musescore`, `lilypond` z `sfizz_render` |
| lektor | `python-lektor-voxcpm` |
| film z muzyką, montaż na takty | `hyperframes`, `ffmpeg` |
| głośność bez kodu | `ffmpeg-normalize` |

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenia | `acestep-ace-lm` i `acestep-ace-synth`, modele w `/danaco-nexus/danaco-programs/models/muzyka/ace-step-1.5-gguf` (`--models`) |
| modele DiT | `acestep-v15-turbo` (8 kroków, domyślny), `-base`, `-sft`, warianty `xl-*` (do 5,3 GB, wolniej); `lego` tylko z `base` |
| modele LM | `acestep-5Hz-lm-1.7B-Q8_0.gguf` (domyślny), `…-4B-Q8_0.gguf` |
| wynik | WAV 48 kHz stereo (`wav16`, `wav24`, `wav32`) albo `mp3`; nazwa z dopisanym `0` (`p0.json` → `p00.wav`) |
| pamięć | szczyt ok. 3,3 GB (synteza), ok. 4 GB (LM) |
| czas | zależy od obciążenia serwera; zmierzone liczby w `references/measurements.md` |
| próby | `nice -n 10`, `timeout`, najwyżej 4–8 wątków (`OMP_NUM_THREADS`), jeden proces modelu naraz |

## Przepływ pracy (skrót)

1. **Karta brzmienia** (`assets/karta-brzmienia.yaml`): rdzeń, złoża, trzy kierunki, struktura w sekundach, `bpm`, tonacja, cel dostawy.
2. **Caption i tekst** (`references/tags-and-text.md`): opis po angielsku w kolejności gatunek, instrumenty, wokal, nastrój, tempo,
   produkcja; tekst z `[verse]`, `[chorus]` albo `[Instrumental]`. Zapisz `warianty.tsv` (wzór: `assets/warianty-wzor.tsv`).
3. **Warianty:** `bash "$SKILL_DIR/scripts/seria-wariantow.sh" warianty.tsv w` — dla każdego wiersza krok kodów audio, krok syntezy dźwięku i `w/NAZWA.wav`.
4. **Miary:** `bash "$SKILL_DIR/scripts/ocena-wariantow.sh" w/` — `miary.tsv` z CE, PQ, LUFS, true peak, pasmami, ciszą na końcu.
5. **Wybór:** progi z `references/quality-criteria.md`; wpis w karcie: wariant, ziarno, powód z liczbami.
6. **Pełny utwór:** ten sam opis i ziarna, `duration` docelowe, tekst rozszerzony do proporcji zwrotka-refren; poprawki odcinków repaintem.
7. **Dostawa:** `bash "$SKILL_DIR/scripts/dostawa.sh" utwor.wav siec` (lub `film`, `podklad`); wynik ZGODNY albo kod 1.

Szczegóły kroków, decyzje na rozwidleniach i budżet czasu: `references/workflow.md`.

## Pola żądania istotne dla syntezy

| Pole | Znaczenie |
|---|---|
| `output_format` | `wav16`, `wav24`, `wav32`, `mp3`; `wav` kończy się `FATAL: invalid output_format` |
| `synth_model`, `inference_steps`, `shift` | model DiT, liczba kroków (turbo 8), przesunięcie harmonogramu |
| `seed`, `lm_seed` | ziarna syntezy i etapu LM — dla powtarzalności oba, równe |
| `use_cot_caption` | zawsze `false` (domyślne `true` przepisuje opis na inny gatunek i język) |
| `bpm`, `keyscale` | wiążące tempo i tonacja; w samym `caption` nie wiążą |
| `task_type` | `text2music` (domyślnie), `repaint`, `cover`, `cover-nofsq`, `lego`, `extract`, `complete` |
| `repainting_start`, `repainting_end` | odcinek repaint w s; ujemny start dopisuje wstęp, koniec za długością — zakończenie |
| `audio_cover_strength` | siła cover 0–1 (0,5 to luźna struktura źródła) |

## Przepisy

### Przepis 1. Pełny potok: opis → kody → WAV

```bash przepis
M=/danaco-nexus/danaco-programs/models/muzyka/ace-step-1.5-gguf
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
# limit: 1800
```

Dziennik podaje czas każdego etapu (warunek, DiT na krok, VAE, kodowanie MP3). Z niego planuj dłuższe utwory.

### Przepis 2. Nieprawidłowy format wyniku

```bash przepis
printf '{"caption": "test", "output_format": "wav"}\n' > zly.json
kod=0; acestep-ace-synth --models /danaco-nexus/danaco-programs/models/muzyka/ace-step-1.5-gguf --request zly.json > blad.log 2>&1 || kod=$?
grep -o "invalid output_format 'wav'" blad.log; echo "kod=$kod"; test -e zly0.wav || echo "brak wyniku"
# oczekiwane: invalid output_format 'wav'
# oczekiwane: brak wyniku
```

### Przepis 3. Pomoc: tryby ze źródłem

```bash przepis
acestep-ace-synth --help > pomoc.txt 2>&1 || true  # opcja-spoza-pomocy: --help — wywołanie pomocy
grep -o -e '--src-audio' -e '--request' pomoc.txt | sort -u
# oczekiwane: --request
# oczekiwane: --src-audio
```

### Przepis 4. Miary wariantu: ocena, głośność, widmo

```bash przepis
sox -n -r 48000 -c 2 -b 16 a.wav synth 6 pinknoise vol -12dB
sox -n -r 48000 -c 2 -b 16 b.wav synth 6 sine 220 vol -12dB
OMP_NUM_THREADS=4 bash "$SKILL_DIR/scripts/ocena-wariantow.sh" a.wav b.wav > tabela.txt
head -1 tabela.txt | tr '\t' '\n' | grep -c -e '^CE$' -e '^PQ$' -e '^lufs$' -e '^cisza_konca_s$'
wc -l < miary.tsv
# oczekiwane: 4
# oczekiwane: 3
# limit: 900
```

### Przepis 5. Dostawa: mastering do celu z kontrolą

```bash przepis
sox -n -r 48000 -c 2 -b 16 we.wav synth 8 pinknoise vol -3dB
OMP_NUM_THREADS=4 bash "$SKILL_DIR/scripts/dostawa.sh" we.wav film wy.wav | tail -1
bash "$SKILL_DIR/scripts/dostawa.sh" we.wav niewiadomy wy2.wav 2>&1 | grep -o 'Nieznany cel' || true
# oczekiwane: ZGODNY
# oczekiwane: Nieznany cel
# limit: 600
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

Repaint (20,9 s, 3,3 GB): poza odcinkiem 5–10 s różnica −83…−86 dB (praktycznie identyczne), w odcinku +0,9 dB (nowa treść);
tak poprawia się jeden nieudany takt albo wers lub zakończenie, które urywa się za wcześnie. Cover (`"task_type": "cover"`,
`"audio_cover_strength": 0.5`, 20,6 s): różnica +0,4…+3 dB w całym utworze, nowa aranżacja z luźną strukturą źródła.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `FATAL: invalid output_format 'wav'` | brak głębi w nazwie formatu | `wav16`, `wav24`, `wav32`, `mp3` |
| wynik pod inną nazwą | dopisane `0` | czytaj `Wrote …` z dziennika |
| przester przy 0 dBFS | wynik bez masteringu | `scripts/dostawa.sh` |
| `lego` nie działa | turbo i sft go nie obsługują | `acestep-v15-base` |
| repaint zmienia całe nagranie | źródło MP3 (straty kodowania ok. −34 dB) | źródło WAV |
| przeciążony serwer | kilka modeli naraz | jeden proces, `nice -n 10`, `timeout` |

Dalsze objawy i naprawy: `references/diagnosis.md`.

## Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| `references/sound-concept.md` | zanim napiszesz pierwszy tag: rdzeń, złoża, kierunki, nastrój na parametry, związek z filmem |
| `references/tags-and-text.md` | pisanie caption i tekstu z sekcjami, polski śpiew, długość tekstu do długości utworu |
| `references/workflow.md` | kolejność kroków, budżet czasu, wybór modelu, integracje z innymi programami |
| `references/quality-criteria.md` | progi liczbowe wyboru wariantu i dostawy, lista kontrolna przed oddaniem |
| `references/measurements.md` | czasy generowania i oceny ACE-Step wobec Stable Audio i MusicGen na tych samych opisach |
| `references/common-agent-mistakes.md` | czego agent zwykle nie robi i jak to naprawić |
| `references/diagnosis.md` | objaw, przyczyna, naprawa |
| `scripts/seria-wariantow.sh` | seria wariantów z `warianty.tsv`: krok kodów audio, krok syntezy dźwięku, czasy |
| `scripts/ocena-wariantow.sh` | tabela miar wariantów (Audiobox, LUFS, true peak, widmo, cisza na końcu) |
| `scripts/widmo.py` | miary techniczne bez Audiobox: LUFS, true peak, próbki obcięte, pasma, krawędź widma, cisza na końcu |
| `scripts/dostawa.sh`, `scripts/dostawa.py` | mastering do celu sieci, filmu lub podkładu pod lektora z kontrolą wyniku |
| `scripts/roznica.py` | kontrola, że repaint zmienił tylko zaznaczony odcinek, albo siła cover |
| `assets/karta-brzmienia.yaml` | karta koncepcji do wypełnienia przed generowaniem |
| `assets/warianty-wzor.tsv` | wzór pliku wariantów z trzema kierunkami |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `acestep-ace-synth` · danaco-id-0477 · plik `SKILL.md`
