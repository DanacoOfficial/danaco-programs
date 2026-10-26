// skill: cf-wrangler
// danaco-id: danaco-id-0256
// program: cf-wrangler
// plik: assets/kv/cloudflare.config.ts
// Konfiguracja jako funkcja: --mode trafia do pola mode; zmienna tekstowa TRYB i lokalna przestrzeń KV MAGAZYN.
export default ({ mode }) => ({
  worker: {
    name: "proba",
    entrypoint: "./index.js",
    compatibilityDate: "2026-09-01",
    env: {
      TRYB: { type: "text", value: mode ?? "domyslny" },
      MAGAZYN: { type: "kv" },
    },
  },
});
// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `cf-wrangler` · danaco-id-0256 · plik `assets/kv/cloudflare.config.ts`
