// Testy dopisane po raporcie pokrycia (niepokryte gałęzie w liniach 12, 19, 36, 49).
import { describe, it, expect, vi } from 'vitest';
import { wartoscPozycji, podsumowanie, terminPlatnosci, przeliczNaPLN } from './faktura';

describe('przypadki brzegowe', () => {
  it('ujemna cena jest odrzucana', () => {
    expect(() => wartoscPozycji({ nazwa: 'Zwrot', ilosc: 1, cenaNetto: -5, stawka: 23 }))
      .toThrow('Cena nie może być ujemna: Zwrot');
  });
  it.each([-1, 101])('rabat %d%% poza zakresem', (r) => {
    expect(() => podsumowanie([], r)).toThrow(RangeError);
  });
  it('rabat 10% obniża netto i VAT proporcjonalnie', () => {
    expect(podsumowanie([{ nazwa: 'A', ilosc: 1, cenaNetto: 100, stawka: 23 }], 10))
      .toMatchObject({ netto: 90, vat: 20.7, brutto: 110.7 });
  });
  it('termin w niedzielę → poniedziałek', () => {
    expect(terminPlatnosci(new Date('2026-10-04T12:00:00Z'), 7)).toBe('2026-10-12');
  });
  it('błąd HTTP z NBP jest zgłaszany z kodem i walutą', async () => {
    const pobierz = vi.fn().mockResolvedValue({ ok: false, status: 404, json: async () => ({}) });
    await expect(przeliczNaPLN(1, 'XYZ', pobierz)).rejects.toThrow('NBP: HTTP 404 dla XYZ');
  });
});
