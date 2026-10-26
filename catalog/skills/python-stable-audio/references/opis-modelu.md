---
skill: python-stable-audio
danaco-id: danaco-id-0528
program: python-stable-audio
plik: references/opis-modelu.md
temat: "Opis w języku modelu: struktura, słowa, które działają i nie działają (z pomiaru), opisy wzorcowe dla podkładu, pętli, dżingla i efektów"
---

# Opis w języku modelu

## Kiedy czytać ten plik

Czytaj, gdy piszesz opis do `-p` albo do kolumny `opis` w `zadania.tsv`, gdy wynik nie pasuje do karty brzmienia i gdy
wybierasz słowa o tempie, nastroju i produkcji.

Model rozumie krótkie, konkretne opisy po angielsku, składane z nazw gatunków, instrumentów, nastroju i cech nagrania. Opis
polski dał zgodność CLAP 0,15 wobec 0,32 po angielsku, więc opis zawsze po angielsku, niezależnie od języka zlecenia.

## Struktura opisu muzyki

Kolejność, która działa jako lista kontrolna (8–25 słów, jeden kierunek w opisie):

1. **gatunek i podgatunek**: „lo-fi hip hop”, „cinematic ambient”, „acoustic folk pop”, „deep house”;
2. **instrumenty** w kolejności ważności: „mellow Rhodes piano, brushed drums, upright bass”;
3. **nastrój i charakter**: „warm, relaxed”, „bright, optimistic”, „sparse, quiet”;
4. **tempo i tonacja**: „80 BPM, A minor”;
5. **cechy produkcji**: „spacious mix”, „dry close-mic recording”, „soft vinyl crackle”, „wide stereo”.

Efekt: źródło → czynność → cechy → przestrzeń. „soft UI button click, short, clean, dry”; „creaking wooden door opening slowly”.

## Wzorce opisów

| Zastosowanie | Opis |
|---|---|
| podkład pod lektora | `corporate underscore for narration, soft felt piano, light airy pad, sparse, 70 BPM, quiet, leaves room for a voice` |
| pętla (tekstura) | `lo-fi hip hop, mellow Rhodes piano, soft vinyl crackle, brushed drums, warm, relaxed, 80 BPM, A minor, spacious mix` |
| dżingiel | `short bright jingle, glockenspiel and pizzicato strings, major key, cheerful, ends on a final chord` |
| ambient | `slow evolving ambient pad, single soft bell tones, wide stereo, gentle rise, 60 BPM, D major, airy` |
| rytm taneczny | `house music, four on the floor kick, offbeat hi-hats, deep bass, 120 BPM, driving` |
| efekt interfejsu | `soft UI button click, short, clean, dry` |
| powiadomienie | `notification chime, two ascending bell tones, clean, short` |
| przejście | `whoosh transition, airy, fast sweep` |

## Co zmierzono

Wyniki opisów porównanych na tym samym ziarnie i długości, oceniane `ocena-wariantow.sh` (pełna tabela i czasy:
`references/pomiary.md`):

| Opis (8 s, ziarno 1, surowy plik) | CE | PQ | CLAP do własnego opisu | tempo zmierzone | Wniosek |
|---|---|---|---|---|---|
| `lo-fi hip hop, mellow Rhodes piano, soft vinyl crackle, brushed drums, warm, relaxed, 80 BPM, A minor, spacious mix` | 7,08 | 7,04 | 0,597 | 81 BPM | opis z gatunkiem, instrumentami i tempem trafia w tempo i w opis |
| `relaxing background music` | 7,83 | 8,43 | 0,295 | 120 BPM (nie zamawiano) | najwyższa ocena estetyki i najsłabsze dopasowanie: anonimowa muzyka, 67% energii w paśmie mowy |

Dwie lekcje z tej pary: (1) Audiobox premiuje dźwięk gładki i ogólny, więc **wyższe CE i PQ nie znaczą lepszego wariantu dla
karty brzmienia**; o wyborze decydują CLAP do własnego opisu, tempo i `mowa_proc`; (2) opis bez tempa daje tempo przypadkowe.
Przeróbka (`--init-audio` z lo-fi, poziom szumu 0,7, opis „solo jazz piano trio, upright bass, brushes, 80 BPM”) dała 99 BPM,
CE 7,63, PQ 8,41, CLAP 0,301 do opisu jazzowego: styl się zmienił, a tempo źródła (81) nie zostało.

## Słowa, które działają

- **Nazwy gatunków i instrumentów** (lo-fi hip hop, felt piano, glockenspiel, upright bass, brushed drums): decydują o barwie.
- **Przymiotniki produkcji**: „dry”, „spacious”, „warm”, „airy”, „sparse”, „close-mic”: zmieniają przestrzeń i gęstość.
- **Tempo i tonacja jako liczba i nazwa** („80 BPM”, „A minor”): model nadaje kierunek, ale **nie gwarantuje** wartości; mierz.
- **„sparse”, „quiet”, „minimal”**: rzadsza fakturę, potrzebną pod lektorem.
- **„ends on a final chord”**: zakończenie dżingla akordem zamiast urwania.
- **„short”, „clean”, „dry”** przy efektach: krótsze zdarzenie, mniej ogona.

## Słowa, które nie działają albo szkodzą

- **Wokal**: „vocals”, „singing”, „choir”, „voice” daje mamrotanie bez słów; piosenka to `acestep-ace-synth`.
- **Nazwa utworu lub wykonawcy** („in the style of …”): model ich nie zna, a opis traci treść.
- **Polskie słowa** w opisie (zgodność CLAP 0,15 zamiast 0,32).
- **Prompt negatywny** przy cfg 1: ignorowany; cfg powyżej 1 przesterowuje (542 próbki obcięte przy cfg 3). „no vocals” w opisie
  pozytywnym niesie ryzyko, że koder tekstu odczyta samo słowo „vocals”: opisuj to, czego chcesz, nie to, czego nie chcesz.
- **Opisy ogólne** („relaxing background music”): poprawne i anonimowe, bez cech, które można zmierzyć.
- **Sprzeczności** („calm” i „energetic”, „sparse” i „epic”): wynik to średnia, która jest niczym.
- **Dziesięć kierunków w jednym opisie**: model realizuje kilka pierwszych cech; reszta jest szumem. Jeden kierunek na opis.
- **Słowa „loop”, „seamless loop”**: nie zastępują zszycia; pętlę robi obróbka i pomiar szwu (`references/petle.md`).

## Praca nad opisem

1. Zacznij od wzorca z tabeli najbliższego zastosowaniu; zmieniaj jedną cechę naraz (instrument, tempo, nastrój).
2. Ten sam opis, 3 ziarna: ocena opisu to **średnia** CE, PQ i CLAP z ziaren, nie najlepszy wynik. Rozrzut między ziarnami
   (CLAP 0,505–0,579 dla jednego opisu lo-fi) jest zwykle większy niż różnica między dwoma bliskimi opisami.
3. CLAP mierzy zgodność dźwięku z **tekstem, który podasz**: do oceny podawaj opis kierunku w jednym zdaniu i 1–2 cechy
   niechciane (`"cel|calm piano music|noise"`), a nie cały opis modelu.
4. Zapisz opis, model, ziarno i długość w karcie: bez tego wariantu nie da się odtworzyć ani poprawić.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-stable-audio` · danaco-id-0528 · plik `references/opis-modelu.md`
