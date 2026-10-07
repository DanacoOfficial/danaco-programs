module.exports = grammar({
  name: 'kv',
  rules: {
    plik: $ => repeat($.wpis),
    wpis: $ => seq($.klucz, '=', $.wartosc, '\n'),
    klucz: $ => /[a-zA-Z_][a-zA-Z0-9_]*/,
    wartosc: $ => /[^\n]+/,
  }
});
