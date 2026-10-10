---
name: scip-typescript
description: "Buduje indeks SCIP projektu TypeScript albo JavaScript kompilatorem TypeScript: definicje, odwołania między plikami i pakietami, dokumentacja i sygnatury symboli zapisane w index.scip do odczytu poleceniem scip albo przez Sourcegraph; tsconfig.json albo jego wnioskowanie (--infer-tsconfig), całe monorepo pnpm i yarn (--pnpm-workspaces, --yarn-workspaces). Używaj zawsze, gdy pada „zbuduj indeks kodu TypeScript”, „gdzie jest używana ta funkcja w całym repozytorium TS”, „mapa odwołań w dużym projekcie frontu”, także przed refaktoryzacją i przy zasilaniu narzędzi analizy. Nawigacja na żywo to typescript-language-server, typy tsc, odczyt indeksu scip."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (/danaco-nexus/danaco-programs/bin/scip-typescript, Node.js), offline; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0874
  program: scip-typescript
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "0.4.0"
---

# scip-typescript

Tworzy program kompilatora TypeScript z `tsconfig.json`, przechodzi pliki z rozwiązanymi
typami i zapisuje wystąpienia symboli. Typy z bibliotek są rozwiązywane tylko wtedy, gdy
`node_modules` jest zainstalowane — przed indeksem uruchom `npm ci` (albo `pnpm install`).

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| wersja | scip-typescript 0.4.0 |
| wynik | `index.scip` w bieżącym katalogu (`--output PLIK`) |
| czas | mały projekt około 1–3 s |

Kiedy co innego: nawigacja na żywo — `typescript-language-server`; samo sprawdzenie typów —
`tsc --noEmit`; odczyt i zapytania do indeksu — `scip`; tekst — `rg`, wzorce — `ast-grep`.

## Przepisy

Projekt próbny tworzy `scripts/projekt-probny.sh` (z `--tsconfig` także `tsconfig.json`).

### Projekt z tsconfig.json

```bash przepis
bash "$SKILL_DIR/scripts/projekt-probny.sh" --tsconfig >/dev/null
scip-typescript index --no-progress-bar > log 2>&1
grep -c 'done ' log
scip stats --from index.scip 2>/dev/null | grep '"documents"'
scip snapshot --from index.scip --to ../podglad --strict=false >/dev/null 2>&1
grep -m1 -o 'reference scip-typescript npm . . src/`ceny.ts`/cenaBrutto()\.' ../podglad/src/main.ts
# oczekiwane: 1
# oczekiwane: "documents": 2
# oczekiwane: reference scip-typescript npm . . src/`ceny.ts`/cenaBrutto().
```

`npm . .` w symbolu to nazwa i wersja pakietu z `package.json`; bez niego zostają kropki. W
projektach z `package.json` symbole niosą nazwę pakietu, więc odwołania między pakietami
monorepo da się odróżnić.

### Bez tsconfig.json

```bash przepis
bash "$SKILL_DIR/scripts/projekt-probny.sh" >/dev/null
scip-typescript index --no-progress-bar > log 2>&1 || echo "bez tsconfig kod=$?"
grep -m1 -o 'missing tsconfig.json' log
scip-typescript index --infer-tsconfig --no-progress-bar > log 2>&1
scip stats --from index.scip 2>/dev/null | grep '"documents"'
# oczekiwane: bez tsconfig kod=1
# oczekiwane: missing tsconfig.json
# oczekiwane: "documents": 2
```

Bez `tsconfig.json` i bez `--infer-tsconfig` program kończy się kodem 1 („error: no files got
indexed”) i nie zapisuje pliku; `--infer-tsconfig` przyjmuje wszystkie pliki `.ts` i `.js` pod
bieżącym katalogiem. W skryptach sprawdzaj też `scip stats` wyniku — liczba dokumentów pokazuje,
czy indeks objął to, co miał.

### Plik wynikowy w innym miejscu i limit rozmiaru plików

```bash przepis
bash "$SKILL_DIR/scripts/projekt-probny.sh" --tsconfig >/dev/null
mkdir -p wyniki
scip-typescript index --output wyniki/front.scip --max-file-byte-size 1mb --no-progress-bar >/dev/null 2>&1
scip stats --from wyniki/front.scip 2>/dev/null | grep '"documents"'
# oczekiwane: "documents": 2
```

`--max-file-byte-size` pomija pliki większe od progu (wygenerowane pakiety, zminifikowane
biblioteki), które spowalniają indeks i nie wnoszą odwołań.

## Monorepo

`--pnpm-workspaces` albo `--yarn-workspaces` w katalogu głównym indeksuje wszystkie pakiety
przestrzeni roboczej; bez nich obejmuje tylko bieżący projekt. Każdy pakiet potrzebuje własnego
`tsconfig.json` i zainstalowanych zależności.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `no files got indexed`, kod 1 | brak `tsconfig.json` | `--infer-tsconfig` albo dodaj `tsconfig.json` |
| odwołania do bibliotek bez typów | brak `node_modules` | `npm ci` przed indeksem |
| indeks tylko jednego pakietu monorepo | brak flagi przestrzeni roboczej | `--pnpm-workspaces` / `--yarn-workspaces` |
| indeks bardzo wolny | wielkie pliki wygenerowane | `--max-file-byte-size`, `exclude` w `tsconfig.json` |
| znaki sterujące w logu | pasek postępu | `--no-progress-bar` |

## Pliki paczki

- `scripts/projekt-probny.sh` — uruchom w pustym katalogu, gdy potrzebujesz projektu TypeScript
  do prób; `--tsconfig` dopisuje konfigurację kompilatora.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `scip-typescript` · danaco-id-0874 · plik `SKILL.md`
