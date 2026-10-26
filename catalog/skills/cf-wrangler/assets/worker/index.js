// skill: cf-wrangler
// danaco-id: danaco-id-0256
// program: cf-wrangler
// plik: assets/worker/index.js
// Worker wzorcowy: odpowiada JSON-em ze ścieżką i trybem, żeby było widać, że żądanie przeszło przez kod.
export default {
  async fetch(zadanie, env) {
    const adres = new URL(zadanie.url);
    return Response.json({ sciezka: adres.pathname, tryb: env.TRYB ?? "brak", ok: "worker-dziala" });
  },
};
// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `cf-wrangler` · danaco-id-0256 · plik `assets/worker/index.js`
