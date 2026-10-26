---
skill: scsynth
danaco-id: danaco-id-0531
program: scsynth
plik: references/koncepcja-i-ocena-dzwieku.md
temat: "Projektowanie dźwięku z kodu: funkcja dźwięku, kierunki różniące się ideą, miary i spektrogram jako ocena wyniku"
---

# Koncepcja i ocena dźwięku z kodu

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy dźwięk ma coś znaczyć (potwierdzenie, błąd, przejście, tło gry, sonifikacja) i zanim zaczniesz
dobierać generatory: tu jest etap idei i sposób oceny wyniku bez odsłuchu, miarami i obrazem widma.

## Koncepcja przed syntezą

1. **Funkcja.** Co słuchacz ma zrozumieć w pół sekundy: sukces, ostrzeżenie, zmianę ekranu, upływ czasu?
2. **Zachowanie dźwięku w czasie.** Kształt obwiedni niesie sens: szybki atak i krótkie wybrzmienie to kliknięcie
   i potwierdzenie, powolne narastanie to przejście, opadająca wysokość to porażka, rosnąca to sukces.
3. **Trzy kierunki różniące się ideą**, nie warianty jednego: (a) wysokość i interwał (dwa tony w górę), (b) tekstura
   (szum filtrowany, przemiatanie), (c) rytm i cisza (dwa krótkie uderzenia). Każdy kierunek zrób jako osobną definicję
   i zmierz.
4. **Test idei na najmniejszym wejściu**: jedna nuta lub jedno przejście, ocena, dopiero potem zestaw.

Banały do ominięcia: czysty sinus bez obwiedni (klik na początku i końcu), każdy dźwięk interfejsu o tej samej wysokości
i długości, pogłos „na wszystko”, szczyt blisko 0 dBFS.

## Czasy i poziomy dźwięków interfejsu

| Rodzaj | Czas | Uwagi |
|---|---|---|
| kliknięcie, tik | 20–80 ms | brak ciszy na początku, szybki atak |
| potwierdzenie, powiadomienie | 150–400 ms | dwa tony, drugi wyżej o kwartę lub kwintę |
| błąd, odmowa | 200–500 ms | tony opadające albo dysonans |
| przejście ekranu | 400–1000 ms | szum filtrowany z przemiataniem i panoramą |
| tło, pętla | powyżej 10 s | pętla bez trzasku na styku, cichy poziom |

## Ocena wyniku

`bash $SKILL_DIR/scripts/ocena-dzwieku.sh wynik.wav efekt` podaje długość, szczyt, RMS, czynnik płaski (przesterowanie),
przesunięcie DC oraz ciszę na początku i końcu, z uwagami. Zmierzone w tej paczce:

| Dźwięk | Wynik |
|---|---|
| przejście „swish” (`przyklady.py swish`), 1,0 s | szczyt −5,6 dBFS, RMS −21,4 dBFS; cisza na początku 0,10 s wynika z narastania obwiedni i jest zamierzona |
| akord arpeggio z biblioteki, 2,5 s | szczyt −17,3 dBFS, RMS −34,7 dBFS: uwaga „zbyt cichy”, dźwięk wymaga podniesienia poziomu (parametr `amp`) |

Widmo pokazuje to, czego liczby nie pokazują: `sox wynik.wav -n spectrogram -x 500 -y 200 -o widmo.png` i obejrzyj obraz.
Dla „swish” obraz potwierdza zamiar: energia rośnie od około 300 Hz do 6 kHz w czasie 0,05–0,85 s, bez energii przed
startem i po końcu; płaska pozioma kreska zamiast skosu oznaczałaby, że filtr się nie przemiata.

## Poprawki po ocenie

| Uwaga skryptu | Poprawka |
|---|---|
| szczyt powyżej −1 dBFS | zmniejsz `amp` w nutach albo `sox in out gain -n -3` |
| czynnik płaski powyżej 0 | zmniejsz poziom przed pogłosem i sumą, nie po |
| RMS poniżej progu | zwiększ `amp` albo dodaj kompresję (`sox ... compand`) |
| cisza na początku powyżej 30 ms (dźwięk interfejsu) | przesuń nutę na t = 0, skróć atak |
| przesunięcie DC | filtr górnoprzepustowy 20 Hz (`HPF` w definicji) |
| klik na końcu | obwiednia z opadaniem do zera (`perc`, `asr` z `release_node`) |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `scsynth` · danaco-id-0531 · plik `references/koncepcja-i-ocena-dzwieku.md`
