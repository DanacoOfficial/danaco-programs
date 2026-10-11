---
name: node
description: "Uruchamia JavaScript i TypeScript poza przeglądarką (Node.js 26.8.2, gałąź Current, V8): skrypty .js, .mjs, .cjs i .ts bez kompilacji (usuwanie typów), serwery HTTP, wbudowany runner testów node --test z progami pokrycia, --watch, --env-file, model uprawnień --permission, profile CPU i sterty. Używaj zawsze, gdy trzeba uruchomić skrypt albo serwer w Node, przetestować moduł bez frameworka, wczytać .env bez dotenv, zdiagnozować błąd ESM/CommonJS (Cannot use import statement, require is not defined), ERR_UNSUPPORTED_TYPESCRIPT_SYNTAX, brak pamięci sterty albo wolny kod, także gdy użytkownik nie wymienia Node. Instalację pakietów prowadzi npm albo pnpm, platformy wymagające LTS — node24."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0797
  program: node
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "26.8.2"
---

# node

Domyślne środowisko JavaScript serwera i interpreter całego ekosystemu narzędzi JS w katalogu
programów (eslint, tsc, vite, vitest, playwright, prettier, lighthouse i inne). Uruchamia też
TypeScript wprost, ale typów nie sprawdza — to robi `tsc --noEmit`.

## 1. Kiedy node, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| skrypt JS lub TS, serwer HTTP, narzędzie CLI, testy bez frameworka | `node` |
| platforma z `engines.node` „<25” (Ghost 6, Vendure 3, Umami, Cal.com) | `node24` |
| instalacja zależności z `package-lock.json`, skrypty `package.json` z hookami | `npm` |
| projekt z `pnpm-lock.yaml`, monorepo | `pnpm` |
| jednorazowe narzędzie z rejestru npm | `npx`, `pnpx` |
| TS z `enum`, `namespace`, właściwościami parametrów; samodzielna binarka; szybkie testy TS | `bun` albo kompilacja `tsc` |
| obcy lub wygenerowany kod z wąskimi uprawnieniami, `deno compile` | `deno` |
| sprawdzenie typów | `tsc --noEmit` |

## 2. Instalacja na serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/node` → `kod/node/bin/node` (dowiązanie, plik 150 MB) |
| wersja | `v26.8.2`, `process.release.lts` puste (gałąź Current), ABI modułów `147` |
| pamięć kompilacji V8 | `NODE_COMPILE_CACHE=/danaco-nexus/danaco-cache/build/node` z `/etc/profile.d/51-danaco-cache.sh` |
| pakiety globalne | `kod/node/lib/node_modules` (eslint, vite, pnpm, typescript i inne) — tylko do odczytu, `root:root` |
| rdzenie | `os.availableParallelism()` = 32, bez GPU |

`node` sam niczego nie zapisuje w `~`. Pliki robocze, profile i `node_modules` trzymaj w katalogu
projektu albo w `$TMPDIR`, nigdy w `~` (zamknięty do zapisu) ani w katalogu programów.

## 3. Zasady pracy

1. **ESM czy CommonJS.** `.mjs` to zawsze ESM, `.cjs` zawsze CommonJS, `.js` według pola `"type"`
   najbliższego `package.json`. Bez `package.json` Node 26 sam wykrywa składnię `import` i ładuje plik
   jako ESM; przy `"type": "commonjs"` ten sam plik kończy się `Cannot use import statement outside a
   module`. Nowy kod pisz jako ESM (`"type": "module"`).
2. **TypeScript bez kompilacji to tylko usuwanie typów.** Interfejsy i adnotacje działają, `enum`,
   `namespace` z kodem i `constructor(private x)` dają `ERR_UNSUPPORTED_TYPESCRIPT_SYNTAX`. Flagi
   `--experimental-transform-types` w Node 26 nie ma (`bad option`); jest jeszcze w `node24`. Zamiast
   `enum` używaj obiektu `as const`. Importy pisz z rozszerzeniem `./kwota.ts`.
3. **Kod wyjścia jest kontraktem.** Błąd kończ `process.exitCode = 1` albo wyjątkiem, nie samym
   `console.error`. W potokach sprawdzaj `${PIPESTATUS[0]}`.
4. **Serwer w próbach:** nasłuch `127.0.0.1`, port `0` (system wybiera wolny), `close()` po teście.
   Proces w tle zapamiętaj (`$!`) i zakończ `kill`.
5. **Pamięć i czas mierz, nie zgaduj:** `--cpu-prof`, `--heap-prof`, `--max-old-space-size` dopiero po
   sprawdzeniu, czy dane da się przetwarzać strumieniowo.

## 4. Przepisy

### Przepis 1: TypeScript wprost i granica usuwania typów

```bash przepis
printf 'interface Faktura { netto: number }\nconst f: Faktura = { netto: 100 };\nconsole.log(f.netto * 1.23);\n' > faktura.ts
node faktura.ts
printf 'enum Stawka { Podstawowa = 23 }\nconsole.log(Stawka.Podstawowa);\n' > stawka.ts
node stawka.ts > blad.txt 2>&1 || echo "kod=$?"
grep -o ERR_UNSUPPORTED_TYPESCRIPT_SYNTAX blad.txt | head -1
# oczekiwane: 123
# oczekiwane: kod=1
# oczekiwane: ERR_UNSUPPORTED_TYPESCRIPT_SYNTAX
```

Błędny typ (`const x: number = "a"`) też się uruchomi — Node typów nie sprawdza.

### Przepis 2: testy wbudowane z progiem pokrycia

```bash przepis
printf 'export const brutto = (n) => Math.round(n * 123) / 100;\nexport const slownie = (n) => (n > 0 ? "dodatnia" : "inna");\n' > vat.mjs
printf 'import { test } from "node:test";\nimport assert from "node:assert/strict";\nimport { brutto } from "./vat.mjs";\ntest("brutto", () => assert.equal(brutto(100), 123));\n' > vat.test.mjs
node --test --experimental-test-coverage --test-coverage-functions=90 vat.test.mjs > wynik.txt 2>&1 || echo "kod=$?"
grep -E 'pass 1|does not meet threshold' wynik.txt
# oczekiwane: pass 1
# oczekiwane: 50.00% function coverage does not meet threshold of 90%
# oczekiwane: kod=1
```

Testy przechodzą, a próg funkcji zatrzymuje kod bez testu (`slownie`). Progi: `--test-coverage-lines`,
`--test-coverage-branches`, `--test-coverage-functions`. Bez ścieżki `node --test` szuka plików
`*.test.*`, `*-test.*`, `test/**`.

### Przepis 3: zmienne z pliku .env bez dotenv

```bash przepis
printf 'API_URL=http://127.0.0.1:12001\nTRYB=test\n' > .env.test
node --env-file=.env.test -p 'process.env.TRYB + " " + process.env.API_URL'
node --env-file=brak.env -p 1 || echo "kod=$?"
node --env-file-if-exists=brak.env -p '"dalej"'
# oczekiwane: test http://127.0.0.1:12001
# oczekiwane: kod=9
# oczekiwane: dalej
```

### Przepis 4: obcy skrypt w modelu uprawnień

```bash przepis
node --permission --allow-fs-read="$PWD" -e 'require("fs").writeFileSync("x.txt", "a")' > blad.txt 2>&1 || echo "kod=$?"
grep -o ERR_ACCESS_DENIED blad.txt | head -1
node --permission --allow-fs-read="$PWD" -p 'process.permission.has("fs.write")'
# oczekiwane: ERR_ACCESS_DENIED
# oczekiwane: false
```

Pod `--permission` zablokowane są też zapis, procesy potomne, wątki i dodatki natywne, dopóki nie
dodasz `--allow-fs-write`, `--allow-child-process`, `--allow-worker`, `--allow-addons`.

### Przepis 5: serwer HTTP na wolnym porcie

```bash przepis
cat > serwer.mjs <<'EOF'
import http from "node:http";
const srv = http.createServer((req, res) => res.end("ok " + req.url));
srv.listen(0, "127.0.0.1", async () => {
  const { port } = srv.address();
  console.log(await (await fetch(`http://127.0.0.1:${port}/zdrowie`)).text());
  srv.close();
});
EOF
node serwer.mjs
# oczekiwane: ok /zdrowie
```

### Przepis 6: ESM i CommonJS — rozpoznanie pomyłki

```bash przepis
printf 'import os from "node:os";\nconsole.log("rdzenie", os.availableParallelism() > 0);\n' > a.js
node a.js
printf '{"type":"commonjs"}\n' > package.json
node a.js > blad.txt 2>&1 || grep -o 'Cannot use import statement outside a module' blad.txt
printf 'const fs = require("fs");\n' > b.mjs
node b.mjs > blad2.txt 2>&1 || grep -o 'require is not defined in ES module scope' blad2.txt
# oczekiwane: rdzenie true
# oczekiwane: Cannot use import statement outside a module
# oczekiwane: require is not defined in ES module scope
```

Naprawa: `"type": "module"` albo rozszerzenie `.mjs`; w ESM zamiast `require` — `import` albo
`createRequire(import.meta.url)`.

### Przepis 7: node --run, profil CPU i limit sterty

```bash przepis
printf '{"scripts":{"prebuild":"echo PRE","build":"echo BUILD"}}\n' > package.json
node --run build
node --cpu-prof --cpu-prof-dir=prof -e 'let s = 0; for (let i = 0; i < 1e6; i++) s += i; console.log(s)'
ls prof | grep -c cpuprofile
node --max-old-space-size=32 -e 'const a = []; while (true) a.push(new Array(1e5).fill(1))' > oom.txt 2>&1 || grep -o 'heap out of memory' oom.txt | head -1
# oczekiwane: BUILD
# oczekiwane: 499999500000
# oczekiwane: heap out of memory
```

`node --run` jest szybszy od `npm run`, ale pomija hooki `pre`/`post` (tu nie wypisał `PRE`).
Plik `.cpuprofile` otwórz w Chrome DevTools albo speedscope; po zrzucie sterty sięgnij po
`--heapsnapshot-near-heap-limit=1`.

## 5. Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `ERR_UNSUPPORTED_TYPESCRIPT_SYNTAX` | `enum`, `namespace`, właściwości parametrów | obiekt `as const`; kompilacja `tsc`; `bun` |
| `bad option: --experimental-transform-types` | flaga usunięta w Node 26 | `node24 --experimental-transform-types` albo `tsc` |
| `ERR_MODULE_NOT_FOUND` przy imporcie `./kwota` z `.ts` | Node wymaga rozszerzenia | `./kwota.ts` i `allowImportingTsExtensions` w tsconfig |
| `Cannot use import statement outside a module` | ESM w pliku CommonJS | `"type": "module"` albo `.mjs` |
| `ERR_REQUIRE_ASYNC_MODULE` | `require()` modułu ESM z `await` na najwyższym poziomie | `await import()` |
| moduł natywny: `NODE_MODULE_VERSION 137 … requires 147` | `node_modules` budowane pod Node 24 | `npm rebuild` pod tym samym Node albo cały projekt na `node24` |
| `EADDRINUSE` | stały port zajęty | port `0` albo port z puli zadania |
| `JavaScript heap out of memory` | dane w całości w pamięci | strumienie (`readline`, `stream/promises`), potem `--max-old-space-size` |
| proces nie kończy się | otwarty serwer, timer, połączenie | `close()`, `clearInterval`; w testach `--test-force-exit` |
| `npm error code EACCES` przy `npm i -g` | prefiks w katalogu programów | instalacja lokalna w projekcie albo `npx` |

## 6. Pliki paczki

Paczka nie ma plików dodatkowych — całość jest w tym `SKILL.md`. Instalacja zależności, lockfile
i skrypty `package.json` opisują paczki `npm` i `pnpm`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `node` · danaco-id-0797 · plik `SKILL.md`
