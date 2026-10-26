---
skill: git
danaco-id: danaco-id-0712
program: git
plik: references/historia-i-odzyskiwanie.md
temat: "Przepisywanie historii bez terminala, range-diff, cherry-pick, publikacja i typowe błędy gita na serwerze"
---

# git — przepisywanie historii i diagnoza błędów

Kiedy czytać ten plik: przed porządkowaniem commitów przed PR (łączenie, zmiana kolejności,
poprawa komunikatów), przed przeniesieniem pojedynczego commita na inną gałąź, przed publikacją
przepisanej historii oraz gdy git zwraca błąd, którego przyczyny nie widać od razu.

## Zasady

- Historię opublikowaną (wypchniętą, używaną przez innych) przepisuj tylko za zgodą właściciela
  repozytorium. Publikacja wyłącznie `git push --force-with-lease` — odmówi, jeśli ktoś w międzyczasie
  dopchnął commity (komunikat `! [rejected] … (stale info)`); `--force` nadpisałby jego pracę.
- Przed każdą operacją przepisującą: `git branch kopia-$(date +%H%M)`. Gałąź kosztuje 41 bajtów,
  a daje punkt odniesienia dla `range-diff` i powrotu.
- Commit atomowy: jedna zmiana logiczna, przechodzące testy, komunikat „co i dlaczego”. Formatowanie,
  przenosiny plików i zmiany logiki trzymaj w osobnych commitach — `blame` i przegląd zostają czytelne.

## Rebase interaktywny bez terminala

Na serwerze `GIT_EDITOR=true`, więc `git rebase -i` bez dodatkowej zmiennej przyjmuje listę bez zmian.
Listę commitów zmienia `GIT_SEQUENCE_EDITOR` — dowolne polecenie edytujące plik w miejscu:

```bash
git branch kopia
GIT_SEQUENCE_EDITOR="sed -i '2s/^pick/squash/'" git rebase -i HEAD~3     # drugi commit wchłonięty przez pierwszy
GIT_SEQUENCE_EDITOR="sed -i '3s/^pick/drop/'" git rebase -i HEAD~3       # trzeci usunięty
GIT_SEQUENCE_EDITOR="sed -i '1s/^pick/reword/'" git rebase -i HEAD~3     # reword przy GIT_EDITOR=true zostawia stary komunikat
git commit --amend -m "Nowy komunikat ostatniego commita"
```

Sprawdzone na repozytorium z `scripts/repo-probne.sh`: squash dwóch z trzech ostatnich commitów
zmniejszył liczbę commitów z 20 do 19. Przy `GIT_EDITOR=true` komunikat połączonego commita to
sklejone komunikaty obu; własny ustaw potem `git commit --amend -m`.

Konflikt w trakcie rebase: `git status`, rozwiązanie (dla kodu strukturalnego `mergiraf solve plik`),
`git add plik`, `git rebase --continue`; wycofanie całości: `git rebase --abort`.

## range-diff: dowód, że przepisanie zmieniło tylko to, co miało

```bash
git range-diff kopia~3..kopia HEAD~2..HEAD
```

Porównuje serie commitów przed i po: `=` — commit bez zmian, `!` — zmieniony (pokazuje różnicę
w komunikacie i treści), `<` / `>` — commit tylko po jednej stronie. Po czystym squashu oczekuj jednego
`!` z połączoną treścią i żadnych innych różnic w kodzie.

## cherry-pick

```bash
git cherry-pick <hash>            # na bieżącą gałąź
git cherry-pick -x <hash>         # dopisuje do komunikatu „(cherry picked from commit …)”
git cherry-pick --abort           # przy konflikcie, gdy commit zależy od wcześniejszych
```

`-q` nie istnieje (kod 129). Seria commitów: `git cherry-pick A^..B` (od A do B włącznie).

## Publikacja przepisanej gałęzi

Wypchnięcie wykonuj tylko na zlecenie i tylko na gałąź, którą przepisałeś:

```bash
git fetch origin
git range-diff origin/galaz...HEAD          # co różni zdalną i lokalną wersję
git push --force-with-lease origin galaz
```

Każdy, kto ma lokalną kopię tej gałęzi, musi zrobić `git fetch` i `git reset --hard origin/galaz`
(po zabezpieczeniu własnych zmian) — poinformuj zespół przed publikacją.

## Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `nie można zablokować pliku konfiguracyjnego …/.gitconfig: Brak dostępu` | `~` zamknięty, `--global` | konfiguracja w repozytorium, `-c`, zmienne `GIT_*` |
| `Przerwano składanie z powodu pustego komunikatu zapisu` | `GIT_EDITOR=true`, brak `-m` | `-m` albo `-F plik` |
| `nie można wykryć automatycznie adresu e-mail` | brak tożsamości | `-c user.email=…` lub zmienne `GIT_AUTHOR_*`, `GIT_COMMITTER_*` |
| clone albo fetch „wisi” | czeka na hasło bez terminala | `GIT_TERMINAL_PROMPT=0`, pomocnik `gh auth git-credential` |
| bisect wskazuje przypadkowy commit | test zwraca 127 lub 1 z innego powodu | test poza repozytorium, `exit 125` dla commitów niebudowalnych |
| repozytorium w stanie bisect, odłączony HEAD | brak `git bisect reset` | `git bisect reset` |
| `fatal: '…' is already used by worktree at …` | ta sama gałąź w dwóch worktree | inna gałąź albo `git worktree remove` |
| `! [rejected] … (stale info)` przy push | ktoś dopchnął, `--force-with-lease` zadziałał | `fetch`, `range-diff`, decyzja z właścicielem |
| zgubione commity po reset albo rebase | — | `git reflog`, `git reset --hard 'HEAD@{n}'` |
| `log`, `blame` w klonie częściowym trwają długo albo wymagają sieci | bloby pobierane na żądanie | to cecha `--filter=blob:none`; pełny klon, gdy pracujesz offline |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `git` · danaco-id-0712 · plik `references/historia-i-odzyskiwanie.md`
