document.addEventListener('mouseup', () => {
  const t = window.getSelection().toString();
  if (t) { const d = document.createElement('div'); d.textContent = t; document.body.append(d); chrome.runtime.sendMessage({tekst: t}); }
});
