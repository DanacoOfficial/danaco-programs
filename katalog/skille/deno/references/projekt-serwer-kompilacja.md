---
skill: deno
danaco-id: danaco-id-0683
program: deno
plik: references/projekt-serwer-kompilacja.md
temat: "Projekt z deno.json, serwer HTTP (Deno.serve, deno serve --parallel), kompilacja na inne systemy, bramka jakości w CI"
---

# Projekt, serwer i kompilacja

## Kiedy czytać ten plik

Czytaj, gdy zakładasz projekt z `deno.json`, stawiasz serwer HTTP na czas zadania, kompilujesz
program dla Windows albo macOS albo wpinasz kontrolę jakości Deno w hak lub CI.

## deno.json

```json
{
  "tasks": {
    "test": "deno test --allow-read=.",
    "sprawdz": "deno fmt --check && deno lint && deno check ."
  },
  "fmt": { "lineWidth": 100, "indentWidth": 2 },
  "lint": { "rules": { "tags": ["recommended"] } },
  "imports": { "@std/assert": "jsr:@std/assert@^1", "@std/csv": "jsr:@std/csv@^1", "zod": "npm:zod@^3" },
  "exclude": ["cov/", "dist/", "node_modules/"]
}
```

- Z mapą `imports` piszesz `import { parse } from "@std/csv"`; `deno add jsr:@std/csv` dopisuje wpis
  sam i tworzy `deno.lock` — zatwierdzaj go w repozytorium.
- Bez `exclude` `deno fmt --check` sprawdza wygenerowany raport pokrycia HTML i kończy się błędem.
- `"nodeModulesDir": "auto"` tworzy `node_modules` — potrzebne dla pakietów npm z binarkami albo
  skryptami instalacyjnymi.

## Serwer HTTP

```ts
const port = Number(Deno.env.get("PORT") ?? 8787);
Deno.serve({ hostname: "127.0.0.1", port }, (req) => {
  const url = new URL(req.url);
  if (url.pathname === "/zdrowie") return Response.json({ ok: true });
  return new Response("Nie znaleziono", { status: 404 });
});
```

Uruchomienie: `deno run --allow-net=127.0.0.1:8787 --allow-env=PORT serwer.ts &`, po pracy `kill`.
Wariant z domyślnym eksportem:

```ts
export default {
  fetch(req: Request) { return Response.json({ sciezka: new URL(req.url).pathname }); },
} satisfies Deno.ServeDefaultExport;
```

`DENO_JOBS=4 deno serve --host 127.0.0.1 --port 8795 --parallel api.ts` — bez `DENO_JOBS` powstaje
wątek na każdy rdzeń (32). `deno serve` przyznaje sieć tylko do własnego portu. `AddrInUse` znaczy,
że port jest zajęty: `ss -ltnp` i inny port.

## Kompilacja na inne systemy

```bash
deno compile --allow-read --output csv2json csv.ts                                  # ELF ok. 105 MB
deno compile --target x86_64-pc-windows-msvc --allow-read --output csv2json.exe csv.ts
```

Cele: `x86_64-unknown-linux-gnu`, `aarch64-unknown-linux-gnu`, `x86_64-pc-windows-msvc`,
`x86_64-apple-darwin`, `aarch64-apple-darwin`; pierwsza kompilacja na dany cel pobiera jego
środowisko do `DENO_DIR`. Dodatkowe pliki: `--include katalog/`; Windows: `--icon app.ico
--no-terminal`. Program dla Windows sprawdź na maszynie Windows (`danaco-srodowisko windows`), plik
dla macOS bez podpisu Apple wymaga zgody użytkownika.

## Bramka jakości (hak, CI)

```bash
NO_COLOR=1 deno fmt --check && NO_COLOR=1 deno lint && deno check . \
  && NO_COLOR=1 deno test --allow-read=. --coverage=cov && deno coverage cov --lcov > cov/lcov.info
```

Kod wyjścia różny od 0 przy pierwszym problemie. `cov/lcov.info` czytają SonarQube
(`sonar.javascript.lcov.reportPaths`), Codecov i edytory. `deno outdated` i `deno audit` uzupełniają
kontrolę o wersje i podatności zależności.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `deno` · danaco-id-0683 · plik `references/projekt-serwer-kompilacja.md`
