---
skill: spacy
danaco-id: danaco-id-0454
program: spacy
plik: references/podpolecenia-spacy.md
temat: "Podpolecenia polecenia spacy (info, validate, download, apply, assemble, convert, train, evaluate, package, pretrain, init, debug, benchmark, project), zakres i bezpieczne użycie"
---

# Podpolecenia polecenia spacy

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy szukasz podpolecenia `spacy` do konkretnego zadania (informacje, konfiguracja, trening,
ocena, pakowanie), gdy wybierasz między `spacy` a `python-nlp-pl` albo gdy nie wiesz, które podpolecenia są
bezpieczne w tym środowisku.

## Spis treści

1. Czym jest polecenie spacy
2. Lista podpoleceń
3. Podpolecenia sprawdzone
4. Podpolecenia, których nie uruchamiaj
5. Wybór między spacy a python-nlp-pl
6. Ostrzeżenie przy starcie
7. Typowe błędy

## 1. Czym jest polecenie spacy

Polecenie `spacy` (wersja 3.8.16) to interfejs wiersza poleceń biblioteki spaCy do treningu, oceny, pakowania i
walidacji potoków NLP. Pochodzi ze środowiska głosu (`/danaco-nexus/danaco-programs/dzwiek/glos/srodowisko`, Kokoro) i ma
zainstalowany tylko angielski model `en_core_web_sm` (3.8.0). Polski model `pl_core_news_lg` jest w środowisku
`python-nlp-pl`.

## 2. Lista podpoleceń

| Podpolecenie | Zadanie |
|---|---|
| `info` | wersja spaCy i zainstalowane potoki |
| `validate` | kontrola zainstalowanych potoków |
| `download` | pobranie modelu |
| `apply` | zastosowanie potoku do danych |
| `assemble` | złożenie potoku z konfiguracji |
| `convert` | zamiana formatów danych (na przykład CoNLL-U i JSON) na `.spacy` |
| `train` | trening potoku |
| `evaluate` | ocena potoku na danych |
| `package` | zapakowanie potoku |
| `pretrain` | wstępny trening reprezentacji |
| `init` | tworzenie konfiguracji i innych zasobów |
| `debug` | diagnostyka konfiguracji i danych |
| `benchmark` | pomiary szybkości |
| `project` | projekty opisane w pliku konfiguracyjnym |

## 3. Podpolecenia sprawdzone

| Wywołanie | Wynik |
|---|---|
| `spacy info` | spaCy 3.8.16, potok `en_core_web_sm` (3.8.0), lokalizacja w `/danaco-nexus/danaco-programs/dzwiek/glos/srodowisko` |
| `spacy init config config.cfg --lang pl --pipeline ner` | plik konfiguracji treningu dla języka polskiego i komponentu NER |
| `spacy train config.cfg --paths.train train.spacy --paths.dev dev.spacy -o model` | trening modelu z danych `.spacy` do katalogu `model` |

Dane treningowe przyjmowane są w formacie `.spacy` (DocBin). Pliki CoNLL-U i JSON przekształć wcześniej poleceniem
`spacy convert`. Plik `.spacy` z własnych przykładów NER tworzy skrypt paczki `scripts/utworz-docbin.py`.

## 4. Podpolecenia, których nie uruchamiaj

| Podpolecenie | Powód |
|---|---|
| `spacy download` | pobiera modele z sieci i zmienia środowisko głosu, co psuje lektora |
| instalacja pakietów w tym środowisku | zmienia środowisko głosu |
| `spacy validate` | zachowanie bez sieci nie zostało potwierdzone; do kontroli potoków użyj `spacy info` |

## 5. Wybór między spacy a python-nlp-pl

| Zadanie | Narzędzie |
|---|---|
| analiza polskiego tekstu: lematy, części mowy, encje | `python-nlp-pl` |
| trening własnego modelu, konfiguracja, pakowanie | `spacy` |
| polecenia spaCy z polskim modelem | `python-nlp-pl -m spacy ...` |

Polecenie `spacy` bez nakładki `python-nlp-pl` zna tylko angielski model, więc nie nadaje się do analizy polskiego
tekstu.

## 6. Ostrzeżenie przy starcie

Na starcie pojawia się ostrzeżenie o przestarzałym `torch.jit.script`. Jest nieszkodliwe i nie wpływa na wynik.
Trening na procesorze bywa wolny; dane i wyniki zapisuj w katalogu projektu.

## 7. Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| brak polskiego modelu | polecenie `spacy` zna tylko `en_core_web_sm` | `python-nlp-pl -m spacy ...` |
| próba `spacy download` | chęć dodania modelu | nie uruchamiaj; model polski jest w `python-nlp-pl` |
| błąd danych treningowych | format inny niż `.spacy` | `spacy convert` albo `utworz-docbin.py` |
| wolny trening | procesor | mniejsze dane lub cierpliwość |
| zapis modelu do katalogu domowego | brak zapisu | katalog projektu |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `spacy` · danaco-id-0454 · plik `references/podpolecenia-spacy.md`
