---
skill: airwindows
danaco-id: danaco-id-0481
program: airwindows
plik: references/16-bit-output-and-reverb-tail.md
temat: "Pułapki polecenia airwindows zastosuj: wynik zawsze 16 bit i przester, ucięty ogon pogłosu, zapas na wejściu, błędy nazw efektów i parametrów, seria plików"
---

# Wynik 16 bit, ogon pogłosu i seria plików

**Kiedy czytać ten plik.** Sięgnij po niego, gdy po efekcie słychać trzaski lub płaskie szczyty, pogłos urywa się na końcu pliku, polecenie kończy się błędem `KeyError` albo gdy przetwarzasz wiele plików. Liczby zmierzono 01.10.2026.

## Bezpieczne wejście

```
sox --single-threaded we.wav -e floating-point -b 32 we_f.wav gain -3 pad 0 3
airwindows zastosuj we_f.wav wy.wav -e "ToTape8" -e "Galactic:bigness=0.5,dry_wet=0.25"
sox --single-threaded wy.wav wy_trim.wav reverse silence 1 0.02 -60d reverse
```

Pierwszy krok daje zapas 3 dB i 3 s ciszy na ogon pogłosu. Ostatni krok ucina ciszę za ogonem.

## Wynik jest zawsze 16-bitowy

- `airwindows zastosuj` zapisuje 16-bitowy PCM, także z wejścia zmiennoprzecinkowego.
- Próbka powyżej 0 dBFS zostaje obcięta. Przykład: `Density:density=0.8` na mowie dał 96 699 obciętych próbek przy wejściu 16 i 32 bit.
- Zapas na wejściu (`gain -3`) albo parametr `output_level` (tabela w `references/effect-and-parameter-selection.md`) chroni przed przesterem.
- Ostateczny poziom ustawia normalizacja (skill `ffmpeg-normalize`).
- Częstotliwość próbkowania zostaje wejściowa; przygotuj od razu docelową (48 kHz dla wideo).

## Ogon pogłosu jest ucinany

- Wynik ma długość wejścia.
- Galactic na mowie bez dopełnienia: ostatnie 200 ms miało −28,7 dBFS, czyli twarde urwanie.
- Z `pad 0 3` ogon opada: 5,5 s to −35, 6,5 s to −49, 7,5 s to −64, 8,4 s to −75 dBFS.
- Przycięcie na −60 dB skróciło plik z 8,50 do 7,34 s.

## Błędy nazw: dwie różne pułapki

| Wywołanie | Zachowanie |
|---|---|
| `-e NieIstniejacyEfekt` | czytelny błąd: nieznany efekt, z podpowiedzią `airwindows lista --szukaj …` |
| `-e "Galactic:big=0.3"` | surowy `KeyError: 'big'` i kod wyjścia 1 |

Nazwy parametrów sprawdzaj poleceniem `airwindows parametry Galactic` (wynik: `replace brightness detune bigness dry_wet input_level output_level mono_behaviour`).

## Seria plików

```
mkdir -p barwa
for f in lektor/*.wav; do
  sox --single-threaded "$f" -e floating-point -b 32 "$TMPDIR/we.wav" gain -3 pad 0 1
  airwindows zastosuj "$TMPDIR/we.wav" "barwa/$(basename "$f")" -e ToTape8 -e "DeBess:intense=0.3"
done
```

- Każdy plik przechodzi ten sam łańcuch.
- Plik tymczasowy leży w `$TMPDIR`.
- Normalizację całej serii wykonaj osobno (`ffmpeg-normalize … -of gotowe/`).

## Wydajność

- 5,5 s mowy przez Galactic zajmuje 0,18 s.
- Polecenie przetwarza cały plik w pamięci naraz; bardzo długie nagrania dziel albo obrabiaj wtyczką w hoście (`python-dzwiek`, pedalboard).

## Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| trzaski, płaski szczyt po efekcie | wynik 16 bit, przekroczenie 0 dBFS | `gain -3` na wejściu albo `output_level` około 0,4 |
| pogłos urywa się na końcu | wynik ma długość wejścia | `pad 0 3` przed, przycięcie `silence` po |
| `KeyError: '…'` | zła nazwa parametru | `airwindows parametry NAZWA` |
| nieznany efekt | literówka w nazwie | `airwindows lista --szukaj …` |
| plik wyjściowy ma inną częstotliwość niż docelowa | efekt zachowuje wejściową | przygotuj wejście w docelowej |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `airwindows` · danaco-id-0481 · plik `references/16-bit-output-and-reverb-tail.md`
