// danaco-id-0755 · skill jscodeshift · plik assets/zmien-wywolanie.js
module.exports = function (file, api) {
  const j = api.jscodeshift;
  const root = j(file.source);
  let zmiany = 0;
  root.find(j.CallExpression, { callee: { type: "Identifier", name: "oldFetch" } })
    .forEach((p) => {
      p.node.callee = j.memberExpression(j.identifier("http"), j.identifier("get"));
      zmiany++;
    });
  root.find(j.ImportSpecifier, { imported: { name: "oldFetch" } })
    .forEach((p) => {
      p.replace(j.importSpecifier(j.identifier("http")));
      zmiany++;
    });
  return zmiany ? root.toSource({ quote: "double" }) : undefined;
};

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
