---
name: stable-audio
description: "Stable Audio 3 small-music i small-sfx (Stability AI, modele destylowane) na CPU: muzyka instrumentalna i efekty dźwiękowe z opisu do 120 s, restylizacja nagrania (--init-audio), wypełnianie i przedłużanie fragmentu. Polecenie python-stable-audio -m stable_audio_3.cli albo skrypt references/generuj.py (model wczytany raz, wiele wariantów; 8 s audio w ok. 5 s). Skill uczy pisania opisu (po angielsku – polski opis dał zgodność CLAP 0,15 wobec 0,32), wyboru modelu (sfx do efektów: 0,45 wobec 0,17), nastaw (8 kroków i cfg 1 – więcej kroków nic nie daje, cfg >1 przesterowuje, prompt negatywny działa tylko przy cfg >1), wyboru najlepszego z kilku ziaren miarą CLAP (references/clap.py) i kontroli głośności. Bez wokalu i mowy. Piosenka z wokalem → acestep-cpp/ace-step; lektor → piper/python-lektor-*; nuty i instrumenty akustyczne → fluidsynth/sfizz."
---

# stable-audio — muzyka i efekty z opisu (Stable Audio 3 small)

Model dyfuzyjny generujący dźwięk stereo 44,1 kHz z opisu tekstowego. Na serwerze są dwa warianty
**destylowane** (szybkie, do 8 kroków): `small-music` (podkłady, pętle, motywy) i `small-sfx`
(efekty dźwiękowe). Wariantów `medium` i `*-base` na dysku nie ma.

Wszystkie liczby sprawdzono 01–02.10.2026 na danaco-nexus (CPU, obciążenie 15–25). Zgodność
z opisem mierzono modelem CLAP (`references/clap.py`, kosinus; 0,3–0,6 = dobre dopasowanie,
< 0,2 = słabe), jakość produkcji — Audiobox PQ (`ocena_aes.py` ze skilla `python-dzwiek`).

## 1. Kiedy sięgać, a kiedy nie

| Zadanie | Narzędzie |
|---|---|
| tło do filmu/reklamy, pętla, krótki motyw, ambient, efekt (drzwi, kroki, whoosh) | **stable-audio** |
| piosenka z wokalem i tekstem (także po polsku) | `acestep-cpp`, `ace-step` |
| lektor, mowa | `piper`, `chatterbox`, `python-lektor-*` (model nie mówi) |
| konkretna melodia, nuty, instrumenty akustyczne | `fluidsynth`, `sfizz_render`, `python-dawdreamer` |
| gotowa muzyka na licencji CC | `/danaco-nexus/danaco-programs/zasoby/media/muzyka` (Kevin MacLeod, Kenney) |
| dżingiel marki o powtarzalnym brzmieniu | `python-dawdreamer` (Surge XT) — deterministyczny |

## 2. Uruchamianie

| Element | Wartość |
|---|---|
| Polecenie | `python-stable-audio` (nakładka ustawia `HF_HUB_CACHE=/danaco-nexus/danaco-programs/modele/muzyka/hf/hub`) |
| CLI | `python-stable-audio -m stable_audio_3.cli …` (albo `…/stable-audio/srodowisko/bin/stable-audio`) |
| Modele | `…/hf/hub/models--stabilityai--stable-audio-3-small-{music,sfx}` (po 3,3 GB) |
| Środowisko | `stable-audio-3` 0.1.0, torch 2.7.1+cpu, transformers 5.8 (bez librosa i scipy) |
| Skrypty | `references/generuj.py` (wsad z jednym wczytaniem modelu), `references/clap.py` (zgodność z opisem) |

```bash
OMP_NUM_THREADS=8 nice -n 19 timeout 900 python-stable-audio -m stable_audio_3.cli \
  --model small-music --device cpu -p "calm ambient pad with soft piano, 80 BPM" \
  --duration 20 --seed 42 -o podklad.wav
```

Domyślne wartości CLI są pułapkami: **`--model medium`** (nie ma go na dysku), **`--duration 120`**
(dwie minuty liczenia, gdy zapomnisz długości). Zawsze podawaj `--model`, `--device cpu`,
`--duration`, `--seed`. Ostrzeżenia `flash_attn not installed` są nieszkodliwe.

Czasy (8 kroków, 8 wątków): wczytanie modelu 7–8 s; 8 s audio 4,6–4,8 s; 10 s audio 7–11 s;
4 s efektu 6 s. Wywołanie CLI wczytuje model za każdym razem — przy kilku wariantach użyj
`generuj.py` (przepis 3).

## 3. Opis (prompt) — co działa

Model trenowano na opisach angielskich w stylu katalogu bibliotek muzycznych. Struktura dobrego
opisu: **gatunek/styl → instrumenty → nastrój → tempo (BPM) → cechy produkcji**.

| Opis | CLAP do „calm ambient pad with soft piano” |
|---|---|
| `calm ambient pad with soft piano, 80 BPM` | 0,32 |
| `spokojny podkład ambient z delikatnym fortepianem, 80 BPM` | **0,15** |

- **Pisz po angielsku.** Polski opis daje dźwięk luźno związany z treścią.
- Konkretne instrumenty i gatunek zamiast przymiotników („upbeat corporate, acoustic guitar,
  claps, 110 BPM” zamiast „radosna muzyka dla firmy”).
- Efekty: opisz źródło, czynność, przestrzeń i bliskość: „creaking wooden door opening slowly”.
  Dopisek „close-up, dry room, no music” nie poprawił wyniku (0,43 wobec 0,45).
- Rzeczy niechciane: przy domyślnym `cfg 1` **prompt negatywny jest ignorowany** (ten sam seed
  z negatywem „drums” i bez — identyczna ocena CLAP 0,347/0,128). Zamiast negatywu opisz
  pozytywnie, czego chcesz („solo piano, no percussion” w samym opisie).
- Wokalu nie generuj („vocals”, „singing” daje mamrotanie bez słów).

## 4. Nastawy: kroki, cfg, model, ziarno

### Kroki i cfg (8 s, ten sam opis i seed)

| Wariant | Czas | CLAP | Audiobox PQ / CE | Głośność, true peak |
|---|---|---|---|---|
| 4 kroki | 3,1 s | 0,37 | 8,11 / 6,87 | — |
| **8 kroków (domyślne)** | 4,8 s | 0,32 | 7,35 / 7,16 | −16,1 LUFS, −4,3 dBTP |
| 20 kroków | 11,0 s | 0,36 | 7,48 / 6,63 | — |
| cfg 3 | 6,5 s | 0,30 | 7,55 / 6,88 | −11,7 LUFS, **+0,03 dBTP, 542 próbki obcięte** |
| cfg 2 + negatyw | 6,2 s | — | — | −7,7 LUFS, **8801 próbek obciętych**, DC |

Wnioski: modele destylowane nie zyskują na liczbie kroków (różnice mniejsze niż między ziarnami);
zostaw 8 (4 do szybkich szkiców). `cfg` > 1 przesterowuje i podnosi poziom — zostaw 1.

### Model do zadania

| Opis „creaking wooden door opening slowly”, 4 s | CLAP |
|---|---|
| `small-music` | 0,17 |
| `small-sfx` | **0,45** |

Efekty zawsze `small-sfx`; muzyka zawsze `small-music`. Krótki dźwięk interfejsu („short bright
notification chime, single soft bell”, 2 s, sfx) dał tylko 0,23 — do dźwięków UI lepszy jest
deterministyczny syntezator (`python-dawdreamer`, `csound`).

### Ziarno — wybierz najlepsze z kilku

Ten sam opis lo-fi, 4 ziarna: CLAP 0,505 / 0,559 / 0,571 / 0,579. Rozrzut między ziarnami jest
większy niż wpływ kroków. Generuj 3–6 wariantów i wybierz miarą + odsłuchem (przepis 3).

## 5. Przepisy

### Przepis 1. Podkład do ujęcia

```bash
python-stable-audio -m stable_audio_3.cli --model small-music --device cpu \
  -p "upbeat corporate background, acoustic guitar, light percussion, positive, 110 BPM" \
  --duration 30 --seed 1 -o podklad.wav
python-dzwiek /danaco-nexus/danaco-programs/katalog/skille/python-dzwiek/references/mastering.py podklad.wav podklad_m.wav -20 -1.5
```

Pod lektorem podkład ma być 6–10 LU ciszej niż głos (lektor −16 → podkład −22…−26), albo
dociszany sidechainem w `ffmpeg`. Do dopasowania długości: `rubberband-r3 -D <sekundy>`.

### Przepis 2. Efekt dźwiękowy

```bash
python-stable-audio -m stable_audio_3.cli --model small-sfx --device cpu \
  -p "footsteps on gravel, slow walk, outdoor" --duration 5 --seed 3 -o kroki.wav
```

Efekty z modelu często mają ciszę na początku/końcu albo dodatkowe zdarzenia: przytnij
(`sox kroki.wav k.wav silence 1 0.01 -50d reverse silence 1 0.01 -50d reverse`) i odsłuchaj.

### Przepis 3. Kilka wariantów jednym wczytaniem modelu i wybór najlepszego

```bash
R=/danaco-nexus/danaco-programs/katalog/skille/stable-audio/references
for s in 1 2 3 4; do
  printf "lofi$s\tlo-fi hip hop beat, dusty drums, mellow electric piano, vinyl crackle, 85 BPM\t\t10\t8\t1\t$s\n"
done > zadania.tsv
OMP_NUM_THREADS=8 nice -n 19 timeout 1800 python-stable-audio $R/generuj.py small-music zadania.tsv
OMP_NUM_THREADS=8 python-stable-audio $R/clap.py "lo-fi hip hop beat with mellow electric piano|vinyl crackle noise" lofi*.wav
# lofi1.wav 0.505 0.101 / lofi2.wav 0.559 0.031 / lofi3.wav 0.571 0.021 / lofi4.wav 0.579 0.039
```

`clap.py` przyjmuje kilka opisów rozdzielonych `|` — pierwszy to cel, kolejne to cechy niechciane
(np. szum, wokal). Wybieraj warianty z najwyższym pierwszym wynikiem, odrzuć te z wysokim
niechcianym, dwa najlepsze odsłuchaj. Dodatkowo `ocena_aes.py` (PQ) odrzuci warianty z artefaktami.

### Przepis 4. Restylizacja istniejącego nagrania

```bash
python-stable-audio -m stable_audio_3.cli --model small-music --device cpu \
  -p "solo jazz piano trio, upright bass, brushes" --duration 10 --seed 3 \
  --init-audio lofi3.wav --init-noise-level 0.7 -o jazz.wav
```

CLAP do starego („lo-fi”) i nowego („jazz trio”) opisu:

| `--init-noise-level` | stary styl | nowy styl |
|---|---|---|
| oryginał | 0,57 | 0,11 |
| 0,5 | 0,47 | 0,35 |
| 0,7 | 0,29 | 0,58 |
| 0,9 (domyślne CLI) | 0,35 | 0,63 |

0,5 — ta sama muzyka w lekko innej barwie; 0,7 — nowy styl z zachowanym rytmem i przebiegiem;
0,9 — prawie nowy utwór. Restylizuj tylko nagrania, do których masz prawa.

### Przepis 5. Wypełnienie i przedłużenie

```bash
# zamiana fragmentu 4–8 s, reszta bez zmian
python-stable-audio -m stable_audio_3.cli --model small-music --device cpu -p "…opis całości…" \
  --inpaint-audio podklad.wav --inpaint-start 4 --inpaint-end 8 --duration 30 --seed 5 -o poprawka.wav
# przedłużenie 8-sekundowego klipu do 30 s
python-stable-audio -m stable_audio_3.cli --model small-music --device cpu -p "…ten sam opis…" \
  --inpaint-audio klip8s.wav --inpaint-start 8 --inpaint-end 30 --duration 30 -o dluzszy.wav
```

Używaj tego samego opisu co przy pierwotnej generacji — inaczej szew jest słyszalny. Granice
okna kładź na początek taktu (przy 120 BPM takt = 2 s).

### Przepis 6. Pętla do zapętlenia

Model nie gwarantuje płynnej pętli. Generuj o 2 s dłużej niż potrzeba i zrób przenikanie
końca z początkiem:

```bash
ffmpeg -v error -y -i petla_raw.wav -af atrim=start=2 -c:a pcm_f32le reszta.wav     # od 2 s do końca
ffmpeg -v error -y -i petla_raw.wav -af atrim=end=2   -c:a pcm_f32le poczatek.wav   # pierwsze 2 s
ffmpeg -v error -y -i reszta.wav -i poczatek.wav \
  -filter_complex "[0][1]acrossfade=d=2:c1=tri:c2=tri" -c:a pcm_f32le petla.wav   # 10 s -> 8 s pętli
```

Sprawdzone na 10 s lo-fi: skok wartości próbki na szwie (koniec → początek) 0,012 po przenikaniu
(typowy skok między sąsiednimi próbkami 0,006) wobec 0,061 w surowym pliku — klik znika. Wersja z `asplit` w jednym grafie ffmpeg dała pusty plik — rób to
w dwóch krokach.

Długość pętli dopasuj do pełnych taktów (`aubio tempo`, skill `python-dzwiek`: beat_this) i sprawdź
odsłuchem kilku powtórzeń.

## 6. Kontrola przed oddaniem

1. `raport_audio.py` (skill `python-dzwiek`): 0 próbek obciętych, true peak, DC; potem `mastering.py`
   do celu (−14 web, −16 podcast, podkład pod lektorem −20…−26).
2. `clap.py`: wynik ≥ 0,3 dla opisu; dla wariantów porównawczo.
3. Odsłuch całości: artefakty dyfuzji (świergot, „wodne” wysokie), nagłe zmiany w połowie, cisza
   na końcu.
4. Długość i częstotliwość docelowa (wideo: `ffmpeg -ar 48000`).
5. Zapisz opis, model, seed, długość — to „przepis” do odtworzenia wariantu na tym samym serwerze.

## 7. Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| liczy kilka minut | brak `--duration` (domyślnie 120 s) | podaj `--duration` |
| błąd wczytania modelu `medium` | domyślne `--model medium` | `--model small-music` / `small-sfx` |
| `LocalEntryNotFoundError`/`GatedRepoError` | inne `HF_HUB_CACHE` niż nakładka | wołaj przez `python-stable-audio` (ustawia cache) |
| dźwięk nie pasuje do opisu | opis po polsku, ogólnikowy, zły model | angielski, konkret, sfx/music |
| przester, obcięte próbki | `cfg` > 1 | `cfg 1` |
| prompt negatywny nic nie zmienia | przy `cfg 1` CFG wyłączone | opisz pożądane cechy pozytywnie |
| słychać szew po przedłużeniu | inny opis, granica w środku taktu | ten sam opis, granice na takt |
| mamrotanie zamiast śpiewu | model nie generuje mowy | `acestep-cpp` |

## 8. Licencja

Modele: Stability AI Community License — bezpłatnie dla organizacji poniżej progu przychodu
określonego w licencji; powyżej wymagana licencja komercyjna Stability AI. Koder tekstu T5Gemma —
warunki Gemma (plik `LICENSE_GEMMA.md` w katalogu modelu). Przed użyciem w płatnej produkcji
potwierdź z właścicielem serwera, że firma mieści się w progu. Wygenerowany dźwięk nie może
naśladować konkretnych chronionych utworów — nie opisuj „w stylu <tytuł/artysta>”.
