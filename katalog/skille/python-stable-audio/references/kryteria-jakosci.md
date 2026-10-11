---
skill: python-stable-audio
danaco-id: danaco-id-0528
program: python-stable-audio
plik: references/kryteria-jakosci.md
temat: "Progi liczbowe wyboru wariantu i dostawy muzyki oraz efektów, lista kontrolna przed oddaniem"
---

# Kryteria jakości: po czym poznać wariant dobry i słaby

## Kiedy czytać ten plik

Czytaj, gdy wybierasz wariant z `miary.tsv` albo sprawdzasz dźwięk przed oddaniem. Progi pochodzą z pomiarów tej paczki
(`references/pomiary.md`) i z reguł dostawy. Oceniasz **surowe wyniki generatora**, bo tylko wtedy warianty są porównywalne.
Miary odsiewają wady; o idei, nastroju i zgodności z kartą brzmienia decydujesz Ty.

## Progi odsiewu wariantu muzyki (z `miary.tsv`)

| Miara | Wariant przechodzi | Wariant odpada lub wymaga poprawki | Skąd próg |
|---|---|---|---|
| `PQ` (jakość produkcji) | ≥ 7,5 | < 7,5 | Stable Audio 8,22–8,40 na trzech rodzajach muzyki, ACE-Step 7,62–7,83 |
| `CE` (przyjemność) | ≥ 7,0 | < 6,5 | Stable Audio 7,73–7,86; poniżej 6,5 wariant zwykle ma wadę słyszalną |
| `CU` (użyteczność) | ≥ 7,5 | < 7,0 | Stable Audio 8,22–8,41 |
| `clap` (zgodność z opisem kierunku) | ≥ 0,3 | < 0,2 | opis po angielsku 0,32, po polsku 0,15; lo-fi 0,505–0,579 |
| `cisza_konca_s` | ≤ 0,5 (podkład, pętla), ≤ 0,3 (dżingiel) | > 1 | Stable Audio 0–0,25 s na trzech rodzajach |
| `cisza_poczatku_s` | ≤ 0,1 | > 0,3 | wejście bez zwłoki |
| `obciete` (próbki ≥ 0,999) | 0 po masteringu | > 0 po masteringu | usuwa je `dostawa.sh` |
| `tempo_bpm` (po korekcie oktawy) | w ±5% zamówionego | poza ±8% | pomiar tempa: `references/pomiary.md` |
| `mowa_proc` (250 Hz–4 kHz) dla podkładu pod lektora | ≤ 40% energii | > 55% | podkład zdominowany środkiem konkuruje z mową |
| `krawedz_hz` (95% energii) | > 400 | < 250 | modele dają ciemne widmo (393–791 Hz); poniżej 250 plik jest głuchy |
| `szew_skok` dla pętli (po `petla.py`) | ≤ 3 | > 8 | surowy wycinek lo-fi miał 18,9–50,3; po zszyciu 0,8–1,5 |
| `szew_poziom_db` dla pętli | ±2 | poza ±4 | oddech na styku |

Dwa warianty tego samego kierunku porównuj CE, PQ i CLAP. Różnica poniżej 0,3 punktu CE to remis, rozstrzyga zgodność z kartą.
Między muzyką a efektami nie porównujesz średnich: CE zależy od rodzaju dźwięku. Warianty z tego samego ziarna i opisu, ale
różnej długości, nie są porównywalne.

## Progi dla efektu i dżingla

| Miara | Wariant przechodzi | Odpada |
|---|---|---|
| `clap` efektu do opisu | ≥ 0,3 (drzwi 0,335, efekty ze `small-sfx` 0,45) | < 0,2 |
| długość po przycięciu | efekt interfejsu 0,1–1,0 s, narracyjny 1–5 s, dżingiel 2–6 s | efekt interfejsu > 2 s |
| brzeg pliku (pierwsza i ostatnia próbka) | < 0,002 | ≥ 0,002 (trzask) |
| składowa stała `dc` | |dc| < 0,002 | ≥ 0,002 |
| zakończenie dżingla | akord słyszalny do końca, `cisza_konca_s` ≤ 0,3 | urwany lub zanikający w ciszę |

## Dostawa (po `dostawa.sh`)

| Miara | Cel |
|---|---|
| głośność | sieć −14 LUFS, podkład −16 LUFS, film −23 LUFS, dżingiel −14 LUFS, zawsze ±1 LU |
| efekt interfejsu | szczyt −3 dBFS, true peak ≤ −1 dBTP |
| true peak | ≤ −1 dBTP |
| próbki obcięte | 0 |
| PQ po masteringu | spadek o nie więcej niż 0,3 względem surowego (Audiobox przed i po) |
| miks z lektorem | odstęp mowa–podkład ≥ 12 dB (cel 14–18), miks −16 LUFS ±1, true peak ≤ −1 dBTP |
| format | WAV 24-bit do dalszej obróbki; kodowanie stratne jako ostatni krok, sufit −2 dBTP po kodowaniu |

## Lista kontrolna przed oddaniem

- [ ] Karta brzmienia wypełniona; wybrany kierunek ma uzasadnienie w jednym zdaniu z liczbami (CE, PQ, CLAP).
- [ ] Co najmniej trzy kierunki wygenerowane i zmierzone; `miary.tsv` zachowany.
- [ ] Opis po angielsku, bez wokalu i bez nazw utworów; ziarno, model, długość zapisane w karcie.
- [ ] Tempo zmierzone (`tempo_bpm`) i zgodne z kartą; długość pętli policzona ze zmierzonego tempa.
- [ ] Pętla: `szew_skok` ≤ 3 i `szew_poziom_db` w ±2 po `petla.py`.
- [ ] Koniec dżingla lub podkładu to wybrzmienie, nie urwanie ani cisza (`cisza_konca_s`).
- [ ] Efekt interfejsu bez trzasku, bez ogona, w rodzinie z pozostałymi (ta sama barwa i szczyt).
- [ ] Podkład pod lektora: `podklad-pod-mowe.py` zwrócił ZGODNY.
- [ ] `dostawa.sh` zwrócił ZGODNY dla celu przeznaczenia.
- [ ] Plik końcowy odsłuchany przez człowieka tam, gdzie miary nie widzą: wrażenie, nastrój, zgodność z marką.
- [ ] Pliki robocze usunięte, wynik w katalogu projektu.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-stable-audio` · danaco-id-0528 · plik `references/kryteria-jakosci.md`
