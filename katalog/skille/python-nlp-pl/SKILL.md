---
name: python-nlp-pl
description: "python-nlp-pl: interpreter Pythona ze środowiskiem NLP dla polskiego (spaCy 3.8 z modelem pl_core_news_lg, Stanza PL, textstat, KeyBERT, BERTopic, sentence-transformers z modelem MMLW); to nie jest narzędzie z opcjami tekstowymi, tylko python-nlp-pl skrypt.py albo python-nlp-pl -c z kodem. Sięgaj po ten skill przy zleceniach: lematy, części mowy, encje i składnia polskiego tekstu, drzewo zależności, czytelność zdań, grupowanie wielu tekstów w tematy, podobieństwo semantyczne dwóch tekstów, błąd PermissionError w Stanzie, błąd E030 w spaCy. Frazy kluczowe z jednego dokumentu daje slowa-kluczowe, odmianę przez przypadki python-tekst-pl, trening modelu polecenie spacy."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Biblioteki: spaCy MIT, Stanza Apache-2.0, textstat MIT, KeyBERT MIT, BERTopic MIT, sentence-transformers Apache-2.0; model pl_core_news_lg: GNU GPL 3.0; model MMLW: Apache-2.0"
compatibility: "danaco-nexus: uruchamianie po nazwie python-nlp-pl; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0440
  program: python-nlp-pl
  dziedzina: dokumenty
  plik: SKILL.md
  wersja-programu: "spaCy 3.8.16 + pl_core_news_lg 3.8.0"
---

# python-nlp-pl — Python NLP dla języka polskiego

Polecenie `python-nlp-pl` to interpreter Pythona z gotowym środowiskiem do analizy polskiego tekstu: spaCy z modelem
`pl_core_news_lg` (tokenizacja, lematy, części mowy, zależności, encje), Stanza PL (drzewa Universal Dependencies,
najlepsza trafność lematów), textstat (czytelność), KeyBERT, BERTopic i sentence-transformers z modelem MMLW (tematy,
podobieństwo semantyczne). Nie ma własnych opcji tekstowych: piszesz skrypt `.py` i uruchamiasz go jako
`python-nlp-pl skrypt.py` albo krótki kod jako `python-nlp-pl -c "kod"`.

Najważniejsza wiedza: w każdym `stanza.Pipeline(...)` podawaj `download_method=None` (inaczej `PermissionError`),
nie przestawiaj `NLTK_DATA`, nie wyłączaj komponentu `parser` w spaCy, jeśli potrzebujesz podziału na zdania, a dla
BERTopic podawaj własną listę stop-słów zamiast `language="polish"`.

Ten plik jest rdzeniem paczki: mówi, kiedy użyć `python-nlp-pl`, jak go uruchamiać, jakie są pułapki i gdzie szukać
szczegółów. Pliki tematyczne i skrypty są wymienione w sekcji „Pliki paczki” na końcu.

## 1. Do czego służy `python-nlp-pl`

- Lematy, części mowy, zależności składniowe i encje (osoby, organizacje, miejsca, daty) w polskim tekście.
- Drugie, niezależne drzewo zależności w formacie Universal Dependencies (Stanza).
- Czytelność całego tekstu i pojedynczych zdań (textstat).
- Grupowanie wielu krótkich tekstów w tematy (BERTopic).
- Podobieństwo semantyczne dwóch tekstów (osadzenia MMLW).
- Szybki podgląd głównych tematów tekstu przez częstość lematów.

## 2. Kiedy inny program zamiast `python-nlp-pl`

| Zadanie | Program | Dlaczego |
|---|---|---|
| Frazy kluczowe z jednego dokumentu | `slowa-kluczowe` | gotowe polecenie, ten sam model MMLW |
| Indeks mglistości dla polskiego jednym poleceniem | `fog-pl` | dedykowany licznik sylab |
| Odmiana przez przypadki, synonimy | `python-tekst-pl`, `tezaurus` | Morfeusz i Słowosieć |
| Trening własnego modelu z wiersza poleceń | `spacy` | polecenie z podpoleceniami `init`, `train` |
| Pisownia i gramatyka | `hunspell`, `aspell`, `languagetool-server` | spaCy i Stanza to analiza, nie korekta |
| Grafemy i profile ortograficzne | `segments` | osobne polecenie |

## 3. Instalacja i ścieżki na serwerze

| Rzecz | Wartość |
|---|---|
| Polecenie | `python-nlp-pl`, plik `/danaco-nexus/danaco-programs/bin/python-nlp-pl` |
| Wersje | spaCy 3.8.16, model `pl_core_news_lg` 3.8.0, Stanza 1.14.0, textstat 0.7.13, KeyBERT 0.9.0, BERTopic 0.17.4, sentence-transformers 6.1.0 |
| Interpreter | `/danaco-nexus/danaco-programs/tresci/nlp-pl/srodowisko/bin/python` |
| Modele Stanzy | `/danaco-nexus/danaco-programs/modele/tekst/stanza-pl` (zmienna `STANZA_RESOURCES_DIR`) |
| Model MMLW | `/danaco-nexus/danaco-programs/modele/tekst/mmlw-retrieval-roberta-large` (zmienna `MMLW_MODEL`) |
| Dział | dokumenty |
| Test działania | `python-nlp-pl -c "import spacy; spacy.load('pl_core_news_lg')" >/dev/null 2>&1` |
| Serwer | tylko danaco-nexus |

Wyniki i pliki robocze zapisuj w katalogu projektu albo w `$TMPDIR`. Katalog domowy konta jest zamknięty do zapisu, a
`/danaco-nexus/danaco-programs` służy tylko do odczytu.

## 4. Szybki start

```bash
python-nlp-pl -c "import spacy; nlp=spacy.load('pl_core_news_lg'); print([t.lemma_ for t in nlp('Kupiłem dwa domy w Krakowie.')])"
```

Wynik zawiera lematy `dom` i `Kraków`. Dłuższą analizę zapisz w pliku skryptu i uruchom jako
`python-nlp-pl skrypt.py`.

## 5. Moduły i koszt ładowania

| Moduł | Do czego | Koszt ładowania |
|---|---|---|
| `spacy.load("pl_core_news_lg")` | lematy, POS, zależności, encje | ok. 0,4 s |
| `stanza.Pipeline("pl", download_method=None, ...)` | drzewa UD, lematy | ok. 2–4 s |
| `textstat` z `set_lang("pl")` | czytelność | poniżej 1 s |
| `SentenceTransformer(MMLW_MODEL)` | podobieństwo semantyczne | ok. 0,3–1 s |
| `BERTopic(...)` | tematy z wielu tekstów | kilka do kilkunastu s |

Szczegóły i wybór biblioteki: `references/moduly-i-licencje.md`.

## 6. Wywołanie

Dwa zapisy: `python-nlp-pl skrypt.py [argumenty]` oraz `python-nlp-pl -c "kod"`. Nakładka ustawia
`STANZA_RESOURCES_DIR`, `MMLW_MODEL` i `PYTHONPATH`, więc skrypty nie muszą ich podawać. Skrypty paczki
uruchamiaj tak samo: `python-nlp-pl $SKILL_DIR/scripts/NAZWA.py ARGUMENTY`.

## 7. Cztery pułapki

1. **Stanza bez `download_method=None`.** Próbuje zapisać plik w katalogu modeli tylko do odczytu i kończy się
   `PermissionError`.
2. **Przestawione `NLTK_DATA`.** Ukrywa wypełniony wspólny katalog i daje `LookupError` dla `cmudict`.
3. **Wyłączony `parser` w spaCy.** Podział na zdania kończy się błędem `E030`.
4. **BERTopic z `language="polish"`.** Przy pierwszym uruchomieniu bywa bardzo wolny; podaj własny `CountVectorizer`.

Szczegóły: `references/piaskownica-i-pulapki.md`.

## 8. Zmierzone wyniki

| Działanie | Wynik |
|---|---|
| `Kupiłem dwa domy w Krakowie.` w spaCy | lematy `dom`, `Kraków`, encja `placeName` |
| NER na dwóch zdaniach próbnych | `Polsce placeName`, `Marek Kowalski persName`, `Danaco Group orgName`, `2020 roku date` |
| lematy spaCy na zbiorze wzorcowym | 73 % (19/26) |
| lematy Stanzy na zbiorze wzorcowym | 100 % (26/26) |
| encje spaCy i Stanzy | precyzja 0,88, czułość 1,00 |
| podobieństwo MMLW: zapytanie a zdanie o tym samym temacie | 0,775, a o niezwiązanym 0,492 |
| `textstat` dla tekstu próbnego po `set_lang("pl")` | Flesch −39,1, 67 słów, 5 zdań, 184 sylaby |

Pełne pomiary: `references/jakosc-zmierzona.md`.

## 9. Skrypty paczki

| Skrypt | Argumenty | Działanie |
|---|---|---|
| `scripts/analiza-spacy.py` | `PLIK [--limit N] [--bez-encji]` | lematy, POS, zależności i encje spaCy |
| `scripts/drzewo-stanza.py` | `PLIK [--procesory LISTA]` | drzewo UD ze Stanzy |
| `scripts/czytelnosc-zdan.py` | `PLIK [--szerokosc N]` | Flesch dla każdego zdania i najtrudniejsze zdanie |
| `scripts/tematy-bertopic.py` | `PLIK [--min-temat N]` | tematy z dokumentów, jeden w wierszu |
| `scripts/podobienstwo-mmlw.py` | brak | wpływ prefiksu zapytania na ranking |
| `scripts/ocena-lematow-i-encji.py` | brak | porównanie spaCy i Stanzy na zbiorze wzorcowym |

Argument `PLIK` może być także znakiem `-` (standardowe wejście), poza skryptem tematów.

## 10. Przepisy

Wszystkie przepisy działają w pustym katalogu i same tworzą dane próbne. Zmienna `SKILL_DIR` wskazuje katalog tej
paczki. Przepisy ładują modele, więc mają limity czasu.

### Przepis 1: test ładowania modelu

```bash przepis
python-nlp-pl -c "import spacy; spacy.load('pl_core_news_lg')" >/dev/null 2>&1 && echo model-laduje-sie
# oczekiwane: model-laduje-sie
# limit: 300
```

### Przepis 2: lematy i encja

```bash przepis
python-nlp-pl -c "import spacy; nlp=spacy.load('pl_core_news_lg'); d=nlp('Kupiłem dwa domy w Krakowie.'); print([t.lemma_ for t in d]); print([(e.text, e.label_) for e in d.ents])"
# oczekiwane: 'dom'
# oczekiwane: 'Kraków'
# oczekiwane: placeName
# limit: 300
```

### Przepis 3: komponenty potoku

```bash przepis
python-nlp-pl -c "import spacy; print(spacy.load('pl_core_news_lg').pipe_names)"
# oczekiwane: ['tok2vec', 'morphologizer', 'parser', 'lemmatizer', 'tagger', 'attribute_ruler', 'ner']
# limit: 300
```

### Przepis 4: cztery typy encji

```bash przepis
cat > encje.py <<'PY'
import spacy
nlp = spacy.load("pl_core_news_lg")
doc = nlp("Danaco Nexus działa na serwerze ns341156 w Polsce. Marek Kowalski pracuje w firmie Danaco Group od 2020 roku.")
for encja in doc.ents:
    print(encja.text, encja.label_)
PY
python-nlp-pl encje.py
# oczekiwane: Marek Kowalski persName
# oczekiwane: Danaco Group orgName
# oczekiwane: Polsce placeName
# oczekiwane: 2020 roku date
# limit: 300
```

### Przepis 5: skrypt analizy spaCy

```bash przepis
# opcja-spoza-pomocy: --limit — własny argument skryptu scripts/analiza-spacy.py
# opcja-spoza-pomocy: --bez-encji — własny argument skryptu scripts/analiza-spacy.py
cat > tekst.txt <<'TXT'
Danaco Nexus to agent sztucznej inteligencji dla agencji marketingowych. Agent Nexusa automatyzuje
tworzenie treści na strony internetowe, obrazy produktowe i kampanie reklamowe.
TXT
python-nlp-pl $SKILL_DIR/scripts/analiza-spacy.py tekst.txt --limit 5 --bez-encji
# oczekiwane: Danaco danaco PROPN nsubj agent
# limit: 300
```

### Przepis 6: pułapka E030

```bash przepis
cat > e030.py <<'PY'
import spacy
nlp = spacy.load("pl_core_news_lg", disable=["ner", "parser"])
doc = nlp("Pierwsze zdanie. Drugie zdanie.")
try:
    print(len(list(doc.sents)))
except ValueError as blad:
    print("E030" in str(blad))
PY
python-nlp-pl e030.py
# oczekiwane: True
# limit: 300
```

### Przepis 7: częstość lematów

```bash przepis
cat > lematy.py <<'PY'
from collections import Counter
import spacy
nlp = spacy.load("pl_core_news_lg", disable=["ner"])
tekst = open("tekst.txt", encoding="utf-8").read()
doc = nlp(tekst)
lematy = [t.lemma_.lower() for t in doc if t.pos_ in ("NOUN", "VERB", "ADJ") and not t.is_stop]
for lemat, liczba in Counter(lematy).most_common(8):
    print(liczba, lemat)
PY
printf 'Agent automatyzuje pracę agencji. Agent pisze teksty dla agencji i klientów agencji.\n' > tekst.txt
python-nlp-pl lematy.py
# oczekiwane: agent
# limit: 300
```

### Przepis 8: drzewo zależności ze Stanzy

```bash przepis
printf 'Agent Nexusa automatyzuje tworzenie treści na strony internetowe.\n' > zdanie.txt
python-nlp-pl $SKILL_DIR/scripts/drzewo-stanza.py zdanie.txt
# oczekiwane: 3 automatyzuje automatyzować VERB root 0
# oczekiwane: 4 tworzenie tworzyć NOUN obj 3
# limit: 300
```

### Przepis 9: katalog modeli Stanzy z nakładki

```bash przepis
python-nlp-pl -c "from stanza.resources.common import DEFAULT_MODEL_DIR; print(DEFAULT_MODEL_DIR)"
# oczekiwane: /danaco-nexus/danaco-programs/modele/tekst/stanza-pl
# limit: 300
```

### Przepis 10: statystyki textstat dla polskiego

```bash przepis
cat > czytelnosc.py <<'PY'
import textstat
textstat.set_lang("pl")
tekst = open("tekst1.txt", encoding="utf-8").read()
print("lexicon_count:", textstat.lexicon_count(tekst))
print("sentence_count:", textstat.sentence_count(tekst))
PY
cat > tekst1.txt <<'TXT'
Danaco Nexus to agent sztucznej inteligencji dla agencji marketingowych. Agent Nexusa automatyzuje
tworzenie treści na strony internetowe, obrazy produktowe i kampanie reklamowe. System działa na
serwerze produkcyjnym i korzysta z lokalnych modeli językowych, dzięki czemu dane klienta nie
opuszczają serwera. Agencja może zlecić agentowi napisanie opisu produktu, wygenerowanie grafiki
oraz przygotowanie planu publikacji w mediach społecznościowych. Klienci agencji doceniają szybkość
i przewidywalny koszt takiej automatyzacji marketingu internetowego.
TXT
python-nlp-pl czytelnosc.py
# oczekiwane: lexicon_count: 67
# oczekiwane: sentence_count: 5
# limit: 300
```

### Przepis 11: czytelność każdego zdania

```bash przepis
cat > tekst1.txt <<'TXT'
Danaco Nexus to agent sztucznej inteligencji dla agencji marketingowych. Agent Nexusa automatyzuje
tworzenie treści na strony internetowe, obrazy produktowe i kampanie reklamowe. System działa na
serwerze produkcyjnym i korzysta z lokalnych modeli językowych, dzięki czemu dane klienta nie
opuszczają serwera. Agencja może zlecić agentowi napisanie opisu produktu, wygenerowanie grafiki
oraz przygotowanie planu publikacji w mediach społecznościowych. Klienci agencji doceniają szybkość
i przewidywalny koszt takiej automatyzacji marketingu internetowego.
TXT
python-nlp-pl $SKILL_DIR/scripts/czytelnosc-zdan.py tekst1.txt
# oczekiwane: zdań: 5
# oczekiwane: najtrudniejsze zdanie:
# limit: 300
```

### Przepis 12: porządek podobieństwa semantycznego

```bash przepis
cat > podobienstwo.py <<'PY'
import os
import numpy as np
from sentence_transformers import SentenceTransformer
model = SentenceTransformer(os.environ["MMLW_MODEL"], device="cpu")
zdania = ["zapytanie: automatyzacja marketingu internetowego",
          "Agent Nexusa automatyzuje tworzenie treści na strony internetowe.",
          "Kot siedzi na płocie i patrzy na ptaki."]
wektory = model.encode(zdania, normalize_embeddings=True)
bliskie = float(np.dot(wektory[0], wektory[1]))
dalekie = float(np.dot(wektory[0], wektory[2]))
print(bliskie > dalekie)
PY
python-nlp-pl podobienstwo.py
# oczekiwane: True
# limit: 300
```

### Przepis 13: prefiks zapytania MMLW

```bash przepis
python-nlp-pl $SKILL_DIR/scripts/podobienstwo-mmlw.py
# oczekiwane: trafień top-1 3/3
# limit: 600
```

### Przepis 14: tematy BERTopic

```bash przepis
cat > docs.txt <<'TXT'
Jak zautomatyzować marketing internetowy dzięki agentowi AI dla agencji reklamowych.
Automatyzacja kampanii reklamowych w mediach społecznościowych za pomocą sztucznej inteligencji.
Najlepsze przepisy na pierogi ruskie z domowym sosem i cebulką.
Jak upiec chleb na zakwasie w domowym piekarniku krok po kroku.
Wskazówki treningowe dla biegaczy przygotowujących się do maratonu w Warszawie.
Plan treningowy na pierwszy maraton dla początkujących biegaczy amatorów.
Nowe funkcje agenta Nexus do generowania obrazów produktowych dla sklepów online.
Sztuczna inteligencja w tworzeniu grafiki reklamowej i opisów produktów e-commerce.
TXT
python-nlp-pl $SKILL_DIR/scripts/tematy-bertopic.py docs.txt
# oczekiwane: dokumentów: 8
# limit: 900
```

### Przepis 15: lematy i encje spaCy a Stanza

```bash przepis
python-nlp-pl $SKILL_DIR/scripts/ocena-lematow-i-encji.py
# oczekiwane: spaCy: lematy 19/26 = 73%
# oczekiwane: Stanza: lematy 26/26 = 100%
# limit: 900
```

### Przepis 16: Stanza bez download_method

```bash przepis-bez-uruchomienia
# powód: kończy się PermissionError, bo Stanza próbuje zapisać plik tymczasowy w katalogu modeli tylko do odczytu
python-nlp-pl -c "import stanza; stanza.Pipeline('pl', processors='tokenize')"
```

## 11. Wzorce użycia

| Chcę | Zapis |
|---|---|
| lematy i encje | `python-nlp-pl $SKILL_DIR/scripts/analiza-spacy.py plik.txt` |
| drzewo UD | `python-nlp-pl $SKILL_DIR/scripts/drzewo-stanza.py plik.txt` |
| czytelność zdań | `python-nlp-pl $SKILL_DIR/scripts/czytelnosc-zdan.py plik.txt` |
| tematy | `python-nlp-pl $SKILL_DIR/scripts/tematy-bertopic.py dokumenty.txt` |
| krótki kod | `python-nlp-pl -c "kod"` |
| własny skrypt | `python-nlp-pl skrypt.py` |
| wiele tekstów w spaCy | jedno `spacy.load`, potem `nlp.pipe(teksty)` |

## 12. Najczęstsze pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `PermissionError` w katalogu `stanza-pl` | brak `download_method=None` | dodaj parametr |
| `LookupError` dla `cmudict` | przestawione `NLTK_DATA` | nie zmieniaj tej zmiennej |
| `ValueError` z kodem `E030` | wyłączony `parser` | zostaw `parser` lub `sentencizer` |
| BERTopic długo wisi | `language="polish"` | własny `CountVectorizer` ze stop-słowami spaCy |
| lemat „Kupiłem” bez zmian | słowo z wielkiej litery na początku zdania | Stanza lub mała litera |
| wynik „znać być” | doczepione „być” w formie na -śmy | usuń „być” lub użyj Stanzy |
| ujemny Flesch | skala angielska | porównuj tylko wersje tego samego tekstu |
| `ModuleNotFoundError` | zwykły `python3` | `python-nlp-pl` |

## 13. Weryfikacja wyniku

1. Skrypt kończy się kodem 0, a wynik ma oczekiwany kształt.
2. W każdym `stanza.Pipeline` jest `download_method=None`.
3. Dla wielu tekstów model załadowano raz.
4. Wnioski o lematach opierają się na Stanzie, jeśli liczy się trafność.
5. Podobieństwo semantyczne oceniono rankingiem, a nie progiem bezwzględnym.
6. Wyniki zapisano w katalogu projektu lub `$TMPDIR`.

## 14. Scenariusze zleceń

| Zlecenie | Co zrobić |
|---|---|
| „Wyciągnij nazwy firm i osób z tekstu” | spaCy, encje `orgName` i `persName` |
| „Daj lematy do wyszukiwarki” | Stanza (`processors` z `lemma`) |
| „Które zdanie jest najtrudniejsze?” | `czytelnosc-zdan.py` |
| „Pogrupuj tytuły wpisów blogowych” | `tematy-bertopic.py` |
| „Czy te dwa teksty mówią o tym samym?” | osadzenia MMLW i ranking |
| „Wstęp do analizy składni” | `drzewo-stanza.py` |
| „Frazy kluczowe do SEO” | `slowa-kluczowe` |
| „Wytrenuj własny model NER” | polecenie `spacy` |

## 15. Pytania i odpowiedzi

### Czy `python-nlp-pl` ma opcje wiersza poleceń?

Nie. To interpreter Pythona: podajesz skrypt albo kod po `-c`.

### Dlaczego Stanza wymaga `download_method=None`?

Domyślnie sprawdza aktualność zasobów przez sieć i tworzy plik tymczasowy w katalogu modeli, który jest tylko do
odczytu. Z `download_method=None` korzysta wyłącznie z modeli na dysku.

### Czy muszę podawać `dir=` w `stanza.Pipeline`?

Nie. Nakładka ustawia `STANZA_RESOURCES_DIR`, a Stanza czyta ją przy imporcie.

### Który silnik wybrać do lematów?

Stanza: 100 % na zbiorze wzorcowym wobec 73 % spaCy. SpaCy wybierz, gdy liczy się szybkość i encje.

### Czy próg 0,5 wystarcza do podobieństwa semantycznego?

Nie. Zdania niezwiązane mają 0,6–0,7. Użyj rankingu albo progu skalibrowanego na własnych parach.

### Jaka jest licencja modelu spaCy?

GNU GPL 3.0, a nie MIT jak sama biblioteka.

## 16. Czego nie robić

1. Nie wołaj `stanza.Pipeline` bez `download_method=None`.
2. Nie wołaj `stanza.download()`.
3. Nie przestawiaj `NLTK_DATA`.
4. Nie wyłączaj `parser`, gdy potrzebujesz `doc.sents`.
5. Nie ładuj modelu spaCy w pętli: jedno `spacy.load`, potem `nlp.pipe()`.
6. Nie używaj progu bezwzględnego podobieństwa semantycznego.
7. Nie używaj zwykłego `python3` zamiast `python-nlp-pl`.
8. Nie zapisuj wyników w katalogu domowym ani w `/danaco-nexus/danaco-programs`.
9. Nie podawaj licencji MIT dla modelu `pl_core_news_lg`.
10. Nie wymyślaj opcji: `python-nlp-pl` ich nie ma.

## 18. Lista kontrolna przed oddaniem wyniku

| Krok | Pytanie | Odpowiedź |
|---|---|---|
| 1 | Czy Stanza ma `download_method=None`? | wymagane |
| 2 | Czy model spaCy ładowany jest raz? | `nlp.pipe()` dla wielu tekstów |
| 3 | Czy `parser` pozostał włączony przy użyciu `doc.sents`? | tak |
| 4 | Czy BERTopic ma własne stop-słowa? | tak |
| 5 | Czy raport podaje, który silnik użyto do lematów? | tak |
| 6 | Czy wynik zapisano w katalogu projektu lub `$TMPDIR`? | bez zapisu w `~` |

## 19. Dane i miejsca zapisu

| Rzecz | Miejsce | Uwagi |
|---|---|---|
| teksty wejściowe | katalog projektu | polecenie ich nie zmienia |
| wyniki | katalog projektu lub `$TMPDIR` | zapis przez skrypt |
| polecenie | `/danaco-nexus/danaco-programs/bin/python-nlp-pl` | tylko do odczytu |
| modele | `/danaco-nexus/danaco-programs/modele/tekst` | tylko do odczytu |

Środowisko nie zapisuje nic w katalogu domowym przy zachowaniu zasad z sekcji 7.

## 21. Raport z użycia

Raport dla właściciela zawiera: skrypt i dane wejściowe, użyty silnik (spaCy, Stanza, MMLW), wyniki, zmierzone czasy,
napotkane pułapki oraz rekomendowany następny krok.

## 22. Licencje

- spaCy, textstat, KeyBERT, BERTopic: MIT. Stanza, sentence-transformers, model MMLW: Apache-2.0.
- Model `pl_core_news_lg`: GNU GPL 3.0.
- Treść tego skilla: © 2025–2026 Danaco Holding Group Sp. z o.o.

## 23. Powiązane polecenia

Polecenia `spacy` (trening i obsługa potoków) oraz `segments` (grafemy i profile) mają własne skille w katalogu
skilli. Polski model uruchamiasz przez to środowisko: `python-nlp-pl -m spacy ...`.

## 24. Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [references/piaskownica-i-pulapki.md](references/piaskownica-i-pulapki.md) | gdy skrypt kończy się błędem uprawnień, `LookupError`, `E030` albo wisi w BERTopic |
| [references/jakosc-zmierzona.md](references/jakosc-zmierzona.md) | gdy wybierasz silnik do lematów, oceniasz encje albo progi podobieństwa |
| [references/moduly-i-licencje.md](references/moduly-i-licencje.md) | gdy wybierasz bibliotekę, planujesz łańcuch narzędzi albo odpowiadasz o licencję |
| [scripts/analiza-spacy.py](scripts/analiza-spacy.py) | gdy chcesz lematy, POS, zależności i encje spaCy |
| [scripts/drzewo-stanza.py](scripts/drzewo-stanza.py) | gdy chcesz drzewo UD ze Stanzy |
| [scripts/czytelnosc-zdan.py](scripts/czytelnosc-zdan.py) | gdy szukasz najtrudniejszego zdania |
| [scripts/tematy-bertopic.py](scripts/tematy-bertopic.py) | gdy grupujesz wiele krótkich tekstów |
| [scripts/podobienstwo-mmlw.py](scripts/podobienstwo-mmlw.py) | gdy sprawdzasz wpływ prefiksu zapytania |
| [scripts/ocena-lematow-i-encji.py](scripts/ocena-lematow-i-encji.py) | gdy porównujesz spaCy i Stanzę |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-nlp-pl` · danaco-id-0440 · plik `SKILL.md`
