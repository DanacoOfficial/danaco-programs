---
name: bun
description: "Uruchamia TypeScript i JavaScript w Bun 1.4.2 (JavaScriptCore, Zig) bez kompilacji i konfiguracji, także z enum i importami bez rozszerzeń; menedżer pakietów bun install z bun.lock i --frozen-lockfile, runner bun test z pokryciem i progami w bunfig.toml, bundler bun build z --compile do samodzielnej binarki, Bun.serve i bun:sqlite bez zależności. Używaj zawsze, gdy trzeba szybko uruchomić skrypt .ts, napisać szybkie testy TS, zrobić z narzędzia jeden plik wykonywalny, prowadzić projekt z bun.lock albo rozstrzygnąć „bun czy node”, także gdy użytkownik nie wymienia Bun. Jednorazowe narzędzia z npm uruchamia bunx. Środowiska Bun dla linux-arm64, macOS i Windowsa są w katalogu compile-targets, więc kompilacja dla tych systemów działa bez sieci."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-0646
  program: bun
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "1.4.2"
---

# bun

Środowisko JavaScript i TypeScript w jednym pliku: uruchamianie, pakiety, testy, bundler i binarki.
Bun **nie sprawdza typów** — usuwa adnotacje i uruchamia; typy zawsze osobno `tsc --noEmit`.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/bun` → `kod/bun/aktualna/bun` → `kod/bun/1.4.2/bun` |
| wersja | 1.4.2; `bunx` to ten sam plik wywołany pod inną nazwą |
| pamięć pakietów | `BUN_INSTALL_CACHE_DIR=/danaco-nexus/danaco-cache/packages/bun/install/cache` (wspólna) |
| pamięć transpilacji | `BUN_RUNTIME_TRANSPILER_CACHE_PATH=/danaco-nexus/danaco-cache/packages/bun/transpiler`, `BUN_INSTALL=/danaco-nexus/danaco-cache/packages/bun` |
| zmienne | z `/etc/profile.d/51-danaco-cache.sh`; sesja bez nich pisze do `~/.bun` i dostaje `Permission denied` — wczytaj ten plik |
| środowiska innych systemów | `/danaco-nexus/danaco-programs/code/bun/compile-targets`: `bun-linux-arm64`, `bun-darwin-x64`, `bun-darwin-arm64`, `bun-windows-x64.exe` (Bun 1.4.2, sumy w `SHA256SUMS`) oraz `bun-linux-x64` jako dowiązanie do programu |

## Kiedy bun, a kiedy inny program

| Sytuacja | Wybór |
|---|---|
| skrypt pomocniczy w TS, narzędzie CLI, mały serwis, szybkie testy TS | `bun` |
| TS z `enum` albo `namespace` bez kompilacji | `bun` (Node 26 je odrzuca) |
| jedna binarka dla odbiorcy bez Node | `bun build --compile` |
| projekt z `package-lock.json` albo `pnpm-lock.yaml` | `npm` albo `pnpm`, uruchamianie `node` |
| moduły natywne (`sharp`, `better-sqlite3`, `canvas`) | `node` — addony pod V8 bywają niezgodne |
| front z dev-serwerem i wtyczkami, testy Vitest | `vite`, `vitest` |
| obcy kod z ograniczonymi uprawnieniami | `deno` |
| jednorazowe narzędzie z rejestru npm | `bunx` |

## Zasady pracy

1. Jeden menedżer pakietów na projekt: `bun install` zapisuje `bun.lock`, nie `package-lock.json`.
2. W CI i na serwerze `bun install --frozen-lockfile` — kończy się kodem 1, gdy `package.json`
   ma zależność spoza lockfile.
3. Kod pisany pod Bun i Node: importy z rozszerzeniem `./kwota.ts`, bo Node bez rozszerzenia daje
   `ERR_MODULE_NOT_FOUND`; zamiast `enum` obiekt `as const`.
4. Progi pokrycia ustaw na funkcjach i liniach razem: nieprzetestowana funkcja jednowierszowa ma
   100 % linii przy 50 % funkcji.
5. Bun sam wczytuje `.env` z katalogu roboczego — w katalogu z sekretami nie wypisuj `process.env`.
6. Serwer w testach: `port: 0` i `hostname: "127.0.0.1"`, nigdy stały port na serwerze współdzielonym.

## Przepisy

### TypeScript bez kompilacji i bez kontroli typów

```bash przepis
printf 'enum Stawka { Podstawowa = 23 }\nconsole.log(Stawka.Podstawowa);\n' > stawka.ts
bun stawka.ts
printf 'const x: number = "nie liczba";\nconsole.log(x);\n' > typ.ts
bun typ.ts
# oczekiwane: 23
# oczekiwane: nie liczba
```

`enum` działa (w Node 26 to `ERR_UNSUPPORTED_TYPESCRIPT_SYNTAX`), a błąd typu przechodzi bez słowa.

### Testy z pokryciem i progiem

```bash przepis
printf 'export const brutto = (n: number) => Math.round(n * 123) / 100;\nexport const slownie = (n: number) => (n > 0 ? "dodatnia" : "inna");\n' > kwota.ts
printf 'import { expect, test } from "bun:test";\nimport { brutto } from "./kwota";\ntest("brutto", () => { expect(brutto(100)).toBe(123); });\n' > kwota.test.ts
bun test --coverage 2>&1 | grep -E '^ *kwota.ts|1 pass'
printf '[test]\ncoverageThreshold = { lines = 0.9, functions = 0.9 }\n' > bunfig.toml
bun test --coverage > wynik.txt 2>&1 || echo "kod=$?"
# oczekiwane: kwota.ts  |   50.00 |  100.00
# oczekiwane: 1 pass
# oczekiwane: kod=1
```

### Samodzielna binarka

```bash przepis
printf 'export const brutto = (n: number) => Math.round(n * 123) / 100;\n' > kwota.ts
printf 'import { brutto } from "./kwota";\nconsole.log(brutto(Number(process.argv[2])));\n' > cli.ts
bun build cli.ts --compile --outfile cli > /dev/null
./cli 50
test "$(stat -c %s cli)" -gt 50000000 && echo "plik ponad 50 MB"
# oczekiwane: 61.5
# oczekiwane: plik ponad 50 MB
```

Binarka (ok. 81 MB, zawiera runtime) nie wymaga Buna ani Node u odbiorcy. Inne systemy:
`--target=bun-linux-arm64`, `bun-windows-x64`, `bun-darwin-arm64`. Do dystrybucji kompresuj `zstd`.

### Kompilacja dla innych systemów bez sieci

Bez dodatkowej opcji `bun build --compile --target=…` pobiera środowisko docelowe z internetu. Katalog
`compile-targets` ma środowiska Bun 1.4.2 pięciu celów Danaco Code CLI, a opcja `--compile-executable-path`
wskazuje wybrany plik, więc kompilacja nie wymaga sieci. Cel zgodny z `--target` i wersją Bun jest warunkiem:
plik Windowsa dla `bun-windows-x64`, plik macOS dla `bun-darwin-x64` albo `bun-darwin-arm64`.

```bash przepis
printf 'console.log("ok");\n' > cli.ts
CELE=/danaco-nexus/danaco-programs/code/bun/compile-targets
bun build cli.ts --compile --target=bun-linux-arm64 --compile-executable-path=$CELE/bun-linux-arm64 --outfile cli-arm64 > /dev/null
bun build cli.ts --compile --target=bun-windows-x64 --compile-executable-path=$CELE/bun-windows-x64.exe --outfile cli-win > /dev/null
bun build cli.ts --compile --target=bun-darwin-arm64 --compile-executable-path=$CELE/bun-darwin-arm64 --outfile cli-mac > /dev/null
od -An -tx1 -j18 -N2 cli-arm64
head -c 2 cli-win.exe; echo
od -An -tx1 -N4 cli-mac
(cd $CELE && sha256sum -c SHA256SUMS | grep -c OK)
# oczekiwane: b7 00
# oczekiwane: MZ
# oczekiwane: cf fa ed fe
# oczekiwane: 5
```

W pliku ELF dla ARM64 pole `e_machine` ma wartość `b7 00`, plik Windowsa zaczyna się od `MZ`, a plik macOS od
nagłówka Mach-O `cf fa ed fe`. Wynik dla innego systemu nie uruchamia się na tym serwerze — kontroluj nagłówek,
rozmiar i sumę, a uruchomienie sprawdź na maszynie docelowej.

### Lockfile zamrożony w CI

```bash przepis
mkdir -p lib lib2
printf '{"name":"lib","version":"1.0.0","main":"i.js"}\n' > lib/package.json
echo 'module.exports = 1;' > lib/i.js
printf '{"name":"lib2","version":"1.0.0"}\n' > lib2/package.json
printf '{"name":"app","dependencies":{"lib":"file:./lib"}}\n' > package.json
bun install > /dev/null 2>&1
bun install --frozen-lockfile 2>&1 | tail -1
printf '{"name":"app","dependencies":{"lib":"file:./lib","lib2":"file:./lib2"}}\n' > package.json
bun install --frozen-lockfile > wynik.txt 2>&1 || grep -o 'lockfile had changes, but lockfile is frozen' wynik.txt
# oczekiwane: 1 package installed
# oczekiwane: lockfile had changes, but lockfile is frozen
```

Zmiana zakresu wersji, którą nadal spełnia zablokowana wersja, nie psuje `--frozen-lockfile`;
nowa zależność — tak.

### Serwer HTTP i SQLite bez zależności

```bash przepis
bun -e 'const s = Bun.serve({ port: 0, hostname: "127.0.0.1", fetch: () => new Response("ok") }); console.log(await (await fetch(`http://127.0.0.1:${s.port}/`)).text()); s.stop();'
bun -e 'import { Database } from "bun:sqlite"; const db = new Database(":memory:"); console.log(db.query("select 2 + 3 as w").get().w);'
# oczekiwane: ok
# oczekiwane: 5
```

## Kontrola jakości projektu na Bunie

1. `bun install --frozen-lockfile` — kod 0.
2. `tsc --noEmit --strict` — 0 błędów.
3. `biome check` albo `eslint` z `prettier` — Bun nie ma formatera (`bun fmt` daje `Script not found "fmt"`).
4. `bun test --coverage` z progiem w `bunfig.toml` — kod 0.
5. Artefakt `bun build --compile` albo `--target=node` uruchomiony na danych testowych.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| kod z błędem typu „działa” | Bun nie sprawdza typów | `tsc --noEmit` |
| `ERR_MODULE_NOT_FOUND` po przeniesieniu do Node | import bez `.ts` | pełne rozszerzenia, `allowImportingTsExtensions` |
| błąd ABI albo `Cannot find module '….node'` | addon natywny pod V8 | `node` albo zamiennik w czystym JS |
| `Permission denied` na `~/.bun` | sesja bez zmiennych `BUN_*` | `. /etc/profile.d/51-danaco-cache.sh` |
| CI instaluje inne wersje | brak `--frozen-lockfile` albo dwa lockfile | `--frozen-lockfile`, jeden menedżer |
| `EADDRINUSE` w testach | stały port | `port: 0` |
| kompilacja dla innego systemu czeka na sieć | brak `--compile-executable-path` | plik środowiska z `compile-targets` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `bun` · danaco-id-0646 · plik `SKILL.md`
