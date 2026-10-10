---
name: deep-filter
description: "Odszumia nagrania mowy siecią neuronową DeepFilterNet 0.5.6 (Rust, model wbudowany w program, CPU, bez sieci): usuwa stały szum tła — wentylator, ulicę, pomieszczenie, syk mikrofonu — kilkanaście razy szybciej niż czas nagrania, z regulacją siły tłumienia, post-filtrem i kompensacją opóźnienia do wideo. Używaj zawsze, gdy pada „odszum nagranie”, „usuń szum z głosu”, „oczyść lektora, podcast albo wywiad”, „oczyść próbkę głosu przed klonowaniem albo transkrypcją”, także gdy użytkownik nie wymienia DeepFilterNet. Wejście WAV 16 bit (24 bit kończy się paniką TooWide). Oddzielenie wokalu od muzyki to demucs, wyrównanie głośności ffmpeg-normalize, prosta redukcja szumu według profilu sox."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0492
  program: deep-filter
  dziedzina: dzwiek
  plik: SKILL.md
  wersja-programu: "0.5.6"
---

# deep-filter — neuronowe odszumianie mowy

Sieć rozpoznaje mowę i tłumi wszystko, co nią nie jest, zamiast wycinać zadane pasmo — dlatego nie
daje metalicznego posmaku starszych filtrów. Z tego samego powodu niszczy muzykę (instrumenty traktuje
jak szum) i potrafi zubożyć już czyste nagranie: najpierw sprawdź, czy szum naprawdę jest problemem.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `deep-filter` → `/danaco-nexus/danaco-programs/dzwiek/deepfilternet/program/deep-filter` |
| wersja | `deep_filter 0.5.6`; model wkompilowany w program (katalog `modele/audio/deepfilternet/` jest pusty — to nie błąd) |
| wejście | WAV 16 bit PCM albo 32 bit float; 24 bit i 32 bit int — panika `TooWide`, kod 101 |
| wyjście | katalog `-o` (domyślnie `out/` w bieżącym katalogu), ta sama nazwa pliku i częstotliwość próbkowania |
| czas | 3 s nagrania w 0,3–0,7 s, 60 s w ok. 3 s |

| Zadanie | Program |
|---|---|
| szum tła w nagraniu mowy | `deep-filter` |
| wokal od muzyki, ścieżki instrumentów | `demucs` |
| głośność w LUFS | `ffmpeg-normalize` (po odszumianiu) |
| redukcja szumu według profilu, filtry | `sox` |
| transkrypcja | `whisperx`, `parakeet` (po odszumianiu) |

## Opcje

| Opcja | Działanie |
|---|---|
| `PLIK…` | jeden lub więcej plików WAV (model ładuje się raz na wywołanie) |
| `-o KATALOG` | katalog wyniku — zawsze podawaj, inaczej `out/` powstaje w bieżącym katalogu |
| `-a N` | limit tłumienia w dB: 0 kopia wejścia, 100 (domyślnie) pełne; 60–80 brzmi naturalniej |
| `--pf`, `--pf-beta N` | post-filtr resztkowego szumu, siła (domyślnie 0,02) |
| `-D` | kompensacja opóźnienia — obowiązkowa, gdy dźwięk wraca do wideo |
| `--reduce-mask 1\|2` | stereo: maska `max` albo `mean` |

## Przepisy

Materiał tworzy `scripts/material-testowy.sh`: 3 s, 48 kHz, 16 bit; pierwsze 0,4 s to sam szum biały,
potem ton z szumem. Skuteczność mierzy RMS tego fragmentu (`scripts/rms-odcinka.sh`).

### Przepis 1. Odszumianie i pomiar na fragmencie ciszy

```bash przepis
sh "$SKILL_DIR/scripts/material-testowy.sh" > /dev/null
deep-filter -o czyste mieszanka.wav > log.txt 2>&1
sh "$SKILL_DIR/scripts/rms-odcinka.sh" 0 0.4 mieszanka.wav czyste/mieszanka.wav | awk -F= 'NR==1{p=$2} NR==2{print ($2 < p/20) ? "szum stłumiony ponad 20 razy" : "za słabo"}'
soxi -D czyste/mieszanka.wav
# oczekiwane: szum stłumiony ponad 20 razy
# oczekiwane: 3.000000
```

Na mowie mierz RMS ciszy przed pierwszym słowem albo między zdaniami — RMS całego pliku zmienia się
o kilka procent, bo większość energii to mowa.

### Przepis 2. Siła tłumienia `-a`

```bash przepis
sh "$SKILL_DIR/scripts/material-testowy.sh" > /dev/null
for a in 0 20 60; do deep-filter -a $a -o a$a mieszanka.wav > /dev/null 2>&1; done
sh "$SKILL_DIR/scripts/rms-odcinka.sh" 0 0.4 mieszanka.wav a0/mieszanka.wav a20/mieszanka.wav a60/mieszanka.wav \
  | awk -F= '{r[NR]=$2} END {print (r[2]==r[1]) ? "a0 bez zmian" : "a0 zmienia"; print (r[3] > r[4]) ? "a20 łagodniej niż a60" : "odwrotnie"}'
# oczekiwane: a0 bez zmian
# oczekiwane: a20 łagodniej niż a60
```

Domyślne 100 dB to maksimum, nie zalecenie. Wybierz najniższe `-a`, przy którym szum znika, a mowa
brzmi naturalnie — protokół odsłuchu w `references/strojenie-i-potoki.md`.

### Przepis 3. Wejście 24 bit: panika i konwersja

```bash przepis
sh "$SKILL_DIR/scripts/material-testowy.sh" > /dev/null
sox mieszanka.wav -b 24 m24.wav
kod=0; deep-filter -o o24 m24.wav > blad.log 2>&1 || kod=$?
echo "kod=$kod"; grep -o 'TooWide' blad.log | head -1
sox m24.wav -b 16 m16.wav && deep-filter -o o16 m16.wav > /dev/null 2>&1 && soxi -b o16/m16.wav
# oczekiwane: kod=101
# oczekiwane: TooWide
# oczekiwane: 16
```

Przed odszumianiem zawsze sprawdź głębię (`soxi -b`) i konwertuj do 16 bit; częstotliwości nie zmieniaj.

### Przepis 4. Wideo: `-D` i zachowana częstotliwość

```bash przepis
sh "$SKILL_DIR/scripts/material-testowy.sh" > /dev/null
deep-filter -D -o sync mieszanka.wav > /dev/null 2>&1
soxi -D sync/mieszanka.wav
sox mieszanka.wav -r 16000 m16k.wav
deep-filter -o o16k m16k.wav > /dev/null 2>&1
soxi -r o16k/m16k.wav
# oczekiwane: 2.970000
# oczekiwane: 16000
```

`-D` ścina opóźnienie modelu (30 ms) — bez niego dźwięk po złożeniu z obrazem się spóźnia. Model
działa wewnętrznie na 48 kHz i przepróbkowuje przezroczyście: nagranie telefoniczne 16 kHz wraca
w 16 kHz.

### Wsad i potok

```bash
deep-filter -a 80 -o czyste nagrania/*.wav            # jedna sesja, model ładowany raz
ffmpeg -i wywiad.mp4 -vn -ar 48000 -ac 1 -c:a pcm_s16le a.wav
deep-filter -D -a 80 -o czyste a.wav                  # potem ffmpeg-normalize, whisperx
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `panicked … TooWide`, kod 101 | wejście 24 bit albo 32 bit int | `sox we.wav -b 16 we16.wav` |
| `Possible clipping detected` | 32 bit float na granicy zakresu | konwersja do 16 bit |
| katalog `out/` w projekcie | brak `-o` | `-o` w katalogu zadania |
| dźwięk spóźniony względem obrazu | brak `-D` | `-D` |
| mowa sucha, sztuczna | pełne tłumienie 100 dB | `-a 60`–`80` |
| ciche detale mowy znikły | odszumianie czystego nagrania | pomiń krok albo niskie `-a` |
| zniszczona muzyka | materiał muzyczny | `demucs` |

## Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| `scripts/material-testowy.sh` | próbne nagranie z szumem i fragmentem samego szumu do przećwiczenia ustawień |
| `scripts/rms-odcinka.sh` | RMS wybranego fragmentu (ciszy) przed i po odszumianiu jako miara skuteczności |
| `references/strojenie-i-potoki.md` | dobór siły i post-filtra, progi ERB i DF, stereo, obieg z wideo, potok przed transkrypcją i klonowaniem, ocena wyniku, wydajność |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `deep-filter` · danaco-id-0492 · plik `SKILL.md`
