// skill: quicktype
// danaco-id: danaco-id-0843
// program: quicktype
// plik: scripts/pomiar-odrzucen.mjs
// Sprawdza, ile świeżych odpowiedzi API odrzuca konwerter wygenerowany przez quicktype dla TypeScript.
// Użycie: node pomiar-odrzucen.mjs PLIK_GENEROWANY.ts TYP KATALOG_ODPOWIEDZI
// Wynik: jedna linia JSON {ok, odrzucone, powody}; kod wyjścia 1, gdy cokolwiek odrzucono.
import { readdirSync, readFileSync } from "node:fs";
import { resolve } from "node:path";
import { pathToFileURL } from "node:url";

const [, , plik, typ, katalog] = process.argv;
if (!plik || !typ || !katalog) {
  console.error("użycie: node pomiar-odrzucen.mjs PLIK_GENEROWANY.ts TYP KATALOG_ODPOWIEDZI");
  process.exit(2);
}
const { Convert } = await import(pathToFileURL(resolve(plik)).href);
const konwerter = Convert[`to${typ}`];
if (typeof konwerter !== "function") {
  console.error(`brak Convert.to${typ} w ${plik}`);
  process.exit(2);
}
let poprawne = 0;
let odrzucone = 0;
const powody = {};
for (const nazwa of readdirSync(katalog).filter((f) => f.endsWith(".json")).sort()) {
  try {
    konwerter(readFileSync(`${katalog}/${nazwa}`, "utf8"));
    poprawne += 1;
  } catch (blad) {
    odrzucone += 1;
    const powod = String(blad.message).split("\n")[0].replace(/but got .*/, "").slice(0, 100);
    powody[powod] = (powody[powod] ?? 0) + 1;
  }
}
console.log(JSON.stringify({ ok: poprawne, odrzucone, powody }));
process.exit(odrzucone > 0 ? 1 : 0);

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `quicktype` · danaco-id-0843 · plik `scripts/pomiar-odrzucen.mjs`
