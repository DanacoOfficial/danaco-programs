// skill: mitosis
// danaco-id: danaco-id-1092
// program: mitosis
// plik: assets/mitosis.config.cjs
module.exports = {
  files: "src/**",
  targets: ["react", "vue", "svelte"],
  options: {
    react: { stateType: "useState", stylesType: "style-tag", typescript: true },
    vue: { api: "composition", typescript: true },
    svelte: { typescript: false },
  },
};

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `mitosis` · danaco-id-1092 · plik `assets/mitosis.config.cjs`
