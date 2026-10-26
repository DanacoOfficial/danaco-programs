// skill: danaco-web-catalog
// danaco-id: danaco-id-0099
// program: danaco-web-catalog
// plik: scripts/zrzut-strony.cjs
// Użycie: NODE_PATH=/danaco-nexus/danaco-programs/code/node/lib/node_modules node zrzut-strony.cjs ADRES KATALOG_WYNIKOW
// Zrzuty strony pod adresem: desktop.png (1440 px, skala 2, najwyżej 4000 px wysokości) i telefon.png (390 px, skala 3, najwyżej 2500 px).
// Czeka 9 s po załadowaniu, bo wykresy i animacje wejścia kończą się po hydracji.
const { chromium } = require("playwright")
const path = require("path")
const [adres, katalog] = process.argv.slice(2)
;(async () => {
  const przegladarka = await chromium.launch()
  for (const [nazwa, szer, wys, skala] of [["desktop", 1440, 900, 2], ["telefon", 390, 844, 3]]) {
    const kontekst = await przegladarka.newContext({ viewport: { width: szer, height: wys }, deviceScaleFactor: skala })
    const strona = await kontekst.newPage()
    await strona.goto(adres, { waitUntil: "load", timeout: 120000 })
    await strona.waitForTimeout(9000)
    const pelna = await strona.evaluate(() => document.documentElement.scrollHeight)
    const wysokosc = Math.min(pelna, nazwa === "desktop" ? 4000 : 2500)
    await strona.screenshot({ path: path.join(katalog, nazwa + ".png"), clip: { x: 0, y: 0, width: szer, height: wysokosc }, fullPage: true })
    console.log(nazwa, szer, wysokosc)
    await kontekst.close()
  }
  await przegladarka.close()
})().catch((e) => { console.log("błąd", e.message); process.exit(1) })

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `danaco-web-catalog` · danaco-id-0099 · plik `scripts/zrzut-strony.cjs`
