---
name: bun
description: "Bun 1.4 (JavaScriptCore, Zig): uruchamianie TypeScriptu bez kompilacji, szybki menedżer pakietów (bun install 0,3 s vs npm 1,4 s w próbie), bun test z pokryciem i progiem w bunfig.toml, bun build --compile (samodzielna binarka), Bun.serve, bun:sqlite. Uczy decyzji bun czy node, zgodności z Node (importy bez rozszerzeń, moduły natywne), bramki jakości (tsc --noEmit, --frozen-lockfile). Sięgaj przy „uruchom ten skrypt .ts”, „szybkie testy TS”, „zrób z tego jeden plik wykonywalny”, „bun czy node”, „bun install / bun.lock”."
---

# bun — TypeScript bez konfiguracji: uruchamianie, pakiety, testy, binarki

## 1. bun czy node (i co jeszcze)

| Sytuacja | Wybór | Uzasadnienie |
|---|---|---|
| Skrypt pomocniczy w TS, narzędzie CLI, mały serwis | **bun** | start bez kompilacji, wbudowane testy, sqlite, serwer HTTP |
| Projekt ma `package-lock.json`/`pnpm-lock.yaml` i zespół zostaje przy npm/pnpm | `node` + `npm`/`pnpm` (skille `node`, `pnpm`) | jeden menedżer pakietów na projekt |
| Moduły natywne (`.node`, np. `sharp`, `better-sqlite3`, `canvas`) | `node` | ABI V8; pod Bunem część nie działa |
| Aplikacja frontowa z dev-serwerem i wtyczkami | `vite` | `bun build` to prosty bundler |
| Testy jednostkowe w projekcie Vite/Vitest | `vitest` | zgodność z resztą łańcucha |
| Uruchomienie dla klienta bez instalowania czegokolwiek | `bun build --compile` | jedna binarka |
| Bezpieczne uruchamianie obcego kodu z uprawnieniami | `deno` | model uprawnień |

Bun **nie sprawdza typów** — usuwa adnotacje i uruchamia. Kontrola typów zawsze osobno:
`tsc --noEmit --strict` (0,37 s na module próbnym).

Wersja (02.10.2026): `bun 1.4.2`, `bunx` — ten sam plik (`/danaco-nexus/danaco-programs/bin/bun` →
`/danaco-nexus/danaco-programs/kod/bun/aktualna/bun`). Sieć bezpośrednia. Pamięć pakietów jest wspólna:
`BUN_INSTALL_CACHE_DIR=/danaco-nexus/danaco-cache/bun/install/cache` (z profile.d; gdy sesja nie ma zmiennych —
`. /etc/profile.d/51-danaco-cache.sh`), więc nic nie trafia do zamkniętego `~`.

## 2. Zgodność z Node — co sprawdzić przed przeniesieniem kodu

- **Importy bez rozszerzenia:** `import { brutto } from "./kwota"` działa w Bunie; `node cli.ts`
  (Node 26 z usuwaniem typów) kończy się `ERR_MODULE_NOT_FOUND` — Node wymaga `./kwota.ts`. Kod
  pisany pod oba środowiska: pełne rozszerzenia i `"allowImportingTsExtensions": true` w tsconfig.
- Silnik JavaScriptCore zamiast V8: drobne różnice (`Error.stack`, część `Intl`, `Date`); przy
  migracji uruchom pełny zestaw testów pod Bunem.
- API Node (`fs`, `path`, `http`, `child_process`) — w większości zgodne; `node:worker_threads`,
  `vm`, inspector — sprawdzaj.
- `bun.lock` to własny format — nie mieszaj z `package-lock.json` w jednym repozytorium.

## 3. Przepisy (sprawdzone 02.10.2026)

### 3.1 Moduł, testy, pokrycie i próg

```ts
// kwota.ts
export function brutto(netto: number, vat = 0.23): number {
  if (netto < 0) throw new Error("ujemna kwota");
  return Math.round(netto * (1 + vat) * 100) / 100;
}
export function slownie(n: number): string { return n === 0 ? "zero" : n > 0 ? "dodatnia" : "ujemna"; }
```

```ts
// kwota.test.ts
import { expect, test } from "bun:test";
import { brutto } from "./kwota";
test("brutto 23%", () => { expect(brutto(100)).toBe(123); });
test("ujemna", () => { expect(() => brutto(-1)).toThrow("ujemna kwota"); });
```

```bash
bun test --coverage                 # 2 pass, 0 fail, 17 ms; kwota.ts: funkcje 50 %, linie 100 %
printf '[test]\ncoverageThreshold = { lines = 0.9, functions = 0.9 }\n' > bunfig.toml
bun test --coverage; echo $?        # 1 — próg funkcji niespełniony (slownie bez testu)
```

Linie 100 % przy funkcjach 50 % — nieprzetestowana funkcja jednowierszowa „chowa się” w pokryciu
linii. Progi ustawiaj na funkcjach i liniach razem. Test, który nic nie sprawdza, też pokrywa
kod — patrz skill `bramka` (wydmuszki).

### 3.2 Samodzielna binarka dla odbiorcy

```bash
bun build cli.ts --compile --outfile cli     # 0,13 s; plik 81 MB (zawiera runtime)
./cli 50                                     # 61.5
```

81 MB to cena wbudowanego Buna; do dystrybucji kompresuj (`zstd`), a dla innych systemów użyj
`--target=bun-linux-arm64`, `bun-windows-x64`, `bun-darwin-arm64`. Binarka nie wymaga Buna ani
Node u odbiorcy; zgodność glibc jak przy każdym ELF (skill `appimage-budowanie`, sekcja o glibc).

### 3.3 Instalacja pakietów i lockfile

```bash
bun install                          # projekt z zod, date-fns, lodash: 0,32 s (npm install: 1,43 s), node_modules 38 MB w obu
bun install --frozen-lockfile        # CI: kod 1, gdy package.json ma zależność spoza bun.lock
bunx cowsay hej                      # narzędzie z npm bez instalacji (pierwszy raz pobiera)
```

Sprawdzone: zmiana zakresu wersji, którą nadal spełnia zablokowana wersja (`^3.23.0` → `^3.22.0`),
**nie** psuje `--frozen-lockfile` (kod 0); dodanie nowej zależności — tak (kod 1, „try re-running
without --frozen-lockfile and commit the updated lockfile”).

### 3.4 Serwer HTTP i SQLite bez zależności

```ts
const s = Bun.serve({ port: 0, fetch() { return new Response("ok"); } });   // port 0 = wolny port od systemu
const r = await fetch(`http://127.0.0.1:${s.port}/`);
console.log(s.port > 0, await r.text());   // true ok
s.stop();
```

Na współdzielonym serwerze nigdy stały port w testach — `port: 0` albo port z zakresu
przydzielonego zadaniu; nasłuch `hostname: "127.0.0.1"`. `import { Database } from "bun:sqlite"`
daje SQLite bez pakietu npm (`new Database(":memory:")`, `db.query(…).all()`).

`.env` z katalogu roboczego Bun wczytuje sam — w katalogu z sekretami uważaj na `console.log(process.env)`.

## 4. Bramka jakości projektu na Bunie

1. `bun install --frozen-lockfile` — kod 0.
2. `tsc --noEmit --strict` — 0 błędów (Bun typów nie sprawdzi).
3. Linter/formatter: `biome check` albo `eslint` + `prettier` (Bun nie ma `bun fmt`:
   „error: Script not found "fmt"”).
4. `bun test --coverage` z progiem w `bunfig.toml` — kod 0.
5. Artefakt: `bun build … --compile` lub `--target=node` i uruchomienie wyniku na danych testowych.

## 5. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| kod z błędem typu „działa” | Bun nie sprawdza typów | `tsc --noEmit` |
| `ERR_MODULE_NOT_FOUND` po przeniesieniu do Node | import bez `.ts` | pełne rozszerzenia |
| `Cannot find module '….node'` / błąd ABI | moduł natywny pod V8 | node, albo zamiennik czysto JS |
| CI instaluje inne wersje niż lokalnie | brak `--frozen-lockfile` lub dwa lockfile | `--frozen-lockfile`, jeden menedżer |
| `EADDRINUSE` w testach | stały port | `port: 0` |
| test przechodzi, pokrycie funkcji niskie | brak progu funkcji | `coverageThreshold` dla `functions` |
| binarka 80+ MB | wbudowany runtime | to normalne; kompresja przy dystrybucji |

Sprzątanie po próbach: `rm -r node_modules dist` (trafia do kosza — nie używaj `/usr/bin/rm`; kosz
opróżnia się sam po dobie).

## 6. Łączenie z innymi programami

- `tsc`, `biome`/`eslint`, `prettier` — typy i styl.
- `node`, `pnpm`, `deno` — alternatywne środowiska (sekcja 1).
- `vite`, `vitest` — front i testy w ekosystemie Vite.
- `playwright` — testy E2E w przeglądarce.
- `knip` — nieużywane pliki i zależności (`knip-bun`).

Licencja: Bun — MIT; pakiety npm mają własne licencje.
