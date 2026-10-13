// skill: penpot-mcp | danaco-id: danaco-id-0589 | plik: scripts/przegladarka-penpot.js
// Przeglądarka bez okna: wtyczka MCP, plik "gotowe", potem kolejne krok.js (argumenty p, c).
// Użycie: node przegladarka-penpot.js ADRES TEAM FILE PAGE EMAIL HASLO
const { chromium } = require('playwright');
const fs = require('fs');
const [, , adres, team, plik, strona, email, haslo] = process.argv;
const ramkaWtyczki = p => p.frames().find(f => f.url().startsWith('http://localhost:4400'));
(async () => {
  // Domyślna obsługa SIGTERM w Playwright zamyka tylko przeglądarkę, a pętla poniżej trzymałaby proces przy życiu.
  const b = await chromium.launch({ handleSIGTERM: false, handleSIGINT: false });
  const zakoncz = () => b.close().finally(() => process.exit(0));
  process.on('SIGTERM', zakoncz);
  process.on('SIGINT', zakoncz);
  const c = await b.newContext({ viewport: { width: 1600, height: 900 } });
  const p = await c.newPage();
  p.on('console', m => fs.appendFileSync('przegladarka.log', `${m.type()} ${m.text().slice(0, 200)}\n`));
  await p.goto(`${adres}/#/auth/login`);
  await p.fill('input[type=email], input[name=email]', email);
  await p.fill('input[type=password]', haslo);
  await p.keyboard.press('Enter');
  await p.waitForTimeout(4000);
  await p.goto(`${adres}/#/workspace?team-id=${team}&file-id=${plik}&page-id=${strona}`);
  await p.waitForTimeout(10000);
  await p.keyboard.press('Control+Alt+p');
  await p.waitForSelector('input[placeholder*="plugin URL"]');
  await p.fill('input[placeholder*="plugin URL"]', 'http://localhost:4400/manifest.json');
  await p.click('text=INSTALL');
  await p.click('text=ALLOW');
  await p.click('text=OPEN');
  await p.waitForTimeout(3000);
  await ramkaWtyczki(p).click('text=CONNECT MCP SERVER');
  await p.waitForTimeout(3000);
  fs.writeFileSync('gotowe', await ramkaWtyczki(p).locator('body').innerText());
  const AF = Object.getPrototypeOf(async function () {}).constructor;
  for (;;) {
    await new Promise(r => setTimeout(r, 500));
    if (!fs.existsSync('krok.js')) continue;
    const kod = fs.readFileSync('krok.js', 'utf8'); fs.unlinkSync('krok.js');
    let w; try { w = String(await new AF('p', 'c', kod)(p, c)); } catch (e) { w = `BLAD ${e.message}`; }
    fs.writeFileSync('krok.wynik', w);
  }
})().catch(e => { fs.writeFileSync('blad', String(e)); process.exit(1); });

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `penpot-mcp` · danaco-id-0589 · plik `scripts/przegladarka-penpot.js`
