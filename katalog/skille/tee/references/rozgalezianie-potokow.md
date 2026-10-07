---
skill: tee
danaco-id: danaco-id-0224
program: tee
plik: references/rozgalezianie-potokow.md
temat: "Rozgałęzianie potoku przez tee: pliki pośrednie, kilka plików naraz, przekazywanie dalej, kontrola kompletności"
---

# Rozgałęzianie potoków przez tee

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy w środku potoku chcesz zapisać wynik pośredni do pliku, nie przerywając
przetwarzania, gdy ten sam strumień ma trafić do kilku plików albo gdy sprawdzasz, czy `tee` niczego
nie zgubił.

## Spis treści

1. Plik pośredni w środku potoku
2. Kilka plików naraz
3. Strumień dalej i do pliku z kontrolą liczby wierszy
4. Podgląd bez zapisu
5. Czego tee nie robi
6. Uwagi o uprawnieniach i miejscu
7. Typowe błędy

## 1. Plik pośredni w środku potoku

Wynik pośredni zapisany w trakcie przetwarzania ułatwia diagnozę: widać, co poszło do dalszych
kroków.

```
printf '1\n2\n3\n' | tee posredni.txt | sort -r | head -1
wc -l < posredni.txt
```

Pierwsze polecenie wypisuje `3` (największy po sortowaniu malejącym), a `posredni.txt` zawiera
wszystkie trzy wiersze, bo `tee` zapisuje całe wejście, zanim `head` zamknie dalszy potok. W praktyce
uważaj na kolejność: gdy dalszy odbiorca zamyka potok wcześniej, `tee` może nie dostać całego wejścia
(zob. `references/kody-wyjscia-i-pipefail.md`).

## 2. Kilka plików naraz

`tee` przyjmuje wiele argumentów i zapisuje to samo wejście do każdego z nich:

```
echo x | tee a.txt b.txt > /dev/null
```

Oba pliki dostają ten sam zapis. Opcja `-a` dotyczy wszystkich wskazanych plików.

## 3. Strumień dalej i do pliku z kontrolą liczby wierszy

Po rozgałęzieniu porównaj liczby wierszy, żeby upewnić się, że nic nie zginęło:

```
polecenie | tee wynik.txt | wc -l
wc -l < wynik.txt
```

Obie liczby powinny być równe. Różnica oznacza, że potok został uciety (kod 141) albo wystąpił błąd
zapisu (brak miejsca, brak uprawnień).

## 4. Podgląd bez zapisu

Do samego podglądu pliku bez zapisu `tee` nie jest potrzebne. Wskazanie `/dev/null` jako pliku
(`tee /dev/null`) przekazuje strumień dalej bez zapisu; tego wzorca używa test działania programu:

```
echo abc | tee /dev/null | grep -qx abc && echo ok
```

## 5. Czego tee nie robi

- Nie przechwytuje standardowego błędu polecenia (potrzebne `2>&1` przed potokiem).
- Nie zapisuje kodu wyjścia polecenia; kod potoku trzeba odczytać z `pipefail` albo `PIPESTATUS`.
- Nie dzieli strumienia na dwa niezależne tory przetwarzania; ten sam strumień idzie do pliku i dalej.
- Nie rotuje logów ani nie ogranicza ich rozmiaru.
- Nie zastępuje `script` przy nagrywaniu całej sesji terminala.

## 6. Uwagi o uprawnieniach i miejscu

- Zapisuj w katalogu projektu lub w `$TMPDIR`. Katalog domowy konta jest zamknięty do zapisu.
- Brak uprawnień do pliku lub katalogu kończy się komunikatem o odmowie dostępu; zawsze sprawdź
  kod wyjścia potoku i obecność zapisanego pliku.
- Pliki pośrednie po pracy usuń przez `rm`.

## 7. Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| plik pośredni jest krótszy niż wejście | odbiorca za `tee` zamknął potok | usuń `head` za `tee` albo zapisz przed nim całość |
| różne liczby wierszy w pliku i dalej w potoku | uciety potok lub błąd zapisu | `pipefail`, kod wyjścia, miejsce na dysku |
| pliki mają stare dane | brak `-a` albo odwrotnie, niechciane `-a` | świadomy wybór nadpisania lub dopisywania |
| błąd odmowy dostępu przy zapisie | katalog tylko do odczytu | katalog projektu lub `$TMPDIR` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `tee` · danaco-id-0224 · plik `references/rozgalezianie-potokow.md`
