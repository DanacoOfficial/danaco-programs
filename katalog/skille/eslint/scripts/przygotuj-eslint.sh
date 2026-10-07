#!/usr/bin/env bash
# Przygotowuje ESLint w projekcie: wykrywa JS/TS/React/Node/przeglądarkę, instaluje lokalnie eslint
# (wersja = globalna 10.x), @eslint/js, globals, a dla TS – typescript-eslint i typescript, dla React –
# eslint-plugin-react-hooks i eslint-plugin-jsx-a11y; zapisuje eslint.config.mjs, jeśli go nie ma.
# Użycie: przygotuj-eslint.sh KATALOG [--typy] [--bez-instalacji]
#   --typy: konfiguracja z regułami świadomymi typów (recommendedTypeChecked + projectService) – wolniej, łapie więcej.
set -euo pipefail
KAT="${1:?podaj katalog projektu}"; shift
TYPY=0; INST=1
for a in "$@"; do case "$a" in --typy) TYPY=1;; --bez-instalacji) INST=0;; esac; done
cd "$KAT"
WERSJA="$(eslint --version | tr -d v)"
ma() { find . \( -name node_modules -o -name dist -o -name .git \) -prune -o -type f \( "$@" \) -print -quit | grep -q .; }
TS=0; REACT=0
ma -name '*.ts' -o -name '*.tsx' && TS=1
{ ma -name '*.jsx' -o -name '*.tsx' || grep -qs '"react"' package.json; } && REACT=1
[ -f package.json ] || printf '{"name":"projekt","private":true,"type":"module"}\n' > package.json
PAK=("eslint@$WERSJA" "@eslint/js@^${WERSJA%%.*}" globals)   # @eslint/js ma własną numerację (10.0.x)
[ "$TS" = 1 ] && PAK+=(typescript-eslint typescript)
[ "$REACT" = 1 ] && PAK+=(eslint-plugin-react-hooks eslint-plugin-jsx-a11y)
# eslint-plugin-jsx-a11y 6.10 deklaruje peer eslint ≤ 9 – pod ESLint 10 działa, ale npm odrzuca (ERESOLVE)
NPMOPT=(--no-audit --no-fund --loglevel=error); [ "$REACT" = 1 ] && NPMOPT+=(--legacy-peer-deps)
[ "$INST" = 1 ] && npm install -D "${NPMOPT[@]}" "${PAK[@]}" >/dev/null
if ! ls eslint.config.* >/dev/null 2>&1; then
  {
    echo "// eslint.config.mjs – wygenerowane przez przygotuj-eslint.sh (JS$([ $TS = 1 ] && echo '+TS')$([ $REACT = 1 ] && echo '+React')$([ $TYPY = 1 ] && echo ', reguły z typami'))"
    echo 'import js from "@eslint/js";'
    echo 'import globals from "globals";'
    [ "$TS" = 1 ] && echo 'import tseslint from "typescript-eslint";'
    [ "$REACT" = 1 ] && { echo 'import reactHooks from "eslint-plugin-react-hooks";'; echo 'import jsxA11y from "eslint-plugin-jsx-a11y";'; }
    echo ''
    echo 'export default ['
    echo '  { ignores: ["dist/**", "build/**", "coverage/**", "**/*.min.js", "wyniki/**"] },'
    # pliki .jsx/.tsx są lintowane TYLKO, gdy któryś obiekt konfiguracji ma pasujące `files`
    # (inaczej: „File ignored because no matching configuration was supplied” i kod 0)
    echo '  { files: ["**/*.{js,mjs,cjs,jsx}"], languageOptions: { parserOptions: { ecmaFeatures: { jsx: true } } } },'
    echo '  js.configs.recommended,'
    if [ "$TS" = 1 ]; then
      if [ "$TYPY" = 1 ]; then
        echo '  ...tseslint.configs.recommendedTypeChecked,'
        echo '  { languageOptions: { parserOptions: { projectService: true, tsconfigRootDir: import.meta.dirname } } },'
        echo '  { files: ["**/*.js", "**/*.mjs", "**/*.cjs"], ...tseslint.configs.disableTypeChecked },'
      else
        echo '  ...tseslint.configs.recommended,'
      fi
    fi
    if [ "$REACT" = 1 ]; then
      echo '  { plugins: { "react-hooks": reactHooks }, rules: reactHooks.configs.recommended.rules },'
      echo '  jsxA11y.flatConfigs.recommended,'
    fi
    echo '  {'
    echo '    languageOptions: { ecmaVersion: "latest", sourceType: "module", globals: { ...globals.browser, ...globals.node } },'
    echo '    linterOptions: { reportUnusedDisableDirectives: "error" },'
    echo '    rules: {'
    echo '      eqeqeq: ["error", "smart"],'
    echo '      "no-eval": "error", "no-implied-eval": "error", "no-new-func": "error",'
    echo '      "prefer-const": "error", "no-var": "error",'
    echo '      "no-console": ["warn", { allow: ["warn", "error"] }],'
    echo '    },'
    echo '  },'
    echo '];'
  } > eslint.config.mjs
  echo "zapisano eslint.config.mjs"
fi
echo "gotowe: TS=$TS React=$REACT typy=$TYPY; uruchamiaj: npx eslint . (lokalny eslint $(node -p "require('./node_modules/eslint/package.json').version" 2>/dev/null || echo '?'))"
