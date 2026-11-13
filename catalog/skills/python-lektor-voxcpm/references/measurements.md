---
skill: python-lektor-voxcpm
danaco-id: danaco-id-0526
program: python-lektor-voxcpm
plik: references/measurements.md
temat: "Pomiary VoxCPM2 na CPU z 11.10.2026: czasy, pamięć, ziarna, opisy głosu, klon, nazwy obce, pauzy, głośność surowego wyniku"
---

# Pomiary VoxCPM2 (11.10.2026)

## Kiedy czytać ten plik

Czytaj przy planowaniu czasu, ustalaniu progów wyboru wariantu i gdy chcesz wiedzieć, jak bardzo wynik zależy od ziarna,
opisu i trybu klonu. To pomiar małej serii (8 generowań, jedno zdanie 15 słów, dwa opisy głosu, trzy ziarna), a nie
benchmark: wnioski oznaczają kierunek i rząd wielkości, progi z `quality-criteria.md` z nich wynikają.

## Warunki

Serwer współdzielony, obciążenie 30–45 (32 rdzenie), proces z ośmioma wątkami, `inference_timesteps` 10, `cfg_value` 2,0,
jedno wczytanie modelu na serię. Zdania: „Miód z pasieki pod Lublinem powstaje od dwudziestu lat, w tym samym rytmie,
co lato.” (zdanie próbne o pasiece, 15 słów) i „Zimą ule odpoczywają, a pszczoły czekają na pierwsze słońce.” (zdanie próbne o zimie, 9 słów). Opisy: męski „(Spokojny głos
męski w średnim wieku, ciepły, niski, wolne tempo, jak w filmie dokumentalnym)”, kobiecy „(Młoda kobieta, jasny pogodny głos,
żywe tempo, uśmiech w głosie, jak w reklamie)”. Ocena: `scripts/ocena_wariantow.sh` (WhisperX turbo, Audiobox).

## Czas i pamięć

| Pozycja | Wynik |
|---|---|
| wczytanie modelu | 27 s (pliki w pamięci podręcznej systemu) |
| pamięć szczytowa procesu | 11,3 GB |
| pierwsze generowanie serii (5,1 s mowy) | 52,7 s, RTF 10,3 (rozgrzewka) |
| kolejne zdania 3,8–5,4 s mowy | 15,6–25,0 s, RTF 3,7–6,2 |
| zdania z nazwami obcymi (5,6 i 5,8 s mowy) | 64,7 s i 39,0 s, RTF 11,6 i 6,8 |
| cała seria 8 zdań (39,5 s mowy) | 4,3 min generowania i 27 s wczytania modelu |

Zdania z nazwami obcymi trwały 2–3 razy dłużej niż zdania zwykłe przy podobnej długości dźwięku; przyczyna nie została
ustalona (model ponawia wynik o nienaturalnym stosunku długości dźwięku do tekstu, do 3 razy; nie sprawdzono, czy to
zadziałało). Planuj nie poniżej RTF 6 przy obciążeniu 30–45 i RTF 10 dla pierwszego zdania i zdań z nazwami obcymi.
Wcześniejsze pomiary paczki: RTF 2–2,5 na spokojnym serwerze.

**Przeciążenie serwera.** Przy obciążeniu 120–150 (kilku agentów generujących naraz) to samo zdanie „Dzień dobry, witamy
w serwisie.” (1,60 s mowy) trwało 315 s (RTF ok. 200), a pojedynczy krok generowania 60–80 s wobec ułamka sekundy przy obciążeniu
30–45; pasek postępu pokazywał wtedy kilka godzin do końca zdania. Przy `cat /proc/loadavg` powyżej ok. 100 nie zaczynaj serii:
poczekaj albo zmniejsz liczbę wątków i zleć jedno zdanie, a pomiar czasu zapisz w karcie.

Czas oczekiwania na wolne miejsce w kolejce ciężkich prób (kilka agentów naraz) bywa dłuższy niż sama synteza:
w tej serii kilkanaście minut. Zadanie ciężkie zawsze w tle.

## Ziarno: ten sam opis, ten sam tekst (zdanie próbne o pasiece, opis męski)

| Ziarno | Długość mowy | Znaki na s | LUFS surowo | PQ | CE | CU | mediana f0 (pyin) |
|---|---|---|---|---|---|---|---|
| 7 | 5,12 s | 13,3 | −22,8 | 7,66 | 6,20 | 6,71 | 125 Hz |
| 11 | 4,32 s | 16,0 | −19,5 | 7,27 | 5,69 | 6,13 | 129 Hz |
| 23 | 5,44 s | 12,6 | −25,5 | 7,24 | 5,59 | 6,44 | 164 Hz |

Wnioski:

- **Ziarno zmienia tempo o 27% (12,6 do 16,0 znaków na sekundę) i głośność surową o 6 LU.** Przymiotnik „wolne tempo”
  w opisie nie gwarantuje tempa: najszybsze zdanie miało ten sam opis co najwolniejsze. Tempo ustalasz miarą
  `znaki_na_s` i wyborem ziarna, a nie słowem w opisie.
- Ziarno 23 dało wyraźnie wyższy ton (mediana 164 Hz wobec 125–129 Hz) przy tym samym opisie męskim: barwę wybieraj
  po ziarnach, nie po pierwszym losowaniu. Miara f0 jest przybliżona (pyin); ocenę płci i barwy potwierdź odsłuchem.
- Różnica CE między ziarnami 0,6, PQ 0,4: ponad próg remisu (0,3), więc seria trzech ziaren na kierunek ma sens.

## Opis: męski i kobiecy (zdanie próbne o pasiece, ziarno 7)

| Opis | Długość | Znaki na s | LUFS surowo | PQ | CE | CU | mediana f0 |
|---|---|---|---|---|---|---|---|
| męski, „wolne tempo” | 5,12 s | 13,3 | −22,8 | 7,66 | 6,20 | 6,71 | 125 Hz |
| kobiecy, „żywe tempo” | 5,44 s | 12,5 | −22,4 | 7,76 | 6,05 | 6,62 | 141 Hz |

Opis „żywe tempo” dał wolniejsze zdanie niż „wolne tempo” z innego ziarna: tempo zależy od ziarna i tekstu bardziej niż od
słów. Opisy różnicują barwę, a tempo i energię koryguj drugą serią ziaren albo parametrem `--pauza` i cięciem tekstu.

## Klon z próbki własnego głosu (zdanie próbne o zimie, ziarno 7; próbka: wariant męski, ziarno 7)

| Tryb | Długość | Znaki na s | Cisza na początku | LUFS | PQ | CE | CU |
|---|---|---|---|---|---|---|---|
| próbka (`reference_wav_path`) | 4,00 s | 13,0 | 0,00 s | −24,2 | 7,50 | 5,93 | 6,47 |
| próbka i transkrypcja (`prompt_wav_path`, `prompt_text`) | 3,84 s | 15,3 | **0,48 s** | −22,8 | 7,29 | 5,54 | 6,37 |

Tryb z transkrypcją dał 0,48 s ciszy na początku (inne wyniki serii: 0,00 s) i szybsze tempo; ocena Audiobox była o 0,2–0,4
niższa. Wniosek: ciszę z brzegów segmentów przycinaj (robi to `lektor_voxcpm.py`), a tryb z transkrypcją wybieraj ze względu
na wierność barwy sprawdzoną słuchem, nie ze względu na miarę jakości. Podobieństwo do próbki nie ma w tej paczce miary.

## Nazwy obce: pisownia oryginalna czy fonetyczna (ziarno 7, opis męski)

Zdanie: „Zamówienia obsługuje Nexus firmy Danaco, a fakturę podpisuje pan Müller z Zurychu.” (wzorzec w obu wierszach to
pisownia oryginalna) i wersja fonetyczna „Neksus … Danako … Miuler”.

| Wariant | WER | Znaki polskie | Najdłuższa pauza | Długość | PQ | CE |
|---|---|---|---|---|---|---|
| pisownia oryginalna | 0,0% | 100% | 0,08 s | 5,60 s | 7,60 | 6,00 |
| zapis fonetyczny | 0,0% | 100% | 0,38 s | 5,76 s | 7,61 | 6,08 |

**Transkrypcja nie rozróżnia obu wariantów**: WhisperX zapisał w obu „Nexus … Danaco … Müller”, bo model rozpoznawania
poprawia obcą wymowę z kontekstu. WER 0% nie dowodzi więc poprawnej wymowy nazwy. Zapis fonetyczny pozostaje domyślnym
zabezpieczeniem dla nazw, których polska wymowa z pisowni oryginalnej byłaby błędna (Piper czyta „Danaco” jako „danatso”),
a wymowę nazwy marki sprawdza człowiek. Kierunek wymowy VoxCPM2 przy pisowni oryginalnej nie został ustalony tą miarą.

## Liczby zapisane słownie a transkrypcja

WER 6,7% (1 błąd na 15 słów) i CER 14,9% we wszystkich czterech wariantach zdania próbnego o pasiece pochodzą z jednego miejsca: WhisperX zapisał
„dwudziestu lat” jako „20 lat”. Czytanie było poprawne. Miara `cyfry_w_transkrypcji` w `miary.tsv` wskazuje takie przypadki,
a kolumna `wzorzec` w `warianty.tsv` pozwala porównać wynik z zapisem, jaki daje transkrypcja. Wcześniejszy pomiar paczki
(cyfry w tekście: „1936”, „1034”, „1024” dla roku 2026): `text-preparation.md`.

## Pauzy i brzegi nagrania (wszystkie 8 plików)

| Miara | Zakres | Wniosek |
|---|---|---|
| cisza na początku | 0,00 s (7 plików), 0,48 s (tryb z transkrypcją) | model zaczyna mówić od razu |
| cisza na końcu | 0,08–0,18 s | krótka, bez urwania |
| najdłuższa pauza wewnątrz zdania (dwa przecinki w zdaniu próbnym o pasiece) | 0,02–0,18 s; 0,38 s w zdaniu z nazwami obcymi | przecinek to krótka przerwa, nie oddech |

Pauzy dłuższe niż 0,4 s planuj osobno: przerwa między zdaniami w `lektor_voxcpm.py` (`--pauza` 0,35 s, na końcu akapitu
2,5 razy dłuższa), nie interpunkcja.

## Głośność surowego wyniku

| Miara | Zakres w serii |
|---|---|
| LUFS | −19,4 do −25,5 (rozstęp 6 LU) |
| true peak | −4,0 do −10,1 dBTP |
| próbki obcięte | 0 |

Surowy wynik jest cichy i zmienny między ziarnami: normalizacja do celu (`dostawa_mowy.sh`) jest obowiązkowa, a przy
składaniu zdań z różnych ziaren `--wyrownaj` wyrównuje poziom mowy segmentów do mediany (najwyżej o 4 dB).

## Jakość mowy w skali Audiobox (do porównań w obrębie tego samego tekstu)

PQ 7,2–7,8, CE 5,5–6,2, CU 6,1–6,8, PC 1,6–1,9 dla wszystkich ośmiu plików. Dla porównania ten sam zestaw miar dla głosów Piper
(inne zdanie, więc tylko rząd wielkości): PQ 6,5–6,8, CE 4,8–5,3, CU 5,3–5,8. Wartości bezwzględne między tekstami i między
rodzajami materiału nie są porównywalne; porównuj warianty tego samego zdania.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-lektor-voxcpm` · danaco-id-0526 · plik `references/measurements.md`
