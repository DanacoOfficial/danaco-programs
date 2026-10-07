const http = require('http');
const crypto = require('crypto');
http.createServer((req, res) => {
  // „podpis” odpowiedzi: 2000 rund sha256 synchronicznie – blokuje pętlę zdarzeń
  let h = req.url;
  for (let i = 0; i < 2000; i++) h = crypto.createHash('sha256').update(h).digest('hex');
  res.end(h);
}).listen(19052, '127.0.0.1');
process.on('SIGINT', () => process.exit(0));   // wyjście → zapis profilu --cpu-prof
