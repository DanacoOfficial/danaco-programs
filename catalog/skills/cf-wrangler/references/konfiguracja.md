---
skill: cf-wrangler
danaco-id: danaco-id-0256
program: cf-wrangler
plik: references/konfiguracja.md
temat: "Plik cloudflare.config.ts: pola Workera, powiązania env, tryby, wynik budowy, przejście z wrangler.toml"
---

# cloudflare.config.ts dla cf-wrangler

Kiedy czytać ten plik: gdy piszesz albo poprawiasz `cloudflare.config.ts` (błąd `Invalid
cloudflare.config.ts`), dodajesz zmienne, KV lub inne powiązania, przenosisz projekt z
`wrangler.toml` albo czytasz wynik `cf-wrangler build`. Schemat odczytany z Wranglera 4.142.0
(`InputConfigSchema`, `BaseWorkerSchema`) i sprawdzony próbami 10.10.2026.

## Postać pliku

Narzędzie wczytuje plik przez mechanizm ładowania modułów TypeScript w Node.js (wymaga Node.js co
najmniej 22.18, na serwerze jest nowszy). Błąd składni albo nieznane pole przerywa zarówno
uruchomienie lokalne, jak i budowę, zanim powstanie jakikolwiek plik wynikowy.


Plik eksportuje domyślnie obiekt albo funkcję zwracającą obiekt. Import `defineConfig` z `cf/config`
(tak pisze go generator Cloudflare) nie jest wymagany — obiekt bez importu działa.

```ts
export default ({ mode }) => ({
  worker: { name: "sklep", entrypoint: "./src/index.js", compatibilityDate: "2026-09-01" },
});
```

Pola najwyższego poziomu: `worker`, `accountId`, `complianceRegion` (`public`, `fedramp-high`),
`containers`. Schemat jest ścisły: nieznany klucz kończy się `Unrecognized key` i kodem 1
(sprawdzone dla `vars`).

## Pola `worker`

| Pole | Znaczenie | Odpowiednik w `wrangler.toml` |
|---|---|---|
| `name` | nazwa Workera (wymagane) | `name` |
| `entrypoint` | plik startowy | `main` |
| `compatibilityDate` | data zgodności (wymagane) | `compatibility_date` |
| `compatibilityFlags` | np. `["nodejs_compat"]` | `compatibility_flags` |
| `env` | powiązania: zmienne, KV, kolejki, inne Workery | `vars`, `kv_namespaces`, `queues`, `services` |
| `assets` | pliki statyczne | `[assets]` |
| `triggers` | harmonogramy i trasy | `triggers`, `routes` |
| `domains`, `workersDev`, `previewUrls` | adresy publikacji | `routes`, `workers_dev`, `preview_urls` |
| `placement`, `limits`, `observability`, `logpush` | ustawienia wykonania | te same |

## Powiązania w `env`

Każdy wpis to `NAZWA: { type: …, … }`. Typy w 4.142.0: `text` (`value`), `json`, `secret`, `kv` (`id`
opcjonalne lokalnie), `queue`, `worker`, `workflow`, `ai`, `analytics`, `artifacts`, `assets`, `browser`,
`flagship`, `hyperdrive`, `images`, `logfwdr`, `media`, `pipeline`, `stream`, `vectorize`. Część z nich
(np. `ai`, `vectorize`, `browser`) działa tylko zdalnie, czyli z kontem Cloudflare — lokalnie
sprawdzisz `text`, `kv` i inne magazyny symulowane w `.wrangler/state/v3`.

Dziennik `dev.log` wypisuje tabelę powiązań (`env.MAGAZYN  KV Namespace  local`) — pierwsze miejsce
do sprawdzenia, czy konfiguracja została przyjęta.

## Tryby

`cf-wrangler dev --mode staging` i `cf-wrangler build --mode staging` przekazują tryb do funkcji
konfiguracji jako `mode`; bez opcji tryb pochodzi z otoczenia Cloudflare (`CLOUDFLARE_ENV`). Jeden
plik obsługuje wtedy kilka środowisk bez sekcji `[env.*]`.

## Wynik budowy

```
.cloudflare/output/v0/config.json                         {"buildContext":{"isPreview":false}}
.cloudflare/output/v0/workers/default/worker.config.json  nazwa, compatibilityDate, manifest modułów
.cloudflare/output/v0/workers/default/bundle/             kod Workera
.cloudflare/types/index.d.ts                              typy powiązań (regenerowane przy dev)
```

`CLOUDFLARE_PREVIEW_BUILD=true` ustawia `isPreview: true`. Wdrożenie tej paczki robi narzędzie
nadrzędne albo `wrangler` z tokenem — nie `cf-wrangler`.

## Opcjonalny `wrangler.config.ts`

Obok może leżeć `wrangler.config.ts` z ustawieniami budowy (`defineWranglerConfig` z
`wrangler/experimental-config`); gdy go nie ma, Wrangler używa domyślnych.

## Przejście z `wrangler.toml`

1. Przepisz `name`, `main` → `entrypoint`, `compatibility_date` → `compatibilityDate`.
2. `[vars]` → `env: { NAZWA: { type: "text", value: "…" } }`; `kv_namespaces` → `{ type: "kv", id }`.
3. Sekcje `[env.staging]` zastąp funkcją konfiguracji z `mode`.
4. `cf-wrangler build` — kod 0 i poprawny `worker.config.json`; potem `serwer-dev.sh start` i żądanie
   próbne.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `cf-wrangler` · danaco-id-0256 · plik `references/konfiguracja.md`
