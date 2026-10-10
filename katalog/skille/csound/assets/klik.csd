; skill: csound
; danaco-id: danaco-id-0491
; program: csound
; plik: assets/klik.csd
<CsoundSynthesizer>
<CsOptions>
-W -d -m0
</CsOptions>
<CsInstruments>
sr = 44100
ksmps = 32
nchnls = 1
0dbfs = 1
instr 1   ; bez obwiedni
  out oscili(0.5, 440, -1, 0.25)
endin
instr 2   ; obwiednia 5 ms wejścia i wyjścia
  aenv linen 1, 0.005, p3, 0.005
  out oscili(0.5, 440, -1, 0.25) * aenv
endin
instr 3   ; obwiednia sterowana k (ksmps=32) – schodki
  kenv linen 1, 0.005, p3, 0.005
  out oscili(0.5, 440, -1, 0.25) * kenv
endin
</CsInstruments>
<CsScore>
i $INSTR 0.1 0.3013
e 0.6
</CsScore>
</CsoundSynthesizer>

; © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
; Skill `csound` · danaco-id-0491 · plik `assets/klik.csd`
