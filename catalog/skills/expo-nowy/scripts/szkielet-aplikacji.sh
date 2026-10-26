#!/bin/sh
# skill: expo-nowy · danaco-id: danaco-id-1250 · program: expo-nowy · plik: scripts/szkielet-aplikacji.sh
# Zakłada projekt z szablonu expo-nowy, dokłada expo-router, jest-expo i RNTL w wersjach SDK
# (wymaga sieci npm), nakłada szablon-aplikacji (motyw, komponenty, trasy, testy) i ustawia package.json.
set -eu
cel="${1:?użycie: szkielet-aplikacji.sh <katalog> [pakiet Androida, np. pl.danaco.kawa]}"
pakiet="${2:-}"
ten="$(cd "$(dirname "$0")/.." && pwd)"
export __UNSAFE_EXPO_HOME_DIRECTORY="${__UNSAFE_EXPO_HOME_DIRECTORY:-${TMPDIR:-/tmp}/expo-dom}" EXPO_NO_TELEMETRY=1 CI=1
mkdir -p "$__UNSAFE_EXPO_HOME_DIRECTORY"
expo-nowy "$cel" >/dev/null
cd "$cel"
expo=./node_modules/.bin/expo
$expo install expo-router react-native-safe-area-context react-native-screens expo-linking expo-constants expo-system-ui >/dev/null 2>&1
# react-test-renderer musi mieć dokładnie wersję reacta (19.2.3), inaczej ERESOLVE
reakt=$(node -p "require('react/package.json').version")
$expo install --dev jest-expo jest @types/jest @testing-library/react-native "react-test-renderer@$reakt" >/dev/null 2>&1
rm -f App.tsx index.ts
cp -R "$ten/assets/szablon-aplikacji/src" "$ten/assets/szablon-aplikacji/__tests__" .
node -e '
const fs=require("fs");
const p=JSON.parse(fs.readFileSync("package.json"));
p.main="expo-router/entry";
p.scripts={...p.scripts, test:"jest", typy:"tsc --noEmit"};
p.jest={preset:"jest-expo", testMatch:["**/__tests__/**/*.test.ts?(x)"]};
fs.writeFileSync("package.json",JSON.stringify(p,null,2)+"\n");
const a=JSON.parse(fs.readFileSync("app.json"));
a.expo.userInterfaceStyle="automatic";
a.expo.scheme=a.expo.slug;
a.expo.web={...a.expo.web,bundler:"metro",output:"single"};
a.expo.plugins=[...new Set([...(a.expo.plugins||[]),"expo-router"])];
if(process.argv[1]) a.expo.android={...a.expo.android,package:process.argv[1]};
const t=JSON.parse(fs.readFileSync("tsconfig.json"));
t.compilerOptions={...t.compilerOptions,types:["jest"]};
fs.writeFileSync("tsconfig.json",JSON.stringify(t,null,2)+"\n");
fs.writeFileSync("app.json",JSON.stringify(a,null,2)+"\n");
' "$pakiet"
echo "gotowe: $cel"
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `expo-nowy` · danaco-id-1250 · plik `scripts/szkielet-aplikacji.sh`
