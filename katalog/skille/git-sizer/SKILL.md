---
name: git-sizer
description: "Ocenia, czy repozytorium git jest za duże albo źle zbudowane: największe pliki (bloby) i drzewa, liczba i głębokość commitów, liczba referencji, rozmiar pełnego checkoutu, każda metryka z poziomem niepokoju względem progów, przy których hostingi zaczynają mieć kłopoty; raport tekstowy (tylko alarmy albo --verbose) i JSON. Używaj zawsze, gdy pada „czy to repozytorium jest rozdęte”, „dlaczego klon trwa tak długo”, „przed migracją albo przekazaniem repozytorium klientowi”, „zmierz repozytorium”, także jako kontrola przed wysłaniem na GitHub. Usunięcie dużych plików z historii robi git-filter-repo, przeniesienie binariów git-lfs."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (/danaco-nexus/danaco-programs/bin/git-sizer, binarka Go), offline; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0716
  program: git-sizer
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "1.5.0"
---

# git-sizer

Przechodzi wszystkie obiekty repozytorium (bloby, drzewa, commity, tagi, referencje) i liczy
metryki, które w praktyce psują pracę z gitem: wielkie pliki w historii, ogromne katalogi, bardzo
głęboka historia, tysiące referencji. Każdej metryce przypisuje `levelOfConcern` — stosunek wartości
do progu odniesienia. Niczego nie zmienia.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| wersja | git-sizer 1.5.0 (binarka Go) |
| domyślnie | analizuje repozytorium w bieżącym katalogu (`--git-dir` dla innego) |
| raport tekstowy | tylko metryki powyżej progu; wszystkie — `--verbose` |
| JSON | `--json --json-version=2`: dla każdej metryki `value`, `referenceValue`, `levelOfConcern` |

Kiedy co innego: lista największych ścieżek w historii i ich usunięcie — `git-filter-repo
--analyze`, `git-filter-repo`; duże binaria na przyszłość — `git-lfs`; statystyki kodu — `scc`;
historia zmian i gorące punkty — `code-maat`.

## Przepisy

### Małe, zdrowe repozytorium

```bash przepis
git init -q r && cd r
for i in 1 2 3; do echo "$i" > plik$i.txt; git add -A; git -c user.name=A -c user.email=a@example.com commit -qm "c$i"; done
git-sizer 2>&1 | grep -o 'No problems above the current threshold were found'
git-sizer --json --json-version=2 | python3 "$SKILL_DIR/scripts/alarmy.py"
# oczekiwane: No problems above the current threshold were found
# oczekiwane: brak alarmów
```

### Duży plik w historii

Raport tekstowy oznacza gwiazdkami metryki powyżej progu (tu blob 11,4 MiB wobec 10 MB).

```bash przepis
git init -q r && cd r
head -c 12000000 /dev/urandom > zrzut.bin && git add -A && git -c user.name=A -c user.email=a@example.com commit -qm "zrzut"
git rm -q zrzut.bin && git -c user.name=A -c user.email=a@example.com commit -qm "usuniecie"
git-sizer 2>/dev/null | grep -o 'Maximum size *\[1\] *| *11.4 MiB'
git-sizer --json --json-version=2 | python3 "$SKILL_DIR/scripts/alarmy.py" || echo "alarmy kod=$?"
# oczekiwane: 11.4 MiB
# oczekiwane: maxBlobSize: 12000000 B (próg 10000000, poziom 1.20)
# oczekiwane: alarmy kod=1
```

Usunięcie pliku nowym commitem nie zmniejsza repozytorium — blob zostaje w historii i każdy klon
go pobiera. Naprawa to przepisanie historii (`git-filter-repo --path zrzut.bin --invert-paths`) za
zgodą właściciela repozytorium, a na przyszłość `git-lfs` dla binariów.

### Pełny raport i wybrane klucze JSON

```bash przepis
git init -q r && cd r
mkdir -p a/b/c && echo x > a/b/c/d.txt && git add -A && git -c user.name=A -c user.email=a@example.com commit -qm start
git-sizer --verbose 2>/dev/null | grep -E 'Maximum path depth|Maximum history depth' | tr -s ' '
git-sizer --json --json-version=2 | python3 -c 'import json,sys; d=json.load(sys.stdin); print(sorted(k for k in d if k in ("maxBlobSize","maxCheckoutPathDepth","referenceCount","maxHistoryDepth")))'
# oczekiwane: Maximum path depth
# oczekiwane: Maximum history depth
# oczekiwane: ['maxBlobSize', 'maxCheckoutPathDepth', 'maxHistoryDepth', 'referenceCount']
```

`--verbose` pokazuje wszystkie metryki, także zerowe — przydaje się jako punkt odniesienia przed
pierwszym wydaniem. JSON ma 23 klucze; nazwy potwierdzaj na danych — głębokość ścieżki to
`maxCheckoutPathDepth`, liczba referencji `referenceCount`. Progi odniesienia: największy blob 10 MB,
liczba referencji 25000, wpisy w jednym drzewie 1000, głębokość ścieżki 10.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| raport pusty, choć repozytorium jest duże | domyślny tryb pokazuje tylko alarmy | `--verbose` albo JSON |
| wyniki zaniżone | płytki klon (`--depth`) | analizuj pełny klon albo repozytorium źródłowe |
| po usunięciu pliku nadal alarm | blob został w historii | `git-filter-repo` za zgodą, potem `gc` |
| analiza obcego repozytorium zmienia jego stan | nie zmienia — git-sizer tylko czyta | i tak pracuj na klonie w `$TMPDIR` |

## Pliki paczki

- `scripts/alarmy.py` — uruchom na wyniku `git-sizer --json --json-version=2`, gdy potrzebujesz
  listy metryk powyżej progu i kodu wyjścia do kontroli (0 brak alarmów, 1 alarmy).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `git-sizer` · danaco-id-0716 · plik `SKILL.md`
