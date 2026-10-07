const { app, BrowserWindow, ipcMain } = require('electron');
const fs = require('fs');
ipcMain.handle('wersja-aplikacji', () => app.getVersion());

app.whenReady().then(async () => {
  const win = new BrowserWindow({
    width: 400, height: 200, show: false,
    webPreferences: {
      preload: __dirname + '/preload.js',
      contextIsolation: true,
      nodeIntegration: false
    }
  });
  await win.loadFile('index-ipc.html');
  await new Promise(r => setTimeout(r, 300));
  const dom = await win.webContents.executeJavaScript('document.getElementById("w").textContent');
  console.log('DOM po IPC:', dom);
  app.quit();
});
