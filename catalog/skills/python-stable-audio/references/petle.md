---
skill: python-stable-audio
danaco-id: danaco-id-0528
program: python-stable-audio
plik: references/petle.md
temat: "Pętla bez szwu: zamawianie, długość w taktach, zszywanie, pomiar nieciągłości na styku koniec-początek"
---

# Pętla bez szwu

## Kiedy czytać ten plik

Czytaj, gdy dźwięk ma grać w pętli (ekran oczekiwania, menu, gra, tło strony) albo gdy zszywasz dwa kawałki w jeden.

Model nie gwarantuje pętli: wygenerowany plik ma początek (wejście) i koniec (wybrzmienie lub urwanie), więc zapętlony
„klika” albo „zaczyna od nowa” co kilka sekund. Słowa „seamless loop” w opisie nie zastępują zszycia i nie były
przesłanką w żadnym z pomiarów tej paczki. Pętlę robi się obróbką, a jakość mierzy liczbą.

## Zamówienie: długość w pełnych taktach

Długość pętli = liczba taktów × uderzeń w takcie × 60 / tempo. Przy 80 BPM i 4/4 jeden takt trwa 3 s, więc 4 takty to 12 s,
a 2 takty 6 s. Zamów **o 3 s więcej** niż pętla (zapas na szukanie punktu startu i na przenikanie), nie krótszy dźwięk.
Pętla krótsza niż 4 s męczy po kilku powtórzeniach, dłuższa niż 16 s zwykle ma w środku zmianę, której zapętlenie nie
przeniesie; typowo 2–4 takty przy tempach 80–100 BPM. Tempo wpisz w opisie i sprawdź miarą `tempo_bpm`: jeśli model dał 74
zamiast 80, licz długość pętli z zmierzonego tempa, nie z zamówionego.

Opis pod pętlę: stała gęstość, bez narastania i opadania, bez „intro”, „outro”, „build”, „fade”, „ending” (te słowa wprowadzają
formę, której pętla nie może mieć); tekstura, nie melodia-hasło.

## Zszycie: `scripts/petla.py`

```bash
python-dzwiek "$SKILL_DIR/scripts/petla.py" surowy.wav petla.wav --bpm 80 --takty 4
```

Skrypt szuka w nagraniu startu, od którego dźwięk jest najbardziej okresowy (różnica okna 80 ms przed końcem pętli i przed
startem jest najmniejsza), wycina dokładnie zadaną liczbę taktów i zastępuje początek przenikaniem równej mocy (domyślnie
0,25 s) z materiałem, który w nagraniu następuje po końcu pętli. Ostatnia próbka pętli przechodzi więc płynnie w pierwszą.
Wypisuje skok na szwie przed i po obróbce.

## Pomiar szwu

| Miara (`miary.py`) | Pętla dobra | Pętla do poprawy |
|---|---|---|
| `szew_skok` (skok próbki na styku podzielony przez medianę skoku sąsiednich próbek; 1 = niewidoczny) | ≤ 3 | > 8: słychać klik |
| `szew_poziom_db` (RMS 100 ms po początku wobec RMS 100 ms przed końcem) | w granicach ±2 dB | powyżej ±4 dB: słychać „oddech” na szwie |

Wzorzec z pomiaru 10.10.2026 na lo-fi: skok na styku surowego wycinka 0,061, po przeniesieniu końca na początek 0,012 przy
typowym skoku sąsiednich próbek 0,006 (czyli z ok. 10 do ok. 2 typowych skoków). Pomiar niżej w `references/pomiary.md`.
Sprawdź też **rytm** na styku: jeśli skok jest mały, ale ostatnie uderzenie perkusji wypada za wcześnie lub za późno względem
siatki taktów, pętla „potyka się”. Wtedy długość jest zły: licz z zmierzonego tempa i weź start z innego miejsca (`--dlugosc`
w sekundach zamiast `--bpm`, wartość = wielokrotność zmierzonego taktu).

## Zszywanie dwóch kawałków

Ten sam mechanizm przenikania stosuje się do łączenia dwóch nagrań (dłuższy podkład z dwóch wariantów). Dwa wątki z różnych
ziaren zszywa się tylko, gdy mają to samo tempo i tonację (mierz oba), a granica leży na początku taktu. W innym
przypadku zamiast zszywania użyj przedłużenia modelem (`references/przerobka-i-przedluzenie.md`): model dopasuje ciąg dalszy.

## Zapętlenie w gotowym produkcie

- Aplikacje mobilne i strony: WAV nie nadaje się do pętli bez szwu po kodowaniu stratnym (MP3 dodaje ciszę na początku
  i na końcu). Użyj formatu bez opóźnienia (FLAC, WAV) albo Ogg Vorbis, który ma dokładną długość.
- Wideo (`hyperframes`): pętlę kładzie się na ścieżce w całkowitej wielokrotności jej długości; koniec wycina fade-out `ffmpeg`.
- Gra: pętla z wejściem i pętla bez wejścia to dwa pliki.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-stable-audio` · danaco-id-0528 · plik `references/petle.md`
