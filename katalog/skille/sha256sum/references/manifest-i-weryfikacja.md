---
skill: sha256sum
danaco-id: danaco-id-0338
program: sha256sum
plik: references/manifest-i-weryfikacja.md
temat: "Manifest sum SHA-256: tworzenie, ścieżki względne, weryfikacja z -c, nazwy ze spacjami, kody wyjścia, porównanie kopii"
---

# Manifest sum SHA-256 i jego weryfikacja

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy tworzysz listę sum kontrolnych wyników zadania, sprawdzasz kopię po przeniesieniu,
musisz udowodnić, że pliki się nie zmieniły, albo `sha256sum -c` zgłasza brakujące pliki lub niezgodności.

## Spis treści

1. Co liczy sha256sum
2. Tworzenie manifestu
3. Ścieżki w manifeście są względne
4. Weryfikacja
5. Kody wyjścia i komunikaty
6. Nazwy ze znakami specjalnymi
7. Porównanie dwóch katalogów
8. Czego suma nie dowodzi
9. Typowe błędy

## 1. Co liczy sha256sum

`sha256sum` liczy skrót SHA-256 zawartości pliku (nie nazwy, nie praw, nie czasów). Wiersz wyniku ma postać
`<64 znaki szesnastkowe>  <nazwa pliku>` (dwie spacje przed nazwą). Wzorzec do sprawdzenia, że program działa:

```
echo -n abc | sha256sum
ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad  -
```

Dla pustego wejścia skrót to `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`.

## 2. Tworzenie manifestu

```
cd wyniki && find . -type f -print0 | sort -z | xargs -0 sha256sum -- > ../SUMY.sha256
```

Zasady: `-print0` i `xargs -0` chronią przed nazwami ze spacjami, `sort -z` daje powtarzalną kolejność, a
`--` przed nazwami chroni przed nazwami zaczynającymi się od `-`. Manifest zapisuj poza liczonym
katalogiem, inaczej sam znajdzie się na liście. Skrypt paczki:

```
bash $SKILL_DIR/scripts/zrob-manifest.sh wyniki SUMY.sha256
```

Odmawia zapisu manifestu wewnątrz katalogu (kod 1) i wypisuje liczbę plików.

## 3. Ścieżki w manifeście są względne

Ścieżki w pliku sum są względne wobec katalogu, w którym je policzono. `sha256sum -c` uruchamiaj w tym samym
katalogu (albo przejdź do niego, jak robi `sprawdz-manifest.sh`). Z innego katalogu każdy plik zostanie
zgłoszony jako nieznaleziony. Gdy chcesz mieć manifest odporny na przenosiny katalogu, licz go z `.` jako
korzenia (jak w przykładzie powyżej).

## 4. Weryfikacja

```
sha256sum -c --quiet ../SUMY.sha256
echo "kod=$?"
```

Opcja `--quiet` wypisuje tylko niezgodne pliki. Bez niej każdy plik daje wiersz `nazwa: OK`. Przykład z
pojedynczym plikiem: `sha256sum a/sub/l.txt > S`, potem `sha256sum -c S` wypisuje `a/sub/l.txt: OK` i kończy
się kodem 0. Skrypt paczki:

```
bash $SKILL_DIR/scripts/sprawdz-manifest.sh wyniki SUMY.sha256
```

Wypisuje niezgodne pliki oraz wiersz `wynik: wszystkie sumy zgodne` (kod 0) albo
`wynik: są niezgodne lub brakujące pliki` (kod 1; kod 2, gdy manifestu nie da się odczytać).

## 5. Kody wyjścia i komunikaty

| Sytuacja | Komunikat | Kod |
|---|---|---|
| wszystko zgodne | `nazwa: OK` (bez `--quiet`) | 0 |
| zmieniona treść pliku | `1.txt: FAILED`, `WARNING: 1 computed checksum did NOT match` | 1 |
| brak pliku z listy | informacja o nieotwartym pliku | 1 |
| brak pliku z listy i `--ignore-missing` | brakujące pliki pomijane | 0, jeśli reszta zgodna |

`--ignore-missing` jest potrzebne, gdy plik sum pochodzi z cudzego wydania i zawiera nazwy plików, których
nie pobrano (zob. `references/pobrane-wydania.md`).

## 6. Nazwy ze znakami specjalnymi

Nazwy ze spacjami i znakami specjalnymi są obsługiwane poprawnie: `sha256sum` zapisuje je z ucieczką, a
`-c` je odczytuje. Zmierzone na pliku `z spacją.txt`. Zawsze podawaj nazwy w cudzysłowach lub przez
`-print0`, a przed nazwami zaczynającymi się od `-` dawaj `--`.

## 7. Porównanie dwóch katalogów

```
bash $SKILL_DIR/scripts/porownaj-kopie.sh zrodlo kopia
```

Skrypt liczy sumy w obu katalogach, porównuje listy i wypisuje różnice (pliki obecne tylko po jednej stronie
oraz pliki o różnej treści). Wynik `kopia identyczna: N plików` i kod 0 oznaczają zgodność treści.

## 8. Czego suma nie dowodzi

- Suma nie obejmuje praw, właściciela, czasów ani dowiązań; to osobne atrybuty (`stat`).
- Suma z tego samego miejsca co plik nie dowodzi autentyczności: kto podmieni plik, podmieni też sumę.
  Autentyczność wymaga sumy z niezależnego źródła (strona wydawcy, podpis).
- Zgodność sumy z innym algorytmem (MD5, BLAKE3) sprawdzaj tym algorytmem, który publikuje źródło.

## 9. Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| wszystkie pliki „nie znaleziono” | `-c` uruchomiony w innym katalogu | przejdź do katalogu manifestu |
| manifest zawiera sam siebie | zapis w liczonym katalogu | manifest poza katalogiem |
| zgłoszone braki, których nie pobrano | cudzy plik sum z wieloma nazwami | `--ignore-missing` |
| inna kolejność wierszy niż poprzednio | brak sortowania | `sort -z` przed `xargs` |
| błąd na nazwie z `-` na początku | brak `--` | `sha256sum -- plik` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `sha256sum` · danaco-id-0338 · plik `references/manifest-i-weryfikacja.md`
