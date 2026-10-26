// skill: electron
// danaco-id: danaco-id-0698
// program: electron
// plik: assets/most-ipc/main.js
const { app, BrowserWindow, ipcMain } = require('electron');
const path = require('path');

ipcMain.handle('wersja-aplikacji', (zdarzenie) => {
  if (!zdarzenie.senderFrame.url.startsWith('file://')) throw new Error('obcy nadawca');
  return app.getVersion();
});

app.whenReady().then(async () => {
  try {
    const okno = new BrowserWindow({
      width: 400, height: 200, show: false,
      webPreferences: {
        preload: path.join(__dirname, 'preload.js'),
        contextIsolation: true, nodeIntegration: false, sandbox: true,
      },
    });
    okno.webContents.setWindowOpenHandler(() => ({ action: 'deny' }));
    okno.webContents.on('will-navigate', (e) => e.preventDefault());
    await okno.loadFile(path.join(__dirname, 'index.html'));
    const tekst = await okno.webContents.executeJavaScript(
      'new Promise(r => { const t = () => document.getElementById("w").dataset.gotowe ? r(document.getElementById("w").textContent) : setTimeout(t, 50); t(); })');
    const require_w_stronie = await okno.webContents.executeJavaScript('typeof require');
    console.log(`DOM: ${tekst}; require w stronie: ${require_w_stronie}`);
    app.exit(0);
  } catch (e) {
    console.error('BLAD', e.message);
    app.exit(1);
  }
});
// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `electron` · danaco-id-0698 · plik `assets/most-ipc/main.js`
