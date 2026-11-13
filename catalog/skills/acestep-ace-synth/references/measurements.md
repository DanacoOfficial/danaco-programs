---
skill: acestep-ace-synth
danaco-id: danaco-id-0477
program: acestep-ace-synth
plik: references/measurements.md
temat: "Pomiary ACE-Step wobec Stable Audio i MusicGen oraz czasy generowania z 10.10.2026"
---

# Pomiary: ACE-Step wobec Stable Audio i MusicGen (10.10.2026)

## Kiedy czytać ten plik

Czytaj, gdy decydujesz, czy użyć ACE-Step czy python-stable-audio, albo planujesz czas serii.

Cel: wiedzieć, kiedy sięgać po ACE-Step, a kiedy po `python-stable-audio`. Te same trzy rodzaje muzyki instrumentalnej (gitara,
elektronika, orkiestra), po 8 s, jedno ziarno na wariant, ocena `audiobox-aesthetics` (te same pliki Stable Audio i MusicGen
co w audycie 10.10.2026, nowa ocena potwierdziła dawne liczby). ACE-Step: `turbo`, 8 kroków, LM 1.7B, `use_cot_caption: false`.
Pomiar jest wąski (jeden wariant na komórkę), więc wniosek to kierunek, nie dowód ułamków punktu.

## Instrumentalne 8 s

| Rodzaj | Silnik | CE | PQ | CU | LUFS | Cisza na końcu |
|---|---|---|---|---|---|---|
| gitara | ACE-Step surowy / bez ciszy końcowej | 4,36 / 5,45 | 7,62 / 7,42 | 6,14 / 6,78 | −13,9 | 2,80 s |
| gitara | MusicGen small | 5,83 | 7,92 | 7,68 | −15,2 | 0 |
| gitara | Stable Audio small-music | 7,86 | 8,39 | 8,33 | −12,4 | 0,10 s |
| elektronika | ACE-Step surowy / bez ciszy końcowej | 6,11 / 6,47 | 7,66 / 7,47 | 7,67 / 7,57 | −15,2 | 1,55 s |
| elektronika | MusicGen small | 7,07 | 8,16 | 8,24 | −17,7 | 0 |
| elektronika | Stable Audio small-music | 7,73 | 8,40 | 8,22 | −11,1 | 0,25 s |
| orkiestra | ACE-Step surowy / bez ciszy końcowej | 4,11 / 5,30 | 7,83 / 7,60 | 7,35 / 7,28 | −13,9 | 1,90 s |
| orkiestra | MusicGen small | 6,82 | 7,58 | 7,62 | −20,3 | 0 |
| orkiestra | Stable Audio small-music | 7,84 | 8,22 | 8,41 | −13,5 | 0 |

Wnioski:

1. **Krótki podkład instrumentalny to nie jest miejsce ACE-Step.** Stable Audio wygrywa na każdej osi i rodzaju, MusicGen small też
   zwykle. Do tła, pętli i motywu 5–15 s używaj `python-stable-audio`.
2. **ACE-Step kończy muzykę przed zadaną długością.** Pliki miały 7,44–7,84 s przy `duration: 8`, a słyszalna muzyka kończyła się
   po 5,0–5,85 s; reszta to cisza. Ocena CE rośnie po jej obcięciu o ok. 0,4–1,2 punktu, ale nadal leży poniżej Stable Audio.
   Wniosek praktyczny: `cisza_konca_s` mierzysz zawsze, a `duration` ustawiasz z zapasem lub poprawiasz koniec repaintem.
3. **Wynik jest przy 0 dBFS.** Wszystkie 4 pliki miały true peak +0,01…+0,03 dBTP i 9–14 próbek obciętych: przed dostawą zawsze `scripts/dostawa.sh`.
4. **Widmo jest ciemne**: 95% energii poniżej 270–838 Hz, udział pasma powyżej 4 kHz 0–1%. Podobnie u Stable Audio (393–791 Hz).

## Piosenka z polskim tekstem, 12 s

| Wariant | CE | PQ | CU | LUFS | Wynik |
|---|---|---|---|---|---|
| `polish indie pop, female vocal, acoustic guitar, warm, light drums`, `[chorus]` z dwoma wersami, `vocal_language: pl`, `bpm` 100, `seed` 3 | 7,34 (po obcięciu ciszy 7,42) | 8,13 (8,26) | 7,85 | −13,2 | plik 11,44 s, cisza na końcu 0,1 s |

Estetyka wariantu z wokalem jest najwyższa z czterech wygenerowanych (z zastrzeżeniem, że to inny materiał, więc ocen nie
porównujesz z instrumentalnymi). Zrozumiałość tekstu **nie przeszła kontroli**: transkrypcja `parakeet` (polski bez wskazania języka)
dała „S. Sun you push it.” zamiast „Złoty miód, letni dzień, słońce w słoiku, nie boję się”. Miara estetyki nie ocenia treści
śpiewu, a model może śpiewać „coś, co brzmi jak piosenka”. Dlatego **po każdym wariancie z wokalem transkrybujesz wokal i
porównujesz z tekstem**; nie ocena Audiobox, tylko zgodność słów decyduje o wyborze. W starszej próbie tej paczki (15 s,
inny tekst, ziarno) refren został rozpoznany prawie dokładnie, więc wynik zależy od ziarna i tekstu: zmień ziarno, skróć wers.

## Czasy (serwer pod dużym obciążeniem, load 37–47)

| Wariant | LM | DiT i VAE | Długość |
|---|---|---|---|
| gitara | 32 s | 24 s | 8 s |
| elektronika | 240 s (przeciążenie serwera) | 9 s | 8 s |
| orkiestra | 10 s | 10 s | 8 s |
| piosenka | 9 s | 12 s | 12 s |

Bez przeciążenia wariant 8–12 s to ok. 20–25 s razem, więc czterokierunkowa seria zajmuje ok. 2 minuty; ten sam etap LM potrafi
trwać 20 razy dłużej na przeciążonym serwerze. Plan czasu bierz z `czasy.tsv`, nie z jednego pomiaru.
Stable Audio generuje 8 s w ok. 5 s przy wolnym serwerze (`python-stable-audio`).

## Jak powtórzyć

```bash
bash "$SKILL_DIR/scripts/seria-wariantow.sh" "$SKILL_DIR/assets/warianty-wzor.tsv" w
bash "$SKILL_DIR/scripts/ocena-wariantow.sh" w/
```

Serię puszczaj przez kolejkę ciężkich prób serwera, jeśli obowiązuje (`nice -n 10`, jeden proces modelu naraz).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `acestep-ace-synth` · danaco-id-0477 · plik `references/measurements.md`
