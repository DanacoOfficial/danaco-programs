---
skill: lazygit
danaco-id: danaco-id-0770
program: lazygit
plik: references/odpowiedniki-git.md
temat: "Odpowiedniki operacji lazygit w poleceniach git dla agenta i skryptów"
---

# Odpowiedniki operacji lazygit w git

## Kiedy czytać ten plik

Czytaj go, gdy czynność, którą człowiek wykonałby w lazygit, musisz wykonać sam bez terminala.

## Spis treści

1. Tabela odpowiedników
2. Częściowy commit w skrypcie
3. Fixup i autosquash bez edytora
4. Cofanie i reflog
5. Porządki po nieudanym rebase

## 1. Tabela odpowiedników

| Czynność w lazygit | Polecenie git |
|---|---|
| `space` na pliku | `git add plik` / `git restore --staged plik` |
| wybór linii | `git add -p` (odpowiedzi ze stdin) albo łatka i `git apply --cached zmiana.patch` |
| `c` | `git commit -m "opis"` |
| `A` w Files | `git commit --amend --no-edit` |
| `w` | `git commit --no-verify -m "opis"` |
| `s` w Files | `git stash push -m "opis"` |
| `f` i `s` na commicie | `git commit --fixup=SHA` + `git rebase -i --autosquash SHA~1` z `GIT_SEQUENCE_EDITOR=true` |
| `r` na commicie | `git commit --amend` (ostatni) albo `git rebase -i` z `reword` |
| `C` + `V` | `git cherry-pick SHA` |
| `z` | `git reflog` + `git reset --hard HEAD@{1}` (ostrożnie) |
| `b` w Commits | `git bisect start`, `good`, `bad`, `run skrypt` |
| `M` na gałęzi | `git merge gałąź` |
| `r` na gałęzi | `git rebase gałąź` |
| `W` | `git diff A..B` (z `delta` do kolorowania) |

## 2. Częściowy commit w skrypcie

`git add -p plik` czyta odpowiedzi ze stdin, więc `printf 'y\nn\n' | git add -p plik` dodaje pierwszy fragment i pomija
drugi; kolejność fragmentów jest taka jak w `git diff`. Pojedyncze linie wewnątrz fragmentu: odpowiedź `s` (podziel)
albo przygotowana łatka z `git apply --cached`.

## 3. Fixup i autosquash bez edytora

`git commit --fixup=SHA` tworzy commit „fixup! …”, a `GIT_SEQUENCE_EDITOR=true git rebase -i --autosquash SHA~1` składa
go z poprzednim bez otwierania edytora. Dla pierwszego commitu w repozytorium użyj `--root`. Rebase zmienia historię —
nie wykonuj go na wypchniętej gałęzi bez uzgodnienia.

## 4. Cofanie i reflog

`git reflog` pokazuje poprzednie położenia `HEAD`; `git reset --hard 'HEAD@{1}'` wraca do poprzedniego. Reflog jest
lokalny i wygasa (domyślnie po 90 dniach dla osiągalnych wpisów), więc nie zastępuje wypchnięcia gałęzi. `reset --hard`
usuwa też niezatwierdzone zmiany w plikach — zrób najpierw `git stash`.

## 5. Porządki po nieudanym rebase

`git status` pokazuje „rebase in progress”; `git rebase --abort` przywraca stan sprzed rebase (w lazygit: `m` → przerwij).
Do kontynuacji po rozwiązaniu konfliktu: `git add plik` i `git rebase --continue`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `lazygit` · danaco-id-0770 · plik `references/odpowiedniki-git.md`
