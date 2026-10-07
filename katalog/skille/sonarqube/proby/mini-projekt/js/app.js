function suma(a, b) {
  eval("1+1"); // niebezpieczne - powinno byc wykryte
  return a + b;
}
module.exports = { suma };
