---
skill: python-stable-audio
danaco-id: danaco-id-0528
program: python-stable-audio
plik: references/pomiary.md
temat: "Zmierzone czasy generowania, oceny, tempo, szew pętli i dostawa: liczby, na których stoją progi paczki"
---

# Pomiary

## Kiedy czytać ten plik

Czytaj, gdy planujesz budżet czasu serii albo chcesz wiedzieć, skąd wzięły się progi z `kryteria-jakosci.md`. Wszystkie liczby
z serwera danaco-nexus, 10–11.10.2026, `small-music` i `small-sfx`, 8 kroków, `--cfg-scale 1`, procesor, ziarno 1 jeśli nie
podano inaczej. Czego nie zmierzono, jest wyraźnie wskazane.

## Czas generowania

| Przebieg | Dźwięk | Czas generacji | Obciążenie serwera |
|---|---|---|---|
| wczytanie modelu (jedno na serię) | — | 21–38 s | umiarkowane do wysokiego |
| lo-fi, `small-music` | 8 s | 281,5 s | load kilkaset (inne sesje) |
| „relaxing background music” | 8 s | 23,5 s | load kilkanaście |
| przeróbka `--init-audio`, poziom 0,7 | 4 s | 33,4 s | load kilkanaście |
| kliknięcie, `small-sfx` | 2 s | 22,9 s | umiarkowane |
| dzwonek, `small-sfx` | 2 s | 40,4 s | umiarkowane |

Wniosek do budżetu: czas jednego kroku zależy od obciążenia kilkunastokrotnie (2–4 s na krok przy małym obciążeniu, 25–55 s
przy bardzo dużym), a nie od długości dźwięku w tym samym stopniu. Dlatego: seria w jednym procesie, krótkie fragmenty,
kolejka ciężkich prób, a długą serię w tle. Samo CLI zamawia 120 s, jeśli nie podasz `--duration`.

## Oceny i miary surowych plików

| Plik | CE | CU | PC | PQ | CLAP | LUFS | tempo | `cisza_konca_s` | `mowa_proc` | `szew_skok` |
|---|---|---|---|---|---|---|---|---|---|---|
| lo-fi 80 BPM, 8 s | 7,08 | 7,77 | 4,59 | 7,04 | 0,597 | −20,6 | 81 | 0,65 | 45,7 | 2,8 |
| „relaxing background music”, 8 s | 7,83 | 8,29 | 5,84 | 8,43 | 0,295 | −14,9 | 120 | 0,00 | 66,9 | 9,2 |
| przeróbka lo-fi → jazz, 4 s | 7,63 | 8,40 | 3,23 | 8,41 | 0,301 | −21,2 | 99 | 0,90 | 33,1 | 4,7 |
| kliknięcie, 2 s | 3,92 | 7,45 | 1,81 | 7,99 | 0,303 | −28,5 | — | 0,45 | 98,3 | — |
| dzwonek, 2 s | 4,14 | 7,62 | 1,83 | 7,71 | 0,181 | −21,9 | — | 1,20 | 4,9 | — |

Co z tego wynika dla progów:

- Rozrzut między ziarnami dla jednego opisu lo-fi: CLAP 0,505–0,579 (trzy ziarna, wcześniejszy pomiar); różnica między dwoma
  bliskimi opisami bywa mniejsza, więc opis oceniasz średnią z ziaren.
- Tempo: zamówione 80 BPM dało 81; opis bez tempa dał 120. Przeróbka z poziomem szumu 0,7 zmieniła tempo źródła (81) na 99.
- Cisza na końcu 0–1,2 s: model wycisza koniec nie zawsze; pętli nie wolno robić z niezmienionego wycinka.
- Pasmo mowy: ogólna muzyka ma 67% energii w 250 Hz–4 kHz, lo-fi 46%, trio jazzowe 33%.
- Widmo jest ciemne: krawędź 95% energii 624–877 Hz dla muzyki.

## Pętla

Lo-fi 80 BPM, 8 s surowego pliku, `petla.py`:

| Pętla | Skok na szwie przed → po | Różnica poziomu na styku | Tempo |
|---|---|---|---|
| 2 takty (6 s) | 50,3 → 0,8 | 1,4 dB | 80 |
| 1 takt (3 s) | 18,9 → 1,5 | 7,5 dB (powyżej progu ±2 dB) | 80 |

Skok surowego wycinka bez zszycia: 2,8 przy fadzie końcowym (cały plik), 18,9–50,3 przy wycinku bez fadu.

## Dostawa

Lo-fi 8 s po `dostawa.sh` do różnych celów:

| Cel | LUFS | True peak | Obcięte próbki | `cisza_konca_s` |
|---|---|---|---|---|
| sieć | −14,0 | −1,10 | 0 | 0,50 |
| podkład pod mowę | −16,0 | −1,10 | 0 | 0,55 |
| film | −22,8 | −5,31 | 0 | 0,70 |
| dżingiel (z lo-fi, przycięty do 7,56 s) | −14,0 | −1,10 | 0 | 0,05 |

Efekty interfejsu po `dostawa.sh efekt-ui`: kliknięcie 1,62 s, TP −2,99, ogon 0; dzwonek 1,02 s, TP −2,89, ogon 0,05 s.
Miks lo-fi z lektorem (`podklad-pod-mowe.py`): −16,0 LUFS, TP −2,23, odstęp mowa–podkład 14,2 dB; podkład ogólny: TP −1,24,
odstęp 15,5 dB.

## Czego nie zmierzono

Dżingiel generowany od zera opisem „ends on a final chord”, podkład z opisu wzorcowego pod lektora, rytm taneczny 120 BPM
i wypełnienie fragmentu (`--inpaint-audio`) nie zostały w tej paczce wygenerowane i zmierzone (serwer w trakcie prac był
zajęty, a potem zwolniono procesor). Przepisy i skrypty są sprawdzone na dźwięku syntetycznym i na plikach pochodnych z
pomiarów powyżej; liczby dla tych czterech przypadków zmierz sam przy pierwszym użyciu i dopisz do karty brzmienia.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-stable-audio` · danaco-id-0528 · plik `references/pomiary.md`
