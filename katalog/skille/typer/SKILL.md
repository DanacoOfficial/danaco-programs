---
name: typer
description: "typer 0.27.2 (środowisko python-wiedza): uruchamia funkcję albo aplikację Typer ze skryptu Pythona jako polecenie z opcjami i pomocą, bez pakowania (typer plik.py run); typer plik.py utils docs generuje dokumentację CLI w Markdown. Sięgaj po typer przy „uruchom funkcję ze skryptu Pythona jako polecenie z argumentami”, „dokumentacja Markdown dla CLI napisanego w Typer”, „szybki prototyp narzędzia CLI w Pythonie”. Parametry z wartością domyślną stają się opcjami, bez niej argumentami pozycyjnymi; podpolecenie run jest obowiązkowe. Narzędzie CLI w projekcie to typer jako zależność w uv i własny punkt wejścia."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-kod, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0902
  program: typer
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "0.27.2"
---

# typer — uruchamianie i dokumentowanie skryptów CLI w Pythonie

## Spis treści

1. Do czego służy i kiedy go użyć
2. Kiedy inny program
3. Instalacja i ścieżki na serwerze
4. Polecenia i opcje
5. Zasady pracy
6. Przepisy
7. Najczęstsze pułapki
8. Weryfikacja wyniku
9. Procedury krok po kroku
10. Słownik pojęć
11. Najczęstsze pytania
12. Lista kontrolna przed oddaniem
13. Pliki paczki

## 1. Do czego służy i kiedy go użyć

Polecenie `typer` w wersji 0.27.2 uruchamia skrypty Pythona oparte na bibliotece Typer.

Co robi:

- **uruchamia** funkcję albo aplikację Typer z pliku jako polecenie z opcjami i pomocą, bez pakowania (`typer plik.py run`);
- **dokumentuje**: `typer plik.py utils docs` generuje dokumentację CLI w Markdown ze struktury komend i opcji.

Nie trzeba dopisywać bloku `if __name__ == "__main__":`; polecenie samo znajduje obiekt `app` albo funkcję.

### Kiedy użyć `typer`

- uruchomienie funkcji ze skryptu Pythona jako polecenia z argumentami;
- dokumentacja Markdown dla CLI napisanego w Typer;
- szybki prototyp narzędzia CLI w Pythonie.

### Kiedy nie używać

- Narzędzie CLI w projekcie: `typer` jako zależność w `uv` i własny punkt wejścia (`uv run`).
- Budowa nowego CLI od zera: pisz od razu `import typer` w kodzie projektu.
- Skrypty bez Typera: zwykłe `python plik.py`.

## 2. Kiedy inny program

| Zadanie | Narzędzie | Uwaga |
|---|---|---|
| zarządzanie zależnościami projektu | `uv` | `uv add typer`, `uv run` |
| jednorazowe uruchomienie narzędzia z pakietu | `uvx` | bez instalacji w projekcie |
| pasek postępu w CLI | `tqdm` | osobny skill |
| obserwator plików uruchamiający skrypt | `watchmedo` | osobny skill |
| wczytanie zmiennych z `.env` | `dotenv` | osobne polecenie |

## 3. Instalacja i ścieżki na serwerze

| Co | Wartość |
|---|---|
| Polecenie w `PATH` | `/danaco-nexus/danaco-programs/bin/typer` |
| Środowisko | `python-wiedza` |
| Wersja | 0.27.2 (`typer --version`) |
| Wzorce w paczce | `assets/raport.py`, `assets/aplikacja.py` |
| Opis w rejestrze | `danaco-id-0902`, dział `kod` |

### Gdzie działa

- Program działa wyłącznie na danaco-nexus, lokalnie i bez sieci.
- Uruchamiasz go po nazwie w Bash albo przez narzędzie `uruchom` serwera MCP `danaco-kod`.
- Skrypt działa w środowisku `python-wiedza`; importy spoza niego się nie powiodą.
- Polecenie przyszło jako zależność innych bibliotek i może zniknąć przy przebudowie środowiska.

## 4. Polecenia i opcje

| Wywołanie | Działanie |
|---|---|
| `typer PLIK.py run ARGUMENTY` | uruchamia funkcję albo komendę aplikacji |
| `typer PLIK.py utils docs` | generuje dokumentację Markdown |
| `typer PLIK.py run --help` | pomoc wynikająca z sygnatury |
| `typer --version` | wersja programu |
| `typer --install-completion` | uzupełnianie w powłoce (bez znaczenia w jednorazowym wywołaniu) |

### Zasada sygnatury

- Parametr bez wartości domyślnej staje się argumentem pozycyjnym.
- Parametr z wartością domyślną staje się opcją (`--n 3`).
- Podpolecenie `run` jest obowiązkowe.

### Wzorce wywołań

Funkcja z argumentem i opcją:

```
typer raport.py run 2026-09 --n 3
```

Komenda aplikacji z kilkoma komendami:

```
typer aplikacja.py run powitaj Danaco --razy 2
```

Dokumentacja Markdown:

```
typer aplikacja.py utils docs --name moja-appka --output dokumentacja.md
```

Pomoc komendy:

```
typer aplikacja.py run powitaj --help
```

Opisy: `references/uruchamianie-skryptow-i-opcje.md` i `references/dokumentacja-markdown.md`.

### Co wynika z sygnatury funkcji

| Element sygnatury | Skutek w wierszu poleceń |
|---|---|
| `okres: str` | argument pozycyjny typu tekstowego |
| `n: int = 1` | opcja `--n` z wartością domyślną 1 |
| `a: float` | argument liczbowy zmiennoprzecinkowy |
| `miejsca: int = 2` | opcja `--miejsca` z wartością domyślną 2 |
| adnotacja typu | walidacja wartości przy uruchomieniu |
| docstring lub `help=` | opis w pomocy i w dokumentacji |

### Kroki uruchomienia komendy aplikacji

1. `typer` ładuje plik i odnajduje obiekt `app`.
2. Podpolecenie `run` wybiera komendę po nazwie.
3. Argumenty i opcje są zamieniane na typy z adnotacji.
4. Funkcja jest wywoływana, a jej wynik trafia na standardowe wyjście.
5. Błąd walidacji kończy się komunikatem i kodem 2.

### Dwa wzorce w paczce

| Plik | Co pokazuje |
|---|---|
| `assets/raport.py` | pojedyncza funkcja `main(okres, n=1)` uruchamiana przez `run` |
| `assets/aplikacja.py` | aplikacja z komendami `powitaj`, `zegnaj`, `dodaj`, `pomnoz`, `odejmij`, `podziel` |

## 5. Zasady pracy

- **`run` zawsze.** Bez podpolecenia funkcja się nie uruchomi.
- **Sygnatura decyduje o wierszu poleceń.** Wartość domyślna daje opcję, jej brak daje argument.
- **Flaga zapisu to `--output`.** Skrót `-o` nie istnieje.
- **Regeneruj dokumentację.** Po zmianie komend uruchom `utils docs` ponownie.
- **Zależności w projekcie.** Skrypt z własnymi bibliotekami uruchamiaj przez `uv`.
- **Opisy w kodzie.** Uzupełniaj `help=` komend, a nie wygenerowany plik.
- **Próby w `$TMPDIR`.** Wygenerowane pliki trzymaj poza repozytorium.

## 6. Przepisy

Przepisy używają wzorców z katalogu `assets/` paczki.

### 6.1. Próba działania z rejestru

```bash przepis
typer --version > /dev/null 2>&1 && echo typer-dziala
# oczekiwane: typer-dziala
```

### 6.2. Funkcja z argumentem i opcją

```bash przepis
# opcja-spoza-pomocy: --n — źródło: opcja wynika z sygnatury funkcji w assets/raport.py (n: int = 1)
typer "$SKILL_DIR/assets/raport.py" run 2026-09 --n 3
# oczekiwane: 2026-09 3
```

### 6.3. Wartość domyślna opcji

```bash przepis
typer "$SKILL_DIR/assets/raport.py" run 2026-09
# oczekiwane: 2026-09 1
```

### 6.4. Pomoc wynikająca z sygnatury

```bash przepis
typer "$SKILL_DIR/assets/raport.py" run --help > pomoc.txt 2>&1
awk '/--n/ {print "opcja-n"; exit}' pomoc.txt
# oczekiwane: opcja-n
```

### 6.5. Komenda aplikacji z argumentem

```bash przepis
typer "$SKILL_DIR/assets/aplikacja.py" run powitaj Danaco
# oczekiwane: Czesc, Danaco!
```

### 6.6. Opcja komendy

```bash przepis
# opcja-spoza-pomocy: --razy — źródło: opcja wynika z sygnatury komendy powitaj w assets/aplikacja.py
typer "$SKILL_DIR/assets/aplikacja.py" run powitaj Danaco --razy 2 | awk 'END {print "powitan: " NR}'
# oczekiwane: powitan: 2
```

### 6.7. Argumenty liczbowe

```bash przepis
typer "$SKILL_DIR/assets/aplikacja.py" run dodaj 2 3
# opcja-spoza-pomocy: --mnoznik — źródło: opcja komendy pomnoz w assets/aplikacja.py
typer "$SKILL_DIR/assets/aplikacja.py" run pomnoz 2 3 --mnoznik 4
typer "$SKILL_DIR/assets/aplikacja.py" run podziel 7 2
# oczekiwane: 5
# oczekiwane: 24
# oczekiwane: 3.50
```

### 6.8. Dokumentacja Markdown

```bash przepis
# opcja-spoza-pomocy: --name — źródło: pomoc podpolecenia typer PLIK.py utils docs --help
# opcja-spoza-pomocy: --output — źródło: pomoc podpolecenia typer PLIK.py utils docs --help
typer "$SKILL_DIR/assets/aplikacja.py" utils docs --name moja-appka --output dokumentacja.md
test -s dokumentacja.md && echo dokumentacja-gotowa
awk '/Usage/ {print "jest-usage"; exit}' dokumentacja.md
awk '/moja-appka powitaj/ {print "jest-komenda"; exit}' dokumentacja.md
# oczekiwane: dokumentacja-gotowa
# oczekiwane: jest-usage
# oczekiwane: jest-komenda
```

### 6.9. Błędna flaga zapisu

```bash przepis
typer "$SKILL_DIR/assets/aplikacja.py" utils docs -o dokumentacja.md > blad.txt 2>&1 || echo "kod: $?"
awk '/No such option/ {print "zla-flaga"; exit}' blad.txt
# oczekiwane: kod: 2
# oczekiwane: zla-flaga
```

### 6.10. Błąd walidacji kończy się kodem 2

```bash przepis
typer "$SKILL_DIR/assets/aplikacja.py" run podziel 1 0 > /dev/null 2>&1 || echo "kod: $?"
# oczekiwane: kod: 2
```

### 6.11. Lista komend aplikacji

```bash przepis
typer "$SKILL_DIR/assets/aplikacja.py" run --help > pomoc.txt 2>&1
awk '/powitaj|zegnaj|dodaj|pomnoz|odejmij|podziel/ {n++} END {if (n >= 6) print "komendy-sa"}' pomoc.txt
# oczekiwane: komendy-sa
```

### 6.12. Odejmowanie i ułamek z opcją

```bash przepis
typer "$SKILL_DIR/assets/aplikacja.py" run odejmij 10 4
# opcja-spoza-pomocy: --miejsca — źródło: opcja komendy podziel w assets/aplikacja.py
typer "$SKILL_DIR/assets/aplikacja.py" run podziel 1 3 --miejsca 4
# oczekiwane: 6
# oczekiwane: 0.3333
```

### 6.13. Instalacja uzupełniania w powłoce

```bash przepis-bez-uruchomienia
# powód: zmienia konfigurację powłoki konta, a w jednorazowym wywołaniu agenta jest bez znaczenia
typer --install-completion
```

## 7. Najczęstsze pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| funkcja się nie uruchamia | brak podpolecenia `run` | `typer plik.py run ARGUMENTY` |
| parametr jest opcją, a miał być argumentem | ma wartość domyślną | usuń wartość domyślną |
| `ModuleNotFoundError` | import spoza środowiska `python-wiedza` | dodaj zależność przez `uv`, uruchom w projekcie |
| `No such option: -o` | skrót nie istnieje | użyj `--output` |
| dokumentacja bez opisów komend | brak `help` i docstringów | dodaj `help="…"` w `@app.command` |
| dokumentacja nieaktualna | nie wygenerowano ponownie | uruchom `utils docs` po zmianie kodu |
| kod wyjścia 2 | błędne użycie wywołania | `run --help` |

## 8. Weryfikacja wyniku

- Funkcja wypisuje oczekiwany wynik dla znanych argumentów.
- `run --help` pokazuje wszystkie argumenty i opcje wynikające z sygnatury.
- Plik dokumentacji istnieje, ma sekcję **Usage** i sekcję każdej komendy.
- Dokumentację wygenerowano po ostatniej zmianie kodu.
- Błędne użycie kończy się kodem 2 z czytelnym komunikatem.

## 9. Procedury krok po kroku

### 9.1. Uruchomienie funkcji ze skryptu

1. Upewnij się, że funkcja ma adnotacje typów.
2. Parametry bez wartości domyślnej podaj jako argumenty, z wartością domyślną jako opcje.
3. Uruchom `typer plik.py run ARGUMENTY`.
4. Pomoc sprawdź przez `run --help`.

### 9.2. Aplikacja z kilkoma komendami

1. Utwórz `app = typer.Typer()` i dodaj komendy dekoratorem `@app.command()`.
2. Uruchom komendę: `typer plik.py run NAZWA_KOMENDY ARGUMENTY`.
3. Lista komend: `typer plik.py run --help`.
4. Opisy komend ustaw przez `help="…"` w dekoratorze.

### 9.3. Dokumentacja Markdown

1. Uzupełnij `help` komend w kodzie.
2. Uruchom `typer plik.py utils docs --name NAZWA --output dokumentacja.md`.
3. Sprawdź plik: `Usage`, lista komend, sekcje komend.
4. Włącz plik do README projektu.
5. Regeneruj po każdej zmianie komend.

### 9.4. Skrypt z zależnościami spoza środowiska

1. Utwórz projekt `uv` z zależnościami.
2. Dodaj `typer`: `uv add typer`.
3. Uruchom własny punkt wejścia: `uv run program`.
4. `typer` z `PATH` zostaw do prototypów.

### 9.5. Walidacja danych wejściowych

1. Użyj typów (`int`, `float`) w sygnaturze.
2. Dla niedozwolonych wartości zgłoś `typer.BadParameter("opis")`.
3. Sprawdź kod wyjścia 2 i komunikat.

### 9.6. Prototyp narzędzia CLI

1. Napisz funkcję `main` z parametrami.
2. Uruchom `typer plik.py run …` i popraw sygnaturę.
3. Dodaj komendy i `help`.
4. Wygeneruj dokumentację.
5. Przenieś kod do projektu `uv`, gdy prototyp się sprawdzi.

### 9.7. Opis komendy w pomocy i dokumentacji

1. Ustaw `help="…"` w `@app.command(...)` albo dodaj docstring funkcji.
2. Sprawdź pomoc: `typer plik.py run KOMENDA --help`.
3. Wygeneruj dokumentację i zweryfikuj opis w sekcji komendy.
4. Nie edytuj wygenerowanego pliku ręcznie; zmieniaj kod.

### 9.8. Walidacja własnej wartości

1. Zgłoś `typer.BadParameter("komunikat")` dla niedozwolonej wartości.
2. Uruchom komendę z błędną wartością.
3. Sprawdź kod 2 i komunikat użycia.
4. Dodaj przypadek do przepisów projektu.

### 9.9. Przeniesienie prototypu do projektu

1. Utwórz projekt `uv` z funkcją lub aplikacją.
2. Dodaj `typer`: `uv add typer`.
3. Dodaj punkt wejścia i uruchom `uv run`.
4. Wygeneruj dokumentację z projektu.
5. Usuń prototyp z katalogu roboczego.

## 10. Słownik pojęć

| Pojęcie | Znaczenie |
|---|---|
| Typer | biblioteka Pythona do budowy aplikacji wiersza poleceń |
| `app` | obiekt `typer.Typer()` z zarejestrowanymi komendami |
| komenda | funkcja udekorowana `@app.command()` |
| argument | wartość pozycyjna bez nazwy |
| opcja | wartość z nazwą (`--n 3`) |
| `run` | podpolecenie uruchamiające funkcję lub komendę |
| `utils docs` | podpolecenie generujące dokumentację Markdown |
| `help` | opis komendy lub aplikacji widoczny w pomocy i dokumentacji |

## 11. Najczęstsze pytania

**Czy muszę dopisywać `if __name__ == "__main__":`?**
Nie, polecenie samo odnajduje obiekt `app` albo funkcję.

**Dlaczego mój parametr jest opcją?**
Ma wartość domyślną. Bez niej byłby argumentem.

**Czy mogę uruchomić skrypt bez `run`?**
Nie, podpolecenie `run` jest obowiązkowe.

**Jak wygenerować dokumentację?**
`typer plik.py utils docs --name NAZWA --output plik.md`.

**Dlaczego `-o` nie działa?**
Flaga nazywa się `--output`.

**Czy mogę użyć bibliotek spoza środowiska?**
Nie przez `typer` z `PATH`; użyj projektu `uv`.

**Czy `typer` buduje szkielet projektu?**
Nie. Uruchamia i dokumentuje gotowy skrypt.

**Jaki kod wyjścia dla błędnego użycia?**
2.

**Jak zobaczyć listę komend aplikacji?**
`typer plik.py run --help`.

**Gdzie pojawia się opis komendy?**
W pomocy komendy i w dokumentacji Markdown.

**Czy mogę podać opcję przed argumentem?**
Tak, kolejność opcji nie jest ważna; argumenty pozycyjne zachowują kolejność.

**Czy `typer` czyta plik `.env`?**
Nie. Do zmiennych z `.env` służy `dotenv`.

**Co zrobić, gdy funkcja ma zbyt wiele parametrów?**
Pogrupuj je w komendy aplikacji albo użyj wartości domyślnych jako opcji.

**Czy mogę uruchamiać skrypt bez adnotacji typów?**
Dodaj adnotacje; Typer buduje na nich walidację i pomoc.

**Czy dokumentacja zawiera opcje globalne?**
Tak: `--install-completion`, `--show-completion` i `--help`.

**Jak sprawdzić wersję?**
`typer --version`.

## 12. Lista kontrolna przed oddaniem

- [ ] Użyto podpolecenia `run`.
- [ ] Parametry mają adnotacje typów.
- [ ] Opisy komend ustawione przez `help`.
- [ ] Dokumentację wygenerowano po ostatniej zmianie kodu.
- [ ] Skrypt z własnymi zależnościami uruchomiono przez `uv`.
- [ ] Wygenerowane pliki trzymane poza repozytorium albo w projekcie świadomie.
- [ ] Walidację własnych wartości zgłaszano przez `typer.BadParameter`.
- [ ] Wartości domyślne opcji sprawdzono w pomocy komendy.
- [ ] Wzorce z `assets/` skopiowano do projektu zamiast odwoływać się do paczki.
- [ ] Lista komend w dokumentacji zgadza się z kodem.
- [ ] Pliki próbne z `$TMPDIR` usunięto poleceniem `rm`.

## 13. Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [references/uruchamianie-skryptow-i-opcje.md](references/uruchamianie-skryptow-i-opcje.md) | gdy uruchamiasz funkcje i aplikacje Typer, ustalasz argumenty i opcje albo naprawiasz błąd importu |
| [references/dokumentacja-markdown.md](references/dokumentacja-markdown.md) | gdy generujesz dokumentację Markdown aplikacji Typer albo napotykasz błąd flagi zapisu |
| [assets/raport.py](assets/raport.py) | gdy potrzebny jest wzorzec funkcji z argumentem i opcją |
| [assets/aplikacja.py](assets/aplikacja.py) | gdy potrzebny jest wzorzec aplikacji z kilkoma komendami |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `typer` · danaco-id-0902 · plik `SKILL.md`
