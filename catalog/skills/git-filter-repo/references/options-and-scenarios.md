---
skill: git-filter-repo
danaco-id: danaco-id-0714
program: git-filter-repo
plik: references/options-and-scenarios.md
temat: "Opcje git-filter-repo, łączenie operacji, mailmap, łańcuch gitleaks → replace-text, publikacja przepisanej historii"
---

# git-filter-repo — opcje i scenariusze

Kiedy czytać ten plik: gdy jedna operacja z `SKILL.md` nie wystarcza (kilka reguł naraz, zmiana
autorów, zmiana nazw katalogów, tylko jedna gałąź), gdy reguły `--replace-text` mają powstać
z raportu skanera sekretów, i przed publikacją przepisanej historii.

## Opcje istotne w praktyce

| Opcja | Działanie |
|---|---|
| `--analyze` | raport rozmiarów w `.git/filter-repo/analysis/`, bez zmian w historii |
| `--path P` (wielokrotnie), `--path-glob`, `--path-regex`, `--paths-from-file PLIK` | wybór ścieżek, które **zostają** |
| `--invert-paths` | odwraca wybór: wskazane ścieżki są **usuwane** |
| `--use-base-name` | dopasowanie `--path` po samej nazwie pliku, w dowolnym katalogu |
| `--path-rename STARA:NOWA` | zmiana ścieżki we wszystkich commitach |
| `--subdirectory-filter KAT` | KAT staje się korzeniem; równoważne `--path KAT/ --path-rename KAT/:` |
| `--to-subdirectory-filter KAT` | odwrotnie: cała historia przeniesiona do podkatalogu (przed scaleniem repozytoriów) |
| `--replace-text PLIK` | reguły `tekst==>zamiennik`, `regex:wzorzec==>zamiennik`, `glob:wzorzec==>zamiennik` |
| `--replace-message PLIK` | te same reguły dla komunikatów commitów |
| `--strip-blobs-bigger-than 10M` | usuwa bloby powyżej progu (`K`, `M`, `G`) |
| `--strip-blobs-with-ids PLIK` | usuwa bloby o podanych identyfikatorach (z `blob-shas-and-paths.txt`) |
| `--mailmap PLIK`, `--use-mailmap` | przepisanie autorów i committerów według mailmap |
| `--refs REF…` | tylko wskazane referencje (implikuje `--partial`) |
| `--sensitive-data-removal`, `--sdr` | pobiera wszystkie referencje z `origin`, zachowuje `origin`, wypisuje pierwsze zmienione commity i dalsze kroki |
| `--dry-run` | zapisuje `.git/filter-repo/fast-export.original` i `fast-export.filtered` do porównania, bez zmian |
| `--force` | pomija kontrolę świeżego klonu — tylko gdy oryginał jest bezpieczny gdzie indziej |
| `--prune-empty`, `--prune-degenerate` | co zrobić z commitami, które stały się puste (domyślnie `auto` — usuwa) |

Wybór ścieżek i zamiany tekstu można łączyć w jednym przebiegu — to jedna, spójna nowa historia
zamiast kilku kolejnych przepisań.

## Kilka operacji naraz

Sprawdzone na repozytorium z `scripts/repo-z-sekretem.sh`: zmiana autora, przemianowanie `docs/`
i usunięcie sekretu jednym poleceniem:

```bash
printf 'Ala Kowalska <ala@danaco.example> <ala@example.com>\n' > ../mailmap.txt
git-filter-repo --mailmap ../mailmap.txt --path-rename docs:dokumentacja --invert-paths --path src/sekret.env
git log --format='%an <%ae>' | sort -u      # Ala Kowalska <ala@danaco.example>
ls                                          # dokumentacja  src
```

Format mailmap: `Docelowe Imię <docelowy@mail> <stary@mail>`; pełna zamiana po imieniu i adresie:
`Nowe Imię <nowy@mail> Stare Imię <stary@mail>`.

## Gałęzie w świeżym klonie

Klon ma lokalnie tylko gałąź domyślną, reszta jest w `refs/remotes/origin/*`. git-filter-repo
w świeżym klonie zamienia gałęzie zdalne na lokalne i przepisuje wszystkie (sprawdzone: po przebiegu
`git branch` pokazuje `boczna` i `main`, `refs/remotes` znikają). Dzięki temu sekret nie zostaje
w żadnej gałęzi; przy `--refs main` pozostałe gałęzie zostają nietknięte — i nadal go zawierają.

## Łańcuch: gitleaks → reguły → replace-text

```bash
gitleaks git zrodlo --report-format json --report-path "$TMPDIR/znaleziska.json"
python3 -c "
import json
with open('$TMPDIR/zamiany.txt', 'w') as f:
    for w in json.load(open('$TMPDIR/znaleziska.json')):
        f.write(w['Secret'] + '==>***USUNIETO***\n')
"
git clone -q --no-local zrodlo praca && cd praca
git-filter-repo --replace-text "$TMPDIR/zamiany.txt"
gitleaks git . --no-banner                 # na wyniku: brak znalezisk
```

Plik z regułami zawiera same sekrety — trzymaj go w `$TMPDIR` i usuń po pracy; nie dołączaj do
raportu ani repozytorium.

## Podgląd bez zmian

```bash
git-filter-repo --invert-paths --path src/sekret.env --dry-run
diff .git/filter-repo/fast-export.original .git/filter-repo/fast-export.filtered | head
```

Strumienie fast-export pokazują dokładnie, które operacje na plikach i commity znikną.

## Publikacja (tylko na zlecenie właściciela repozytorium)

```bash
git remote add origin URL          # zwykły przebieg usunął origin
git push --force --all origin
git push --force --tags origin
```

Przy `--sensitive-data-removal` `origin` zostaje, a program sam podaje polecenie wypchnięcia
`--mirror` i pierwszy zmieniony commit — przekaż go administratorowi hostingu (np. GitHub
przechowuje commity z PR niezależnie od gałęzi). Przed publikacją poinformuj wszystkich z dostępem:
ich klony mają starą historię i muszą zostać sklonowane od nowa.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `git-filter-repo` · danaco-id-0714 · plik `references/options-and-scenarios.md`
