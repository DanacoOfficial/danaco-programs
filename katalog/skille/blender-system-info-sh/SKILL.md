---
name: blender-system-info-sh
description: "Pomocnik z paczki Blendera 5.2.1: zbiera wersję i commit Blendera oraz opis systemu, buduje adres formularza zgłoszenia błędu na blender.org i próbuje otworzyć go w przeglądarce; na serwerze bez przeglądarki adres wypisuje dopiero BROWSER=echo blender-system-info.sh. Nie renderuje i nie tworzy grafiki. Sięgnij po ten skill, gdy trzeba zgłosić błąd Blendera twórcom, przygotować raport z wersją programu i systemu, odtworzyć błąd najmniejszą sceną albo ustalić, czy objaw to znana pułapka, a nie usterka. Sama wersja Blendera to blender --version, praca z modelem 3D to polecenie blender."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0009
  program: blender-system-info.sh
  dziedzina: 3d
  plik: SKILL.md
  wersja-programu: "5.2.1"
---

# Blender-system-info.sh

## Do czego służy i kiedy go użyć

Polecenie `blender-system-info.sh` to pomocnik dołączony do paczki Blendera 5.2.1. Zbiera
wersję Blendera z gałęzią i skrótem commita oraz opis systemu, buduje z nich adres formularza zgłoszenia błędu na
blender.org i próbuje otworzyć ten adres w przeglądarce. Na serwerze danaco-nexus nie ma
przeglądarki, więc samo polecenie wypisuje tylko „Collecting system information...”; adres
z danymi wypisuje dopiero `BROWSER=echo blender-system-info.sh`.
`blender-system-info.sh` niczego nie renderuje i nie tworzy grafiki.

Używaj `blender-system-info.sh`, gdy:

- zgłaszasz błąd Blendera do twórców i potrzebujesz kompletu danych o programie i systemie,
- przygotowujesz raport o błędzie i chcesz mieć wersję Blendera i systemu w jednym
  miejscu.

Kiedy sięgnąć po inny program serwera:

- sama wersja Blendera: `blender --version`,
- praca z modelem 3D, render, eksport, animacja: polecenie `blender` (jego skill opisuje też
  packshot i mockupy),
- uruchomienie Blendera przy konflikcie biblioteki TBB: `blender-launcher`,
- szybki podgląd modelu: `f3d`, logo 3D: `logo3d`, moduł `bpy` w zwykłym Pythonie: `python-bpy`.

Polecenie `blender-system-info.sh` przyszło do katalogu jako zależność innego środowiska
(pomocnik z paczki Blendera, bez zastosowania w pracy agenta), więc może zniknąć przy jego
przebudowie.

## Instalacja i ścieżki na serwerze

| Co | Ścieżka |
|---|---|
| polecenie `blender-system-info.sh` | `/danaco-nexus/danaco-programs/bin/blender-system-info.sh` |
| polecenie `blender` | `/danaco-nexus/danaco-programs/bin/blender` |
| program Blendera | `/danaco-nexus/danaco-programs/3d/blender/program/blender` |
| Python Blendera | `/danaco-nexus/danaco-programs/3d/blender/program/5.2/python/bin/python3.13` |
| moduł zbierający dane | `/danaco-nexus/danaco-programs/3d/blender/program/5.2/scripts/modules/_bpy_internal/system_info/url_prefill_startup.py` |

Pomocnik korzysta z Pythona Blendera i z modułu `url_prefill_startup.py`. Jeśli któregoś z tych
plików brakuje, polecenie nie zadziała; obecność sprawdza pierwszy przepis poniżej. Program nie
zapisuje niczego w katalogu programów.

## Co robi i czego nie robi

- Zbiera: wersję Blendera z gałęzią i commitem (`broken_version`) oraz system z jądrem i glibc
  (`os`); w polu `gpu` wstawia tylko odnośnik do instrukcji. Wersję Pythona daje `dane-srodowiska.py`.
- Buduje adres formularza zgłoszenia błędu z wypełnionymi danymi środowiska.
- Przekazuje adres do przeglądarki z modułu `webbrowser` Pythona; zmienna `BROWSER=echo` zamienia
  przeglądarkę na wypisanie adresu.
- Nie renderuje, nie otwiera sceny, nie sprawdza poprawności projektów i nie wysyła zgłoszenia.
- Nie diagnozuje błędu: dostarcza tylko dane o środowisku. Opis kroków do odtworzenia musisz
  przygotować sam (`references/minimalne-odtworzenie.md`).

Zgłoszenie błędu składa człowiek w formularzu; adres z wypełnionymi danymi bierzesz z wyjścia
`BROWSER=echo blender-system-info.sh`. Szczegółowy przebieg i listę rzeczy do załączenia opisuje `references/zgloszenie-bledu.md`.

## Model mentalny

1. Zgłoszenie błędu jest tyle warte, ile jego odtwarzalność: dane środowiska plus najmniejsza
   scena, na której błąd widać, plus opis oczekiwanego i rzeczywistego wyniku.
2. Najpierw wyklucz znane pułapki. Większość objawów (cichy zły silnik, błąd skryptu z kodem
   wyjścia 0, brak `Action.fcurves`) to zachowania wersji 5.2.1 opisane w
   `references/znane-pulapki.md`, a nie usterki.
3. Weryfikuj plik wynikowy i obraz, nie kod wyjścia.
4. Sama wersja programu to `blender --version`; `blender-system-info.sh` jest potrzebny dopiero
   przy zgłoszeniu.

## Najważniejsze opcje Blendera przydatne przy raporcie

| Opcja | Znaczenie |
|---|---|
| `-b [plik.blend]` | bez okna; plik opcjonalny, bez niego scena domyślna |
| `-P skrypt.py`, `--python-expr "…"` | Python po wczytaniu sceny; argumenty skryptu po `--` |
| `-E CYCLES`, `-E BLENDER_EEVEE`, `-E BLENDER_WORKBENCH` | silnik renderu |
| `-o WZÓR`, `-F PNG`, `-f N` | wyjście, format, klatka |
| `-t N` | liczba wątków |
| `--factory-startup`, `-noaudio` | powtarzalność: ustawienia fabryczne, bez dźwięku |
| `--python-exit-code 1` | błąd skryptu kończy proces kodem różnym od zera |
| `-- --cycles-device CPU` | wskazanie CPU dla Cycles |

Raport o błędzie powinien powstać na ustawieniach fabrycznych (`--factory-startup`), żeby
twórcy mogli odtworzyć wynik bez konfiguracji konta. Pełne zestawienie: `references/zbieranie-danych.md`.

## Przepisy sprawdzalne

### Dostępność pomocnika

```bash przepis
test -x /danaco-nexus/danaco-programs/3d/blender/program/5.2/python/bin/python3.13 && test -f /danaco-nexus/danaco-programs/3d/blender/program/5.2/scripts/modules/_bpy_internal/system_info/url_prefill_startup.py && echo skrypt-dostepny
# oczekiwane: skrypt-dostepny
```

### Dane środowiska zebrane skryptem

```bash przepis
blender -b --factory-startup --python-exit-code 1 -P "$SKILL_DIR/scripts/dane-srodowiska.py"
# oczekiwane: wersja:
# oczekiwane: silniki:
```

Skrypt `dane-srodowiska.py` wypisuje wersję Blendera, Pythona, system, architekturę, listę
silników renderu, silnik i urządzenie sceny oraz liczbę wątków procesora. To uzupełnienie
danych z `blender-system-info.sh` o fakty, których formularz nie zbiera.

### Minimalny render Workbench jako próba odtworzenia

```bash przepis
blender -b --factory-startup --python-exit-code 1 -P "$SKILL_DIR/scripts/minimalny-render.py" -- BLENDER_WORKBENCH "$PWD/workbench.png"
test -s workbench.png && echo plik-utworzony
# oczekiwane: plik-utworzony
```

### Minimalny render Cycles na CPU

```bash przepis
blender -b --factory-startup --python-exit-code 1 -t 4 -P "$SKILL_DIR/scripts/minimalny-render.py" -- CYCLES "$PWD/cycles.png"
test -s cycles.png && echo plik-utworzony
# oczekiwane: plik-utworzony
```

### Render z wiersza poleceń bez skryptu

```bash przepis
blender -b --factory-startup -o "$PWD/r####" -F PNG -E BLENDER_WORKBENCH -f 1
test -s r0001.png && echo plik-utworzony
# oczekiwane: plik-utworzony
```

### Adres formularza z danymi środowiska

```bash przepis
BROWSER=echo blender-system-info.sh > adres.txt
grep -o 'broken_version=[^&]*' adres.txt | python3 -c 'import sys, urllib.parse; print(urllib.parse.unquote_plus(sys.stdin.read().strip()))'
grep -c '^https://redirect.blender.org/?type=bug_report' adres.txt
# oczekiwane: broken_version=5.2.1 LTS
# oczekiwane: 1
```

Adres zawiera pola `os`, `gpu` (tylko odnośnik do instrukcji: pomocnik nie zbiera danych karty
graficznej) i `broken_version` z gałęzią i skrótem commita. Skopiuj go do zgłoszenia i dopisz dane
z `dane-srodowiska.py`.

### Samo polecenie bez przeglądarki

```bash przepis
env -u BROWSER blender-system-info.sh > samo.txt 2>&1
cat samo.txt
# oczekiwane: Collecting system information...
```

## Najczęstsze pułapki

- Bez `BROWSER=echo` polecenie kończy się kodem 0 i wypisuje tylko „Collecting system
  information...”: adres poszedł do nieistniejącej przeglądarki.
- Pomocnik działa tylko przez nakładkę w `bin/` albo pełną ścieżkę programu: wyznacza katalog
  Pythona z `$0`, więc kopia lub dowiązanie w innym miejscu daje „Failed to find Python executable”.
- Samo `blender-system-info.sh` nie dowodzi usterki: najpierw sprawdź listę znanych pułapek.
- Raport bez najmniejszej sceny odtwarzającej błąd jest trudny do zbadania; twórcy nie widzą
  Twoich plików.
- Zgłoszenie z innymi ustawieniami niż fabryczne bywa nieodtwarzalne; dodawaj `--factory-startup`.
- `-E` z błędną nazwą silnika nie zgłasza błędu, tylko po cichu bierze silnik domyślny.

## Weryfikacja wyniku

1. Adres z `BROWSER=echo blender-system-info.sh` zawiera `os` i `broken_version=5.2.1+LTS`.
2. Dane z `dane-srodowiska.py` zgadzają się z wyjściem pomocnika (wersja, system).
3. Minimalna scena renderuje się na ustawieniach fabrycznych i daje niepusty plik (`test -s`).
4. Opis zgłoszenia ma: oczekiwany wynik, rzeczywisty wynik, kroki odtworzenia i dane środowiska.
5. W załącznikach nie ma plików klienta ani sekretów; scena odtwarzająca jest zbudowana od zera.

## Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| `references/zgloszenie-bledu.md` | przebieg zgłoszenia błędu: co zbiera pomocnik, jak przygotować raport, co załączyć |
| `references/zbieranie-danych.md` | opcje Blendera i polecenia do zebrania danych o programie, systemie i silnikach |
| `references/znane-pulapki.md` | zanim zgłosisz błąd: objaw, przyczyna, naprawa dla wersji 5.2.1 |
| `references/minimalne-odtworzenie.md` | jak zbudować najmniejszą scenę odtwarzającą błąd renderu, eksportu lub animacji |
| `scripts/dane-srodowiska.py` | dane o Blenderze, Pythonie, systemie i silnikach, używane w przepisie danych środowiska |
| `scripts/minimalny-render.py` | najmniejsza scena renderowana wybranym silnikiem, używana w przepisach minimalnego renderu |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `blender-system-info-sh` · danaco-id-0009 · plik `SKILL.md`
