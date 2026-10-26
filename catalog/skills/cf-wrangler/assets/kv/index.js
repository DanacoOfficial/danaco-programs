// skill: cf-wrangler
// danaco-id: danaco-id-0256
// program: cf-wrangler
// plik: assets/kv/index.js
// Worker do próby powiązań: zapisuje i czyta wartość z KV, zwraca tryb ze zmiennej tekstowej.
export default {
  async fetch(zadanie, env) {
    await env.MAGAZYN.put("klucz", "wartosc-kv");
    return Response.json({ tryb: env.TRYB, kv: await env.MAGAZYN.get("klucz") });
  },
};
// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `cf-wrangler` · danaco-id-0256 · plik `assets/kv/index.js`
