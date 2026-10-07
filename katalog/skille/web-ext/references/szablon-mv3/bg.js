chrome.runtime.onMessage.addListener((m) => { chrome.storage.local.set({ostatnia: m.tekst}); });
setTimeout(() => console.log('start'), 10);
