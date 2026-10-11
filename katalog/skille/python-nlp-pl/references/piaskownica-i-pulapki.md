---
skill: python-nlp-pl
danaco-id: danaco-id-0440
program: python-nlp-pl
plik: references/piaskownica-i-pulapki.md
temat: "Zachowanie bibliotek NLP w piaskownicy zadania: Stanza i download_method, textstat i NLTK_DATA, BERTopic i stop-słowa, spaCy i komponent parser, sentence-transformers"
---

# Piaskownica i pułapki środowiska python-nlp-pl

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy skrypt NLP kończy się błędem uprawnień (`PermissionError`), błędem `LookupError` dla
`cmudict`, błędem `E030` w spaCy, wisi przy pierwszym uruchomieniu BERTopic albo gdy musisz sprawdzić, które
biblioteki zapisują coś do katalogu domowego.

## Spis treści

1. Warunki piaskownicy
2. Wywołanie i zmienne środowiska
3. spaCy
4. Stanza
5. textstat i NLTK_DATA
6. BERTopic i stop-słowa
7. sentence-transformers i KeyBERT
8. Komponent parser i podział na zdania
9. Zestawienie pułapek
10. Typowe błędy

## 1. Warunki piaskownicy

W piaskownicy zadania katalog domowy i zapis ograniczają się do katalogu roboczego zadania, `/danaco-nexus/danaco-programs` jest
tylko do odczytu, a sieć działa wyłącznie przez pośrednika. Środowisko `python-nlp-pl` jest w tych warunkach
bezpieczne bez dodatkowych ustawień, z jednym wyjątkiem: Stanza wymaga `download_method=None`.

## 2. Wywołanie i zmienne środowiska

`python-nlp-pl` to interpreter Pythona, nie polecenie z argumentami tekstowymi. Wywołanie ma postać
`python-nlp-pl skrypt.py [argumenty]` albo `python-nlp-pl -c "kod"`. Nakładka ustawia zmienne:

| Zmienna | Wartość domyślna |
|---|---|
| `STANZA_RESOURCES_DIR` | `/danaco-nexus/danaco-programs/modele/tekst/stanza-pl` |
| `MMLW_MODEL` | `/danaco-nexus/danaco-programs/modele/tekst/mmlw-retrieval-roberta-large` |
| `PYTHONPATH` | `/danaco-nexus/danaco-programs/tresci/nlp-pl/program` (dopisywane) |

Interpreter pochodzi z `/danaco-nexus/danaco-programs/tresci/nlp-pl/srodowisko/bin/python`. Wersje zmierzone na serwerze:
spaCy 3.8.16 (model `pl_core_news_lg` 3.8.0), Stanza 1.14.0, textstat 0.7.13, KeyBERT 0.9.0, BERTopic 0.17.4,
sentence-transformers 6.1.0.

## 3. spaCy

Zero zapisów do katalogu domowego: model jest wczytywany z pakietu Pythona zainstalowanego w środowisku
(`site-packages`), nie z pamięci podręcznej w katalogu domowym. Sprawdzone z izolowanym `HOME`: po uruchomieniu
w katalogu domowym nie pojawił się żaden plik.

## 4. Stanza

Stanza nie zapisuje do katalogu domowego, o ile spełnione są dwa warunki łącznie:

1. `STANZA_RESOURCES_DIR` wskazuje istniejący katalog z modelami. Nakładka ustawia ją sama, a Stanza czyta ją przy
   imporcie jako `DEFAULT_MODEL_DIR`, więc `dir=` w `stanza.Pipeline` jest opcjonalne.
2. `download_method=None` jest obowiązkowe w każdym `stanza.Pipeline(...)`.

Bez `download_method=None` Stanza sprawdza aktualność `resources.json` przez sieć i tworzy plik tymczasowy w samym
katalogu modeli. W piaskownicy katalog modeli jest tylko do odczytu, więc kończy się to błędem
`PermissionError: [Errno 13] Permission denied` dla ścieżki w katalogu `stanza-pl`. Naprawa to zawsze
`download_method=None`, niezależnie od tego, czy modele są już na dysku. Nie wywołuj też `stanza.download()`, bo
pobiera z sieci.

## 5. textstat i NLTK_DATA

Zmienna `NLTK_DATA=/danaco-nexus/danaco-cache/models/nltk` jest ustawiona w `/etc/environment`, a ten katalog zawiera już
`corpora/cmudict`. Dlatego pierwsze wywołanie `textstat` w domyślnym trybie angielskim działa od razu, bez sieci i bez
zapisu. Nie ustawiaj `NLTK_DATA` na katalog roboczy zadania: ukrywa to wypełniony wspólny katalog i kończy się błędem
`LookupError: Resource 'cmudict' not found`.

Dobra praktyka, nie naprawa: `textstat.set_lang("pl")` jako pierwsza operacja po imporcie. Pojawia się wtedy
nieszkodliwe ostrzeżenie `There is no easy words vocabulary for pl, using english`, dotyczące wyłącznie listy
łatwych słów wskaźnika Dale-Chall.

## 6. BERTopic i stop-słowa

Parametr `language="polish"` korzysta z mechanizmu doboru stop-słów, który przy pierwszym uruchomieniu na czystym
katalogu domowym przekroczył rozsądny czas, więc nie zakładaj, że jest w pełni offline. Zalecenie potwierdzone
praktyką: własny `vectorizer_model=CountVectorizer(stop_words=lista)` z listą stop-słów spaCy
(`nlp.Defaults.stop_words`), w pełni lokalny. Bez własnej listy słowa funkcyjne (`dla`, `na`) trafiają do słów
reprezentujących temat. Realizuje to skrypt `scripts/tematy-bertopic.py`.

## 7. sentence-transformers i KeyBERT

Model `MMLW_MODEL` jest ścieżką lokalną, bezwzględną, a nie identyfikatorem Hugging Face Hub, więc
sentence-transformers nie sięga do pamięci podręcznej w katalogu domowym. Sprawdzone w dwóch wariantach, z
`HF_HUB_OFFLINE=1` i bez: wynik identyczny, zero plików w izolowanym katalogu domowym.

## 8. Komponent parser i podział na zdania

W domyślnym potoku `pl_core_news_lg` podział na zdania (`doc.sents`) zależy od komponentu `parser`. Wyłączenie go
(`disable=["ner", "parser"]`) i iteracja po `doc.sents` kończy się błędem
`ValueError: [E030] Sentence boundaries unset`. Naprawa: nie wyłączaj `parser` albo dodaj
`nlp.add_pipe("sentencizer")` przed przetwarzaniem.

## 9. Zestawienie pułapek

| Biblioteka | Pułapka | Naprawa |
|---|---|---|
| Stanza | `PermissionError` przy domyślnym `download_method` | `download_method=None` |
| textstat | `LookupError` po przestawieniu `NLTK_DATA` | nie zmieniaj `NLTK_DATA` |
| BERTopic | `language="polish"` wolny przy pierwszym uruchomieniu | własny `CountVectorizer` |
| spaCy | `E030` po wyłączeniu `parser` | zostaw `parser` lub `sentencizer` |
| spaCy | ładowanie modelu ok. 2–3 s przy każdym wywołaniu | jedno `spacy.load`, potem `nlp.pipe()` |

## 10. Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `PermissionError` w katalogu `stanza-pl` | brak `download_method=None` | dodaj parametr |
| `LookupError` dla `cmudict` | przestawione `NLTK_DATA` | usuń przestawienie |
| `ValueError` z kodem `E030` | wyłączony `parser` | zostaw `parser` lub `sentencizer` |
| długie oczekiwanie przy BERTopic | `language="polish"` | własny wektoryzator |
| brak modułu przy zwykłym `python3` | zły interpreter | `python-nlp-pl` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-nlp-pl` · danaco-id-0440 · plik `references/piaskownica-i-pulapki.md`
