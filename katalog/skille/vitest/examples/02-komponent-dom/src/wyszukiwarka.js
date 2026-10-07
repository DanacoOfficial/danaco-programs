// Komponent bez frameworka: pole wyszukiwania z opóźnieniem (debounce) i listą wyników.
export function zamontujWyszukiwarke(korzen, { opoznienieMs = 300, adres = '/api/szukaj' } = {}) {
  korzen.innerHTML = `
    <label for="q">Szukaj produktu</label>
    <input id="q" type="search" autocomplete="off">
    <p role="status" aria-live="polite"></p>
    <ul aria-label="Wyniki"></ul>`;
  const pole = korzen.querySelector('#q');
  const status = korzen.querySelector('[role=status]');
  const lista = korzen.querySelector('ul');
  let zegar, ostatnie = 0;
  pole.addEventListener('input', () => {
    clearTimeout(zegar);
    const fraza = pole.value.trim();
    if (fraza.length < 2) { lista.replaceChildren(); status.textContent = ''; return; }
    zegar = setTimeout(async () => {
      const nr = ++ostatnie;
      status.textContent = 'Szukam…';
      try {
        const r = await fetch(`${adres}?q=${encodeURIComponent(fraza)}`);
        if (!r.ok) throw new Error(String(r.status));
        const wyniki = await r.json();
        if (nr !== ostatnie) return;              // odpowiedź na nieaktualne zapytanie – ignoruj
        lista.replaceChildren(...wyniki.map((w) => Object.assign(document.createElement('li'), { textContent: w })));
        status.textContent = wyniki.length ? `Znaleziono: ${wyniki.length}` : 'Brak wyników';
      } catch {
        if (nr === ostatnie) status.textContent = 'Błąd wyszukiwania, spróbuj ponownie';
      }
    }, opoznienieMs);
  });
}
