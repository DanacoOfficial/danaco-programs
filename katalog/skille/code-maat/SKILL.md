---
name: code-maat
description: "Analizuje historię zmian git (nie treść kodu): gorące punkty — pliki zmieniane najczęściej, sprzężenia zmian — pliki zmieniane zawsze razem bez jawnej zależności, autorstwo i rozproszenie wiedzy (authors, entity-ownership, main-dev, author-churn), wiek i przyrost kodu (age, abs-churn); wynik CSV z logu git w ustalonym formacie. Używaj zawsze, gdy pada „które pliki zmieniają się najczęściej”, „co trzeba zmieniać razem”, „kto zna ten moduł”, „gdzie refaktoryzować najpierw”, „archeologia repozytorium klienta”, także przed przydziałem przeglądu kodu. Rozmiar i języki kodu liczy scc, złożoność funkcji lizard, rozmiar repozytorium git-sizer."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (/danaco-nexus/danaco-programs/bin/code-maat, JAR na JDK 21), offline; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0671
  program: code-maat
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "1.0.4"
---

# code-maat

Czyta wyeksportowany log gita i liczy statystyki na poziomie plików (encji) i autorów. Nie
otwiera repozytorium samodzielnie — log trzeba przygotować w dokładnie określonym formacie.
Wynik to CSV na standardowym wyjściu; jedna analiza (`-a`) na wywołanie.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| wersja | 1.0.4 (`code-maat-1.0.4-standalone.jar`, JDK 21; baner podaje `1.0-SNAPSHOT`) |
| format logu `-c git2` | `git log --all --numstat --date=short --pretty=format:'--%h--%ad--%aN' --no-renames` |
| progi domyślne | `-n 5` (min. rewizji), `-m 5` (min. wspólnych rewizji), `-i 30` (min. % sprzężenia) |
| start | około 1–2 s (JVM) |

Kiedy co innego: rozmiar i języki — `scc`; złożoność funkcji — `lizard`; rozmiar repozytorium —
`git-sizer`; kto zmienił konkretny wiersz — `git blame`.

## Przepisy

Repozytorium z sześcioma commitami dwóch autorów (pliki `a.py` i `b.py` zmieniane razem) i
gotowy `log.txt` tworzy `scripts/log-probny.sh`. Małe repozytorium wymaga obniżonych progów.

### Podsumowanie i gorące punkty

```bash przepis
bash "$SKILL_DIR/scripts/log-probny.sh" repo >/dev/null && cd repo
code-maat -l log.txt -c git2 -a summary
code-maat -l log.txt -c git2 -a revisions -n 1
# oczekiwane: number-of-commits,6
# oczekiwane: number-of-authors,2
# oczekiwane: b.py,4
# oczekiwane: a.py,3
# oczekiwane: c.md,2
```

`revisions` sortuje pliki według liczby zmian — na prawdziwym repozytorium to lista kandydatów
do refaktoryzacji i przeglądu (połącz ze złożonością z `lizard`: często zmieniany i złożony plik
to najdroższe miejsce w kodzie).

### Sprzężenia zmian i pułapka progów

```bash przepis
bash "$SKILL_DIR/scripts/log-probny.sh" repo >/dev/null && cd repo
code-maat -l log.txt -c git2 -a coupling | grep -c . || true
code-maat -l log.txt -c git2 -a coupling -n 1 -m 1 -i 1
# oczekiwane: 1
# oczekiwane: a.py,b.py,85,4
```

Z progami domyślnymi wynik to sam nagłówek CSV — na małym repozytorium wszystko zostaje odcięte.
Na prawdziwym repozytorium (setki commitów) zostaw domyślne progi, bo odsiewają przypadkowe
zbiegi. Kolumny: plik, plik sprzężony, stopień w procentach, średnia liczba rewizji obu plików. `a.py` i
`b.py` zmieniają się razem w 85% rewizji — ukryte sprzężenie, które
warto wyjaśnić (wspólny moduł, brakująca abstrakcja).

### Autorstwo

```bash przepis
bash "$SKILL_DIR/scripts/log-probny.sh" repo >/dev/null && cd repo
code-maat -l log.txt -c git2 -a authors -n 1
code-maat -l log.txt -c git2 -a main-dev -n 1 | grep '^c.md'
# oczekiwane: entity,n-authors,n-revs
# oczekiwane: b.py,2,4
# oczekiwane: c.md,Bartek Kowal
```

`main-dev` podaje głównego autora pliku według dodanych wierszy — „kto zna ten moduł” przy
przydziale przeglądu. Pliki z wieloma autorami i bez wyraźnego właściciela to ryzyko utrzymania.

## Pozostałe analizy

`-a` przyjmuje m.in.: `entity-ownership`, `author-churn`, `entity-churn`, `abs-churn` (przyrost w
czasie), `age` (miesiące od ostatniej zmiany, z `-d` datą odniesienia), `soc` (suma sprzężeń),
`fragmentation`, `communication`. Pełna lista: `code-maat -h`.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| sam nagłówek CSV | progi domyślne na małym repozytorium | `-n 1 -m 1 -i 1` tylko do prób |
| błąd parsowania logu | inny format `git log` | dokładnie polecenie z tabeli wyżej |
| zmiany nazw liczone jako nowe pliki | `--no-renames` w logu | świadomie: format `git2` tego wymaga |
| `OutOfMemoryError` przy wielkim logu | domyślna sterta JVM | `java -Xmx4g -jar …/code-maat-1.0.4-standalone.jar` |
| wynik zdominowany przez pliki generowane | lockfile, kod wygenerowany w historii | odfiltruj log (`-- . ':!package-lock.json'` w `git log`) |

## Pliki paczki

- `scripts/log-probny.sh` — uruchom, gdy potrzebujesz repozytorium z historią dwóch autorów i
  gotowego `log.txt` w formacie `git2` do prób analiz.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `code-maat` · danaco-id-0671 · plik `SKILL.md`
