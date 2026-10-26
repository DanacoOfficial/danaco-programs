---
skill: pygmentize
danaco-id: danaco-id-0828
program: pygmentize
plik: references/rozpoznawanie-jezyka.md
temat: "Wybór języka w pygmentize: opcja -l, zgadywanie -g, rozpoznanie z nazwy -N i z treści -C, wejście ze standardowego wejścia"
---

# Rozpoznawanie języka w pygmentize

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy kolorowanie wychodzi bez kolorów, gdy kod pochodzi ze standardowego wejścia, gdy plik nie ma
rozszerzenia albo gdy musisz ustalić, jaki język rozpoznaje `pygmentize`.

## Spis treści

1. Skąd pygmentize bierze język
2. Opcja -l
3. Opcja -g
4. Opcje -N i -C
5. Skrypt rozpoznaj-jezyk.sh
6. Lista dostępnych lekserów
7. Procedura wyboru języka
8. Przykłady
9. Typowe błędy

## 1. Skąd pygmentize bierze język

Bez opcji `-l` polecenie zgaduje język tylko z rozszerzenia pliku. Dla kodu ze standardowego wejścia rozszerzenia
nie ma, więc język trzeba podać jawnie (`-l`) albo poprosić o zgadywanie z treści (`-g`).

## 2. Opcja -l

`-l NAZWA` ustawia leksera, na przykład `-l python`. To najpewniejszy sposób i zalecany w skryptach i potokach:

```
echo 'x = 1' | pygmentize -l python -f html
```

## 3. Opcja -g

`-g` zgaduje język z treści. Wynik bywa nietrafiony dla krótkich fragmentów, bo treści jest za mało do rozstrzygnięcia.
Dla ważnych wyników podawaj `-l`.

## 4. Opcje -N i -C

| Opcja | Co robi | Wynik w pomiarze |
|---|---|---|
| `-N NAZWA_PLIKU` | wypisuje nazwę leksera dobranego z nazwy pliku | dla `przyklad.py` `python`; dla pliku bez rozszerzenia `text` |
| `-C` | wypisuje nazwę leksera dobranego z treści | dla nietypowego tekstu np. `scdoc` |

Wynik `text` z `-N` oznacza, że nazwa pliku nie wskazuje języka. Wynik `-C` dla krótkiego tekstu bywa przypadkowy,
więc traktuj go jako podpowiedź, nie jako rozstrzygnięcie.

## 5. Skrypt rozpoznaj-jezyk.sh

```
bash $SKILL_DIR/scripts/rozpoznaj-jezyk.sh PLIK
```

Skrypt wypisuje dwa wiersze, `z nazwy: ...` oraz `z treści: ...`, a gdy nazwa nie wskazuje języka, dodaje
ostrzeżenie z zaleceniem użycia `-l`. Pliku nie zmienia.

## 6. Lista dostępnych lekserów

`pygmentize -L lexers` wypisuje wszystkie leksery z krótkimi opisami (ponad 600 języków). Do znalezienia jednego
języka połącz z `grep`, na przykład `pygmentize -L lexers | grep -i python`.

## 7. Procedura wyboru języka

1. Jeśli kod jest w pliku z typowym rozszerzeniem, wystarczy nazwa pliku jako argument; polecenie dobierze leksera
   samo.
2. Jeśli kod płynie ze standardowego wejścia, podaj `-l JĘZYK`.
3. Jeśli nie znasz języka, uruchom `rozpoznaj-jezyk.sh` na pliku i potraktuj wynik jako podpowiedź.
4. Jeśli wynik `-N` to `text`, a plik ma znany język, podaj `-l` jawnie.
5. Jeśli nazwa leksera jest nieznana, sprawdź ją w liście `pygmentize -L lexers`.
6. Zapisz w raporcie, jaki język przyjęto i skąd (opcja jawna, rozszerzenie, zgadywanie).

## 8. Przykłady

| Sytuacja | Zapis |
|---|---|
| plik z rozszerzeniem | `pygmentize -f html przyklad.py` |
| kod z potoku | `cat przyklad.py \| pygmentize -l python -f html` |
| plik bez rozszerzenia | `pygmentize -l python -f html skrypt` |
| sprawdzenie dopasowania do nazwy | `pygmentize -N przyklad.py` |
| sprawdzenie dopasowania do treści | `pygmentize -C < przyklad.py` |

W trzecim przykładzie jawne `-l` jest konieczne, bo nazwa pliku nie wskazuje języka i `-N` zwróciłoby `text`.

## 9. Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| brak kolorów dla kodu ze stdin | brak `-l` | `-l JĘZYK` |
| zły język przy `-g` | za mało treści | `-l JĘZYK` |
| `-N` zwraca `text` | plik bez rozszerzenia | `-l JĘZYK` |
| nieznany lekser | literówka w nazwie | `pygmentize -L lexers` |
| `-C` daje dziwną nazwę | krótki tekst | podaj `-l` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pygmentize` · danaco-id-0828 · plik `references/rozpoznawanie-jezyka.md`
