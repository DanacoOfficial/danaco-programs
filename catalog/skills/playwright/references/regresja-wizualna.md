---
skill: playwright
danaco-id: danaco-id-1046
program: playwright
plik: references/regresja-wizualna.md
temat: "Porównanie z wzorcem: odiff, toHaveScreenshot, stabilność zrzutu"
---

# Porównanie z wzorcem (regresja wizualna)

## Kiedy czytać ten plik

Gdy chcesz pilnować, że zmiana nie zepsuła wyglądu, albo zrzuty porównania są losowo czerwone.


Wzorzec to zrzut, który człowiek lub agent obejrzał i uznał za dobry. Każda późniejsza zmiana jest
porównywana z nim w pikselach; różnica ponad próg zatrzymuje pracę i wymaga decyzji: usterka czy
zamierzona poprawa.

## Trzy narzędzia, trzy zastosowania

| Potrzeba | Narzędzie |
|---|---|
| jedna strona, trzy szerokości, szybka kontrola w pętli pracy | `scripts/ocena-wizualna.mjs --wzorzec wz` (odiff w środku) |
| asercja w teście e2e przy konkretnym komponencie lub ekranie | `expect(page).toHaveScreenshot()` (silnik Playwrighta) |
| duży zestaw scenariuszy i raport HTML do zatwierdzania | `backstop` (paczka `backstop`) |
| porównanie dwóch plików PNG | `odiff` (paczka `odiff`) |

## Przepływ z ocena-wizualna.mjs

```bash
# 1. pierwszy raz: obejrzyj zrzuty, potem zatwierdź
node scripts/ocena-wizualna.mjs http://127.0.0.1:$PORT/ --katalog ocena --wzorzec wz --zatwierdz
# 2. po zmianie: porównanie, kod 1 przy różnicy powyżej progu
node scripts/ocena-wizualna.mjs http://127.0.0.1:$PORT/ --katalog ocena --wzorzec wz --prog-roznicy 0.5
```

Przy różnicy powstaje `ocena/roznica-chromium-<szerokosc>.png`. Obejrzyj go (Read): czerwone piksele to
zmiana. Zamierzona — zatwierdź ponownie (`--zatwierdz` po obejrzeniu nowego zrzutu). Niezamierzona — napraw.

## Stabilność zrzutu (bez tego regresja jest losowa)

1. Animacje i przejścia wyłączone: `reducedMotion: 'reduce'` w kontekście, w asercji `animations: 'disabled'`.
2. Czcionki gotowe przed zrzutem: `await page.evaluate(() => document.fonts.ready)`.
3. Treść zmienna (data, licznik, losowe zdjęcie) maskowana: `mask: [page.locator('[data-zmienne]')]`
   w `toHaveScreenshot`, a w odiff — region ignorowany `-i x1:y1-x2:y2`.
4. Ten sam silnik, system i wersja przy wzorcu i porównaniu; wzorzec z Chromium nie służy dla WebKit
   (nazwa pliku zawiera silnik).
5. Stałe dane: mock API (`page.route`) zamiast żywych odpowiedzi.

## Próg

0,1% pikseli to szum antyaliasingu; 0,5% to domyślny próg kontroli. Mała zmiana (cena, jedna etykieta)
to ok. 0,02% pikseli i przejdzie przez każdy próg procentowy. Dlatego zrzut elementu
(`locator.screenshot()`) dla krytycznych miejsc, a nie tylko całej strony.

## toHaveScreenshot w teście

```js
await expect(page.locator('main')).toHaveScreenshot('oferta.png', {
  animations: 'disabled', maxDiffPixelRatio: 0.005, mask: [page.locator('[data-zmienne]')],
});
```

Pierwsze uruchomienie z `--update-snapshots` tworzy wzorzec; zatwierdzasz go po obejrzeniu PNG, nigdy hurtem.
Wzorce w repozytorium projektu obok testów, nie w katalogu tymczasowym.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `playwright` · danaco-id-1046 · plik `references/regresja-wizualna.md`
