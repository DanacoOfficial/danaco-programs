// skill: svglint · danaco-id: danaco-id-0612 · program: svglint · plik: assets/reguly-ikon-marki.mjs
// Wzorzec reguł zestawu ikon marki: viewBox 24x24, tytuł dla czytników ekranu,
// bez stylów wpisanych w element, skryptów i obrazów rastrowych, kolory tylko z palety.
// Paletę i viewBox dostosuj do marki; "none" i "currentcolor" zostaw, bo sterują kolorem z CSS.
const paleta = ["none", "currentcolor", "#12112a", "#6d5ce8"];

export default {
  rules: {
    valid: true,
    elm: { "svg > title": 1, script: false, image: false, foreignObject: false },
    attr: [
      { viewBox: "0 0 24 24", xmlns: true, "rule::selector": "svg" },
      { style: false, class: false, "rule::selector": "svg *" },
    ],
    custom: [
      (reporter, $, ast) => {
        $.find("[fill], [stroke]").each((i, el) => {
          for (const nazwa of ["fill", "stroke"]) {
            const wartosc = el.attribs[nazwa];
            if (wartosc && !paleta.includes(wartosc.toLowerCase())) {
              reporter.error(`Kolor ${wartosc} w atrybucie ${nazwa} spoza palety marki`, el, ast);
            }
          }
        });
      },
    ],
  },
};
// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `svglint` · danaco-id-0612 · plik `assets/reguly-ikon-marki.mjs`
