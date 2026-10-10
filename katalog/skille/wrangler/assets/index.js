// skill: wrangler
// danaco-id: danaco-id-0367
// program: wrangler
// plik: assets/index.js
// Worker przed plikami statycznymi: własne API i nagłówki bezpieczeństwa dla każdej odpowiedzi.
export default {
  async fetch(req, env) {
    const url = new URL(req.url);
    if (url.pathname === "/api/czas") return Response.json({ ok: true });
    const odp = await env.ASSETS.fetch(req);
    const h = new Headers(odp.headers);
    h.set("Strict-Transport-Security", "max-age=31536000");
    h.set("X-Content-Type-Options", "nosniff");
    return new Response(odp.body, { status: odp.status, headers: h });
  }
};
// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `wrangler` · danaco-id-0367 · plik `assets/index.js`
