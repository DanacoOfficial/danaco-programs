---
skill: python-stable-audio
danaco-id: danaco-id-0528
program: python-stable-audio
plik: references/mastering-i-eksport.md
temat: "Mastering do celu głośności (podkład pod mowę, sieć, film, dżingiel, efekt interfejsu), miejsce na głos i eksport do formatów"
---

# Mastering i eksport

## Kiedy czytać ten plik

Czytaj po wyborze wariantu, przed oddaniem pliku, oraz gdy dźwięk ma grać razem z lektorem.

Surowy wynik modelu to WAV 32-bit float 44,1 kHz bez kontroli szczytu: głośność waha się między wariantami o kilka LU
(pomiar: −11,1 do −13,5 LUFS dla trzech rodzajów muzyki), szczyty bywają blisko 0 dBFS, a efekty mają ciszę na brzegach.
Mastering do celu robi `scripts/dostawa.sh`; wybór wariantu robisz przed nim, na surowych plikach.

## Cele dostawy

| Cel | Głośność | Sufit true peak | Co jeszcze robi skrypt | Zastosowanie |
|---|---|---|---|---|
| `siec` | −14 LUFS | −1 dBTP | filtr 30 Hz, limiter | muzyka w aplikacji, serwisie, pętla po zszyciu |
| `podklad` | −16 LUFS | −1 dBTP | filtr 60 Hz, wycięcie pasma głosu −3 dB przy 1,8 kHz, limiter | podkład pod lektora, gdy plik idzie dalej do miksu |
| `film` | −23 LUFS | −1 dBTP | filtr 30 Hz, limiter | muzyka do filmu z własnym miksem |
| `dzingiel` | −14 LUFS | −1 dBTP | cisza na początku do 20 ms, koniec do 50 ms ciszy i wygaszenie 30 ms | sygnet dźwiękowy |
| `efekt-ui` | szczyt −3 dBFS | −1 dBTP | usunięcie składowej stałej, cisza do 5 ms z przodu i 50 ms z tyłu, wejście 2 ms, wyjście 15 ms | kliknięcie, potwierdzenie, błąd |
| `LUFS,SUFIT` | własne, np. `-16,-1` | własny | filtr 30 Hz, limiter | cel spoza listy |

```bash
bash "$SKILL_DIR/scripts/dostawa.sh" podklad.wav podklad podklad-master.wav wav,mp3
```

Wynik: zapis 24-bit obok pliku, wiersz z głośnością przed i po, szczytem, true peak i długością, potem ZGODNY albo NIEZGODNY
z powodami i kod 1. `--sr 48000` w wywołaniu `dostawa.py` zmienia częstotliwość do wideo (`python-dzwiek dostawa.py … --sr 48000`).

## Podkład pod mowę: miejsce na głos

Lektor w sieci ma zwykle −16 LUFS i zajmuje pasmo 250 Hz–4 kHz. Podkład też zmasterowany do −16 LUFS przykryłby go, więc
„−16 LUFS” dla podkładu jest celem **pliku podkładu**, a miejsce na głos powstaje w miksie:

1. Podkład z cechą „sparse, quiet, soft felt piano, airy pad” (`references/opis-modelu.md`), bez melodii w paśmie mowy.
2. Wycięcie pasma głosu i filtr dolny (robi je `dostawa.sh … podklad` oraz `podklad-pod-mowe.py`).
3. Miks `podklad-pod-mowe.py`: poziom podkładu ustawiany tak, by w oknach z mową jego energia w paśmie 250 Hz–4 kHz leżała
   16 dB poniżej mowy; w pauzach podkład wraca o 6 dB; po mowie wybrzmiewa 2 s; cały miks −16 LUFS, sufit −1 dBTP.
4. Kontrola: odstęp mowa–podkład ≥ 12 dB (cel 14–18 dB), głośność w ±1 LU, true peak do −1 dBTP.

```bash
python-dzwiek "$SKILL_DIR/scripts/podklad-pod-mowe.py" podklad.wav lektor.wav miks.wav --odstep 16
```

Odstęp poniżej 12 dB: słowa lektora giną w tle; powyżej 22 dB: podkład przestaje być słyszalny jako muzyka. Lektor mówi
szybciej niż 160 słów na minutę albo ma cichą końcówkę zdań: zwiększ `--odstep` o 2–3 dB. Tło ma wejść 1–2 s przed lektorem
i wybrzmieć 2 s po nim; podkład krótszy niż lektor plus 2 s zapętl (`references/petle.md`) albo przedłuż
(`references/przerobka-i-przedluzenie.md`).

## Dżingiel

Dżingiel kończy się akordem, nie ciszą. `dostawa.sh … dzingiel` przycina ciszę z przodu do 20 ms, zostawia najwyżej 50 ms
ciszy z tyłu i wygasza ostatnie 30 ms. Sprawdź w `miary.tsv`: `cisza_poczatku_s` ≤ 0,05, `cisza_konca_s` ≤ 0,3. Dżingiel
zamów z frazą „ends on a final chord” i zmierz koniec: dżingiel generowany od zera nie był w tej paczce mierzony
(`references/pomiary.md`, część „Czego nie zmierzono”), a surowe pliki mają ciszę końcową 0–1,2 s.

## Efekt interfejsu

Trzask na początku lub końcu to skok próbki od zera: usuwa go krótkie wejście 2 ms i wyjście 15 ms oraz usunięcie składowej
stałej. Skrypt sprawdza, że pierwsza i ostatnia próbka ma amplitudę poniżej 0,002 i długość nie przekracza 2 s. Głośność
efektu ustalasz szczytem (−3 dBFS), nie LUFS: integrowana głośność krótkiego dźwięku nie jest miarą odbioru, a miernik
potrzebuje co najmniej 0,4 s. Dźwięki rodziny interfejsu masteruj tym samym celem, żeby miały podobny szczyt.

## Eksport

| Format | Zastosowanie | Polecenie (robi je `dostawa.sh` przez ostatni argument) |
|---|---|---|
| WAV 24-bit | dalsza obróbka, montaż, wideo | zapis domyślny |
| FLAC | archiwum, pętla bez opóźnienia kodeka | `flac` |
| MP3 (VBR 0) | strony i aplikacje z ograniczeniem rozmiaru | `mp3`: poziom −1 dB, bo kodek podnosi szczyt |
| Ogg Vorbis (q8) | pętle w aplikacjach i grach | `ogg`: poziom −1 dB |
| AAC 256 kb/s | iOS, wideo MP4 | `m4a`: poziom −1 dB |

Do wideo 48 kHz (`--sr 48000`). Kodowanie stratne jest **ostatnim** krokiem: mastering robisz na WAV, a kontrolę
true peak po kodowaniu wykonujesz ponownie (`miary.py` na pliku wynikowym), bo kodek zwiększa szczyt o 0,5–1 dB.

## Kontrola wyniku

`dostawa.sh` zwraca kod 0 przy ZGODNY. Dodatkowo oceń `audiobox-aesthetics` przed i po masteringu: PQ nie powinien spaść o więcej
niż 0,3 (większy spadek oznacza zbyt mocne limitowanie surowego pliku — obniż cel albo wybierz wariant o mniejszej dynamice).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-stable-audio` · danaco-id-0528 · plik `references/mastering-i-eksport.md`
