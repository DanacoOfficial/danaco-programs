---
skill: lilypond
danaco-id: danaco-id-0507
program: lilypond
plik: references/skladnia-i-partytury.md
temat: "Składnia plików .ly, polskie nazwy dźwięków, tekst pod nutami, akordy, tabulatura, transpozycja, formaty wyjścia i PDF dla klienta"
---

# Składnia .ly i przygotowanie partytury

## Kiedy czytać ten plik

Czytaj go, gdy piszesz lub poprawiasz plik `.ly`: nuty, rytm, tekst pod nutami, akordy, tabulatura, transpozycja, format
strony, albo gdy z PDF ma powstać materiał dla klienta (bez ścieżek serwera i stopki programu). Zawiera też porównanie formatów
wyjścia z pomiarów 29 września 2026.

## Spis treści

1. Składnia w pigułce
2. Wysokości, długości i konteksty
3. Polskie nazwy dźwięków
4. Tekst pod nutami, akordy, tabulatura
5. Transpozycja
6. Strona i nagłówek
7. Formaty wyjścia
8. PDF dla klienta

## 1. Składnia w pigułce

Przykłady leżą w `assets/gama.ly` (jedna pięciolinia, metrum 4/4, tempo, MIDI) i `assets/spiewnik.ly` (melodia, akordy, tekst,
tabulatura, format A5). Szkielet pliku:

```lilypond
\version "2.24.4"                       % zawsze pierwsza linia
\header { title = "Tytuł" tagline = ##f }
melodia = \relative c'' {               % oktawy względne: kolejna nuta najbliżej poprzedniej
  \key g \major \time 3/4 \tempo 4 = 100
  g4 a8( h) c4 | d2. ~ | d4 r d-> \f | g,2. \bar "|."
}
\score {
  \new Staff \melodia
  \layout { }                            % jest \layout, więc powstaje PDF
  \midi { }                              % jest \midi, więc powstaje MIDI
}
```

Cyfra po nucie to wartość rytmiczna: `4` ćwierćnuta, `8` ósemka, `2` półnuta, kropka wydłuża, `~` łączy nuty łukiem,
`( )` oznacza legato, `r` pauzę. MIDI powstaje tylko z blokiem `\midi { }` w `\score`; sam `\layout` daje wyłącznie PDF.

## 2. Wysokości, długości i konteksty

- Wysokości w nazwach holenderskich (domyślnych): `c d e f g a b`, krzyżyk `cis`, bemol `es`, `as`, `bes`.
- Oktawę w górę dopisuje `'`, w dół `,`.
- Równoczesność zapisuje się `<< … >>`, akord jako `<c e g>4`.
- Konteksty: `Staff`, `Voice`, `Lyrics`, `ChordNames` (`\chordmode { c1 a:m g:7 }`), `TabStaff`, `PianoStaff`, `StaffGroup`,
  `DrumStaff`.
- `\relative c'` przy zapisie w tej samej oktawie, `\relative c''` w oktawie wyżej.

## 3. Polskie nazwy dźwięków

Domyślna konwencja holenderska oznacza `b` jako H, a `bes` jako B. Dla polskich nazw dodaj `\language "deutsch"`: wtedy `h` to
H, a `b` to B. Sprawdzone: `\language "deutsch"` z `h4 b a as | g1` dało kolejno H, B, A, As i G. Dźwięk `h` bez
`\language "deutsch"` kończy się błędem `not a note name`.

## 4. Tekst pod nutami, akordy, tabulatura

- Tekst: `\lyricmode { Sło -- wa pio -- sen -- ki }`, `--` dzieli sylaby. Do melodii przypina go
  `\new Lyrics \lyricsto "melodia" \tekst`, gdzie `"melodia"` to nazwa głosu: `\new Voice = "melodia"`.
- Akordy: `\new ChordNames \akordy`, gdzie `akordy = \chordmode { c1 g a:m f }`.
- Tabulatura gitarowa: `\new TabStaff \melodia`.
- Instrument MIDI: `\set Staff.midiInstrument = "flute"`; tempo MIDI ustawia `\tempo` w nutach albo w bloku `\midi`.

## 5. Transpozycja

`\transpose c d` przenosi muzykę z C do D. **Transpozycję trzeba dać każdemu kontekstowi**, także `ChordNames` i `TabStaff`.
W pierwszej wersji śpiewnika transpozycję dostała tylko melodia, więc nuty były w D-dur, a akordy dalej C, G, Am, F. Po
poprawce akordy zaczynają się od D. Plik `assets/spiewnik.ly` ma to ustawione poprawnie.

## 6. Strona i nagłówek

- `\paper { #(set-paper-size "a5") indent = 0 }` ustawia format i wcięcie pierwszego systemu.
- `#(set-global-staff-size 18)` zmniejsza pięciolinię (domyślnie 20).
- `\header { title = … subtitle = … composer = … arranger = … tagline = ##f }`; `tagline = ##f` usuwa stopkę
  „Music engraving by LilyPond” z ostatniej strony.
- Format można też zmienić z wiersza poleceń: `-dpaper-size=\"a5\"`.

## 7. Formaty wyjścia

Pomiary na jednostronicowej partyturze `proba.ly` (melodia z tekstem, 18 ćwierćnut w metrum 3/4), 29 września 2026.

| Polecenie | Czas | Wynik |
|---|---|---|
| `lilypond -s -o b proba.ly` | 1,13 s | PDF 58 223 B (PostScript i Ghostscript) |
| `lilypond -s -dbackend=cairo -o b proba.ly` | 1,02 s | PDF 38 921 B bez Ghostscriptu |
| `lilypond -s --svg -o b proba.ly` | 1,35 s | SVG 20 580 B |
| `lilypond -s --png -o b proba.ly` | 1,14 s | PNG 835x1181 (101 dpi, cała strona A4) |
| `lilypond -s --png -dresolution=300 -o b proba.ly` | 1,05 s | PNG 2480x3508 |
| `lilypond -s -dcrop --png -o b proba.ly` | 0,89 s | dodatkowy `b.cropped.png` przycięty do nut |

Do druku bierz PDF, do stron WWW SVG albo przycięty PNG. Wartość 101 dpi wystarcza tylko do podglądu. Rozmiar PNG w pikselach
sprawdza `scripts/rozmiar-png.py`.

## 8. PDF dla klienta

1. Wyłącz linki point-and-click: `-dno-point-and-click`. Domyślny PDF miał 38 linków `textedit:///…/proba.ly:4:40:41`, które
   ujawniają ścieżki serwera. Z opcją jest ich 0, a plik zmalał z 58 223 B do 50 156 B.
2. Usuń stopkę programu: `tagline = ##f` w `\header`.
3. Sprawdź wynik: `sh $SKILL_DIR/scripts/kontrola-pdf.sh nuty.pdf`. Skrypt wypisuje liczbę stron, twórcę, liczbę linków
   `textedit://` i obecność stopki.
4. Opcja `-dembed-source-code` robi odwrotnie niż `-dno-point-and-click`: dołącza źródło `.ly` do PDF.
5. Przy tekście z polskimi znakami sprawdź, czy `pdftotext` odczytuje tytuł poprawnie.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `lilypond` · danaco-id-0507 · plik `references/skladnia-i-partytury.md`
