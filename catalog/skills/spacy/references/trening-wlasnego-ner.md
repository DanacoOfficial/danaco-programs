---
skill: spacy
danaco-id: danaco-id-0454
program: spacy
plik: references/trening-wlasnego-ner.md
temat: "Trening własnego modelu NER w spaCy: przykłady w JSON, plik DocBin, konfiguracja, trening, ocena, miejsca zapisu"
---

# Trening własnego modelu NER w spaCy

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy masz przykłady zdań z oznaczonymi encjami i chcesz z nich wytrenować własny model NER
poleceniem `spacy`, albo gdy potrzebujesz zamienić przykłady na format `.spacy`.

## Spis treści

1. Przebieg w czterech krokach
2. Format przykładów JSON
3. Tworzenie pliku .spacy
4. Konfiguracja
5. Trening
6. Zasady dla danych
7. Miejsca zapisu
8. Typowe błędy

## 1. Przebieg w czterech krokach

1. Przygotuj przykłady w pliku JSON (tekst i zakresy encji).
2. Zamień je na pliki `.spacy`: treningowy i rozwojowy (`scripts/utworz-docbin.py`).
3. Utwórz konfigurację (`scripts/przygotuj-konfiguracje.sh` albo `spacy init config`).
4. Uruchom trening (`scripts/trenuj-model.sh` albo `spacy train`).

Krok 2 wymaga interpretera ze spaCy: uruchamiaj skrypt przez `python-nlp-pl`, który ma bibliotekę spaCy 3.8.16.

## 2. Format przykładów JSON

Plik zawiera listę obiektów z polami `tekst` oraz `encje`. Każda encja to trójka: początek, koniec (indeksy znaków,
koniec wyłączny) i etykieta:

```
[
  {"tekst": "Jan Kowalski pracuje w Orlenie.", "encje": [[0, 12, "osoba"], [23, 30, "firma"]]},
  {"tekst": "Anna mieszka w Płocku.", "encje": [[0, 4, "osoba"], [15, 21, "miasto"]]}
]
```

Zakresy muszą pokrywać się z granicami tokenów. Skrypt zgłasza błąd, gdy zakres tego nie spełnia, wraz z tekstem
przykładu.

## 3. Tworzenie pliku .spacy

```
python-nlp-pl $SKILL_DIR/scripts/utworz-docbin.py dane.json train.spacy
```

Skrypt tworzy pusty potok dla języka (`--jezyk`, domyślnie `pl`), buduje dokumenty z encjami i zapisuje je jako
DocBin. Wypisuje `zapisano train.spacy (N dokumentów)`. Dla zbioru rozwojowego powtórz polecenie na osobnym pliku
przykładów.

## 4. Konfiguracja

```
bash $SKILL_DIR/scripts/przygotuj-konfiguracje.sh config.cfg pl ner
```

Skrypt wywołuje `spacy init config config.cfg --lang pl --pipeline ner` i nie nadpisuje istniejącego pliku.

## 5. Trening

```
bash $SKILL_DIR/scripts/trenuj-model.sh config.cfg train.spacy dev.spacy model
```

Skrypt sprawdza obecność plików, odmawia nadpisania istniejącego katalogu modelu i uruchamia
`spacy train config.cfg --paths.train train.spacy --paths.dev dev.spacy -o model`. Trening na procesorze bywa wolny,
więc planuj czas.

## 6. Zasady dla danych

1. Zbiór rozwojowy musi być osobny od treningowego.
2. Etykiety mają być spójne w całym zbiorze.
3. Zakresy encji sprawdzaj na tokenizacji języka docelowego.
4. Pliki w formatach CoNLL-U i JSON przekształcaj `spacy convert`.
5. Nie używaj danych poufnych bez zgody właściciela i nie kopiuj ich poza katalog projektu.

## 7. Miejsca zapisu

| Rzecz | Miejsce |
|---|---|
| przykłady JSON, pliki `.spacy`, konfiguracja | katalog projektu |
| katalog modelu | katalog projektu |
| pliki tymczasowe | `$TMPDIR` |

Nie zapisuj niczego w katalogu domowym ani w `/danaco-nexus/danaco-programs`, a środowiska głosu nie zmieniaj.

## 8. Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| błąd zakresu w `utworz-docbin.py` | zakres nie pokrywa się z tokenami | popraw indeksy |
| `spacy train` odmawia pracy | brak plików `.spacy` | utwórz je skryptem |
| katalog modelu już istnieje | ochrona przed nadpisaniem | wybierz nową nazwę |
| brak biblioteki w skrypcie | zwykły `python3` | `python-nlp-pl` |
| bardzo długi trening | procesor | mniejszy zbiór na próbę |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `spacy` · danaco-id-0454 · plik `references/trening-wlasnego-ner.md`
