// skill: electron
// danaco-id: danaco-id-0698
// program: electron
// plik: assets/most-ipc/preload.js
const { contextBridge, ipcRenderer } = require('electron');

contextBridge.exposeInMainWorld('danaco', {
  wersjaAplikacji: () => ipcRenderer.invoke('wersja-aplikacji'),
});
// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `electron` · danaco-id-0698 · plik `assets/most-ipc/preload.js`
