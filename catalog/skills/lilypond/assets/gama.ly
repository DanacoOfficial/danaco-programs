% skill: lilypond
% danaco-id: danaco-id-0507
% program: lilypond
% plik: assets/gama.ly
\version "2.24.4"

\header {
  title = "Gama C-dur"
  composer = "Ćwiczenie"
  tagline = ##f
}

\paper {
  indent = 0
}

gama = \relative c' {
  \clef treble
  \key c \major
  \time 4/4
  \tempo 4 = 100
  c4 d e f |
  g4 a b c |
  c4 b a g |
  f4 e d c \bar "|."
}

\score {
  \new Staff \with { midiInstrument = "flute" } \gama
  \layout { }
  \midi { }
}
% © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
% Skill `lilypond` · danaco-id-0507 · plik `assets/gama.ly`
