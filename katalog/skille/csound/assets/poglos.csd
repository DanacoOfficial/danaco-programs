; skill: csound
; danaco-id: danaco-id-0491
; program: csound
; plik: assets/poglos.csd
<CsoundSynthesizer>
<CsOptions>
-W -d -m0
</CsOptions>
<CsInstruments>
sr = 48000
ksmps = 32
nchnls = 2
0dbfs = 1
instr 1   ; plik stereo z katalogu bieżącego: diskin z dwoma wyjściami
  aL, aR diskin "we.wav", 1
  aL, aR reverbsc butterlp(aL, 6000), butterlp(aR, 6000), 0.85, 12000
  outs aL * 0.5, aR * 0.5
endin
</CsInstruments>
<CsScore>
i 1 0 3   ; o 1 s dłużej niż plik — miejsce na ogon pogłosu
e
</CsScore>
</CsoundSynthesizer>

; © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
; Skill `csound` · danaco-id-0491 · plik `assets/poglos.csd`
