---
skill: python-lektor-chatterbox
danaco-id: danaco-id-0522
program: python-lektor-chatterbox
plik: references/przygotowanie-i-publikacja.md
temat: "Przygotowanie tekstu (liczby słownie, skróty), próbki głosu z nagrania, kontrola treści whisperx, głośność i formaty publikacji, pomiary czasu"
---

# Przygotowanie tekstu i próbki, kontrola i publikacja

## Kiedy czytać ten plik

Czytaj go, gdy tekst zawiera liczby, kwoty, daty albo skróty, gdy próbkę głosu trzeba wyciąć z nagrania
telefonem, gdy kontrolujesz treść gotowego nagrania albo przygotowujesz plik do publikacji w sieci.

## Liczby, kwoty i skróty słownie

Model czyta poprawnie liczby zapisane słownie z właściwą odmianą. Biblioteka `num2words` jest w środowisku
tego programu (kwota w złotych tylko przez API — w poleceniu `num2words` opcja `--to currency` daje euro):

```bash
python-lektor-chatterbox -c "from num2words import num2words as n; print(n(1234.56, lang='pl', to='currency', currency='PLN'))"
# tysiąc dwieście trzydzieści cztery złote, pięćdziesiąt sześć groszy
python-lektor-chatterbox -c "from num2words import num2words as n; print(n(123, lang='pl'), '|', n(3, lang='pl', to='ordinal'))"
# sto dwadzieścia trzy | trzeci
```

Skróty (`ul.`, `nr`, `zł`) i daty rozwiń w tekście przed syntezą. Przy trudnym tekście podnieś `--cfg` do ok. 0,7
i obniż `--temperatura` do 0,6.

## Próbka głosu z nagrania telefonem

```bash
ffmpeg -v error -y -i nagranie.m4a -ss 0.3 -t 12 -ac 1 -ar 24000 -af "highpass=f=80,loudnorm=I=-20" probka.wav
ffmpeg -hide_banner -i probka.wav -af silencedetect=noise=-40dB:d=0.5 -f null - 2>&1 | grep silence_
```

Utnij ciszę i oddechy z brzegów, zostaw jeden kanał, usuń dudnienie, wyrównaj głośność. Brak wyników
`silencedetect` oznacza brak długich przerw. Próbka z muzyką, pogłosem albo kilkoma głosami daje gorszy klon —
5–15 s naturalnej mowy w stylu, jaki ma mieć lektor. Szum usuń wcześniej programem `deep-filter`.

## Kontrola treści

```bash
whisperx lektor.wav --model turbo --language pl --compute_type int8 --no_align --output_dir asr --output_format txt
cat asr/lektor.txt
```

Porównanie transkrypcji z tekstem wyłapuje pominięte słowa i przekręcone liczby. Próba 29.09.2026: „Zamówienie
numer sto dwadzieścia trzy zostało wysłane. Dziękujemy za zakupy!” z klonem głosu przy `exaggeration` 0,3 i 0,8
— obie wersje rozpoznane poprawnie.

## Głośność i formaty

Surowy wynik ma ok. −19 dB średnio i szczyty do −0,4 dB.

```bash
ffmpeg -v error -y -i lektor.wav -af loudnorm=I=-16:TP=-1.5:LRA=11 -ar 48000 lektor-48k.wav
ffmpeg -v error -y -i lektor-48k.wav -c:a libopus -b:a 64k lektor.opus
ffmpeg -v error -y -i lektor-48k.wav -c:a libmp3lame -q:a 2 lektor.mp3
```

Jednoprzebiegowy `loudnorm` dał −16,9 LUFS; dokładne −16 LUFS daje `ffmpeg-normalize` (dwa przebiegi).

## Pomiary czasu

| Warunki | Wynik |
|---|---|
| wczytanie modelu | 10–13 s; do 130 s przy obciążonym dysku |
| obciążenie 11–15, zdanie 4 s audio | ok. 21 s generowania (RTF ok. 5) |
| obciążenie ok. 40–70, 4 wątki | zdanie 2,9 s audio w 36 s; dwa fragmenty, w tym samo „Dzień dobry.”, 3,8 s audio w 114 s |
| pamięć procesu | ok. 4,3 GB RSS |

Bardzo krótkie fragmenty (samo „Dzień dobry.”) generują się nieproporcjonalnie długo — łącz je z sąsiednim
zdaniem. Przed długim zadaniem sprawdź `cat /proc/loadavg`; przy obciążeniu powyżej 32 odłóż generowanie albo
ogranicz `OMP_NUM_THREADS`, zawsze z `timeout`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-lektor-chatterbox` · danaco-id-0522 · plik `references/przygotowanie-i-publikacja.md`
