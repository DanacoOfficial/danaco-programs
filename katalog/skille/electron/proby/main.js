const { app, BrowserWindow } = require('electron');
const path = require('path');
const fs = require('fs');

app.whenReady().then(async () => {
  const win = new BrowserWindow({
    width: 800, height: 600, show: false,
    webPreferences: { offscreen: false }
  });
  await win.loadFile('index.html');
  await new Promise(r => setTimeout(r, 200));

  const image = await win.webContents.capturePage();
  fs.writeFileSync('zrzut.png', image.toPNG());
  console.log('zrzut.png zapisany:', fs.statSync('zrzut.png').size, 'bajtow');

  const pdfBuffer = await win.webContents.printToPDF({ printBackground: true });
  fs.writeFileSync('strona.pdf', pdfBuffer);
  console.log('strona.pdf zapisany:', fs.statSync('strona.pdf').size, 'bajtow');

  app.quit();
});

app.on('window-all-closed', () => app.quit());
