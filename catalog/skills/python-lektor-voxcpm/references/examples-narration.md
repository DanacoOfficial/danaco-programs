---
skill: python-lektor-voxcpm
danaco-id: danaco-id-0526
program: python-lektor-voxcpm
plik: references/examples-narration.md
temat: "Rozpracowane zlecenie: lektor 30-sekundowego filmu pasieki od karty głosu do dostawy (liczby z serii 11.10.2026)"
---

# Przykład: lektor filmu o pasiece

## Kiedy czytać ten plik

Czytaj jako wzór całej pętli. Liczby w krokach 3–5 pochodzą z prawdziwej serii (`measurements.md`); kroki 6–7 pokazują sposób
pracy na długim tekście bez dopisywania wyników, których nie zmierzono.

## Zlecenie

Film 30 s o rodzinnej pasiece pod Lublinem do sieci. Tekst: sześć zdań. Lektor mówi po polsku, bez próbki głosu.

## 1. Karta głosu (fragment)

- **Rdzeń:** sąsiad przy płocie pasieki opowiada przechodniowi, skąd się bierze miód; ma zwolnić widza i skłonić do spróbowania.
- **Złoża:** pasieka rodzinna (ciepło, lokalność), dwadzieścia lat tego samego rytmu (stałość, spokój), lato w słoiku
  (jasność, zapach), zimą ule odpoczywają (cisza, cierpliwość).
- **Trzy kierunki:** sąsiad przy płocie (męski, średni wiek, ciepły, niski, wolno, lekko rozbawiony); notatnik dziadka
  (starsza kobieta, miękko, wspominająco); poranek na pasiece (młoda kobieta, jasno, żywo).
- **Tempo celu:** 13 znaków na sekundę (spokojne); cel dostawy: sieć, −16 LUFS.

## 2. Tekst

`przygotuj_tekst.py` zamienia „od 20 lat” na „od dwudziestu lat”, `ul.` na „ulicy”, kwoty i daty na słowa;
„Danaco” i nazwisko z Zurychu zapisane fonetycznie. Zdania do 150 znaków. Przegląd listy zamian: odmiana „ulicy Lipowej”
poprawiona ręcznie.

## 3. Warianty

Z trzech kierunków do serii weszły dwa (opis męski i kobiecy), męski w trzech ziarnach, jedno zdanie próbne o pasiece („Miód z pasieki pod Lublinem
powstaje od dwudziestu lat, w tym samym rytmie, co lato.”). Cztery pliki w jednym procesie: 27 s wczytania modelu,
potem 16–25 s na zdanie 4–5 s mowy (pierwsze 53 s).

## 4. Miary i wybór

| Wariant | WER | znaki_na_s | LUFS | PQ | CE |
|---|---|---|---|---|---|
| męski, ziarno 7 | 6,7% (cyfra) | 13,3 | −22,8 | 7,66 | 6,20 |
| męski, ziarno 11 | 6,7% (cyfra) | 16,0 | −19,5 | 7,27 | 5,69 |
| męski, ziarno 23 | 6,7% (cyfra) | 12,6 | −25,5 | 7,24 | 5,59 |
| kobiecy, ziarno 7 | 6,7% (cyfra) | 12,5 | −22,4 | 7,76 | 6,05 |

Rozumowanie: WER identyczny, bo w każdym WhisperX zapisał „20 lat”; sprawdzam kolumnę `cyfry_w_transkrypcji` (1) i uznaję
odczyt za poprawny. Tempo celu 13 znaków na sekundę wyklucza ziarno 11 (16,0, ponad +15%). Męski ziarno 7 prowadzi
w CE (6,20 wobec 5,59 dla ziarna 23: różnica ponad próg remisu 0,3) i w PQ (7,66 wobec 7,24). Wybór: kierunek „sąsiad przy
płocie”, opis męski, ziarno 7. Powód w karcie: „CE 6,20 i PQ 7,66 najwyższe z trzech ziaren, tempo 13,3 znaku na sekundę
w celu, WER 0% po korekcie cyfr”. Odsłuch przez człowieka: barwa, rozbawienie, łączenia.

## 5. Klon wybranego głosu do następnych filmów serii

Wybrany plik ziarna 7 służy jako próbka własnego głosu: `--probka` z `--transkrypt` (tryb z transkrypcją dał 0,48 s ciszy
na początku, przycina ją `lektor_voxcpm.py`) albo samą próbkę (bez ciszy na początku). Różnicę barwy między trybami ocenia
człowiek; miara jakości jest wyższa dla trybu bez transkrypcji (CE 5,93 wobec 5,54).

## 6. Cały tekst

```bash
OMP_NUM_THREADS=8 nice -n 10 python-lektor-voxcpm "$SKILL_DIR/scripts/lektor_voxcpm.py" tekst-gotowy.txt lektor.wav \
  --opis "(Spokojny głos męski w średnim wieku, ciepły, niski, wolne tempo, jak w filmie dokumentalnym)" --seed 7 2> log.txt
```

Sześć zdań po ok. 5 s mowy to ok. 2–3 minuty generowania przy czasach z serii. Zadanie w tle; w tym czasie
przygotowanie karty i listy słów do odsłuchu.

## 7. Poprawka i dostawa

Transkrypcja segmentów wskazuje, że zdanie 4 ma słowo przekręcone; zmieniasz jego ziarno: `--napraw 4:11`. Segmenty 1–3
i 5–6 pochodzą z zapisu, więc głos pozostaje ten sam. Potem
`bash "$SKILL_DIR/scripts/dostawa_mowy.sh" lektor.wav siec lektor-film wav,mp3`: −16 LUFS, true peak ≤ −1,5 dBTP,
status ZGODNY. Wynik, karta i mapa segmentów trafiają do katalogu projektu.

## Co ten przykład uczy

- Cztery warianty dały tę samą liczbę WER, więc o wyborze rozstrzygnęły CE, PQ i tempo, nie WER.
- Liczba z transkrypcji jest hipotezą: źródło błędu (cyfra) sprawdzono, zanim uznano wariant za dobry.
- Koncepcja („sąsiad przy płocie”) zawęziła wybór do kierunku, zanim padło pierwsze ziarno.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-lektor-voxcpm` · danaco-id-0526 · plik `references/examples-narration.md`
