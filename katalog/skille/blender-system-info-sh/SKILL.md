---
name: blender-system-info-sh
description: "Pomocnik z paczki Blendera 5.2.1: zbiera wersję Blendera, systemu i Pythona, buduje adres formularza zgłoszenia błędu na blender.org i próbuje otworzyć go w przeglądarce; na serwerze bez przeglądarki nic się nie otwiera, a wynik czytasz z wyjścia. Nie renderuje i nie tworzy grafiki. Sięgnij po ten skill, gdy trzeba zgłosić błąd Blendera twórcom, przygotować raport z wersją programu i systemu, odtworzyć błąd najmniejszą sceną albo ustalić, czy objaw to znana pułapka, a nie usterka. Sama wersja Blendera to blender --version, praca z modelem 3D to polecenie blender."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program Blender (pomocnik blender-system-info.sh z jego paczki): GPL-2.0-or-later"
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-3d, narzędzie uruchom"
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
wersję Blendera, systemu i Pythona, buduje z nich adres formularza zgłoszenia błędu na
blender.org i próbuje otworzyć ten adres w przeglądarce. Na serwerze danaco-nexus nie ma
przeglądarki, więc nic się nie otwiera; wynik odczytuje się z wyjścia polecenia.
`blender-system-info.sh` niczego nie renderuje i nie tworzy grafiki.

Używaj `blender-system-info.sh`, gdy:

- zgłaszasz błąd Blendera do twórców i potrzebujesz kompletu danych o programie i systemie,
- przygotowujesz raport o błędzie i chcesz mieć wersję Blendera, systemu i Pythona w jednym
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

- Zbiera: wersję Blendera, system operacyjny i wersję Pythona.
- Buduje adres formularza zgłoszenia błędu z wypełnionymi danymi środowiska.
- Próbuje otworzyć adres w przeglądarce; na serwerze bez przeglądarki nie dzieje się nic.
- Nie renderuje, nie otwiera sceny, nie sprawdza poprawności projektów i nie wysyła zgłoszenia.
- Nie diagnozuje błędu: dostarcza tylko dane o środowisku. Opis kroków do odtworzenia musisz
  przygotować sam (`references/minimalne-odtworzenie.md`).

Zgłoszenie błędu składa człowiek w formularzu; adres z wypełnionymi danymi bierzesz z wyjścia
polecenia. Szczegółowy przebieg i listę rzeczy do załączenia opisuje `references/zgloszenie-bledu.md`.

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

### Nazwy silników renderu

```bash przepis
blender -b --factory-startup --python-expr "import bpy; print('silniki:', [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items])" | grep silniki
# oczekiwane: CYCLES
```

Jeśli w wyniku brakuje `CYCLES` albo pojawia się nazwa, której nie znasz, to jest dana do
zgłoszenia.

### Zebranie danych do zgłoszenia błędu

```bash przepis-bez-uruchomienia
# powód: wynik zależy od systemu, a pomocnik próbuje otworzyć przeglądarkę, której serwer nie ma
blender-system-info.sh
```

Wynik odczytaj z wyjścia polecenia; adres formularza z wypełnionymi danymi skopiuj do
zgłoszenia. Dopisz własne dane z `dane-srodowiska.py`.

## Najczęstsze pułapki

- Polecenie próbuje otworzyć przeglądarkę, a na serwerze jej nie ma; brak okna nie jest błędem,
  wynik czytaj z wyjścia.
- Samo `blender-system-info.sh` nie dowodzi usterki: najpierw sprawdź listę znanych pułapek.
- Raport bez najmniejszej sceny odtwarzającej błąd jest trudny do zbadania; twórcy nie widzą
  Twoich plików.
- Zgłoszenie z innymi ustawieniami niż fabryczne bywa nieodtwarzalne; dodawaj `--factory-startup`.
- `-E` z błędną nazwą silnika nie zgłasza błędu, tylko po cichu bierze silnik domyślny.

## Weryfikacja wyniku

1. Wyjście `blender-system-info.sh` zawiera wersję Blendera 5.2.1, system i wersję Pythona.
2. Dane z `dane-srodowiska.py` zgadzają się z wyjściem pomocnika (wersja, system).
3. Minimalna scena renderuje się na ustawieniach fabrycznych i daje niepusty plik (`test -s`).
4. Opis zgłoszenia ma: oczekiwany wynik, rzeczywisty wynik, kroki odtworzenia i dane środowiska.
5. W załącznikach nie ma plików klienta ani sekretów; scena odtwarzająca jest zbudowana od zera.

## Licencja programu

Blender i dołączone pomocnicze skrypty wydano na licencji GPL-2.0-or-later. Licencja dotyczy
programu, nie wyników jego pracy. Dane środowiska zebrane pomocnikiem są informacjami o
systemie i nie podlegają osobnej licencji.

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
