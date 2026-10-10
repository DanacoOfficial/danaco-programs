---
name: acestep-ace-understand
description: "Opisuje istniejące nagranie muzyczne modelami ACE-Step 1.5 w silniku C++ acestep.cpp (GGUF, CPU, bez sieci): koduje dźwięk do kodów audio i model językowy 5Hz zwraca JSON z opisem stylu, tempem, tonacją, językiem i tekstem — punkt wyjścia do cover albo repaint w acestep-ace-synth. Używaj, gdy trzeba zgrubnie opisać styl utworu jako inspirację dla nowej aranżacji albo przygotować żądanie ACE-Step z gotowego nagrania. Nie używaj do kontroli treści wokalu ani dokładnego tempa: model zmyśla tekst i liczby — tekst spisują parakeet i whisperx, tempo i tonację mierzy python-dzwiek."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0478
  program: acestep-ace-understand
  dziedzina: dzwiek
  plik: SKILL.md
  wersja-programu: "acestep.cpp b7ba6d9 (2026-09-24)"
---

# acestep-ace-understand — opis nagrania przez ACE-Step

`acestep-ace-understand` (`/danaco-nexus/danaco-programs/bin/acestep-ace-understand`) zamienia
nagranie (`--src-audio`) na kody audio i prosi model językowy 5Hz o opis w polach żądania ACE-Step:
`caption`, `bpm`, `keyscale`, `duration`, `vocal_language`, `lyrics`. Wynik zapisuje do pliku `-o`.
Modele z `--models /danaco-nexus/danaco-programs/modele/muzyka/ace-step-1.5-gguf`. Szczyt pamięci ok.
3,9 GB. Czas: 72 s dla 15 s utworu przy wolnym serwerze; przy obciążonym (load ponad 150) ponad 600 s.

## Wiarygodność

Na własnym, wygenerowanym utworze (polski indie pop, 100 bpm, 15 s) model opisał „energetic,
high-octane synth-pop… four-on-the-floor”, `bpm 130`, `duration 39.0`, `vocal_language no` i **zmyślony
tekst po norwesku**. Wynik traktuj jak luźną inspirację stylu, nigdy jak pomiar.

| Potrzeba | Program |
|---|---|
| opis stylu jako inspiracja dla cover/repaint | `acestep-ace-understand` |
| co jest śpiewane | `parakeet`, `whisperx` |
| tempo, uderzenia, tonacja | `python-dzwiek` (beat_this, essentia), `aubio` |
| odcisk i duplikaty | `fpcalc` |
| nowa aranżacja albo poprawka odcinka | `acestep-ace-synth --src-audio` |

## Przepisy

### Przepis 1. Pomoc i opcje

```bash przepis
acestep-ace-understand --help > pomoc.txt 2>&1 || true
grep -o -e '--src-audio' -e '--models' pomoc.txt | sort -u
# oczekiwane: --models
# oczekiwane: --src-audio
```

### Przepis 2. Brak pliku źródłowego

```bash przepis
kod=0; acestep-ace-understand --models /danaco-nexus/danaco-programs/modele/muzyka/ace-step-1.5-gguf --src-audio brak.wav -o opis.json > blad.log 2>&1 || kod=$?
test -e opis.json || echo "brak wyniku, kod=$kod"
# oczekiwane: brak wyniku
```

Sprawdzaj kod wyjścia i istnienie pliku `-o` przed dalszym użyciem.

### Przepis 3. Brak katalogu modeli

```bash przepis
sox -n -r 48000 -c 2 -b 16 ton.wav synth 2 sine 440 2>/dev/null
kod=0; acestep-ace-understand --models /danaco-nexus/danaco-cache/brak-modeli --src-audio ton.wav -o opis.json > blad.log 2>&1 || kod=$?
test -e opis.json || echo "brak wyniku"
# oczekiwane: brak wyniku
```

### Przepis 4. Opis nagrania

```bash przepis-bez-uruchomienia
# powód: przy obciążonym serwerze trwa ponad 600 s i zajmuje 3,9 GB pamięci; uruchamiaj ręcznie, pojedynczo
M=/danaco-nexus/danaco-programs/modele/muzyka/ace-step-1.5-gguf
OMP_NUM_THREADS=4 nice -n 10 timeout 1800 acestep-ace-understand --models $M --src-audio utwor.wav -o opis.json
jq -c '{caption, bpm, keyscale, duration, vocal_language}' opis.json
```

Wynik można po korekcie (prawdziwe tempo z `python-dzwiek`, tekst z transkrypcji) wykorzystać jako
żądanie dla `acestep-ace-synth --src-audio` z `task_type` `cover` albo `repaint`.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| tekst w obcym języku, inne tempo, inna długość | model zmyśla | transkrypcja i pomiar innymi programami |
| przekroczony limit czasu | obciążony serwer | `timeout 1800`, jeden proces modelu naraz |
| brak pliku wyniku przy kodzie 0 | błąd wczytania wejścia | sprawdzaj istnienie `-o` |

## Pliki paczki

Paczka składa się wyłącznie z tego pliku `SKILL.md`; wszystkie przepisy są powyżej.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `acestep-ace-understand` · danaco-id-0478 · plik `SKILL.md`
