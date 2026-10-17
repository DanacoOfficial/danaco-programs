---
name: commitlint
description: "Sprawdza komunikaty commitów według Conventional Commits (typ(zakres)!: opis) albo reguł zespołu (commitlint 21.2.3): dozwolone typy i zakresy, wielkość liter, kropka, długość nagłówka i treści, pusta linia, odnośniki do zadań, własne reguły w JavaScript. Czyta komunikat ze stdin, z pliku w haku commit-msg (--edit) albo z zakresu historii (--from, --to, --last). Używaj zawsze, gdy pada „sprawdź format commitów”, „Conventional Commits”, „hak commit-msg”, „commity w PR są niezgodne z konwencją”, „wymuś feat/fix”, „changelog z historii”, także gdy użytkownik nie wymienia commitlint."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0674
  program: commitlint
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "21.2.3"
---

# commitlint

Parsuje komunikat commitu (nagłówek, treść, stopkę) i sprawdza go regułami. Zestaw Conventional
Commits wymaga nagłówka `typ(zakres)!: opis` — z niego narzędzia wydań liczą numer wersji
(`feat` → minor, `fix` → patch, `!` albo `BREAKING CHANGE:` → major) i składają dziennik zmian.

## 1. Kiedy commitlint, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| format komunikatu commitu, tytuł PR przy scalaniu „squash” | `commitlint` |
| uruchamianie commitlint przy każdym commicie | `lefthook` albo `pre-commit` (etap `commit-msg`) |
| dziennik zmian i numer wersji z historii zgodnej z konwencją | `git-cliff` |
| literówki w treści komunikatu | `typos` |
| testy dotknięte zmianą przed wypchnięciem | `danaco-quality-check` (etap `pre-push`) |

## 2. Instalacja na serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/commitlint` → `kod/narzedzia/node-jakosc/node_modules/@commitlint/cli/cli.js` |
| wersja | `commitlint --version` → `@commitlint/cli@21.2.3` |
| zestaw konwencjonalny | `…/node-jakosc/node_modules/@commitlint/config-conventional/lib/index.js` |
| komunikaty | pomoc po polsku, komunikaty reguł po angielsku |

Pakiet `@commitlint/config-conventional` nie jest widoczny z katalogu projektu, więc
`--extends @commitlint/config-conventional` zawodzi, a `--extends` z **katalogiem** pakietu kończy się
`ERR_UNSUPPORTED_DIR_IMPORT`. Działają: `--default-config` (wbudowany zestaw, gdy w projekcie brak
reguł) albo `extends` z pełną ścieżką do pliku `lib/index.js`.

## 3. Zasady pracy

1. Wejście: stdin, `--edit PLIK` (hak: `.git/COMMIT_EDITMSG`), `--env ZMIENNA`, zakres `--from`/`--to`,
   `--last`, `--from-last-tag`. Bez żadnego z nich i bez stdin program czeka na dane.
2. Kody wyjścia: 0 poprawny (także z samymi ostrzeżeniami), 1 błędy, 9 brak reguł (`[empty-rules]`);
   z `--strict`: 2 ostrzeżenia, 3 błędy. Nieistniejący plik w `--config` daje 1, nie 9.
3. W haku pisz `commitlint --default-config --edit {1}`: w repozytorium z własnym
   `commitlint.config.mjs` obowiązuje on, a w nowym repozytorium bez konfiguracji hak nie kończy się kodem 9.
4. Reguła: `[poziom, "always"|"never", wartość]`, poziom 0 wyłączona, 1 ostrzeżenie, 2 błąd.
   Rozwiązaną konfigurację pokazuje `--print-config json`.
5. Polski opis: `subject-case` zabrania wielkiej litery na początku. Pisz `feat: dodaj eksport` (tryb
   rozkazujący, małą literą, bez kropki) albo wyłącz regułę `"subject-case": [0]`.
6. Komunikaty `Merge …`, `Revert "…"`, `fixup! …` są pomijane, ale `Initial commit` jest błędem —
   pierwszy commit zapisz `chore: początek projektu` albo sprawdzaj historię od drugiego.

## 4. Przepisy

### Przepis 1: komunikat ze stdin i kody wyjścia

```bash przepis
echo 'feat(faktury): dodaj eksport KSeF' | commitlint --default-config && echo "poprawny kod=0"
echo 'feat(faktury): Dodaj eksport.' | commitlint --default-config || echo "kod=$?"
# oczekiwane: poprawny kod=0
# oczekiwane: subject must not be sentence-case [subject-case]
# oczekiwane: subject may not end with full stop [subject-full-stop]
# oczekiwane: kod=1
```

### Przepis 2: tryb ścisły i brak reguł

```bash przepis
printf 'feat: dodaj eksport\nbez pustej linii\n' | commitlint --default-config --strict > /dev/null || echo "ostrzezenie kod=$?"
echo 'Dodano' | commitlint --default-config --strict > /dev/null || echo "blad kod=$?"
echo 'feat: x' | commitlint > bez.txt 2>&1 || echo "bez regul kod=$?"
grep -o 'empty-rules' bez.txt
# oczekiwane: ostrzezenie kod=2
# oczekiwane: blad kod=3
# oczekiwane: empty-rules
# oczekiwane: bez regul kod=9
```

### Przepis 3: konfiguracja zespołu — zakresy, długość, numery zadań

```bash przepis
cat > commitlint.config.mjs <<'EOF'
export default {
  extends: ["/danaco-nexus/danaco-programs/kod/narzedzia/node-jakosc/node_modules/@commitlint/config-conventional/lib/index.js"],
  rules: {
    "scope-enum": [2, "always", ["faktury", "koszyk", "api"]], "references-empty": [1, "never"]
  },
  parserPreset: { parserOpts: { issuePrefixes: ["DAN-"] } }
};
EOF
echo 'feat(faktury): dodaj eksport DAN-123' | commitlint && echo "z odnosnikiem kod=0"
echo 'feat(sklep): dodaj eksport' | commitlint || true
# oczekiwane: z odnosnikiem kod=0
# oczekiwane: scope must be one of [faktury, koszyk, api] [scope-enum]
# oczekiwane: references may not be empty [references-empty]
```

`issuePrefixes` uczy parser numerów zadań w formacie firmy. W repozytorium z własnym `node_modules`
zainstaluj `@commitlint/config-conventional` w projekcie i podawaj nazwę pakietu.

### Przepis 4: historia gałęzi (przegląd PR) w repozytorium próbnym

```bash przepis
git init -q r && cd r
for m in 'chore: początek projektu' 'feat: pierwsza funkcja' 'Poprawki' 'fix(koszyk): popraw rabat' 'WIP'; do
  git -c user.name=Test -c user.email=test@example.com commit -q --allow-empty -m "$m"
done
commitlint --default-config --from HEAD~4 --to HEAD > wynik.txt 2>&1 || true
grep -c 'subject may not be empty' wynik.txt
commitlint --default-config --last > /dev/null || echo "ostatni commit kod=$?"
# oczekiwane: 2
# oczekiwane: ostatni commit kod=1
```

W CI dla PR: `commitlint --default-config --from origin/main --to HEAD --git-log-args "--no-merges"`.

### Przepis 5: komunikat z pliku, jak w haku `commit-msg`

`--edit` szuka katalogu głównego repozytorium git i poza nim kończy się `Could not find git root`.

```bash przepis
git init -q
printf 'fix(api): obsłuż pusty koszyk\n\nWcześniej 500, teraz 422.\n' > msg.txt
commitlint --default-config --edit msg.txt && echo "plik kod=0"
KOMUNIKAT=msg.txt commitlint --default-config --env KOMUNIKAT && echo "zmienna kod=0"
# oczekiwane: plik kod=0
# oczekiwane: zmienna kod=0
```

### Przepis 6: komunikaty generowane przez git

```bash przepis
for m in "Merge branch 'funkcja' into main" 'Revert "feat: dodaj eksport"' 'fixup! feat: dodaj eksport' 'Initial commit'; do
  if echo "$m" | commitlint --default-config > /dev/null 2>&1; then echo "OK: $m"; else echo "BLAD: $m"; fi
done
# oczekiwane: OK: Merge branch 'funkcja' into main
# oczekiwane: OK: fixup! feat: dodaj eksport
# oczekiwane: BLAD: Initial commit
```

### Przepis 7: własna reguła — tryb rozkazujący po polsku

```bash przepis
cp "$SKILL_DIR/assets/commitlint.config.mjs" .
echo 'feat: dodano eksport' | commitlint || true
echo 'feat: dodaj eksport' | commitlint && echo "rozkazujacy kod=0"
commitlint --print-config json | python3 -c "import json,sys; r=json.load(sys.stdin)['rules']; print('typy:', len(r['type-enum'][2]))"
# oczekiwane: [polski-tryb-rozkazujacy]
# oczekiwane: rozkazujacy kod=0
# oczekiwane: typy: 11
```

`assets/commitlint.config.mjs` to gotowa konfiguracja zespołu: zestaw konwencjonalny z serwera,
wyłączone `subject-case`, reguła odrzucająca „dodano”, „poprawiono”, „naprawiono”. Skopiuj ją do
katalogu głównego repozytorium.

## 5. Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `ERR_UNSUPPORTED_DIR_IMPORT … config-conventional` | `--extends` wskazuje katalog pakietu | `--default-config` albo ścieżka do `lib/index.js` |
| `Please add rules … [empty-rules]`, kod 9 | brak konfiguracji (nowe repozytorium) | `--default-config` w poleceniu haka |
| program czeka bez końca | brak stdin, `--edit` i zakresu | podaj wejście |
| kod 0 mimo ostrzeżeń | ostrzeżenia nie blokują | `--strict` albo poziom 2 reguły |
| `Initial commit` odrzucony | nie jest na liście wyjątków | `chore: początek projektu`, zakres od drugiego commitu |
| `subject-case` przy polskim opisie | opis od wielkiej litery | mała litera albo `"subject-case": [0]` |
| `type-enum` przy `naprawa:` | polskie typy spoza listy | `fix`, `feat` albo własna lista `type-enum` |
| kod 1 bez uwag o komunikacie | `--config` wskazuje nieistniejący plik | sprawdź `test -f` przed wywołaniem |
| hak nie działa | brak instalacji haka | `lefthook install`, `pre-commit install -t commit-msg` |

## 6. Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `references/opcje-reguly-i-haki.md` | pełna tabela opcji, najważniejsze reguły, typy commitów, hak lefthook i pre-commit, tytuł PR przez `gh`, prosty dziennik zmian z historii |
| `assets/commitlint.config.mjs` | gotowa konfiguracja zespołu z regułą trybu rozkazującego (przepis 7) |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `commitlint` · danaco-id-0674 · plik `SKILL.md`
