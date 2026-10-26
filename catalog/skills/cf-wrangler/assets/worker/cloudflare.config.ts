// skill: cf-wrangler
// danaco-id: danaco-id-0256
// program: cf-wrangler
// plik: assets/worker/cloudflare.config.ts
// Konfiguracja Workera w nowym formacie (wymagana przez cf-wrangler). Import „cf/config” nie jest potrzebny:
// wystarczy obiekt z polem worker.
export default {
  worker: {
    name: "worker-wzorcowy",
    entrypoint: "./index.js",
    compatibilityDate: "2026-09-01",
  },
};
// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `cf-wrangler` · danaco-id-0256 · plik `assets/worker/cloudflare.config.ts`
