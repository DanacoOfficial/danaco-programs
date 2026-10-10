---
skill: acestep-ace-synth
danaco-id: danaco-id-0477
program: acestep-ace-synth
plik: references/tagi-i-tekst.md
temat: "Opis stylu i tekst z sekcjami: caption, pola wiążące, polski śpiew, kontrola transkrypcją"
---

# Opis stylu (caption) i tekst z sekcjami

## Kiedy czytać ten plik

Czytaj, gdy piszesz caption i tekst piosenki, dobierasz długość tekstu do długości utworu albo wariant z wokalem nie przechodzi kontroli słów.

## Caption

Pole `caption` jest jedynym wymaganym. Pisz po angielsku — model lepiej rozumie angielskie nazwy gatunków i instrumentów, a
śpiewany język wybierasz osobnym polem `vocal_language`. Kolejność, która działa jako lista kontrolna:

1. **gatunek i podgatunek** („polish indie pop”, „lo-fi electronic”, „cinematic orchestral”),
2. **instrumenty** w kolejności ważności („solo acoustic guitar, fingerstyle”, „soft synth pads, dusty drum machine”),
3. **wokal** („female vocal, warm”, „male low vocal”) albo jego brak,
4. **nastrój i barwa** („warm, intimate”, „bright, airy”),
5. **tempo słownie** („slow tempo”, „mid-tempo groove”) — w uzupełnieniu liczb z `bpm`,
6. **produkcja** („dry close-mic recording”, „wide stereo”, „light reverb”).

Długość: 8–20 słów. Dłuższe opisy mieszają kierunki, a przy `use_cot_caption: false` model nie uporządkuje ich za Ciebie.
Jeden kierunek na plik. Sprzeczności („calm” i „energetic”) kończą się średnią, która jest niczym.

Pola, które wiążą, a opis nie: `bpm`, `keyscale`, `duration`, `vocal_language`. Zawsze `use_cot_caption: false`
(domyślne `true` przepisuje opis na inny gatunek i język), zawsze oba ziarna `seed` i `lm_seed`.

## Tekst z sekcjami

```
[verse]
Rano kawa i deszcz za oknem
[chorus]
Śpiewamy razem, nie boimy się
```

Sprawdzone na tym serwerze: `[Instrumental]` (podkład bez wokalu), `[verse]`, `[chorus]`. Inne znaczniki sekcji znane z ACE-Step
(`[intro]`, `[bridge]`, `[outro]`) nie były tu mierzone — jeśli ich użyjesz, porównaj wariant z i bez znacznika, zanim założysz, że działają.

Zasady tekstu po polsku:

- **Krótkie wersy**, 5–9 sylab, jedna myśl na wers. Model rozkłada sylaby na takty; wers za długi zostanie skrócony lub
  zlany z następnym.
- **Ilość tekstu = długość utworu.** 10–15 s mieści tylko refren (2 wersy). Zwrotka z refrenem to 30–60 s. Za dużo tekstu na
  za krótki czas daje bełkot, za mało — pętlę jednego wersu.
- **Proste słowa, mało zbitek spółgłoskowych.** „Złoty miód, letni dzień” jest śpiewalne; „wszechstronnie sprawdzony” nie.
- **Rymy i powtórzenia w refrenie** pomagają modelowi trzymać frazę. Refren powtórz słowo w słowo, nie parafrazuj.
- **Bez liczb, skrótów i angielskich nazw w tekście.** Zapisuj słowami, tak jak się wymawia.
- **Kontrola obowiązkowa:** po wygenerowaniu transkrybuj wokal (`parakeet`, szybki; `whisperx` dla trudnych nagrań) i porównaj z
  tekstem. W pomiarze z 10.10.2026 wariant o najwyższej ocenie estetyki (CE 7,34) dał transkrypcję „S. Sun you push it.” zamiast
  polskiego tekstu — ocena Audiobox nie widzi treści śpiewu. Gdy słowa nie przechodzą: skróć wers, zmień ziarno (`seed` i
  `lm_seed`), przedłuż `duration`, a po dwóch próbach zmień kierunek na instrumentalny z lektorem. Wymowę i akcent odsłuchuje człowiek.

## Wokal czy podkład

Wokal wybierz, gdy marka ma mówić głosem (dżingiel, piosenka w filmie). Gdy pod filmem gra lektor, podkład jest
`[Instrumental]`: wokal rywalizuje z lektorem w tym samym paśmie. Dżingiel o stałej, powtarzalnej melodii rób nutami
(`musescore`, `lilypond`, `sfizz_render`); ACE-Step nie gwarantuje identycznej melodii dwóch generacji.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `acestep-ace-synth` · danaco-id-0477 · plik `references/tagi-i-tekst.md`
