---
name: deno
description: "Uruchamia TypeScript i JavaScript w Deno 2.9.7 (V8 15.0, TypeScript 6.0) z modelem uprawnień: kod bez flag nie ma dostępu do plików, sieci, zmiennych ani podprocesów (--allow-read=…, --allow-net=host:port, --deny-*); wbudowane deno check, fmt, lint, test z pokryciem, bench, doc, task, serve, compile do samodzielnego pliku dla Linuksa, Windows i macOS; pakiety npm: i jsr: bez package.json. Używaj zawsze, gdy trzeba uruchomić cudzy albo wygenerowany kod z wąskimi uprawnieniami, napisać skrypt TS bez konfiguracji, postawić mały serwer HTTP, zbudować jeden plik wykonywalny .exe albo ELF, albo gdy pada błąd NotCapable, także gdy użytkownik nie wymienia Deno."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0683
  program: deno
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "2.9.7"
---

# deno

Jedna binarka: uruchamia `.ts`, `.tsx` i `.js` bez budowy, sprawdza typy, formatuje, lintuje,
testuje, kompiluje do pliku wykonywalnego. Kod **domyślnie nie ma żadnych uprawnień** — dlatego
Deno jest pierwszym wyborem do uruchamiania obcego albo wygenerowanego kodu.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/deno` → `kod/deno/aktualna/deno` |
| wersja | deno 2.9.7, v8 15.0.245.2-rusty, typescript 6.0.3 |
| pamięć modułów | `DENO_DIR=/danaco-nexus/danaco-cache/packages/deno` (wspólna: `remote`, `npm`, `gen`) |
| `deno install -g` | `DENO_INSTALL_ROOT=/danaco-nexus/danaco-cache/packages/deno/zainstalowane` |
| aktualizacje | `DENO_NO_UPDATE_CHECK=1`; `deno upgrade` podmieniłby binarkę serwera — nie uruchamiaj |

Zmienne pochodzą z `/etc/profile.d/51-danaco-cache.sh`; sesja bez nich pisze do `~/.cache/deno`
i dostaje odmowę dostępu — wtedy wczytaj ten plik.

## Kiedy deno, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| obcy lub wygenerowany kod z wąskimi uprawnieniami | `deno run --allow-…=…` |
| skrypt TS z pakietem JSR albo npm bez `package.json` | `deno` |
| narzędzie jako jeden plik dla Linuksa, Windows, macOS | `deno compile --target …` |
| projekt z `package.json`, frameworki (Next, Astro, Vite), addony natywne | `node` z `npm` albo `pnpm` |
| najszybszy start skryptu TS bez uprawnień | `bun` |
| testy komponentów i przeglądarki | `vitest`, `playwright` |

## Zasady pracy

1. Uprawnienia jak najwęższe: `--allow-read=dane.csv`, `--allow-net=127.0.0.1:8787`,
   `--allow-run=ffprobe`. `-A` tylko dla własnego, przejrzanego kodu.
2. Bez terminala Deno nie pyta o zgodę — kończy się od razu `NotCapable: Requires … access`.
   Wszystkie uprawnienia podawaj w poleceniu.
3. `--deny-*` wygrywa z `--allow-*`: `--allow-net --deny-net=example.com` blokuje ten host.
4. `deno run` nie sprawdza typów — w kontroli `deno check`.
5. Przypinaj wersje importów (`jsr:@std/csv@1`, `npm:zod@3`), w projekcie zatwierdzaj `deno.lock`.
6. Na serwerze współdzielonym serwer nasłuchuje na `127.0.0.1`, a `deno serve --parallel` zawsze
   z `DENO_JOBS=4` (domyślnie wątek na każdy z 32 rdzeni).

## Przepisy

### Skrypt z pakietem JSR i uprawnieniem do jednego pliku

```bash przepis
printf 'nazwa;kwota\nA;10,50\nB;20,25\nC;1,00\n' > dane.csv
printf 'import { parse } from "jsr:@std/csv@1";\nconst w = parse(await Deno.readTextFile(Deno.args[0]), { skipFirstRow: true, separator: ";" }) as Record<string, string>[];\nconsole.log(JSON.stringify({ liczba: w.length, suma: w.reduce((s, x) => s + Number(x.kwota.replace(",", ".")), 0).toFixed(2) }));\n' > csv.ts
deno run --allow-read=dane.csv csv.ts dane.csv
NO_COLOR=1 deno run csv.ts dane.csv 2>&1 | grep -o 'NotCapable: Requires read access to "dane.csv"' || true
# oczekiwane: {"liczba":3,"suma":"31.75"}
# oczekiwane: NotCapable: Requires read access to "dane.csv"
```

Pierwsze uruchomienie pobiera `@std/csv` z JSR do `DENO_DIR`, kolejne działają bez sieci
(`--cached-only` wymusza brak pobierania). Polskie CSV z Excela bywa w Windows-1250:
`new TextDecoder("windows-1250").decode(await Deno.readFile(plik))`.

### Typy sprawdza dopiero deno check

```bash przepis
printf 'const x: number = "a";\nconsole.log(x);\n' > typ.ts
deno run typ.ts
NO_COLOR=1 deno check typ.ts 2>&1 | grep -o TS2322 | head -1 || true
# oczekiwane: a
# oczekiwane: TS2322
```

### Testy z pokryciem i polską walutą

```bash przepis
printf 'export const brutto = (n: number) => Math.round(n * 123) / 100;\nexport const zl = (k: number) => new Intl.NumberFormat("pl-PL", { style: "currency", currency: "PLN" }).format(k);\n' > kwoty.ts
printf 'import { assertEquals } from "jsr:@std/assert@1";\nimport { brutto, zl } from "./kwoty.ts";\nDeno.test("brutto", () => assertEquals(brutto(100), 123));\nDeno.test("zl", () => assertEquals(zl(1234.5), "1234,50\\u00a0zł"));\n' > kwoty_test.ts
NO_COLOR=1 deno test --coverage=cov 2>&1 | grep -E 'passed'
NO_COLOR=1 deno coverage cov 2>&1 | grep 'kwoty.ts'
# oczekiwane: ok | 2 passed | 0 failed
# oczekiwane: kwoty.ts  |    100.0 |      100.0 |  100.0
```

`Intl.NumberFormat("pl-PL")` wstawia spację niełamliwą U+00A0 przed „zł” i jako separator tysięcy —
w oczekiwanych tekstach pisz `\u00a0`. `deno coverage cov` tworzy też `cov/lcov.info` i `cov/html/`.

### Podprocesy i zakaz hosta

```bash przepis
printf 'const o = await new Deno.Command("echo", { args: ["z deno"] }).output();\nconsole.log(new TextDecoder().decode(o.stdout).trim());\n' > cmd.ts
deno run --allow-run=echo cmd.ts
NO_COLOR=1 deno run cmd.ts 2>&1 | grep -o 'NotCapable: Requires run access to "echo"' || true
printf 'await fetch("https://example.com");\n' > siec.ts
NO_COLOR=1 deno run --allow-net --deny-net=example.com siec.ts 2>&1 | grep -o 'Requires net access to "example.com:443"' || true
# oczekiwane: z deno
# oczekiwane: Requires run access to "echo"
# oczekiwane: Requires net access to "example.com:443"
```

`Deno.Command` przekazuje argumenty tablicą, bez powłoki — bez problemów z cudzysłowami
i wstrzyknięciem poleceń.

### Samodzielny plik wykonywalny

```bash przepis
printf 'console.log("brutto", Math.round(Number(Deno.args[0]) * 123) / 100);\n' > cli.ts
deno compile --quiet --output kalkulator cli.ts
./kalkulator 50
# oczekiwane: brutto 61.5
```

Plik ma ok. 100 MB (pełne V8) i działa bez Deno. Uprawnienia podane przy kompilacji są wbudowane
w program. Inne systemy: `--target x86_64-pc-windows-msvc`, `aarch64-unknown-linux-gnu`,
`aarch64-apple-darwin` — szczegóły w `references/projekt-serwer-kompilacja.md`.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `NotCapable: Requires read/net/env/run access…` | brak flagi uprawnienia | wąska flaga `--allow-…=` |
| kod z błędem typu „działa” | `deno run` nie sprawdza typów | `deno check` |
| `Download https://jsr.io/…` i błąd sieci | pierwszy import bez sieci | `deno cache plik.ts` z siecią, potem `--cached-only` |
| test kwoty nie przechodzi, choć wynik „wygląda tak samo” | U+00A0 z `Intl` | `\u00a0` w oczekiwanym tekście |
| `deno fmt --check` zgłasza raport pokrycia | katalog wynikowy w zakresie | `"exclude": ["cov/", "dist/"]` w `deno.json` |
| `--parallel` zajmuje wszystkie rdzenie | wątek na rdzeń | `DENO_JOBS=4` |
| kody `[0m[32m` w dzienniku | kolory terminala | `NO_COLOR=1` |
| pakiet npm z binarką nie działa | brak `node_modules` | `"nodeModulesDir": "auto"` w `deno.json` |

## Pliki paczki

- `references/uprawnienia-i-polecenia.md` — czytaj, gdy dobierasz flagi uprawnień albo potrzebujesz
  polecenia spoza przepisów (`bench`, `doc`, `info`, `outdated`, `audit`, `add`, `install`).
- `references/projekt-serwer-kompilacja.md` — czytaj przy projekcie z `deno.json` (zadania, `fmt`,
  `lint`, mapa importów), serwerze HTTP (`Deno.serve`, `deno serve --parallel`), kompilacji na Windows
  i macOS oraz kontroli jakości w CI.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `deno` · danaco-id-0683 · plik `SKILL.md`
