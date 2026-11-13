---
name: mergiraf
description: "Rozwiązuje konflikty scalania git według drzewa składni (tree-sitter: Python, JavaScript i TypeScript, Rust, Go, Java, Kotlin, C i C++, JSON, YAML, TOML, Markdown i inne) — jako sterownik scalania w repozytorium albo jednorazowo poleceniem mergiraf solve na pliku z konfliktem; scala dwie niezależne zmiany obok siebie (importy, klucze), zostawia prawdziwe konflikty człowiekowi i pozwala przejrzeć swoje decyzje. Używaj zawsze, gdy pada „konflikt przy merge albo rebase”, „dwie gałęzie dopisały importy lub klucze i git się kłóci”, „rozwiąż konflikty w tym repozytorium”, „ustaw scalanie składniowe”. Podgląd różnic daje difft i delta, historię git."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (/danaco-nexus/danaco-programs/bin/mergiraf), offline; pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-0784
  program: mergiraf
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "0.20.0"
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

## 2. Przepisy

Repozytorium z trzema konfliktami (importy, nowe funkcje na końcu pliku, klucze JSON) tworzy
`scripts/repo-z-konfliktem.sh`. Tożsamość gita podawaj zmiennymi albo `-c` — `~/.gitconfig` na
serwerze nie powstanie.

### Tryb jednorazowy: mergiraf solve na plikach w konflikcie

```bash przepis
bash "$SKILL_DIR/scripts/repo-z-konfliktem.sh" repo >/dev/null && cd repo
git -c user.name=A -c user.email=a@example.com merge -q druga >/dev/null 2>&1 || git diff --name-only --diff-filter=U
mergiraf solve conf.json 2>&1 | grep -o 'Solved all conflicts' ; python3 -m json.tool conf.json | grep -c '"'
mergiraf solve app.py >/dev/null 2>&1 || echo "app.py kod=$?"
grep -c '^<<<<<<<' app.py
git status --porcelain | grep -o '?? [a-z.]*orig'
# oczekiwane: app.py
# oczekiwane: conf.json
# oczekiwane: Solved all conflicts
# oczekiwane: app.py kod=2
# oczekiwane: 1
# oczekiwane: ?? app.py.orig
```

`solve` czyta trzy wersje z indeksu gita i zostawia kopię `plik.orig` — **usuń ją przed
commitem**. Kod 0 — wszystko rozwiązane, 2 — zostały konflikty (mniejsze, ze znacznikami): tu dwie
nowe funkcje dopisane w tym samym miejscu, bo ich kolejność jest decyzją człowieka. Komunikat
„Cannot solve conflicts in diff2 style…” to informacja, nie błąd.

### Tryb stały: sterownik scalania w repozytorium

```bash przepis
bash "$SKILL_DIR/scripts/repo-z-konfliktem.sh" repo >/dev/null && cd repo
git config merge.mergiraf.driver 'mergiraf merge --git %O %A %B -s %S -x %X -y %Y -p %P -l %L'
mergiraf languages --gitattributes > .gitattributes
git check-attr merge conf.json
git -c user.name=A -c user.email=a@example.com merge -q druga >/dev/null 2>&1 || git diff --name-only --diff-filter=U
grep -c 'import' app.py
python3 -c 'import json; print(sorted(json.load(open("conf.json"))))'
# oczekiwane: conf.json: merge: mergiraf
# oczekiwane: app.py
# oczekiwane: ['port', 'tryb', 'wersja']
```

Po skonfigurowaniu `merge`, `rebase`, `cherry-pick` i `revert` przechodzą przez mergirafa dla plików z
`.gitattributes`: JSON scalił się sam, w `app.py` zostaje tylko konflikt nowych funkcji. `git config`
bez `--global` pisze do `.git/config`; `.gitattributes` warto zacommitować, ale sterownik każdy
członek zespołu ustawia u siebie — bez niego git scala po staremu, nic się nie psuje. Repozytorium
klienta, którego konfiguracji nie zmieniasz → tryb jednorazowy.

### Trzy pliki bez gita

```bash przepis
printf 'a = 1\nb = 2\n' > baza.py
printf 'a = 10\nb = 2\n' > lewa.py
printf 'a = 1\nb = 20\n' > prawa.py
mergiraf merge baza.py lewa.py prawa.py -o wynik.py
cat wynik.py
mergiraf languages | grep -c .
# oczekiwane: a = 10
# oczekiwane: b = 20
```

## 3. Procedura rozwiązywania konfliktów (z mergirafem i bez)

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

## 4. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| sterownik skonfigurowany, a konflikty jak zwykle | brak wpisu w `.gitattributes` dla rozszerzenia, albo wpis bez `merge=mergiraf` | `mergiraf languages --gitattributes`, `git check-attr merge plik` |
| `1 conflict remaining`, kod 2 | dwa nowe elementy w tym samym miejscu albo prawdziwy konflikt | rozstrzygnij ręcznie (sekcja „Procedura rozwiązywania konfliktów (z mergirafem i bez)”) |
| `?? plik.orig` po rozwiązaniu | kopia zapasowa `solve` | `rm plik.orig` przed commitem |
| scalony plik się nie kompiluje | semantyczna kolizja (np. dwie definicje tej samej nazwy) | kompilator/testy, ręczna poprawka |
| `fatal: … adresu e-mail` przy `git merge` | brak tożsamości (na serwerze `~` zamknięty) | zmienne `GIT_AUTHOR_*`/`GIT_COMMITTER_*` albo `git -c` |
| mergiraf nie rusza pliku binarnego | formaty binarne nie mają drzewa składni | wybór strony `--ours`/`--theirs` |



## 5. Łączenie z innymi programami

- `git` — `merge`, `rebase`, `range-diff`, reflog przy odwrocie.
- `difft` — przegląd scalonego pliku względem obu stron (`difft plik.orig plik`).
- `lazygit` — rozwiązywanie konfliktów przez człowieka w terminalu.
- `danaco-quality-check` — szybkie testy zmienionych plików po scaleniu.

## Pliki paczki

- `scripts/repo-z-konfliktem.sh` — uruchom, gdy potrzebujesz repozytorium z typowymi konfliktami
  (importy, klucze JSON, nowe funkcje) do prób obu trybów.
- `references/configuration-and-diagnostics.md` — czytaj przy konfiguracji sterownika (znaczenie
  `%O %A %B …`), wyłączaniu mergirafa, złym rozpoznaniu języka i wolnym scalaniu dużych plików.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `mergiraf` · danaco-id-0784 · plik `SKILL.md`
