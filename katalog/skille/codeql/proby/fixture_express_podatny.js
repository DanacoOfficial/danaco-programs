const express = require('express');
const { exec } = require('child_process');
const app = express();

app.get('/uruchom', (req, res) => {
  const nazwaPliku = req.query.plik;
  exec('cat ' + nazwaPliku, (err, stdout) => {
    res.send(stdout);
  });
});
