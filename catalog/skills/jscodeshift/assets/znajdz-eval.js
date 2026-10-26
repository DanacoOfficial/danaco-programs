// danaco-id-0755 · skill jscodeshift · plik assets/znajdz-eval.js
module.exports = function (file, api) {
  const j = api.jscodeshift;
  const znalezione = j(file.source).find(j.CallExpression, { callee: { type: "Identifier", name: "eval" } });
  if (znalezione.size() > 0) {
    api.report(`${file.path}: wywołania eval(): ${znalezione.size()}`);
  }
  return file.source;
};

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
