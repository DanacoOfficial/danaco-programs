---
name: chardetect
description: "Rozpoznaje kodowanie znaków pliku albo strumienia (chardet 7.6.0): UTF-8, Windows-1250, ISO-8859-2, CP852 i dziesiątki innych, z językiem (-l), zawężeniem kandydatów (-i, -x, -e) i wynikiem do iconv (--minimal). Używaj zawsze, gdy plik CSV lub tekst od klienta pokazuje krzaki zamiast polskich liter, gdy trzeba ustalić kodowanie przed konwersją iconv, odróżnić Windows-1250 od ISO-8859-2 w starych eksportach albo sprawdzić, czy plik jest już w UTF-8. Konwersję wykonuje iconv, walidację tabeli frictionless."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0111
  program: chardetect
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "7.6.0"
---

# chardetect

Zgadywanie kodowania na podstawie statystyki bajtów. Wynik to podpowiedź: rozstrzyga próbne
odczytanie i obejrzenie liter `ąćęłńóśźż`.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `chardetect` → `/danaco-nexus/danaco-programs/dzwiek/glos/srodowisko/bin/chardetect` |
| wersja | `chardetect --version` → `chardet 7.6.0` |
| inne kopie | `/usr/bin/chardetect` (chardet 5.2 systemu) — polskie ISO-8859-2 rozpoznaje jako ISO-8859-1 |
| Python z biblioteką | `/danaco-nexus/danaco-programs/dzwiek/glos/srodowisko/bin/python` |

Polecenie pochodzi z zależności środowiska `dzwiek/glos`; przy jego przebudowie sprawdź, czy nadal jest.
W skryptach wołaj je po nazwie z `PATH` Danaco albo pełną ścieżką nakładki, nie `/usr/bin/chardetect`.

Kiedy co innego: kodowanie znane — od razu `iconv`; walidacja i opis tabeli — `frictionless`;
kodowanie zadeklarowane w pliku (`<?xml encoding=…>`, `charset=` w HTML) — wierz deklaracji.

## Przepisy

### Rozpoznanie i konwersja polskiego pliku

```bash przepis
printf 'Zażółć gęślą jaźń, źródło świateł w Łodzi i Śląsku.\n' > u.txt
iconv -f UTF-8 -t CP1250 u.txt > w.txt
iconv -f UTF-8 -t ISO-8859-2 u.txt > i.txt
chardetect --minimal u.txt w.txt i.txt
iconv -f "$(chardetect --minimal w.txt)" -t UTF-8 w.txt > w-utf8.txt && head -c 14 w-utf8.txt; echo
# oczekiwane: utf-8
# oczekiwane: Windows-1250
# oczekiwane: ISO-8859-2
# oczekiwane: Zażółć
```

Nazwy z `--minimal` przyjmuje `iconv`. Pewność dla polskich plików bywa bardzo niska (0,07) mimo
trafnej odpowiedzi, więc nie odrzucaj wyniku z powodu liczby — sprawdź litery po konwersji.

### Krótki tekst: zawęź kandydatów

```bash przepis
printf 'Łódź\n' | iconv -t CP1250 > k.txt
chardetect k.txt
chardetect -i windows-1250,iso-8859-2,utf-8 k.txt
# oczekiwane: MacTurkish
# oczekiwane: Windows-1250
```

Na kilku słowach statystyka zawodzi. Dla plików z Polski zawęź listę: Excel pod Windows daje
`windows-1250`, stare systemy uniksowe `iso-8859-2`, programy DOS `cp852`.

### Język, stdin i przypadki brzegowe

```bash przepis
printf 'Zażółć gęślą jaźń, źródło świateł w Łodzi i Śląsku. Ćma.\n' | iconv -t CP852 > d.txt
chardetect -l d.txt
cat d.txt | chardetect
echo abc > a.txt; : > e.txt
chardetect a.txt e.txt
# oczekiwane: cp852 pl (Polish)
# oczekiwane: stdin:
# oczekiwane: a.txt: ascii with confidence 1.0
# oczekiwane: e.txt: utf-8 with confidence 0.1
```

Krótszy tekst w CP852 bywa brany za grecki `cp737` — przy plikach z DOS dodaj `-e dos` albo `-i cp852,…`.
Pusty plik dostaje `utf-8` (zmienia to `--empty-input-encoding`), dane nierozpoznane — `Windows-1252`
(`--no-match-encoding`). Czysty ASCII nie wymaga konwersji.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `ISO-8859-1` dla polskiego pliku | wywołany systemowy `/usr/bin/chardetect` 5.2 | `chardetect` z `PATH` Danaco (7.6.0) |
| egzotyczne kodowanie (`MacTurkish`) | za krótki tekst | `-i windows-1250,iso-8859-2,utf-8` |
| `iconv: illegal input sequence` | plik mieszany albo zła odpowiedź | sprawdź fragment `head -c`, zawęź kandydatów; `iconv -c` gubi znaki |
| `-e windows-1250` odrzucone | `-e` przyjmuje erę (`legacy_iso`, `dos`, `modern_web`…), nie kodowanie | listę kodowań podaj w `-i` |
| bardzo długi czas na pliku wielogigabajtowym | czyta cały plik | `head -c 1000000 plik \| chardetect` |

Tekst `ZaĹĽĂłĹ‚Ä‡` to UTF-8 odczytany jako CP1250 i zapisany ponownie (podwójne kodowanie):
naprawia go `iconv -f UTF-8 -t CP1250`, nie kolejne zgadywanie.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `chardetect` · danaco-id-0111 · plik `SKILL.md`
