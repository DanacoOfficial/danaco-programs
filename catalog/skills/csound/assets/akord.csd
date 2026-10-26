; skill: csound
; danaco-id: danaco-id-0491
; program: csound
; plik: assets/akord.csd
<CsoundSynthesizer>
<CsOptions>
-W -d -m0
</CsOptions>
<CsInstruments>
sr = 48000
ksmps = 32
nchnls = 2
0dbfs = 1
instr 1
  aenv linen ampdb(p4), 0.01, p3, 0.2
  asig = vco2(1, cpspch(p5)) * aenv
  asig moogladder asig, 2500, 0.2
  outs asig, asig
endin
</CsInstruments>
<CsScore>
i 1 0 2 $DB 8.00
i 1 0 2 $DB 8.04
i 1 0 2 $DB 8.07
e
</CsScore>
</CsoundSynthesizer>

; © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
; Skill `csound` · danaco-id-0491 · plik `assets/akord.csd`
