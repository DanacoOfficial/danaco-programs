---
name: publint
description: "Sprawdza, czy paczka npm jest poprawnie przygotowana do publikacji i użycia: pola exports, main, module, types, bin wskazują istniejące pliki, warunki exports mają właściwą kolejność, rozszerzenia i pole type zgadzają się z formatem ESM lub CJS, paczka zawiera potrzebne pliki (publint 0.3). Poziomy suggestion, warning, error, tryb --strict. Używaj zawsze przed npm publish, przy tworzeniu bibliotek TypeScript i JavaScript, przy błędach importu paczki u odbiorców, przy „publint”. Kod paczki sprawdzają eslint i tsc, zawartość tarballa npm pack."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1301
  program: publint
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "0.3.25"
---

# publint: poprawność paczki npm przed publikacją

publint pakuje projekt (`npm pack`) i analizuje wynik oraz `package.json`: wskazane pliki istnieją, `exports` i `main` są spójne, typy ESM i CJS odpowiadają rozszerzeniom, warunek `types` stoi pierwszy, `files` nie pomija potrzebnych plików. Zgłasza błędy, ostrzeżenia i sugestie. Kod wyjścia 1 przy błędach (z `--strict` także przy ostrzeżeniach).

## Kiedy ten program, a kiedy inny

| Zadanie | Program |
|---|---|
| poprawność package.json i zawartości paczki npm | **publint** |
| zawartość tarballa i rozmiar | `npm pack --dry-run` |
| poprawność deklaracji typów TypeScript | `tsc`, `attw` |
| lint kodu JavaScript | `eslint`, `biome` |
| podatności zależności | `npm audit`, `osv-scanner` |

## Przepisy

### Błąd: plik z exports nie istnieje

Warunek `import` wskazuje plik, którego nie ma w katalogu `dist`; kod wyjścia 1.

```bash przepis
printf '{"name":"probny-pakiet","version":"1.0.0","type":"module","main":"./dist/index.js","exports":{".":{"import":"./dist/zly.js","default":"./dist/index.js"}},"files":["dist"]}\n' > package.json
mkdir -p dist
echo 'export const a = 1;' > dist/index.js
publint > wynik.txt 2>&1 || echo "kod=$?"
grep -E 'does not exist|Errors' wynik.txt
# oczekiwane: kod=1
# oczekiwane: pkg.exports["."].import is ./dist/zly.js but the file does not exist.
```

### Poprawna paczka

Po dodaniu brakującego pliku nie ma błędów; brak ostrzeżeń kończy się kodem 0.

```bash przepis
printf '{"name":"probny-pakiet","version":"1.0.0","type":"module","main":"./dist/index.js","exports":{".":{"import":"./dist/zly.js","default":"./dist/index.js"}},"files":["dist"]}\n' > package.json
mkdir -p dist
echo 'export const a = 1;' > dist/index.js
echo 'export const a = 1;' > dist/zly.js
publint > wynik.txt 2>&1 && echo poprawna
grep -E 'All good' wynik.txt
# oczekiwane: poprawna
# oczekiwane: All good!
```

### Poziom komunikatów i tryb ścisły

`--level error` pokazuje tylko błędy, `--strict` traktuje ostrzeżenia jak błędy.

```bash przepis
printf '{"name":"probny-pakiet","version":"1.0.0","type":"module","main":"./dist/index.js","exports":{".":{"import":"./dist/zly.js","default":"./dist/index.js"}},"files":["dist"]}\n' > package.json
mkdir -p dist
echo 'export const a = 1;' > dist/index.js
publint --level error > wynik.txt 2>&1 || true
grep -c 'Suggestions' wynik.txt || true
publint --strict > ostry.txt 2>&1 || echo "ostry kod=$?"
# oczekiwane: 0
# oczekiwane: ostry kod=1
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| sprawdzany jest tarball, nie katalog | publint pakuje projekt `npm pack` (potrzebne zbudowane pliki) | uruchamiaj po budowie (`npm run build`), z katalogu z `package.json` |
| `exports` ignorowane przez starsze narzędzia | brak `main` i `module` dla starych bundlerów | zachowaj `main` obok `exports` |
| ostrzeżenia o rozszerzeniach `.js` w paczce z `type: module` | format pliku wynika z `type` i rozszerzenia | `.cjs` dla CommonJS w paczce ESM |
| `types` po `default` w `exports` | TypeScript czyta warunki w kolejności | warunek `types` zawsze pierwszy |
| wynik inny niż u odbiorcy | narzędzia odbiorców różnie interpretują `exports` | dodatkowo sprawdź deklaracje typów programem attw |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `publint` · danaco-id-1301 · plik `SKILL.md`
