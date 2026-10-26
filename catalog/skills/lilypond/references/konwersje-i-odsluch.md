---
skill: lilypond
danaco-id: danaco-id-0507
program: lilypond
plik: references/konwersje-i-odsluch.md
temat: "Konwersje do .ly (convert-ly, musicxml2ly, midi2ly, abc2ly), nuty w HTML i LaTeX (lilypond-book), odsłuch MIDI, praca wsadowa i integracje"
---

# Konwersje, odsłuch i integracje

## Kiedy czytać ten plik

Czytaj go, gdy nuty trzeba wziąć z innego formatu (MusicXML z MuseScore lub music21, MIDI, ABC, stary plik `.ly`),
wstawić do dokumentu HTML lub LaTeX, odsłuchać jako dźwięk albo złożyć wiele partytur skryptem. Opisuje, czego każda
konwersja dotrzymuje, a czego nie. Wyniki sprawdzono 29 września 2026.

## Spis treści

1. Aktualizacja składni: convert-ly
2. MusicXML do .ly
3. MIDI do .ly
4. ABC do .ly
5. Nuty w dokumentach: lilypond-book
6. Odsłuch MIDI
7. Praca wsadowa
8. Integracje z innymi programami

## 1. Aktualizacja składni: convert-ly

```bash
convert-ly stary.ly                 # wynik na standardowym wyjściu
convert-ly -e stary.ly              # zmiana w miejscu, kopia stary.ly~
```

Plik z `\version "2.18.2"` i `\override Stem #'thickness = #2` przeszedł konwersje od 2.19.2 do 2.24.0. Wynik to
`\override Stem.thickness = #2` i `\version "2.24.0"`. Wykonaj to przed składem cudzych i archiwalnych plików. Kopię `~` usuń po
sprawdzeniu różnic, a do `.gitignore` dopisz `*.ly~`.

## 2. MusicXML do .ly

```bash
musicxml2ly -o gama.ly gama.musicxml && lilypond -s -o gama gama.ly
```

Konwersja ręcznie napisanego MusicXML 4.0 (gama, dwa takty) trwała 0,08 s. Wynik zawiera `\pointAndClickOff`, tytuł z elementu
`work-title`, `instrumentName` z `part-name` i zakomentowany blok `\midi`: MIDI powstanie dopiero po odkomentowaniu. Wzór
pliku wejściowego: `assets/gama.musicxml`.

Ta sama droga działa z Pythona. Biblioteka `music21` ze środowiska `python-dzwiek` zapisała strumień nut przez
`s.write('musicxml', fp=…)`, a `musicxml2ly` i `lilypond` przetworzyły plik bez błędów. Edytor `musescore` eksportuje MusicXML w
ten sam sposób.

## 3. MIDI do .ly

```bash
midi2ly -o z-midi.ly kotek.midi && lilypond -s -o z-midi z-midi.ly
```

Wynik zaczyna się od `\version "2.14.0"` i własnego `\layout` z `Completion_heads_engraver`, a mimo to skład przeszedł bez
błędów (kod 0). `midi2ly` kwantyzuje rytm, więc nagrania grane na żywo dają nieczytelne nuty. Narzędzie nadaje się do plików MIDI z
sekwencera. Przed dalszą edycją przepuść wynik przez `convert-ly -e`.

## 4. ABC do .ly

```bash
abc2ly -o z-abc.ly melodia.abc && lilypond -s -o z-abc z-abc.ly
```

Przykładowy plik ABC (`X:1`, `T:Test ABC`, `M:3/4`, `L:1/4`, `K:C`) dał `title = "Test ABC"` w nagłówku i skład z kodem 0.
To wygodne dla melodii ludowych, bo w notacji ABC jest ich dużo.

## 5. Nuty w dokumentach: lilypond-book

```bash
lilypond-book --format=html --output=wynik lekcja.html
```

W pliku HTML fragment nut ma postać `<lilypond fragment relative=1>c4 d e f g a b c</lilypond>`. Wynik: plik `wynik/lekcja.html` z
odnośnikiem do źródła `.ly` i obrazkiem PNG (251x53 px dla jednej gamy), a także pliki `.eps` i `-systems.*`. Całość zajęła
0,89 s. Tak samo działa `--format=latex` dla dokumentów LaTeX. Katalog z `--output` powstaje sam.

## 6. Odsłuch MIDI

```bash
fluidsynth -qni /usr/share/sounds/sf2/FluidR3_GM.sf2 kotek.midi -F kotek.wav -r 44100
```

Render melodii trwał 0,15 s i dał stereo 44,1 kHz o długości 13,59 s. Muzyka to 18 ćwierćnut przy 100 BPM, czyli 10,8 s, a resztę stanowi
wybrzmienie. Bank brzmień leży w `/usr/share/sounds/sf2/` (`FluidR3_GM.sf2`, `FluidR3_GS.sf2`). Komunikaty PipeWire i GLib przy
starcie `fluidsynth` nie przeszkadzają. Z pliku WAV `ffmpeg` zrobi MP3: `ffmpeg -i kotek.wav -c:a libmp3lame -q:a 4 kotek.mp3`.

Instrument i tempo w MIDI ustawia się w nutach: `\set Staff.midiInstrument = "flute"` i `\tempo 4 = 90`.

## 7. Praca wsadowa

| Sposób (8 plików) | Czas |
|---|---|
| pętla `for f in utwor*.ly; do lilypond …; done` | 7,21 s |
| jedno wywołanie `lilypond -s -o pdf utwor*.ly` | 2,35 s |
| `lilypond -s -djob-count=8 -o pdf utwor*.ly` | 1,08 s |

Katalog `pdf` musi istnieć. Gotowy skrypt ze sprawdzeniem liczby wyników i ostrzeżeń: `scripts/sklad-katalog.sh`. Przy
jednym pliku zamiast katalogu w `-o` wszystkie wejścia nadpisują ten sam wynik.

## 8. Integracje z innymi programami

- `fluidsynth` i `ffmpeg`: odsłuch i konwersja do MP3.
- `musescore`: edycja nut i eksport MusicXML, potem `musicxml2ly`. `music21` w `python-dzwiek` generuje nuty z danych.
- `pdfinfo`, `pdftotext`, `pdffonts`, `pdfdetach`: kontrola PDF (`scripts/kontrola-pdf.sh`). `qpdf` łączy partie w jeden plik:
  `qpdf --empty --pages a.pdf b.pdf -- razem.pdf`.
- `magick`: podgląd i miniatury z PNG. `inkscape`: poprawki w SVG.
- `watchexec`: ponowny skład po każdej zmianie, na przykład `watchexec -e ly -- lilypond -s -o pdf nuty.ly`. `make`: reguła
  `%.pdf: %.ly` dla katalogu partytur.
- `git`: źródła `.ly` w repozytorium; do `.gitignore` dopisz `*.pdf`, `*.midi` i `*.ly~`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `lilypond` · danaco-id-0507 · plik `references/konwersje-i-odsluch.md`
