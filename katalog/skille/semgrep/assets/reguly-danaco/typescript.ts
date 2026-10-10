// skill: semgrep · danaco-id: danaco-id-0086 · program: semgrep · plik: assets/reguly-danaco/typescript.ts
import express from "express";
const app = express();

// ruleid: danaco-ts-sekret-w-kodzie
const SEKRET_JWT = "klucz-podpisu-tokenow-2026";
// ok: danaco-ts-sekret-w-kodzie
const SEKRET_ODCZYTANY = process.env.SEKRET_JWT;
// ok: danaco-ts-sekret-w-kodzie
const NAZWA_ZMIENNEJ_TOKEN = "krotki";

app.get("/pobierz", async (req, res) => {
  const adres = String(req.query.url);
  // ruleid: danaco-ts-ssrf
  const a = await fetch(adres);
  // ok: danaco-ts-ssrf
  const b = await fetch("https://api.example.pl/kursy");
  res.send([a, b]);
});

app.get("/wyjscie", (req, res) => {
  // ruleid: danaco-ts-przekierowanie
  res.redirect(String(req.query.dalej));
  // ok: danaco-ts-przekierowanie
  res.redirect("/panel");
});

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `semgrep` · danaco-id-0086 · plik `assets/reguly-danaco/typescript.ts`
