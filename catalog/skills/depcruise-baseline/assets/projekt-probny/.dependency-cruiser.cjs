/* skill: depcruise-baseline | danaco-id: danaco-id-0685 | program: depcruise-baseline | plik: assets/projekt-probny/.dependency-cruiser.cjs */
module.exports = {
  forbidden: [
    {
      name: "ui-nie-do-danych",
      comment: "Warstwa UI korzysta z domeny, nie z warstwy danych bezpośrednio.",
      severity: "error",
      from: { path: "^src/ui" },
      to: { path: "^src/dane" },
    },
    {
      name: "no-circular",
      comment: "Cykle utrudniają testy i powodują błędy inicjalizacji modułów.",
      severity: "error",
      from: {},
      to: { circular: true },
    },
    {
      name: "no-orphans",
      comment: "Plik bez importów i bez importujących jest prawdopodobnie martwy.",
      severity: "warn",
      from: { orphan: true },
      to: {},
    },
  ],
  options: {
    doNotFollow: { path: "node_modules" },
  },
};

/* © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone. Skill depcruise-baseline · danaco-id-0685 · plik assets/projekt-probny/.dependency-cruiser.cjs */
