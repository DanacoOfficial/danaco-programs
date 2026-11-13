---
skill: python-awatar-ditto
danaco-id: danaco-id-1155
program: python-awatar-ditto
plik: references/narration-to-film-pipeline.md
temat: "Potok od scenariusza przez lektora Piper i Ditto do filmu z napisami, szacowanie czasu, dzielenie długich wypowiedzi"
---

# Od scenariusza do gotowego filmu z awatarem

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy zlecenie dotyczy całego filmu (prezenter ze zdjęcia mówiący scenariusz), a nie jednej
próby: trzeba policzyć czas, podzielić tekst na ujęcia, wygenerować lektora i złożyć wynik z napisami.

## Kolejność

1. **Scenariusz na ujęcia.** Jedno zdanie przewodnie na ujęcie, 5–15 s mowy. Każde ujęcie to osobna
   animacja; cięcia między ujęciami maskują drobne różnice mimiki.
2. **Lektor.** Szybki głos roboczy: `piper` z modelem `pl_PL-gosia-medium.onnx`; naturalniejszy:
   `python-lektor-voxcpm`, `python-lektor-chatterbox`. Każde ujęcie do osobnego WAV.
3. **Próba.** Jedno ujęcie skrócone do 1,5 s (`photo-and-sound.md`), obejrzane na rozmiarze docelowym.
4. **Animacja ujęć** pojedynczo, kolejno (przebiegi równoległe tylko wydłużają pracę, bo każdy zajmuje
   wszystkie rdzenie).
5. **Montaż**: sklejenie ujęć, napisy z tekstu scenariusza, wyrównanie głośności.

## Czas

Zmierzone na obciążonym serwerze (10.10.2026): 0,6 s dźwięku — 32 s, 1,5 s — 77 s, czyli ok. 45 s pracy
na sekundę nagrania i kilkanaście sekund startu. Film 60 s to ok. 45–50 minut; ustaw `LIMIT_S` w
`ditto.sh` na 1,5 × szacunek i uruchom w tle z dziennikiem:

```bash
LIMIT_S=4000 bash $SKILL_DIR/scripts/ditto.sh portret.png ujecie01.wav ujecie01.mp4 > ujecie01.log 2>&1 &
```

Proces w tle ma `timeout` w skrypcie, więc nie zostanie po sesji.

## Lektor roboczy z Pipera

```bash
echo "Dzień dobry, witamy w sklepie Danaco." | piper -q -m /danaco-nexus/danaco-programs/models/piper/pl_PL-gosia-medium.onnx -f ujecie01.wav > /dev/null
```

Piper wypisuje nazwę pliku na stdout nawet z `-q`, stąd przekierowanie. Nazwy i kwoty zapisuj słownie.

## Montaż

```bash
printf "file '%s'\n" ujecie01.mp4 ujecie02.mp4 > lista.txt
ffmpeg -v error -y -f concat -safe 0 -i lista.txt -c copy film.mp4
ffmpeg -v error -y -i film.mp4 -vf "subtitles=napisy.srt" -c:a copy film-napisy.mp4
```

Sklejanie bez przekodowania działa, bo wszystkie ujęcia mają te same parametry (H.264, 25 kl/s, AAC).
Gdy zdjęcia mają różne rozmiary, ujednolić je przed animacją, nie po niej.

## Lista kontrolna przed oddaniem

- [ ] Zgoda osoby z wizerunku zapisana w notatce zlecenia.
- [ ] Każde ujęcie obejrzane w całości na rozmiarze docelowym.
- [ ] Długość wyniku zgodna z dźwiękiem (`kontrola-wyniku.sh`).
- [ ] Brak plików `*.tmp.mp4` w katalogu wyników.
- [ ] Napisy zsynchronizowane z lektorem, bez rozjazdu na końcu filmu.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-awatar-ditto` · danaco-id-1155 · plik `references/narration-to-film-pipeline.md`
