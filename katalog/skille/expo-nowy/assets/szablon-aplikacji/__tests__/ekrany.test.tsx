// skill: expo-nowy · danaco-id: danaco-id-1250 · program: expo-nowy · plik: assets/szablon-aplikacji/__tests__/ekrany.test.tsx
import type { ReactNode } from 'react';
import { fireEvent, screen, waitFor } from '@testing-library/react-native';
import { renderRouter } from 'expo-router/testing-library';
import { ZrodloKontekst, type ZrodloZamowien, type Zamowienie } from '../src/dane/zamowienia';
import ListaZamowien from '../src/app/(zakladki)/index';
import NoweZamowienie from '../src/app/(zakladki)/nowe';
import SzczegolyZamowienia from '../src/app/zamowienie/[id]';

const przykład: Zamowienie = { id: '7', odbiorca: 'Palarnia Test', email: 'test@example.com', kawa: 'Brazylia Cerrado', gramy: 500, uwagi: '' };

function zrodlo(czesc: Partial<ZrodloZamowien>): ZrodloZamowien {
  return {
    pobierz: async () => [przykład],
    dodaj: async (nowe) => ({ ...nowe, id: '8' }),
    ...czesc,
  };
}

async function pokaz(z: ZrodloZamowien, poczatkowa = '/') {
  const trasy = {
    '(zakladki)/index': ListaZamowien,
    '(zakladki)/nowe': NoweZamowienie,
    'zamowienie/[id]': SzczegolyZamowienia,
  };
  await renderRouter(trasy, { initialUrl: poczatkowa, wrapper: ({ children }: { children: ReactNode }) => <ZrodloKontekst.Provider value={z}>{children}</ZrodloKontekst.Provider> } as never);
}

describe('lista zamówień', () => {
  it('pokazuje ładowanie, dopóki źródło nie odpowie', async () => {
    await pokaz(zrodlo({ pobierz: () => new Promise<Zamowienie[]>(() => undefined) }));
    expect(screen.getByLabelText('Wczytuję zamówienia')).toBeTruthy();
  });

  it('pokazuje dane po odpowiedzi źródła', async () => {
    await pokaz(zrodlo({}));
    expect(await screen.findByText('Brazylia Cerrado')).toBeTruthy();
  });

  it('pokazuje stan pusty z akcją', async () => {
    await pokaz(zrodlo({ pobierz: async () => [] }));
    expect(await screen.findByText('Nie ma jeszcze zamówień')).toBeTruthy();
    expect(screen.getByRole('button', { name: 'Dodaj zamówienie' })).toBeTruthy();
  });

  it('pokazuje błąd i pozwala ponowić', async () => {
    const pobierz = jest.fn().mockRejectedValueOnce(new Error('sieć')).mockResolvedValue([przykład]);
    await pokaz(zrodlo({ pobierz }));
    const ponow = await screen.findByRole('button', { name: 'Spróbuj ponownie' });
    await fireEvent.press(ponow);
    expect(await screen.findByText('Brazylia Cerrado')).toBeTruthy();
    expect(pobierz).toHaveBeenCalledTimes(2);
  });
});

describe('formularz zamówienia', () => {
  it('nie wysyła pustego formularza i pokazuje błędy przy polach', async () => {
    const dodaj = jest.fn();
    await pokaz(zrodlo({ dodaj }), '/nowe');
    await fireEvent.press(screen.getByRole('button', { name: 'Zapisz zamówienie' }));
    expect(await screen.findByText(/adres e-mail w formie/)).toBeTruthy();
    expect(dodaj).not.toHaveBeenCalled();
  });

  it('zapisuje poprawne zamówienie i przechodzi do szczegółów', async () => {
    const dodaj = jest.fn(async (nowe) => ({ ...nowe, id: '8' }));
    await pokaz(zrodlo({ dodaj, pobierz: async () => [przykład, { ...przykład, id: '8', kawa: 'Etiopia Guji' }] }), '/nowe');
    await fireEvent.changeText(screen.getByLabelText('Odbiorca'), 'Jan Kowalski');
    await fireEvent.changeText(screen.getByLabelText('Adres e-mail'), 'jan@example.com');
    await fireEvent.press(screen.getByRole('radio', { name: 'Etiopia Guji' }));
    await fireEvent.changeText(screen.getByLabelText('Ilość w gramach'), '250');
    await fireEvent.press(screen.getByRole('button', { name: 'Zapisz zamówienie' }));
    await waitFor(() => expect(dodaj).toHaveBeenCalledWith(expect.objectContaining({ gramy: 250, kawa: 'Etiopia Guji' })));
    expect(await screen.findByRole('header', { name: 'Etiopia Guji' })).toBeTruthy();
  });

  it('pokazuje komunikat, gdy zapis się nie uda', async () => {
    await pokaz(zrodlo({ dodaj: async () => { throw new Error('sieć'); } }), '/nowe');
    await fireEvent.changeText(screen.getByLabelText('Odbiorca'), 'Jan Kowalski');
    await fireEvent.changeText(screen.getByLabelText('Adres e-mail'), 'jan@example.com');
    await fireEvent.press(screen.getByRole('radio', { name: 'Etiopia Guji' }));
    await fireEvent.changeText(screen.getByLabelText('Ilość w gramach'), '250');
    await fireEvent.press(screen.getByRole('button', { name: 'Zapisz zamówienie' }));
    expect(await screen.findByText(/Nie udało się zapisać/)).toBeTruthy();
  });
});
// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `expo-nowy` · danaco-id-1250 · plik `assets/szablon-aplikacji/__tests__/ekrany.test.tsx`
