---
name: python-stable-audio
description: "Muzyka instrumentalna i efekty dźwiękowe z opisu na CPU, od koncepcji do pliku w celu dostawy: Stable Audio 3 small (small-music: podkład pod lektora, pętla do aplikacji, dżingiel; small-sfx: efekt interfejsu i narracyjny), stereo 44,1 kHz do 120 s. Paczka uczy pętli: koncepcja brzmienia, opis w języku modelu (słowa zmierzone), seria wariantów z ziarnami, ocena (Audiobox, CLAP, tempo, tonacja, cisza, szew pętli), wybór, przeróbka (--init-audio), wypełnienie i przedłużenie (--inpaint-audio), mastering do −14…−16 LUFS z miejscem na głos lub do szczytu efektu bez trzasków, eksport. Używaj zawsze, gdy pada: podkład muzyczny, muzyka pod lektora, pętla, dżingiel, sygnet dźwiękowy, efekt dźwiękowy, dźwięk interfejsu, ambient, przedłuż albo popraw fragment muzyki. Piosenka z tekstem to acestep-ace-synth, lektor python-lektor-voxcpm."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (nakładka ustawia HF_HUB_CACHE na modele muzyki); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0528
  program: python-stable-audio
  dziedzina: dzwiek
  plik: SKILL.md
  wersja-programu: "stable-audio-3 0.1.0"
---

# python-stable-audio — muzyka instrumentalna i efekty od koncepcji do dostawy

`python-stable-audio` to interpreter Pythona ze środowiskiem Stable Audio 3, modelu dyfuzyjnego generującego dźwięk stereo
44,1 kHz z opisu. Na dysku są dwa warianty destylowane do 8 kroków: `small-music` (muzyka instrumentalna) i `small-sfx`
(efekty). Wariantów `medium` i `*-base` nie ma. W pomiarze 10.10.2026 na tych samych opisach instrumentalnych Stable Audio
miał ocenę estetyki CE 7,7–7,9 i PQ 8,2–8,4, a ACE-Step CE 4,1–6,1: do podkładu, pętli, dżingla i efektu to jest właściwy
silnik, a piosenkę z tekstem robi `acestep-ace-synth`.

Model nie ma pomysłu ani gustu. Wynik jest tak dobry, jak koncepcja przed generowaniem i ocena po nim. Pierwsze losowanie
jest zwykle poprawne i anonimowe, rozrzut między ziarnami większy niż wpływ opisu. Ta paczka uczy całej pętli; samo uruchomienie
programu to jej najmniejsza część.

## Jak myśleć o zadaniu

1. **Koncepcja przed opisem.** Zastosowanie, rdzeń w jednym zdaniu, trzy kierunki o różnych ideach, test (`references/koncepcja-brzmienia.md`,
   karta `assets/karta-brzmienia.yaml`). Błąd typowy: „relaxing background music”, które pasuje do każdej marki i do żadnej.
2. **Opis w języku modelu.** Po angielsku, gatunek → instrumenty → nastrój → tempo i tonacja → produkcja; słowa zmierzone
   (`references/opis-modelu.md`). Wokalu nie zamawiaj, nazw utworów nie podajesz.
3. **Krótko, potem długo.** Warianty 6–10 s (efekty 2 s), po jednym ziarnie na kierunek, potem kilka ziaren dla dwóch najlepszych.
   Dźwięk dłuższy powstaje po wyborze: przedłużeniem, nie nową generacją.
4. **Miara zastępuje słuch, którego nie masz.** Audiobox (CE, PQ), CLAP do opisu, tempo, cisza na początku i końcu, szew pętli,
   udział pasma mowy (`scripts/ocena-wariantow.sh`). Miary odsiewają wady; o idei decyduje karta.
5. **Mastering na końcu i do celu.** Podkład pod mowę −16 LUFS z miejscem na głos, sieć −14, film −23, dżingiel i efekt interfejsu
   przycięte i bez trzasków (`scripts/dostawa.sh`); miks z lektorem z mierzonym odstępem (`scripts/podklad-pod-mowe.py`).

## Kiedy `python-stable-audio`, a kiedy inny program

| Zadanie | Program |
|---|---|
| podkład instrumentalny, pętla, dżingiel, efekt z opisu | `python-stable-audio` |
| piosenka z wokalem i tekstem, utwór z formą | `acestep-ace-synth` |
| lektor | `python-lektor-voxcpm`, szkic `piper` |
| dokładna melodia, nuty, instrumenty z partytury | `fluidsynth`, `sfizz_render`, `musescore`, `lilypond` |
| dźwięk identyczny przy każdym użyciu | `python-dawdreamer`, `csound` |
| gotowy nagrany efekt | `freesound` |
| zmiana tempa gotowego pliku | `rubberband-r3` |

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10–11.10.2026) |
|---|---|
| polecenie | `python-stable-audio` → nakładka (`HF_HUB_CACHE=/danaco-nexus/danaco-programs/modele/muzyka/hf/hub`) → `/danaco-nexus/danaco-programs/dzwiek/muzyka/stable-audio/srodowisko/bin/python` |
| CLI | `python-stable-audio -m stable_audio_3.cli …` |
| pakiety | `stable-audio-3` 0.1.0, torch 2.7.1+cpu, transformers |
| modele | `…/hf/hub/models--stabilityai--stable-audio-3-small-{music,sfx}` (po 3,3 GB); CLAP do oceny: `/danaco-nexus/danaco-programs/modele/ocena/clap-music-speech` |
| wynik | WAV 32-bit float, 44 100 Hz, stereo (bez rozszerzonego nagłówka fmt, `soxi` ostrzega) |
| czas | zależy od obciążenia: 8 s dźwięku w 23,5 s po wczytaniu modelu (21 s) przy umiarkowanym obciążeniu, 281 s przy load kilkuset — liczby w `references/pomiary.md` |
| narzędzia oceny i masteringu | skrypty paczki działają w środowisku `python-dzwiek` (librosa, pyloudnorm, pedalboard) i `audiobox-aesthetics` |

## Przepływ pracy (skrót)

1. **Karta brzmienia** (`assets/karta-brzmienia.yaml`): zastosowanie, rdzeń, trzy kierunki, długość, tempo, cel dostawy.
2. **Opis i zadania** (`references/opis-modelu.md`): `zadania.tsv` z jednym wierszem na wariant (wzór: `assets/zadania-wzor.tsv`).
3. **Seria:** `bash "$SKILL_DIR/scripts/seria-wariantow.sh" small-music zadania.tsv w` — jedno wczytanie modelu, WAV-y i `w/miary.tsv`.
   Ciężką próbę puść przez kolejkę serwera, najwyżej kilkanaście generowań, krótkie fragmenty.
4. **Wybór:** progi z `references/kryteria-jakosci.md`; wpis w karcie: wariant, ziarno, powód z liczbami.
5. **Przeróbka, przedłużenie, pętla:** `references/przerobka-i-przedluzenie.md`, `references/petle.md`.
6. **Dostawa:** `bash "$SKILL_DIR/scripts/dostawa.sh" wybrany.wav podklad wynik.wav wav,mp3`; wynik ZGODNY albo kod 1.
   Z lektorem: `python-dzwiek "$SKILL_DIR/scripts/podklad-pod-mowe.py" podklad.wav lektor.wav miks.wav`.

Szczegóły kroków, budżet serwera i decyzje na rozwidleniach: `references/przeplyw-pracy.md`.

## Opcje CLI

| Opcja | Znaczenie |
|---|---|
| `--model small-music\|small-sfx` | zawsze podawaj — domyślne `medium` nie istnieje na dysku |
| `--device cpu` | zawsze |
| `-p "opis"` | opis po angielsku |
| `--duration S` | zawsze podawaj — domyślnie liczy 120 s |
| `--steps N` | 8 (modele destylowane; więcej kroków nie poprawia) |
| `--cfg-scale X` | zostaw 1; powyżej przesterowuje (cfg 3: 542 próbki obcięte) |
| `--negative-prompt` | działa tylko przy `--cfg-scale` > 1; opisz pożądane cechy pozytywnie |
| `--seed N` | powtarzalność; rozrzut między ziarnami większy niż wpływ kroków |
| `--init-audio PLIK --init-noise-level X` | przeróbka: poziom szumu 0,5 lekka zmiana, 0,7 nowy styl z tym samym rytmem, 0,9 prawie nowy utwór |
| `--inpaint-audio PLIK --inpaint-start S --inpaint-end S` | zamiana fragmentu albo przedłużenie (koniec okna większy niż długość źródła) |

CLI wczytuje model przy każdym wywołaniu; kilka wariantów to `scripts/generuj.py` (jedno wczytanie, obsługuje też przeróbkę
i wypełnienie z pliku zadań).

## Przepisy

### Przepis 1. Środowisko i modele

```bash przepis
python-stable-audio -c "import importlib.metadata as m; print('stable-audio-3', m.version('stable-audio-3'))" 2>/dev/null
for w in music sfx; do test -d "/danaco-nexus/danaco-programs/modele/muzyka/hf/hub/models--stabilityai--stable-audio-3-small-$w" && echo "small-$w jest"; done
# oczekiwane: stable-audio-3 0.1.0
# oczekiwane: small-music jest
# oczekiwane: small-sfx jest
```

### Przepis 2. Efekt dźwiękowy z opisu, ocena CLAP i dostawa efektu interfejsu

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

`clap.py "cel|cecha niechciana|…" pliki…` wypisuje kosinus do każdego opisu (0,3–0,6 dobre dopasowanie, poniżej 0,2 słabe).
Pomiar 10.10.2026: drzwi 0,335 do opisu drzwi, −0,085 do muzyki fortepianowej.

### Przepis 3. Kilka wariantów jednym wczytaniem modelu

```bash przepis
# limit: 900
printf 'wariant1\tcalm ambient pad with soft piano, 80 BPM\t\t4\t8\t1\t1\n' > zadania.tsv
OMP_NUM_THREADS=4 python-stable-audio "$SKILL_DIR/scripts/generuj.py" small-music zadania.tsv 2>/dev/null
soxi -D wariant1.wav 2>/dev/null
# oczekiwane: wariant1:
# oczekiwane: 4.000000
```

### Przepis 4. Pętla bez szwu: zszycie i pomiar

```bash przepis
sox -n -r 44100 -c 2 -b 16 surowy.wav synth 14 sine 220 sine 330 tremolo 2 60 vol 0.3
OMP_NUM_THREADS=2 python-dzwiek "$SKILL_DIR/scripts/petla.py" surowy.wav petla.wav --bpm 120 --takty 4 | cut -d, -f2
soxi -D petla.wav
# oczekiwane: długość pętli 8.000 s
# oczekiwane: 8.000000
```

### Przepis 5. Dostawa efektu interfejsu i podkładu z kontrolą

```bash przepis
sox -n -r 44100 -c 2 -b 16 klik.wav synth 1.5 sine 1800 fade q 0.002 1.5 0.2 vol 0.5
sox -n -r 44100 -c 2 -b 16 tlo.wav synth 12 pinknoise vol 0.3
OMP_NUM_THREADS=2 bash "$SKILL_DIR/scripts/dostawa.sh" klik.wav efekt-ui klik-m.wav | tail -1
OMP_NUM_THREADS=2 bash "$SKILL_DIR/scripts/dostawa.sh" tlo.wav podklad tlo-m.wav wav,mp3 | tail -1
bash "$SKILL_DIR/scripts/dostawa.sh" klik.wav niewiadomy w.wav 2>&1 | grep -o 'Nieznany cel' || true
# oczekiwane: ZGODNY
# oczekiwane: Nieznany cel
# limit: 600
```

### Przepis 6. Miary wariantu: tabela techniczna i szew

```bash przepis
sox -n -r 44100 -c 2 -b 16 a.wav synth 8 sine 220 sine 330 tremolo 2 60 vol 0.3
OMP_NUM_THREADS=2 python-dzwiek "$SKILL_DIR/scripts/miary.py" a.wav > tabela.txt 2>/dev/null
head -1 tabela.txt | tr '\t' '\n' | grep -c -e '^lufs$' -e '^tempo_bpm$' -e '^szew_skok$' -e '^cisza_konca_s$'
wc -l < tabela.txt
# oczekiwane: 4
# oczekiwane: 2
```

### Przepis 7. Miks podkładu z lektorem i odstęp mowa–podkład

```bash przepis
# limit: 600
sox -n -r 44100 -c 2 -b 16 tlo.wav synth 14 pinknoise sine 220 vol 0.3
sox -n -r 44100 -c 1 -b 16 mowa.wav synth 8 pinknoise band 1000 1500 tremolo 3 50 vol 0.2
OMP_NUM_THREADS=2 python-dzwiek "$SKILL_DIR/scripts/podklad-pod-mowe.py" tlo.wav mowa.wav miks.wav | tail -1
# oczekiwane: ZGODNY
```

### Przepis 8. Przeróbka i przedłużenie (bez uruchomienia)

```bash przepis-bez-uruchomienia
# powód: wymaga nagrania źródłowego; dwie generacje po kilkadziesiąt sekund na obciążonym serwerze
python-stable-audio -m stable_audio_3.cli --model small-music --device cpu -p "solo jazz piano trio, upright bass, brushes" \
  --duration 10 --seed 3 --init-audio lofi.wav --init-noise-level 0.7 -o jazz.wav
python-stable-audio -m stable_audio_3.cli --model small-music --device cpu -p "ten sam opis co klip" \
  --inpaint-audio klip8s.wav --inpaint-start 8 --inpaint-end 30 --duration 30 -o dluzszy.wav
```

Przeróbka i przedłużenie z pliku zadań, z kontrolą, że źródło poza oknem zostało: `references/przerobka-i-przedluzenie.md`.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `LocalEntryNotFoundError` | wywołanie z pominięciem nakładki | `python-stable-audio`, nie `stable-audio` ani własny `python` |
| generowanie bez końca | domyślne `--duration` 120 s albo przeciążony serwer | krótkie fragmenty, kolejka ciężkich prób, `timeout` |
| polski opis, słaby wynik | CLAP 0,15 wobec 0,32 po angielsku | opis po angielsku |
| mamrotanie | „vocals”, „singing” w opisie | usuń; piosenka: `acestep-ace-synth` |
| klik na szwie pętli | surowy wycinek | `scripts/petla.py`, `szew_skok` ≤ 3 |
| `soxi` ostrzega o nagłówku | WAV 32-bit float | `dostawa.sh` zapisuje 24-bit |

Dalsze objawy i naprawy: `references/diagnoza.md`.

## Aliasy

`stable-audio` — polecenie CLI pakietu (`…/stable-audio/srodowisko/bin/stable-audio`), to samo co
`python-stable-audio -m stable_audio_3.cli`; wywołane bezpośrednio nie ma ustawionego `HF_HUB_CACHE`.

## Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| `references/koncepcja-brzmienia.md` | zanim napiszesz pierwszy opis: zastosowanie, rdzeń, złoża, kierunki, parametry podkładu, pętli, dżingla i efektu |
| `references/opis-modelu.md` | pisanie opisu dla modelu: struktura, słowa zmierzone jako działające i niedziałające |
| `references/przeplyw-pracy.md` | kolejność kroków, budżet serwera, decyzje na rozwidleniach |
| `references/kryteria-jakosci.md` | progi liczbowe wyboru wariantu i dostawy, lista kontrolna przed oddaniem |
| `references/przerobka-i-przedluzenie.md` | zmiana stylu nagrania, poprawa fragmentu, dłuższy podkład, kontrola różnicy |
| `references/petle.md` | pętla bez szwu: długość w taktach, zszycie, pomiar nieciągłości |
| `references/efekty-i-dzingle.md` | efekty interfejsu i narracyjne, rodzina dźwięków, dżingiel, sygnet marki |
| `references/mastering-i-eksport.md` | cele głośności, miejsce na głos pod lektorem, eksport do formatów |
| `references/przyklady-zlecen.md` | trzy rozpracowane zlecenia z liczbami: podkład pod lektora, pętla do aplikacji, dźwięki interfejsu |
| `references/pomiary.md` | czasy i oceny: zmierzone liczby wszystkich progów w paczce |
| `references/bledy-typowe-agenta.md` | czego agent zwykle nie robi i jak to naprawić |
| `references/diagnoza.md` | objaw, przyczyna, naprawa |
| `references/integracje.md` | współpraca z `acestep-ace-synth`, `python-lektor-voxcpm`, filmem, narzędziami głośności i odszumiania |
| `scripts/generuj.py` | jedno wczytanie modelu, wiele generacji z pliku zadań, także przeróbka i wypełnienie |
| `scripts/seria-wariantow.sh` | seria z `zadania.tsv` do katalogu i od razu tabela miar |
| `scripts/ocena-wariantow.sh` | tabela: Audiobox, CLAP, głośność, cisza, tempo, szew |
| `scripts/miary.py` | miary techniczne bez Audiobox: LUFS, true peak, cisza, widmo, tempo, szew pętli |
| `scripts/clap.py` | zgodność dźwięku z opisami (CLAP) |
| `scripts/petla.py` | pętla bez szwu z nagrania, z pomiarem szwu przed i po |
| `scripts/dostawa.sh`, `scripts/dostawa.py` | mastering do celu (sieć, podkład, film, dżingiel, efekt interfejsu) z kontrolą i eksport |
| `scripts/podklad-pod-mowe.py` | miks podkładu z lektorem z mierzonym odstępem mowa–podkład |
| `scripts/roznica.py` | kontrola, że wypełnienie zmieniło tylko okno, albo siła przeróbki |
| `assets/karta-brzmienia.yaml` | karta koncepcji do wypełnienia przed generowaniem |
| `assets/zadania-wzor.tsv` | wzór pliku zadań z trzema kierunkami i przykładem przeróbki |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-stable-audio` · danaco-id-0528 · plik `SKILL.md`
