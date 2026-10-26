---
skill: rytm
danaco-id: danaco-id-0448
program: rytm
plik: references/czytanie-wyniku-i-ocena.md
temat: "Jak czytać wynik polecenia rytm: sylaby i akcent, wzór, metrum, człony, środki brzmieniowe, składniki oceny 0–100, polska prozodia"
---

# Czytanie wyniku polecenia rytm

**Kiedy czytać ten plik.** Sięgnij po niego, gdy `rytm` wypisał wzór z literami X i x, metrum i ocenę, a Ty chcesz zrozumieć, co z nich wynika i jak poprawić hasło. Przykłady sprawdzono 01.10.2026 (rytm 1.0, warsztat-copy).

## Przykładowy wynik

```
„Mocna kawa, dobra sprawa” — ocena 99/100 (krótkość 30/30, rytm 30/30, brzmienie 24/25, symetria 15/15)
   sylaby: MOC-na | KA-wa | DOB-ra | SPRA-wa   [4 słów, 8 sylab, 24 znaków]
   wzór: XxXxXxXx  metrum: trochej (regularność 1.0)
   człony: Mocna kawa (4) / dobra sprawa (4)  ← rym między członami
   rym: kawa, sprawa | asonans: Mocna, dobra
```

## Elementy wyniku

| Element | Znaczenie |
|---|---|
| sylaby | WIELKIE litery to sylaba akcentowana; pozostałe nie mają akcentu |
| wzór | X to akcent, x to brak akcentu |
| metrum | najlepiej pasująca stopa z regularnością od 0 do 1 |
| człony | części rozdzielone przecinkiem lub myślnikiem z liczbą sylab; symetria to równe człony |
| środki | aliteracja, rym (wewnętrzny i między członami), asonans, powtórzenie |
| ocena | suma składników od 0 do 100 |

### Metrum

| Stopa | Wzór | Uwaga |
|---|---|---|
| trochej | Xx | najbardziej „polski”, naturalny dla haseł |
| jamb | xX | |
| daktyl | X x x | jedna sylaba akcentowana i dwie nieakcentowane |
| amfibrach | x X x | akcent w środku |
| anapest | x x X | akcent na końcu |

Regularność 1.0 oznacza, że cały tekst ma jedno metrum; niższa wartość oznacza odchylenia.

### Zderzenie akcentów

- Dwie sąsiednie sylaby akcentowane (XX) tworzą zderzenie akcentów i utrudniają wymowę.
- Przykład: w „Mały łyk, wielki smak” akcenty ŁYK i WIEL stoją obok siebie (wzór XxXXxX).
- W wariancie „Mały łyk, a jaki smak” wstawione „a” usunęło zderzenie i podniosło ocenę do 66.

## Składniki oceny

| Składnik | Maksimum | Co mierzy |
|---|---|---|
| krótkość | 30 | liczbę sylab i słów |
| rytm | 30 | regularność metrum |
| brzmienie | 25 | rym, aliteracja, asonans |
| symetria | 15 | równość członów |
| marka | +5 | obecność marki (opcja `--marka`) |

## Polska prozodia w pigułce

- Akcent pada na przedostatnią sylabę (pa-MIĘ-ci, KA-wa).
- Wyjątki normatywne: czas przeszły 1. i 2. osoby liczby mnogiej (zro-BI-li-śmy), tryb przypuszczający (zro-BI-li-by-śmy) i część wyrazów z -yka/-ika; narzędzie stosuje wyjątki czasownikowe, a -yka w wersji potocznej.
- Klityki, czyli jednosylabowe przyimki, spójniki, „się” i krótkie zaimki, nie mają akcentu.
- Liczba sylab równa się liczbie samogłosek (ą i ę też); „i” przed samogłoską po spółgłosce tylko zmiękcza (sia-no ma 2 sylaby).
- Angielskie słowa: akcent 1 to główny, 2 poboczny (CMUdict); jednosylabowe słowa funkcyjne (the, of, to) są nieakcentowane.

## Jak poprawiać brzmienie

| Problem w wyniku | Co zmienić |
|---|---|
| zderzenie akcentów (XX) | wstaw lub usuń krótkie słowo, zmień kolejność |
| niska regularność metrum | wyrównaj liczbę sylab między akcentami |
| brak środków brzmieniowych | dodaj rym (`rymy`) albo aliterację |
| nierówne człony | skróć dłuższy lub wydłuż krótszy |
| zbyt wiele sylab | usuń zbędne słowa, zostaw obietnicę |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `rytm` · danaco-id-0448 · plik `references/czytanie-wyniku-i-ocena.md`
