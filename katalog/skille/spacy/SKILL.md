---
name: spacy
description: "spacy: spaCy 3.8 CLI (3.8.16) ze środowiska dzwiek/glos (Kokoro) do treningu, oceny, pakowania i walidacji potoków NLP; podpolecenia info, validate, download, apply, assemble, convert, train, evaluate, package, pretrain, init, debug, benchmark, project. Zainstalowany jest tylko angielski model en_core_web_sm; polski model pl_core_news_lg jest w python-nlp-pl i uruchamia się przez python-nlp-pl -m spacy. Sięgaj po ten skill przy zleceniach: trening własnego modelu NER w spaCy, konfiguracja treningu spacy init config, sprawdź zainstalowane potoki spacy info, dane treningowe .spacy z przykładów. Analiza polskiego tekstu (lematy, encje) to python-nlp-pl."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program spacy (spaCy): MIT"
compatibility: "danaco-nexus: uruchamianie po nazwie spacy; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0454
  program: spacy
  dziedzina: dokumenty
  plik: SKILL.md
  wersja-programu: "3.8.16"
---

# spacy — trening i obsługa potoków NLP

Polecenie `spacy` to interfejs wiersza poleceń biblioteki spaCy (3.8.16): trening, ocena, pakowanie i walidacja
potoków NLP. Pochodzi ze środowiska głosu `/danaco-nexus/danaco-programs/dzwiek/glos/srodowisko` (Kokoro) i ma zainstalowany tylko
angielski model `en_core_web_sm` (3.8.0). Polski model `pl_core_news_lg` jest w środowisku `python-nlp-pl`.

Najważniejsza wiedza: do analizy polskiego tekstu (lematy, części mowy, encje) użyj `python-nlp-pl`, a nie `spacy`;
w środowisku głosu nie instaluj modeli (`spacy download`) ani pakietów, bo psujesz lektora; trening przyjmuje dane
`.spacy` (DocBin), a CoNLL-U i JSON zamieniasz wcześniej poleceniem `spacy convert`.

Ten plik jest rdzeniem paczki: mówi, kiedy użyć `spacy`, jak go uruchamiać, jakie są pułapki i gdzie szukać
szczegółów. Pliki tematyczne i skrypty są wymienione w sekcji „Pliki paczki” na końcu.

## 1. Do czego służy `spacy`

- Trening własnego modelu NER.
- Konfiguracja treningu (`spacy init config`).
- Sprawdzenie zainstalowanych potoków (`spacy info`).
- Ocena, pakowanie i diagnostyka potoków.
- Zamiana danych na format `.spacy` (`spacy convert`).

## 2. Kiedy inny program zamiast `spacy`

| Zadanie | Program | Dlaczego |
|---|---|---|
| Analiza polskiego tekstu: lematy, części mowy, encje | `python-nlp-pl` | tam jest `pl_core_news_lg` i Stanza |
| Polecenie spaCy z polskim modelem | `python-nlp-pl -m spacy ...` | środowisko z modelem polskim |
| Grafemy i profile ortograficzne | `segments` | osobne polecenie |

Wybierz `spacy`, gdy masz dane i chcesz wytrenować, ocenić lub spakować model.

## 3. Instalacja i ścieżki na serwerze

| Rzecz | Wartość |
|---|---|
| Polecenie | `spacy`, plik `/danaco-nexus/danaco-programs/bin/spacy` |
| Wersja | spaCy 3.8.16 |
| Środowisko | `/danaco-nexus/danaco-programs/dzwiek/glos/srodowisko` (Kokoro) |
| Zainstalowany potok | `en_core_web_sm` 3.8.0 |
| Dział | dokumenty |
| Wywołanie | `spacy init config config.cfg --lang pl --pipeline ner` |
| Test działania | `spacy info >/dev/null 2>&1` |
| Powiązane | `python-nlp-pl`, `segments` |
| Serwer | tylko danaco-nexus |

Polecenie przyszło jako zależność środowiska głosu i może zniknąć przy jego przebudowie. Wyniki i dane zapisuj w
katalogu projektu albo w `$TMPDIR`. Katalog domowy konta jest zamknięty do zapisu, a `/danaco-nexus/danaco-programs` służy tylko do
odczytu.

## 4. Szybki start

```bash
# opcja-spoza-pomocy: --lang — wpis rejestru spacy (wywołanie)
# opcja-spoza-pomocy: --pipeline — wpis rejestru spacy (wywołanie)
spacy info
spacy init config config.cfg --lang pl --pipeline ner
```

Pierwsze polecenie wypisuje wersję i potoki, drugie tworzy plik konfiguracji treningu NER dla polskiego.

## 5. Podpolecenia

| Podpolecenie | Zadanie |
|---|---|
| `info` | wersja i zainstalowane potoki |
| `validate` | kontrola potoków (nie uruchamiane w tej paczce) |
| `download` | pobranie modelu (nie uruchamiaj) |
| `apply`, `assemble` | zastosowanie potoku, złożenie z konfiguracji |
| `convert` | zamiana formatów danych na `.spacy` |
| `train`, `evaluate` | trening i ocena |
| `package`, `pretrain` | pakowanie, wstępny trening |
| `init`, `debug`, `benchmark`, `project` | konfiguracja, diagnostyka, pomiary, projekty |

Szczegóły: `references/podpolecenia-spacy.md`.

## 6. Cztery pułapki

1. **Tylko angielski model.** Polecenie `spacy` zna `en_core_web_sm`; polski model jest w `python-nlp-pl`.
2. **Środowisko głosu.** Nie uruchamiaj `spacy download` i nie instaluj pakietów, bo psujesz lektora.
3. **Format danych.** Trening przyjmuje `.spacy` (DocBin); CoNLL-U i JSON zamień `spacy convert`.
4. **Wolny trening.** Na procesorze trening trwa długo; dane i wyniki zapisuj w katalogu projektu.

## 7. Zmierzone wyniki

| Wywołanie | Wynik |
|---|---|
| `spacy info` | spaCy 3.8.16, potok `en_core_web_sm` (3.8.0), lokalizacja w środowisku głosu |
| `spacy init config config.cfg --lang pl --pipeline ner` | konfiguracja treningu dla polskiego i komponentu NER |
| start polecenia | nieszkodliwe ostrzeżenie o przestarzałym `torch.jit.script` |

## 8. Skrypty paczki

| Skrypt | Argumenty | Działanie |
|---|---|---|
| `scripts/utworz-docbin.py` | `DANE.json WYJŚCIE.spacy [--jezyk KOD]` | zamienia przykłady NER z JSON na DocBin (uruchamiany przez `python-nlp-pl`) |
| `scripts/przygotuj-konfiguracje.sh` | `PLIK.cfg [JĘZYK [POTOK]]` | tworzy konfigurację treningu; nie nadpisuje pliku |
| `scripts/trenuj-model.sh` | `KONF.cfg TRENING.spacy ROZWÓJ.spacy KATALOG` | sprawdza pliki i uruchamia `spacy train` |

## 9. Przepisy

Wszystkie przepisy działają w pustym katalogu i same tworzą dane próbne. Zmienna `SKILL_DIR` wskazuje katalog tej
paczki. Trening nie jest uruchamiany w przepisach, bo trwa długo.

### Przepis 1: test działania

```bash przepis
spacy info >/dev/null 2>&1 && echo spacy-dziala
# oczekiwane: spacy-dziala
# limit: 300
```

### Przepis 2: wersja i potoki

```bash przepis
spacy info
# oczekiwane: 3.8.16
# oczekiwane: en_core_web_sm
# limit: 300
```

### Przepis 3: konfiguracja treningu NER dla polskiego

```bash przepis
# opcja-spoza-pomocy: --lang — wpis rejestru spacy (wywołanie)
# opcja-spoza-pomocy: --pipeline — wpis rejestru spacy (wywołanie)
spacy init config config.cfg --lang pl --pipeline ner >/dev/null 2>&1
grep -q 'lang = "pl"' config.cfg && echo konfiguracja-pl
# oczekiwane: konfiguracja-pl
# limit: 300
```

### Przepis 4: skrypt tworzący konfigurację

```bash przepis
bash $SKILL_DIR/scripts/przygotuj-konfiguracje.sh config.cfg pl ner 2>&1 | tail -n 1
# oczekiwane: język pl, potok ner
# limit: 300
```

### Przepis 5: skrypt nie nadpisuje konfiguracji

```bash przepis
printf 'istnieje\n' > config.cfg
bash $SKILL_DIR/scripts/przygotuj-konfiguracje.sh config.cfg 2>&1 || true
# oczekiwane: plik już istnieje: config.cfg
```

### Przepis 6: polski model przez python-nlp-pl

```bash przepis
python-nlp-pl -m spacy info
# oczekiwane: pl_core_news_lg
# limit: 300
```

### Przepis 7: przykłady NER do pliku DocBin

```bash przepis
cat > dane.json <<'JSON'
[
  {"tekst": "Jan Kowalski pracuje w Orlenie.", "encje": [[0, 12, "osoba"], [23, 30, "firma"]]},
  {"tekst": "Anna mieszka w Płocku.", "encje": [[0, 4, "osoba"], [15, 21, "miasto"]]}
]
JSON
python-nlp-pl $SKILL_DIR/scripts/utworz-docbin.py dane.json train.spacy
# oczekiwane: zapisano train.spacy (2 dokumentów)
# limit: 300
```

### Przepis 8: skrypt treningu odmawia pracy bez plików

```bash przepis
bash $SKILL_DIR/scripts/trenuj-model.sh brak.cfg a.spacy b.spacy model 2>&1 || true
# oczekiwane: brak pliku: brak.cfg
```

### Przepis 9: pełny trening

```bash przepis-bez-uruchomienia
# powód: trening na procesorze trwa długo i wymaga własnych danych treningowych i rozwojowych
# opcja-spoza-pomocy: --paths.train — wpis rejestru spacy (wywołanie)
# opcja-spoza-pomocy: --paths.dev — wpis rejestru spacy (wywołanie)
spacy train config.cfg --paths.train train.spacy --paths.dev dev.spacy -o model
```

### Przepis 10: pobranie modelu

```bash przepis-bez-uruchomienia
# powód: pobiera model z sieci i zmienia środowisko głosu, co psuje lektora
spacy download en_core_web_md
```

## 10. Wzorce użycia

| Chcę | Zapis |
|---|---|
| sprawdzić potoki | `spacy info` |
| konfigurację treningu | `spacy init config config.cfg --lang pl --pipeline ner` |
| dane `.spacy` z przykładów | `python-nlp-pl $SKILL_DIR/scripts/utworz-docbin.py dane.json train.spacy` |
| trening | `bash $SKILL_DIR/scripts/trenuj-model.sh config.cfg train.spacy dev.spacy model` |
| zamianę CoNLL-U na `.spacy` | `spacy convert` |
| spaCy z polskim modelem | `python-nlp-pl -m spacy ...` |

## 11. Najczęstsze pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| brak polskiego modelu | polecenie zna tylko `en_core_web_sm` | `python-nlp-pl -m spacy ...` |
| trening nie startuje | brak plików `.spacy` | `utworz-docbin.py` lub `spacy convert` |
| błąd zakresu encji | zakres nie pokrywa tokenów | popraw indeksy |
| katalog modelu istnieje | ochrona skryptu | nowa nazwa |
| zapis do `~` odrzucony | katalog domowy zamknięty | katalog projektu lub `$TMPDIR` |
| lektor przestał działać | zmieniono środowisko głosu | nie instaluj pakietów w środowisku głosu |

## 12. Weryfikacja wyniku

1. Konfiguracja zawiera język i komponent, o które chodziło.
2. Pliki `.spacy` powstały i mają oczekiwaną liczbę dokumentów.
3. Trening zapisał model w katalogu projektu.
4. Środowisko głosu nie zostało zmienione.
5. Wynik zapisano w katalogu projektu lub `$TMPDIR`.

## 13. Scenariusze zleceń

| Zlecenie | Co zrobić |
|---|---|
| „Wytrenuj własny model NER” | przykłady JSON, `utworz-docbin.py`, `przygotuj-konfiguracje.sh`, `trenuj-model.sh` |
| „Jakie potoki są zainstalowane?” | `spacy info` |
| „Zrób konfigurację treningu dla polskiego” | `spacy init config` |
| „Wyciągnij encje z polskiego tekstu” | `python-nlp-pl` |
| „Zamień CoNLL-U na dane treningowe” | `spacy convert` |
| „Pobierz model” | nie uruchamiaj; polski model jest w `python-nlp-pl` |

## 14. Pytania i odpowiedzi

### Dlaczego `spacy` nie rozumie polskiego?

Środowisko głosu ma tylko `en_core_web_sm`. Polski model jest w `python-nlp-pl`.

### Czy mogę pobrać dodatkowy model?

Nie w tym środowisku: pobieranie zmienia środowisko głosu i psuje lektora.

### W jakim formacie są dane treningowe?

`.spacy` (DocBin). CoNLL-U i JSON zamień poleceniem `spacy convert`, a własne przykłady NER skryptem
`utworz-docbin.py`.

### Czy trening jest szybki?

Na procesorze bywa wolny. Zacznij od małego zbioru, aby sprawdzić przebieg.

### Skąd ostrzeżenie o `torch.jit.script`?

To ostrzeżenie o przestarzałej funkcji przy starcie. Jest nieszkodliwe.

### Jak uruchomić spaCy z polskim modelem?

`python-nlp-pl -m spacy ...`.

## 15. Słownik pojęć

| Pojęcie | Znaczenie w tej paczce |
|---|---|
| potok | zestaw komponentów NLP w modelu |
| NER | rozpoznawanie nazwanych encji |
| DocBin | zbiorczy format dokumentów spaCy, plik `.spacy` |
| konfiguracja | plik `.cfg` opisujący trening |
| zbiór rozwojowy | osobne dane do oceny w trakcie treningu |
| środowisko głosu | środowisko Kokoro, z którego pochodzi polecenie |

## 16. Czego nie robić

1. Nie uruchamiaj `spacy download` ani nie instaluj pakietów w środowisku głosu.
2. Nie używaj `spacy` do analizy polskiego tekstu: `python-nlp-pl`.
3. Nie używaj tego samego pliku jako zbioru treningowego i rozwojowego.
4. Nie zapisuj wyników w katalogu domowym ani w `/danaco-nexus/danaco-programs`.
5. Nie wymyślaj opcji: potwierdzone są podpolecenia z sekcji 5 oraz opcje z przepisów.
6. Nie uruchamiaj treningu bez planu czasu i miejsca na wyniki.
7. Nie nadpisuj istniejącego katalogu modelu.
8. Nie zakładaj, że polecenie przetrwa przebudowę środowiska głosu.

## 17. Lista kontrolna przed oddaniem wyniku

| Krok | Pytanie | Odpowiedź |
|---|---|---|
| 1 | Czy zadanie wymaga treningu, czy analizy tekstu? | trening: `spacy`; analiza: `python-nlp-pl` |
| 2 | Czy dane są w formacie `.spacy`? | tak |
| 3 | Czy zbiór rozwojowy jest osobny? | tak |
| 4 | Czy wyniki leżą w katalogu projektu? | tak |
| 5 | Czy środowisko głosu pozostało bez zmian? | tak |
| 6 | Czy raport wymienia język, potok i dane? | tak |

## 18. Rozwiązywanie problemów krok po kroku

### Brak polskich wyników

1. Sprawdź, czy używasz `spacy`, a nie `python-nlp-pl`.
2. Użyj `python-nlp-pl -m spacy ...`.

### Błąd danych treningowych

1. Sprawdź format: `.spacy`.
2. Przekształć dane przez `spacy convert` albo `utworz-docbin.py`.

### Błąd zakresu encji

1. Sprawdź indeksy znaków w JSON.
2. Dopasuj zakres do granic tokenów.

### Polecenie nie istnieje

1. Środowisko głosu mogło zostać przebudowane.
2. Sprawdź `spacy info` i plik w `/danaco-nexus/danaco-programs/bin`.

## 19. Dane i miejsca zapisu

| Rzecz | Miejsce | Uwagi |
|---|---|---|
| przykłady, pliki `.spacy`, konfiguracja | katalog projektu | tworzy użytkownik lub skrypty |
| modele | katalog projektu | wynik treningu |
| polecenie | `/danaco-nexus/danaco-programs/bin/spacy` | tylko do odczytu |
| środowisko | `/danaco-nexus/danaco-programs/dzwiek/glos/srodowisko` | nie zmieniać |

## 20. Zakres wiedzy potwierdzonej

W tej paczce występują wyłącznie informacje potwierdzone pomiarem lub wpisem rejestru.

1. Wersja spaCy 3.8.16, środowisko głosu, potok `en_core_web_sm` 3.8.0.
2. Podpolecenia: `info`, `validate`, `download`, `apply`, `assemble`, `convert`, `train`, `evaluate`, `package`,
   `pretrain`, `init`, `debug`, `benchmark`, `project`.
3. Polski model jest w `python-nlp-pl` i działa przez `python-nlp-pl -m spacy ...`.
4. Trening przyjmuje dane `.spacy`.
5. Przy starcie pojawia się nieszkodliwe ostrzeżenie o `torch.jit.script`.

Czego paczka nie twierdzi: nie opisuje opcji podpoleceń poza użytymi w przepisach.

## 21. Wskazówki dla agenta

1. Najpierw ustal, czy zlecenie to trening, czy analiza tekstu.
2. Dla treningu zacznij od małych danych, aby sprawdzić przebieg.
3. Skrypty paczki sprawdzają pliki i nie nadpisują wyników.
4. Zapisz w raporcie język, potok i sposób przygotowania danych.

## 22. Procedura treningu własnego modelu NER

1. Przygotuj przykłady w JSON: tekst i zakresy encji (`references/trening-wlasnego-ner.md`).
2. Zamień przykłady na `train.spacy` i `dev.spacy` skryptem `utworz-docbin.py`.
3. Utwórz konfigurację skryptem `przygotuj-konfiguracje.sh`.
4. Uruchom trening skryptem `trenuj-model.sh` w katalogu projektu.
5. Oceń model na danych rozwojowych i opisz wynik w raporcie.
6. Zachowaj dane, konfigurację i model w katalogu projektu.

## 23. Przykłady zleceń z odpowiedzią

### Konfiguracja treningu

Zlecenie: „Przygotuj konfigurację NER dla polskiego”. Odpowiedź: `spacy init config config.cfg --lang pl --pipeline ner`
albo skrypt `przygotuj-konfiguracje.sh`.

### Dane treningowe z przykładów

Zlecenie: „Mam kilkadziesiąt zdań z oznaczonymi firmami”. Odpowiedź: JSON z zakresami, `utworz-docbin.py`, osobny plik
rozwojowy.

### Sprawdzenie potoków

Zlecenie: „Jaki model jest zainstalowany?”. Odpowiedź: `spacy info`, czyli `en_core_web_sm`; polski model w
`python-nlp-pl`.

## 24. Ograniczenia

| Ograniczenie | Skutek |
|---|---|
| tylko angielski model w środowisku głosu | polski przez `python-nlp-pl` |
| zakaz instalacji w środowisku głosu | brak `spacy download` |
| wolny trening na procesorze | planuj czas |
| zależność środowiska głosu | polecenie może zniknąć |
| działanie tylko na danaco-nexus | inne serwery przez serwer MCP |

## 25. Zalecenia dla powtarzalnych zadań

1. Dane, konfigurację i model trzymaj razem w katalogu projektu.
2. Przy zmianie danych powtórz ocenę na tym samym zbiorze rozwojowym.
3. Skrypty paczki użyj jako szablonu: sprawdzają pliki i nie nadpisują wyników.
4. Nie zmieniaj środowiska głosu: potrzebuje go lektor.
5. W raporcie podaj wersję spaCy i język potoku.

## 26. Kolejność pracy w typowym zleceniu

| Krok | Działanie | Wynik |
|---|---|---|
| 1 | Sprawdź obecność polecenia (przepis 1) | `spacy-dziala` |
| 2 | Ustal, czy to trening, czy analiza | wybór narzędzia |
| 3 | Przygotuj dane `.spacy` | pliki treningowy i rozwojowy |
| 4 | Utwórz konfigurację | plik `.cfg` |
| 5 | Uruchom trening | katalog modelu |
| 6 | Oceń model | wynik oceny |
| 7 | Napisz raport | dane, konfiguracja, wynik, uwagi |

## 27. Raport z użycia

Raport dla właściciela zawiera: polecenie, język i potok, źródło danych, miejsce zapisu modelu, wynik oceny,
napotkane pułapki oraz rekomendowany następny krok.

## 28. Dane treningowe w praktyce

| Zagadnienie | Zalecenie |
|---|---|
| liczba przykładów | zacznij od małego zbioru, aby sprawdzić przebieg, potem zwiększaj |
| podział danych | osobne pliki treningowy i rozwojowy |
| etykiety | jedna spójna lista dla całego zbioru |
| zakresy encji | indeksy znaków zgodne z granicami tokenów |
| format | `.spacy` (DocBin), z JSON przez `utworz-docbin.py` |
| dane obce | CoNLL-U i JSON przez `spacy convert` |
| dane poufne | tylko w katalogu projektu, bez kopiowania poza niego |

## 29. Błędy, które zdarzają się najczęściej

| Błąd | Skutek | Zapobieganie |
|---|---|---|
| analiza polskiego tekstu poleceniem `spacy` | brak polskiego modelu | `python-nlp-pl` |
| `spacy download` | zmiana środowiska głosu | nie uruchamiaj |
| wspólny plik treningowy i rozwojowy | zawyżona ocena | osobne pliki |
| zakres encji poza granicą tokenu | błąd skryptu | popraw indeksy |
| nadpisanie katalogu modelu | utrata modelu | skrypt odmawia pracy |
| zapis do katalogu domowego | odmowa zapisu | katalog projektu |

## 30. Co sprawdzić po zakończeniu

1. Konfiguracja i dane leżą w katalogu projektu.
2. Model zapisano w osobnym katalogu.
3. Raport opisuje język, potok i dane.
4. Środowisko głosu pozostało bez zmian.
5. Żaden plik roboczy nie leży w katalogu domowym ani w `/danaco-nexus/danaco-programs`.

## 31. Licencja programu

- spaCy (polecenie `spacy`): licencja MIT.
- Treść tego skilla: © 2025–2026 Danaco Holding Group Sp. z o.o.

## 32. Powiązane polecenia

Analiza polskiego tekstu i polski model: `python-nlp-pl`. Grafemy i profile ortograficzne: `segments`.

## 33. Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [references/podpolecenia-spacy.md](references/podpolecenia-spacy.md) | gdy szukasz podpolecenia albo wybierasz między `spacy` a `python-nlp-pl` |
| [references/trening-wlasnego-ner.md](references/trening-wlasnego-ner.md) | gdy trenujesz własny model NER z przykładów |
| [scripts/utworz-docbin.py](scripts/utworz-docbin.py) | gdy zamieniasz przykłady JSON na plik `.spacy` |
| [scripts/przygotuj-konfiguracje.sh](scripts/przygotuj-konfiguracje.sh) | gdy tworzysz konfigurację treningu |
| [scripts/trenuj-model.sh](scripts/trenuj-model.sh) | gdy uruchamiasz trening z kontrolą plików |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `spacy` · danaco-id-0454 · plik `SKILL.md`
