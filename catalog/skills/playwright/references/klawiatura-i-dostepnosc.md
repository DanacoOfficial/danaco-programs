---
skill: playwright
danaco-id: danaco-id-1046
program: playwright
plik: references/klawiatura-i-dostepnosc.md
temat: "Nawigacja klawiaturą w teście: fokus, okna modalne, scenariusz"
---

# Nawigacja klawiaturą w teście

## Kiedy czytać ten plik

Gdy piszesz test ścieżki samą klawiaturą albo raport zgłasza niewidoczny fokus lub elementy nieosiągalne.


Klawiatura to najtańszy test jakości interfejsu: jeśli całą ścieżkę da się przejść samym Tab, Enter,
Spacją i Escape, to rola, nazwa i kolejność elementów są dobre. Na tym samym fundamencie działają
czytniki ekranu i lokatory po roli.

## Co sprawdza ocena-wizualna.mjs

Naciska Tab do `--tab` razy (domyślnie 60) i dla każdego elementu mierzy obrys lub cień fokusu,
porównuje liczbę odwiedzonych elementów z liczbą elementów interaktywnych i ostrzega, gdy kolejność
cofa się w górę strony. To przegląd, nie dowód pełnej dostępności; pełny audyt: `pa11y` albo axe w teście.

## Scenariusz w teście (kluczowa ścieżka samą klawiaturą)

```js
test('zamówienie samą klawiaturą', async ({ page }) => {
  await page.goto('/');
  await page.keyboard.press('Tab');
  const pomin = page.getByRole('link', { name: /przejdź do treści/i });
  await expect(pomin).toBeFocused();
  await pomin.press('Enter');
  const przycisk = page.getByRole('button', { name: 'Zamów' });
  await przycisk.focus();
  await page.keyboard.press('Enter');
  const okno = page.getByRole('dialog');
  await expect(okno).toBeVisible();
  await expect(okno.getByRole('button', { name: 'Potwierdź' })).toBeFocused();
  await page.keyboard.press('Escape');
  await expect(okno).toBeHidden();
  await expect(przycisk).toBeFocused();
});
```

Asercje `toBeFocused` ponawiają się same, więc nie potrzeba pauz. Ostatnia asercja łapie najczęstszą
usterkę okien: po zamknięciu fokus ginie w `body`.

## Reguły

1. Pierwszy Tab dochodzi do linku „Przejdź do treści” (widocznego przy fokusie).
2. Okno modalne: fokus wchodzi do środka, Tab krąży w oknie, Escape zamyka, fokus wraca do wyzwalacza.
   Gotowe scenariusze dla Radix i Base UI: `dostepnosc-klawiatury.mjs` w paczce `shadcn` (odsyłam, nie powielam).
3. Obrys fokusu: minimum 2 px, kontrast 3:1 do sąsiedztwa, `:focus-visible` zamiast `:focus` (mysz nie rysuje obrysu).
4. `tabindex` tylko 0 i -1; wartości dodatnie psują kolejność.
5. Element klikalny to `button` albo `a[href]`. Jeśli lokator po roli go nie znajduje, usterka jest w kodzie
   strony, nie w teście.
6. Ruch: test z `reducedMotion: 'reduce'` (ocena-wizualna.mjs ustawia to sama); animacja nie może być
   warunkiem dostępu do treści.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `playwright` · danaco-id-1046 · plik `references/klawiatura-i-dostepnosc.md`
