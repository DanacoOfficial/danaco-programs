---
skill: diff
danaco-id: danaco-id-0689
program: diff
plik: references/formaty-wyjscia.md
temat: "Formaty wyjścia diff: normalny, unified, kontekstowy, dwie kolumny, skrypt ed, dyrektywy preprocesora; jak wybrać i jak czytać"
---

# Formaty wyjścia diff

## Kiedy czytać ten plik

Czytaj go, gdy trzeba dobrać format różnic do odbiorcy (człowiek, `patch`, `git apply`, przegląd kodu, skrypt `ed`),
gdy wynik `diff` jest niezrozumiały albo gdy trzeba rozpoznać format cudzego pliku łatki. Wszystkie przykłady
korzystają z dwóch plików: `a.txt` (wiersze `alfa`, `beta`, `gamma`) i `b.txt` (wiersze `alfa`, `BETA`, `gamma`).

## Spis treści

1. Format normalny
2. Format unified
3. Format kontekstowy
4. Dwie kolumny
5. Skrypt ed
6. Dyrektywy preprocesora
7. Którego formatu użyć

## 1. Format normalny

Bez opcji formatu `diff` wypisuje różnice w formacie normalnym:

```
2c2
< beta
---
> BETA
```

Wiersz `2c2` oznacza: wiersz 2 pierwszego pliku został zmieniony (`c`, od angielskiego change) na wiersz 2 drugiego
pliku. Pozostałe litery poleceń to `a` (dodano wiersze po podanym wierszu pierwszego pliku) i `d` (usunięto wiersze,
które w drugim pliku byłyby po podanym wierszu). Wiersze poprzedzone `<` pochodzą z pierwszego pliku, a poprzedzone
`>` z drugiego. Format nie zawiera kontekstu, więc `patch` stosuje go z dużym ryzykiem błędu; nadaje się do szybkiego
przeglądu przy kilku zmianach. Można go wymusić opcją `--normal`.

Dodanie wiersza `beta` do pliku bez niego daje `1a2` i wiersz `> beta`, a usunięcie `2d1` i wiersz `< beta`.

## 2. Format unified

Opcja `-u` (albo `-U N`, gdzie N to liczba wierszy kontekstu) daje format, który przyjmują `patch` i `git apply`:

```
--- a.txt	2026-10-07 10:00:00.000000000 +0200
+++ b.txt	2026-10-07 10:00:00.000000000 +0200
@@ -1,3 +1,3 @@
 alfa
-beta
+BETA
 gamma
```

Anatomia:

| Element | Znaczenie |
|---|---|
| `--- a.txt` i data | plik wejściowy (stary) wraz z czasem modyfikacji |
| `+++ b.txt` i data | plik wyjściowy (nowy) wraz z czasem modyfikacji |
| `@@ -1,3 +1,3 @@` | blok zmian: w starym pliku od wiersza 1 obejmuje 3 wiersze, w nowym od wiersza 1 obejmuje 3 wiersze |
| wiersz ze spacją na początku | kontekst, niezmieniony |
| wiersz z `-` | usunięty ze starego pliku |
| wiersz z `+` | dodany w nowym pliku |
| `\ No newline at end of file` | poprzedni wiersz nie kończy się znakiem nowego wiersza |

Gdy blok obejmuje jeden wiersz, długość jest pomijana: przy `-U0` zmiana wiersza 2 daje nagłówek `@@ -2 +2 @@`.
Opcja `--label NAZWA` (podawana dwa razy) zastępuje nazwę pliku i czas w nagłówku, co daje powtarzalną łatkę bez
zmiennych dat. Domyślny kontekst to 3 wiersze; `-U0` daje łatkę bez kontekstu, której `patch` nie zastosuje
niezawodnie.

## 3. Format kontekstowy

Opcja `-c` (albo `-C N`) daje starszy format kontekstowy:

```
*** a.txt	2026-10-07 10:00:00.000000000 +0200
--- b.txt	2026-10-07 10:00:00.000000000 +0200
***************
*** 1,3 ****
  alfa
! beta
  gamma
--- 1,3 ----
  alfa
! BETA
  gamma
```

Znak `!` oznacza wiersz zmieniony, `+` dodany, `-` usunięty. Format zajmuje więcej miejsca niż unified, bo wypisuje
kontekst dwa razy. Przyjmuje go `patch`. Stosuj go tylko wtedy, gdy odbiorca wymaga starszego formatu.

## 4. Dwie kolumny

Opcja `-y` (`--side-by-side`) wypisuje oba pliki obok siebie. Szerokość całości ustawia `-W N`. Znaki między
kolumnami: `|` dla wiersza zmienionego, `<` dla wiersza tylko w pierwszym pliku, `>` dla wiersza tylko w drugim,
brak znaku dla wiersza niezmienionego. Opcja `--suppress-common-lines` pomija wiersze wspólne, więc widać same
zmiany. Format służy do czytania przez człowieka, nie do stosowania łatki.

## 5. Skrypt ed

Opcja `-e` wypisuje skrypt dla edytora `ed`, który przekształca pierwszy plik w drugi:

```
2c
BETA
.
```

Format ma historyczne znaczenie. Do odtwarzania zmian używaj dziś unified i `patch`.

## 6. Dyrektywy preprocesora

Opcja `-D NAZWA` łączy oba pliki w jeden z dyrektywami `#ifdef` i `#ifndef`. Dla naszej pary plików:

```
alfa
#ifndef NAZWA
beta
#else /* NAZWA */
BETA
#endif /* NAZWA */
gamma
```

Format przydaje się, gdy dwie wersje pliku źródłowego mają trafić do jednego pliku sterowanego przełącznikiem
kompilacji.

## 7. Którego formatu użyć

| Odbiorca | Format |
|---|---|
| człowiek czytający zmianę | `-u`, ewentualnie `-y` |
| `patch`, `git apply` | `-u` (zalecany), `-c` |
| przegląd kodu | `-u` i `--label`, lepiej `difft` lub `delta` do składni |
| porównanie list krótkich | normalny |
| archiwalny skrypt `ed` | `-e` |
| łączenie dwóch wersji źródła | `-D` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `diff` · danaco-id-0689 · plik `references/formaty-wyjscia.md`
