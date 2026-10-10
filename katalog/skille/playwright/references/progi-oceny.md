---
skill: playwright
danaco-id: danaco-id-1046
program: playwright
plik: references/progi-oceny.md
temat: "Progi liczbowe oceny maszynowej i naprawy"
---

# Progi oceny maszynowej (ocena-wizualna.mjs)

## Kiedy czytać ten plik

Gdy raport oceny zgłasza błąd albo ostrzeżenie i trzeba wiedzieć, jaki jest próg, dlaczego i jak naprawić.


| Pomiar | Próg | Dlaczego | Naprawa |
|---|---|---|---|
| kontrast tekstu | 4,5:1 normalny, 3:1 duży (24 px lub 18,66 px pogrubiony) | WCAG 2.2 AA; poniżej tego tekst czyta się z wysiłkiem na słońcu i przy słabszym wzroku | ciemniejszy tekst albo jaśniejsze tło w tokenach, nie przez `opacity` |
| przepełnienie poziome | 0 px na 375, 768, 1280 | poziomy pasek na telefonie to najczęstsza usterka agenta | tabela w kontenerze `overflow-x:auto`, `min-width:0` na elementach flex/grid, `max-width:100%` obrazów |
| tekst | min. 12 px (treść 16 px na telefonie) | mniejszy jest nieczytelny; iOS powiększa pola poniżej 16 px | skala typograficzna zamiast ad hoc rozmiarów |
| cel dotyku | min. 24×24 px (WCAG 2.5.8), zalecane 44×44 px na telefonie | trafienie palcem | `padding`, `min-height:44px`, odstępy między celami |
| fokus klawiatury | widoczny na każdym elemencie (obrys albo cień) | bez niego klawiatura jest ślepa (WCAG 2.4.7) | `:focus-visible{outline:2px solid var(--akcent);outline-offset:2px}`; nigdy samo `outline:none` |
| nieosiągalne klawiaturą | 0 | element klikalny bez Tab to bariera | `button` i `a[href]` zamiast `div onclick` |
| tekst obcięty | 0 bez `text-overflow:ellipsis` | użytkownik traci treść | `min-width:0`, zawijanie, `line-clamp` świadomie |
| h1 | dokładnie 1 | struktura dla czytników i SEO | jeden tytuł strony |
| obrazy | wszystkie załadowane, z `alt` | pusty `alt=""` tylko dla dekoracji | poprawna ścieżka, `alt` opisowy |
| błędy konsoli i HTTP ≥ 400 | 0 | cichy błąd to zwykle brakujący plik lub API | napraw źródło, nie wycisz |
| różnica od wzorca | 0,5% pikseli (`--prog-roznicy`) | szum antyaliasingu mieści się w 0,1% | świadoma zmiana: obejrzyj `roznica-*.png`, zatwierdź nowy wzorzec |

Ostrzeżenia (nie blokują): hierarchia pisma uboga (poniżej 3 rozmiarów) lub rozchwiana (powyżej 14; pismo płynne `clamp()` daje wiele wartości pośrednich),
wiersz akapitu dłuższy niż ok. 90 znaków (cel 45–75), kolejność Tab cofa się w górę strony, tło z obrazu
(kontrast nieocenialny).

Czego skrypt nie mierzy i co robisz inaczej: Core Web Vitals i wydajność — `lighthouse`/`lhci`;
pełny audyt WCAG (aria, nagłówki, formularze) — `pa11y` albo axe w teście (`lokatory-i-asercje.md`);
kontrast na zdjęciu — oczy i próbkowanie pikseli z zrzutu.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `playwright` · danaco-id-1046 · plik `references/progi-oceny.md`
