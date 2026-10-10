---
name: python-stable-audio
description: "Generuje z opisu tekstowego instrumentalną muzykę i efekty dźwiękowe stereo 44,1 kHz modelem Stable Audio 3 small na CPU (small-music do podkładów, pętli i motywów, small-sfx do efektów): do 120 s, restylizacja nagrania (--init-audio), wypełnienie i przedłużenie fragmentu (--inpaint-audio); skrypty paczki generują wiele wariantów jednym wczytaniem modelu i wybierają najlepszy miarą zgodności z opisem CLAP. Używaj zawsze, gdy pada: podkład muzyczny do filmu albo reklamy, ambient, pętla, krótki motyw, efekt dźwiękowy z opisu (drzwi, kroki, whoosh), przedłuż albo popraw fragment muzyki, zmień styl nagrania. Bez wokalu i mowy: piosenkę daje acestep-ace-synth, lektora piper i python-lektor-*, gotowy nagrany efekt freesound, deterministyczny dżingiel python-dawdreamer."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (nakładka ustawia HF_HUB_CACHE na modele muzyki); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0528
  program: python-stable-audio
  dziedzina: dzwiek
  plik: SKILL.md
  wersja-programu: "stable-audio-3 0.1.0"
---

# python-stable-audio

Interpreter Pythona ze środowiskiem Stable Audio 3 — modelu dyfuzyjnego, który generuje dźwięk stereo
44,1 kHz z opisu. Na dysku są dwa warianty destylowane (do 8 kroków): `small-music` i `small-sfx`.
Wariantów `medium` i `*-base` nie ma.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `python-stable-audio` → nakładka (`HF_HUB_CACHE=/danaco-nexus/danaco-programs/modele/muzyka/hf/hub`) → `/danaco-nexus/danaco-programs/dzwiek/muzyka/stable-audio/srodowisko/bin/python` |
| CLI | `python-stable-audio -m stable_audio_3.cli …` |
| pakiety | `stable-audio-3` 0.1.0, torch 2.7.1+cpu, transformers |
| modele | `…/hf/hub/models--stabilityai--stable-audio-3-small-{music,sfx}` (po 3,3 GB); CLAP do oceny: `/danaco-nexus/danaco-programs/modele/ocena/clap-music-speech` |
| wynik | WAV 32-bit float, 44 100 Hz, stereo (bez rozszerzonego nagłówka fmt — `soxi` ostrzega) |
| czas (8 kroków) | wolny serwer, 8 wątków: model 7–8 s, 8 s audio w ok. 5 s; obciążenie ok. 90, 4 wątki: 3–4 s audio w 30–70 s |

## Kiedy co innego

| Zadanie | Program |
|---|---|
| piosenka z wokalem i tekstem | `acestep-ace-synth` |
| lektor, mowa | `piper`, `python-lektor-lekkie`, `python-lektor-chatterbox` |
| konkretna melodia, nuty, instrumenty akustyczne | `fluidsynth`, `sfizz_render`, `python-dawdreamer` |
| dźwięk interfejsu o powtarzalnym brzmieniu, dżingiel marki | `python-dawdreamer`, `csound` |
| gotowy nagrany efekt z serwisu | `freesound` |
| dopasowanie długości podkładu do montażu | `rubberband-r3` |

## Opcje CLI

| Opcja | Znaczenie |
|---|---|
| `--model small-music\|small-sfx` | zawsze podawaj — domyślne `medium` nie istnieje na dysku |
| `--device cpu` | zawsze |
| `-p "opis"` | opis po angielsku |
| `--duration S` | zawsze podawaj — domyślnie 120 s liczenia |
| `--steps N` | 8 domyślnie; więcej kroków nie poprawia modeli destylowanych |
| `--cfg-scale X` | zostaw 1; powyżej przesterowuje (cfg 3: 542 próbki obcięte) |
| `--negative-prompt` | działa tylko przy `--cfg-scale` > 1 — opisz pożądane cechy pozytywnie |
| `--seed N` | powtarzalność; rozrzut między ziarnami większy niż wpływ kroków |
| `--init-audio PLIK --init-noise-level X` | restylizacja: 0,5 lekka zmiana barwy, 0,7 nowy styl z tym samym rytmem, 0,9 prawie nowy utwór |
| `--inpaint-audio PLIK --inpaint-start S --inpaint-end S` | zamiana fragmentu albo przedłużenie (koniec okna > długość źródła) |

## Opis — co działa

Struktura: gatunek i styl → instrumenty → nastrój → tempo (BPM) → cechy produkcji. Opis po angielsku: ten sam
podkład opisany po polsku miał zgodność CLAP 0,15 wobec 0,32 po angielsku. Efekty: źródło, czynność, przestrzeń
(„creaking wooden door opening slowly”); dla efektów `small-sfx` dało 0,45 wobec 0,17 z `small-music`.
Wokalu nie zamawiaj — „vocals”, „singing” daje mamrotanie bez słów. Nie opisuj „w stylu <tytuł, artysta>”.

## Przepisy

### Środowisko i modele

```bash przepis
python-stable-audio -c "import importlib.metadata as m; print('stable-audio-3', m.version('stable-audio-3'))" 2>/dev/null
for w in music sfx; do test -d "/danaco-nexus/danaco-programs/modele/muzyka/hf/hub/models--stabilityai--stable-audio-3-small-$w" && echo "small-$w jest"; done
# oczekiwane: stable-audio-3 0.1.0
# oczekiwane: small-music jest
# oczekiwane: small-sfx jest
```

### Efekt dźwiękowy z opisu i ocena CLAP

```bash przepis
# limit: 900
OMP_NUM_THREADS=4 python-stable-audio -m stable_audio_3.cli --model small-sfx --device cpu \
  -p "creaking wooden door opening slowly" --duration 3 --seed 3 -o drzwi.wav > /dev/null 2>&1
echo "czestotliwosc=$(soxi -r drzwi.wav 2>/dev/null) kanaly=$(soxi -c drzwi.wav 2>/dev/null) dlugosc=$(soxi -D drzwi.wav 2>/dev/null)"
OMP_NUM_THREADS=4 python-stable-audio "$SKILL_DIR/scripts/clap.py" "creaking wooden door|calm piano music" drzwi.wav 2>/dev/null \
  | awk '{print ($2 > $3) ? "blizej-opisu" : "nie-pasuje"}'
# oczekiwane: czestotliwosc=44100 kanaly=2 dlugosc=3.000000
# oczekiwane: blizej-opisu
```

`clap.py "cel|cecha niechciana|…" pliki…` wypisuje kosinus do każdego opisu (0,3–0,6 dobre dopasowanie,
poniżej 0,2 słabe). Pomiar 10.10.2026: drzwi 0,335 do opisu drzwi, −0,085 do muzyki fortepianowej.

### Kilka wariantów jednym wczytaniem modelu

```bash przepis
# limit: 900
printf 'wariant1\tcalm ambient pad with soft piano, 80 BPM\t\t4\t8\t1\t1\n' > zadania.tsv
OMP_NUM_THREADS=4 python-stable-audio "$SKILL_DIR/scripts/generuj.py" small-music zadania.tsv 2>/dev/null
soxi -D wariant1.wav 2>/dev/null
# oczekiwane: wariant1:
# oczekiwane: 4.000000
```

Wiersz `zadania.tsv` (tabulatory): nazwa, opis, opis negatywny (pusty), sekundy, kroki, cfg, ziarno. Generuj
3–6 ziaren tego samego opisu, oceń `clap.py` (pierwszy opis = cel, kolejne = cechy niechciane, np. szum)
i odsłuchaj dwa najlepsze — ten sam opis lo-fi z 4 ziarnami dał CLAP 0,505 / 0,559 / 0,571 / 0,579.

### Pętla bez kliknięcia na szwie

Model nie gwarantuje pętli: generuj o 2 s dłużej i przenieś koniec na początek przenikaniem.

```bash przepis
sox -n -r 44100 -c 2 petla_raw.wav synth 10 sine 220 sine 330 vol 0.4
ffmpeg -v error -y -i petla_raw.wav -af atrim=start=2 -c:a pcm_f32le reszta.wav
ffmpeg -v error -y -i petla_raw.wav -af atrim=end=2 -c:a pcm_f32le poczatek.wav
ffmpeg -v error -y -i reszta.wav -i poczatek.wav -filter_complex "[0][1]acrossfade=d=2:c1=tri:c2=tri" -c:a pcm_f32le petla.wav
soxi -D petla.wav
# oczekiwane: 8.000000
```

Na prawdziwym podkładzie lo-fi skok próbki na szwie spadł z 0,061 do 0,012 (typowy skok między sąsiednimi
próbkami 0,006). Wersja z `asplit` w jednym grafie dała pusty plik — rób to w dwóch krokach. Długość pętli
dopasuj do pełnych taktów.

### Restylizacja i przedłużenie

```bash przepis-bez-uruchomienia
# powód: wymaga nagrania źródłowego; dwie generacje po kilkadziesiąt sekund na obciążonym serwerze
python-stable-audio -m stable_audio_3.cli --model small-music --device cpu -p "solo jazz piano trio, upright bass, brushes" \
  --duration 10 --seed 3 --init-audio lofi.wav --init-noise-level 0.7 -o jazz.wav
python-stable-audio -m stable_audio_3.cli --model small-music --device cpu -p "ten sam opis co klip" \
  --inpaint-audio klip8s.wav --inpaint-start 8 --inpaint-end 30 --duration 30 -o dluzszy.wav
```

Przy przedłużeniu i poprawce używaj tego samego opisu co przy pierwotnej generacji i kładź granice okna
na początek taktu (120 BPM: takt 2 s), inaczej szew jest słyszalny.

## Kontrola przed oddaniem

1. Szczyt, obcięte próbki i DC (`ffmpeg -af astats`), głośność do celu (`ffmpeg-normalize`: −14 web,
   −16 podcast, podkład pod lektorem −20…−26 LUFS).
2. `clap.py`: wynik ≥ 0,3 do opisu, porównawczo między wariantami.
3. Odsłuch całości: świergot i „wodne” wysokie tony, nagła zmiana w połowie, cisza na końcu.
4. Częstotliwość docelowa (wideo: `-ar 48000`), zapis WAV 16-bit dla narzędzi bez obsługi float.
5. Zapisz opis, model, ziarno i długość — to przepis na odtworzenie wariantu.

## Pułapki

- Wywołanie CLI wczytuje model za każdym razem; przy kilku wariantach `scripts/generuj.py`.
- Efekty z modelu mają ciszę na brzegach albo dodatkowe zdarzenia: przytnij (`sox … silence 1 0.01 -50d reverse silence 1 0.01 -50d reverse`).
- `LocalEntryNotFoundError` oznacza wywołanie z pominięciem nakładki (inne `HF_HUB_CACHE`).
- Ostrzeżenia `flash_attn not installed` są nieszkodliwe; pasek postępu idzie na stderr.

## Aliasy

`stable-audio` — polecenie CLI pakietu (`…/stable-audio/srodowisko/bin/stable-audio`), to samo co
`python-stable-audio -m stable_audio_3.cli`; wywołane bezpośrednio nie ma ustawionego `HF_HUB_CACHE`.

## Pliki paczki

- `scripts/generuj.py` — `generuj.py MODEL zadania.tsv`: jedno wczytanie modelu, wiele generacji, zapis WAV float.
- `scripts/clap.py` — `clap.py "opis|opis2" pliki…`: zgodność dźwięku z opisami (CLAP), do wyboru najlepszego wariantu.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-stable-audio` · danaco-id-0528 · plik `SKILL.md`
