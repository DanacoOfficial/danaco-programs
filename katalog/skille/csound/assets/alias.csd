; skill: csound
; danaco-id: danaco-id-0491
; program: csound
; plik: assets/alias.csd
<CsoundSynthesizer>
<CsOptions>
-W -d -m0
</CsOptions>
<CsInstruments>
sr = 44100
ksmps = 32
nchnls = 1
0dbfs = 1
instr 1   ; piła z tablicy GEN07 – nieograniczone pasmo
  asig oscili 0.5, p4, 1
  out asig
endin
instr 2   ; piła ograniczona pasmowo
  asig vco2 0.5, p4
  out asig
endin
</CsInstruments>
<CsScore>
f 1 0 4096 7 -1 4096 1
i $INSTR 0 2 3520
e
</CsScore>
</CsoundSynthesizer>

; © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
; Skill `csound` · danaco-id-0491 · plik `assets/alias.csd`
