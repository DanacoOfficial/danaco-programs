---
skill: bash
danaco-id: danaco-id-0251
program: bash
plik: references/polish-characters-and-locale.md
temat: "Skrypty a polskie znaki: ustawienia regionalne, długość i wielkość liter w bashu, sortowanie, wyrównanie tabel, tr i grep, nazwy dni i miesięcy"
---

# Polskie znaki i ustawienia regionalne w skryptach bash

## Kiedy czytać ten plik

Czytaj go, gdy skrypt przetwarza tekst z polskimi literami: liczy długość, zmienia wielkość liter, sortuje,
wyrównuje kolumny, wycina fragmenty albo działa z innym środowiskiem niż sesja (harmonogram, `uruchom`, kontener).
Zapisy sprawdzono na serwerze (bash 5.3.9, `LANG=pl_PL.UTF-8`; dostępne ustawienia regionalne: `C`, `C.utf8`,
`en_US.utf8`, `pl_PL.utf8` i inne).

## Środowisko decyduje o wyniku

Ta sama operacja daje inny wynik w `pl_PL.UTF-8` i w `C`. Harmonogram i część wywołań nie dziedziczą
`LANG`, więc skrypt, który zależy od polskich liter, ustaw jawnie na początku:

```bash
export LC_ALL=pl_PL.UTF-8
```

Skrypt, który ma być bajtowo powtarzalny (porównania, sumy kontrolne, wejście do programów ASCII), ustaw na
`LC_ALL=C`. Mieszanie obu w jednym potoku wymaga świadomego wyboru dla każdego polecenia.

## Wyniki dla napisu „Łódź żółć”

| Operacja | `pl_PL.UTF-8` | `C` |
|---|---|---|
| `${#s}` (długość) | 9 | 16 (bajty) |
| `${s^^}` | `ŁÓDŹ ŻÓŁĆ` | `ŁóDź żółć` (zmienia tylko ASCII) |
| `${s,,}` | `łódź żółć` | `Łódź żółć` |
| `${s:0:3}` | `Łód` | `Ł` i połowa znaku (bajt nieczytelny) |
| `grep -o '[[:alpha:]]*'` dla „Zażółć gęślą jaźń” | `Zażółć,gęślą,jaźń` | `Za,g,l,ja` |

`C.UTF-8` zachowuje się jak `pl_PL.UTF-8` dla długości i wielkości liter, ale sortuje po kodach znaków.

## Sortowanie

Dla wierszy `Zabrze`, `żółw`, `Łódź`, `alfa`, `Alfa`:

| Ustawienie | Wynik `sort` |
|---|---|
| `LC_ALL=pl_PL.UTF-8` | `alfa,Alfa,Łódź,Zabrze,żółw` (kolejność alfabetu polskiego) |
| `LC_ALL=C` | `Alfa,Zabrze,alfa,Łódź,żółw` (kody znaków: litery z ogonkami na końcu) |

Dane dla człowieka sortuj w `pl_PL.UTF-8`, dane dla maszyn (klucze, porównania, `comm`, `join`) w `C` i tym samym
ustawieniem po obu stronach. Opcja `sort -u -f` nie zrównuje wielkości polskich liter: `ŁÓDŹ` i `łódź` zostały
oba, w obu ustawieniach.

## Wielkość liter i wycinanie poza bashem

| Narzędzie | Zachowanie |
|---|---|
| `tr '[:lower:]' '[:upper:]'` | nie zmienia polskich liter: `żółć` zostaje `żółć`; `tr '[:upper:]' '[:lower:]'` na `ŁÓDŹ` daje `ŁÓdŹ` (zmienia tylko ASCII) |
| `cut -c1-2` | dla „Łódź” w `pl_PL.UTF-8` daje `Łó`; `cut -b` tnie bajty |
| `wc -c` / `wc -m` dla „Łódź” | 7 bajtów / 4 znaki |

Zmianę wielkości liter polskiego tekstu rób rozwinięciem bashowym (`${s^^}`, `${s,,}`) albo w Pythonie
(`'ŁÓDŹ'.lower()` daje `łódź`), nie przez `tr`.

## Wyrównywanie kolumn

`printf '[%-8s]'` liczy szerokość w bajtach: „Łódź” (7 bajtów) dostaje jedną spację zamiast czterech, więc
tabela z polskimi nazwami rozjeżdża się, a „Lodz” jest wyrównane poprawnie:

```
[Łódź ]
[Lodz    ]
```

Wyrównanie według znaków zapewnia funkcja korzystająca z `${#s}` (wymaga `pl_PL.UTF-8` albo `C.UTF-8`):

```bash
dopelnij() { local s=$1 n=$2 d; d=$(( n - ${#s} )); printf '%s%*s' "$s" "$(( d > 0 ? d : 0 ))" ''; }
dopelnij "Łódź" 8     # Łódź + 4 spacje
```

W ustawieniu `C` ta sama funkcja daje znów jedną spację, bo `${#s}` zwraca bajty.

## Daty

`date -d 2026-10-12 +'%A %B'` daje w `pl_PL.UTF-8` `poniedziałek październik`, a w `LC_ALL=C` `Monday October`.
Nazwy dni i miesięcy w raportach dla klienta pobieraj więc z jawnie ustawionego `LC_TIME`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `bash` · danaco-id-0251 · plik `references/polish-characters-and-locale.md`
