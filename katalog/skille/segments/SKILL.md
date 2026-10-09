---
name: segments
description: "segments: segments 2.4 (środowisko dzwiek/glos) dzieli tekst na grafemy Unicode i według profilu ortograficznego TSV zamienia je na inne symbole, na przykład IPA; z profilem dwuznaki sz i cz stają się jedną jednostką, bez profilu każdy znak jest osobny. To backend segments programu phonemize, narzędzie do lingwistyki i własnych reguł wymowy. Sięgaj po ten skill przy zleceniach: podziel słowo na grafemy, dwuznaki sz cz jako jedna jednostka, własny słownik grafem na fonem w pliku TSV, zamiana pisowni na IPA, znaki zastępcze w wyniku segments. Analiza gramatyczna daje python-nlp-pl, odmiana python-tekst-pl."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program segments: licencja zgodna z metadanymi pakietu w środowisku dzwiek/glos (nie podana we wpisie rejestru)"
compatibility: "danaco-nexus: uruchamianie po nazwie segments; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0452
  program: segments
  dziedzina: dokumenty
  plik: SKILL.md
  wersja-programu: "2.4"
---

# segments — grafemy i profile ortograficzne

Polecenie `segments` dzieli tekst na grafemy Unicode i, według profilu ortograficznego zapisanego w pliku TSV,
zamienia je na inne symbole, na przykład IPA. Jest backendem `segments` programu `phonemize` i służy do lingwistyki oraz
własnych reguł wymowy.

Najważniejsza wiedza: bez `--profile` polecenie dzieli tylko na grafemy Unicode, więc dwuznaki `sz` i `cz` rozpozna
dopiero z profilu z kolumną `Grapheme`; kolumna wskazana w `--mapping` musi istnieć w profilu; znaki spoza profilu nie
są zamieniane na symbole, tylko oznaczane jako nieznane; a samo polecenie pochodzi ze środowiska głosu, więc jego
przebudowa może je usunąć.

Ten plik jest rdzeniem paczki: mówi, kiedy użyć `segments`, jak go uruchamiać, jakie są pułapki i gdzie szukać
szczegółów. Pliki tematyczne i skrypty są wymienione w sekcji „Pliki paczki” na końcu.

## 1. Do czego służy `segments`

- Podział tekstu na grafemy Unicode.
- Złożenie dwuznaków (`sz`, `cz`) w jedną jednostkę według profilu.
- Własny słownik grafem na fonemy w pliku TSV.
- Zamiana pisowni na zapis IPA według własnych reguł.
- Eksperymenty z regułami wymowy, zanim trafią do `phonemize`.

## 2. Kiedy inny program zamiast `segments`

| Zadanie | Program | Dlaczego |
|---|---|---|
| Analiza językowa polskiego tekstu (lematy, składnia, encje) | `python-nlp-pl` | `segments` nie analizuje gramatyki |
| Lematy i odmiana | `python-tekst-pl` | Morfeusz i Słowosieć |
| Trening własnego modelu NLP | `spacy` | osobne polecenie |
| Gotowa zamiana tekstu na zapis fonetyczny z regułami języka | `phonemize` | `segments` wymaga własnego profilu |

Wybierz `segments`, gdy masz własny profil grafem albo chcesz tylko podzielić tekst na grafemy.

## 3. Instalacja i ścieżki na serwerze

| Rzecz | Wartość |
|---|---|
| Polecenie | `segments`, plik `/danaco-nexus/danaco-programs/bin/segments` |
| Wersja | segments 2.4 |
| Środowisko | `/danaco-nexus/danaco-programs/dzwiek/glos` (zależność `phonemizer`, Kokoro) |
| Dział | dokumenty |
| Wywołanie | `echo 'szczaw' \| segments --profile profil.tsv --mapping IPA tokenize` |
| Test działania | `segments tokenize 'abc' >/dev/null 2>&1` |
| Powiązane | `python-nlp-pl`, `python-tekst-pl`, `spacy` |
| Serwer | tylko danaco-nexus |

Polecenie przyszło jako zależność środowiska głosu i nie jest osobno instalowanym programem katalogu. Wyniki i
profile zapisuj w katalogu projektu albo w `$TMPDIR`. Katalog domowy konta jest zamknięty do zapisu, a
`/danaco-nexus/danaco-programs` służy tylko do odczytu.

## 4. Szybki start

```bash
echo 'szczaw' | segments tokenize
segments tokenize 'abc'
```

Pierwsze polecenie zwraca `s z c z a w`, drugie `a b c`: bez profilu każdy znak jest osobną jednostką.

## 5. Opcje potwierdzone

| Opcja lub podpolecenie | Znaczenie |
|---|---|
| `tokenize` | dzieli tekst na jednostki |
| `--profile PLIK` | profil ortograficzny TSV z kolumną `Grapheme` |
| `--mapping NAZWA` | kolumna profilu, z której pochodzą symbole docelowe, na przykład `IPA` |
| `profile` | podpolecenie istnieje; jego działanie nie jest opisane w źródłach tej paczki |

Opcje `--profile` i `--mapping` stoją przed podpoleceniem `tokenize`. Tekst podajesz jako argument albo przez
standardowe wejście. Format profilu: `references/profil-ortograficzny.md`.

## 6. Cztery pułapki

1. **Bez profilu brak dwuznaków.** `sz` i `cz` zostaną rozdzielone na pojedyncze litery.
2. **Brakująca kolumna.** Kolumna z `--mapping` musi istnieć w profilu.
3. **Znaki spoza profilu.** Nie są zamieniane na symbole, tylko oznaczane jako nieznane (znak zastępczy).
4. **Zależność środowiska głosu.** Przebudowa tego środowiska może zmienić albo usunąć polecenie.

## 7. Zmierzone wyniki

| Wejście | Wynik |
|---|---|
| `szczaw` bez profilu | `s z c z a w` |
| `szczaw` z profilem `sz`, `cz`, `a`, `w` i kolumną `IPA` | `ʂ tʂ a v` |
| `szczaw` z profilem tylko `sz`, `cz` | dwuznaki zamienione, `a` i `w` jako znaki zastępcze |
| `abc` jako argument bez profilu | `a b c` |

## 8. Skrypty paczki

| Skrypt | Argumenty | Działanie |
|---|---|---|
| `scripts/utworz-profil.sh` | `PLIK.tsv [czesciowy]` | tworzy próbny profil z kolumnami `Grapheme` i `IPA`; nie nadpisuje istniejącego pliku |
| `scripts/segmenty-tekstu.sh` | `TEKST [PROFIL.tsv [KOLUMNA]]` | dzieli tekst, z profilem lub bez; sprawdza nagłówek profilu |

## 9. Przepisy

Wszystkie przepisy działają w pustym katalogu i same tworzą dane próbne. Zmienna `SKILL_DIR` wskazuje katalog tej
paczki.

### Przepis 1: test działania

```bash przepis
segments tokenize 'abc' >/dev/null 2>&1 && echo segments-dziala
# oczekiwane: segments-dziala
```

### Przepis 2: podział bez profilu

```bash przepis
echo 'szczaw' | segments tokenize
# oczekiwane: s z c z a w
```

### Przepis 3: tekst jako argument

```bash przepis
segments tokenize 'abc'
# oczekiwane: a b c
```

### Przepis 4: dwuznaki z profilem

```bash przepis
printf 'Grapheme\tIPA\nsz\tʂ\ncz\ttʂ\na\ta\nw\tv\n' > profil.tsv
echo 'szczaw' | segments --profile profil.tsv --mapping IPA tokenize
# oczekiwane: ʂ tʂ a v
```

### Przepis 5: profil częściowy

Grafemy spoza profilu nie dostają symbolu.

```bash przepis
printf 'Grapheme\tIPA\nsz\tʃ\ncz\ttʃ\n' > profil.tsv
echo 'szczaw' | segments --profile profil.tsv --mapping IPA tokenize
# oczekiwane: ʃ tʃ
```

### Przepis 6: skrypt tworzący profil

```bash przepis
bash $SKILL_DIR/scripts/utworz-profil.sh profil.tsv
# oczekiwane: zapisano profil.tsv (5 wierszy)
```

### Przepis 7: skrypt dzielący tekst z profilem

```bash przepis
bash $SKILL_DIR/scripts/utworz-profil.sh profil.tsv
bash $SKILL_DIR/scripts/segmenty-tekstu.sh szczaw profil.tsv IPA
# oczekiwane: ʂ tʂ a v
```

### Przepis 8: skrypt dzielący tekst bez profilu

```bash przepis
bash $SKILL_DIR/scripts/segmenty-tekstu.sh szczaw
# oczekiwane: s z c z a w
```

### Przepis 9: skrypt odrzuca profil bez kolumny Grapheme

```bash przepis
printf 'Litera\tIPA\nsz\tʂ\n' > zly.tsv
bash $SKILL_DIR/scripts/segmenty-tekstu.sh szczaw zly.tsv 2>&1 || true
# oczekiwane: profil musi zaczynać się od kolumny Grapheme
```

### Przepis 10: skrypt nie nadpisuje istniejącego profilu

```bash przepis
bash $SKILL_DIR/scripts/utworz-profil.sh profil.tsv
bash $SKILL_DIR/scripts/utworz-profil.sh profil.tsv 2>&1 || true
# oczekiwane: plik już istnieje: profil.tsv
```

### Przepis 11: podpolecenie profile

```bash przepis-bez-uruchomienia
# powód: działanie podpolecenia profile nie jest opisane w źródłach tej paczki, więc nie jest sprawdzane
segments profile
```

## 10. Wzorce użycia

| Chcę | Zapis |
|---|---|
| podział na grafemy | `echo 'tekst' \| segments tokenize` |
| podział według profilu | `echo 'tekst' \| segments --profile profil.tsv --mapping IPA tokenize` |
| próbny profil | `bash $SKILL_DIR/scripts/utworz-profil.sh profil.tsv` |
| podział skryptem | `bash $SKILL_DIR/scripts/segmenty-tekstu.sh TEKST profil.tsv IPA` |
| dwuznaki polskie | dodaj wiersze `sz`, `cz` do profilu |
| inna kolumna docelowa | `--mapping NAZWA_KOLUMNY` |

## 11. Najczęstsze pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `sz` rozdzielone na `s z` | brak profilu | dodaj profil z kolumną `Grapheme` |
| znaki zastępcze w wyniku | grafemy spoza profilu | uzupełnij profil |
| błąd kolumny | `--mapping` wskazuje nieistniejącą | popraw nagłówek profilu |
| profil nie działa | spacje zamiast tabulatorów | zapisz tabulatory |
| polecenie zniknęło | przebudowa środowiska głosu | sprawdź środowisko głosu |
| opcje ignorowane | opcje po podpoleceniu | `--profile`, `--mapping` przed `tokenize` |
| zapis do `~` odrzucony | katalog domowy zamknięty | katalog projektu lub `$TMPDIR` |

## 12. Weryfikacja wyniku

1. Dwuznaki zostały złożone, jeśli były w profilu.
2. W wyniku nie ma znaków zastępczych, albo wiadomo, których grafem brakuje.
3. Profil ma nagłówek `Grapheme` i tabulatory.
4. Wynik zapisano w katalogu projektu lub `$TMPDIR`.
5. Środowisko głosu nie zostało zmienione.

## 13. Scenariusze zleceń

| Zlecenie | Co zrobić |
|---|---|
| „Podziel słowo na grafemy” | `segments tokenize` bez profilu |
| „Dwuznaki jako jedna jednostka” | profil z wierszami `sz`, `cz` |
| „Zamień pisownię na IPA według moich reguł” | profil z kolumną `IPA` i `--mapping IPA` |
| „Skąd znaki zastępcze?” | brakuje grafem w profilu |
| „Lematy i części mowy” | `python-nlp-pl` |
| „Pełna zamiana tekstu na wymowę” | `phonemize` |
| „Czy polecenie przetrwa przebudowę?” | nie ma gwarancji; środowisko głosu |

## 14. Pytania i odpowiedzi

### Czy `segments` rozumie polską gramatykę?

Nie. Dzieli tekst na grafemy i zamienia je według profilu. Gramatykę analizuje `python-nlp-pl`.

### Skąd brać profil?

Zapisz go sam jako plik TSV z kolumną `Grapheme` i kolumną docelową. Próbny profil tworzy `utworz-profil.sh`.

### Czy mogę podać tekst jako argument?

Tak: `segments tokenize 'abc'`. Możesz też użyć standardowego wejścia.

### Dlaczego w wyniku jest znak zastępczy?

Grafemy spoza profilu nie dostają symbolu. Uzupełnij profil.

### Czy mogę mieć kilka kolumn docelowych?

Tak. Wybierasz jedną opcją `--mapping NAZWA`.

### Czy polecenie działa na wszystkich serwerach?

Programy Danaco działają wyłącznie na danaco-nexus.

### Co robi podpolecenie `profile`?

Istnieje w poleceniu, ale jego działanie nie jest opisane w źródłach tej paczki. Użyj `tokenize`.

## 15. Słownik pojęć

| Pojęcie | Znaczenie w tej paczce |
|---|---|
| grafema | najmniejsza jednostka pisma w profilu, może mieć kilka znaków |
| dwuznak | grafema z dwóch liter, na przykład `sz` lub `cz` |
| profil ortograficzny | plik TSV opisujący grafemy i ich symbole docelowe |
| IPA | międzynarodowy alfabet fonetyczny |
| znak zastępczy | oznaczenie grafemy spoza profilu |
| `phonemize` | program, którego backendem jest `segments` |

## 16. Czego nie robić

1. Nie używaj `segments` do lematów ani składni.
2. Nie zapisuj profilu ze spacjami zamiast tabulatorów.
3. Nie umieszczaj opcji po podpoleceniu.
4. Nie instaluj pakietów w środowisku głosu.
5. Nie zapisuj wyników w katalogu domowym ani w `/danaco-nexus/danaco-programs`.
6. Nie zakładaj, że brakujące grafemy zostaną zamienione.
7. Nie wymyślaj opcji: potwierdzone są `tokenize`, `--profile` i `--mapping`.
8. Nie opieraj trwałego rozwiązania na poleceniu bez sprawdzenia jego obecności.

## 17. Lista kontrolna przed oddaniem wyniku

| Krok | Pytanie | Odpowiedź |
|---|---|---|
| 1 | Czy profil ma nagłówek `Grapheme`? | wymagane |
| 2 | Czy kolumna z `--mapping` istnieje? | wymagane |
| 3 | Czy profil obejmuje wszystkie grafemy tekstu? | brak znaków zastępczych |
| 4 | Czy opcje stoją przed `tokenize`? | tak |
| 5 | Czy wynik zapisano w katalogu projektu lub `$TMPDIR`? | bez zapisu w `~` |
| 6 | Czy raport wymienia profil i kolumnę? | tak |

## 18. Rozwiązywanie problemów krok po kroku

### Dwuznaki nie są złożone

1. Sprawdź, czy podano `--profile`.
2. Sprawdź, czy profil ma wiersze `sz` i `cz`.
3. Sprawdź tabulatory.

### Są znaki zastępcze

1. Wypisz grafemy tekstu.
2. Dodaj brakujące wiersze do profilu.

### Polecenie zgłasza błąd kolumny

1. Sprawdź nagłówek profilu.
2. Użyj nazwy kolumny z nagłówka w `--mapping`.

### Polecenie nie istnieje

1. Środowisko głosu mogło zostać przebudowane.
2. Sprawdź, czy `segments` jest w `/danaco-nexus/danaco-programs/bin`.

## 19. Dane i miejsca zapisu

| Rzecz | Miejsce | Uwagi |
|---|---|---|
| profile TSV | katalog projektu | tworzy je użytkownik lub `utworz-profil.sh` |
| wyniki | katalog projektu lub `$TMPDIR` | przekierowanie |
| polecenie | `/danaco-nexus/danaco-programs/bin/segments` | tylko do odczytu |
| środowisko | `/danaco-nexus/danaco-programs/dzwiek/glos` | nie zmieniać |

Polecenie nie tworzy plików konfiguracyjnych, więc po pracy nie ma czego sprzątać poza własnymi wynikami.

## 20. Zakres wiedzy potwierdzonej

W tej paczce występują wyłącznie informacje potwierdzone pomiarem lub wpisem rejestru.

1. Wersja 2.4, środowisko `dzwiek/glos`, backend programu `phonemize`.
2. Podpolecenia `tokenize` i `profile`; opcje `--profile` i `--mapping`.
3. Bez profilu każdy znak jest osobną jednostką.
4. Z profilem dwuznaki są składane; grafemy spoza profilu dają znaki zastępcze.
5. Kolumna wskazana w `--mapping` musi istnieć w profilu.

Czego paczka nie twierdzi: nie opisuje działania `profile` i nie podaje innych opcji.

## 21. Wskazówki dla agenta

1. Zacznij od pytania, czy tekst wymaga profilu, czy wystarczy podział na grafemy.
2. Profil zbuduj od pełnej listy grafem tekstu, aby uniknąć znaków zastępczych.
3. Sprawdź profil na krótkim słowie przed użyciem na dużym tekście.
4. Zapisz w raporcie, że polecenie pochodzi ze środowiska głosu.

## 22. Raport z użycia

Raport dla właściciela zawiera: polecenie, profil i kolumnę docelową, tekst wejściowy, wynik, informację o znakach
zastępczych oraz rekomendowany następny krok.

## 23. Procedura budowy własnego profilu

1. Zbierz próbkę tekstu, który ma być przetwarzany, i wypisz wszystkie występujące w nim litery.
2. Wypisz dwuznaki i inne ciągi, które mają być jedną jednostką (w polskim zwykle `sz`, `cz`).
3. Utwórz plik TSV z nagłówkiem `Grapheme` i kolumną docelową, na przykład `IPA`.
4. Dla każdej grafemy dopisz wiersz z symbolem docelowym.
5. Sprawdź profil na krótkim słowie: `echo 'szczaw' | segments --profile profil.tsv --mapping IPA tokenize`.
6. Jeżeli w wyniku jest znak zastępczy, dopisz brakującą grafemę.
7. Zapisz profil w katalogu projektu i opisz w raporcie, jakie reguły zawiera.

Do pierwszej wersji możesz użyć `scripts/utworz-profil.sh` i rozbudować plik ręcznie.

## 24. Przykłady zleceń z odpowiedzią

### Podział słowa na grafemy

Zlecenie: „Podziel słowo `szczaw` na litery”. Odpowiedź: `echo 'szczaw' | segments tokenize`, wynik `s z c z a w`.

### Dwuznaki jako jednostki

Zlecenie: „Traktuj sz i cz jako jedną literę”. Odpowiedź: profil z wierszami `sz` i `cz` oraz wywołanie z
`--profile`. Bez wiersza dla pozostałych liter w wyniku pojawią się znaki zastępcze.

### Zapis fonetyczny według własnych reguł

Zlecenie: „Zamień `szczaw` na IPA według mojej tabeli”. Odpowiedź: tabela jako profil TSV z kolumną `IPA`,
wywołanie `segments --profile profil.tsv --mapping IPA tokenize`, wynik `ʂ tʂ a v` przy pełnym profilu.

### Sprawdzenie, czy polecenie jest dostępne

Zlecenie: „Czy mamy `segments`?”. Odpowiedź: `segments tokenize 'abc' >/dev/null 2>&1 && echo segments-dziala`.

## 25. Ograniczenia

| Ograniczenie | Skutek |
|---|---|
| polecenie nie analizuje gramatyki | do lematów i składni użyj `python-nlp-pl` |
| profil jest tworzony ręcznie | trzeba uzupełnić wszystkie grafemy |
| znaki spoza profilu nie są zamieniane | pojawiają się znaki zastępcze |
| zależność środowiska głosu | polecenie może zniknąć po przebudowie środowiska |
| brak opisu podpolecenia `profile` | używaj tylko `tokenize` |
| działanie tylko na danaco-nexus | inne serwery korzystają z serwera MCP |

## 26. Zalecenia dla powtarzalnych zadań

1. Profil trzymaj razem z projektem, aby wynik dało się powtórzyć.
2. Przy większej liczbie tekstów sprawdź na próbce, czy w wyniku nie ma znaków zastępczych.
3. Przy zmianie profilu porównaj wynik na tym samym słowie przed i po zmianie.
4. W skryptach najpierw sprawdź obecność polecenia, aby błąd zależności był czytelny.
5. W raporcie wymień profil i kolumnę docelową, bo od nich zależy wynik.
6. Skrypty paczki traktuj jako punkt wyjścia: nie nadpisują istniejących profili.

## 27. Zależności i bezpieczeństwo środowiska

Polecenie leży w środowisku głosu, z którego korzysta lektor. Dlatego nie instaluj w nim pakietów, nie przebudowuj go
i nie zmieniaj jego plików. Jeżeli potrzebujesz innych bibliotek do przetwarzania tekstu, użyj osobnego środowiska
(`python-nlp-pl` dla analizy polskiego tekstu). Profile i wyniki przechowuj poza środowiskiem głosu.

## 28. Kolejność pracy w typowym zleceniu

| Krok | Działanie | Wynik |
|---|---|---|
| 1 | Sprawdź obecność polecenia (przepis 1) | `segments-dziala` |
| 2 | Ustal, czy potrzebny jest profil | podział na litery albo na grafemy profilu |
| 3 | Przygotuj profil TSV | plik z nagłówkiem `Grapheme` |
| 4 | Sprawdź profil na krótkim słowie | brak znaków zastępczych |
| 5 | Przetwórz właściwy tekst | wynik w katalogu projektu |
| 6 | Zapisz profil i wynik | pliki do powtórzenia pracy |
| 7 | Napisz raport | profil, kolumna, wynik, uwagi |

## 29. Błędy, które zdarzają się najczęściej

| Błąd | Skutek | Zapobieganie |
|---|---|---|
| profil bez nagłówka `Grapheme` | polecenie nie rozpozna profilu | `segmenty-tekstu.sh` sprawdza nagłówek |
| spacje zamiast tabulatorów | kolumny się nie rozdzielą | zapis przez `printf` z `\t` |
| `--mapping` z nazwą spoza nagłówka | błąd kolumny | kopiuj nazwę z nagłówka |
| brak grafem w profilu | znaki zastępcze | pełna lista liter próbki |
| opcje po `tokenize` | opcje ignorowane lub błąd | opcje przed podpoleceniem |
| zapis do katalogu domowego | odmowa zapisu | katalog projektu |

## 30. Co sprawdzić po zakończeniu

1. Wynik na krótkim słowie zgadza się z oczekiwaniem.
2. Plik profilu został zapisany w katalogu projektu.
3. Raport opisuje profil i kolumnę docelową.
4. Środowisko głosu pozostało bez zmian.
5. Żaden plik roboczy nie leży w katalogu domowym ani w `/danaco-nexus/danaco-programs`.

## 31. Licencja programu

- Program `segments` korzysta z licencji wskazanej w metadanych pakietu w środowisku głosu; wpis rejestru jej nie podaje.
- Treść tego skilla: © 2025–2026 Danaco Holding Group Sp. z o.o.

## 32. Powiązane polecenia

Analiza polskiego tekstu: `python-nlp-pl`. Odmiana: `python-tekst-pl`. Trening modelu NLP: `spacy`. Pełna zamiana
tekstu na zapis fonetyczny: `phonemize`.

## 33. Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [references/profil-ortograficzny.md](references/profil-ortograficzny.md) | gdy budujesz profil TSV albo widzisz znaki zastępcze |
| [references/zakres-i-srodowisko.md](references/zakres-i-srodowisko.md) | gdy wybierasz narzędzie albo pytasz o pochodzenie i trwałość polecenia |
| [scripts/utworz-profil.sh](scripts/utworz-profil.sh) | gdy potrzebujesz próbnego profilu |
| [scripts/segmenty-tekstu.sh](scripts/segmenty-tekstu.sh) | gdy dzielisz tekst z profilem lub bez |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `segments` · danaco-id-0452 · plik `SKILL.md`
