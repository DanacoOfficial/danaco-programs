---
skill: python-nlp-pl
danaco-id: danaco-id-0440
program: python-nlp-pl
plik: references/modules.md
temat: "Moduły środowiska NLP po polsku, koszty ładowania, wybór biblioteki do zadania, łączenie z innymi programami"
---

# Moduły środowiska i łączenie z programami

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy wybierasz bibliotekę do zadania (lematy, składnia, czytelność, tematy, podobieństwo),
planujesz łańcuch narzędzi przed publikacją tekstu.

## Spis treści

1. Przegląd modułów
2. Wybór biblioteki do zadania
3. Opcje potoku spaCy i Stanzy
4. Wydajność i determinizm
5. Kiedy inny program
6. Łączenie z innymi programami
7. Typowe błędy

## 1. Przegląd modułów

| Moduł | Do czego | Koszt ładowania |
|---|---|---|
| `spacy.load("pl_core_news_lg")` | tokenizacja, lemat, POS, `dep_`, `head`, `ents` | ok. 0,4 s |
| `stanza.Pipeline("pl", download_method=None, processors=...)` | drzewa zależności UD, alternatywny silnik | ok. 2–4 s |
| `textstat` z `set_lang("pl")` | czytelność, liczba słów, zdań i sylab | poniżej 1 s |
| `SentenceTransformer(MMLW_MODEL)` | osadzenia, podobieństwo semantyczne | ok. 0,3–1 s |
| `BERTopic(embedding_model=...)` | tematy z wielu tekstów | kilka do kilkunastu s dla kilku tekstów |
| `KeyBERT` | frazy kluczowe programowo | jak sentence-transformers |

## 2. Wybór biblioteki do zadania

| Zadanie | Biblioteka |
|---|---|
| lematy, części mowy, encje w jednym przebiegu | spaCy |
| najlepsza trafność lematów | Stanza |
| drzewo zależności w formacie Universal Dependencies | Stanza |
| czytelność tekstu lub zdania | textstat |
| grupowanie wielu krótkich tekstów w tematy | BERTopic |
| podobieństwo semantyczne dwóch tekstów | sentence-transformers z MMLW |
| szybki podgląd głównych tematów bez modelu osadzeń | częstość lematów spaCy |

## 3. Opcje potoku spaCy i Stanzy

`spacy.load(..., disable=[...])` wyłącza niepotrzebne komponenty dla szybkości, ale nie wyłączaj `parser`, jeśli
potrzebujesz `doc.sents`. `stanza.Pipeline(processors="tokenize,pos,lemma,depparse")` ogranicza wczytywane modele do
potrzebnych. Dla wielu tekstów wołaj `spacy.load` raz i używaj `nlp.pipe()`.

## 4. Wydajność i determinizm

Najdroższy jest BERTopic na wielu dokumentach (liczenie osadzeń oraz UMAP i HDBSCAN). SpaCy, Stanza, textstat i
osadzenia MMLW są deterministyczne. BERTopic z domyślnym UMAP ma elementy losowości, które przy większych korpusach
wymagają ustawienia ziarna (`random_state` w `UMAP`) dla powtarzalnych raportów. Dla bardzo dużych korpusów
(tysiące dokumentów) osadzenia modelu large na procesorze są wolne: użyj próbki albo prostszego modelu osadzeń.

## 5. Kiedy inny program

| Zadanie | Program |
|---|---|
| frazy kluczowe z jednego dokumentu | `slowa-kluczowe` |
| indeks mglistości dla polskiego jednym poleceniem | `fog-pl` |
| pisownia i gramatyka | `hunspell`, `languagetool` |
| odmiana przez przypadki, synonimy | `python-tekst-pl` (Morfeusz, Słowosieć), `tezaurus` |
| trening własnego modelu z wiersza poleceń | `spacy` |

## 6. Łączenie z innymi programami

1. Ekstrakcja treści (`trafilatura`, `markitdown`, `pdftotext -layout`), potem skrypt `python-nlp-pl`: encje do
   anonimizacji, czytelność per zdanie, decyzja o redakcji.
2. Tytuły lub lidy wielu wpisów bloga, potem BERTopic: tematy jako kategorie zbiorcze strony.
3. Kontrola przed publikacją: czytelność per zdanie (`python-nlp-pl`), frazy SEO (`slowa-kluczowe`) oraz pisownia i
   typografia (`cspell`, `typograf`).
4. Weryfikacja wyniku: proste `print` lub `assert` w skrypcie i kod wyjścia procesu (0 oznacza sukces).

## 7. Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| BERTopic wolny dla tysięcy dokumentów | model large na procesorze | próbka lub prostszy model |
| różne tematy przy kolejnych uruchomieniach | losowość UMAP | `random_state` |
| słowa funkcyjne w słowach tematu | brak polskich stop-słów | własny wektoryzator |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-nlp-pl` · danaco-id-0440 · plik `references/modules.md`
