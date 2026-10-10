; skill: csound
; danaco-id: danaco-id-0491
; program: csound
; plik: assets/los.csd
<CsoundSynthesizer>
<CsOptions>
-W -d -m0
</CsOptions>
<CsInstruments>
sr = 48000
ksmps = 16
nchnls = 1
0dbfs = 1
seed 42
instr 1   ; losowa amplituda o powtarzalnym przebiegu, częstotliwość z makra F
  krand randomi 0.1, 0.4, 8
  out poscil(krand, $F) * linen(1, 0.01, p3, 0.05)
endin
</CsInstruments>
<CsScore>
i 1 0 1
e
</CsScore>
</CsoundSynthesizer>

; © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
; Skill `csound` · danaco-id-0491 · plik `assets/los.csd`
