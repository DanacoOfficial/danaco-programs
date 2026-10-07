---
skill: touch
danaco-id: danaco-id-0353
program: touch
plik: references/znaczniki-i-make.md
temat: "touch jako znacznik: pusty plik .gotowe, wymuszanie przebudowy w make, find -newer, odświeżanie czasu, pliki blokad"
---

# Pliki znaczników i make

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy tworzysz pusty plik znacznika między krokami skryptu, wymuszasz ponowne
przetworzenie pliku przez `make`, szukasz plików nowszych od znacznika albo odświeżasz czas, żeby plik
nie został uznany za nieużywany.

## Spis treści

1. Pusty plik znacznika
2. Skrypt znacznik.sh
3. Wymuszenie przebudowy w make
4. Szukanie plików nowszych od znacznika
5. Odświeżanie czasu
6. Tworzenie wielu plików
7. Typowe błędy

## 1. Pusty plik znacznika

`touch .gotowe` tworzy pusty plik, jeśli go nie ma, a jeśli jest, aktualizuje jego czas. Plik znacznika
służy jako sygnał między krokami skryptu (np. „import zakończony”) lub jako punkt odniesienia czasowy. W
skrypcie sprawdzaj obecność przez `[ -e .gotowe ]`.

## 2. Skrypt znacznik.sh

```
bash $SKILL_DIR/scripts/znacznik.sh USTAW  .gotowe
bash $SKILL_DIR/scripts/znacznik.sh SPRAWDZ .gotowe
bash $SKILL_DIR/scripts/znacznik.sh USUN   .gotowe
```

| Akcja | Działanie | Kod |
|---|---|---|
| `USTAW` | tworzy katalog nadrzędny i plik znacznika | 0 |
| `SPRAWDZ` | `znacznik istnieje: ...` albo `brak znacznika: ...` | 0 lub 1 |
| `USUN` | usuwa plik przez `rm -f` (trafia do kosza) | 0 |

Nieznana akcja kończy się kodem 2.

## 3. Wymuszenie przebudowy w make

`make` porównuje czasy modyfikacji plików źródłowych i wynikowych. Aby wymusić ponowne przetworzenie, ustaw
plikowi źródłowemu bieżący czas: `touch zrodlo.c`. Wtedy jest nowszy niż wynik i `make` go przebuduje.
Odwrotnie, `touch wynik.o` oznacza wynik jako aktualny i zablokuje przebudowę; nie rób tego bez
potrzeby. Do podejrzenia, co `make` zrobi, służy `make -n`.

## 4. Szukanie plików nowszych od znacznika

```
touch znacznik
# ... praca ...
find . -newer znacznik -type f
```

`find -newer znacznik` zwraca pliki zmienione po utworzeniu znacznika. Dobry sposób na wyłapanie, co
zmieniło polecenie lub zadanie. Dla znacznika w przeszłości: `touch -d '2026-09-01 12:00' znacznik`.

## 5. Odświeżanie czasu

`touch plik` ustawia czas modyfikacji i dostępu na bieżący. Używaj do odświeżenia czasu pliku, który ma
nie zostać uznany za stary, np. przez sprzątanie plików nieużywanych od kilku dni (katalogi tymczasowe
serwera są czyszczone po 2 dniach). Odświeżanie czasu nie dowodzi, że treść pliku jest świeża.

## 6. Tworzenie wielu plików

`touch a.txt b.txt c.txt` tworzy trzy puste pliki. Rozwinięcie nawiasów powłoki: `touch plik{1..3}.txt`.
Katalogi zakładaj przez `mkdir -p`, nie przez `touch`. Plik z treścią tworzy przekierowanie lub `cat`.

## 7. Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `make` nie przebudowuje | wynik nowszy niż źródło | `touch zrodlo` |
| `make` przebudowuje wszystko | źródła mają świeży czas po kopiowaniu | `cp -a` zachowuje czasy |
| znacznik w nieistniejącym katalogu nie powstaje | brak katalogu | `mkdir -p` (robi to skrypt) |
| `find -newer` zwraca zbyt wiele | znacznik za stary | znacznik tuż przed pracą |
| plik znika po sprzątaniu | czas starszy niż limit | odśwież `touch` i przenieś wynik do projektu |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `touch` · danaco-id-0353 · plik `references/znaczniki-i-make.md`
