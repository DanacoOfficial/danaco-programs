// skill: chrome-debug
// danaco-id: danaco-id-1066
// program: chrome-debug
// plik: scripts/puppeteer-podlacz.cjs
// Podłącza puppeteer-core do działającego Chrome (chrome-debug) i wypisuje tytuł oraz szerokość okna wskazanej strony.
// Użycie: puppeteer-node puppeteer-podlacz.cjs PORT URL
// Chrome zostaje otwarty: skrypt tylko się rozłącza (disconnect), więc przeglądarkę zamyka cdp-chrome.sh stop.
const puppeteer = require("puppeteer-core");

async function main() {
  const [port, adres] = process.argv.slice(2);
  if (!port || !adres) {
    console.error("użycie: puppeteer-podlacz.cjs PORT URL");
    process.exit(2);
  }
  const przegladarka = await puppeteer.connect({ browserURL: `http://127.0.0.1:${port}` });
  try {
    const strona = await przegladarka.newPage();
    const odpowiedz = await strona.goto(adres, { waitUntil: "load" });
    if (!odpowiedz.ok()) throw new Error(`status ${odpowiedz.status()} dla ${adres}`);
    const szerokosc = await strona.$eval("#szerokosc", (element) => element.textContent);
    console.log(`${await strona.title()} | szerokość ${szerokosc}`);
    await strona.close();
  } finally {
    przegladarka.disconnect();
  }
}

main().catch((blad) => {
  console.error(blad.message);
  process.exit(1);
});

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `chrome-debug` · danaco-id-1066 · plik `scripts/puppeteer-podlacz.cjs`
