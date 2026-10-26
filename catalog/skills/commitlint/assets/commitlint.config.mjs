// skill: commitlint
// danaco-id: danaco-id-0674
// program: commitlint
// plik: assets/commitlint.config.mjs
// Konfiguracja zespołu: zestaw konwencjonalny z danaco-nexus i opis w trybie rozkazującym po polsku.
const BLEDNE_POCZATKI = /^(dodano|dodałem|poprawiono|naprawiono|zmieniono|usunięto)\b/i;

export default {
  extends: ["/danaco-nexus/danaco-programs/code/narzedzia/node-jakosc/node_modules/@commitlint/config-conventional/lib/index.js"],
  plugins: [{
    rules: {
      "polski-tryb-rozkazujacy": ({ subject }) => [
        !BLEDNE_POCZATKI.test(subject || ""),
        "opis w trybie rozkazującym: „dodaj”, „popraw”, „usuń” (nie „dodano”)"
      ]
    }
  }],
  rules: {
    "subject-case": [0],
    "polski-tryb-rozkazujacy": [2, "always"]
  }
};

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `commitlint` · danaco-id-0674 · plik `assets/commitlint.config.mjs`
