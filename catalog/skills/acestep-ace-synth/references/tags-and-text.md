---
skill: acestep-ace-synth
danaco-id: danaco-id-0477
program: acestep-ace-synth
plik: references/tags-and-text.md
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

## Polski wokal: co ustalono, czego nie

Ustalone z kodu silnika (`acestep.cpp`, `metadata-fsm.h`, `pipeline-synth-ops.cpp`):

- `pl` należy do 51 kodów `vocal_language` (obok `en`, `de`, `ja`, `unknown`); pole trafia do kodera tekstu jako nagłówek `# Languages` przed `# Lyric`.
- Tekst idzie do kodera Qwen3 surowy: bez zamiany na fonemy i bez specjalnej obsługi polskich znaków. Znaczniki `[verse]` i `[chorus]` nie są parsowane przez silnik, to zwykły tekst widziany przez model.
- Pomiar z 10.10.2026 (`references/measurements.md`) miał już `vocal_language: pl`, więc „S. Sun you push it.” nie wynikało z braku tego pola; jego transkrypcja szła bez wskazania języka.

Pomiar z 11.10.2026: 3 ziarna, `pl`, tekst „Złote słońce, ciepły dzień / Cicho płynie nasza rzeka” w `[chorus]`, 15 s, `bpm` 100, C major, caption „polish indie pop, female vocal, acoustic guitar, warm, light drums”, turbo Q8 (LM 8–13 s, synteza 19–24 s przy lekkim obciążeniu). Transkrypcja `whisperx` (turbo, int8, `--no_align`), CER po normalizacji (małe litery, bez interpunkcji i spacji):

| Ziarno | CER z `--language pl` | CER bez wskazania języka | CE |
|---|---|---|---|
| 1 | 34,9% („Złotę słowań za ciepły cien, ci szoku nie na szaszekar.”) | 100% (wykryty zh) | 7,79 |
| 2 | 0,0% (tekst dosłownie) | 0,0% (język wykryty poprawnie) | 7,71 |
| 3 | 69,8% („So this one, zai zai, czy pojętnie? …”) | 100% (wykryty zh) | 7,94 |

Wniosek: model potrafi zaśpiewać polski tekst zrozumiale (ziarno 2 w całości), ale tylko część ziaren: 1 z 3 poniżej 5% CER, 2 z 3 powyżej progu 30%. Ocena Audiobox nie rozróżnia ziaren (CE 7,7–7,9 dla wszystkich), więc o wariancie z wokalem decyduje transkrypcja. Próba jest mała (jeden tekst, jeden opis) i nie dowodzi poprawnej wymowy ani akcentu — to odsłuch człowieka.

Decyzja: polski wokal z ACE-Step przyjmuj warunkowo. Generuj co najmniej 3 ziarna krótkiego refrenu (15 s, 2 wersy), transkrybuj każde `whisperx --language pl` i dalej bierz wariant z CER poniżej 30% (dobry: poniżej 10%); gdy żadne nie przejdzie, zmień wers albo ziarna. Dla tekstu, który musi być zrozumiały bez wyjątku (dżingiel z hasłem, lektor w filmie), zostaje podkład `[Instrumental]` i lektor `python-lektor-voxcpm`.

Przepis powtórzenia (każde generowanie osobno, to ciężka próba):

```bash
bash "$SKILL_DIR/scripts/seria-wariantow.sh" warianty.tsv w
whisperx w/*.wav --model turbo --language pl --compute_type int8 --device cpu --threads 4 --model_cache_only True --no_align -o pl -f txt
```

## Wokal czy podkład

Wokal wybierz, gdy marka ma mówić głosem (dżingiel, piosenka w filmie). Gdy pod filmem gra lektor, podkład jest
`[Instrumental]`: wokal rywalizuje z lektorem w tym samym paśmie. Dżingiel o stałej, powtarzalnej melodii rób nutami
(`musescore`, `lilypond`, `sfizz_render`); ACE-Step nie gwarantuje identycznej melodii dwóch generacji.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `acestep-ace-synth` · danaco-id-0477 · plik `references/tags-and-text.md`
