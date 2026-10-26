% skill: lilypond
% danaco-id: danaco-id-0507
% program: lilypond
% plik: assets/spiewnik.ly
\version "2.24.4"

#(set-global-staff-size 18)

\paper {
  #(set-paper-size "a5")
  indent = 0
}

\header {
  title = "Piosenka"
  subtitle = "wersja z akordami"
  arranger = "oprac. Danaco"
  tagline = ##f
}

akordy = \chordmode { c1 g a:m f }

melodia = \relative c'' {
  \set Staff.midiInstrument = "flute"
  e4 d c2 | d4 c b2 | c4 b a2 | a4 g f2 \bar "|."
}

tekst = \lyricmode { Ła -- two, zgrab -- nie, ży -- wo, cie -- pło }

\score {
  <<
    \new ChordNames \transpose c d \akordy
    \new Staff \new Voice = "melodia" \transpose c d \melodia
    \new Lyrics \lyricsto "melodia" \tekst
    \new TabStaff \transpose c d \melodia
  >>
  \layout { }
  \midi { \tempo 4 = 90 }
}
% © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
% Skill `lilypond` · danaco-id-0507 · plik `assets/spiewnik.ly`
