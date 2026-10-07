---
skill: wc
danaco-id: danaco-id-0237
program: wc
plik: references/liczenie-wierszy-i-weryfikacja.md
temat: "Liczenie wierszy: ostatni wiersz bez końca, nagłówek CSV, wiele plików, rekordy wielowierszowe, weryfikacja potoków i dzielenia plików"
---

# Liczenie wierszy i weryfikacja potoków

**Kiedy czytać ten plik.** Sięgnij po niego, gdy `wc -l` daje liczbę o jeden mniejszą lub większą niż oczekiwana, gdy liczysz rekordy CSV, gdy `wc` ma sprawdzić wynik potoku albo podział pliku, lub gdy kilka plików daje wiersz `total`. Fakty z rejestru (zweryfikowano 2026-10-01) i prób z 01.10.2026.

## `-l` liczy znaki końca wiersza

- `printf 'a\nb\n' | wc -l` daje 2.
- `printf 'a\nb' | wc -l` daje 1, bo ostatni wiersz bez `\n` nie jest liczony.
- Plik tworzony przez edytory zwykle kończy się `\n`; pliki generowane skryptami mogą nie.
- Gdy ostatni wiersz może nie mieć końca, policz go osobno albo użyj `awk 'END {print NR}'`, które liczy wiersze, a nie znaki `\n`.

## Nagłówek CSV jest liczony

- `wc -l` plik CSV daje liczbę wierszy razem z nagłówkiem.
- Liczba rekordów to `wc -l` minus 1: `echo $(( $(wc -l < dane.csv) - 1 ))`.
- Przykład: nagłówek i dwa rekordy dają `wc -l` równe 3 i 2 rekordy.

### Rekordy z polami wielowierszowymi

- Pole w cudzysłowach z końcem wiersza w środku sprawia, że `wc -l` liczy więcej niż rekordów.
- Dla takich plików użyj `qsv count`, które liczy rekordy CSV.

## Wiele plików i wiersz `total`

- `wc -l a.txt b.txt` wypisuje wiersz na plik i końcowy wiersz `total`.
- Sama liczba z jednego pliku: `wc -l < plik` (bez nazwy pliku).
- Przy wielu plikach do samej sumy: `cat a.txt b.txt | wc -l`.
- Z nazw plików z `find`: `find . -name '*.log' -print0 | xargs -0 cat | wc -l`.

## Opcje i ich skutki

| Wywołanie | Wynik |
|---|---|
| `wc -l plik` | liczba wierszy i nazwa pliku |
| `wc -l < plik` | sama liczba wierszy |
| `wc -w plik` | liczba słów |
| `wc -m plik` | liczba znaków |
| `wc -c plik` | liczba bajtów |
| `wc -l a b` | wiersze obu plików i `total` |

## Weryfikacja potoków licznikiem

Dobry potok ma sprawdzoną liczbę rekordów na wejściu i wyjściu:

1. Policz wejście: `wc -l < wejscie`.
2. Policz wynik: `wc -l < wynik`.
3. Wyjaśnij różnicę: deduplikacja, filtr, nagłówek.
4. Sprawdź kod wyjścia całego potoku (`set -o pipefail`).

Bez `pipefail` kod wyjścia potoku to kod ostatniego polecenia, więc `... | wc -l` zawsze kończy się sukcesem, nawet gdy poprzedni krok padł.

## Weryfikacja dzielenia i scalania plików

```
split -n l/4 -d --additional-suffix=.txt duzy.txt cz_
wc -l cz_*.txt
cat cz_*.txt | cmp - duzy.txt && echo identyczne
```

- Suma `wc -l` części równa się `wc -l duzy.txt`.
- `split -n l/3` dla 10 wierszy daje 4, 3 i 3 wiersze (sprawdzone).
- `cmp` potwierdza, że scalone części są identyczne z oryginałem.
- Plik z nagłówkiem: pomiń nagłówek (`tail -n +2`) przed podziałem i doklej go do każdej części.

## Wyniki do raportu

- Liczbę wierszy podawaj bez nazwy pliku (`wc -l < plik`), żeby dało się ją użyć w skrypcie.
- Do kontroli wielkości odpowiedzi narzędzia przed wklejeniem do kontekstu użyj `wc -c`.
- Do kontroli liczby pozycji listy użyj `wc -l`.

## Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `wc -l` o jeden mniej niż wierszy | brak `\n` w ostatnim wierszu | `awk 'END {print NR}'` |
| liczba rekordów o jeden za duża | nagłówek CSV liczony | odejmij 1 |
| więcej wierszy niż rekordów CSV | pola wielowierszowe | `qsv count` |
| `total` w wyniku | kilka plików | `wc -l < plik` albo `cat ... | wc -l` |
| limit znaków przekroczony przy polskich literach | użyto `-c` zamiast `-m` | `wc -m` |
| `wc -c` większe w pliku z Windows | dodatkowe bajty `\r` | `tr -d '\r'` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `wc` · danaco-id-0237 · plik `references/liczenie-wierszy-i-weryfikacja.md`
