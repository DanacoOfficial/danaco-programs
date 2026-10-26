---
skill: lazygit
danaco-id: danaco-id-0770
program: lazygit
plik: references/klawisze-i-przepisy.md
temat: "lazygit: panele, najważniejsze klawisze i kroki typowych czynności (częściowy commit, squash, konflikt, cherry-pick)"
---

# Klawisze i kroki typowych czynności w lazygit

## Kiedy czytać ten plik

Czytaj go, gdy przygotowujesz dla człowieka instrukcję obsługi lazygit albo musisz ustalić, który klawisz wykonuje daną operację git.

## Spis treści

1. Start i panele
2. Klawisze globalne
3. Panel Files
4. Panel Branches
5. Panel Commits
6. Częściowy commit
7. Porządki w historii przed PR
8. Konflikt scalania
9. Przeniesienie commitu na inną gałąź

## 1. Start i panele

`lazygit -p /ścieżka/repo` otwiera repozytorium; pozycyjny argument wybiera panel startowy (`status`, `branch`, `log`,
`stash`), a `-f ŚCIEŻKA` włącza tryb filtra (historia, reflog i stash tylko dla plików pod ścieżką). Panele: `1` Status,
`2` Files, `3` Branches, `4` Commits, `5` Stash. Przełączanie: `tab`, `h`/`l`, strzałki. Klawisz `?` pokazuje menu klawiszy
bieżącego panelu — najlepsza ściąga.

## 2. Klawisze globalne

| Klawisz | Działanie |
|---|---|
| `z`, `Z` | cofnij, ponów (przez reflog) |
| `P`, `p`, `R` | push, pull, odśwież |
| `m` | menu rebase i scalania (kontynuuj, pomiń, przerwij) |
| `W`, `ctrl+s` | menu porównań, menu filtrów |
| `/`, `n`, `N` | szukanie i kolejne trafienia |
| `ctrl+r` | lista ostatnich repozytoriów |
| `ctrl+o` | kopiuj do schowka |
| `q`, `esc` | wyjście, powrót |

## 3. Panel Files

| Klawisz | Działanie |
|---|---|
| `space` | dodaj lub usuń plik z indeksu |
| `a` | dodaj wszystko |
| `enter` | wejdź w linie i fragmenty pliku |
| `c`, `C` | commit, commit w edytorze |
| `w` | commit bez haków (omija także kontrole jakości) |
| `A` | poprawka ostatniego commitu |
| `s`, `S` | stash, opcje stash |
| `D`, `x` | menu reset, odrzucenie zmian |
| `i` | dodaj do `.gitignore` |
| `ctrl+f` | znajdź commit bazowy dla fixupu zmienionych linii |

W widoku linii: `space` dodaje linię, `a` przełącza tryb fragmentu, `v` zaznacza zakres, `E` edytuje fragment, `b` w konflikcie
wybiera obie strony.

## 4. Panel Branches

`space` przełącza gałąź, `c` przełącza po nazwie, `-` wraca do poprzedniej, `n` tworzy nową, `r` rebase bieżącej na
wybraną, `M` scala wybraną do bieżącej, `f` fast-forward, `R` zmienia nazwę, `u` ustawia upstream, `T` tworzy tag,
`o` tworzy PR, `G` otwiera PR w przeglądarce, `ctrl+y` kopiuje adres PR.

## 5. Panel Commits

| Klawisz | Działanie |
|---|---|
| `s` | squash w dół |
| `f` | oznacz jako fixup poprzedniego |
| `S` | squash wszystkich powyżej |
| `r`, `R` | zmiana opisu w linii, w edytorze |
| `d` | usuń commit |
| `ctrl+j`, `ctrl+k` | przesuń w dół, w górę |
| `i` | interaktywny rebase od tego miejsca |
| `e`, `p` | edytuj, pick |
| `C`, `V` | cherry-pick: kopiuj, wklej |
| `t` | revert |
| `g` | menu reset do commitu |
| `b` | bisect |
| `T` | tag |

## 6. Częściowy commit

1. Panel Files (`2`), strzałkami na plik, `enter` — widok linii.
2. `space` na wybranych liniach (albo `a`, by przełączyć na cały fragment, i `space`).
3. `esc`, `c`, opis, `enter`. Reszta zmian zostaje w katalogu roboczym.

## 7. Porządki w historii przed PR

1. Panel Commits (`4`), na commicie „poprawka literówki” — `f`.
2. Kilka drobnych commitów — `s` na każdym.
3. `m` → kontynuuj rebase; w razie problemu `m` → przerwij albo `z`.
Zmiana historii wypchniętej gałęzi wymaga uzgodnienia z zespołem.

## 8. Konflikt scalania

1. `M` na gałęzi albo `r` — panel Files pokaże pliki z konfliktem.
2. `enter` na pliku — bloki konfliktu; strzałki między blokami, `space` wybiera wersję, `b` obie.
3. Po rozwiązaniu wszystkich bloków plik trafia do indeksu automatycznie; `m` → kontynuuj.

## 9. Przeniesienie commitu na inną gałąź

1. Commits: `C` na commicie (można kilka).
2. Branches: `space` na gałęzi docelowej.
3. Commits: `V` (wklej = cherry-pick). `ctrl+r` czyści schowek commitów.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `lazygit` · danaco-id-0770 · plik `references/klawisze-i-przepisy.md`
