---
name: deno
description: "Deno 2.9.7 (V8 15.0, TypeScript 6.0) na serwerze Danaco – środowisko JavaScript/TypeScript z modelem uprawnień (--allow-read, --allow-net, --allow-env, --deny-*) i wbudowanymi narzędziami: run, eval, check, fmt, lint, test (z pokryciem), bench, compile (samodzielny plik wykonywalny dla Linuksa, Windows, macOS), serve (także --parallel), task, add, install. Importuje pakiety npm: i jsr: bez package.json; pamięć podręczna w /danaco-nexus/danaco-cache/deno. Użyj, gdy trzeba: uruchomić skrypt TypeScript bez konfiguracji, przetworzyć CSV/JSON z polskimi kwotami, postawić mały serwer HTTP lub API, napisać i zmierzyć testy, zbudować jeden plik .exe/ELF z narzędzia, sformatować i zlintować projekt Deno. Projekty Node z package.json i natywnymi zależnościami – node + pnpm; testy komponentów przeglądarkowych – vitest/playwright."
license: "Deno – licencja MIT, bez ograniczeń użycia komercyjnego; biblioteka standardowa @std (JSR) – MIT; pakiety npm/jsr mają własne licencje."
---

# deno – TypeScript z uprawnieniami, bez konfiguracji

## 1. Do czego służy i kiedy nie

`deno` to jedna binarka, która uruchamia `.ts`, `.tsx`, `.js` bez kroku budowy i ma w sobie formatter,
linter, typechecker, runner testów z pokryciem, benchmarki, kompilator do pliku wykonywalnego i serwer
HTTP. Kod **domyślnie nie ma dostępu** do plików, sieci, zmiennych środowiskowych ani podprocesów – każdy
dostęp przyznaje się flagą, co czyni Deno dobrym wyborem do uruchamiania cudzego lub wygenerowanego kodu.

| Zadanie | Narzędzie |
|---|---|
| Jednorazowy skrypt TS/JS, przetwarzanie plików, mały serwer | **deno** |
| Narzędzie rozdawane jako jeden plik (Linux, Windows, macOS) | **deno compile** |
| Projekt z `package.json`, frameworki (Next, Astro, Vite) | `node` + `pnpm` |
| Testy jednostkowe projektu Node/Vite | `vitest`, `jest` |
| Testy w prawdziwej przeglądarce | `playwright` |
| Skrypty w Pythonie, analiza danych | `python3`, `duckdb` |
| Pakowanie Pythona do pliku | `pyinstaller`, `nuitka` |

Kiedy **nie** używać: gdy projekt jest już na Node z natywnymi dodatkami (`node-gyp`), gdy zespół
wymaga `package.json` i npm-owych skryptów, gdy wynikiem ma być pakiet npm (wtedy `node`/`pnpm`; Deno
umie publikować do JSR, a do npm przez `dnt`).

## 2. Co jest na serwerze

| Element | Ścieżka / wartość |
|---|---|
| Polecenie | `deno` → `/danaco-nexus/danaco-programs/bin/deno` → `/danaco-nexus/danaco-programs/kod/deno/aktualna/deno` |
| Wersja | `deno --version` → `deno 2.9.7`, `v8 15.0.245.2-rusty`, `typescript 6.0.3` |
| Pamięć podręczna | `DENO_DIR=/danaco-nexus/danaco-cache/deno` (moduły zdalne `remote`, npm `npm`, skompilowane `gen`) – wspólna, grupa `programy-zapis` |
| Instalowane polecenia | `DENO_INSTALL_ROOT=/danaco-nexus/danaco-cache/deno/zainstalowane` (`deno install -g`) |
| Sprawdzanie aktualizacji | wyłączone (`DENO_NO_UPDATE_CHECK`) |
| Podgląd położeń | `deno info` |

Zmienne ustawia `/etc/profile.d` serwera; w sesji bez nich (`compgen -e | grep DENO` pusto) wczytaj
`. /etc/profile.d/51-danaco-cache.sh`. `deno upgrade` zmieniłby binarkę serwera – **nie uruchamiać**;
wersję zmienia właściciel.

## 3. Polecenia i uprawnienia

| Polecenie | Zastosowanie |
|---|---|
| `deno run [uprawnienia] PLIK.ts [argumenty]` | uruchomienie skryptu |
| `deno eval 'kod'` | jednorazowe wyrażenie (pełne uprawnienia) |
| `deno check PLIK.ts` | sprawdzenie typów bez uruchamiania |
| `deno fmt`, `deno fmt --check` | formatowanie / kontrola formatu (kod ≠ 0 przy różnicach) |
| `deno lint` | lint (reguły `recommended`) |
| `deno test [--coverage=cov]`, `deno coverage cov` | testy i pokrycie (tabela, `lcov.info`, HTML) |
| `deno bench` | pomiary wydajności `Deno.bench` |
| `deno task NAZWA` | zadanie z `deno.json` |
| `deno compile [uprawnienia] -o PROGRAM PLIK.ts` | samodzielny plik wykonywalny (`--target` dla innych systemów) |
| `deno serve PLIK.ts` | serwer z domyślnym eksportem `{ fetch }`; `--parallel` – wiele wątków |
| `deno add jsr:@std/csv npm:zod`, `deno install` | zależności projektu (`deno.json`, `deno.lock`) |
| `deno info`, `deno doc`, `deno outdated`, `deno audit` | położenia, dokumentacja API, przestarzałe i podatne pakiety |

| Uprawnienie | Przykład | Uwagi |
|---|---|---|
| odczyt | `--allow-read=dane.csv,./wejscie` | listę ścieżek oddziela przecinek |
| zapis | `--allow-write=./wyniki` | |
| sieć | `--allow-net=127.0.0.1:8787,api.example.com` | host i opcjonalnie port |
| zmienne | `--allow-env=PORT,TZ` | sekrety podawaj tylko te potrzebne |
| podprocesy | `--allow-run=ffmpeg,magick` | |
| zakaz | `--deny-net=example.com`, `--deny-read=/etc` | ma pierwszeństwo przed `--allow-*` |
| wszystko | `-A` | tylko dla własnego, przejrzanego kodu |

Bez terminala (zadania agenta) Deno **nie pyta** o zgodę – brak flagi kończy się od razu błędem
`NotCapable: Requires net access to "example.com:443", run again with the --allow-net flag`.

## 4. Przepisy (sprawdzone na serwerze 01.10.2026)

### Przepis 1. Skrypt z pakietem JSR: CSV z polskimi kwotami → JSON

```ts
// csv.ts
import { parse } from "jsr:@std/csv@1";
const tekst = await Deno.readTextFile(Deno.args[0]);
const wiersze = parse(tekst, { skipFirstRow: true, separator: ";" }) as Record<string, string>[];
const suma = wiersze.reduce((s, w) => s + Number(w.kwota.replace(",", ".")), 0);
console.log(JSON.stringify({ liczba: wiersze.length, suma: suma.toFixed(2) }));
```

```bash
printf 'nazwa;kwota\nA;10,50\nB;20,25\nC;1,00\n' > dane.csv
deno run --allow-read=dane.csv csv.ts dane.csv        # {"liczba":3,"suma":"31.75"}
```

Pierwsze uruchomienie pobiera `@std/csv` z JSR (0,5 s, komunikaty `Download https://jsr.io/...` na
stderr), kolejne działają z `/danaco-nexus/danaco-cache/deno` bez sieci (ok. 33 MB pamięci, czas pomijalny).
Polskie CSV z Excela: separator `;`, przecinek dziesiętny, często kodowanie Windows-1250 – wtedy
`new TextDecoder("windows-1250").decode(await Deno.readFile(plik))` zamiast `readTextFile`.

### Przepis 2. Pakiet npm bez package.json – walidacja danych

```ts
// walid.ts
import { z } from "npm:zod@3";
const Faktura = z.object({ numer: z.string().regex(/^FV\/\d{4}\/\d+$/), netto: z.number().positive() });
const wynik = Faktura.safeParse(JSON.parse(Deno.args[0]));
console.log(wynik.success ? "OK" : wynik.error.issues.map((i) => `${i.path.join(".")}: ${i.message}`).join("; "));
```

```bash
deno run walid.ts '{"numer":"FV/2026/12","netto":100}'   # OK          (pierwszy raz 0,27 s z pobraniem)
deno run walid.ts '{"numer":"X","netto":-1}'             # numer: Invalid; netto: Number must be greater than 0
```

Pakiety npm trafiają do `/danaco-nexus/danaco-cache/deno/npm/registry.npmjs.org/`; w katalogu projektu nie powstaje
`node_modules` (chyba że `deno.json` ma `"nodeModulesDir": "auto"` – potrzebne dla pakietów z
binarkami lub skryptami instalacyjnymi). Zawsze przypinaj wersję główną (`@3`), żeby wynik był powtarzalny.

### Przepis 3. Serwer HTTP / API na czas zadania

```ts
// serwer.ts
const port = Number(Deno.env.get("PORT") ?? 8787);
Deno.serve({ hostname: "127.0.0.1", port }, async (req) => {
  const url = new URL(req.url);
  if (url.pathname === "/zdrowie") return Response.json({ ok: true });
  if (req.method === "POST" && url.pathname === "/echo") return Response.json(await req.json());
  return new Response("Nie znaleziono", { status: 404 });
});
```

```bash
deno run --allow-net=127.0.0.1:8787 --allow-env=PORT serwer.ts > serwer.log 2>&1 & S=$!
sleep 1.5
curl -s 127.0.0.1:8787/zdrowie                      # {"ok":true}
curl -s -X POST -d '{"a":1}' 127.0.0.1:8787/echo    # {"a":1}
curl -s -o /dev/null -w '%{http_code}\n' 127.0.0.1:8787/x   # 404
kill $S
```

Wariant `deno serve` (domyślny eksport, wiele wątków):

```ts
// api.ts
export default {
  fetch(req: Request) { return Response.json({ sciezka: new URL(req.url).pathname }); },
} satisfies Deno.ServeDefaultExport;
```

```bash
DENO_JOBS=4 deno serve --host 127.0.0.1 --port 8795 --parallel api.ts
# deno serve: Listening on http://127.0.0.1:8795/ with 4 threads
```

Bez `DENO_JOBS` `--parallel` uruchamia tyle wątków, ile rdzeni (na serwerze **32**) – na wspólnej
maszynie zawsze ogranicz. Nasłuchuj na `127.0.0.1`, nie `0.0.0.0`; serwer zatrzymaj po pracy (`kill`).
`deno serve` domyślnie przyznaje sieć tylko do własnego portu.

### Przepis 4. Testy z pokryciem

```ts
// kwoty.ts
export function brutto(netto: number, stawka = 0.23): number {
  return Math.round(netto * (1 + stawka) * 100) / 100;
}
export function zl(kwota: number): string {
  return new Intl.NumberFormat("pl-PL", { style: "currency", currency: "PLN" }).format(kwota);
}
```

```ts
// kwoty_test.ts
import { assertEquals } from "jsr:@std/assert@1";
import { brutto, zl } from "./kwoty.ts";
Deno.test("brutto 23%", () => assertEquals(brutto(100), 123));
Deno.test("brutto 8%", () => assertEquals(brutto(10, 0.08), 10.8));
Deno.test("format zł", () => assertEquals(zl(1234.5), "1234,50\u00a0zł"));   // spacja niełamliwa U+00A0
```

```bash
NO_COLOR=1 deno test --coverage=cov       # ok | 3 passed | 0 failed (10ms)
deno coverage cov                         # tabela Branch/Function/Line %, cov/lcov.info, cov/html/index.html
```

`Intl.NumberFormat("pl-PL")` wstawia **U+00A0** przed „zł” i jako separator tysięcy
(`12 345,5` = `31 32 a0 33 34 35 2c 35`) – w oczekiwanych tekstach testów pisz `\u00a0`, inaczej test
nie przejdzie, choć wynik „wygląda tak samo”. `NO_COLOR=1` usuwa kody kolorów z dzienników.

### Przepis 5. Projekt z deno.json: zadania, format, lint, importy

```json
{
  "tasks": {
    "test": "deno test --allow-read=.",
    "csv": "deno run --allow-read=dane.csv csv.ts dane.csv",
    "sprawdz": "deno fmt --check && deno lint && deno check *.ts"
  },
  "fmt": { "lineWidth": 100, "indentWidth": 2, "singleQuote": false },
  "lint": { "rules": { "tags": ["recommended"], "exclude": ["no-explicit-any"] } },
  "imports": { "@std/assert": "jsr:@std/assert@^1", "@std/csv": "jsr:@std/csv@^1", "zod": "npm:zod@^3" },
  "exclude": ["cov/", "node_modules/"]
}
```

```bash
deno task csv            # Task csv deno run ... → {"liczba":3,"suma":"31.75"}
deno fmt                 # Checked 6 files (formatuje też deno.json)
deno task sprawdz; echo $?   # 0 – format, lint i typy w porządku
```

Pułapka z próby: bez `"exclude": ["cov/"]` `deno fmt --check` sprawdzał wygenerowany raport pokrycia
HTML i kończył się `error: Found 6 not formatted files in 10 files`. Z mapą `imports` piszesz
`import { parse } from "@std/csv";` zamiast pełnego `jsr:` w każdym pliku; `deno add jsr:@std/csv`
dopisuje wpis sam i tworzy `deno.lock` (zatwierdzaj go w repozytorium). Lint na przykładzie
`var y = x` zgłasza `error[no-var]: var keyword is not allowed.`

### Przepis 6. Samodzielny plik wykonywalny (Linux i Windows)

```bash
deno compile --allow-read --output csv2json csv.ts            # 1,7 s, 104,7 MB ELF
./csv2json dane.csv                                           # {"liczba":3,"suma":"31.75"}
deno compile --target x86_64-pc-windows-msvc --allow-read --output csv2json.exe csv.ts
file csv2json.exe                                             # PE32+ executable ... x86-64 (79,9 MB)
```

Uprawnienia podane przy kompilacji są „wbudowane” w program – podawaj tylko potrzebne. Cele:
`x86_64-unknown-linux-gnu`, `aarch64-unknown-linux-gnu`, `x86_64-pc-windows-msvc`,
`x86_64-apple-darwin`, `aarch64-apple-darwin` (pierwsza kompilacja na dany cel pobiera jego środowisko
uruchomieniowe do `DENO_DIR`). Dodatkowe pliki: `--include katalog/`; ikona i ukrycie konsoli na
Windows: `--icon app.ico --no-terminal`. Program dla Windows sprawdź na maszynie Windows właściciela
(skill `maszyna-windows`); pliku z macOS bez podpisu Apple system nie uruchomi bez zgody użytkownika.

### Przepis 7. Benchmark – co naprawdę kosztuje

```ts
// kwoty_bench.ts
import { brutto, zl } from "./kwoty.ts";
Deno.bench("brutto", () => { brutto(123.45); });
Deno.bench("zl (Intl.NumberFormat co wywołanie)", () => { zl(123.45); });
const f = new Intl.NumberFormat("pl-PL", { style: "currency", currency: "PLN" });
Deno.bench("zl (formatter współdzielony)", () => { f.format(123.45); });
```

Wynik `NO_COLOR=1 deno bench kwoty_bench.ts`: `brutto` 2,5 ns; `zl` z nowym `Intl.NumberFormat` przy
każdym wywołaniu **12,3 µs**; ze współdzielonym formatterem **252 ns** – 49× szybciej. Wniosek ogólny:
obiekty `Intl.*`, wyrażenia regularne i połączenia twórz raz, poza pętlą.

### Przepis 8. Uruchamianie cudzego lub wygenerowanego kodu bezpiecznie

```bash
deno run --allow-read=./wejscie --allow-write=./wyniki --deny-net --deny-env --deny-run skrypt.ts
deno run --allow-net --deny-net=example.com siec.ts
# error: Uncaught (in promise) NotCapable: Requires net access to "example.com:443", run again with the --allow-net flag
```

`--deny-*` wygrywa z `--allow-*`. Dostęp do sieci zewnętrznej z serwera działa
(`--allow-net=example.com` → status 200), ale w zadaniach przetwarzających dane klientów nie przyznawaj
sieci bez potrzeby. Kod z `-A` lub `eval` ma pełne prawa konta – nie uruchamiaj tak nieprzejrzanego kodu.

### Przepis 9. Wywoływanie programów serwera z TypeScriptu (Deno.Command)

```ts
// sonda.ts PLIK... – czas trwania plików audio/wideo przez ffprobe, wynik jako JSON
const wyniki: Record<string, number | string> = {};
for (const plik of Deno.args) {
  const cmd = new Deno.Command("ffprobe", {
    args: ["-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", plik],
    stdout: "piped", stderr: "piped",
  });
  const { code, stdout, stderr } = await cmd.output();
  wyniki[plik] = code === 0 ? Number(new TextDecoder().decode(stdout).trim())
                            : `błąd: ${new TextDecoder().decode(stderr).trim()}`;
}
await Deno.writeTextFile("wyniki/czasy.json", JSON.stringify(wyniki, null, 2));
console.log(wyniki);
```

```bash
mkdir -p wyniki
deno run --allow-run=ffprobe --allow-read=. --allow-write=wyniki sonda.ts melodia.wav brak.wav
# { "melodia.wav": 5.034667, "brak.wav": "błąd: brak.wav: No such file or directory" }
```

Bez `--allow-run=ffprobe`: `NotCapable: Requires run access to "ffprobe"`. Argumenty przekazuj tablicą
`args` (bez powłoki – brak problemu z cudzysłowami i wstrzyknięciem poleceń); `output()` zbiera całe
wyjście, przy długich procesach użyj `spawn()` i strumieni. Programy szukane są w `PATH`
(`/danaco-nexus/danaco-programs/bin` jest w `PATH` kont i Nexusa).

### Przepis 10. Kontrola jakości repozytorium Deno w jednym poleceniu (CI, hook)

```bash
NO_COLOR=1 deno fmt --check && NO_COLOR=1 deno lint && deno check . \
  && NO_COLOR=1 deno test --allow-read=. --coverage=cov && deno coverage cov --lcov > cov/lcov.info
```

Kod wyjścia ≠ 0 przy pierwszym problemie. W `lefthook` (skill) jako zadanie `pre-commit`; w Forgejo/GitHub
Actions – te same polecenia. `deno outdated` pokazuje nowsze wersje zależności, `deno audit` – znane
podatności pakietów npm/jsr z `deno.lock`.

### Przepis 11. Skrypt wykonywalny z uprawnieniami w pierwszej linii

```bash
printf '#!/usr/bin/env -S deno run --allow-read=.\nconsole.log(Deno.args);\n' > skrypt.ts
chmod +x skrypt.ts && ./skrypt.ts a b          # [ "a", "b" ]
```

`env -S` dzieli resztę linii na argumenty, więc uprawnienia jadą razem ze skryptem. Narzędzie dla
zespołu lepiej skompilować (przepis 6) albo dodać jako zadanie `deno.json`; `deno install -g` zapisuje
do wspólnego `DENO_INSTALL_ROOT` – rób to tylko dla narzędzi uzgodnionych z właścicielem.

### Przepis 12. Dokumentacja API z komentarzy JSDoc

```ts
/** Oblicza kwotę brutto.
 * @param netto kwota netto w zł
 * @param stawka stawka VAT, domyślnie 0,23
 * @example brutto(100) // 123
 */
export function brutto(netto: number, stawka = 0.23): number { /* … */ }
```

```bash
NO_COLOR=1 deno doc doc.ts                                   # opis w terminalu (sygnatura, @param, @example)
deno doc --html --name="Kwoty" --output=docs doc.ts          # Written 14 files to "docs" (index.html, all_symbols.html…)
deno doc --lint doc.ts                                       # braki dokumentacji eksportów
```

Strona `docs/` jest statyczna – można ją opublikować jak każdą inną (skill `caddy`/hosting) albo dołączyć
do repozytorium. Pokrycie testów w formacie lcov: `deno coverage cov --lcov > cov/lcov.info` (18 wierszy
dla jednego modułu) – czytają go Codecov, SonarQube (`sonar-scanner`) i edytory.

## 5. Integracja z innymi programami serwera

- `node`, `pnpm` – projekty npm; Deno czyta `package.json` i `node_modules`, gdy są w katalogu.
- `ffmpeg`, `ffprobe`, `magick`, `sox` – przez `Deno.Command` z `--allow-run=<nazwa>` (przepis 9).
- `duckdb` – ciężkie zapytania na CSV/Parquet; Deno do lekkiej logiki i API wokół wyników.
- `playwright` – testy UI aplikacji serwowanej przez `deno serve`.
- `lefthook` – uruchamianie `deno fmt --check`/`lint`/`test` przed commitem.
- `maszyna-windows` – test programu z `deno compile --target x86_64-pc-windows-msvc`.
- `sonar-scanner` (skill `sonarqube`) – analiza jakości z raportem pokrycia `cov/lcov.info` (przepis 12, parametr `sonar.javascript.lcov.reportPaths`).
- Edytory/LSP: `deno lsp` (serwer języka; agent zwykle używa `deno check`).

## 6. Wydajność

- Start skryptu z pamięci podręcznej: kilkadziesiąt ms, ok. 33 MB pamięci (przepis 1).
- Pierwsze uruchomienie z nowymi pakietami: pobieranie (0,3–0,5 s dla małych pakietów) – w zadaniach
  bez sieci najpierw `deno cache plik.ts` albo `deno install` w projekcie.
- `deno compile`: 1–2 s, plik 80–105 MB (pełne środowisko V8).
- `deno serve --parallel` skaluje na rdzenie – ogranicz `DENO_JOBS` (przepis 3).
- Hot-path: współdziel obiekty `Intl`, `RegExp`, `TextDecoder` (przepis 7 – różnica 49×).

## 7. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `NotCapable: Requires read/net/env/run access…` | brak flagi uprawnienia | dodaj możliwie wąską flagę `--allow-…=` |
| Skrypt „wisi” lub kończy się błędem tylko w zadaniu agenta | brak terminala – Deno nie pyta o zgodę | wszystkie uprawnienia jawnie w poleceniu |
| `Download https://jsr.io/...` i błąd sieci | pierwszy import pakietu bez sieci | `deno cache` / `deno install` wcześniej, z siecią |
| `deno fmt --check` zgłasza pliki raportów | katalogi wynikowe w zakresie | `"exclude": ["cov/", "dist/"]` w `deno.json` |
| Test tekstu z kwotą/liczbą nie przechodzi | spacja niełamliwa U+00A0 z `Intl` | `\u00a0` w oczekiwanym tekście |
| `AddrInUse: Address already in use (os error 98)` | port zajęty (np. poprzedni serwer nie zamknięty) | `ss -ltnp | grep PORT`, zakończ proces, inny port |
| `--parallel` zjada wszystkie rdzenie | domyślnie wątek na rdzeń | `DENO_JOBS=4` |
| Kody `[0m[32m` w dzienniku | kolory terminala | `NO_COLOR=1` |
| Pakiet npm z binarką nie działa | brak `node_modules` | `"nodeModulesDir": "auto"` w `deno.json` |
| `deno upgrade` / zapis do `~/.deno` | próba zmiany instalacji | nie aktualizuj; zmiany wersji – właściciel serwera |

## 8. Checklista

- [ ] Uprawnienia wąskie (`--allow-read=…`, `--allow-net=host:port`), żadnego `-A` dla cudzego kodu.
- [ ] Wersje pakietów przypięte (`@1`, `@3`), `deno.lock` w repozytorium.
- [ ] `deno fmt --check`, `deno lint`, `deno check`, `deno test` przechodzą; `exclude` dla katalogów wynikowych.
- [ ] Serwery na `127.0.0.1`, ograniczone `DENO_JOBS`, zatrzymane po pracy.
- [ ] Wyniki i pliki tymczasowe w katalogu projektu lub `$TMPDIR`, nie w `~`.
- [ ] Program z `deno compile` sprawdzony na systemie docelowym.

## 9. Ścieżka nauki

1. Przepisy 1–2 – skrypty z JSR i npm, model uprawnień.
2. Przepisy 4–5 – testy, pokrycie, `deno.json` i zadania.
3. Przepisy 3 i 9 – serwer HTTP i wywoływanie programów serwera.
4. Przepisy 6–8, 10 – kompilacja, wydajność, bezpieczeństwo, kontrola jakości.

Zasada: uprawnienia projektuj tak, jakby skrypt był wrogi – przyznawaj dokładnie to, czego potrzebuje.

## 10. Licencja

Deno – MIT; biblioteka standardowa `@std` – MIT. Program z `deno compile` zawiera Deno i V8 (MIT/BSD) –
przy dystrybucji dołącz informacje o licencjach (`deno compile` nie robi tego sam). Pakiety npm/jsr
w programie mają własne licencje – sprawdź je przed dystrybucją komercyjną (np. `deno info --json` lub
pole `license` w `package.json` pakietu w `/danaco-nexus/danaco-cache/deno/npm`).
