---
skill: stat
danaco-id: danaco-id-0342
program: stat
plik: references/czasy-i-skrypty.md
temat: "Czasy plików w skryptach: modyfikacja, dostęp, zmiana i-węzła, sekundy od epoki, wiek pliku, który plik nowszy, rozmiar do porównań"
---

# Czasy i rozmiary plików w skryptach

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy w skrypcie musisz ustalić, kiedy plik był ostatnio zmieniony, jak jest stary,
który z dwóch plików jest nowszy, czy ma oczekiwany rozmiar, albo gdy porównania czasów dają
nieoczekiwane wyniki.

## Spis treści

1. Trzy czasy pliku
2. Sekundy od epoki
3. Wiek pliku
4. Który plik nowszy
5. Rozmiar
6. Strefa czasowa
7. Czas jako dowód i jego granice
8. Typowe błędy

## 1. Trzy czasy pliku

| Czas | Sekwencje | Zmienia się, gdy |
|---|---|---|
| modyfikacji (mtime) | `%y`, `%Y` | zmieniła się zawartość pliku |
| dostępu (atime) | `%x`, `%X` | plik był czytany (zależnie od ustawień systemu plików) |
| zmiany i-węzła (ctime) | `%z`, `%Z` | zmieniły się metadane (prawa, nazwa, dowiązania) lub zawartość |

Do pytania „kiedy plik był ostatnio zmieniony” służy czas modyfikacji. Czas zmiany i-węzła nie da się
ustawić poleceniem `touch`, więc jest bardziej wiarygodny jako ślad zmiany niż mtime.

## 2. Sekundy od epoki

`%y` daje tekst w strefie lokalnej z nanosekundami (`2026-09-01 12:00:00.000000000 +0000`). Do porównań i
obliczeń używaj `%Y`, czyli liczby sekund od 1970-01-01 UTC:

```
stat -c %Y plik
```

Dwie liczby porównuje się operatorem arytmetycznym powłoki. Tekstu `%y` nie porównuj jako liczb.

## 3. Wiek pliku

```
bash $SKILL_DIR/scripts/wiek-pliku.sh plik
bash $SKILL_DIR/scripts/wiek-pliku.sh plik 3600
```

Skrypt oblicza różnicę między bieżącym czasem (`date +%s`) a `%Y` pliku i wypisuje `wiek: N s`. Z drugim
argumentem (limit w sekundach) wypisuje `młodszy niż limit ...` (kod 0) albo `starszy niż limit ...`
(kod 1). Zastosowanie: sprawdzenie, czy wynik nie jest przestarzały, czy plik blokady nie wisi zbyt długo,
czy kopia jest świeża.

## 4. Który plik nowszy

```
bash $SKILL_DIR/scripts/porownaj-czasy.sh a.txt b.txt
```

Skrypt wypisuje czasy A i B w sekundach i wiersz `nowszy: A`, `nowszy: B` albo `nowszy: oba z tym samym
czasem`. Kod wyjścia: 0, gdy A nie jest starszy od B; 1, gdy A jest starszy. W samej powłoce
`[ a -nt b ]` robi to samo dla dwóch plików.

## 5. Rozmiar

`stat -c %s plik` zwraca rozmiar logiczny w bajtach. Nie jest to zajętość na dysku: pliki rzadkie i
dowiązania twarde zmieniają wynik `du` (do zajętości służy polecenie `du`). Rozmiar zerowy może oznaczać plik pusty
albo plik, który dopiero ktoś zapisuje.

## 6. Strefa czasowa

Czas jest wyświetlany w strefie systemu (na tym serwerze UTC, odczyt `+0000`). Liczba `%Y` nie zależy od
strefy. Przy zleceniach, w których liczy się godzina, podawaj strefę jawnie w poleceniu i w raporcie.

## 7. Czas jako dowód i jego granice

Czas modyfikacji można ustawić dowolnie (`touch -d`), więc nie dowodzi, kiedy plik faktycznie powstał.
Kopiowanie bez zachowania czasów (`cp` bez `-a`) nadaje plikom bieżący czas. Do dowodu niezmienności
treści użyj sum kontrolnych (`sha256sum`), a nie czasów.

## 8. Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| porównanie czasów daje błąd składni | porównywany tekst `%y` | `%Y` |
| wiek ujemny | plik z przyszłą datą (ustawioną ręcznie) | sprawdź `touch -d`, zegar |
| kopia wygląda na „nową” | `cp` bez `-a` zmienia czasy | `cp -a` |
| atime nie zmienia się po odczycie | ustawienia systemu plików | nie polegaj na atime |
| kod 2 ze skryptu | brak pliku | sprawdź nazwę |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `stat` · danaco-id-0342 · plik `references/czasy-i-skrypty.md`
