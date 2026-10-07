const { contextBridge, ipcRenderer } = require('electron');
contextBridge.exposeInMainWorld('danaco', {
  wersjaAplikacji: () => ipcRenderer.invoke('wersja-aplikacji')
});
