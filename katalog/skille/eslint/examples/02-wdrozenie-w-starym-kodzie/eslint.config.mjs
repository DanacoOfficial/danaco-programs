import js from "@eslint/js";
import globals from "globals";
export default [
  { ignores: ["dist/**"] },
  js.configs.recommended,
  {
    // tylko stary kod CommonJS – bez `files` ten blok objąłby też eslint.config.mjs
    // („Parsing error: 'import' and 'export' may appear only with 'sourceType: module'”)
    files: ["src/**/*.js"],
    languageOptions: { ecmaVersion: "latest", sourceType: "commonjs", globals: { ...globals.node } },
  },
  {
    linterOptions: { reportUnusedDisableDirectives: "error" },
    rules: {
      eqeqeq: ["error", "smart"], "no-var": "error", "prefer-const": "error",
      "no-eval": "error", "no-console": ["warn", { allow: ["warn", "error"] }],
    },
  },
];
