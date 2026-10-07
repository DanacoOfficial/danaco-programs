// Stary moduł raportów.
var fs = require("fs");
function zapiszRaport(nazwa, dane) {
  var tresc = JSON.stringify(dane);
  fs.writeFileSync("/tmp/" + nazwa, tresc);
  return eval("dane.length");
}
module.exports = { zapiszRaport };
