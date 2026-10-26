---
skill: hyperframes
danaco-id: danaco-id-1139
program: hyperframes
plik: references/integracje.md
temat: "Współpraca z innymi programami serwera: ffmpeg, fastwan, depthflow, lektor VoxCPM, muzyka ACE-Step, python-ocena"
---

# Integracje

## Kiedy czytać ten plik

Czytaj, gdy film potrzebuje elementu, którego HyperFrames nie robi: ruchu zdjęcia, materiału wideo, głosu,
muzyki, montażu albo oceny. HyperFrames składa kompozycję z HTML; resztę dostarczają programy katalogu, a
ich własne paczki opisują obsługę. Poniżej tylko miejsce styku.

| Potrzeba | Program | Styk z kompozycją |
|---|---|---|
| ruch ze zdjęcia (paralaksa, najazd z głębi) | `depthflow` | wynik `mp4` umieszczasz jako `<video src data-start data-duration>` w scenie; zdjęcie w tle uderzenia daje „ujęcie” bez planu filmowego |
| ujęcia z generatora wideo (b-roll) | `fastwan` | krótkie klipy (kilka sekund) jako `<video>`; przytnij i ujednolić kolor w `ffmpeg` przed wczytaniem |
| lektor po polsku | `python-lektor-voxcpm` (naturalny), `piper` (szybki) | `<audio id="glos" src="glos.wav" data-start data-duration>`; długość nagrania ustala czas scen |
| muzyka, podkład, uderzenia | `acestep-ace-synth` | `<audio id="muzyka" ... data-volume="0.4" data-fade-out="1.5">`; akcenty podkładu wyznaczają czasy uderzeń |
| przycinanie, sklejanie, kodowanie, głośność | `ffmpeg` | przed kompozycją: `-ss/-t`, po renderze: `ebur128`, `loudnorm`, mux ścieżki |
| ocena klatek i rytmu | `python-ocena` | `scripts/ocena-ruchu.py` i skrypty paczki `python-ocena` (`ocena-klatek.md`) |
| napisy słowo po słowie | `whisperx` | `references/napisy-lektor-muzyka.md` |

## Kolejność przy filmie z dźwiękiem

1. Tekst lektora (po polsku, w całości) i podkład: wygeneruj i zmierz długość (`ffprobe`).
2. Wyznacz czasy: akcenty muzyki (`ffmpeg -af astats` albo odsłuch narysowanej obwiedni) i końce zdań lektora.
3. Rozpisz czasy scen z tych liczb i dopiero buduj kompozycję: `data-duration` korzenia równa długości dźwięku.
4. Po renderze zmierz `Integrated loudness` (cel dla mowy w sieci ok. −16 LUFS, podkład pod głosem ok. 12 dB niżej).

## Wideo wewnątrz kompozycji

- `<video>` ma `muted`, `playsinline`, względny `src` w projekcie, `data-start` i `data-duration`; bez `crossorigin`.
- Klip zgrywa się z kompozycją tylko wtedy, gdy ma stały `fps` równy `fps` projektu: przekoduj `ffmpeg -r 30` przed
  wczytaniem. Zmienny `fps` daje szarpanie.
- Ciężkie generowanie (`fastwan`, `depthflow`) uruchamiaj osobno i ich wynik wczytuj jako gotowy plik; nie łącz tego
  z renderem HyperFrames na jednym koncie w tym samym czasie (serwer współdzielony, kolejka ciężkich prób).

## Czego nie dublować

Obsługa lektora, muzyki, obrazu generowanego i ruchu zdjęć jest w paczkach wymienionych programów. Ta paczka
opisuje tylko, gdzie ich wynik wchodzi do kompozycji i jak z niego wynikają czasy scen.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `hyperframes` · danaco-id-1139 · plik `references/integracje.md`
