---
name: delta
description: "Przerysowuje diff w formacie ujednoliconym (git diff, git show, git log -p, diff -u) w czytelny widok dla człowieka: podświetlanie składni, zaznaczanie zmienionych słów w wierszu, numery wierszy obu wersji, widok obok siebie, konflikty scalania, wyniki rg --json, porównanie dwóch plików bez gita (delta a b). Używaj zawsze, gdy pada „pokaż czytelnie, co się zmieniło”, „przegląd zmian przed commitem albo w PR”, „porównaj dwa pliki z podświetleniem”, „ustaw ładny diff w git”, także przy przygotowaniu zmian do pokazania klientowi. Diff według składni daje difft, surowy diff do przetwarzania git diff i diff -u."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (/danaco-nexus/danaco-programs/bin/delta, statyczna binarka), offline; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0682
  program: delta
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "0.19.2"
---

# delta

Czyta gotowy diff ze standardowego wejścia (albo porównuje dwa pliki przez `git diff --no-index`)
i rysuje go od nowa. Wyjście **zawsze** zawiera kody kolorów ANSI — jest dla człowieka. Do
przetwarzania przez program albo agenta służy surowy `git diff`; gdy wynik delty ma trafić do
tekstu, dodaj znaczniki `+`/`-` albo numery wierszy i usuń kody ANSI.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| wersja | `delta 0.19.2` (statyczna binarka musl) |
| konfiguracja | sekcja `[delta]` git config; konto nie ma `~/.gitconfig` (katalog domowy zamknięty) |
| powtarzalność | `--no-gitconfig` wyłącza czytanie konfiguracji — używaj w skryptach |
| pager | bez terminala `--paging=never`; `git -c core.pager=delta diff` bez terminala pagera nie uruchamia |

Kiedy co innego: zmiany według składni (przeformatowanie, przeniesienie kodu) — `difft`; łatka i
wynik do przetwarzania — `git diff`, `diff -u`; konflikty strukturalne przy scalaniu — `mergiraf`;
szybki podgląd pliku ze znacznikami zmian — `bat --diff`.

## Przepisy

### Dwa pliki, tekst czytelny bez kolorów

```bash przepis
printf 'def brutto(netto, vat=23):\n    return netto + netto * vat / 100\n' > a.py
printf 'def brutto(netto: int, vat: int = 23) -> int:\n    return netto + netto * vat // 100\n' > b.py
delta --no-gitconfig --paging=never --keep-plus-minus-markers a.py b.py | sed 's/\x1b\[[0-9;]*m//g' > wynik.txt || true
grep -E '^[-+]def' wynik.txt
# oczekiwane: -def brutto(netto, vat=23):
# oczekiwane: +def brutto(netto: int, vat: int = 23) -> int:
```

Kod wyjścia przy porównaniu plików jest jak w `diff`: 1 oznacza różnice. Bez
`--keep-plus-minus-markers` po usunięciu kolorów nie widać, który wiersz usunięto, a który dodano.

### Numery wierszy obu wersji i widok obok siebie

```bash przepis
printf 'a\nb\nc\n' > s.txt
printf 'a\nB\nc\nd\n' > n.txt
delta --no-gitconfig --paging=never -n s.txt n.txt | sed 's/\x1b\[[0-9;]*m//g' | grep -E '⋮' | tr -s ' ' || true
delta --no-gitconfig --paging=never -s -w 100 s.txt n.txt | sed 's/\x1b\[[0-9;]*m//g' | grep -c '│' || true
# oczekiwane: 2 ⋮ │b
# oczekiwane: ⋮ 2 │B
# oczekiwane: ⋮ 4 │d
```

`-n` pokazuje numer wiersza starej wersji po lewej i nowej po prawej stronie `⋮`; pusta strona
oznacza wiersz tylko w jednej wersji. `-s` rysuje dwie kolumny; szerokość ustaw `-w`, bo bez
terminala delta nie zna jego rozmiaru.

### Diff z gita bez terminala

```bash przepis
git init -q r && cd r
printf 'DEBUG = True\n' > konfig.py && git add . && git -c user.name=A -c user.email=a@example.com commit -qm start
printf 'DEBUG = False\nNOWA = 1\n' > konfig.py
git diff | delta --no-gitconfig --paging=never --keep-plus-minus-markers | sed 's/\x1b\[[0-9;]*m//g' | grep -E '^[-+]'
git diff | delta --no-gitconfig --color-only | sed 's/\x1b\[[0-9;]*m//g' | grep -c '^@@'
# oczekiwane: -DEBUG = True
# oczekiwane: +NOWA = 1
# oczekiwane: 1
```

`--color-only` zachowuje układ oryginalnego diffu (tylko koloruje) — tak ustaw
`interactive.diffFilter` dla `git add -p`, które nie znosi przerysowanego wyjścia.

## Konfiguracja na stałe

Konto nie może założyć `~/.gitconfig`, a delta ignoruje `GIT_CONFIG_GLOBAL`. Masz trzy drogi:

```bash
git config core.pager delta && git config delta.line-numbers true && git config delta.navigate true   # .git/config repozytorium
delta --config "$TMPDIR/delta.gitconfig" --features przeglad a.py b.py                                # sekcja [delta "przeglad"] w osobnym pliku
git diff | delta --no-gitconfig -n -s -w 160                                                          # same opcje
```

Konflikty scalania (`merge.conflictStyle = zdiff3`) delta rysuje jako bloki „ours/theirs”;
`rg --json wzorzec | delta` pokazuje wyniki wyszukiwania z podświetleniem.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| kody `^[[48;5;52m` w logu albo pliku | delta zawsze koloruje | `git diff` do przetwarzania; dla tekstu `--keep-plus-minus-markers` i `sed` usuwający ANSI |
| po usunięciu kolorów nie wiadomo, co usunięto | brak znaczników | `--keep-plus-minus-markers` albo `-n` |
| `git -c core.pager=delta diff` wygląda zwyczajnie | bez terminala git nie woła pagera | `git diff \| delta` |
| ustawienia z `GIT_CONFIG_GLOBAL` ignorowane | delta czyta standardowe lokalizacje | `--config PLIK` albo `.git/config` |
| `git add -p` się psuje | pełne przerysowanie | `interactive.diffFilter = delta --color-only` |
| bardzo wolno na ogromnym diffie | kolorowanie składni dziesiątek tysięcy wierszy | ogranicz ścieżki (`git diff -- katalog`) albo `--syntax-theme none` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `delta` · danaco-id-0682 · plik `SKILL.md`
