---
skill: diff
danaco-id: danaco-id-0689
program: diff
plik: references/patches-and-directories.md
temat: "Porównywanie katalogów (-r, -N, -x, -q), tworzenie, sprawdzanie, stosowanie i cofanie łatek przez patch i git apply"
---

# Katalogi i łatki

## Kiedy czytać ten plik

Czytaj go, gdy trzeba porównać dwa drzewa katalogów, przygotować łatkę z dwóch wersji projektu, zastosować łatkę od
kogoś, cofnąć ją albo sprawdzić, czy zadziała, zanim cokolwiek zmienisz. Przykłady zakładają dwa katalogi:
`stary` i `nowy`.

## Spis treści

1. Porównanie katalogów
2. Nowe i usunięte pliki: opcja -N
3. Wykluczenia
4. Tworzenie łatki
5. Prefiks ścieżki i opcja -p
6. Sprawdzenie i zastosowanie łatki
7. Cofnięcie łatki
8. Łatka z git apply
9. Pliki binarne i dowiązania

## 1. Porównanie katalogów

Opcja `-r` porównuje katalogi rekurencyjnie. Bez `-N` plik obecny tylko po jednej stronie jest zgłaszany jako
`Only in KATALOG: nazwa`, a pliki różniące się treścią jako zwykłe różnice. Opcja `-q` skraca wynik do jednego
wiersza na plik: `Files stary/a and nowy/a differ`. Dla szybkiej odpowiedzi „czy te dwa drzewa są identyczne”
wystarczy `diff -rq stary nowy` i kod wyjścia 0. Komunikaty w locale polskim są tłumaczone, więc w skryptach czytaj
je w `LC_ALL=C` (skrypt `scripts/raport-roznic.sh` robi to i zlicza wiersze).

## 2. Nowe i usunięte pliki: opcja -N

Opcja `-N` (`--new-file`) traktuje brakujący plik jako pusty. Dzięki niej plik dodany w `nowy` pojawia się w łatce
jako całkowicie nowy, a plik usunięty jako cały usunięty. Bez `-N` łatka jest niepełna: nowe pliki nie trafiają do
niej wcale, a `diff -r` pisze tylko „Only in …”. To najczęstszy błąd przy ręcznym robieniu łatek z dwóch katalogów.

## 3. Wykluczenia

| Opcja | Znaczenie |
|---|---|
| `-x WZORZEC` | pomija pliki i katalogi pasujące do wzorca, na przykład `-x '*.log' -x node_modules` |
| `-X PLIK` | wzorce do pominięcia czytane z pliku, po jednym w wierszu |
| `-I RE` | ignoruje różnice, w których wszystkie zmienione wiersze pasują do wyrażenia regularnego |

Wzorzec `-x` bierze nazwę pliku, a nie ścieżkę, i podaje się go w apostrofach, żeby powłoka go nie rozwinęła. Wyklucz
katalogi generowane (`.git`, `node_modules`, `__pycache__`, `build`) przed zrobieniem łatki.

## 4. Tworzenie łatki

```bash
diff -ruN stary nowy > zmiany.patch
```

Kod wyjścia 1 oznacza, że różnice istnieją, i w tym przypadku jest zwykłym sukcesem. W skrypcie z `set -e` dopisz
`|| true` albo sprawdzaj kod jawnie (2 oznacza błąd). Skrypt `scripts/zrob-latke.sh` robi całość: tworzy łatkę z
wykluczeniami, stosuje ją na kopii katalogu `stary` i porównuje wynik z `nowy`, co dowodzi, że łatka jest kompletna.

W nagłówkach łatki są czasy modyfikacji plików, więc dwie łatki z tej samej zmiany różnią się datami. Dla łatki
powtarzalnej, na przykład przechowywanej w repozytorium, użyj `--label` dla każdego pliku albo przetwórz nagłówki.

## 5. Prefiks ścieżki i opcja -p

W łatce z `diff -ruN stary nowy` ścieżki mają postać `stary/src/a.conf` i `nowy/src/a.conf`. Przy stosowaniu łatki
`patch` musi zdjąć pierwszy człon, `stary/`, co robi opcja `-p1`. Zasada: `-pN` usuwa N pierwszych członów ścieżki.

| Łatka | Polecenie w katalogu docelowym |
|---|---|
| ścieżki `stary/src/a.conf` | `patch -p1 < zmiany.patch` w katalogu odpowiadającym `stary` |
| ścieżki `a/src/a.conf` (git) | `patch -p1 < zmiany.patch` |
| ścieżki bez prefiksu | `patch -p0 < zmiany.patch` |

Zła wartość `-p` daje komunikat „can't find file to patch” albo łata nie ten plik. Zaczynaj od `--dry-run` (sekcja 6).

## 6. Sprawdzenie i zastosowanie łatki

```bash
patch -p1 --dry-run < zmiany.patch
patch -p1 < zmiany.patch
```

Pierwsze polecenie niczego nie zmienia i pokazuje, czy łatka pasuje. Drugie ją stosuje. Po zastosowaniu sprawdź, że
katalog jest identyczny z docelowym: `diff -rq stary nowy` powinien zwrócić kod 0. Gdy łatka stosuje się częściowo,
`patch` zostawia pliki `.rej` z odrzuconymi blokami i ewentualnie `.orig` z kopią; przejrzyj je ręcznie.

## 7. Cofnięcie łatki

Opcja `-R` odwraca łatkę: `patch -p1 -R < zmiany.patch`. Użyj jej na tym samym katalogu, na którym łatkę
zastosowano, i najpierw sprawdź `--dry-run`. Do cofania własnych zmian lepsza jest kopia zapasowa albo `git`; `-R`
ratuje sytuację, gdy łatka jest jedynym zapisem zmiany.

## 8. Łatka z git apply

Łatkę unified przyjmuje także `git apply`: `git apply --check zmiany.patch` sprawdza, czy pasuje, a
`git apply zmiany.patch` ją stosuje. Zalety: operacja jest atomowa (albo wszystko, albo nic), a przy zmianach
wewnątrz repozytorium nie zostawia plików `.rej`. Porównanie w repozytorium robi jednak `git diff`, a nie `diff`.

## 9. Pliki binarne i dowiązania

- Plik binarny w trybie normalnym jest zgłaszany jako `Binary files a and b differ` (w locale C). Opcja `-a`
  wymusza traktowanie jako tekst. Zmiany w plikach binarnych nie trafiają do łatki unified.
- Zmiany praw dostępu i właściciela nie są widoczne w `diff`; łatka ich nie przenosi.
- Dowiązania symboliczne `diff` domyślnie śledzi przy porównaniu katalogów; opcja `--no-dereference` porównuje
  dowiązania jako takie.
- Do porównania dwóch plików binarnych bajt po bajcie użyj `cmp`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `diff` · danaco-id-0689 · plik `references/patches-and-directories.md`
