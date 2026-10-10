---
skill: acestep-ace-synth
danaco-id: danaco-id-0477
program: acestep-ace-synth
plik: references/bledy-typowe-agenta.md
temat: "Błędy typowe agenta przy generowaniu muzyki i ich naprawa"
---

# Błędy typowe agenta przy generowaniu muzyki

## Kiedy czytać ten plik

Czytaj, przed pierwszym generowaniem i gdy wynik jest poprawny technicznie, a płaski lub niezgodny z zamówieniem.

Każdy punkt: co agent robi, dlaczego to szkodzi, jak naprawić. Pierwsze trzy zdarzają się najczęściej.

## 1. Pierwszy wynik oddany jako gotowy

**Źle:** jedno wywołanie, plik trafia do klienta, a uzasadnieniem jest „kod wyjścia 0”.
**Dlaczego:** generator losuje. Dwa ziarna tego samego opisu dają różne utwory, różniące się oceną i strukturą.
**Dobrze:** trzy kierunki, miary (`ocena-wariantow.sh`), wybór z uzasadnieniem w karcie brzmienia.

## 2. Opis bez idei

**Źle:** `caption: "epic cinematic music, high quality, professional"`. Przymiotniki jakości nic nie znaczą dla modelu, a „epic” to banał branży.
**Dobrze:** instrumenty i nastrój wynikające z rdzenia marki: „solo acoustic guitar, fingerstyle, warm, intimate, slow tempo”.
Zdanie rdzenia piszesz przed tagami (`koncepcja-brzmienia.md`).

## 3. Zostawienie `use_cot_caption` na domyślnym `true`

Model przepisuje opis na własny gatunek i język: „spokojny podkład fortepianowy” został „energetic… Balkan… 125 bpm”.
Zawsze `"use_cot_caption": false`. Po etapie LM otwórz `…0.json` i sprawdź `caption`, `bpm`, `keyscale`, `lyrics`.

## 4. Tempo i tonacja tylko w tekście opisu

Tempo wpisane w `caption` nie wiąże. Model wybrał 136 bpm w A-moll mimo „100 bpm” w opisie. Wpisuj `bpm` i `keyscale` jako pola.

## 5. Brak tekstu przy utworze z wokalem lub przy podkładzie

Bez `lyrics` model dopisze własny tekst, także do podkładu. Podkład: `"lyrics": "[Instrumental]"`. Piosenka: tekst z sekcjami
dobrany do długości (`tagi-i-tekst.md`).

## 6. Za długi tekst na za krótki czas

15 s mieści refren. Czterowiersz zwrotki + refren w 15 s to bełkot albo wers pomijany. Skracaj tekst, nie wydłużaj bez powodu.

## 7. Mierzenie głośności po masteringu, ocena jakości po masteringu

**Źle:** ocena Audiobox na pliku, który przeszedł limiter, albo mastering przed wyborem wariantu.
**Dobrze:** oceniasz surowy wynik generatora (porównywalny między wariantami), wybierasz, dopiero potem `dostawa.sh`. Po masteringu
porównaj PQ przed i po: spadek o więcej niż 0,3 oznacza szkodę (zwykle zbyt wysoki cel dla dynamicznego materiału).

## 8. Porównywanie ocen między różnymi rodzajami muzyki

CE i PQ zależą od materiału. Ocena kierunku „orkiestra” nie jest porównywalna z oceną „elektroniki”. Porównuj warianty tego samego
kierunku (ziarna), a między kierunkami decyduj ideą i miarami technicznymi, nie samą średnią.

## 9. Format `wav` i zgubiony plik

`output_format: "wav"` kończy się `FATAL`; poprawnie `wav16`, `wav24`, `wav32`, `mp3`. Wynik ma dopisane `0` (`podklad0.json` → `podklad00.wav`).
`seria-wariantow.sh` czyta nazwę z wiersza `Wrote` dziennika.

## 10. Repaint ze źródła MP3

Straty kodowania zmieniają całe nagranie (różnica ok. −34 dB zamiast −83 dB poza odcinkiem). Źródło repaintu zawsze WAV.

## 11. Zbyt wiele ciężkich procesów naraz

Dwa modele równocześnie na wspólnym serwerze kończą się przeciążeniem. Jeden proces, `nice -n 10`, `timeout`, najwyżej 4–8 wątków.
Krótkie warianty puszczaj jedną serią, nie równolegle.

## 12. Muzyka bez związku z montażem

Tempo „na oko” rozjeżdża cięcia z uderzeniami. Policz takt z `bpm` (`koncepcja-brzmienia.md`) albo wyznacz początki taktów gotowego utworu.

## 13. Pełny utwór z samego opisu, bez próby krótkiej

Dłuższy plik generuje się wielokrotnie dłużej od wariantu (`pomiary.md`). Wariant 10–20 s sprawdza kierunek za ułamek tego czasu.

## 14. Ocena estetyki zamiast sprawdzenia, co śpiewa

Wariant z wokalem dostał najwyższe CE (7,34), a transkrypcja nie zgadzała się z tekstem. Audiobox ocenia brzmienie, nie słowa.
Po każdym wariancie z wokalem: transkrypcja (`parakeet`) i porównanie z tekstem.

## 15. Wiara w zadane `duration`

Plik miał 7,44 s przy `duration: 8`, a muzyka kończyła się po 5 s; cisza obniżyła CE o ok. 1 punkt. Zawsze mierz `cisza_konca_s`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `acestep-ace-synth` · danaco-id-0477 · plik `references/bledy-typowe-agenta.md`
