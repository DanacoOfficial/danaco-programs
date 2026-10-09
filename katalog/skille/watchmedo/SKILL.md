---
name: watchmedo
description: "watchmedo (watchdog 6.0, Python ze środowiska manim): obserwuje zmiany plików i wykonuje polecenie powłoki (shell-command) albo restartuje proces (auto-restart); wzorce -p, rekurencja -R, log zdarzeń (log). Sięgaj po watchmedo przy „restart skryptu Python po zmianie plików”, „polecenie powłoki przy zmianie plików według wzorca”, „podgląd zdarzeń systemu plików w katalogu”. Zgłasza osobno created, modified i closed, więc polecenie wykona się kilka razy na jeden zapis; bez -R nie obserwuje podkatalogów. W piaskownicy zawsze z timeout. Do prostych pętli wygodniejszy watchexec (szybszy, rozumie .gitignore)."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program watchmedo (watchdog): Apache-2.0"
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-kod, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0914
  program: watchmedo
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "6.0"
---

# watchmedo — obserwator zmian plików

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

`watchmedo` pochodzi z pakietu watchdog w wersji 6.0.
Obserwuje zmiany plików w katalogu i reaguje na nie.

Co potrafi:

- wykonać polecenie powłoki przy zdarzeniu (`shell-command`);
- zrestartować proces po zmianie plików (`auto-restart`);
- wypisać zdarzenia systemu plików (`log`);
- wygenerować konfigurację YAML dla gotowych handlerów (`tricks-generate-yaml`).

Obsługuje wzorce plików (`-p`) i rekurencję (`-R`).

### Kiedy użyć `watchmedo`

- restart skryptu Python po zmianie plików (`auto-restart`);
- polecenie powłoki przy zmianie plików według wzorca (`shell-command`);
- podgląd zdarzeń systemu plików w katalogu (`log`).

### Kiedy nie używać

- Prosty restart lub testy po zmianie plików: `watchexec` (szybszy, rozumie `.gitignore`).
- Stały nasłuch w projekcie klienta: narzędzia projektu (`nodemon`, `vite`).
- Polecenie, które nie znosi wielokrotnego wyzwalania, bez zabezpieczenia.

## 2. Kiedy inny program

| Zadanie | Narzędzie | Uwaga |
|---|---|---|
| prosty restart lub testy po zmianie plików | `watchexec` | szybszy, rozumie `.gitignore` |
| stały nasłuch w projekcie | `nodemon`, `vite` | część projektu, nie agenta |
| kontrola jakości kodu po zmianie | `ruff`, `basedpyright` | uruchamiane przez `shell-command` |
| pasek postępu w poleceniu | `tqdm` | osobny skill |
| uruchamianie funkcji skryptu | `typer` | osobny skill |

## 3. Instalacja i ścieżki na serwerze

| Co | Wartość |
|---|---|
| Polecenie w `PATH` | `/danaco-nexus/danaco-programs/bin/watchmedo` |
| Program | `/danaco-nexus/danaco-programs/wideo/manim/srodowisko/bin/watchmedo` |
| Pakiet | watchdog 6.0 |
| Opis w rejestrze | `danaco-id-0914`, dział `kod` |

### Gdzie działa

- Program działa wyłącznie na danaco-nexus, lokalnie i bez sieci.
- Uruchamiasz go po nazwie w Bash albo przez narzędzie `uruchom` serwera MCP `danaco-kod`.
- Pochodzi ze środowiska `manim` (zależność `manim`), nie jest celowo zainstalowanym narzędziem i może zniknąć przy przebudowie środowiska.
- W piaskownicy agenta zawsze uruchamiaj go z jawnym `timeout`.

## 4. Podpolecenia i opcje

| Podpolecenie | Do czego |
|---|---|
| `shell-command` | polecenie powłoki przy zdarzeniu pasującym do wzorca |
| `auto-restart` | uruchamia proces i restartuje go po zmianie plików |
| `log` | wypisuje zdarzenia bez uruchamiania czegokolwiek |
| `tricks-generate-yaml` | generuje konfigurację YAML dla handlerów zdarzeń |

### Opcje

| Opcja | Znaczenie |
|---|---|
| `-p`, `--patterns "WZORZEC"` | wzorzec plików, np. `"*.txt"` |
| `-c`, `--command 'POLECENIE'` | polecenie powłoki dla `shell-command` |
| `-d KATALOG` | katalog obserwowany w `auto-restart` |
| `-R`, `--recursive` | obserwuje także podkatalogi |
| `--drop` | pomija zdarzenia nadchodzące w trakcie wykonywania polecenia |
| `--version` | wersja programu |

Zmienne w poleceniu: `${watch_src_path}` (ścieżka pliku) i `${watch_event_type}` (typ zdarzenia).

Opisy zdarzeń i wzorców: `references/zdarzenia-i-wzorce.md`. Podpolecenia i restart: `references/polecenia-i-restart-procesu.md`.

### Wzorce wywołań

Restart serwera po zmianie plików Pythona:

```
watchmedo auto-restart -d src -p '*.py' -R -- python serwer.py
```

Polecenie przy zmianie plików tekstowych:

```
timeout 60 watchmedo shell-command -p "*.txt" -c 'echo "${watch_event_type} ${watch_src_path}"' katalog
```

Podgląd zdarzeń:

```
timeout 30 watchmedo log --patterns="*.txt" katalog
```

Przebudowa stylów po zmianie:

```
watchmedo shell-command --patterns="*.scss" --command='sass styl.scss styl.css' .
```

### Typy zdarzeń

| Typ | Kiedy powstaje |
|---|---|
| `created` | utworzenie pliku lub katalogu |
| `modified` | zmiana zawartości pliku |
| `closed` | zamknięcie pliku po zapisie |
| `deleted` | usunięcie pliku |
| `moved` | przeniesienie lub zmiana nazwy |

Jeden zapis `echo tekst > plik` zgłasza kilka z nich (w próbie created, modified i closed).

### Scenariusze użycia

#### Scenariusz A: reakcja na zapis pliku

- Cel: wykonać polecenie, gdy pojawi się lub zmieni plik tekstowy.
- Narzędzie: `shell-command` z `-p "*.txt"`.
- Pułapka: wiele zdarzeń na zapis.
- Zabezpieczenie: `--drop` albo filtr po `${watch_event_type}`.

#### Scenariusz B: restart serwera po zmianie kodu

- Cel: zrestartować proces po edycji plików Pythona.
- Narzędzie: `auto-restart -d src -p '*.py' -R -- python serwer.py`.
- Pułapka: domyślny Python z `PATH` pochodzi ze środowiska `manim`.
- Zabezpieczenie: jawny interpreter projektu.

#### Scenariusz C: diagnoza „co zgłasza system plików”

- Cel: zobaczyć zdarzenia generowane przez inny program.
- Narzędzie: `log` z `timeout`.
- Efekt: lista zdarzeń na standardowym wyjściu.

#### Scenariusz D: powtarzalna konfiguracja

- Cel: zapisać konfigurację obserwatora w repozytorium.
- Narzędzie: `tricks-generate-yaml`.
- Efekt: plik YAML czytelniejszy niż długie polecenie `shell-command`.

## 5. Zasady pracy

- **Zawsze `timeout`.** Obserwator czeka na zdarzenia w nieskończoność; w piaskownicy zablokuje wywołanie.
- **Wielokrotne wyzwalanie.** Jeden zapis daje kilka zdarzeń; dodaj `--drop`, filtr po typie lub zabezpieczenie w poleceniu.
- **`-R` dla podkatalogów.** Bez niego obserwowany jest tylko wskazany katalog.
- **Apostrofy wokół polecenia.** Zmienne `${watch_*}` rozwija `watchmedo`, nie powłoka.
- **Interpreter projektu w `auto-restart`.** Wskaż go jawnie, bo `PATH` ma Pythona środowiska `manim`.
- **Stała usługa to nie zadanie agenta.** Do ciągłego nasłuchu użyj narzędzi projektu.

## 6. Przepisy

Przepisy używają krótkich obserwacji z `timeout` i zdarzeń wywoływanych w przepisie.

### 6.1. Próba działania z rejestru

```bash przepis
watchmedo --version > /dev/null 2>&1 && echo watchmedo-dziala
# oczekiwane: watchmedo-dziala
```

### 6.2. Podgląd zdarzeń

```bash przepis
mkdir obserwowany
timeout 5 watchmedo log --patterns="*.txt" obserwowany > zdarzenia.txt 2>&1 &
P=$!
sleep 1
echo pierwsza > obserwowany/plik.txt
sleep 1
wait $P || true
awk '/created/ {print "jest-created"; exit}' zdarzenia.txt
# oczekiwane: jest-created
```

### 6.3. Polecenie przy zmianie pliku

```bash przepis
mkdir obserwowany
timeout 5 watchmedo shell-command --patterns="*.txt" --command='echo "ZMIANA: ${watch_src_path}" >> log_zmian.txt' obserwowany &
P=$!
sleep 1
echo pierwsza > obserwowany/plik.txt
sleep 1
wait $P || true
awk '/ZMIANA: obserwowany\/plik.txt/ {print "jest-zmiana"; exit}' log_zmian.txt
# oczekiwane: jest-zmiana
```

### 6.4. Wielokrotne wyzwolenie na jeden zapis

```bash przepis
mkdir obserwowany
timeout 5 watchmedo shell-command --patterns="*.txt" --command='echo "ZMIANA: ${watch_src_path}" >> log_zmian.txt' obserwowany &
P=$!
sleep 1
echo pierwsza > obserwowany/plik.txt
sleep 1
echo druga > obserwowany/plik.txt
sleep 2
wait $P || true
awk 'END {if (NR > 2) print "wiecej-niz-dwa-wyzwolenia"}' log_zmian.txt
# oczekiwane: wiecej-niz-dwa-wyzwolenia
```

Dwa zapisy dały w próbie pięć wykonań polecenia.

### 6.5. Typy zdarzeń

```bash przepis
mkdir obserwowany
timeout 5 watchmedo shell-command -p "*.txt" -c 'echo "${watch_event_type}"' obserwowany > typy.txt 2>&1 &
P=$!
sleep 1
echo tekst > obserwowany/plik.txt
sleep 1
wait $P || true
awk '/created/ {c++} /modified/ {m++} END {if (c > 0 && m > 0) print "created-i-modified"}' typy.txt
# oczekiwane: created-i-modified
```

### 6.6. Rekurencja: zmiana w podkatalogu

```bash przepis
mkdir -p obserwowany/pod
timeout 5 watchmedo shell-command -R -p "*.txt" -c 'echo "${watch_src_path}"' obserwowany > sciezki.txt 2>&1 &
P=$!
sleep 1
echo tekst > obserwowany/pod/plik.txt
sleep 1
wait $P || true
awk '/pod\/plik.txt/ {print "jest-podkatalog"; exit}' sciezki.txt
# oczekiwane: jest-podkatalog
```

### 6.7. Bez rekurencji podkatalog jest pomijany

```bash przepis
mkdir -p obserwowany/pod
timeout 5 watchmedo shell-command -p "*.txt" -c 'echo "${watch_src_path}"' obserwowany > sciezki.txt 2>&1 &
P=$!
sleep 1
echo tekst > obserwowany/pod/plik.txt
sleep 1
wait $P || true
awk '/pod\/plik.txt/ {n++} END {print "zdarzen-z-podkatalogu: " n + 0}' sciezki.txt
# oczekiwane: zdarzen-z-podkatalogu: 0
```

### 6.8. Pomoc generatora konfiguracji YAML

```bash przepis
watchmedo tricks-generate-yaml --help 2>&1 | awk '/tricks-generate-yaml/ {print "pomoc-yaml"; exit}'
# oczekiwane: pomoc-yaml
```

### 6.9. Restart procesu po zmianie plików

```bash przepis-bez-uruchomienia
# powód: auto-restart działa jako długotrwały proces i wymaga projektu z kodem do restartowania
watchmedo auto-restart -d src -p '*.py' -R -- python serwer.py
```

## 7. Najczęstsze pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| polecenie uruchamia się kilka razy na zapis | osobne zdarzenia created, modified, closed | `--drop`, filtr po `${watch_event_type}` |
| brak reakcji na zmianę w podkatalogu | brak `-R` | dodaj `-R` |
| polecenie wykonuje się z błędną zmienną | zmienne rozwinięte przez powłokę | polecenie w apostrofach |
| proces nie kończy się | brak `timeout` | `timeout SEKUNDY watchmedo …` |
| `auto-restart` uruchamia złego Pythona | domyślny interpreter z `PATH` | wskaż interpreter projektu |
| polecenie zniknęło z `PATH` | zależność środowiska `manim` | użyj `watchexec` albo zainstaluj `watchdog` w projekcie |

## 8. Weryfikacja wyniku

- Plik logu z `shell-command` zawiera zdarzenia, których oczekiwano.
- Liczba wyzwoleń jest zrozumiała (kilka na jeden zapis) i polecenie jest na to odporne.
- Zdarzenia z podkatalogów pojawiają się tylko z `-R`.
- Proces obserwatora został zakończony (`timeout` albo `kill` po numerze procesu).
- W katalogu nie zostały pliki próbne obserwatora.

## 9. Licencja programu

watchdog jest udostępniany na licencji Apache 2.0.

Licencja zezwala na dowolne użycie, w tym komercyjne.
Nie dotyczy poleceń uruchamianych przez obserwator.

## 10. Procedury krok po kroku

### 10.1. Diagnoza zdarzeń

1. Utwórz katalog obserwowany.
2. Uruchom `timeout 30 watchmedo log --patterns="*.txt" katalog > zdarzenia.txt &`.
3. Wykonaj operację na pliku (zapis, usunięcie, przeniesienie).
4. Odczytaj, jakie zdarzenia zgłosił system plików.

### 10.2. Automatyczna reakcja na zmianę

1. Napisz polecenie, które jest odporne na powtórzenia.
2. Uruchom `timeout CZAS watchmedo shell-command -p "WZORZEC" -c 'POLECENIE' katalog &`.
3. Dodaj `-R`, jeśli zmiany są w podkatalogach.
4. Dodaj `--drop`, jeśli polecenie trwa długo.
5. Zakończ obserwator po pracy.

### 10.3. Restart skryptu po zmianie kodu

1. Wskaż katalog z kodem i wzorzec: `-d src -p '*.py' -R`.
2. Po `--` podaj polecenie z interpreterem projektu.
3. Uruchom w tle z `timeout` albo osobnym oknem.
4. Zakończ po pracy.

### 10.4. Przebudowa po zmianie stylów

1. Użyj `shell-command` z `--patterns="*.scss"`.
2. Ustaw polecenie budowania.
3. Dodaj `--drop`, by nie budować wielokrotnie.
4. Sprawdź wynik pliku wyjściowego.

### 10.5. Ograniczenie wielokrotnego wyzwalania

1. Zbadaj zdarzenia przez `watchmedo log`.
2. Wybierz jeden typ zdarzenia i filtruj po `${watch_event_type}`.
3. Dodaj `--drop`.
4. Dodaj w poleceniu blokadę plikową lub sprawdzenie sumy kontrolnej.

### 10.6. Wybór narzędzia

1. Czy potrzebny jest tylko restart lub test po zmianie? Użyj `watchexec`.
2. Czy potrzebny jest podział na typy zdarzeń albo YAML? Użyj `watchmedo`.
3. Czy nasłuch ma działać stale w projekcie? Użyj narzędzi projektu.

### 10.7. Odporne polecenie wyzwalane

1. Zbadaj zdarzenia (`log`), by wiedzieć, ile ich powstaje.
2. Ogranicz zdarzenia wzorcem `-p` i `--drop`.
3. W poleceniu sprawdź sumę kontrolną treści i pomiń powtórzenia.
4. Dla kosztownych poleceń użyj blokady plikowej.
5. Sprawdź wynik po kilku kolejnych zapisach.

### 10.8. Zakończenie obserwatora

1. Gdy uruchomiono z `timeout`, poczekaj na koniec: `wait $P || true`.
2. Gdy uruchomiono bez, zatrzymaj po numerze procesu: `kill $P`.
3. Nie używaj `pkill -f` ze wzorcem z wiersza poleceń.
4. Sprawdź, że proces już nie działa.

### 10.9. Obserwacja katalogu projektu

1. Wskaż katalog projektu i wzorce plików.
2. Dodaj `-R`, jeśli kod leży w podkatalogach.
3. Wyłącz z obserwacji katalogi z dużą liczbą zmian (kopie, wyniki budowy) przez węższy wzorzec.
4. Sprawdź obciążenie przy dużej liczbie plików.

## 11. Słownik pojęć

| Pojęcie | Znaczenie |
|---|---|
| zdarzenie | zmiana w systemie plików zgłoszona obserwatorowi |
| `created` | utworzenie pliku |
| `modified` | zmiana zawartości pliku |
| `closed` | zamknięcie pliku po zapisie |
| wzorzec | maska plików, np. `*.py` |
| rekurencja | obserwowanie także podkatalogów (`-R`) |
| `auto-restart` | uruchamianie procesu z restartem po zmianie plików |
| trick | gotowy handler zdarzeń konfigurowany w YAML |
| `timeout` | polecenie kończące proces po zadanym czasie |

## 12. Najczęstsze pytania

**Dlaczego polecenie uruchamia się kilka razy?**
System plików zgłasza kilka zdarzeń na jeden zapis.

**Jak obserwować podkatalogi?**
Dodaj `-R`.

**Jak ograniczyć obserwację do pewnych plików?**
`-p "WZORZEC"`.

**Czy muszę używać `timeout`?**
W piaskownicy tak; inaczej obserwator czeka w nieskończoność.

**Jak zrestartować serwer po zmianie kodu?**
`watchmedo auto-restart -d src -p '*.py' -R -- python serwer.py`.

**Czym różni się `watchmedo` od `watchexec`?**
`watchexec` jest szybszy i rozumie `.gitignore`; `watchmedo` ma podział zdarzeń i konfigurację YAML.

**Czy `log` coś uruchamia?**
Nie, tylko wypisuje zdarzenia.

**Skąd zmienne w poleceniu?**
`${watch_src_path}` i `${watch_event_type}` ustawia `watchmedo`.

**Jak sprawdzić, jakie zdarzenia generuje mój program?**
`timeout 30 watchmedo log --patterns="*" katalog` i wykonaj operację w innym oknie.

**Czy `watchmedo` zobaczy usunięcie pliku?**
Tak, jako zdarzenie `deleted`.

**Co robi `--drop`?**
Pomija zdarzenia, które nadchodzą w trakcie wykonywania poprzedniego polecenia.

**Jak zatrzymać obserwator?**
Przez `timeout` albo `kill` po numerze procesu.

**Czy mogę obserwować kilka katalogów?**
Uruchom osobne obserwatory albo wskaż wspólny katalog nadrzędny z `-R`.

**Czy zdarzenia z innego konta są widoczne?**
Tak, jeśli masz prawo odczytu do katalogu.

**Dlaczego `auto-restart` używa innego Pythona?**
Polecenie pochodzi ze środowiska `manim`; wskaż interpreter projektu po `--`.

## 13. Lista kontrolna przed oddaniem

- [ ] Obserwator uruchomiony z `timeout`.
- [ ] Polecenie odporne na wielokrotne wyzwolenie.
- [ ] `-R` użyte, gdy zmiany są w podkatalogach.
- [ ] Zmienne `${watch_*}` w apostrofach.
- [ ] W `auto-restart` wskazano interpreter projektu.
- [ ] Proces obserwatora zakończony po pracy.
- [ ] Pliki próbne i logi zdarzeń usunięto poleceniem `rm`.

## 14. Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [references/zdarzenia-i-wzorce.md](references/zdarzenia-i-wzorce.md) | gdy polecenie uruchamia się wielokrotnie, brakuje zdarzeń z podkatalogów albo potrzebujesz zmiennych zdarzenia |
| [references/polecenia-i-restart-procesu.md](references/polecenia-i-restart-procesu.md) | gdy wybierasz podpolecenie, restartujesz proces albo porównujesz z `watchexec` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `watchmedo` · danaco-id-0914 · plik `SKILL.md`
