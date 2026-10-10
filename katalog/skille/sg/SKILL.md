---
name: sg
description: "sg to wycofywany alias ast-grep 0.45.3: ta sama binarka wyszukuje i przepisuje kod po drzewie składni tree-sitter w ponad 20 językach (wzorce z metazmiennymi $X i $$$A, przepisywanie -r z zapisem -U, reguły YAML, testy, outline), a każde wywołanie wypisuje na stderr ostrzeżenie sg is deprecated. W katalogu Danaco nakładka sg przesłania systemowe /usr/bin/sg, czyli newgrp, które zmienia grupę. Używaj tej paczki, gdy instrukcja, skrypt lub użytkownik wywołuje sg run albo sg scan i trzeba je poprawnie odczytać; w nowych skryptach pisz ast-grep. Zwykły tekst szuka rg, rename z typami robi serena, a języki bez gramatyki comby."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0880
  program: sg
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "0.45.3"
---

# sg

`sg` to stary punkt wejścia pakietu `@ast-grep/cli`: ta sama binarka co `ast-grep`, wywoływana pod starszą nazwą. Każde użycie dopisuje na stderr ramkę `WARNING: sg is deprecated. Use ast-grep instead.`,
a w katalogu Danaco nakładka `sg` zasłania systemowe `/usr/bin/sg` (uruchomienie polecenia w innej grupie, `newgrp`). Gdy potrzebujesz tamtego, wołaj go pełną ścieżką; w skryptach i potokach pisz `ast-grep`.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `sg` → `/danaco-nexus/danaco-programs/bin/sg` (plik wykonywalny ast-grep 0.45.3), dalej w PATH `/usr/bin/sg` (newgrp) |
| ostrzeżenie | tylko stderr; stdout zawiera wyłącznie wynik, więc potoki działają |
| wersja | `sg --version` → `ast-grep 0.45.3` (stdout) |
| kody wyjścia | `run` 0 są trafienia, 1 brak; `scan` 1 przy błędach; `test` 4; 3 błąd użycia |
| tryb pracy | offline, bez okna; plik zapisuje tylko `-U` |

Kiedy co innego: pełna paczka narzędzia, reguły Danaco i bezpieczny codemod — `ast-grep`; zwykły tekst — `rg`, `sd`; zmiany zależne od typów — `serena`, `gopls rename`; języki bez gramatyki — `comby`;
gotowe reguły bezpieczeństwa — `semgrep`.

## Przepisy

### Wyszukanie wzorca pomija komentarze i napisy

```bash przepis
mkdir src
printf '// console.log("w komentarzu")\nconst s = "console.log(ukryte)";\nconsole.log("start", s);\n' > src/a.ts
sg run -p 'console.log($$$A)' -l ts src/ 2> /dev/null
sg run -p 'console.log($$$A)' -l ts src/ --json=stream 2> /dev/null | wc -l
# oczekiwane: src/a.ts:3:console.log("start", s);
# oczekiwane: 1
```

Komentarz i napis nie zostały dopasowane. `--json=stream` daje jeden obiekt na trafienie.

### Przepisanie: podgląd, potem zapis

```bash przepis
printf 'var licznik = 0;\nvar druga = 1;\n' > p.ts
sg run -p 'var $N = $V;' -r 'let $N = $V;' p.ts --color never 2> /dev/null | grep -c '^[0-9 ]*│+let'
sg run -p 'var $N = $V;' -r 'let $N = $V;' -U p.ts > /dev/null 2>&1
cat p.ts
# oczekiwane: 2
# oczekiwane: let licznik = 0;
# oczekiwane: let druga = 1;
```

Bez `-U` powstaje tylko diff. Średnik we wzorcu i w zamienniku zachowuje składnię.

### Ostrzeżenie idzie na stderr, a wersja jest ta sama co ast-grep

```bash przepis
sg --version 2> ostrzezenie.txt
grep -c "deprecated" ostrzezenie.txt
test "$(sg --version 2> /dev/null)" = "$(ast-grep --version)" && echo "ta sama wersja"
# oczekiwane: ast-grep 0.45.3
# oczekiwane: 1
# oczekiwane: ta sama wersja
```

### Kod wyjścia i kod z potoku

```bash przepis
printf 'x = eval(d)\n' | sg run -p 'eval($X)' --lang python --stdin 2> /dev/null
sg run -p 'nic_takiego($$$)' -l ts src/a.ts > /dev/null 2>&1 || echo "brak trafień, kod $?"
# oczekiwane: STDIN:1:x = eval(d)
# oczekiwane: brak trafień, kod 1
```

Kod 1 z `run` oznacza brak trafień, nie awarię. `--stdin` wymaga `--lang`, inaczej kod 3.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `WARNING: sg is deprecated` w logu | alias wycofywany | ast-grep w skryptach; stderr można pominąć (`2>/dev/null`) |
| `Składnia: sg <grupa> [[-c] <polecenie>]` | zawołano systemowy `/usr/bin/sg` (newgrp), nie nakładkę | poza PATH Danaco wołaj `ast-grep` |
| brak dopasowań dla wzorca ze stdin | brak `-l` albo `--lang` | podaj język |
| diff gubi średnik | wzorzec ze średnikiem, zamiennik bez | oba ze średnikiem |
| skrypt wisi | tryb interaktywny `-i` | podgląd bez `-i`, zapis `-U` |
| zmiana psuje kompilację | ast-grep nie zna typów i importów | kompilator, testy i formater po każdym codemodzie |

Składnia wzorców, polecenia, opcje, kody wyjścia i reguły YAML: `references/skladnia-wzorcow.md`.

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `references/skladnia-wzorcow.md` | wzorce z metazmiennymi, polecenia `run`, `scan`, `test`, `outline`, opcje, kody wyjścia, reguły YAML, pułapki wzorców |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `sg` · danaco-id-0880 · plik `SKILL.md`
