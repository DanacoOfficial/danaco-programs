// skill: danaco-web-catalog
// danaco-id: danaco-id-0099
// program: danaco-web-catalog
// plik: scripts/kontrola-witryny.cjs
// Użycie: NODE_PATH=/danaco-nexus/danaco-programs/code/node/lib/node_modules node kontrola-witryny.cjs KATALOG_DIST KATALOG_WYNIKOW [--sciezki /,/menu] [--zakazane "Planora,lorem"] [--szerokosci 375,768,1280] [--tryb light|dark]
// Serwuje zbudowaną witrynę lokalnie, robi zrzuty pełnych stron w kilku szerokościach i mierzy:
// przepełnienie poziome, liczbę h1, obrazy bez alt, najmniejszy krój, cele dotyku, kontrast tekstu, zakazane napisy, atrybut lang.
// Tryb ciemny ustawia klucz localStorage "danaco-mode", którego używa przełącznik motywu Kitu.
// Kod wyjścia 1, gdy którykolwiek błąd jest większy od zera.
const { chromium } = require("playwright")
const http = require("http")
const fs = require("fs")
const path = require("path")

const [dist, wyjscie, ...reszta] = process.argv.slice(2)
const opcja = (nazwa, domyslna) => {
  const i = reszta.indexOf(nazwa)
  return i >= 0 ? reszta[i + 1] : domyslna
}
const sciezki = opcja("--sciezki", "/").split(",")
const zakazane = opcja("--zakazane", "").split(",").filter(Boolean)
const tryb = opcja("--tryb", "light")
const szerokosci = opcja("--szerokosci", "375,768,1280").split(",").map(Number)
const TYPY = { ".html": "text/html; charset=utf-8", ".css": "text/css", ".js": "text/javascript", ".mjs": "text/javascript", ".svg": "image/svg+xml", ".woff2": "font/woff2", ".json": "application/json", ".png": "image/png", ".jpg": "image/jpeg", ".webp": "image/webp", ".avif": "image/avif", ".ico": "image/x-icon" }

function serwer() {
  return http.createServer((zadanie, odpowiedz) => {
    let sciezka = decodeURIComponent(zadanie.url.split("?")[0])
    let plik = path.join(dist, sciezka)
    if (fs.existsSync(plik) && fs.statSync(plik).isDirectory()) plik = path.join(plik, "index.html")
    if (!fs.existsSync(plik) && fs.existsSync(plik + ".html")) plik += ".html"
    if (!fs.existsSync(plik)) { odpowiedz.writeHead(404); return odpowiedz.end("brak") }
    odpowiedz.writeHead(200, { "content-type": TYPY[path.extname(plik)] || "application/octet-stream" })
    fs.createReadStream(plik).pipe(odpowiedz)
  })
}

const pomiar = (zakazaneNapisy) => {
  const luminancja = ([r, g, b]) => {
    const f = (c) => { c /= 255; return c <= 0.03928 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4 }
    return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b)
  }
  const parsuj = (s) => { const m = s.match(/rgba?\(([^)]+)\)/); if (!m) return null; const p = m[1].split(/[ ,\/]+/).filter(Boolean).map(Number); return { r: p[0], g: p[1], b: p[2], a: p.length > 3 ? p[3] : 1 } }
  const tlo = (el) => {
    let kolor = { r: 255, g: 255, b: 255 }
    const lancuch = []
    for (let e = el; e; e = e.parentElement) lancuch.push(e)
    for (const e of lancuch) {
      const st = getComputedStyle(e)
      if (st.backgroundImage !== "none") return null
      const c = parsuj(st.backgroundColor)
      if (c && c.a > 0) {
        if (c.a >= 0.99) return c
        kolor = { r: c.r * c.a + kolor.r * (1 - c.a), g: c.g * c.a + kolor.g * (1 - c.a), b: c.b * c.a + kolor.b * (1 - c.a) }
      }
    }
    return kolor
  }
  const widoczny = (el) => { const r = el.getBoundingClientRect(); const st = getComputedStyle(el); return r.width > 0 && r.height > 0 && st.visibility !== "hidden" && st.display !== "none" && Number(st.opacity) > 0.05 }
  const wynik = { przepelnienie: document.documentElement.scrollWidth > window.innerWidth + 1, h1: document.querySelectorAll("h1").length, lang: document.documentElement.lang || "", obrazyBezAlt: 0, najmniejszyKrój: 99, celeDotyku: 0, kontrast: [], zakazane: [] }
  document.querySelectorAll("img").forEach((i) => { if (!i.hasAttribute("alt")) wynik.obrazyBezAlt++ })
  const przejscie = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT)
  const widziane = new Set()
  while (przejscie.nextNode()) {
    const w = przejscie.currentNode
    const tekst = w.textContent.trim()
    const el = w.parentElement
    if (!tekst || !el || widziane.has(el) || ["SCRIPT", "STYLE", "NOSCRIPT"].includes(el.tagName) || !widoczny(el)) continue
    widziane.add(el)
    const st = getComputedStyle(el)
    const rozmiar = parseFloat(st.fontSize)
    if (rozmiar < wynik.najmniejszyKrój) wynik.najmniejszyKrój = rozmiar
    const fg = parsuj(st.color)
    const bg = tlo(el)
    if (fg && bg) {
      const a = fg.a ?? 1
      const kolor = [fg.r * a + bg.r * (1 - a), fg.g * a + bg.g * (1 - a), fg.b * a + bg.b * (1 - a)]
      const l1 = luminancja(kolor), l2 = luminancja([bg.r, bg.g, bg.b])
      const wsp = (Math.max(l1, l2) + 0.05) / (Math.min(l1, l2) + 0.05)
      const duzy = rozmiar >= 24 || (rozmiar >= 18.66 && Number(st.fontWeight) >= 700)
      if (wsp < (duzy ? 3 : 4.5)) wynik.kontrast.push({ tekst: tekst.slice(0, 40), wsp: Math.round(wsp * 100) / 100 })
    }
    const maly = zakazaneNapisy.find((z) => tekst.toLowerCase().includes(z.toLowerCase()))
    if (maly) wynik.zakazane.push(maly)
  }
  document.querySelectorAll("a, button").forEach((e) => {
    if (!widoczny(e) || e.closest("p, li > span")) return
    const r = e.getBoundingClientRect()
    if (r.height < 40 && r.width < 40) wynik.celeDotyku++
  })
  return wynik
}

;(async () => {
  fs.mkdirSync(wyjscie, { recursive: true })
  const s = serwer()
  await new Promise((r) => s.listen(0, "127.0.0.1", r))
  const port = s.address().port
  const przegladarka = await chromium.launch()
  let bledy = 0
  const wiersze = []
  for (const sciezka of sciezki) {
    for (const szer of szerokosci) {
      const kontekst = await przegladarka.newContext({ viewport: { width: szer, height: 900 }, deviceScaleFactor: 1, colorScheme: tryb })
      const strona = await kontekst.newPage()
      const konsola = []
      await kontekst.addInitScript((t) => { try { localStorage.setItem("danaco-mode", t) } catch {} }, tryb)
      strona.on("pageerror", (e) => konsola.push(e.message))
      strona.on("requestfailed", (r) => konsola.push("żądanie: " + r.url().slice(-60)))
      await strona.goto(`http://127.0.0.1:${port}${sciezka}`, { waitUntil: "load" })
      await strona.waitForTimeout(600)
      await strona.evaluate(async () => { for (let y = 0; y < document.body.scrollHeight; y += 600) { window.scrollTo(0, y); await new Promise((r) => setTimeout(r, 60)) } window.scrollTo(0, 0) })
      await strona.waitForTimeout(400)
      const m = await strona.evaluate(pomiar, zakazane)
      const nazwa = (sciezka === "/" ? "start" : sciezka.replace(/^\/|\/$/g, "").replace(/\//g, "-")) + "-" + szer + (tryb === "dark" ? "-ciemny" : "") + ".png"
      const wysokosc = await strona.evaluate(() => document.documentElement.scrollHeight)
      await strona.screenshot({ path: path.join(wyjscie, nazwa), clip: { x: 0, y: 0, width: szer, height: Math.min(wysokosc, 7000) }, fullPage: true })
      const usterki = (m.przepelnienie ? 1 : 0) + (m.h1 !== 1 ? 1 : 0) + m.obrazyBezAlt + m.kontrast.length + m.zakazane.length + (m.lang ? 0 : 1) + konsola.length
      bledy += usterki
      wiersze.push(`${sciezka}\t${szer}\tprzepełnienie=${m.przepelnienie ? "TAK" : "nie"}\th1=${m.h1}\talt-brak=${m.obrazyBezAlt}\tkontrast<AA=${m.kontrast.length}\tmin-krój=${m.najmniejszyKrój}px\tcele<40px=${m.celeDotyku}\tzakazane=${m.zakazane.length}\tlang=${m.lang || "BRAK"}\tkonsola=${konsola.length}\t${nazwa}`)
      if (m.kontrast.length) wiersze.push("  najsłabszy kontrast: " + m.kontrast.sort((a, b) => a.wsp - b.wsp).slice(0, 3).map((k) => `${k.wsp}:1 „${k.tekst}”`).join("; "))
      if (m.zakazane.length) wiersze.push("  zakazane napisy: " + [...new Set(m.zakazane)].join(", "))
      if (konsola.length) wiersze.push("  konsola: " + konsola.slice(0, 2).join(" | "))
      await kontekst.close()
    }
  }
  await przegladarka.close()
  s.close()
  console.log(wiersze.join("\n"))
  console.log(`Razem błędów: ${bledy}`)
  process.exit(bledy ? 1 : 0)
})().catch((e) => { console.error("błąd skryptu:", e.message); process.exit(2) })

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `danaco-web-catalog` · danaco-id-0099 · plik `scripts/kontrola-witryny.cjs`
