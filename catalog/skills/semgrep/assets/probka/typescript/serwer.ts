// skill: semgrep · danaco-id-0086 · program: semgrep · plik: assets/probka/typescript/serwer.ts
import express from "express";
import { exec, execFile } from "child_process";
import fs from "fs";
import path from "path";
import jwt from "jsonwebtoken";
import { Pool } from "pg";

const app = express();
const baza = new Pool();
const SEKRET_JWT = "klucz-podpisu-tokenow-2026"; // [V:sekret]

app.get("/zamowienie", async (req, res) => {
  const numer = String(req.query.numer);
  const wynik = await baza.query(`SELECT * FROM zamowienia WHERE numer = '${numer}'`); // [V:sqli]
  const bezpieczny = await baza.query("SELECT * FROM zamowienia WHERE numer = $1", [numer]); // [S:sqli]
  res.json([wynik.rows, bezpieczny.rows]);
});

app.get("/ping", (req, res) => {
  const host = String(req.query.host);
  exec("ping -c1 " + host, () => res.send("ok")); // [V:polecenie]
  execFile("ping", ["-c1", host], () => res.send("ok")); // [S:polecenie]
});

app.get("/pobierz", async (req, res) => {
  const adres = String(req.query.url);
  const odpowiedz = await fetch(adres); // [V:ssrf]
  const stala = await fetch("https://api.example.pl/kursy"); // [S:ssrf]
  res.send((await odpowiedz.text()) + (await stala.text()));
});

app.get("/powitanie", (req, res) => {
  res.send("<h1>Witaj " + req.query.imie + "</h1>"); // [V:xss]
  res.send("<h1>Witaj</h1>"); // [S:xss]
});

app.get("/wyjscie", (req, res) => {
  res.redirect(String(req.query.dalej)); // [V:przekierowanie]
  res.redirect("/panel"); // [S:przekierowanie]
});

app.get("/plik", (req, res) => {
  const tresc = fs.readFileSync(path.join("/srv/pliki", String(req.query.nazwa))); // [V:sciezka]
  const stala = fs.readFileSync("/srv/pliki/regulamin.txt"); // [S:sciezka]
  res.send(tresc.toString() + stala.toString());
});

app.get("/oblicz", (req, res) => {
  res.send(String(eval(String(req.query.wyrazenie)))); // [V:eval]
});

app.get("/token", (req, res) => {
  res.send(jwt.sign({ uzytkownik: req.query.u }, SEKRET_JWT)); // [S:sekret]
});

app.get("/losowy", (_req, res) => {
  res.send(String(Math.random())); // [S:losowosc]
});

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `semgrep` · danaco-id-0086 · plik `assets/probka/typescript/serwer.ts`
