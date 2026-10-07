// @vitest-environment happy-dom
import { describe, it, expect, vi, beforeEach, afterEach } from 'vitest';
import { screen, within } from '@testing-library/dom';
import userEvent from '@testing-library/user-event';
import { zamontujWyszukiwarke } from './wyszukiwarka.js';

const odpowiedz = (dane, ok = true) => Promise.resolve({ ok, status: ok ? 200 : 500, json: async () => dane });

describe('wyszukiwarka', () => {
  let fetchAtrapa, user;
  beforeEach(() => {
    vi.useFakeTimers();
    fetchAtrapa = vi.fn();
    vi.stubGlobal('fetch', fetchAtrapa);
    user = userEvent.setup({ advanceTimers: vi.advanceTimersByTime });  // user-event + sztuczny czas
    zamontujWyszukiwarke(document.body);
  });
  afterEach(() => { vi.useRealTimers(); vi.unstubAllGlobals(); document.body.innerHTML = ''; });

  it('jedno zapytanie po zakończeniu pisania (debounce 300 ms)', async () => {
    fetchAtrapa.mockReturnValue(odpowiedz(['Kubek biały', 'Kubek czarny']));
    await user.type(screen.getByLabelText('Szukaj produktu'), 'kubek');
    expect(fetchAtrapa).not.toHaveBeenCalled();
    await vi.advanceTimersByTimeAsync(300);
    expect(fetchAtrapa).toHaveBeenCalledOnce();
    expect(fetchAtrapa).toHaveBeenCalledWith('/api/szukaj?q=kubek');
    const lista = screen.getByRole('list', { name: 'Wyniki' });
    expect(within(lista).getAllByRole('listitem').map((li) => li.textContent)).toEqual(['Kubek biały', 'Kubek czarny']);
    expect(screen.getByRole('status').textContent).toBe('Znaleziono: 2');
  });

  it('fraza krótsza niż 2 znaki nie odpytuje API', async () => {
    await user.type(screen.getByLabelText('Szukaj produktu'), 'k');
    await vi.advanceTimersByTimeAsync(1000);
    expect(fetchAtrapa).not.toHaveBeenCalled();
  });

  it('błąd serwera pokazuje komunikat', async () => {
    fetchAtrapa.mockReturnValue(odpowiedz(null, false));
    await user.type(screen.getByLabelText('Szukaj produktu'), 'ab');
    await vi.advanceTimersByTimeAsync(300);
    expect(screen.getByRole('status').textContent).toBe('Błąd wyszukiwania, spróbuj ponownie');
  });

  it('wolna odpowiedź na stare zapytanie nie nadpisuje nowej (wyścig)', async () => {
    let zwolnijStara;
    fetchAtrapa
      .mockReturnValueOnce(new Promise((r) => { zwolnijStara = () => r({ ok: true, status: 200, json: async () => ['STARE'] }); }))
      .mockReturnValueOnce(odpowiedz(['NOWE']));
    const pole = screen.getByLabelText('Szukaj produktu');
    await user.type(pole, 'ku');
    await vi.advanceTimersByTimeAsync(300);          // 1. zapytanie wisi
    await user.type(pole, 'bek');
    await vi.advanceTimersByTimeAsync(300);          // 2. zapytanie wraca od razu
    zwolnijStara();
    await vi.advanceTimersByTimeAsync(0);
    expect(screen.getAllByRole('listitem').map((li) => li.textContent)).toEqual(['NOWE']);
  });
});
