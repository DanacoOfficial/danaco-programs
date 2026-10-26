// skill: expo-nowy · danaco-id: danaco-id-1250 · program: expo-nowy · plik: scripts/zrzuty-ekranow.cjs
// Zrzuty ekranów wersji web (expo export --platform web) w szerokości telefonu, jasny i ciemny motyw,
// z pomiarem: przepełnienie poziome, cele dotyku poniżej 44 px, kontrast tekstu WCAG.
// Użycie: NODE_PATH=/danaco-nexus/danaco-programs/code/node/lib/node_modules node zrzuty-ekranow.cjs <dist> <katalog wynikowy> [trasa:nazwa ...]
const http = require('http');
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');

const [dist, wyjscie, ...trasyArg] = process.argv.slice(2);
if (!dist || !wyjscie) {
  console.error('użycie: zrzuty-ekranow.cjs <dist> <katalog wynikowy> [trasa:nazwa ...]');
  process.exit(2);
}
const trasy = (trasyArg.length ? trasyArg : ['/:lista', '/nowe:formularz', '/zamowienie/1:szczegoly']).map((t) => {
  const i = t.lastIndexOf(':');
  return { url: t.slice(0, i), nazwa: t.slice(i + 1) };
});
const TYPY = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.png': 'image/png', '.json': 'application/json', '.ico': 'image/x-icon', '.ttf': 'font/ttf', '.map': 'application/json' };

const serwer = http.createServer((zadanie, odpowiedz) => {
  const sciezka = path.join(dist, decodeURIComponent(zadanie.url.split('?')[0]));
  const plik = fs.existsSync(sciezka) && fs.statSync(sciezka).isFile() ? sciezka : path.join(dist, 'index.html');
  odpowiedz.writeHead(200, { 'content-type': TYPY[path.extname(plik)] || 'application/octet-stream' });
  fs.createReadStream(plik).pipe(odpowiedz);
});

function pomiar() {
  const jasnosc = (r, g, b) => {
    const f = (c) => ((c /= 255) <= 0.03928 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4);
    return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b);
  };
  const rgba = (s) => (s.match(/[\d.]+/g) || [0, 0, 0, 0]).map(Number);
  const tlo = (el) => {
    const r = el.getBoundingClientRect();
    const warstwy = document.elementsFromPoint(r.left + r.width / 2, r.top + r.height / 2);
    for (const e of warstwy) {
      const [R, G, B, a = 1] = rgba(getComputedStyle(e).backgroundColor);
      if (a > 0.95) return [R, G, B];
    }
    return [255, 255, 255];
  };
  const kontrast = (a, b) => {
    const [l1, l2] = [jasnosc(...a), jasnosc(...b)].sort((x, y) => y - x);
    return (l1 + 0.05) / (l2 + 0.05);
  };
  const wynik = { przepelnienie: document.documentElement.scrollWidth - window.innerWidth, maleCele: [], slabyKontrast: [] };
  document.querySelectorAll('a,button,input,textarea,[role=button],[role=link],[role=radio],[role=tab]').forEach((el) => {
    const r = el.getBoundingClientRect();
    if (r.width && r.height && (r.height < 44 || r.width < 44)) {
      wynik.maleCele.push(`${(el.getAttribute('aria-label') || el.textContent || el.tagName).trim().slice(0, 30)} ${Math.round(r.width)}x${Math.round(r.height)}`);
    }
  });
  const widziane = new Set();
  document.querySelectorAll('*').forEach((el) => {
    const wlasny = [...el.childNodes].some((n) => n.nodeType === 3 && n.textContent.trim());
    if (!wlasny) return;
    const niewidoczny = (e) => {
      for (let x = e; x; x = x.parentElement) {
        const c = getComputedStyle(x);
        if (c.opacity === '0' || c.visibility === 'hidden' || c.display === 'none') return true;
      }
      return false;
    };
    if (['NOSCRIPT', 'SCRIPT', 'STYLE', 'TITLE'].includes(el.tagName) || niewidoczny(el)) return;
    const st = getComputedStyle(el);
    const [r, g, b, a = 1] = rgba(st.color);
    const t = tlo(el);
    const k = kontrast([r * a + t[0] * (1 - a), g * a + t[1] * (1 - a), b * a + t[2] * (1 - a)], t);
    const duzy = parseFloat(st.fontSize) >= 24 || (parseFloat(st.fontSize) >= 18.66 && Number(st.fontWeight) >= 700);
    const klucz = `${el.textContent.trim().slice(0, 28)}|${k.toFixed(2)}`;
    if (k < (duzy ? 3 : 4.5) && !widziane.has(klucz)) {
      widziane.add(klucz);
      wynik.slabyKontrast.push(`${klucz.split('|')[0]} ${k.toFixed(2)}:1`);
    }
  });
  return wynik;
}

(async () => {
  fs.mkdirSync(wyjscie, { recursive: true });
  await new Promise((ok) => serwer.listen(0, '127.0.0.1', ok));
  const baza = `http://127.0.0.1:${serwer.address().port}`;
  const przegladarka = await chromium.launch();
  let usterki = 0;
  for (const motyw of ['light', 'dark']) {
    const kontekst = await przegladarka.newContext({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2, colorScheme: motyw, locale: 'pl-PL' });
    const strona = await kontekst.newPage();
    for (const t of trasy) {
      await strona.goto(baza + t.url, { waitUntil: 'networkidle' });
      await strona.waitForTimeout(900);
      const plik = path.join(wyjscie, `${t.nazwa}-${motyw}.png`);
      await strona.screenshot({ path: plik });
      const m = await strona.evaluate(pomiar);
      const wiersz = `${t.nazwa} ${motyw}: przepełnienie ${m.przepelnienie}px, małe cele ${m.maleCele.length}, słaby kontrast ${m.slabyKontrast.length}`;
      console.log(wiersz + `  ${plik}`);
      m.maleCele.forEach((c) => console.log(`  cel: ${c}`));
      m.slabyKontrast.forEach((c) => console.log(`  kontrast: ${c}`));
      usterki += (m.przepelnienie > 0 ? 1 : 0) + m.maleCele.length + m.slabyKontrast.length;
    }
    await kontekst.close();
  }
  await przegladarka.close();
  serwer.close();
  console.log(`usterek: ${usterki}`);
  process.exit(usterki ? 1 : 0);
})();
// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `expo-nowy` · danaco-id-1250 · plik `scripts/zrzuty-ekranow.cjs`
