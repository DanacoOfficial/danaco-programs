---
skill: weasel
danaco-id: danaco-id-0915
program: weasel
plik: references/srodowiska-spacy-i-modele.md
temat: "Środowiska weasel, spacy i segments, odrębność od python-nlp-pl, polski model pl_core_news_lg, przebieg treningu własnego modelu NER"
---

# Środowiska, spaCy i modele

**Kiedy czytać ten plik.** Sięgnij po niego, gdy projekt `weasel` ma uruchamiać polecenia spaCy, gdy brakuje polskiego modelu w poleceniu `spacy` albo gdy musisz wiedzieć, w jakim środowisku działa który program. Fakty z opisu w skillu `python-nlp-pl` i rejestru.

## Trzy polecenia w osobnym środowisku

- Polecenia `spacy`, `weasel` i `segments` leżą w środowisku `/danaco-nexus/danaco-programs/dzwiek/glos/srodowisko/bin/`.
- Nie widzą modeli z `python-nlp-pl`.
- Polecenie `spacy` z tego środowiska ma tylko angielski model `en_core_web_sm` (w próbie: `spacy info` pokazał `en_core_web_sm 3.8.0`).
- Polski model `pl_core_news_lg` uruchamia się przez środowisko skillu `python-nlp-pl`: `python-nlp-pl -m spacy …`.

## Wnioski dla projektu weasel

- `python` w poleceniach `project.yml` to interpreter środowiska `dzwiek/glos`, nie środowiska `python-nlp-pl`.
- Krok korzystający z polskiego modelu musi wywołać interpreter z modelem pełną ścieżką albo przez komendę `python-nlp-pl`.
- Pliki wejściowe i wyjściowe kroków trzymaj w katalogu projektu.

## spaCy w skrócie

Polecenie `spacy` (3.8.16) ma podpolecenia: `info`, `validate`, `download`, `apply`, `assemble`, `convert`, `train`, `evaluate`, `package`, `pretrain`, `init`, `debug`, `benchmark`, `project`.

Typowy przebieg własnego modelu NER:

```
spacy init config config.cfg --lang pl --pipeline ner
spacy train config.cfg --paths.train train.spacy --paths.dev dev.spacy -o model
```

- Na starcie pojawia się ostrzeżenie o przestarzałym `torch.jit.script`; jest nieszkodliwe.
- Trening na procesorze bywa wolny.
- Dane i wyniki zapisuje się w katalogu projektu.

## Jak złożyć to w projekt weasel

1. Opisz kroki przygotowania danych i treningu w `project.yml` (`commands`).
2. Dla każdego kroku podaj `deps` i `outputs`, żeby `weasel` pomijał kroki bez zmian.
3. Zdefiniuj przepływ (`workflows`), na przykład `all`, z krokami w kolejności.
4. Uruchom `weasel run all`; po zmianie danych wykonają się tylko kroki zależne od zmienionych plików.
5. Wymuszaj pojedynczy krok opcją `--force`.

## Czego nie robić

- Nie zakładaj, że `spacy` z `PATH` ma polski model.
- Nie instaluj pakietów do środowiska współdzielonego; używaj środowiska projektu.
- Nie uruchamiaj `weasel assets` ani `weasel clone` bez dostępu do sieci.

## Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| brak modelu `pl_core_news_lg` w `spacy` | polecenie z innego środowiska | `python-nlp-pl -m spacy …` |
| krok nie widzi bibliotek projektu | `python` to interpreter środowiska `dzwiek/glos` | pełna ścieżka interpretera projektu |
| trening bardzo wolny | praca na procesorze | ogranicz dane próbne, skróć konfigurację |
| ostrzeżenie o `torch.jit.script` | przestarzałe wywołanie w bibliotece | można zignorować |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `weasel` · danaco-id-0915 · plik `references/srodowiska-spacy-i-modele.md`
