// eslint.config.mjs – wygenerowane przez przygotuj-eslint.sh (JS+TS)
import js from "@eslint/js";
import globals from "globals";
import tseslint from "typescript-eslint";

export default [
  { ignores: ["dist/**", "build/**", "coverage/**", "**/*.min.js", "wyniki/**"] },
  { files: ["**/*.{js,mjs,cjs,jsx}"], languageOptions: { parserOptions: { ecmaFeatures: { jsx: true } } } },
  js.configs.recommended,
  ...tseslint.configs.recommended,
  {
    languageOptions: { ecmaVersion: "latest", sourceType: "module", globals: { ...globals.browser, ...globals.node } },
    linterOptions: { reportUnusedDisableDirectives: "error" },
    rules: {
      eqeqeq: ["error", "smart"],
      "no-eval": "error", "no-implied-eval": "error", "no-new-func": "error",
      "prefer-const": "error", "no-var": "error",
      "no-console": ["warn", { allow: ["warn", "error"] }],
    },
  },
];
