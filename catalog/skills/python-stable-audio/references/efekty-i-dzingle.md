---
skill: python-stable-audio
danaco-id: danaco-id-0528
program: python-stable-audio
plik: references/efekty-i-dzingle.md
temat: "Efekty interfejsu i narracyjne oraz dżingiel: rodzina dźwięków, opis, długość, przycięcie, kontrola trzasków i zakończenia"
---

# Efekty interfejsu, efekty narracyjne i dżingiel

## Kiedy czytać ten plik

Czytaj, gdy zlecenie to krótki dźwięk: kliknięcie, potwierdzenie, błąd, powiadomienie, przejście (whoosh), krok, drzwi, sygnet
dźwiękowy marki lub dżingiel 2–6 s.

Krótki dźwięk słychać setki razy, więc wady, których w muzyce nikt nie zauważy (trzask, ogon, niewłaściwa wysokość), tu są
widoczne od pierwszego odsłuchu. Efekty generuje wyłącznie `small-sfx` (CLAP efektu 0,45 wobec 0,17 z `small-music`).
Dżingiel, który jest muzyką (motyw na instrumentach), generuje `small-music`.

## Efekt interfejsu: rodzina dźwięków

1. **Zasady rodziny przed pierwszym plikiem** (`assets/karta-brzmienia.yaml`): jedna barwa (szkło, drewno, miękki puls), kierunek
   wysokości (potwierdzenie w górę, błąd w dół, neutralne bez kierunku), długość 0,15–0,4 s, bez pogłosu.
2. **Opis**: źródło + czynność + cechy + „short, clean, dry”. „soft UI button click, short, clean, dry”;
   „notification chime, two ascending bell tones, clean, short”. Bez przestrzeni (hall, cathedral, reverb) i bez „loud”.
3. **Generuj 2 s, ucinaj do zdarzenia.** Model dopełnia plik do zadanej długości ciszą lub dodatkowymi zdarzeniami; zadanie
   0,3 s nie jest rozsądnym zamówieniem. `scripts/dostawa.sh … efekt-ui` przycina do zdarzenia (5 ms z przodu, 50 ms z tyłu),
   dodaje wejście 2 ms i wyjście 15 ms, usuwa składową stałą, ustawia szczyt −3 dBFS i sprawdza trzask na brzegach.
4. **Pomiar rodziny**: dla każdego efektu `miary.py` (`dlugosc_s`, `krawedz_hz`, `cisza_poczatku_s`), a wysokość dominującą
   sprawdzasz widmem (`sox efekt.wav -n spectrogram -o efekt.png` i oglądasz) lub `aubiopitch`. Rodzina jest spójna, gdy szczyty
   mają różnicę do 3 dB, a krawędzie widma mieszczą się w jednej oktawie.
5. **Liczba ziaren**: 4 na efekt (generowanie 2 s jest tanie), wybór CLAP i widmem; potwierdzenie o dźwięku „w górę” odrzuć, jeśli
   wysokość maleje (to znaczy błąd, nie potwierdzenie).

## Efekt narracyjny (whoosh, kroki, drzwi, otoczenie)

- Opis: źródło, czynność, przestrzeń: „creaking wooden door opening slowly”; „airy whoosh transition, fast sweep”.
- Jedno zdarzenie na plik; zdarzenia złożone (kroki po żwirze, potem drzwi) łączy się w montażu z osobnych plików.
- Przycięcie ciszy: `sox in.wav out.wav silence 1 0.01 -50d reverse silence 1 0.01 -50d reverse` albo `dostawa.sh … film`
  (bez przycinania; do filmu przytnij najpierw).
- Gdy zdarzenie ma być prawdziwe (konkretny dźwięk, nie „podobny”), użyj `freesound`: syntezowany krok na żwirze brzmi jak
  efekt, a nie jak żwir.

## Dżingiel i sygnet dźwiękowy

1. **Koncepcja**: barwa, której marka nie dzieli z nikim, ruch melodii (w górę: otwarcie, w dół: zamknięcie), ostatni dźwięk
   (`references/koncepcja-brzmienia.md`, sekcja o dżinglu).
2. **Opis**: gatunek i barwa, charakter, tonacja, jawne zakończenie: „short bright jingle, glockenspiel and pizzicato strings,
   major key, cheerful, ends on a final chord”. Fraza o zakończeniu jest część opisu, nie dodatek.
3. **Długość**: 4–6 s zamówienia na dżingiel 2–4 s po przycięciu; model rozkłada muzykę na całą zadaną długość, więc zamów
   tyle, ile dżingiel ma trwać (przedłużenie ciszą nie jest wadą, jest ją „przycinasz”).
4. **Kontrola**: `cisza_poczatku_s` ≤ 0,05 (po masteringu), `cisza_konca_s` ≤ 0,3, zakończenie słyszalnym akordem
   (RMS ostatnich 100 ms nie niższy niż 12 dB poniżej szczytu, inaczej jest to urwanie lub zanik), CLAP ≥ 0,3.
5. **Mastering**: `dostawa.sh … dzingiel` (−14 LUFS, −1 dBTP, wygaszenie końcówki 30 ms).
6. **Identyczność**: model daje wariacje. Wybrany dżingiel archiwizujesz jako plik; jeśli ma być odtwarzany identycznie na
   wielu nośnikach, użyj tego pliku, a nie ponownego generowania z ziarnem (inna wersja bibliotek da inny dźwięk).

## Test przed oddaniem

| Pytanie | Miara |
|---|---|
| nie ma trzasku na początku i końcu? | pierwsza i ostatnia próbka < 0,002 (kontrola w `dostawa.sh`) |
| nie ma ogona? | `cisza_konca_s` ≤ 0,3 dla dżingla, efekt kończy się w 15 ms wygaszenia |
| długość? | efekt interfejsu ≤ 1,0 s (twardy limit skryptu 2 s), dżingiel 2–6 s |
| spójność rodziny? | szczyty w granicach 3 dB, ta sama barwa w opisie |
| rozpoznawalność? | po jednym odsłuchu da się powtórzyć kształt melodii (test koncepcji) |
| zgodność z opisem? | CLAP ≥ 0,3 |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-stable-audio` · danaco-id-0528 · plik `references/efekty-i-dzingle.md`
