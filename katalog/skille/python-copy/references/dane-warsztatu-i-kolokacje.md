---
skill: python-copy
danaco-id: danaco-id-0437
program: python-copy
plik: references/dane-warsztatu-i-kolokacje.md
temat: "Dane warsztatu copywritera: baza kolokacji, tabele, wzorce, skala Zipfa, ścieżki, licencje; zapytania SQL z Pythona"
---

# Dane warsztatu i baza kolokacji

## Kiedy czytać ten plik

Czytaj go, gdy własny skrypt ma zapytać bazę kolokacji, sprawdzić częstość słowa, wyciągnąć listę przymiotników
albo czasowników związanych ze słowem, gdy trzeba ustalić, skąd pochodzą dane i na jakiej licencji, oraz gdy
funkcja `baza()` zgłasza brak pliku.

## Ścieżki

| Element | Ścieżka |
|---|---|
| program i biblioteka | `/danaco-nexus/danaco-programs/tresci/warsztat-copy/program/` (`copylib/`) |
| środowisko | `/danaco-nexus/danaco-programs/tresci/warsztat-copy/srodowisko` (uv, Python 3.12) |
| dane (tylko do odczytu) | `/danaco-nexus/danaco-programs/tresci/warsztat-copy/dane` |
| nakładka | `/danaco-nexus/danaco-programs/bin/python-copy` |

Zmienna `WARSZTAT_COPY` wskazuje katalog warsztatu, gdy dane leżą w innym miejscu.

## Dane

| Plik | Rozmiar | Zawartość |
|---|---|---|
| `kolokacje.sqlite` | 353 MB | 3,22 mln kolokacji z 1,06 mld słów korpusu FineWeb-2 (polski internet), miara logDice, tabele `lemat` i `forma` z frekwencjami |
| `korpus-probka.txt.gz` | 88 MB | około 350 tys. akapitów do konkordancji |
| `wikislownik.sqlite` | 76 MB | 122 396 haseł polskiego Wikisłownika: kolokacje, frazeologia, synonimy, antonimy, IPA |
| `leksykon.sqlite` | 8 MB | ze Słowosieci 4.2: 10 991 jednostek z adnotacją emocji i 108 011 z kwalifikatorem rejestru |

## Tabele bazy kolokacji

| Tabela | Kolumny |
|---|---|
| `kolokacja` | `w1`, `w2`, `wzorzec`, `n`, `logdice`, `forma` |
| `lemat` | `lemat`, `n` |
| `forma` | `forma`, `n` |
| `info` | metadane bazy |

Wzorce w kolumnie `wzorzec`: `przym+rzecz`, `rzecz+przym`, `rzecz+rzecz(dop.)`, `czas+rzecz`, `czas+przysł`,
`przysł+przym`, `przysł+czas`.

## Zapytanie z Pythona

```python
from copylib.wspolne import baza
db = baza('kolokacje.sqlite')
for r in db.execute("SELECT w1, n, logdice FROM kolokacja WHERE w2 = ? AND wzorzec = ? AND n >= ? "
                    "ORDER BY logdice DESC LIMIT 15", ("smak", "przym+rzecz", 200)):
    print(r)
```

Wynik zapytania dla słowa „smak” (sprawdzony): słodki (2192; 8,24), niepowtarzalny (7,83), gorzki, wyrazisty
(7,63), wyjątkowy, intensywny, delikatny, kwaśny: paleta przymiotników smaku od najsilniej związanych. Gotowy
skrypt z parametrami: `scripts/zestawienie-kolokacji.py`.

## Jak czytać logDice

`logDice` (0 do 14) mierzy siłę związku niezależnie od częstości. Wartość powyżej 7 oznacza silną kolokację
(typowe połączenie), 5 do 7 typowe, poniżej 4 luźne. Kolumna `n` to liczba wystąpień w korpusie. Wyrazy o małym
`n` (kilkadziesiąt) mogą być efektem homonimii form; ignoruj je.

## Skala Zipfa (wordfreq)

| Zipf | Przykłady |
|---|---|
| 7 | „i”, „w” |
| 6 | „dom”, „czas” |
| 5 | „kawa”, „oferta” |
| 4 | „ekspres”, „rabat” |
| 3 | „aromatyczny” (znane, ale rzadsze) |
| poniżej 3 | rzadkie |
| poniżej 2 | bardzo rzadkie, specjalistyczne |

W tekstach dla szerokiego odbiorcy celuj w słowa o Zipf co najmniej 3,5. Funkcja: `copylib.wspolne.zipf(słowo)`.
Częstości pochodzą z biblioteki `wordfreq` (lista „large”, język polski).

## Pochodzenie danych i licencje

| Zasób | Licencja |
|---|---|
| FineWeb-2 (korpus kolokacji) | ODC-BY 1.0; baza zawiera statystyki i próbkę akapitów do analizy, nie przenoś akapitów do tekstów |
| Wikisłownik | CC BY-SA 3.0 oraz GFDL; przy publikowaniu fragmentów danych podaj źródło |
| Słowosieć (plWordNet) 4.2 | licencja plWordNet, użycie komercyjne dozwolone |
| Morfeusz 2 i SGJP | BSD-2-Clause |
| wordfreq | Apache-2.0 (dane CC BY-SA 4.0) |
| tezaurus mythes-pl | LGPL-2.1 |

W samych tekstach reklamowych korzystasz z wiedzy o języku, nie z utworu źródłowego.

## Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `brak danych: ...sqlite` | brak dostępu do katalogu danych | uprawnienia, ścieżka, zmienna `WARSZTAT_COPY` |
| zapytanie nic nie zwraca | `w2` nie jest lematem albo zbyt wysokie `n` | forma podstawowa, niższe `--min-n` |
| mieszane znaczenia (rabaty kwiatowe) | ta sama forma dwóch słów | forma podstawowa lematu |
| dziwne czasowniki | homonimia form w korpusie | ignoruj wyrazy o małym `n` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-copy` · danaco-id-0437 · plik `references/dane-warsztatu-i-kolokacje.md`
