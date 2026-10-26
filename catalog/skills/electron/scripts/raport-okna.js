// skill: electron
// danaco-id: danaco-id-0698
// program: electron
// plik: scripts/raport-okna.js
const { app, BrowserWindow } = require('electron');
const fs = require('fs');
const path = require('path');

const start = process.argv.findIndex(a => a.endsWith('raport-okna.js'));
const [wejscie, zrzut, pdf, szer = '800', wys = '600'] = process.argv.slice(start + 1);
const UZYCIE = 'użycie: xvfb-run -a electron raport-okna.js WEJSCIE.html|URL ZRZUT.png RAPORT.pdf [SZEROKOSC WYSOKOSC]';

async function renderuj() {
  const okno = new BrowserWindow({ width: Number(szer), height: Number(wys), show: false, useContentSize: true });
  // capturePage przed pierwszą klatką ukrytego okna kończy się UnknownVizError.
  const gotowe = new Promise(r => okno.once('ready-to-show', r));
  if (/^(https?|file|data):/.test(wejscie)) {
    await okno.loadURL(wejscie);
  } else {
    await okno.loadFile(path.resolve(wejscie));
  }
  await gotowe;
  await okno.webContents.executeJavaScript('document.fonts.ready.then(() => true)');
  const obraz = await okno.webContents.capturePage();
  fs.writeFileSync(zrzut, obraz.toPNG());
  const dokument = await okno.webContents.printToPDF({ printBackground: true, pageSize: 'A4' });
  fs.writeFileSync(pdf, dokument);
  console.log(`zapisano ${zrzut} (${obraz.getSize().width}x${obraz.getSize().height}) i ${pdf}`);
}

app.whenReady().then(async () => {
  if (!wejscie || !zrzut || !pdf) {
    console.error(UZYCIE);
    app.exit(2);
    return;
  }
  try {
    await renderuj();
    app.exit(0);
  } catch (e) {
    console.error('BLAD', e.message);
    app.exit(1);
  }
});
// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `electron` · danaco-id-0698 · plik `scripts/raport-okna.js`
