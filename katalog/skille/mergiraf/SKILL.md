---
name: mergiraf
description: "mergiraf 0.20: rozwiązywanie konfliktów scalania git według drzewa składni (tree-sitter, 49 języków i formatów: Python, JS/TS, Rust, Go, Java, Kotlin, C/C++, JSON, YAML, TOML, Markdown…) — jako sterownik scalania w repozytorium albo jednorazowo `mergiraf solve` na pliku z konfliktem. Uczy, kiedy ufać automatowi, czego nie scali (dwie nowe rzeczy w tym samym miejscu), jak sprawdzić wynik. Sięgaj przy „konflikt przy merge/rebase”, „dwie gałęzie dodały importy/klucze i git się kłóci”, „rozwiąż konflikty w tym repozytorium”."
---

# mergiraf — konflikty scalania na poziomie składni

## 1. Kiedy mergiraf pomaga, a kiedy nie

Git scala linia po linii: dwie niezależne zmiany **obok siebie** (dwa importy dopisane pod tym samym
importem, dwa klucze dopisane po tym samym kluczu JSON) to dla niego konflikt. mergiraf parsuje trzy
wersje pliku (wspólny przodek, nasza, ich) i scala węzły drzewa składni.

Sprawdzone 02.10.2026 (repozytorium z dwiema gałęziami, każda dopisała import, funkcję na końcu
`app.py` i klucz w `conf.json`):

| Plik / zmiana | git | mergiraf |
|---|---|---|
| dwa różne importy pod `import sys` | konflikt | scalone: `import json`, `import re` |
| dwa różne klucze po `"wersja"` w JSON | konflikt | scalone, poprawny JSON |
| dwie **różne nowe funkcje** dopisane na końcu pliku | konflikt | **konflikt zostaje** (kolejność nowych elementów w tym samym miejscu jest decyzją człowieka) |
| ta sama wartość zmieniona różnie po obu stronach | konflikt | konflikt (prawdziwy, semantyczny) |
| plik binarny, składnia błędna, format spoza listy | konflikt | wycofuje się do zwykłego konfliktu |

Nie używaj mergirafa do: podglądu różnic (`difft`, `delta`), masowych przekształceń (`ast-grep`,
`jscodeshift`), naprawy historii (`git`, `git-filter-repo`).

Wersja: `mergiraf 0.20.0` (`/danaco-nexus/danaco-programs/bin/mergiraf`); działa lokalnie, bez sieci, w
ułamku sekundy (scalenie z próby: 0,22 s razem z gitem). `mergiraf languages` — 49 pozycji.

## 2. Tryb 1: sterownik scalania w repozytorium

```bash
git config merge.mergiraf.driver 'mergiraf merge --git %O %A %B -s %S -x %X -y %Y -p %P -l %L'
mergiraf languages --gitattributes >> .gitattributes
git add .gitattributes && git commit -m "Scalanie składniowe (mergiraf)"
```

Od tej chwili `merge`, `rebase`, `cherry-pick`, `revert` przechodzą przez mergirafa dla plików z
`.gitattributes`. Uwagi:

- `git config` bez `--global` (zapis w `.git/config`) — na serwerze `~` jest zamknięty, a zmiany
  globalne dotknęłyby cudzych repozytoriów.
- `.gitattributes` w repozytorium działa u każdego, ale sterownik (`merge.mergiraf.driver`) każdy
  musi mieć w swojej konfiguracji; bez niego git ignoruje wpis i scala po staremu — nic się nie psuje.
- Repozytorium klienta, którego konfiguracji nie zmieniasz → tryb 2.

## 3. Tryb 2: jednorazowo na pliku z konfliktem

```bash
git merge druga                         # konflikty: app.py (2 miejsca), conf.json (1)
git diff --name-only --diff-filter=U    # lista plików w konflikcie
mergiraf solve conf.json; echo $?       # „Solved all conflicts.”, kod 0
mergiraf solve app.py; echo $?          # „1 conflict remaining.”, kod 2 — reszta dla człowieka
```

`solve` czyta trzy wersje z indeksu gita (znaczniki w stylu diff2 nie zawierają przodka — log
„Cannot solve conflicts in diff2 style. Merging the original conflict sides from scratch instead.”
to normalna informacja). Zostawia kopię `plik.orig` — **usuń ją przed commitem**
(`git status` pokazuje `?? app.py.orig`). Kod wyjścia: 0 — wszystko rozwiązane, 2 — zostały
konflikty (plik nadal ze znacznikami, ale mniejszymi).

## 4. Procedura rozwiązywania konfliktów (z mergirafem i bez)

1. **Zrozum obie strony, nie tylko znaczniki:** `git log --oneline --left-right HEAD...MERGE_HEAD`
   i `git diff MERGE_BASE…` — po co każda gałąź zmieniała ten fragment.
2. Pliki strukturalne → `mergiraf solve` (albo sterownik zrobił to już przy scaleniu).
3. Pozostałe konflikty rozstrzygnij ręcznie. Lepszy widok: `git -c merge.conflictStyle=zdiff3 merge …`
   pokazuje też wersję przodka (`|||||||`), więc widać, co każda strona **zmieniła**, a nie tylko
   wynik. Gdy cała strona wygrywa: `git checkout --ours|--theirs plik`.
4. **Sprawdź wynik maszynowo:** brak znaczników (`git diff --check`, `grep -n '^<<<<<<<'`),
   składnia (`python3 -m py_compile`, `jq . plik.json`, kompilacja), testy projektu.
5. **Przejrzyj decyzje mergirafa**, gdy scalenie dotyczy kodu krytycznego. Sterownik wypisuje przy
   scaleniu np. „INFO Mergiraf: Solved 1 conflict. Review with: mergiraf review conf.json_hPiPxUmX”
   (sprawdzone) — to polecenie pokazuje różnicę między wynikiem mergirafa a scaleniem liniowym.
   Typowe ryzyko: oba importy/klucze są poprawne składniowo, ale semantycznie wykluczają się
   (dwa klucze konfiguracji, z których aplikacja czyta tylko pierwszy; dwie metody o tej samej nazwie
   w klasie po obu stronach — wtedy kompilator/testy to wychwycą).
6. `git add`, `git merge --continue` (lub `rebase --continue`), w opisie commita wymień ręcznie
   rozstrzygnięte miejsca.

## 5. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| sterownik skonfigurowany, a konflikty jak zwykle | brak wpisu w `.gitattributes` dla rozszerzenia, albo wpis bez `merge=mergiraf` | `mergiraf languages --gitattributes`, `git check-attr merge plik` |
| `1 conflict remaining`, kod 2 | dwa nowe elementy w tym samym miejscu albo prawdziwy konflikt | rozstrzygnij ręcznie (sekcja 4) |
| `?? plik.orig` po rozwiązaniu | kopia zapasowa `solve` | `rm plik.orig` przed commitem |
| scalony plik się nie kompiluje | semantyczna kolizja (np. dwie definicje tej samej nazwy) | kompilator/testy, ręczna poprawka |
| `fatal: … adresu e-mail` przy `git merge` | brak tożsamości (na serwerze `~` zamknięty) | zmienne `GIT_AUTHOR_*`/`GIT_COMMITTER_*` albo `git -c` |
| mergiraf nie rusza pliku binarnego | formaty binarne nie mają drzewa składni | wybór strony `--ours`/`--theirs` |

Konfiguracja zaawansowana (timeout, `MERGIRAF_DISABLE`, rozpoznawanie języka) i diagnostyka:
`references/konfiguracja-i-diagnostyka.md`.

## 6. Łączenie z innymi programami

- `git` — `merge`, `rebase`, `range-diff`, reflog przy odwrocie.
- `difft` — przegląd scalonego pliku względem obu stron (`difft plik.orig plik`).
- `lazygit` — rozwiązywanie konfliktów przez człowieka w terminalu.
- `bramka` — szybkie testy zmienionych plików po scaleniu.

Licencja: GPL-3.0 (dotyczy samego programu, nie scalanych plików).
