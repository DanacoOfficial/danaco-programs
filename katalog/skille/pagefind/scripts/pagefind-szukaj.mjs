// skill: pagefind · danaco-id: danaco-id-1245 · program: pagefind · plik: scripts/pagefind-szukaj.mjs
// Zapytanie do gotowego indeksu Pagefind bez przeglądarki: serwer HTTP na wolnym porcie i moduł pagefind.js w Node.
import http from "node:http";
import { readFile } from "node:fs/promises";
import { join, normalize } from "node:path";

const [katalog, fraza, ...reszta] = process.argv.slice(2);
if (!katalog) {
  console.error("użycie: node pagefind-szukaj.mjs <katalog-witryny> <fraza|-> [filtr=wartość ...]");
  process.exit(2);
}
const filtry = Object.fromEntries(reszta.map((f) => f.split("=")));

const serwer = http.createServer(async (zadanie, odpowiedz) => {
  const sciezka = normalize(decodeURIComponent(zadanie.url.split("?")[0])).replace(/^(\.\.[/\\])+/, "");
  try {
    odpowiedz.end(await readFile(join(katalog, sciezka)));
  } catch {
    odpowiedz.statusCode = 404;
    odpowiedz.end();
  }
});

serwer.listen(0, "127.0.0.1", async () => {
  const baza = `http://127.0.0.1:${serwer.address().port}/pagefind/`;
  try {
    const odp = await fetch(baza + "pagefind.js");
    if (!odp.ok) throw new Error(`brak ${katalog}/pagefind/pagefind.js — najpierw pagefind --site ${katalog}`);
    const kod = await odp.text();
    const pagefind = await import("data:text/javascript;base64," + Buffer.from(kod).toString("base64"));
    await pagefind.options({ basePath: baza });
    const wynik = await pagefind.search(fraza === "-" ? null : fraza, { filters: filtry });
    console.log(`wyniki: ${wynik.results.length}`);
    for (const r of wynik.results) {
      const d = await r.data();
      console.log(`${d.url.replace(/^http:\/\/127\.0\.0\.1:\d+/, "")}\t${d.meta.title ?? ""}\t${d.excerpt.replace(/<[^>]+>/g, "")}`);
    }
  } catch (blad) {
    console.error(`błąd: ${blad.message}`);
    process.exitCode = 1;
  } finally {
    serwer.close();
  }
});

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
