---
name: difft
description: "Difftastic porównuje pliki według drzewa składni (tree-sitter, dziesiątki języków), więc pomija zmiany wcięć, łamania wierszy i kolejności formatowania, a pokazuje rzeczywistą zmianę w kodzie, JSON czy YAML; działa jako zewnętrzny diff gita (GIT_EXTERNAL_DIFF, git difftool), daje kontrolę „czy kod się zmienił” (--exit-code --check-only) i wynik JSON. Używaj zawsze, gdy pada „co naprawdę zmieniło się po refaktoryzacji albo przeformatowaniu”, „diff bez szumu formatowania”, „porównaj dwie wersje pliku po strukturze”, „czy ta zmiana to tylko formatowanie”. Łatek nie tworzy — do tego diff -u i git diff; kolorowy zwykły diff to delta."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (/danaco-nexus/danaco-programs/bin/difft), offline; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0690
  program: difft
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "0.70.0"
---

# difft

Parsuje obie wersje pliku parserem tree-sitter języka, dopasowuje drzewa i zaznacza tylko węzły,
które naprawdę się zmieniły. Pliki w nieznanym języku, binarne albo ponad limit rozmiaru porównuje
jak tekst. Wynik jest do czytania — łatki `patch` ani `git apply` nie przyjmą.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| wersja | Difftastic 0.70.0 |
| kolory | poza terminalem dodawaj `--color never` i `--width N` |
| zmienne | każda opcja ma odpowiednik `DFT_…` (`DFT_COLOR`, `DFT_WIDTH`, `DFT_OVERRIDE_1..9`) |
| JSON | `--display json` tylko z `DFT_UNSTABLE=yes` (format niestabilny) |

Kiedy co innego: łatka do zastosowania — `diff -u`, `git diff`; kolorowy zwykły diff — `delta`;
konflikty scalania kodu — `mergiraf`.

## Przepisy

### Zmiana formatowania kontra zmiana kodu

```bash przepis
printf 'function f(a,b){return a+b}\n' > o.js
printf 'function f(a, b) {\n  return a +\n    b\n}\n' > n.js
printf 'function f(a, b) {\n  return a + b + 1;\n}\n' > z.js
difft --exit-code --check-only o.js n.js >/dev/null && echo "tylko formatowanie kod=0"
difft --exit-code --check-only o.js z.js >/dev/null || echo "zmiana kodu kod=$?"
diff -q o.js n.js >/dev/null || echo "diff tekstowy widzi roznice"
# oczekiwane: tylko formatowanie kod=0
# oczekiwane: zmiana kodu kod=1
# oczekiwane: diff tekstowy widzi roznice
```

`--exit-code` daje 1 tylko przy zmianach składniowych, `--check-only` pomija liczenie wyświetlanego
diffu (szybciej) — razem to tania kontrola „czy zmiana dotyka kodu, czy tylko formatowania”.
Dodany średnik albo nawias to już zmiana drzewa składni, więc też da kod 1.

### Raport tekstowy do pliku

```bash przepis
printf 'def f(a,b):\n    return a+b\n' > o.py
printf 'def f(a, b):\n    return a + b + 1\n' > z.py
difft --color never --width 100 --display inline o.py z.py > raport.txt || true
grep -c '' raport.txt
grep -m1 -o 'z.py --- Python' raport.txt
# oczekiwane: z.py --- Python
```

`--display inline` (zamiast domyślnego obok siebie) jest bliższy klasycznemu diffowi i lepiej
mieści się w raporcie. Nagłówek podaje rozpoznany język.

### JSON po strukturze i wynik maszynowy

```bash przepis
printf '{"a": 1, "b": [1, 2]}\n' > s.json
printf '{\n  "a": 1,\n  "b": [\n    1,\n    2\n  ]\n}\n' > p.json
printf '{"a": 2, "b": [1, 2]}\n' > r.json
difft --exit-code --check-only s.json p.json >/dev/null && echo "json przeformatowany bez zmian"
DFT_UNSTABLE=yes difft --display json s.json r.json | python3 -c 'import json,sys; d=json.load(sys.stdin); print(d["language"], d["status"])'
# oczekiwane: json przeformatowany bez zmian
# oczekiwane: JSON changed
```

Bez `DFT_UNSTABLE=yes` `--display json` odmawia działania. Format może się zmienić między
wersjami — w automatyzacji czytaj tylko pola, których potrzebujesz.

## Jako diff gita

```bash
GIT_EXTERNAL_DIFF=difft git diff HEAD~1 -- src/          # jednorazowo
git -c diff.external=difft log -p --ext-diff -3          # historia
git difftool --tool=difftastic --no-prompt main          # po skonfigurowaniu difftool.difftastic.cmd
```

Ustawienie na stałe zapisuj w `.git/config` repozytorium (`git config diff.external difft`) —
`~/.gitconfig` nie powstanie, bo katalog domowy jest zamknięty.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| kody ANSI w pliku | domyślne `--color auto` w potoku bywa włączone | `--color never` |
| wąski, połamany widok | brak szerokości terminala | `--width 120` |
| `JSON output is an unstable feature` | brak zmiennej | `DFT_UNSTABLE=yes` |
| zwykły diff tekstowy zamiast składniowego | nieznane rozszerzenie albo plik ponad limit | `--override '*.tpl:html'`, `--byte-limit` |
| nie da się zastosować wyniku jako łatki | difft nie tworzy łatek | `diff -u`, `git diff` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `difft` · danaco-id-0690 · plik `SKILL.md`
