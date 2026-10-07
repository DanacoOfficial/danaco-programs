---
skill: unexpand
danaco-id: danaco-id-0229
program: unexpand
plik: references/makefile-i-kod-go.md
temat: "Tabulatory w Makefile i kodzie Go: kiedy unexpand, kiedy gofmt, jak odtworzyć Makefile z wcięciami spacjami"
---

# Makefile i kod Go: wcięcia tabulatorami

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy Makefile przestał działać po edycji (wcięcia spacjami zamiast
tabulatorów), gdy kod Go ma wcięcia spacjami albo gdy wybierasz między `unexpand` a narzędziami do
formatowania kodu.

## Spis treści

1. Makefile wymaga tabulatorów
2. Odtworzenie Makefile
3. Kod Go
4. Inne pliki
5. Sprawdzanie wyniku
6. Typowe błędy

## 1. Makefile wymaga tabulatorów

Wiersze poleceń w regułach Makefile muszą zaczynać się tabulatorem. Wcięcie spacjami powoduje błąd
w rodzaju `missing separator`. Przyczyną jest zwykle edytor lub narzędzie, które zamieniło
tabulatory na spacje. `unexpand` odwraca to bez ręcznej edycji.

## 2. Odtworzenie Makefile

Przykład z rejestru programów:

```
unexpand --first-only -t 4 Makefile.spacje > Makefile
```

Postępowanie:

1. Zapisz wersję ze spacjami pod inną nazwą (`Makefile.spacje`).
2. Uruchom `unexpand --first-only -t 4 Makefile.spacje > Makefile`.
3. Sprawdź wynik: `cat -A Makefile` powinno pokazywać `^I` przed poleceniami reguł.
4. Sprawdź, że liczba wierszy jest taka sama: `wc -l Makefile.spacje Makefile`.
5. Usuń plik ze spacjami (przez `rm`), gdy nie jest już potrzebny.

Przykład wyniku dla pliku z regułą `all:` i poleceniem `echo gotowe` wciętym czterema spacjami:

```
all:$
^Iecho gotowe$
```

Dla wcięć ośmiospacjowych wystarczy `unexpand --first-only` bez `-t`.

## 3. Kod Go

Konwencja Go to wcięcia tabulatorami. Do formatowania kodu Go służą `gofmt` i `goimports`, które
poprawiają wcięcia wraz z resztą formatowania. `unexpand` jest właściwy tylko wtedy, gdy zależy
wyłącznie na zamianie wcięć, np. przed porównaniem plików, albo gdy formatera nie ma. Dla kodu Go
domyślnie używaj `gofmt`.

## 4. Inne pliki

| Plik | Wcięcia |
|---|---|
| Makefile | tabulator obowiązkowy w poleceniach reguł |
| Go | tabulator (konwencja) |
| Python, YAML, Markdown | spacje; nie zamieniaj na tabulatory |
| TSV | tabulator jako separator kolumn |

`unexpand` nie rozpoznaje składni plików. Zamienia wcięcia w całym pliku, więc nie używaj go na plikach, w
których tabulatory są niedozwolone (YAML) lub zmieniają znaczenie (Python).

## 5. Sprawdzanie wyniku

```
bash $SKILL_DIR/scripts/spacje-na-tabulatory.sh Makefile.spacje Makefile 4
```

Skrypt zamienia wcięcia (`--first-only -t KROK`), a potem wypisuje:

- `wiersze z wcięciem spacjami: <przed> -> <po>`,
- `wiersze z wcięciem tabulatorem w wyniku: <liczba>`.

Po poprawnej zamianie liczba wierszy z wcięciem spacjami spada do zera (lub do liczby wierszy z
wcięciami niebędącymi wielokrotnością kroku), a wierszy z tabulatorem przybywa. Plik wyjściowy musi
być inny niż wejściowy, inaczej skrypt kończy się kodem 1.

## 6. Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `missing separator` w `make` | polecenia reguł ze spacjami | `unexpand --first-only -t 4` |
| Makefile pusty po zamianie | zapis do pliku wejściowego (`> Makefile` przy czytaniu z `Makefile`) | czytaj z innego pliku |
| tabulatory w środku wierszy poleceń | `-t` bez `--first-only` | dodaj `--first-only` |
| wcięcia nadal spacjami | zły krok | zmierz szerokość wcięcia |
| Go nadal źle sformatowany | `unexpand` nie formatuje kodu | `gofmt` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `unexpand` · danaco-id-0229 · plik `references/makefile-i-kod-go.md`
