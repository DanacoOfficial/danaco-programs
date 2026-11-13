---
skill: acestep-ace-synth
danaco-id: danaco-id-0477
program: acestep-ace-synth
plik: references/diagnosis.md
temat: "Diagnoza ACE-Step: objaw, przyczyna, naprawa"
---

# Diagnoza: objaw, przyczyna, naprawa

## Kiedy czytać ten plik

Czytaj, gdy generowanie kończy się błędem, plik ma złą nazwę, długość, głośność albo nie to, co w opisie.

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `FATAL: invalid output_format 'wav'` | brak głębi bitowej w nazwie | `wav16`, `wav24`, `wav32` lub `mp3` |
| wynik pod inną nazwą niż oczekiwana | dopisane `0` przed rozszerzeniem | czytaj `Wrote …` z dziennika |
| inny gatunek lub język niż w opisie | `use_cot_caption: true` | `false`, ponów etap LM |
| inne tempo i tonacja | tempo tylko w `caption` | pola `bpm`, `keyscale` |
| model dopisał własny tekst | brak `lyrics` | `[Instrumental]` lub własny tekst |
| śpiewa tylko refren, reszta cisza lub bełkot | tekst za długi lub za krótki na `duration` | tekst do długości (`tags-and-text.md`) |
| utwór urwany na końcu | model nie planuje zakończenia | `cisza_konca_s` w miarach; repaint końcówki, fade `ffmpeg` |
| inny wynik przy powtórce | losowe ziarna | stałe `seed` i `lm_seed` |
| przester, `true_peak` powyżej 0 | wynik generatora na 0 dBFS | `scripts/dostawa.sh`, sufit mierzony po limiterze |
| ocena spadła po masteringu o ponad 0,3 PQ | cel za wysoki dla dynamicznego materiału | niższy cel (−16…−18), `ffmpeg-normalize` z `--keep-lra-above-loudness-range-target` |
| repaint zmienia całe nagranie | źródło MP3 | źródło WAV |
| `lego` nie działa | tylko model `base` | `acestep-v15-base-Q8_0.gguf` |
| długie oczekiwanie bez dziennika | kolejka na wspólnym serwerze | `uptime`, jeden proces, `nice -n 10`, `timeout` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `acestep-ace-synth` · danaco-id-0477 · plik `references/diagnosis.md`
