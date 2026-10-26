// skill: terrazzo
// danaco-id: danaco-id-0615
// program: terrazzo
// plik: assets/terrazzo.config.mjs
// Wzór konfiguracji: zmienne CSS z trybem ciemnym, moduł JS z typami i reguły jakości (nazewnictwo, kontrast AA).
// Wtyczki ładowane ze ścieżki z TERRAZZO_WTYCZKI (ustawia nakładka), więc projekt nie potrzebuje node_modules.
const W = process.env.TERRAZZO_WTYCZKI;
const { defineConfig } = await import(/* @vite-ignore */ `${W}/cli/dist/index.js`);
const css = (await import(/* @vite-ignore */ `${W}/plugin-css/dist/index.js`)).default;
const js = (await import(/* @vite-ignore */ `${W}/plugin-js/dist/index.js`)).default;

export default defineConfig({
  tokens: ["./tokens.json"],
  outDir: "./dist/",
  plugins: [
    css({
      filename: "tokens.css",
      modeSelectors: [{ mode: "ciemny", selectors: ["@media (prefers-color-scheme: dark)", "[data-theme=\"dark\"]"] }],
    }),
    js(),
  ],
  lint: {
    rules: {
      "core/consistent-naming": ["error", { format: "kebab-case" }],
      "a11y/min-contrast": ["error", { level: "AA", pairs: [{ foreground: "color.tekst", background: "color.tlo" }] }],
    },
  },
});

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `terrazzo` · danaco-id-0615 · plik `assets/terrazzo.config.mjs`
