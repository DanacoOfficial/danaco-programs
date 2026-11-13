---
skill: acestep-ace-synth
danaco-id: danaco-id-0477
program: acestep-ace-synth
plik: references/quality-criteria.md
temat: "Progi liczbowe wyboru wariantu i dostawy muzyki oraz lista kontrolna przed oddaniem"
---

# Kryteria jakości: po czym poznać wariant dobry i słaby

## Kiedy czytać ten plik

Czytaj, gdy wybierasz wariant z tabeli miar albo sprawdzasz utwór przed oddaniem klientowi.

Progi powstały z pomiarów 10.10.2026 (`measurements.md`) i z reguł dostawy. Oceniasz **surowy wynik generatora** (przed masteringiem), bo
tylko wtedy warianty są porównywalne. Miary odsiewają wady; o idei, nastroju i zgodności z kartą brzmienia decydujesz Ty.

## Progi odsiewu wariantu (z `miary.tsv`)

| Miara | Wariant przechodzi | Wariant odpada lub wymaga poprawki | Skąd próg |
|---|---|---|---|
| `cisza_konca_s` | ≤ 0,5 s (utwór z formą kończy się wybrzmieniem, nie ciszą) | > 1 s: model skończył wcześniej niż `duration` | gitara 2,8 s, elektronika 1,55 s, orkiestra 1,9 s, piosenka 0,1 s |
| `PQ` (jakość produkcji) | ≥ 7,5 | < 7,5 | 4 warianty ACE: 7,62–8,13; Stable Audio 8,22–8,40 |
| `CE` (przyjemność) po obcięciu ciszy | ≥ 6,5 dla materiału z wokalem lub gęstego; ≥ 6,0 dla spokojnego | poniżej | wokal 7,4; elektronika 6,5; gitara i orkiestra 5,3–5,5 (słabe) |
| `CU` (użyteczność) | ≥ 7,0 | < 7,0 | wokal 7,85; gitara 6,1–6,8 |
| `obciete` (próbki ≥ 0,999) | dozwolone w surowym wyniku, usuwa je `dostawa.sh` | po masteringu musi być 0 | generator daje 9–14 próbek |
| `gory_proc` (>4 kHz) | ≥ 0,5 dla materiału z perkusją lub wokalem | 0,0 przy materiale, który powinien błyszczeć | wokal 1,0; instrumentalne 0,0 |
| `korelacja_lr` | 0,2–0,99 | < −0,1 (problem fazy) lub 1,00 przy deklarowanym stereo | wartości 0,20–0,99 |
| zgodność długości | plik ≥ 90% zadanej długości | krótszy: sprawdź, czy koniec nie urwany | 7,44–7,84 s przy 8 s |

Dwa warianty tego samego kierunku porównuj CE i PQ. Różnica poniżej 0,3 punktu to remis, rozstrzyga słuch przez opis (kierunek, struktura).
Między kierunkami nie porównujesz średnich: CE zależy od rodzaju muzyki.

## Dodatkowo dla wariantu z wokalem

- **Transkrypcja zgodna z tekstem** (`parakeet`): wszystkie słowa refrenu rozpoznane, najwyżej jedna literówka odmiany. W pomiarze
  „Złoty miód, letni dzień…” nie przeszedł (rozpoznano „S. Sun you push it.”). Wariant, który nie przechodzi, odpada bez względu na CE.
- Brak niemych luk w środku śpiewu (`cisza_konca_s` mierzy tylko koniec; środek sprawdź na wykresie energii lub fragmentami).
- Wokal i lektor nie grają naraz: pod lektorem zawsze `[Instrumental]`.

## Dostawa (po `dostawa.sh`)

| Miara | Cel |
|---|---|
| głośność | sieć −14 LUFS, film −23 LUFS, podkład pod lektorem −22 LUFS, zawsze ±1 LU |
| true peak | ≤ −1 dBTP (podkład pod lektorem ≤ −1,5) |
| próbki obcięte | 0 |
| LRA | spadek względem surowego o nie więcej niż 2–3 LU |
| PQ po masteringu | spadek o nie więcej niż 0,3 względem surowego (ocena `audiobox-aesthetics` przed i po) |
| format | WAV 48 kHz do dalszej obróbki; MP3 lub AAC tylko jako ostatni krok, sufit −2 dBTP przy niskiej przepływności |

## Lista kontrolna przed oddaniem

- [ ] Karta brzmienia wypełniona; wybrany kierunek ma uzasadnienie w jednym zdaniu z liczbami.
- [ ] Co najmniej trzy kierunki wygenerowane i zmierzone; `miary.tsv` zachowany.
- [ ] `use_cot_caption: false`, pola `bpm`, `keyscale`, oba ziarna zapisane w karcie (przepis na powtórkę).
- [ ] Koniec utworu to wybrzmienie, nie urwanie ani cisza (`cisza_konca_s`).
- [ ] Wokal: transkrypcja zgadza się z tekstem; wymowę odsłuchuje człowiek.
- [ ] `dostawa.sh` zwrócił ZGODNY dla celu przeznaczenia.
- [ ] Muzyka pasuje do struktury filmu (takty, wejście, zakończenie) i nie przykrywa lektora.
- [ ] W opisie nie ma nazwy utworu ani wykonawcy do naśladowania.
- [ ] Pliki robocze usunięte, wynik w katalogu projektu.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `acestep-ace-synth` · danaco-id-0477 · plik `references/quality-criteria.md`
