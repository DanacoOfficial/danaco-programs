---
name: python-lektor-voxcpm
description: "Lektor po polsku w 48 kHz modelem VoxCPM2 na CPU, od koncepcji głosu do dostarczonego pliku: kto mówi i do kogo, przygotowanie tekstu pod mowę (liczby, daty, skróty, nazwy obce zapisane fonetycznie, interpunkcja i pauzy), głos z opisu słownego (Voice Design) albo klon z próbki z transkrypcją, seria wariantów z ziarnami, ocena miarami (transkrypcja WhisperX: WER i CER, polskie znaki, tempo, pauzy, Audiobox), długi tekst zdanie po zdaniu ze stałym ziarnem, mapą segmentów i poprawką pojedynczych zdań, normalizacja do −16 LUFS (sieć) lub −23 LUFS (nadawanie) i eksport. Używaj zawsze, gdy pada: lektor do filmu, głos lektora z opisu, klon głosu, audiobook, zapowiedź marki, przeczytaj tekst po polsku. Szkic daje piper, ekspresję python-lektor-chatterbox, muzykę acestep-ace-synth."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (ok. 11 GB RAM na proces); pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-0526
  program: python-lektor-voxcpm
  dziedzina: dzwiek
  plik: SKILL.md
  wersja-programu: "VoxCPM2 (2B)"
---

# python-lektor-voxcpm — lektor od koncepcji głosu do dostawy

Środowisko Pythona z modelem VoxCPM2 (autoregresja z dyfuzją, wbudowana superrozdzielczość AudioVAE). To jedyny lektor
na serwerze, który tworzy nowy głos z opisu słownego bez próbki; klonuje też głos z próbki (nawet 16 kHz) i zawsze oddaje
48 kHz. Język rozpoznaje sam z treści. Głos osoby trzeciej klonujesz wyłącznie za jej zgodą.

Model nie ma pomysłu ani słuchu. Wynik jest tak dobry, jak koncepcja głosu i przygotowanie tekstu, które mu dasz, oraz
jak ocena po generowaniu. Pierwsze losowanie bywa poprawne i anonimowe; cyfry, nazwy obce i długie zdania model czyta
niepewnie. Ta paczka uczy całej pętli, a samo uruchomienie modelu jest jej najmniejszą częścią.

## Jak myśleć o zadaniu

1. **Koncepcja przed opisem.** Rdzeń w jednym zdaniu (kto mówi, do kogo, w jakim momencie), złoża znaczeń marki lub filmu
   przełożone na cechy głosu, trzy kierunki o różnych ideach, test (`references/koncepcja-glosu.md`, karta
   `assets/karta-glosu.yaml`). Błąd typowy: „profesjonalny męski lektor”, który pasuje do każdej marki i do żadnej.
2. **Tekst przygotowany pod mowę.** Liczby, daty, kwoty, skróty i nazwy obce zapisane tak, jak mają zabrzmieć
   (`scripts/przygotuj_tekst.py`, `references/text-preparation.md`). Interpunkcja steruje oddechem i pauzą.
3. **Krótko, potem długo.** Warianty na jednym zdaniu 15–25 s mowy (jeden na kierunek, po trzy ziarna), wybór, dopiero potem
   cały tekst. Czas rośnie z długością, więc cały tekst z niewybranego kierunku to najdroższy błąd.
4. **Miara uzupełnia słuch, którego nie masz.** Transkrypcja WhisperX porównana z tekstem daje WER i CER, kontrola polskich
   znaków wykrywa utratę „ą, ę, ó, ł”, Audiobox ocenia jakość mowy (`scripts/ocena_wariantow.sh`). Miary odsiewają wady;
   o idei decydujesz Ty, a początek, łączenia i nazwy własne odsłuchuje człowiek.
5. **Poprawka punktowa, nie ponowna synteza.** Długi tekst powstaje zdanie po zdaniu ze stałym ziarnem i mapą segmentów;
   błędne zdanie wymieniasz (`--napraw`) bez ruszania reszty.
6. **Dostawa do celu.** Surowy wynik ma −19…−26 LUFS zależnie od ziarna (zmierzone). Sieć −16 LUFS, nadawanie −23 LUFS, sufit true peak mierzony po
   obróbce (`scripts/dostawa_mowy.sh`).

## Kiedy ten lektor, a kiedy inny

| Zadanie | Program |
|---|---|
| głos z opisu bez próbki, finalny lektor 48 kHz, audiobook jednym głosem | `python-lektor-voxcpm` |
| szybki szkic tekstu i rytmu, setki komunikatów | `piper`, `python-lektor-lekkie` |
| lektor z ekspresją (`exaggeration`) i znakiem wodnym | `python-lektor-chatterbox` |
| polski męski głos „Marek” z próbki i transkrypcji | `python-lektor-f5` |
| lekki klon, ok. 1 GB pamięci | `lektor-moss-nano`; 44,1 kHz z ziarnem — `lektor-audio8` |
| ponad 600 języków | `lektor-omnivoice` |
| zmiana barwy gotowego nagrania | `python-glos-konwersja` |
| odszumienie próbki przed klonem | `deep-filter` |
| muzyka pod lektora | `acestep-ace-synth` |

Czasy i wybór z danych paczek: `references/integrations.md`; zmierzone liczby VoxCPM2: `references/measurements.md`.

## Na tym serwerze

| Element | Wartość (sprawdzone 10–11.10.2026) |
|---|---|
| polecenie | `python-lektor-voxcpm` → `/danaco-nexus/danaco-programs/audio/lektor/voxcpm/srodowisko/bin/python` |
| model | `/danaco-nexus/danaco-programs/models/lektor/voxcpm2` (`model.safetensors`, `audiovae.pth`, `config.json`, `tokenizer.json`) |
| wynik | WAV 48 000 Hz mono |
| zasoby | ok. 11 GB RSS na proces; CPU, `bfloat16` |
| czas | zdanie 4–5 s mowy w 16–25 s (RTF 3,7–6,2), model 27 s, pierwsze zdanie serii nawet RTF 10; `references/measurements.md` |
| próby | jeden proces naraz, `nice -n 10`, `timeout`, najwyżej 8 wątków; zadania ciężkie przez kolejkę miejsc |

## Przepływ pracy (skrót)

1. **Karta głosu** (`assets/karta-glosu.yaml`): rdzeń, słuchacz, złoża, trzy kierunki, tempo w znakach na sekundę, emocja, cel.
2. **Tekst:** `python3 "$SKILL_DIR/scripts/przygotuj_tekst.py" tekst.txt -o tekst-gotowy.txt 2> zamiany.tsv`; przejrzyj `zamiany.tsv`,
   popraw odmianę, zapisz nazwy obce fonetycznie.
3. **Warianty:** `warianty.tsv` (wzór `assets/warianty-wzor.tsv`), potem
   `python-lektor-voxcpm "$SKILL_DIR/scripts/seria_glosow.py" warianty.tsv w --ziarna 7,11,23` w tle.
4. **Miary:** `bash "$SKILL_DIR/scripts/ocena_wariantow.sh" warianty.tsv w` — `miary.tsv` z WER, CER, znakami polskimi, tempem,
   pauzami, głośnością, CE, PQ, CU.
5. **Wybór:** progi z `references/quality-criteria.md`; wpis w karcie: wariant, ziarno, powód z liczbami.
6. **Cały tekst:** `lektor_voxcpm.py tekst-gotowy.txt lektor.wav --opis "(…)" --seed N`; poprawki `--napraw 3,5:11`.
7. **Dostawa:** `bash "$SKILL_DIR/scripts/dostawa_mowy.sh" lektor.wav siec wynik wav,mp3` (lub `nadawanie`); wynik ZGODNY albo kod 1.

Szczegóły kroków, decyzje na rozwidleniach i budżet czasu: `references/workflow.md`.

## API

```python
from voxcpm import VoxCPM
m = VoxCPM.from_pretrained('/danaco-nexus/danaco-programs/models/lektor/voxcpm2', load_denoiser=False,
                           local_files_only=True, device='cpu', optimize=False)
wav = m.generate(text='(Starszy mężczyzna, spokojny, ciepły głos)Witamy w serwisie.', cfg_value=2.0, inference_timesteps=10)
# klon: reference_wav_path='probka.wav'; najwierniej: także prompt_wav_path='probka.wav', prompt_text='transkrypcja próbki'
# zapis: soundfile.write('wynik.wav', wav, m.tts_model.sample_rate)  → 48 000 Hz
```

| Parametr | Znaczenie |
|---|---|
| opis w nawiasie na początku `text` | Voice Design: płeć, wiek, barwa, emocja, tempo; z próbką zmienia tylko styl |
| `cfg_value` | trzymanie się opisu i próbki (2,0 sprawdzone) |
| `inference_timesteps` | kroki dyfuzji; 10 to kompromis, 20 nie poprawiło zrozumiałości, a wydłużyło czas o ok. 30% |
| `reference_wav_path` | klon z próbki ze sterowaniem stylu |
| `prompt_wav_path` + `prompt_text` | klon najwyższej wierności (ten sam plik co `reference_wav_path`) |
| `retry_badcase`, `retry_badcase_max_times` | model sam ponawia wynik o nienaturalnym stosunku długości dźwięku do tekstu (do 3 razy); wydłuża czas zdania |
| `normalize` | nie używaj: zamienia polskie liczby na angielskie |
| `generate_streaming(...)` | fragmenty do odtwarzania na żywo; pierwszy po 0,5 s, całość wolniej |

`local_files_only=True` i ścieżka lokalna, inaczej `from_pretrained` sięga do sieci. `load_denoiser=False`, bo modelu odszumiacza
nie ma na dysku.

## Przepisy

### Przepis 1. Środowisko i pliki modelu

```bash przepis
python-lektor-voxcpm -c 'import voxcpm; print("voxcpm-ok")' 2>/dev/null
for f in model.safetensors audiovae.pth config.json; do test -s "/danaco-nexus/danaco-programs/models/lektor/voxcpm2/$f" || echo "brak $f"; done; echo pliki-sprawdzone
# oczekiwane: voxcpm-ok
# oczekiwane: pliki-sprawdzone
```

### Przepis 2. Przygotowanie tekstu: liczby, daty, kwoty, skróty i nazwy obce

```bash przepis
printf 'W 2026 roku sklep przy ul. Lipowej zarobił 1234 zł, czyli 56,78%% więcej. Zapraszamy 10.10.2026 o godz. 14:30, Danaco Nexus.\n' > tekst.txt
python3 "$SKILL_DIR/scripts/przygotuj_tekst.py" tekst.txt -o gotowy.txt 2> zamiany.tsv
cat gotowy.txt
cut -f1 zamiany.tsv | sort -u | tr '\n' ' '
# oczekiwane: dwa tysiące dwudziestym szóstym roku
# oczekiwane: tysiąc dwieście trzydzieści cztery złote
# oczekiwane: pięćdziesiąt sześć i siedemdziesiąt osiem setnych procent
# oczekiwane: dziesiątego października dwa tysiące dwudziestego szóstego roku o godzinie czternastej trzydzieści
# oczekiwane: Danako Neksus
```

Skrypt wypisuje na stderr każdą zamianę (typ, przed, po), więc przypadek i odmianę przeglądasz, a nie zgadujesz. Cyfry, których
nie umie zamienić, zostają i dają kod 1.

### Przepis 3. Długi tekst: jeden plik, mapa segmentów i poprawka jednego zdania

`scripts/lektor_voxcpm.py` dzieli tekst na zdania (pusta linia to nowy akapit i dłuższa pauza), dokleja opis głosu do każdego
zdania, przed każdym ustawia to samo ziarno, przycina ciszę z brzegów segmentów i zapisuje `.segmenty.tsv` (nr, początek, koniec,
ziarno, poziom, tekst) oraz każdy segment osobno w `.segmenty/`. `--napraw` generuje ponownie tylko wskazane segmenty.

```bash przepis-bez-uruchomienia
# powód: model 11 GB; czas zdania zależy od obciążenia serwera (16 s na spokojnym, kilka minut przy obciążeniu powyżej 100) i przekracza limit przepisu
# opcja-spoza-pomocy: --opis — pomoc skryptu scripts/lektor_voxcpm.py (argparse)
# opcja-spoza-pomocy: --seed — pomoc skryptu scripts/lektor_voxcpm.py (argparse)
# opcja-spoza-pomocy: --napraw — pomoc skryptu scripts/lektor_voxcpm.py (argparse)
printf 'Dzień dobry, witamy w serwisie.\n\nZapraszamy ponownie.\n' > tekst.txt
OMP_NUM_THREADS=4 nice -n 10 python-lektor-voxcpm "$SKILL_DIR/scripts/lektor_voxcpm.py" tekst.txt lektor.wav --opis "(Spokojny męski głos)" --seed 7 2> log.txt
grep -o 'zapisano lektor.wav' log.txt
echo "czestotliwosc=$(soxi -r lektor.wav) segmentow=$(wc -l < lektor.segmenty.tsv) pliki=$(ls lektor.segmenty | grep -c seg-)"
OMP_NUM_THREADS=4 nice -n 10 python-lektor-voxcpm "$SKILL_DIR/scripts/lektor_voxcpm.py" tekst.txt lektor.wav --opis "(Spokojny męski głos)" --napraw 2:11 2> naprawa.txt
cut -f4 lektor.segmenty.tsv | tr '\n' ' '
```

Oczekiwany wynik: `zapisano lektor.wav`, `czestotliwosc=48000 segmentow=2 pliki=2`, w mapie ziarna `7 11`. Uruchom jako zadanie w tle i czytaj `log.txt`.

Opcje skryptu: `--opis`, `--probka`, `--transkrypt` (klon najwyższej wierności), `--seed`, `--kroki`, `--cfg`, `--pauza`,
`--max-znakow`, `--napraw`, `--bez-przycinania`, `--wyrownaj`. Skrypt ostrzega przed cyframi, symbolami i skrótami.

### Przepis 4. Ocena wariantów: transkrypcja, WER, CER, polskie znaki, miary dźwięku

```bash przepis
# limit: 900
T='Dzień dobry, zapraszamy do biura firmy w Warszawie przy ulicy Lipowej.'
mkdir w
M=/danaco-nexus/danaco-programs/models/piper
echo "$T" | piper -q -m $M/pl_PL-gosia-medium.onnx -f w/a-gosia.wav > /dev/null
echo "$T" | piper -q -m $M/pl_PL-darkman-medium.onnx -f w/b-darkman.wav > /dev/null
printf 'nazwa\topis\ttekst\na-gosia\t\t%s\nb-darkman\t\t%s\n' "$T" "$T" > warianty.tsv
OMP_NUM_THREADS=4 bash "$SKILL_DIR/scripts/ocena_wariantow.sh" warianty.tsv w > tabela.txt 2> blad.txt
head -1 tabela.txt | tr '\t' '\n' | grep -c -e '^WER$' -e '^CER$' -e '^znaki_pl$' -e '^pauza_max_s$' -e '^PQ$'
wc -l < miary.tsv
# oczekiwane: 5
# oczekiwane: 3
```

Piper jest tu tylko źródłem prawdziwej polskiej mowy do próby oceny; wynik to dwa wiersze miar. Z wynikami VoxCPM2 postępujesz
tak samo (`w/` z `seria_glosow.py`).

### Przepis 5. Dostawa: mastering do celu z kontrolą i eksport

```bash przepis
sox -n -r 48000 -c 1 -b 16 we.wav synth 8 pinknoise vol -25dB
OMP_NUM_THREADS=4 bash "$SKILL_DIR/scripts/dostawa_mowy.sh" we.wav siec wynik wav,mp3 | tail -2
bash "$SKILL_DIR/scripts/dostawa_mowy.sh" we.wav niewiadomy wy2 2>&1 | grep -o 'Nieznany cel' || true
# oczekiwane: wynik.mp3
# oczekiwane: ZGODNY
# oczekiwane: Nieznany cel
# limit: 600
```

Cel `siec` to −16 LUFS i sufit −1,5 dBTP, `nadawanie` −23 LUFS i −1 dBTP; własny cel: `LUFS;SUFIT` (np. `'-19;-1.5'`). Mastering i kontrola
działają w `python-dzwiek` (`pedalboard`, `pyloudnorm`); raport techniczny nagrania i mastering muzyki opisuje paczka `python-dzwiek`.

## Procedura dla zlecenia

1. Karta głosu i trzy kierunki (`references/koncepcja-glosu.md`).
2. Tekst po `przygotuj_tekst.py`, nazwy obce fonetycznie, zdania do ok. 150 znaków.
3. Sprawdź `free -g` (ok. 11 GB na proces) i `cat /proc/loadavg`; jeden proces, `nice`, `timeout`, w tle.
4. Seria wariantów z ziarnami → `ocena_wariantow.sh` → wybór z liczbami w karcie.
5. Cały tekst `lektor_voxcpm.py` z wybranym opisem i ziarnem; kontrola transkrypcją i odsłuchem; poprawki `--napraw`.
6. `dostawa_mowy.sh` do celu; wynik, karta i mapa segmentów do katalogu projektu; pliki robocze usunąć.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| liczba przeczytana inaczej niż w tekście | cyfry; `normalize=True` daje angielskie liczby | `przygotuj_tekst.py`, liczby słownie |
| nazwa obca z polską wymową | pisownia oryginalna | zapis fonetyczny, `assets/wymowa.tsv` |
| ten sam tekst, inny wynik | brak ziarna | ziarno przed każdym zdaniem (skrypt to robi) |
| barwa dryfuje | opis nie w każdym zdaniu, różne ziarna | opis i ziarno stałe |
| `ModuleNotFoundError: voxcpm` | interpreter systemowy | `python-lektor-voxcpm` |
| `Killed` | kilka procesów po 11 GB | jeden proces |
| WER 0%, a słowo złe | ASR poprawia kontekstem | odsłuch słów z karty „polskie_znaki_krytyczne” |

Dalsze objawy i naprawy: `references/diagnosis.md`.

## Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| `references/koncepcja-glosu.md` | zanim napiszesz pierwszy opis głosu: rdzeń, słuchacz, złoża, kierunki, tempo i emocja |
| `references/text-preparation.md` | przed każdą syntezą: liczby, daty, skróty, nazwy obce, akcenty, interpunkcja i pauzy |
| `references/voice-description.md` | pisanie opisu w nawiasie i wyniki zmierzone na tym samym zdaniu |
| `references/voice-cloning.md` | gdy głos ma być z próbki: wymagania próbki, transkrypcja, tryby |
| `references/workflow.md` | kolejność kroków, decyzje na rozwidleniach, budżet czasu, lista kontrolna |
| `references/quality-criteria.md` | progi liczbowe wyboru wariantu i dostawy, lista kontrolna przed oddaniem |
| `references/measurements.md` | czasy, pamięć, wyniki serii (ziarna, opisy, klon, nazwy obce, pauzy) z 10–11.10.2026 |
| `references/common-agent-mistakes.md` | czego agent zwykle nie robi, złe i dobre przykłady |
| `references/examples-narration.md` | rozpracowane zlecenie od karty głosu do dostawy |
| `references/diagnosis.md` | objaw, przyczyna, naprawa |
| `references/integrations.md` | który lektor, ocena, odszumianie, głośność, film i muzyka |
| `scripts/przygotuj_tekst.py` | tekst pod mowę: liczby, daty, godziny, kwoty, jednostki, skróty, nazwy obce |
| `scripts/seria_glosow.py` | seria wariantów (opis albo próbka, wiele ziaren) z jednego wczytania modelu |
| `scripts/ocena_wariantow.sh`, `scripts/ocena_mowy.py` | miary wariantów: WER, CER, znaki polskie, tempo, pauzy, LUFS, Audiobox |
| `scripts/lektor_voxcpm.py` | długi tekst zdanie po zdaniu: stałe ziarno, mapa segmentów, `--napraw` |
| `scripts/dostawa_mowy.sh`, `scripts/dostawa_mowy.py` | mastering do −16 lub −23 LUFS z kontrolą i eksport WAV, MP3, Opus |
| `assets/karta-glosu.yaml` | karta koncepcji do wypełnienia przed generowaniem |
| `assets/warianty-wzor.tsv` | wzór pliku wariantów z trzema kierunkami |
| `assets/skroty.tsv`, `assets/wymowa.tsv` | tabele skrótów i zapisów fonetycznych używane przez `przygotuj_tekst.py` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-lektor-voxcpm` · danaco-id-0526 · plik `SKILL.md`
