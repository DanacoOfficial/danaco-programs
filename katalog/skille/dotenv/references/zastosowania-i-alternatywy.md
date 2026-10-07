---
skill: dotenv
danaco-id: danaco-id-0694
program: dotenv
plik: references/zastosowania-i-alternatywy.md
temat: "Typowe zastosowania dotenv, kontrola kompletności kluczy, wybór między dotenv, direnv, sops i mise"
---

# Zastosowania dotenv i alternatywy

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy wybierasz narzędzie do zarządzania zmiennymi środowiskowymi, budujesz skrypt wokół plików
`.env` albo sprawdzasz, czy plik roboczy ma komplet wymaganych kluczy.

## Spis treści

1. Typowe zastosowania
2. Kontrola kompletności kluczy
3. Wybór narzędzia
4. Wzorce użycia w skryptach
5. Raport z użycia
6. Typowe błędy

## 1. Typowe zastosowania

| Zadanie | Zapis |
|---|---|
| uruchomić program ze zmiennymi z pliku | `dotenv -f .env.produkcja run python3 app.py` |
| odczytać jeden klucz | `dotenv -f .env get KLUCZ` (wartość trafia na ekran) |
| dopisać albo zmienić klucz | `dotenv -f .env set KLUCZ wartość` |
| usunąć klucz | `dotenv -f .env unset KLUCZ` |
| zobaczyć nazwy kluczy bez wartości | `bash $SKILL_DIR/scripts/klucze-env.sh .env` |
| sprawdzić, czy brakuje kluczy | `bash $SKILL_DIR/scripts/porownaj-klucze.sh .env.wzor .env` |

## 2. Kontrola kompletności kluczy

Dobrą praktyką jest plik wzorcowy z samymi nazwami kluczy (bez wartości) i plik roboczy z wartościami. Skrypt
`porownaj-klucze.sh` porównuje je i wypisuje wiersze `brakuje: KLUCZ` oraz `nadmiarowy: KLUCZ`. Kod wyjścia 0 oznacza
komplet, a 1 brak co najmniej jednego klucza. Dzięki temu kontrola nadaje się do skryptów wdrożeniowych bez
ujawniania wartości.

## 3. Wybór narzędzia

| Potrzeba | Narzędzie |
|---|---|
| uruchomić jednorazowo program ze zmiennymi z pliku | `dotenv run` |
| zmieniać wpisy pliku `.env` ze skryptu | `dotenv set`, `dotenv unset` |
| ładować zmienne automatycznie po wejściu do katalogu | `direnv` |
| trzymać sekrety zaszyfrowane w repozytorium | `sops` |
| zarządzać wersjami narzędzi wraz ze zmiennymi projektu | `mise` |

Polecenie `dotenv` nie szyfruje niczego i nie ładuje zmiennych automatycznie; robi dokładnie to, co wskazano
podpoleceniem.

## 4. Wzorce użycia w skryptach

1. Plik wskazuj zawsze jawnie opcją `-f`, aby skrypt nie zależał od bieżącego katalogu.
2. Przed `run` sprawdź komplet kluczy skryptem `porownaj-klucze.sh`.
3. Do ustawienia wartości próbnej w testach używaj nieszkodliwych danych, nigdy prawdziwych sekretów.
4. Przy ładowaniu z Pythona ustal jawnie `override`, aby reguła pierwszeństwa była widoczna w kodzie.
5. Wynik poleceń `list` i `get` traktuj jak dane poufne.

## 5. Raport z użycia

Raport wymienia: plik `.env` (ścieżka), wykonane podpolecenia, informację, czy wartości zostały wypisane na ekran,
wynik kontroli kompletności kluczy oraz przyjętą regułę nadpisywania. Wartości sekretów w raporcie nie występują.

## 6. Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| skrypt działa tylko z jednego katalogu | domyślny `.env` | `-f` ze ścieżką |
| brakuje klucza w produkcji | brak kontroli | `porownaj-klucze.sh` przed `run` |
| zmienna ma wartość spoza pliku | nadpisywanie | zob. plik o nadpisywaniu |
| próba użycia `dotenv` do szyfrowania | błędne narzędzie | `sops` |
| automatyczne ładowanie nie działa | to zadanie `direnv` | `direnv` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `dotenv` · danaco-id-0694 · plik `references/zastosowania-i-alternatywy.md`
