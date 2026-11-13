---
skill: python-lektor-voxcpm
danaco-id: danaco-id-0526
program: python-lektor-voxcpm
plik: references/integrations.md
temat: "Współpraca z innymi programami serwera: kiedy który lektor, ocena, odszumianie, głośność, film i muzyka"
---

# Integracje: potok z innymi programami

## Kiedy czytać ten plik

Czytaj, gdy wybierasz silnik mowy, składasz lektora z muzyką i filmem albo dobierasz narzędzie do oceny, odszumiania
lub głośności. Ta paczka odsyła do innych i nie powtarza ich przepisów.

## Który lektor (dane z paczek serwera, 10.10.2026)

| Potrzeba | Program | Czemu | Dane z paczki programu |
|---|---|---|---|
| głos z opisu bez próbki, 48 kHz, finalny lektor | `python-lektor-voxcpm` | jedyny tworzący głos z opisu | RTF 2–2,5 na wolnym serwerze; ok. 11 GB pamięci |
| szkic, setki komunikatów, powiadomienia | `piper`, `python-lektor-lekkie` | ułamek sekundy na zdanie | Piper RTF ok. 0,08; Supertonic RTF 0,13–0,21 |
| lektor z ekspresją (`exaggeration`) i znakiem wodnym | `python-lektor-chatterbox` | sterowanie ekspresją, 24 kHz | RTF ok. 5 na spokojnym serwerze |
| polski męski głos o spokojnej prozodii z próbki i transkrypcji | `python-lektor-f5` | głos „Marek”, 24 kHz | RTF ok. 6 przy `--nfe 16` |
| lekki klon na słabszej maszynie | `lektor-moss-nano` | ok. 1 GB pamięci, 48 kHz | RTF ok. 0,85 |
| klon 44,1 kHz z ziarnem | `lektor-audio8` | | RTF ok. 1,3 |
| ponad 600 języków | `lektor-omnivoice` | | RTF ok. 3 |
| zmiana barwy gotowego nagrania | `python-glos-konwersja` | działa na pliku | |

Wartości RTF pochodzą z paczek tych programów, mierzone na innych zdaniach i przy innym obciążeniu serwera; służą
do rzędu wielkości (planowanie czasu), a nie do rankingu jakości. Rankingu jakości między silnikami ta paczka nie
rozstrzyga: wybór ma wynikać z koncepcji głosu (kto mówi), z wymaganego trybu (opis, klon) i z miar wariantów.
Praktyczny schemat: szkic tekstu i rytmu `piper` lub `python-lektor-lekkie`, dopiero zatwierdzony tekst do VoxCPM2.

## Ocena i kontrola

| Zadanie | Program | Uwaga |
|---|---|---|
| transkrypcja i zgodność z tekstem | `whisperx` | `--model turbo --language pl --compute_type int8 --model_cache_only True`; `ocena_wariantow.sh` robi to jednym wywołaniem dla wszystkich wariantów |
| ocena jakości mowy (PQ, CE, CU, PC) | `audiobox-aesthetics` | tylko porównanie wariantów tego samego tekstu; nie wykrywa złego słowa |
| LUFS, true peak, próbki obcięte | `python-dzwiek` (`raport_audio.py`) | przed i po masteringu |
| odszumianie próbki do klonu | `deep-filter` | przed klonem, nie po syntezie |
| głośność wsadowa, bez kodu | `ffmpeg-normalize` | `-t -16 -ar 48000` albo `-t -23` |
| mastering do celu z sufitem true peak, raport techniczny | `python-dzwiek` | `scripts/dostawa_mowy.sh` używa jego środowiska (pedalboard, pyloudnorm) i eksportuje formaty |

## Z muzyką i filmem

- Muzyka pod lektora: `acestep-ace-synth` (paczka wiodąca muzyki) i skrypt dostawy z jej paczki z celem `podklad`
  (−22 LUFS, sufit −1,5 dBTP); lektor −16 LUFS (sieć) leży w pasmie mowy, więc podkład ma być instrumentalny
  (`[Instrumental]`), nie wokalny.
- Film: napisy z czasów słów daje `whisperx` (skrypt `srt_ze_slow.py` w jego paczce), montaż na ścieżce lektora
  prowadzą `hyperframes` i `ffmpeg`; mapa `*.segmenty.tsv` tej paczki podaje początek i koniec każdego zdania
  w sekundach, więc zdanie można dopasować do ujęcia i wymienić bez ponownej syntezy całości.
- Ust w ruchu (awatar mówiący) dotyczą paczki programów `python-awatar-*`, które przyjmują WAV lektora.

## Zasób pamięci i zlecenia równoległe

Proces VoxCPM2 zajmuje ok. 11 GB pamięci i do 8 wątków; kilka procesów naraz wyczerpuje pamięć. Serię wariantów
i długi tekst generuj jednym procesem (jedno wczytanie modelu), a ocenę uruchamiaj dopiero po zakończeniu syntezy.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-lektor-voxcpm` · danaco-id-0526 · plik `references/integrations.md`
