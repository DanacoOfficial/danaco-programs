---
skill: acestep-ace-synth
danaco-id: danaco-id-0477
program: acestep-ace-synth
plik: references/koncepcja-brzmienia.md
temat: "Koncepcja brzmienia przed generowaniem: rdzeń, złoża znaczeń, kierunki, nastrój na parametry, związek z filmem"
---

# Koncepcja brzmienia przed generowaniem

## Kiedy czytać ten plik

Czytaj, przed napisaniem pierwszego tagu i przy każdym zleceniu, w którym o jakości decyduje pomysł, a nie samo uruchomienie modelu.

Model muzyczny nie ma pomysłu. Z opisu „calm piano, warm” zrobi poprawny, anonimowy podkład, który pasuje do każdej
marki i do żadnej. Idea musi przyjść od Ciebie, zanim powstanie pierwszy plik, a pierwszy plik ma ją sprawdzić, nie zastąpić.
Generowanie krótkiego wariantu kosztuje minuty serwera, więc koncepcja jest tańsza niż poprawianie losowania.

## Cztery kroki

1. **Rdzeń w jednym zdaniu.** Komu, po co, w jakim momencie ta muzyka gra. Nie „nastrojowa muzyka do filmu”, tylko
   „muzyka pod końcówkę 30-sekundowego filmu pasieki: widz ma poczuć, że miód to lato zamknięte w słoiku, i chcieć je otworzyć”.
2. **Złoża znaczeń.** Zapisz 5–8 skojarzeń marki lub filmu i przełóż każde na parametr brzmienia (tabela niżej). Szukasz
   skojarzenia nieoczywistego, ale z podłożem: jeśli marka to „drzwi do przestrzeni z AI w środku” (znak Nexusa), brzmieniem
   jest otwarcie — cichy, szeroki akord, który się rozchyla, i dopiero potem rytm; nie „futurystyczna elektronika” z katalogu.
3. **Trzy kierunki różniące się ideą**, nie wariantami tego samego opisu. Każdy w jednym zdaniu, zanim padnie jakikolwiek tag.
   „Gitara akustyczna, cieplej” i „gitara akustyczna, szybciej” to jeden kierunek. Kierunki to np. ciepło wnętrza (gitara
   i oddech pokoju), ruch lata (pulsująca perkusja szczotkami, jasne rejestry), cisza przed otwarciem (pad i jeden dźwięk).
4. **Test koncepcji.** Zanim wygenerujesz: czy każdy kierunek da się opisać dźwiękiem, którego drugi nie ma? Czy muzyka
   przeszkadza w tym, co widz ma usłyszeć (lektor, napis)? Czy kierunek ma swoje miejsce w strukturze filmu? Kierunek, który
   nie przechodzi, wymień, nie „dopracowuj”.

## Od nastroju do parametrów

| Nastrój lub zadanie | Tempo (`bpm`) | Tonacja | Instrumentarium w `caption` | Uwaga |
|---|---|---|---|---|
| spokój, zaufanie, usługa premium | 60–80 | durowa, otwarta (C, G, D) | fortepian, gitara palcami, delikatny pad | mało perkusji, dużo powietrza |
| ciepło, rodzina, lokalność | 85–105 | durowa | gitara akustyczna, szczotki, kontrabas | wokal polski zwykle pasuje |
| energia, start produktu, sport | 115–135 | durowa lub dorycka | perkusja, bas, jasne syntezatory | wymaga wyraźnego uderzenia na 1 |
| napięcie, zwiastun, zapowiedź | 70–95 z narastaniem | molowa | smyczki, niskie bębny, pulsujący syntezator | struktura ważniejsza niż melodia |
| technologia, precyzja | 90–110 | molowa lub modalna | syntezatory, sekwencer, miękki bas | unikać „cyberpunku” z szablonu |
| wzruszenie, finał | 60–75 | molowa przechodząca w durową | smyczki, róg, fortepian | tempo wolne, długi wybrzmiewający koniec |

To punkty wyjścia, nie reguły. Tempo i tonację zawsze wpisuj w pola `bpm` i `keyscale`; w samym opisie nie wiążą modelu.

## Związek z filmem

- **Tempo jest rytmem montażu.** Cięcia wypadają na początki taktów. Znając `bpm`, policz takt: przy 96 bpm w metrum 4/4
  takt trwa 60/96·4 = 2,5 s, więc scena 5 s to dwa takty. Realne początki taktów gotowego utworu wyznacza
  `python-dzwiek` (beat_this, przepis w jego paczce), a montaż na rytm prowadzą `hyperframes` i `ffmpeg`.
- **Struktura zwiastunu** (30 s): 0–5 s cisza lub sam pad, 5–20 s narastanie, 20–24 s uderzenie i największa gęstość,
  24–30 s wybrzmienie. Dla muzyki pod lektora gęstość w paśmie mowy (250 Hz–4 kHz) trzymaj niską; podkład normalizuj
  do −20…−24 LUFS, gdy lektor ma −16 (patrz `ffmpeg-normalize`).
- **Zakończenie ma być zakończeniem.** Model często urywa utwór. Dla filmu zaplanuj wybrzmienie i sprawdź `cisza_konca_s`
  w `scripts/widmo.py`; poprawisz je repaintem ostatnich sekund (SKILL.md, sekcja Repaint) lub fade'em `ffmpeg`.

## Banały branży do ominięcia

- „Epic cinematic trailer” do każdego filmu, także o słoikach miodu.
- Fortepian i smyczki jako domyślne „emocje”.
- Wokal bez powodu: piosenka z tekstem jest wyborem koncepcyjnym (marka mówi głosem), nie ozdobą.
- Muzyka równie gęsta od pierwszej do ostatniej sekundy; bez dramaturgii nie ma „zwiastuna”, jest tło.
- Naśladowanie konkretnego utworu lub wykonawcy w opisie. Opisuj brzmienie i nastrój własnymi słowami.

## Karta brzmienia

Wypełnij `assets/karta-brzmienia.yaml` przed generowaniem: rdzeń, złoża, trzy kierunki, struktura w sekundach, tempo i tonacja,
ryzyko. Po wyborze dopisz ziarno i parametry wybranego wariantu: to przepis na powtórkę i przekazanie klientowi.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `acestep-ace-synth` · danaco-id-0477 · plik `references/koncepcja-brzmienia.md`
