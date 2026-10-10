---
name: python-glos-konwersja
description: "Zmienia barwę głosu w gotowym nagraniu bez zmiany treści (konwersja głosu Seed-VC, zero-shot z próbki 5–15 s, offline na CPU): wariant szybki bez F0 (22 050 Hz) i wariant z F0 i automatycznym dopasowaniem wysokości (44 100 Hz), korekta długości i przesunięcie o półtony; skrypt paczki sam przygotowuje katalog roboczy z modelami. Używaj zawsze, gdy pada: zmień głos w tym nagraniu na głos z próbki, dubbing jednym głosem bez ponownego nagrania, nadaj lektorowi barwę wybranej osoby (za jej zgodą), zamień wokal w śpiewie na inny głos. To nie synteza mowy z tekstu: lektora z tekstu dają lektor-audio8, lektor-moss-nano, python-lektor-chatterbox i piper, samą wysokość i tempo zmienia rubberband-r3, odszumianie deep-filter."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (praca offline, HF_HUB_OFFLINE=1); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0521
  program: python-glos-konwersja
  dziedzina: dzwiek
  plik: SKILL.md
  wersja-programu: "Seed-VC (torch 2.14.0+cpu, torchaudio 2.11.0+cpu)"
---

# python-glos-konwersja

Środowisko Pythona z kodem Seed-VC. Model konwersji głosu przyjmuje istniejące nagranie (treść, intonacja,
czas) i krótką próbkę głosu docelowego, po czym oddaje to samo nagranie barwą głosu z próbki — bez treningu.
Głos osoby trzeciej konwertujesz wyłącznie za jej zgodą, a treść syntetyczną w materiałach publicznych oznaczasz.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `python-glos-konwersja` → `/danaco-nexus/danaco-programs/dzwiek/konwersja-glosu/srodowisko/bin/python` |
| kod Seed-VC | `/danaco-nexus/danaco-programs/dzwiek/konwersja-glosu/seed-vc/program/inference.py` |
| modele | `/danaco-nexus/danaco-programs/modele/lektor/seed-vc/` (DiT, konfiguracje `.yml`) i `…/checkpoints/` (2,9 GB modeli pomocniczych: CAMPPlus, HiFT, wav2vec2-xls-r-300m, RMVPE, BigVGAN 44 kHz, Whisper) |
| wersje | torch 2.14.0+cpu, torchaudio 2.11.0+cpu z torchcodec (zapis WAV działa bez obejść), librosa |
| Applio/RVC | kod w `…/konwersja-glosu/applio/program`; wymaga wytrenowanego modelu głosu `.pth`, których na serwerze nie ma |
| czas | wariant szybki: RTF ok. 3 na wolnym serwerze, przy obciążeniu ok. 90 nagranie 5,7 s trwało 1,5–2 min |

## Kiedy co innego

| Zadanie | Program |
|---|---|
| lektor z tekstu (z klonem głosu z próbki) | `lektor-audio8`, `lektor-moss-nano`, `python-lektor-chatterbox` |
| szybki lektor polski bez klonu | `piper` |
| zmiana tylko wysokości albo tempa, bez zmiany tożsamości głosu | `rubberband-r3` |
| odszumienie nagrania lub próbki przed konwersją | `deep-filter` |
| oddzielenie wokalu od muzyki przed konwersją śpiewu | `demucs` |
| kontrola, czy konwersja nie zmieniła słów | `whisperx` |

## Warianty modelu

| Wariant (`konwertuj.sh`) | Checkpoint i konfiguracja | Wynik | Kiedy |
|---|---|---|---|
| `szybki` (domyślny) | `DiT_uvit_tat_xlsr_ema.pth` + `config_dit_mel_seed_uvit_xlsr_tiny.yml` | 22 050 Hz | próby, mowa konwersacyjna |
| `f0` | `DiT_seed_v2_uvit_whisper_base_f0_44k_bigvgan_pruned_ft_ema_v2.pth` + `config_dit_mel_seed_uvit_whisper_base_f0_44k.yml`, `--f0-condition True --auto-f0-adjust True` | 44 100 Hz | wersja końcowa, śpiew, wyrazista intonacja; ok. 4 razy więcej czasu CPU |

Opcje `inference.py`: `--source`, `--target`, `--output KATALOG`, `--checkpoint`, `--config`, `--diffusion-steps`
(domyślnie 30; 10–15 to sprawdzony kompromis), `--length-adjust` (1.0 = długość źródła), `--inference-cfg-rate`
(0.7), `--f0-condition`, `--auto-f0-adjust`, `--semi-tone-shift N`, `--fp16 False` (na CPU zawsze).

## Przepisy

### Środowisko i modele są na miejscu

```bash przepis
python-glos-konwersja -c 'import torch, torchaudio, librosa; print("torch", torch.__version__)'
M=/danaco-nexus/danaco-programs/modele/lektor/seed-vc
test -s "$M/DiT_uvit_tat_xlsr_ema.pth" && test -s "$M/checkpoints/hf_cache/models--facebook--wav2vec2-xls-r-300m/refs/main" && echo modele-gotowe
# oczekiwane: torch 2.14
# oczekiwane: modele-gotowe
```

### Konwersja barwy z kontrolą wysokości

Dane próby tworzy lektor (`lektor-moss-nano`), a próbkę „innego głosu” — ten sam lektor przesunięty o 7 półtonów.

```bash przepis
# limit: 900
LEKTOR_WATKI=4 lektor-moss-nano --text "Dzień dobry, tu biuro obsługi klienta. W czym mogę pomóc?" --out zrodlo.wav --seed 1 > /dev/null 2>&1
LEKTOR_WATKI=4 lektor-moss-nano --text "To jest próbka mojego głosu, nagrana spokojnie i wyraźnie." --out glos.wav --seed 7 > /dev/null 2>&1
rubberband-r3 -q -p 7 -F glos.wav cel.wav 2> /dev/null
OMP_NUM_THREADS=4 sh "$SKILL_DIR/scripts/konwertuj.sh" zrodlo.wav cel.wav wynik.wav szybki
OMP_NUM_THREADS=4 python-glos-konwersja "$SKILL_DIR/scripts/f0.py" zrodlo.wav cel.wav wynik.wav
# oczekiwane: czestotliwosc=22050
# oczekiwane: blizej-celu
```

Pomiar 10.10.2026: F0 źródła 128 Hz, celu 189 Hz, wyniku 195 Hz; długość wyniku równa źródłu (5,68 s).
Wcześniejsza próba (01.10.2026): polski lektor kobiecy 198 Hz z próbką męską 112 Hz dał 118,6 Hz (szybki)
i 113,9 Hz (F0, 44,1 kHz), a `whisperx` potwierdził treść — z jedną zmianą słowa („W czym” → „Czy”), dlatego
transkrypcja kontrolna jest obowiązkowa.

### Błędne wywołania skryptu

```bash przepis
k=0; sh "$SKILL_DIR/scripts/konwertuj.sh" brak.wav brak2.wav x.wav 2> e1.txt || k=$?; echo "brak-pliku=$k"; cat e1.txt
touch a.wav b.wav
k=0; sh "$SKILL_DIR/scripts/konwertuj.sh" a.wav b.wav x.wav inny 2> e2.txt || k=$?; echo "zly-wariant=$k"
# oczekiwane: brak-pliku=1
# oczekiwane: Brak pliku: brak.wav
# oczekiwane: zly-wariant=64
```

### Wariant z F0 do wersji końcowej

```bash przepis-bez-uruchomienia
# powód: ok. 4 razy więcej czasu CPU niż wariant szybki; sprawdzony 01.10.2026 (44 100 Hz, F0 113,9 Hz przy celu 112 Hz)
nice -n 19 sh "$SKILL_DIR/scripts/konwertuj.sh" zrodlo.wav glos.wav wynik-44k.wav f0 15
```

### Wywołanie inference.py bez skryptu (opcje dodatkowe)

```bash przepis-bez-uruchomienia
# powód: ilustracja opcji --length-adjust i --semi-tone-shift; wymaga przygotowanego katalogu z dowiązaniami
# opcja-spoza-pomocy: --source — python-glos-konwersja inference.py --help (Seed-VC)
# opcja-spoza-pomocy: --target — python-glos-konwersja inference.py --help (Seed-VC)
# opcja-spoza-pomocy: --output — python-glos-konwersja inference.py --help (Seed-VC)
# opcja-spoza-pomocy: --checkpoint — python-glos-konwersja inference.py --help (Seed-VC)
# opcja-spoza-pomocy: --config — python-glos-konwersja inference.py --help (Seed-VC)
# opcja-spoza-pomocy: --f0-condition — python-glos-konwersja inference.py --help (Seed-VC)
# opcja-spoza-pomocy: --semi-tone-shift — python-glos-konwersja inference.py --help (Seed-VC)
# opcja-spoza-pomocy: --length-adjust — python-glos-konwersja inference.py --help (Seed-VC)
# opcja-spoza-pomocy: --diffusion-steps — python-glos-konwersja inference.py --help (Seed-VC)
# opcja-spoza-pomocy: --fp16 — python-glos-konwersja inference.py --help (Seed-VC)
P=/danaco-nexus/danaco-programs; M=$P/modele/lektor/seed-vc
mkdir -p vc && cd vc && ln -sfn $M/checkpoints checkpoints && ln -sfn $P/dzwiek/konwersja-glosu/seed-vc/program/configs configs
python-glos-konwersja $P/dzwiek/konwersja-glosu/seed-vc/program/inference.py --source ../zrodlo.wav --target ../glos.wav \
  --output wynik --checkpoint $M/DiT_seed_v2_uvit_whisper_base_f0_44k_bigvgan_pruned_ft_ema_v2.pth \
  --config $M/config_dit_mel_seed_uvit_whisper_base_f0_44k.yml --f0-condition True --semi-tone-shift 3 \
  --length-adjust 1.1 --diffusion-steps 15 --fp16 False
```

## Procedura dla zlecenia

1. Zgoda osoby, której głos jest celem (pisemna, z zakresem użycia).
2. Próbka docelowa: 5–15 s czystej mowy bez muzyki i pogłosu (najpierw `deep-filter`); źródło czyste
   (przy śpiewie najpierw `demucs`).
3. Próba wariantem `szybki`, odsłuch; wersja końcowa wariantem `f0`.
4. Kontrola: długość (`soxi -D`), wysokość (`scripts/f0.py`), treść (`whisperx --language pl`), odsłuch człowieka.
5. Głośność (`ffmpeg-normalize`) i dostawa; jeden proces konwersji naraz, z `nice`.

## Pułapki

- `inference.py` szuka `./checkpoints` i `./configs` względem katalogu bieżącego — bez nich `FileNotFoundError: configs/hifigan.yml`
  albo pobieranie modeli; `konwertuj.sh` zakłada dowiązania w katalogu tymczasowym.
- Serwer ma `HF_HUB_OFFLINE=1`: brak pliku modelu kończy się `LocalEntryNotFoundError`, nie pobraniem.
- Bez jawnego `--checkpoint` i `--config` skrypt sięga po inny, domyślny model.
- Ostrzeżenia `Skipped loading some keys due to shape mismatch` przy ładowaniu są nieszkodliwe.
- Wynik wariantu szybkiego ma 22 050 Hz — do wideo normalizuj z `-ar 48000`.
- Konwersja przenosi barwę, nie styl mówienia: najlepiej działa, gdy źródło ma tempo i emocje zbliżone do osoby docelowej.

## Pliki paczki

- `scripts/konwertuj.sh` — `konwertuj.sh ŹRÓDŁO.wav PRÓBKA.wav WYNIK.wav [szybki|f0] [KROKI]`: przygotowuje katalog roboczy, uruchamia Seed-VC offline i wypisuje `wynik=`, `czestotliwosc=`, `dlugosc=`; kod 1 przy błędzie, 64 przy złych argumentach.
- `scripts/f0.py` — mediana F0 źródła, próbki i wyniku z werdyktem `blizej-celu` albo `blizej-zrodla`; uruchamiaj przez `python-glos-konwersja`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-glos-konwersja` · danaco-id-0521 · plik `SKILL.md`
