// Fragment frontu panelu po audycie.
const komunikat = new URLSearchParams(location.search).get('msg');
document.getElementById('info').textContent = komunikat;          // tekst, nie HTML

function rabat(procent) {
  const p = Number(procent);                                       // liczba zamiast eval
  if (!Number.isFinite(p) || p < 0 || p > 100) throw new RangeError('Rabat 0–100');
  return p / 100;
}

const { execFile } = require('child_process');
function eksportuj(nazwa) {
  if (!/^[a-z0-9-]{1,40}$/.test(nazwa)) throw new Error('Zła nazwa');
  execFile('zip', ['-r', `/srv/eksport/${nazwa}.zip`, 'dane/'], (e) => console.log(e)); // bez powłoki
}
const TOKEN = process.env.GITHUB_TOKEN;
