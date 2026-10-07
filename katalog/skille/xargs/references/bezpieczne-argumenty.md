---
skill: xargs
danaco-id: danaco-id-0369
program: xargs
plik: references/bezpieczne-argumenty.md
temat: "Bezpieczne przekazywanie argumentów do xargs: -0 i find -print0, spacje w nazwach, -r przy pustym wejściu, -n i -I, kody wyjścia potoku"
---

# Bezpieczne przekazywanie argumentów

**Kiedy czytać ten plik.** Sięgnij po niego, gdy `xargs` przetwarza nazwy plików ze spacjami lub cudzysłowami, uruchamia polecenie mimo pustej listy, gdy potrzebujesz argumentu w środku polecenia (`-I {}`) albo gdy musisz ustalić, ile argumentów trafia do jednego wywołania. Fakty z rejestru (GNU findutils 4.10, zweryfikowano 2026-10-01) i prób z 01.10.2026.

## Dlaczego domyślny tryb jest niebezpieczny

Domyślnie `xargs` rozdziela argumenty białymi znakami i interpretuje cudzysłowy. Dla pliku `raport roczny.txt` polecenie `find … | xargs wc -l` otrzyma dwa argumenty: `raport` i `roczny.txt`. Efekt (sprawdzone): `No such file or directory` dla obu połówek nazwy.

Reguła: nazwy plików przekazuj zawsze tak, aby separatorem był znak NUL, którego nie ma w żadnej nazwie.

```
find . -name '*.txt' -print0 | xargs -0 polecenie
```

- `find -print0` kończy każdą nazwę znakiem NUL.
- `xargs -0` oczekuje NUL jako separatora i nie interpretuje cudzysłowów ani odwrotnych ukośników.
- Para `-print0` i `-0` jest bezpieczna dla spacji, cudzysłowów i nowych linii w nazwach.

## Puste wejście: opcja `-r`

- GNU `xargs` przy pustym wejściu i tak uruchamia polecenie raz, bez argumentów.
- Przykład: `printf '' | xargs echo uruchomiono` wypisze `uruchomiono`.
- Opcja `-r` (`--no-run-if-empty`) wyłącza to zachowanie: `printf '' | xargs -r echo uruchomiono` nie wypisze nic.
- W skryptach używaj `-r` zawsze, gdy lista może być pusta, a polecenie bez argumentów byłoby szkodliwe (`rm`, `cp`, `chmod`).

## Ile argumentów w jednym wywołaniu: `-n`

| Wywołanie | Efekt |
|---|---|
| `xargs echo` | wszystkie argumenty w jednym wywołaniu (do limitu długości wiersza polecenia) |
| `xargs -n 1 echo` | jedno wywołanie na argument |
| `xargs -n 2 echo` | dwa argumenty na wywołanie |

Przykład: `printf '1\n2\n3\n4\n5\n' | xargs -n 2 echo` daje wiersze `1 2`, `3 4` i `5`.

## Argument w środku polecenia: `-I {}`

- `xargs -I {} polecenie {} dalej` wstawia argument w miejsce `{}`.
- Przykład: `printf 'a\nb\n' | xargs -I {} echo plik-{}` daje `plik-a` i `plik-b`.
- `-I` uruchamia polecenie osobno dla każdego wiersza wejścia.
- Przy `-I` separatorem argumentów jest koniec wiersza, a nie biały znak, więc spacje w wierszu zostają w argumencie.
- W połączeniu z `-0` wstawiany argument może zawierać spacje: `find … -print0 | xargs -0 -I {} cp {} kopie/`.

Gotowe wzorce bezpiecznych wywołań leżą w `SKILL.md`, w rozdziale 10.

## Kody wyjścia i błędy

- Błąd polecenia uruchamianego przez `xargs` nie zatrzymuje pozostałych wywołań; `xargs` kończy się niezerowym kodem, jeśli któreś wywołanie zawiodło.
- W skryptach używaj `set -o pipefail`, żeby błąd `find` lub dowolnego kroku nie zniknął w potoku.
- Sprawdzaj liczbę przetworzonych elementów: porównaj `find … | wc -l` z liczbą wywołań.

## Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `No such file or directory` dla połówek nazwy | spacje w nazwach plików | `find -print0` i `xargs -0` |
| polecenie uruchomione przy pustej liście | domyślne zachowanie GNU `xargs` | dodaj `-r` |
| wszystkie argumenty w jednym wywołaniu | brak `-n` | `-n 1` albo `-n N` |
| `{}` nie jest podstawiane | brak `-I {}` | dodaj `-I {}` |
| błąd w `find` znika | brak `pipefail` | `set -o pipefail` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `xargs` · danaco-id-0369 · plik `references/bezpieczne-argumenty.md`
