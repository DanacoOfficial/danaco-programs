// skill: expo-nowy · danaco-id: danaco-id-1250 · program: expo-nowy · plik: assets/szablon-aplikacji/__tests__/walidacja.test.ts
import { naZamowienie, sprawdz, type Pola } from '../src/walidacja/zamowienie';

const poprawne: Pola = { odbiorca: 'Anna Nowak', email: 'anna@example.com', kawa: 'Etiopia Guji', gramy: '250', uwagi: '' };

describe('sprawdz', () => {
  it('nie zgłasza błędów dla poprawnych danych', () => {
    expect(sprawdz(poprawne)).toEqual({});
  });

  it.each([
    ['odbiorca', { odbiorca: ' a ' }],
    ['email', { email: 'anna@' }],
    ['kawa', { kawa: '' }],
    ['gramy', { gramy: '50' }],
    ['gramy', { gramy: '250.5' }],
    ['gramy', { gramy: 'abc' }],
    ['uwagi', { uwagi: 'x'.repeat(201) }],
  ])('zgłasza błąd pola %s', (pole, zmiana) => {
    expect(sprawdz({ ...poprawne, ...zmiana })).toHaveProperty(pole);
  });
});

describe('naZamowienie', () => {
  it('przycina spacje i zamienia gramy na liczbę', () => {
    expect(naZamowienie({ ...poprawne, odbiorca: '  Anna  ', gramy: '500' })).toMatchObject({ odbiorca: 'Anna', gramy: 500 });
  });
});
// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `expo-nowy` · danaco-id-1250 · plik `assets/szablon-aplikacji/__tests__/walidacja.test.ts`
