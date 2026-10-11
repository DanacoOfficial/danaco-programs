// skill: codeql | danaco-id: danaco-id-0059 | program: codeql | plik: assets/probka/javascript/serwer.js
const express = require('express');
const fs = require('fs');
const path = require('path');
const mysql = require('mysql');
const escapeHtml = require('escape-html');
const serialize = require('node-serialize');

const app = express();
const baza = mysql.createConnection({ host: 'localhost', database: 'sklep' });
const KATALOG_PLIKOW = '/srv/sklep/pliki';

app.get('/produkt', (req, res) => {
  const nazwa = req.query.nazwa;
  baza.query("SELECT * FROM produkty WHERE nazwa = '" + nazwa + "'", (err, wiersze) => res.json(wiersze)); // [V:sqli]
});

app.get('/produkt-bezpieczny', (req, res) => {
  const nazwa = req.query.nazwa;
  baza.query('SELECT * FROM produkty WHERE nazwa = ?', [nazwa], (err, wiersze) => res.json(wiersze)); // [S:sqli]
});

app.get('/plik', (req, res) => {
  const nazwa = req.query.nazwa;
  fs.readFile(path.join(KATALOG_PLIKOW, nazwa), (err, dane) => res.send(dane)); // [V:sciezka]
});

app.get('/plik-bezpieczny', (req, res) => {
  const nazwa = path.basename(String(req.query.nazwa));
  fs.readFile(path.join(KATALOG_PLIKOW, nazwa), (err, dane) => res.send(dane)); // [S:sciezka]
});

app.get('/witaj', (req, res) => {
  const imie = req.query.imie;
  res.send('<h1>Witaj, ' + imie + '</h1>'); // [V:xss]
});

app.get('/witaj-bezpieczny', (req, res) => {
  const imie = req.query.imie;
  res.send('<h1>Witaj, ' + escapeHtml(imie) + '</h1>'); // [S:xss]
});

app.post('/koszyk', express.text(), (req, res) => {
  res.json(serialize.unserialize(req.body)); // [V:deserializacja]
});

app.post('/koszyk-bezpieczny', express.text(), (req, res) => {
  res.json(JSON.parse(req.body)); // [S:deserializacja]
});

app.listen(3000);

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `codeql` · danaco-id-0059 · plik `assets/probka/javascript/serwer.js`
