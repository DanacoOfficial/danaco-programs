// skill: svgo
// danaco-id: danaco-id-0613
// program: svgo
// plik: assets/svgo-logo.config.mjs
// Konfiguracja svgo dla gotowego logo: zostają viewBox, id warstw (znak, napis) i osobne ścieżki,
// liczby z trzema miejscami po przecinku, więc krzywe nie zmieniają kształtu.
// Użycie: svgo logo.svg -o logo.min.svg --config "$SKILL_DIR/assets/svgo-logo.config.mjs"
export default {
  multipass: true,
  floatPrecision: 3,
  plugins: [
    {
      name: "preset-default",
      params: { overrides: { cleanupIds: false, mergePaths: false, collapseGroups: false } },
    },
  ],
};

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `svgo` · danaco-id-0613 · plik `assets/svgo-logo.config.mjs`
