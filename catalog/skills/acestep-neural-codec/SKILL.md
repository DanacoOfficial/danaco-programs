---
name: acestep-neural-codec
description: "acestep-neural-codec (zestaw ACE-Step C++): neuronowy kodek audio na VAE modelu ACE-Step 1.5 (GGUF, CPU) — koduje WAV albo MP3 do latentu .vae (ok. 51 kb/s), .nac8 (ok. 13 kb/s, --q8) lub .nac4 (ok. 7 kb/s, --q4) i dekoduje z powrotem do WAV 48 kHz stereo. Używaj, gdy trzeba bardzo silnie skompresować muzykę do podglądu, zbadać latent utworu do eksperymentów z ACE-Step albo porównać, co słychać po kompresji neuronowej. Kodek jest stratny i zmienia barwę — do sieci nagrania kompresuje opusenc albo oggenc, archiwum bez straty flac, a zwykłą zamianę WAV i MP3 acestep-mp3-codec."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-0480
  program: acestep-neural-codec
  dziedzina: dzwiek
  plik: SKILL.md
  wersja-programu: "acestep.cpp b7ba6d9"
---

# acestep-neural-codec

Kodek przepuszcza dźwięk przez koder VAE modelu muzycznego ACE-Step 1.5 i zapisuje latent (opcjonalnie
kwantyzowany do 8 albo 4 bitów); dekoder VAE odtwarza z niego WAV 48 kHz. To kompresja „na
podobieństwo”, nie wierna kopia: barwa i szczegóły się zmieniają.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `acestep-neural-codec` → `bin/acestep-neural-codec` (acestep.cpp b7ba6d9) |
| model | `--vae /danaco-nexus/danaco-programs/models/muzyka/ace-step-1.5-gguf/vae-BF16.gguf` (337 MB) |
| formaty latentu | `.vae` (bez kwantyzacji), `.nac8` (`--q8`), `.nac4` (`--q4`) |
| wynik dekodowania | zawsze WAV 48 kHz; głębia `--format` (`wav16` domyślnie, `wav24`, `wav32`) |
| pamięć | `--vae-chunk N` (domyślnie 1024), `--vae-overlap N` (64) — kafle przy długich nagraniach |
| czas | kodowanie i dekodowanie 3 s ok. 12 s (wczytanie VAE w każdym wywołaniu) |

Kiedy co innego: kompresja nagrań do sieci — `opusenc`, `oggenc`; archiwum — `flac`; WAV ↔ MP3 —
`acestep-mp3-codec`, `lame`; generowanie muzyki — `acestep-ace-synth`.

## Przepisy

### Kodowanie i dekodowanie z kontrolą przepływności

```bash przepis
# limit: 300
sox -n -r 48000 -c 2 -b 16 ton.wav synth 3 pinknoise vol 0.3
OMP_NUM_THREADS=8 bash "$SKILL_DIR/scripts/kodek-obieg.sh" ton.wav q8 wyniki
# oczekiwane: latent: wyniki/ton.nac8
# oczekiwane: przepływność:
# oczekiwane: 48000 Hz
```

Skrypt koduje do wybranej jakości (`vae`, `q8`, `q4`), dekoduje do pliku z przyrostkiem `-dekod`
i liczy przepływność latentu. Źródłowy WAV zostaje nietknięty.

### Źródło 44,1 kHz wraca jako 48 kHz

```bash przepis
# limit: 300
sox -n -r 44100 -c 2 -b 16 ton44.wav synth 2 sine 440 vol 0.5
OMP_NUM_THREADS=8 bash "$SKILL_DIR/scripts/kodek-obieg.sh" ton44.wav q4 wyniki > obieg.txt
grep -o -E 'latent: wyniki/ton44.nac4|48000 Hz' obieg.txt
# oczekiwane: latent: wyniki/ton44.nac4
# oczekiwane: 48000 Hz
```

Wynik ma zawsze 48 kHz — do miksu z materiałem 44,1 kHz przesampluj go `sox`.

### Pomoc i opcje

```bash przepis
acestep-neural-codec --help > pomoc.txt 2>&1 || true
grep -o -E -- '--encode|--decode|--q8|--q4' pomoc.txt | sort -u
# oczekiwane: --decode
# oczekiwane: --encode
# oczekiwane: --q4
# oczekiwane: --q8
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| źródłowy WAV nadpisany | `--decode` bez `-o` zapisuje `nazwa.wav` obok latentu | zawsze `-o` (robi to skrypt paczki) |
| barwa i poziom inne niż w oryginale | kodek stratny, neuronowy (szum różowy: RMS 0,069 → 0,23) | nie do archiwum ani materiału klienta; po dekodowaniu `loudnorm` i odsłuch |
| 48 kHz zamiast 44,1 kHz | dekoder VAE pracuje w 48 kHz | `sox wy.wav -r 44100 wy44.wav` |
| długie kodowanie | VAE na CPU | `OMP_NUM_THREADS`, `nice`, krótkie fragmenty do prób |

Więcej: `references/quality-and-applications.md` (porównanie jakości do przepływności, zastosowania
latentów, kontrola wyniku).

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/kodek-obieg.sh` | kodowanie i dekodowanie bez ryzyka nadpisania źródła, z przepływnością i parametrami wyniku |
| `references/quality-and-applications.md` | wybór jakości latentu, porównanie z Opus i MP3, zastosowania i kontrola wyniku |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `acestep-neural-codec` · danaco-id-0480 · plik `SKILL.md`
