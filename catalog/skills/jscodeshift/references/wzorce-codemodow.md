---
skill: jscodeshift
danaco-id: danaco-id-0755
program: jscodeshift
plik: references/wzorce-codemodow.md
temat: "Wzorce transformacji jscodeshift: import, funkcje strzałkowe, argumenty, podgląd AST, testy codemodu"
---

# Wzorce codemodów

## Kiedy czytać ten plik

Czytaj, gdy piszesz własny codemod i potrzebujesz gotowego wzorca operacji na AST albo sposobu
sprawdzenia, czy transformacja trafia w oczekiwane węzły.

## Dodanie importu, jeśli go nie ma

```javascript
module.exports = function (file, api) {
  const j = api.jscodeshift;
  const root = j(file.source);
  const jest = root.find(j.ImportDeclaration, { source: { value: "./http" } }).size() > 0;
  if (jest) return undefined;
  root.get().node.program.body.unshift(
    j.importDeclaration([j.importSpecifier(j.identifier("http"))], j.literal("./http")));
  return root.toSource({ quote: "double" });
};
```

Sprawdzenie „czy już jest” czyni codemod idempotentnym.

## Funkcja anonimowa na strzałkową

```javascript
root.find(j.FunctionExpression)
  .filter((p) => !p.node.generator && !j(p).find(j.ThisExpression).size())
  .replaceWith((p) => j.arrowFunctionExpression(p.node.params, p.node.body, p.node.async));
```

Filtr pomija generatory i funkcje używające `this` — strzałka zmieniłaby jego znaczenie.

## Zmiana argumentów wywołania

```javascript
root.find(j.CallExpression, { callee: { type: "Identifier", name: "zapisz" } })
  .forEach((p) => {
    const [dane, opcje] = p.node.arguments;
    p.node.arguments = [j.objectExpression([
      j.property("init", j.identifier("dane"), dane),
      ...(opcje ? [j.spreadElement(opcje)] : []),
    ])];
  });
```

`zapisz(x, { tryb: 1 })` → `zapisz({ dane: x, ...{ tryb: 1 } })`; zawsze obsłuż brak argumentu.

## Podgląd struktury AST

```javascript
module.exports = function (file, api) {
  const j = api.jscodeshift;
  const wezel = j(file.source).find(j.CallExpression).paths()[0];
  if (wezel) api.report(JSON.stringify(wezel.node, (k, v) => (k === "loc" ? undefined : v)).slice(0, 1500));
  return file.source;
};
```

Uruchom z `--dry` na pliku z przykładem — wynik pokazuje, jakie pola podać w `find`.
`-v 2` wypisuje dodatkowo przebieg pracy na każdym pliku.

## Testy codemodu

1. Katalog `fixtures/` z parami `nazwa.input.ts` i `nazwa.output.ts`.
2. Dla każdej pary: `jscodeshift -t codemod.js --parser=tsx --dry --print nazwa.input.ts` porównany
   `diff` z `nazwa.output.ts`.
3. Para „nic do zmiany” (plik bez wzorca) ma dawać `skipped`.
4. Uruchomienie na wyniku pierwszego przebiegu ma dawać `skipped` (idempotencja).

Pomocnik `defineTest` z `jscodeshift/dist/testUtils` robi to samo w Jest, gdy projekt go używa.

## Opcje własne codemodu

Każda nieznana opcja wiersza poleceń trafia do transformacji w trzecim argumencie:
`jscodeshift -t codemod.js --nowaNazwa=http src` → `function (file, api, opcje) { opcje.nowaNazwa }`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `jscodeshift` · danaco-id-0755 · plik `references/wzorce-codemodow.md`
