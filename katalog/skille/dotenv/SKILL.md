---
name: dotenv
description: "dotenv: python-dotenv 1.2.3 (środowisko narzedzia) uruchamia polecenie ze zmiennymi z pliku .env (run) oraz czyta, zapisuje i usuwa wpisy tego pliku (list, get, set, unset); opcja -f przed podpoleceniem wskazuje inny plik niż domyślny .env. Sięgaj po ten skill przy zleceniach: uruchom program ze zmiennymi z .env, dopisz albo zmień klucz w .env ze skryptu, usuń klucz z pliku, sprawdź czy w .env brakuje wymaganych kluczy, dlaczego zmienna z pliku nadpisała zmienną ze środowiska, jak załadować .env w Pythonie. Automatyczne ładowanie przy wejściu do katalogu daje direnv, szyfrowane sekrety sops, wersje narzędzi mise."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program dotenv (python-dotenv): BSD-3-Clause"
compatibility: "danaco-nexus: uruchamianie po nazwie dotenv; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0694
  program: dotenv
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "1.2.3 (python-dotenv)"
---

# dotenv — zmienne środowiskowe z pliku .env

Polecenie `dotenv` pracuje na plikach `.env`: uruchamia program ze zmiennymi z takiego pliku (`run`) oraz czyta,
dopisuje i usuwa wpisy (`list`, `get`, `set`, `unset`). Opcja `-f` wskazuje plik inny niż domyślny `.env` z bieżącego
katalogu i musi stać przed podpoleceniem.

Najważniejsza wiedza: `dotenv run` domyślnie nadpisuje zmienne już ustawione w środowisku (`--no-override` zachowuje
istniejące), `list` i `get` wypisują wartości na ekran, a `set` zapisuje wartość w apostrofach. Biblioteka w Pythonie
działa odwrotnie niż polecenie: `load_dotenv()` domyślnie niczego nie nadpisuje.

Ten plik jest rdzeniem paczki: mówi, kiedy użyć `dotenv`, jak go uruchamiać, jakie są pułapki i gdzie szukać
szczegółów. Pliki tematyczne i skrypty są wymienione w sekcji „Pliki paczki” na końcu.

## 1. Do czego służy `dotenv`

- Uruchomienie programu ze zmiennymi środowiskowymi z pliku `.env`.
- Odczyt albo zmiana wartości klucza w `.env` ze skryptu.
- Usuwanie kluczy z pliku.
- Lista wpisów pliku, na przykład `.env.produkcja`.
- Kontrola kompletności kluczy (skrypty paczki, bez wypisywania wartości).

## 2. Kiedy inny program zamiast `dotenv`

| Zadanie | Program | Dlaczego |
|---|---|---|
| Automatyczne ładowanie zmiennych po wejściu do katalogu | `direnv` | `dotenv` działa tylko na żądanie |
| Sekrety zaszyfrowane w repozytorium | `sops` | `dotenv` niczego nie szyfruje |
| Wersje narzędzi wraz ze zmiennymi projektu | `mise` | `dotenv` zarządza wyłącznie plikiem `.env` |
| Ładowanie `.env` we własnym kodzie Pythona | biblioteka `dotenv` | patrz sekcja 11 |

Wybierz `dotenv`, gdy potrzebujesz jednorazowego uruchomienia z plikiem albo zmiany wpisów pliku z poziomu skryptu.

## 3. Instalacja i ścieżki na serwerze

| Rzecz | Wartość |
|---|---|
| Polecenie | `dotenv`, plik `/danaco-nexus/danaco-programs/bin/dotenv` |
| Wersja | python-dotenv 1.2.3 |
| Środowisko | `narzedzia` (`/danaco-nexus/danaco-programs/kod/python/srodowiska/narzedzia`) |
| Dział | kod |
| Wywołanie | `dotenv -f .env.produkcja run python3 app.py` |
| Test działania | `dotenv -f /dev/null list >/dev/null 2>&1` |
| Powiązane | `direnv`, `sops`, `mise` |
| Serwer | tylko danaco-nexus |

Wyniki i pliki robocze zapisuj w katalogu projektu albo w `$TMPDIR`. Katalog domowy konta jest zamknięty do zapisu,
a `/danaco-nexus/danaco-programs` służy tylko do odczytu.

## 4. Szybki start

```bash
printf 'A=1\n' > .env.t
dotenv -f .env.t set B 2
dotenv -f .env.t run sh -c 'echo $A$B'
```

Pierwsze polecenie zakłada plik próbny, drugie dopisuje klucz `B`, trzecie uruchamia powłokę ze zmiennymi z pliku i
wypisuje `12`.

## 5. Podpolecenia

| Podpolecenie | Działanie | Uwaga |
|---|---|---|
| `list` | wypisuje wpisy pliku | wypisuje także wartości |
| `get KLUCZ` | wypisuje wartość klucza | wartość trafia na ekran |
| `set KLUCZ WARTOŚĆ` | dopisuje albo zmienia wpis | wartość w apostrofach |
| `unset KLUCZ` | usuwa wpis | plik pozostaje |
| `run POLECENIE ...` | uruchamia polecenie ze zmiennymi z pliku | domyślnie nadpisuje środowisko |

Szczegóły i przykłady: `references/podpolecenia-i-pliki-env.md`.

## 6. Wybór pliku

Domyślnie `dotenv` czyta `.env` z bieżącego katalogu. Inny plik wskazuje `-f` stojące przed podpoleceniem:
`dotenv -f .env.produkcja list`. Zapis z `-f` po podpoleceniu jest błędny. W skryptach wskazuj plik zawsze jawnie,
aby wynik nie zależał od bieżącego katalogu.

## 7. Cztery pułapki

1. **Wartości na ekranie.** `list` i `get` wypisują wartości; przy sekretach nie używaj ich tam, gdzie wynik trafia do
   logu lub rozmowy.
2. **Domyślny plik.** Bez `-f` polecenie czyta `.env` z bieżącego katalogu.
3. **Nadpisywanie.** `run` nadpisuje zmienne środowiska wartościami z pliku; `--no-override` zachowuje istniejące.
4. **Apostrofy.** `set` zapisuje wartość w apostrofach; apostrofy nie są częścią wartości widzianej przez program.

## 8. Zmierzone wyniki

| Działanie | Wynik |
|---|---|
| `dotenv -f .env.t set B 2`, potem `run sh -c 'echo $A$B'` dla pliku z `A=1` | `12` |
| `dotenv -f .env.t set NOWA_ZMIENNA wartosc123` | wiersz `NOWA_ZMIENNA='wartosc123'` |
| `dotenv -f /dev/null list` | polecenie kończy się bez wypisania wpisów |
| `A=zewn dotenv -f .env.t run sh -c 'echo $A'` przy `A=1` w pliku | `1` (plik wygrywa) |
| to samo z `run --no-override` | `zewn` (środowisko wygrywa) |

## 9. Skrypty paczki

| Skrypt | Argumenty | Działanie |
|---|---|---|
| `scripts/klucze-env.sh` | `[PLIK]` | wypisuje same nazwy kluczy z pliku, bez wartości, posortowane |
| `scripts/porownaj-klucze.sh` | `WZÓR PLIK` | zestawia klucze wzoru z kluczami pliku: `brakuje:`, `nadmiarowy:`; kod 1 przy braku |

Skrypty pomijają komentarze i puste wiersze oraz przedrostek `export`.

## 10. Przepisy

Wszystkie przepisy działają w pustym katalogu i same tworzą dane próbne; nie używają prawdziwych sekretów.
Zmienna `SKILL_DIR` wskazuje katalog tej paczki.

### Przepis 1: test działania

```bash przepis
dotenv -f /dev/null list >/dev/null 2>&1 && echo dotenv-dziala
# oczekiwane: dotenv-dziala
```

### Przepis 2: uruchomienie ze zmiennymi z pliku

```bash przepis
printf 'A=1\n' > .env.t
dotenv -f .env.t set B 2
dotenv -f .env.t run sh -c 'echo $A$B'
# oczekiwane: 12
```

### Przepis 3: zapis wartości w apostrofach

```bash przepis
: > .env.t
dotenv -f .env.t set NOWA_ZMIENNA wartosc123
grep NOWA_ZMIENNA .env.t
# oczekiwane: NOWA_ZMIENNA='wartosc123'
```

### Przepis 4: odczyt jednego klucza

```bash przepis
printf 'A=1\n' > .env.t
dotenv -f .env.t get A
# oczekiwane: 1
```

### Przepis 5: lista wpisów

```bash przepis
printf 'A=1\n' > .env.t
dotenv -f .env.t list
# oczekiwane: A=1
```

### Przepis 6: usunięcie klucza

```bash przepis
printf 'A=1\nB=2\n' > .env.t
dotenv -f .env.t unset B
grep -c '^B=' .env.t || true
# oczekiwane: 0
```

### Przepis 7: plik wygrywa ze środowiskiem

Domyślnie `run` nadpisuje zmienną już ustawioną w środowisku.

```bash przepis
printf 'A=1\n' > .env.t
A=zewn dotenv -f .env.t run sh -c 'echo $A'
# oczekiwane: 1
```

### Przepis 8: środowisko wygrywa z plikiem

Opcja `--no-override` zachowuje wartość już ustawioną w środowisku.

```bash przepis
# opcja-spoza-pomocy: --no-override — wpis rejestru dotenv (Pułapki: --no-override zachowuje istniejące)
printf 'A=1\n' > .env.t
A=zewn dotenv -f .env.t run --no-override sh -c 'echo $A'
# oczekiwane: zewn
```

### Przepis 9: same nazwy kluczy

```bash przepis
printf '# komentarz\nB=2\n\nexport A=1\n' > .env.t
bash $SKILL_DIR/scripts/klucze-env.sh .env.t
# oczekiwane: A
# oczekiwane: B
```

### Przepis 10: brakujące klucze względem wzoru

```bash przepis
printf 'A=\nB=\nC=\n' > .env.wzor
printf 'A=1\nB=2\n' > .env.t
bash $SKILL_DIR/scripts/porownaj-klucze.sh .env.wzor .env.t || true
# oczekiwane: brakuje: C
# oczekiwane: brakujących kluczy: 1
```

### Przepis 11: komplet kluczy

```bash przepis
printf 'A=\nB=\n' > .env.wzor
printf 'A=1\nB=2\n' > .env.t
bash $SKILL_DIR/scripts/porownaj-klucze.sh .env.wzor .env.t
# oczekiwane: komplet kluczy
```

### Przepis 12: biblioteka nie nadpisuje domyślnie

W Pythonie `load_dotenv()` domyślnie zachowuje zmienną ze środowiska.

```bash przepis
printf 'A=1\n' > .env.t
A=zewn /danaco-nexus/danaco-programs/kod/python/srodowiska/narzedzia/bin/python -I -c "import os; from dotenv import load_dotenv; load_dotenv('.env.t'); print(os.environ['A'])"
# oczekiwane: zewn
```

### Przepis 13: biblioteka z override

```bash przepis
printf 'A=1\n' > .env.t
A=zewn /danaco-nexus/danaco-programs/kod/python/srodowiska/narzedzia/bin/python -I -c "import os; from dotenv import load_dotenv; load_dotenv('.env.t', override=True); print(os.environ['A'])"
# oczekiwane: 1
```

### Przepis 14: uruchomienie aplikacji z plikiem produkcyjnym

```bash przepis-bez-uruchomienia
# powód: wymaga prawdziwego pliku .env.produkcja z sekretami i aplikacji app.py, których paczka nie tworzy
dotenv -f .env.produkcja run python3 app.py
```

### Przepis 15: lista pliku z sekretami

```bash przepis-bez-uruchomienia
# powód: wypisałby wartości prawdziwych sekretów na ekran; do kontroli kluczy służy klucze-env.sh
dotenv -f .env.produkcja list
```

## 11. Biblioteka w Pythonie

Biblioteka python-dotenv jest w środowisku `narzedzia`. Interpreter:
`/danaco-nexus/danaco-programs/kod/python/srodowiska/narzedzia/bin/python`.

| Wywołanie | Zachowanie wobec istniejącej zmiennej środowiska |
|---|---|
| `load_dotenv()` | zostaje wartość ze środowiska (`override=False`) |
| `load_dotenv(override=True)` | wygrywa wartość z pliku |

Różni się to od polecenia `dotenv run`, które domyślnie nadpisuje. Szczegóły:
`references/nadpisywanie-i-sekrety.md`.

## 12. Wzorce użycia

| Chcę | Zapis |
|---|---|
| uruchomić program z plikiem | `dotenv -f .env run POLECENIE` |
| zachować zmienne środowiska | `dotenv -f .env run --no-override POLECENIE` |
| dopisać klucz | `dotenv -f .env set KLUCZ wartość` |
| usunąć klucz | `dotenv -f .env unset KLUCZ` |
| odczytać klucz | `dotenv -f .env get KLUCZ` |
| same nazwy kluczy | `bash $SKILL_DIR/scripts/klucze-env.sh .env` |
| kontrola kompletności | `bash $SKILL_DIR/scripts/porownaj-klucze.sh .env.wzor .env` |

## 13. Najczęstsze pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| Sekret w logu | użyto `list` lub `get` | skrypt `klucze-env.sh` |
| Czytany zły plik | brak `-f` | `-f PLIK` przed podpoleceniem |
| `-f` ignorowane | opcja po podpoleceniu | przenieś przed podpolecenie |
| Program widzi wartość z pliku zamiast ze środowiska | domyślne nadpisywanie | `--no-override` |
| `ModuleNotFoundError: dotenv` | zły interpreter | interpreter środowiska `narzedzia` |
| Zapis do `~` odrzucony | katalog domowy zamknięty | katalog projektu lub `$TMPDIR` |
| Wartość z apostrofami w pliku | `set` zapisuje w apostrofach | sprawdź plik po zapisie |

## 14. Weryfikacja wyniku

1. Plik `.env` zawiera oczekiwane klucze (kontrola `klucze-env.sh`).
2. `porownaj-klucze.sh` kończy się komunikatem `komplet kluczy`.
3. Program uruchomiony przez `run` widzi wartości zgodne z przyjętą regułą nadpisywania.
4. Żaden sekret nie trafił na ekran, do logu ani do raportu.
5. Pliki robocze leżą w katalogu projektu lub w `$TMPDIR`.

## 15. Scenariusze zleceń

| Zlecenie | Co zrobić |
|---|---|
| „Uruchom aplikację z konfiguracją z .env.produkcja” | `dotenv -f .env.produkcja run POLECENIE` |
| „Dopisz zmienną do .env” | `dotenv -f .env set KLUCZ wartość` |
| „Usuń klucz z pliku” | `dotenv -f .env unset KLUCZ` |
| „Czy w .env brakuje czegoś?” | `porownaj-klucze.sh .env.wzor .env` |
| „Dlaczego zmienna ma inną wartość niż w powłoce?” | `run` nadpisuje; `--no-override` |
| „Załaduj .env w skrypcie Pythona” | `load_dotenv` z jawnym `override` |
| „Ładuj zmienne automatycznie w katalogu” | `direnv` |
| „Przechowuj sekrety zaszyfrowane” | `sops` |

## 16. Pytania i odpowiedzi

### Czy `dotenv set` zmienia istniejący klucz?

Podpolecenie dopisuje albo zmienia wpis. Po zapisie sprawdź plik, bo wartość jest zapisywana w apostrofach.

### Czy `dotenv list` jest bezpieczne dla plików z sekretami?

Nie tam, gdzie wynik jest rejestrowany: wypisuje wartości. Do kontroli kluczy służy `klucze-env.sh`, który wypisuje
wyłącznie nazwy.

### Dlaczego `-f` nie zadziałało?

Opcja musi stać przed podpoleceniem: `dotenv -f plik list`, a nie `dotenv list -f plik`.

### Jak sprawdzić, że `dotenv` działa, bez zapisywania danych?

Przepis 1 uruchamia `list` na pliku `/dev/null` i nie zapisuje niczego.

### Czy `dotenv run` zachowa moje zmienne środowiska?

Domyślnie nie: wartości z pliku wygrywają. Dodaj `--no-override` po `run`.

### Czy `dotenv` szyfruje plik?

Nie. Do szyfrowania służy `sops`.

### Czy w pliku mogą być komentarze?

Tak, wiersze zaczynające się od `#` są komentarzami. Skrypty paczki pomijają je razem z pustymi wierszami.

### Gdzie przechowywać plik z sekretami?

W katalogu projektu z prawami 0600, poza repozytorium i poza katalogiem domowym.

## 17. Słownik pojęć

| Pojęcie | Znaczenie w tej paczce |
|---|---|
| plik `.env` | plik tekstowy z wierszami `KLUCZ=wartość` |
| podpolecenie | `list`, `get`, `set`, `unset` albo `run` |
| nadpisywanie | zastąpienie zmiennej środowiska wartością z pliku |
| `--no-override` | opcja `run` zachowująca zmienne już ustawione |
| plik wzorcowy | plik z samymi nazwami kluczy, bez wartości |
| środowisko `narzedzia` | środowisko Pythona z biblioteką python-dotenv |
| sekret | hasło, klucz lub token, którego nie wypisuje się na ekran |

## 18. Czego nie robić

1. Nie wypisuj wartości z plików z sekretami do logów, rozmowy ani raportów.
2. Nie umieszczaj prawdziwych sekretów w przepisach i plikach próbnych.
3. Nie dodawaj `-f` po podpoleceniu.
4. Nie zakładaj, że `run` zachowa zmienne środowiska: domyślnie je nadpisuje.
5. Nie zapisuj plików roboczych w katalogu domowym ani w `/danaco-nexus/danaco-programs`.
6. Nie używaj `dotenv` do szyfrowania ani do automatycznego ładowania przy wejściu do katalogu.
7. Nie wymyślaj opcji polecenia: potwierdzone są podpolecenia z sekcji 5, `-f` i `--no-override`.
8. Nie uruchamiaj skryptu Pythona zwykłym `python3`, tylko interpreterem środowiska `narzedzia`.
9. Nie commituj plików `.env` z sekretami do repozytorium.
10. Nie twórz kopii pliku z sufiksami typu `_new` lub `_old`.

## 19. Lista kontrolna przed oddaniem wyniku

| Krok | Pytanie | Odpowiedź |
|---|---|---|
| 1 | Czy plik wskazano jawnie opcją `-f`? | bez tego wynik zależy od katalogu |
| 2 | Czy plik zawiera sekrety? | jeśli tak, bez `list` i `get` |
| 3 | Czy ustalono regułę nadpisywania? | `run` albo `run --no-override` |
| 4 | Czy sprawdzono komplet kluczy? | `porownaj-klucze.sh` |
| 5 | Czy pliki robocze są w katalogu projektu lub `$TMPDIR`? | bez zapisu w `~` |
| 6 | Czy raport nie zawiera wartości sekretów? | tylko nazwy kluczy |

## 20. Rozwiązywanie problemów krok po kroku

### Program nie widzi zmiennej z pliku

1. Sprawdź nazwy kluczy: `bash $SKILL_DIR/scripts/klucze-env.sh PLIK`.
2. Sprawdź, czy użyto `-f` ze właściwym plikiem.
3. Sprawdź, czy wywołanie ma postać `dotenv -f PLIK run POLECENIE`.

### Program widzi inną wartość niż w pliku

1. Sprawdź, czy użyto `--no-override`: wtedy wygrywa środowisko.
2. Sprawdź, czy program sam nie ładuje pliku z `override=False`.

### Program widzi wartość z pliku zamiast ze środowiska

1. To domyślne zachowanie `run`.
2. Dodaj `--no-override` po `run`.

### Brakuje klucza w środowisku docelowym

1. Zestaw plik wzorcowy z roboczym: `porownaj-klucze.sh WZÓR PLIK`.
2. Dopisz brakujące klucze przez `dotenv -f PLIK set KLUCZ wartość`.

### Błąd importu biblioteki

1. Sprawdź interpreter.
2. Użyj interpretera środowiska `narzedzia`.

## 21. Dane i miejsca zapisu

| Rzecz | Miejsce | Uwagi |
|---|---|---|
| pliki `.env` | katalog projektu | prawa 0600 dla sekretów |
| polecenie | `/danaco-nexus/danaco-programs/bin/dotenv` | tylko do odczytu |
| środowisko biblioteki | `/danaco-nexus/danaco-programs/kod/python/srodowiska/narzedzia` | tylko do odczytu |
| pliki robocze | `$TMPDIR` | czyszczony po 2 dniach |

Polecenie nie tworzy plików konfiguracyjnych ani pamięci podręcznej, więc po pracy nie ma czego sprzątać poza
własnymi plikami próbnymi.

## 22. Zakres wiedzy potwierdzonej

W tej paczce występują wyłącznie informacje potwierdzone pomiarem lub wpisem rejestru.

1. Wersja biblioteki to python-dotenv 1.2.3, środowisko `narzedzia`.
2. Podpolecenia to `list`, `get`, `set`, `unset` i `run`; opcja `-f` stoi przed podpoleceniem.
3. `set` zapisuje wartość w apostrofach.
4. `run` domyślnie nadpisuje środowisko; `--no-override` zachowuje istniejące.
5. `list` i `get` wypisują wartości na ekran.
6. W bibliotece `load_dotenv()` domyślnie nie nadpisuje, a `load_dotenv(override=True)` nadpisuje.

Czego paczka nie twierdzi: nie podaje innych opcji polecenia, bo nie zostały potwierdzone źródłem. Gdy zlecenie
wymaga takiej opcji, sprawdź pomoc programu w katalogu programów, zamiast ją zakładać.

## 23. Wskazówki dla agenta

1. Zacznij od pytania, czy plik zawiera sekrety, bo od tego zależy wybór podpolecenia.
2. Plik wskazuj zawsze jawnie opcją `-f`.
3. Regułę nadpisywania zapisz w raporcie, bo to najczęstsze źródło nieporozumień.
4. Do kontroli kluczy używaj skryptów paczki, nie `list`.
5. Do testów używaj wyłącznie wartości próbnych.
6. Po `set` sprawdź plik, aby potwierdzić zapis.

## 24. Raport z użycia

Raport dla właściciela zawiera: polecenie i plik `.env`, wykonane podpolecenia, regułę nadpisywania, wynik kontroli
kompletności kluczy, informację, czy jakiekolwiek wartości zostały wypisane, oraz rekomendowany następny krok.
Wartości sekretów w raporcie nie występują.

## 25. Licencja programu

- python-dotenv (polecenie `dotenv`): licencja BSD-3-Clause.
- Treść tego skilla: © 2025–2026 Danaco Holding Group Sp. z o.o.

## 26. Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [references/podpolecenia-i-pliki-env.md](references/podpolecenia-i-pliki-env.md) | gdy czytasz, zapisujesz lub usuwasz wpisy albo wskazujesz inny plik |
| [references/nadpisywanie-i-sekrety.md](references/nadpisywanie-i-sekrety.md) | gdy zmienna ma nieoczekiwaną wartość albo plik zawiera sekrety |
| [references/zastosowania-i-alternatywy.md](references/zastosowania-i-alternatywy.md) | gdy wybierasz narzędzie lub sprawdzasz komplet kluczy |
| [scripts/klucze-env.sh](scripts/klucze-env.sh) | gdy chcesz zobaczyć same nazwy kluczy bez wartości |
| [scripts/porownaj-klucze.sh](scripts/porownaj-klucze.sh) | gdy porównujesz plik z wzorcem kluczy |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `dotenv` · danaco-id-0694 · plik `SKILL.md`
