// Wycena koszyków: dla każdego koszyka szukamy produktów w cenniku liniowo (find) i formatujemy kwoty.
const N = +(process.env.N || 3000);
const cennik = Array.from({ length: N }, (_, i) => ({ sku: 'SKU' + i, cena: (i % 97) + 0.99 }));
const koszyki = Array.from({ length: 2000 }, (_, k) => Array.from({ length: 20 }, (_, j) => 'SKU' + ((k * 31 + j * 7) % N)));
function wycen(koszyk) {
  let suma = 0;
  for (const sku of koszyk) suma += cennik.find(p => p.sku === sku).cena;   // O(N) na pozycję
  return suma;
}
function formatuj(x) { return new Intl.NumberFormat('pl-PL', { style: 'currency', currency: 'PLN' }).format(x); } // nowy formatter za każdym razem
let wynik = [];
for (const k of koszyki) wynik.push(formatuj(wycen(k)));
console.log(wynik.length, wynik[0], wynik[wynik.length - 1]);
