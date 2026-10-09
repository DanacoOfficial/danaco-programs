---
name: weasel
description: "weasel (Weasel 1.0, Explosion, środowisko dzwiek/glos): zarządza projektami ML i NLP opisanymi w pliku project.yml – klonuje szablony, pobiera zasoby (assets), uruchamia nazwane kroki i przepływy tylko po zmianie wejść, tworzy README i konfigurację DVC. Sięgaj po weasel przy „uruchom przepływ projektu spaCy z project.yml”, „powtarzalny potok przygotowania danych i treningu modelu”, „dlaczego krok został pominięty (nothing changed)”. Krok bez zmian w deps i outputs jest pomijany, wymusza go --force; python w poleceniach project.yml to interpreter środowiska dzwiek/glos. Ogólny potok z wersjonowaniem to dvc, zadania budowy just albo make."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program weasel (Explosion): MIT"
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-kod, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0915
  program: weasel
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "1.0"
---

# weasel — projekty ML i NLP z project.yml

## Spis treści

1. Do czego służy i kiedy go użyć
2. Kiedy inny program
3. Instalacja i ścieżki na serwerze
4. Podpolecenia i opcje
5. Zasady pracy
6. Przepisy
7. Najczęstsze pułapki
8. Weryfikacja wyniku
9. Licencja programu
10. Procedury krok po kroku
11. Słownik pojęć
12. Najczęstsze pytania
13. Lista kontrolna przed oddaniem
14. Pliki paczki

## 1. Do czego służy i kiedy go użyć

`weasel` w wersji 1.0 (Explosion) zarządza projektami ML i NLP opisanymi w pliku `project.yml`.

Co robi:

- klonuje szablony projektów (`clone`);
- pobiera zasoby, czyli dane projektu (`assets`);
- uruchamia nazwane kroki i przepływy tylko po zmianie wejść (`run`);
- tworzy README z opisu projektu (`document`);
- tworzy konfigurację DVC (`dvc`);
- obsługuje pamięć zdalną (`pull`, `push`).

Dzięki pomijaniu kroków bez zmian powtarzalny potok przygotowania danych i treningu modelu nie powtarza zbędnej pracy.

### Kiedy użyć `weasel`

- uruchomienie przepływu projektu spaCy z `project.yml`;
- powtarzalny potok przygotowania danych i treningu modelu;
- wyjaśnienie, dlaczego krok został pominięty.

### Kiedy nie używać

- Ogólny potok danych z wersjonowaniem: `dvc`.
- Zadania budowy: `just` albo `make`.
- Pojedyncze polecenia spaCy bez projektu: `spacy`.

## 2. Kiedy inny program

| Zadanie | Narzędzie | Uwaga |
|---|---|---|
| ogólny potok danych z wersjonowaniem | `dvc` | `weasel dvc` tworzy konfigurację |
| zadania budowy | `just`, `make` | `weasel` jest dla projektów ML i NLP |
| trening, ewaluacja, pakowanie modeli spaCy | `spacy` | podpolecenia `train`, `evaluate`, `package` |
| polski model spaCy | `python-nlp-pl` | `python-nlp-pl -m spacy …` |
| podział tekstu na grafemy | `segments` | to samo środowisko co `weasel` |

## 3. Instalacja i ścieżki na serwerze

| Co | Wartość |
|---|---|
| Polecenie w `PATH` | `/danaco-nexus/danaco-programs/bin/weasel` |
| Środowisko | `/danaco-nexus/danaco-programs/dzwiek/glos/srodowisko/bin/` |
| Wersja | Weasel 1.0 |
| Opis w rejestrze | `danaco-id-0915`, dział `kod` |
| Wzorce w paczce | `assets/project-probny.yml`, `assets/project-licznik.yml` |

### Gdzie działa

- Program działa wyłącznie na danaco-nexus.
- Uruchamiasz go po nazwie w Bash albo przez narzędzie `uruchom` serwera MCP `danaco-kod`.
- Polecenia wykonuje się w katalogu z `project.yml`.
- To skrypt pakietu ze środowiska `dzwiek/glos` (zależność spaCy), nie celowo zainstalowane narzędzie; może zniknąć przy przebudowie środowiska.
- `weasel assets` i `weasel clone` pobierają dane i szablony z sieci (GitHub).

## 4. Podpolecenia i opcje

| Podpolecenie | Do czego |
|---|---|
| `clone` | klonuje szablon projektu |
| `assets` | pobiera zasoby opisane w `project.yml` |
| `run NAZWA` | uruchamia krok albo przepływ |
| `run all` | uruchamia przepływ `all` |
| `document` | tworzy README z opisu projektu |
| `dvc` | tworzy konfigurację DVC |
| `pull`, `push` | pamięć zdalna |

### Opcje

| Opcja | Działanie |
|---|---|
| `--force` | wykonuje krok mimo braku zmian (`weasel run krok --force`) |
| `--help` | pomoc polecenia lub podpolecenia |

Opisy `project.yml`, pomijania kroków i interpretera: `references/project-yml-i-kroki.md`.

### Wzorce wywołań

Zasoby i cały przepływ:

```
weasel assets && weasel run all
```

Pojedynczy krok:

```
weasel run krok
```

Wymuszenie kroku bez zmian:

```
weasel run krok --force
```

Pomoc:

```
weasel --help
```

### Scenariusze

#### Scenariusz A: nowy potok przygotowania danych

- Cel: powtarzalnie przygotować dane do treningu.
- Działanie: kroki w `project.yml`, każdy z `deps` i `outputs`, przepływ `all`.
- Efekt: po zmianie danych wykonują się tylko zależne kroki.

#### Scenariusz B: krok „nie chce się wykonać”

- Objaw: komunikat `Skipping 'krok': nothing changed`.
- Przyczyna: zmiany w pliku, który nie jest w `deps`, albo brak zmian.
- Działanie: dodaj plik do `deps` lub wymuś krok `--force`.

#### Scenariusz C: krok nie widzi biblioteki

- Objaw: błąd importu w skrypcie kroku.
- Przyczyna: `python` to interpreter środowiska `dzwiek/glos`.
- Działanie: pełna ścieżka interpretera projektu w poleceniu kroku.

#### Scenariusz D: projekt z szablonu

- Działanie: `weasel clone`, potem `weasel assets`, potem `weasel run all`.
- Uwaga: dwa pierwsze polecenia wymagają sieci.

### Przykładowa struktura katalogu projektu

| Element | Rola |
|---|---|
| `project.yml` | opis kroków, przepływów i zasobów |
| katalog z danymi | wejścia kroków (`deps`) |
| katalog z wynikami | wyjścia kroków (`outputs`) |
| `README.md` | dokumentacja z `weasel document` |
| konfiguracja DVC | wynik `weasel dvc`, jeśli używasz wersjonowania |

## 5. Zasady pracy

- **Katalog projektu.** Wszystkie polecenia w katalogu z `project.yml`.
- **`deps` i `outputs` w każdym kroku.** Pomijanie działa na ich podstawie.
- **Interpreter jawnie.** `python` w poleceniach to interpreter środowiska `dzwiek/glos`; dla bibliotek projektu podaj pełną ścieżkę.
- **Sieć tylko dla `assets` i `clone`.** Resztę wykonasz lokalnie.
- **Wymuszaj świadomie.** `--force` uruchamia krok niezależnie od zmian.
- **Polski model przez `python-nlp-pl`.** Polecenie `spacy` z tego środowiska ma tylko angielski model.
- **Dane i wyniki w katalogu projektu.** Nie w katalogu domowym.

## 6. Przepisy

Przepisy działają w pustym katalogu i kopiują wzorce `project.yml` z `assets/`.

### 6.1. Próba działania z rejestru

```bash przepis
weasel --help > /dev/null 2>&1 && echo weasel-dziala
# oczekiwane: weasel-dziala
```

### 6.2. Lista podpoleceń

```bash przepis
weasel --help 2>&1 | awk '/clone|assets|run|document|dvc|pull|push/ {n++} END {if (n >= 7) print "podpolecenia-sa"}'
# oczekiwane: podpolecenia-sa
```

### 6.3. Brak pliku project.yml

```bash przepis
mkdir pusty && cd pusty
weasel run all 2>&1 | awk '/project.yml/ {print "brak-project-yml"; exit}'
# oczekiwane: brak-project-yml
```

### 6.4. Przepływ wykonuje krok

```bash przepis
cp "$SKILL_DIR/assets/project-probny.yml" project.yml
weasel run all > /dev/null 2>&1
test -s wynik.txt && echo wynik-powstal
# oczekiwane: wynik-powstal
```

### 6.5. Drugie uruchomienie pomija krok

```bash przepis
cp "$SKILL_DIR/assets/project-probny.yml" project.yml
weasel run all > /dev/null 2>&1
weasel run all 2>&1 | awk '/nothing changed/ {print "pominieto"; exit}'
# oczekiwane: pominieto
```

Krok bez zmian w `deps` i `outputs` nie jest wykonywany drugi raz.

### 6.6. Wymuszenie kroku

```bash przepis
cp "$SKILL_DIR/assets/project-licznik.yml" project.yml
weasel run all > /dev/null 2>&1
weasel run all > /dev/null 2>&1
echo "po pominieciu: $(wc -l < licznik.txt)"
# opcja-spoza-pomocy: --force — źródło: opis programu w rejestrze (weasel run krok --force)
weasel run krok --force > /dev/null 2>&1
echo "po wymuszeniu: $(wc -l < licznik.txt)"
# oczekiwane: po pominieciu: 1
# oczekiwane: po wymuszeniu: 2
```

### 6.7. Pomoc podpolecenia run

```bash przepis
weasel run --help > /dev/null 2>&1 && echo pomoc-run
# oczekiwane: pomoc-run
```

### 6.8. Zasoby z sieci

```bash przepis-bez-uruchomienia
# powód: weasel assets pobiera dane z sieci (GitHub), a w katalogu przepisu nie ma project.yml z zasobami
weasel assets && weasel run all
```

### 6.9. Klonowanie szablonu

```bash przepis-bez-uruchomienia
# powód: weasel clone pobiera szablon projektu z GitHuba
weasel clone nazwa-szablonu projekt-szablonowy
```

## 7. Najczęstsze pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Skipping 'krok': nothing changed` | krok bez zmian w `deps` i `outputs` | `weasel run krok --force` albo dodaj skrypt do `deps` |
| import w skrypcie kroku nie działa | `python` to interpreter środowiska `dzwiek/glos` | pełna ścieżka interpretera projektu |
| `weasel assets` kończy się błędem sieci | brak dostępu do sieci | przygotuj zasoby lokalnie |
| brak pliku `project.yml` | zły katalog | przejdź do katalogu projektu |
| `spacy` nie ma polskiego modelu | polecenie z innego środowiska | `python-nlp-pl -m spacy …` |
| polecenie zniknęło z `PATH` | zależność środowiska | uruchom ze środowiska projektu |

## 8. Weryfikacja wyniku

- Po `weasel run all` pliki wyjściowe kroków istnieją i nie są puste.
- Drugie uruchomienie bez zmian zgłasza `nothing changed`.
- Po `--force` krok wykonał się ponownie.
- Pliki wejściowe i wyjściowe leżą w katalogu projektu.
- Zasoby z sieci pobrano świadomie, z wiedzą o źródle.

## 9. Licencja programu

Weasel (Explosion) jest udostępniany na licencji MIT.

Licencja zezwala na dowolne użycie, w tym komercyjne.
Nie dotyczy projektów, które uruchamiasz.

## 10. Procedury krok po kroku

### 10.1. Nowy projekt z jednym krokiem

1. Utwórz katalog projektu i plik `project.yml` według `assets/project-probny.yml`.
2. Zdefiniuj krok z `script` i `outputs`.
3. Zdefiniuj przepływ `all`.
4. Uruchom `weasel run all` i sprawdź plik wynikowy.
5. Uruchom ponownie i potwierdź pominięcie.

### 10.2. Dodanie kroku zależnego od danych

1. Dopisz krok do `commands` z `deps` (plik wejściowy) i `outputs`.
2. Dodaj krok do przepływu `all`.
3. Uruchom `weasel run all`.
4. Zmień plik wejściowy i sprawdź, że wykonał się tylko zależny krok.

### 10.3. Wymuszenie kroku

1. Sprawdź, dlaczego krok został pominięty (`nothing changed`).
2. Jeśli powodem jest nieuwzględniony plik, dodaj go do `deps`.
3. Jeśli trzeba wykonać krok teraz, użyj `weasel run krok --force`.

### 10.4. Pobranie zasobów

1. Sprawdź, że serwer ma dostęp do sieci.
2. Uruchom `weasel assets` w katalogu projektu.
3. Sprawdź pobrane pliki.
4. Bez sieci przygotuj zasoby lokalnie i wskaż je w projekcie.

### 10.5. Dokumentacja projektu

1. Uzupełnij `title` i `help` kroków w `project.yml`.
2. Uruchom `weasel document`.
3. Sprawdź README i dołącz je do projektu.

### 10.6. Projekt spaCy z polskim modelem

1. Opisz w kroku wywołanie polskiego modelu przez środowisko `python-nlp-pl`.
2. Dla treningu użyj poleceń spaCy w krokach.
3. Podaj `deps` i `outputs` kroków treningu.
4. Uruchom `weasel run all`.

### 10.7. Diagnoza pominiętego kroku

1. Przeczytaj komunikat: `Skipping 'krok': nothing changed`.
2. Sprawdź, czy zmieniony plik jest na liście `deps` kroku.
3. Jeśli nie, dodaj go do `deps`.
4. Jeśli plik jest, a zmiana jest pożądana, uruchom z `--force`.
5. Po wykonaniu sprawdź pliki z `outputs`.

### 10.8. Przeniesienie projektu na inny serwer

1. Skopiuj katalog projektu z `project.yml` i danymi.
2. Sprawdź, czy środowisko ma `weasel` i potrzebne biblioteki.
3. Uruchom `weasel assets`, jeśli zasoby mają być pobrane ponownie.
4. Uruchom `weasel run all` i sprawdź wyniki.

### 10.9. Wersjonowanie danych

1. Uruchom `weasel dvc`, aby wygenerować konfigurację DVC.
2. Skonfiguruj pamięć zdalną.
3. Użyj `weasel push` i `weasel pull` do wymiany wyników.
4. Dla ogólnych potoków rozważ samo `dvc`.

## 11. Słownik pojęć

| Pojęcie | Znaczenie |
|---|---|
| `project.yml` | plik opisu projektu: kroki, przepływy, zasoby |
| krok (`command`) | nazwane polecenie projektu |
| przepływ (`workflow`) | uporządkowana lista kroków |
| `deps` | pliki wejściowe kroku |
| `outputs` | pliki wyjściowe kroku |
| zasoby (`assets`) | dane pobierane do projektu |
| DVC | system wersjonowania danych i potoków |
| `nothing changed` | komunikat o pominięciu kroku bez zmian |
| Explosion | autor spaCy i Weasel |

## 12. Najczęstsze pytania

**Dlaczego krok został pominięty?**
Nie zmieniły się jego `deps` i `outputs`. Wymuś `--force` albo uzupełnij `deps`.

**Gdzie uruchamiać `weasel`?**
W katalogu z `project.yml`.

**Jaki Python wykonuje polecenia kroków?**
Interpreter środowiska `dzwiek/glos`.

**Czy `weasel` potrzebuje sieci?**
Tylko `assets` i `clone`.

**Czy mogę użyć polskiego modelu spaCy w kroku?**
Tak, przez środowisko `python-nlp-pl`.

**Jak przygotować README projektu?**
`weasel document`.

**Czym różni się od `dvc`?**
`dvc` jest ogólny i wersjonuje dane; `weasel` prowadzi projekty ML i NLP z `project.yml`.

**Co robi `weasel dvc`?**
Tworzy konfigurację DVC dla projektu.

**Jak sprawdzić podpolecenia?**
`weasel --help` oraz `weasel PODPOLECENIE --help`.

**Czy mogę uruchomić pojedynczy krok?**
Tak: `weasel run NAZWA`.

**Czy przepływ może mieć inną nazwę niż `all`?**
Tak, nazwę podajesz w `weasel run NAZWA`; w tej paczce używamy `all`.

**Gdzie trzymać wyniki kroków?**
W katalogu projektu, wskazane w `outputs`.

**Czy zmiana skryptu kroku wymusza jego wykonanie?**
Tylko jeśli skrypt jest w `deps`; inaczej użyj `--force`.

**Jak uniknąć pobrań z sieci?**
Przygotuj zasoby lokalnie i nie uruchamiaj `assets` ani `clone`.

**Czy `weasel` działa bez `spacy`?**
Tak, jest osobnym programem; spaCy jest typowym zastosowaniem.

**Czy mogę dopisać kolejne kroki do istniejącego przepływu?**
Tak, dopisz krok do `commands` i dodaj jego nazwę do przepływu w `workflows`.

**Co się stanie po usunięciu pliku z `outputs`?**
Krok nie będzie uznany za aktualny i wykona się przy następnym uruchomieniu.

**Jak sprawdzić, które kroki są w projekcie?**
Przeczytaj sekcję `commands` w `project.yml`; opis kroków zawiera pole `help`.

**Czy komunikat o pominięciu jest błędem?**
Nie. To normalne zachowanie przy braku zmian wejść.

**Czy `weasel` wymaga uprawnień roota?**
Nie. Pracuje w katalogu projektu na koncie użytkownika.

## 13. Lista kontrolna przed oddaniem

- [ ] Polecenia uruchomiono w katalogu z `project.yml`.
- [ ] Każdy krok ma `deps` i `outputs`.
- [ ] Interpreter w krokach podano świadomie.
- [ ] Pobrania z sieci wykonano świadomie.
- [ ] Pomijanie kroków sprawdzono drugim uruchomieniem.
- [ ] Pliki wynikowe leżą w katalogu projektu.
- [ ] Przepływ `all` zawiera kroki w kolejności wykonania.
- [ ] Skrypty kroków, które się zmieniają, są na liście `deps` albo kroki wymuszane `--force`.
- [ ] Polski model spaCy uruchamiany przez środowisko `python-nlp-pl`.
- [ ] README projektu wygenerowano po ostatniej zmianie `project.yml`.
- [ ] Zasoby z sieci pobrano tylko z zaufanego źródła.
- [ ] Konfigurację DVC wygenerowano tylko wtedy, gdy dane są wersjonowane.
- [ ] Pliki próbne z `$TMPDIR` usunięto poleceniem `rm`.

## 14. Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [references/project-yml-i-kroki.md](references/project-yml-i-kroki.md) | gdy piszesz `project.yml`, wyjaśniasz pominięcie kroku albo ustalasz interpreter |
| [references/polecenia-i-siec.md](references/polecenia-i-siec.md) | gdy wybierasz podpolecenie, planujesz pobrania z sieci albo porównujesz z `dvc`, `just`, `make` |
| [references/srodowiska-spacy-i-modele.md](references/srodowiska-spacy-i-modele.md) | gdy projekt używa spaCy, polskiego modelu albo gdy brakuje modelu w poleceniu `spacy` |
| [assets/project-probny.yml](assets/project-probny.yml) | gdy potrzebny jest najmniejszy projekt z jednym krokiem |
| [assets/project-licznik.yml](assets/project-licznik.yml) | gdy trzeba pokazać pomijanie kroku i opcję `--force` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `weasel` · danaco-id-0915 · plik `SKILL.md`
