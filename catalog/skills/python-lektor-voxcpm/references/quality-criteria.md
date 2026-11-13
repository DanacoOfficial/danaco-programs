---
skill: python-lektor-voxcpm
danaco-id: danaco-id-0526
program: python-lektor-voxcpm
plik: references/quality-criteria.md
temat: "Progi liczbowe wyboru wariantu lektora i dostawy oraz lista kontrolna przed oddaniem"
---

# Kryteria jakości: po czym poznać wariant dobry i słaby

## Kiedy czytać ten plik

Czytaj, gdy wybierasz wariant z `miary.tsv` albo sprawdzasz lektora przed oddaniem. Progi powstały z pomiarów z 11.10.2026
(`measurements.md`) i z progów paczek `whisperx`, `audiobox-aesthetics` i `python-dzwiek`. Oceniasz **surowy wynik generatora**
(przed masteringiem), bo tylko wtedy warianty są porównywalne. Miary odsiewają wady; o idei, barwie i naturalności
decydujesz Ty i człowiek, który odsłucha.

## Progi odsiewu wariantu (z `miary.tsv`)

| Miara | Wariant przechodzi | Wariant odpada lub wymaga poprawki | Skąd próg |
|---|---|---|---|
| `WER` (po korekcie cyfr) | ≤ 5% | 5–15%: korekta tekstu lub ziarna; > 15%: odpada | skala `whisperx`; w serii wszystkie czyste odczyty miały 0% |
| `CER` (po korekcie cyfr) | ≤ 3% | wyżej: słowo zniekształcone mimo poprawnego WER | w serii 0,0% |
| `cyfry_w_transkrypcji` | 0 | > 0: WER i CER zawyżone o liczby zapisane cyframi, użyj kolumny `wzorzec` | „dwudziestu lat” → „20 lat” dało 6,7% WER |
| `znaki_pl` | 100% przy co najmniej trzech słowach z „ą ę ó ł ś ć ź ż ń”; ≥ 90% przy mniejszej liczbie | lista `znaki_pl_bledy` pokazuje słowa: zmień ziarno lub skróć zdanie | w serii 100% |
| `znaki_na_s` | w granicach ±15% celu z karty głosu | poza: inne ziarno (tempo zmienia się o ok. 27% między ziarnami) | 12,5–16,0 w serii |
| `pauza_max_s` | ≤ 0,5 s wewnątrz zdania | dłuższa: urwana lub rozciągnięta fraza, odsłuch | 0,02–0,38 s |
| `cisza_poczatek_s` | ≤ 0,1 s (dłuższą usuwa przycinanie w `lektor_voxcpm.py`) | tryb klonu z transkrypcją dał 0,48 s | 0,00 s w 7 z 8 |
| `cisza_koniec_s` | ≤ 0,3 s | dłuższa: koniec zdania mógł zostać urwany lub rozciągnięty | 0,08–0,18 s |
| `PQ` | ≥ 7,0 | niżej: artefakty, szum, zniekształcenia | 7,24–7,76 |
| `CE` | ≥ 5,5 | niżej: nienaturalne, niezachęcające | 5,54–6,20 |
| `CU` | ≥ 6,0 | niżej: słabo użyteczne jako materiał | 6,13–6,71 |
| `lufs` surowy | od −18 do −27 | poza: sprawdź, czy plik nie jest pusty lub przesterowany | −19,4…−25,5 |
| `obciete` | 0 | > 0: usuń przy dostawie, sprawdź źródło | 0 |

Dwa warianty tego samego kierunku porównuj przez CE i PQ. Różnica poniżej 0,3 punktu to remis: rozstrzyga zgodność z kartą
głosu (tempo, barwa) i odsłuch. W serii różnice między ziarnami wynosiły 0,6 (CE) i 0,4 (PQ), więc seria trzech ziaren
na kierunek zwykle ma zwycięzcę. Między kierunkami (męski, kobiecy) nie porównujesz średnich: o wyborze decyduje idea.

## Czego miary nie wykrywają

- **Wymowy nazw własnych i obcych.** Model rozpoznawania poprawia je z kontekstu: w serii zapis oryginalny i fonetyczny
  dały to samo rozpoznanie i WER 0%. Nazwę marki odsłuchuje człowiek.
- **Podobieństwa klonu do próbki.** Brak miary w tej paczce.
- **Złej intonacji, emfazy i „aktorstwa”.** CE i PQ nie mierzą dopasowania do tekstu.
- **Płci i wieku głosu.** Mediana f0 z pyin jest przybliżona (ziarno 23 dało 164 Hz przy opisie męskim, kobiecy 141 Hz).

Do tych punktów prowadzi odsłuch: początek, łączenia segmentów, nazwy z karty „polskie_znaki_krytyczne”, zakończenie.

## Dostawa (po `dostawa_mowy.sh`)

| Miara | Cel |
|---|---|
| głośność | sieć −16 LUFS, nadawanie −23 LUFS, zawsze ±1 LU |
| true peak | ≤ −1,5 dBTP (sieć), ≤ −1 dBTP (nadawanie); dla MP3 i Opus tolerancja 0,5 dB |
| próbki obcięte | 0 |
| PQ po masteringu | spadek nie większy niż 0,3 względem surowego (`audiobox-aesthetics` przed i po) |
| format | WAV 48 kHz 24 bit do dalszej obróbki; MP3 128 kb/s lub Opus 64 kb/s jako ostatni krok |

## Lista kontrolna przed oddaniem

- [ ] Karta głosu wypełniona; wybrany wariant uzasadniony jednym zdaniem z liczbami z `miary.tsv`.
- [ ] Co najmniej trzy kierunki i po trzy ziarna zmierzone; `miary.tsv` zachowany.
- [ ] Tekst bez cyfr i symboli; lista zamian `przygotuj_tekst.py` przejrzana.
- [ ] Opis głosu, ziarno i `--seed` zapisane w karcie (przepis na powtórkę i poprawki).
- [ ] WER, CER, znaki_pl w progach dla całego tekstu (transkrypcja segmentów albo całości).
- [ ] Ostrzeżeń o poziomie segmentów (±3 dB od mediany) brak albo wyrównane.
- [ ] Odsłuch człowieka lub zgoda zlecającego: początek, łączenia, nazwy marki, zakończenie.
- [ ] `dostawa_mowy.sh` zwrócił ZGODNY dla celu przeznaczenia.
- [ ] Mapa `.segmenty.tsv` i katalog `.segmenty/` zachowane do poprawek; pliki robocze usunięte.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-lektor-voxcpm` · danaco-id-0526 · plik `references/quality-criteria.md`
