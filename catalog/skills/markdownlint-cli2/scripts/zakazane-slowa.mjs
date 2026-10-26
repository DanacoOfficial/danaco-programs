// skill: markdownlint-cli2
// danaco-id: danaco-id-0781
// program: markdownlint-cli2
// plik: scripts/zakazane-slowa.mjs
// Własna reguła markdownlint: zgłasza słowa z listy ZAKAZANE (np. urzędowe zwroty, wycofane nazwy produktów).
// Podłączenie: "customRules": ["ścieżka/zakazane-slowa.mjs"] w .markdownlint-cli2.jsonc.
const ZAKAZANE = [/\bniniejszym\b/gi, /w dniu dzisiejszym/gi];

export default {
  names: ["DANACO001", "zakazane-slowa"],
  description: "Zakazane słowa w dokumentacji",
  tags: ["danaco"],
  parser: "none",
  function: (params, onError) => {
    params.lines.forEach((linia, i) => {
      for (const wzorzec of ZAKAZANE) {
        for (const m of linia.matchAll(wzorzec)) {
          onError({ lineNumber: i + 1, detail: `Słowo „${m[0]}”`, range: [m.index + 1, m[0].length] });
        }
      }
    });
  }
};
// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `markdownlint-cli2` · danaco-id-0781 · plik `scripts/zakazane-slowa.mjs`
