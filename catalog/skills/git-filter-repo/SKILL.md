---
name: git-filter-repo
description: "Trwale przepisuje całą historię repozytorium git (git-filter-repo a40bce548d2c): usuwa pliki i sekrety ze wszystkich commitów (--invert-paths, --replace-text, --sensitive-data-removal), wycina duże bloby (--strip-blobs-bigger-than), wydziela podkatalog do osobnego repozytorium z historią (--subdirectory-filter), zmienia autorów (--mailmap), a --analyze raportuje rozmiary ścieżek bez żadnej zmiany. Używaj zawsze, gdy pada „usuń hasło albo klucz z historii gita”, „repozytorium jest za duże przez stare binaria”, „wydziel moduł z monorepo z historią”, „zmień adres e-mail autora we wszystkich commitach”. Operacja jest nieodwracalna i zmienia hashe — tylko na świeżym klonie i za zgodą właściciela repozytorium."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (/danaco-nexus/danaco-programs/bin/git-filter-repo, skrypt Pythona 3) albo jako git filter-repo, offline, bez okna; pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-0714
  program: git-filter-repo
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "a40bce548d2c"
---

# git-filter-repo — przepisywanie historii gita

Skrypt Pythona (`/danaco-nexus/danaco-programs/code/narzedzia/git-filter-repo/git-filter-repo`),
rekomendowany przez projekt Git następca `git filter-branch`. Dla każdego commita buduje drzewo na
nowo według reguł i przepisuje historię — wszystkie hashe od pierwszego zmienionego commita
w górę są nowe. Wersja ma postać identyfikatora commita (`git-filter-repo --version` → `a40bce548d2c`).

## Kiedy sięgać, a kiedy po inny program

- Sekret (hasło, klucz API) trafił do historii — `git rm` usuwa go tylko z nowych commitów, stary
  commit nadal go zawiera (`git show <stary>:plik`).
- Stare duże binaria rozdmuchały `.git`; wydzielenie modułu z monorepo z zachowaniem `blame`;
  ujednolicenie autorów.
- Znalezienie sekretów w historii: `gitleaks`, `trufflehog` — najpierw szukasz, potem czyścisz.
- Ocena, czy repozytorium jest za duże: `git-sizer`. Duże pliki na przyszłość: `git-lfs`
  (`git lfs migrate import` też przepisuje historię, ale zostawia pliki w magazynie LFS).
- Zwykłe cofnięcie zmiany: `git revert` — nie przepisuje historii i jest bezpieczne we wspólnym repozytorium.

Najpierw unieważnij wyciekły sekret u dostawcy. Czyszczenie historii to porządek, nie ochrona:
klony, forki i pamięć podręczna hostingu nadal go mają.

## Procedura bezpieczna

1. Świeży klon z kopią obiektów: `git clone --no-local zrodlo praca` (bez `--no-local` lokalny klon
   używa twardych dowiązań do obiektów oryginału). Oryginał zostaje nietknięty do końca weryfikacji.
2. `git-filter-repo --analyze` — raport bez zmian.
3. Jedno uruchomienie ze wszystkimi regułami naraz (każde uruchomienie przepisuje wszystkie hashe).
4. Weryfikacja po ścieżce i po treści (niżej), dopiero potem publikacja za zgodą właściciela.

Repozytorium próbne z sekretem i dużym plikiem tworzy `scripts/repo-z-sekretem.sh <katalog>`.

## Sposób użycia

Raport rozmiarów (tylko odczyt) trafia do `.git/filter-repo/analysis/`: `path-all-sizes.txt`,
`path-deleted-sizes.txt` (pliki już usunięte, a wciąż w historii), `extensions-all-sizes.txt`,
`blob-shas-and-paths.txt`, `renames.txt`.

```bash przepis
bash "$SKILL_DIR/scripts/repo-z-sekretem.sh" zrodlo >/dev/null
git clone -q --no-local zrodlo praca && cd praca
git-filter-repo --analyze >/dev/null
sed -n 3,4p .git/filter-repo/analysis/path-all-sizes.txt
# oczekiwane: 200000
# oczekiwane: dane.bin
```

Usunięcie pliku ze wszystkich commitów: `--path` **wybiera**, co zostaje, dopiero `--invert-paths`
odwraca to w „usuń”. Samo `--path X` zostawiłoby w historii wyłącznie X — najczęstsza pomyłka.
Po zakończeniu program usuwa zdalne `origin`, żeby przepisana historia nie poszła przypadkiem
do oryginału.

```bash przepis
bash "$SKILL_DIR/scripts/repo-z-sekretem.sh" zrodlo >/dev/null
git clone -q --no-local zrodlo praca && cd praca
git-filter-repo --invert-paths --path src/sekret.env >/dev/null 2>&1
echo "commity z plikiem: $(git log --all --oneline -- src/sekret.env | wc -l)"
echo "zdalne: $(git remote | wc -l)"
ls src
# oczekiwane: commity z plikiem: 0
# oczekiwane: zdalne: 0
# oczekiwane: a.py
```

Redakcja treści bez usuwania pliku: plik reguł `szukany==>zamiennik` (bez `==>` zamiennikiem jest
`***REMOVED***`; prefiks `regex:` i `glob:` dla wzorców). Reguły pochodzą zwykle z raportu `gitleaks`.

```bash przepis
bash "$SKILL_DIR/scripts/repo-z-sekretem.sh" zrodlo >/dev/null
printf 'sk-abc123xyz==>***USUNIETO***\n' > zamiany.txt
git clone -q --no-local zrodlo praca && cd praca
git-filter-repo --replace-text ../zamiany.txt >/dev/null 2>&1
git show HEAD:src/sekret.env
echo "wystapienia w historii: $(git log --all -p | grep -c abc123 || true)"
# oczekiwane: TAJNY_KLUCZ=***USUNIETO***
# oczekiwane: wystapienia w historii: 0
```

Duże bloby z całej historii, niezależnie od ścieżki; próg dobieraj z raportu `--analyze`:

```bash przepis
bash "$SKILL_DIR/scripts/repo-z-sekretem.sh" zrodlo >/dev/null
git clone -q --no-local zrodlo praca
przed=$(du -sk praca/.git | cut -f1)
(cd praca && git-filter-repo --strip-blobs-bigger-than 50K >/dev/null 2>&1)
po=$(du -sk praca/.git | cut -f1)
[ "$po" -lt "$przed" ] && echo "mniejsze o $((przed - po)) KB"
echo "commity z dane.bin: $(git -C praca log --all --oneline -- dane.bin | wc -l)"
# oczekiwane: mniejsze o
# oczekiwane: commity z dane.bin: 0
```

Wydzielenie podkatalogu: pliki z `src/` lądują w korzeniu, zostają tylko commity, które go dotyczyły
(tu 2 z 3 — commit z samym `dane.bin` znika jako pusty).

```bash przepis
bash "$SKILL_DIR/scripts/repo-z-sekretem.sh" zrodlo >/dev/null
git clone -q --no-local zrodlo modul && cd modul
git-filter-repo --subdirectory-filter src >/dev/null 2>&1
echo "pliki: $(ls | tr '\n' ' ')commity: $(git rev-list --count HEAD)"
# oczekiwane: pliki: a.py sekret.env commity: 2
```

Bezpiecznik: na repozytorium, które nie wygląda na świeży klon (więcej niż jeden wpis w reflogu
HEAD), program odmawia z kodem 1. Właściwa reakcja to nowy klon, nie odruchowe `--force`.

```bash przepis
bash "$SKILL_DIR/scripts/repo-z-sekretem.sh" zrodlo >/dev/null
cd zrodlo
git-filter-repo --invert-paths --path src/sekret.env 2>&1 | head -2 || true
git-filter-repo --invert-paths --path src/sekret.env >/dev/null 2>&1 || echo "kod=$?"
# oczekiwane: Refusing to destructively overwrite repo history
# oczekiwane: kod=1
```

## Weryfikacja i publikacja

- Po ścieżce: `git log --all --oneline -- ŚCIEŻKA` — pusto.
- Po treści: `git log --all -p | grep -c sekret` — 0 (sam `--replace-text` nie zmienia nazw plików,
  więc kontrola po ścieżce nie wystarczy); najpewniej `gitleaks git .` na świeżym klonie wyniku.
- Rozmiar: `du -sh .git` przed i po; projekt nadal się buduje i przechodzi testy.
- Publikacja wyłącznie na zlecenie właściciela, po poinformowaniu wszystkich z dostępem:
  `git remote add origin URL`, potem wypchnięcie z wymuszeniem wszystkich gałęzi i tagów. Każdy
  posiadacz klonu musi go usunąć i sklonować od nowa.

`--sensitive-data-removal` (`--sdr`) przed przepisaniem pobiera wszystkie referencje z `origin`,
nie usuwa `origin`, a na końcu wypisuje „First Changed Commit(s)” i listę dalszych kroków (wypchnięcie
`--mirror`, kontakt z administratorem hostingu, ponowne klony u współpracowników) — używaj go przy
wycieku sekretu z repozytorium zdalnego. Pełny przegląd opcji i scenariuszy:
`references/options-and-scenarios.md`.

## Pułapki

- `--path` bez `--invert-paths` zostawia **tylko** wskazaną ścieżkę — reszta historii znika.
- Brak `refs/original` jak w `filter-branch`: jedyny odwrót to oryginał sprzed operacji.
- Hashe zmieniają się także w commitach, których reguła nie dotyczyła (nowy rodzic → nowy hash).
- Płytki klon (`--depth`) ukrywa część historii przed analizą i czyszczeniem — klonuj w całości.
- Wyniki i klony robocze trzymaj w `$TMPDIR` albo w katalogu projektu; `rm` przenosi do kosza
  `/danaco-nexus/danaco-trash`, więc usunięty klon z sekretem leży tam jeszcze do dobowego opróżnienia.

## Pliki paczki

- `scripts/repo-z-sekretem.sh` — uruchom, gdy potrzebujesz repozytorium źródłowego do prób
  (sekret w `src/sekret.env`, duży plik w historii, trzy commity).
- `references/options-and-scenarios.md` — czytaj przy łączeniu kilku operacji w jednym przebiegu,
  przy `--mailmap`, `--path-rename`, `--refs`, `--dry-run`, łańcuchu gitleaks → `--replace-text`
  i przy publikacji przepisanej historii.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `git-filter-repo` · danaco-id-0714 · plik `SKILL.md`
