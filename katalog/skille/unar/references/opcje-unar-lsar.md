---
skill: unar
danaco-id: danaco-id-0356
program: unar
plik: references/opcje-unar-lsar.md
temat: "Pełne opcje unar i lsar: konflikty nazw, katalog nadrzędny, archiwa zagnieżdżone, indeksy, hasła, lista w JSON"
---

# Opcje unar i lsar

## Kiedy czytać ten plik

Czytaj go, gdy rozpakowanie w skrypcie zachowuje się niespodziewanie: pliki są pomijane bez błędu, zawartość trafia o
poziom głębiej niż oczekiwano, archiwum zagnieżdżone rozpakowuje się samo, hasło zawiera znaki spoza ASCII albo trzeba
wybrać pliki po indeksie. Opcje pochodzą z `unar -h` (wersja 1.10.8) i prób na serwerze.

## Spis treści

1. Konflikty nazw
2. Katalog nadrzędny
3. Archiwa zagnieżdżone
4. Wybór plików po indeksie
5. Hasła
6. Zasoby macOS
7. Lista w JSON
8. Podsumowanie decyzyjne

## 1. Konflikty nazw

| Opcja | Zachowanie |
|---|---|
| `-f`, `--force-overwrite` | zawsze nadpisuj istniejące pliki |
| `-r`, `--force-rename` | zamiast nadpisywać, zmień nazwę nowego pliku |
| `-s`, `--force-skip` | zawsze pomijaj plik przy konflikcie |

Bez żadnej z nich `unar` pyta interaktywnie, jeśli to możliwe, a w przeciwnym razie POMIJA plik. W piaskownicy agenta
bez interakcji dodawaj `-f` jawnie, jeśli chcesz mieć pewność nadpisania; inaczej ryzykujesz ciche pominięcie pliku
bez wyraźnego błędu. W pętlach po wielu archiwach brak `-f` kończy się czekaniem na odpowiedź albo pominięciem.

## 2. Katalog nadrzędny

| Opcja | Zachowanie |
|---|---|
| `-o KATALOG` | katalog docelowy; bez niego wynik trafia do bieżącego katalogu |
| `-d`, `--force-directory` | zawsze twórz katalog nadrzędny na zawartość |
| `-D`, `--no-directory` | nigdy nie twórz katalogu nadrzędnego |

Domyślnie katalog nadrzędny (nazwany jak archiwum) powstaje tylko wtedy, gdy archiwum ma więcej niż jeden plik lub
katalog na najwyższym poziomie. Archiwum z jednym plikiem na górze rozpakuje się bez dodatkowego katalogu, chyba że
`-d` wymusi inaczej. Przy wielu elementach w korzeniu wynik ma postać `KATALOG/nazwa-archiwum/…`: uważaj na
zagnieżdżenie, a po rozpakowaniu sprawdź strukturę poleceniem `find wynik -maxdepth 2`. Opcja `-D` zostawia zawartość
bezpośrednio w `-o`.

Bez `-o` `unar` rozpakowuje do bieżącego katalogu, więc uruchamiaj go z `$TMPDIR` albo podawaj `-o "$TMPDIR/…"`,
żeby nie zaśmiecać projektu.

## 3. Archiwa zagnieżdżone

Opcja `-nr` (`--no-recursion`) wyłącza automatyczne rozpakowywanie archiwów zagnieżdżonych wewnątrz archiwum.
Domyślnie `unar` dla `.tar.gz` rozpakowuje `.gz`, a potem automatycznie także `.tar` w środku. Z `-nr` zatrzyma się na
pierwszym poziomie i zostawi wewnętrzny plik `.tar` nierozpakowany.

## 4. Wybór plików po indeksie

Opcja `-i` (`--indexes`) wskazuje pliki do rozpakowania po indeksie z numeracji `lsar`, a nie po nazwie. Przydaje się,
gdy nazwy zawierają nietypowe znaki trudne do bezpiecznego podania jako argument powłoki. Numery sprawdź w wyniku
`lsar`, zanim je użyjesz.

## 5. Hasła

| Opcja | Zachowanie |
|---|---|
| `-p HASŁO` | hasło archiwum chronionego hasłem |
| `-E`, `--password-encoding` | kodowanie znaków SAMEGO HASŁA, gdy zawiera znaki spoza ASCII, a archiwum pochodzi z systemu o innym domyślnym kodowaniu |

Hasło w wierszu poleceń trafia do listy procesów i historii powłoki. W automatyzacji przekazuj je zmienną
środowiskową albo plikiem z prawami 0600 i nie wypisuj go do logów.

## 6. Zasoby macOS

Opcja `-k` (`--forks visible|hidden|skip`) steruje obsługą zasobów typu resource fork w starych archiwach z Maców.
Wartość `skip` daje najczystszy wynik bez dodatkowych plików `._*`. Dotyczy rzadkich archiwów pochodzących ze starszego
systemu Apple.

## 7. Lista w JSON

`lsar -j archiwum` wypisuje strukturalny JSON (`lsarFormatVersion`, `lsarContents`). Dla każdego elementu są między
innymi `XADFileName` i `XADFileSize`, a także daty i metoda kompresji. Nadaje się do skryptowego audytu zawartości
archiwum przed rozpakowaniem:

```bash
lsar -j archiwum.zip | jq '.lsarContents[] | {name: .XADFileName, size: .XADFileSize}'
```

Polecenie `lsar -e list` pokazuje dostępne kodowania nazw, gdy nazwy wyglądają na uszkodzone (znaki zapytania, krzaki).
Silnik GNUstep wypisuje na standardowy błąd ostrzeżenie
`Contents of file …/Languages/Polish does not contain a dictionary`; jest nieszkodliwe, a lista i rozpakowanie są
poprawne.

## 8. Podsumowanie decyzyjne

1. `lsar archiwum` jako pierwszy krok: podgląd bez rozpakowania i sprawdzenie, czy format jest rozpoznany.
2. Gdy nazwy wyglądają na uszkodzone, `lsar -e list`, a potem `unar -e KODOWANIE` z najbardziej prawdopodobnym
   kodowaniem (Windows-1250 dla starych polskich Windows, CP852 dla DOS).
3. `unar -f -o KATALOG` z jawnym `-f`, żeby uniknąć cichego pominięcia plików przy konflikcie nazw.
4. Po rozpakowaniu porównaj liczbę plików z listą z `lsar`.
5. Gdy zawartość trafiła o poziom głębiej niż oczekiwano, sprawdź `-d` i `-D`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `unar` · danaco-id-0356 · plik `references/opcje-unar-lsar.md`
