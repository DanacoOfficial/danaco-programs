// Podział kwoty na raty. Wersja naiwna (błąd groszowy) i poprawna (reszta w pierwszych ratach).
export function rozlozNaiwnie(kwota, n) {
  const rata = Math.round((kwota / n) * 100) / 100;
  return Array.from({ length: n }, () => rata);
}

export function rozloz(kwota, n) {
  if (!Number.isInteger(n) || n < 1) throw new RangeError('Liczba rat musi być dodatnią liczbą całkowitą');
  const grosze = Math.round(kwota * 100);
  const baza = Math.trunc(grosze / n);
  const reszta = grosze - baza * n;                 // 0..n-1 groszy do rozdania
  return Array.from({ length: n }, (_, i) => (baza + (i < reszta ? 1 : 0)) / 100);
}
