// skill: playwright
// danaco-id: danaco-id-1046
// program: playwright
// plik: assets/sklep/app/serwer.mjs
// Mini sklep do przykładu E2E: statyczny index.html + dwa endpointy API.
// Uruchomienie: PORT=19001 node serwer.mjs   (nasłuch tylko 127.0.0.1)
import http from 'node:http';
import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';

const dir = dirname(fileURLToPath(import.meta.url));
const port = Number(process.env.PORT || 19001);
const produkty = [
  { id: 1, nazwa: 'Kubek Danaco', cena: 39.0 },
  { id: 2, nazwa: 'Notes A5', cena: 24.5 },
];

http.createServer((req, res) => {
  if (req.url === '/api/produkty') {
    // celowe opóźnienie – symuluje wolne API, test nie może zakładać natychmiastowej odpowiedzi
    setTimeout(() => {
      res.writeHead(200, { 'content-type': 'application/json' });
      res.end(JSON.stringify(produkty));
    }, 300);
    return;
  }
  if (req.url === '/api/zamowienie' && req.method === 'POST') {
    let body = '';
    req.on('data', (c) => (body += c));
    req.on('end', () => {
      const z = JSON.parse(body || '{}');
      if (!/^[^@\s]+@[^@\s]+\.[a-z]{2,}$/i.test(z.email || '')) {
        res.writeHead(422, { 'content-type': 'application/json' });
        return res.end(JSON.stringify({ blad: 'Niepoprawny adres e-mail' }));
      }
      res.writeHead(201, { 'content-type': 'application/json' });
      res.end(JSON.stringify({ numer: 'ZAM-' + (1000 + z.produkt) }));
    });
    return;
  }
  res.writeHead(200, { 'content-type': 'text/html; charset=utf-8' });
  res.end(readFileSync(join(dir, 'index.html')));
}).listen(port, '127.0.0.1', () => console.log(`sklep: http://127.0.0.1:${port}/`));

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `playwright` · danaco-id-1046 · plik `assets/sklep/app/serwer.mjs`
