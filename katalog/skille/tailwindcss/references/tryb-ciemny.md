---
skill: tailwindcss
danaco-id: danaco-id-1246
program: tailwindcss
plik: references/tryb-ciemny.md
temat: "Tryb ciemny: tokeny semantyczne zamiast dark: na klasach, zasady jasności, kontrast APCA w ciemnych motywach, przełącznik bez migotania"
---

# Tryb ciemny

Kiedy czytać ten plik: gdy zlecenie obejmuje ciemny motyw, gdy tekst w ciemnym motywie „wygląda
dobrze, ale jest szary”, i przy projektowaniu przełącznika motywu. Tryb ciemny nie jest odwróceniem
kolorów, tylko drugim zestawem decyzji o jasności.

## Architektura: role zamiast `dark:` na każdej klasie

Zła praktyka: `class="bg-white text-gray-900 dark:bg-gray-900 dark:text-gray-50"` na każdym elemencie —
rozjeżdża się po kilku ekranach i podwaja zapis. Dobra: tokeny ról zmieniane raz.

```css
@custom-variant dark (&:where(.dark, .dark *));      /* przełącznik klasą na <html> */

:root { --tlo: #f4f6fa; --powierzchnia: #fff;    --tekst: #121828; --tekst-przygaszony: #465068; }
.dark { --tlo: #0c0f16; --powierzchnia: #141925; --tekst: #e8ebf3; --tekst-przygaszony: #cdd4e3; color-scheme: dark; }

@theme inline {
  --color-tlo: var(--tlo);  --color-powierzchnia: var(--powierzchnia);
  --color-tekst: var(--tekst);  --color-przygaszony: var(--tekst-przygaszony);
}
```

W HTML: `bg-tlo text-tekst`; wariant `dark:` zostaje tylko dla wyjątków (np. obraz przyciemniony:
`dark:brightness-90`). Pełny wzorzec: `assets/wzorce/panel/wejscie.css`.

`prefers-color-scheme` bez klasy: domyślny `dark:` w Tailwind 4 używa preferencji systemu. Wybierz
jedno źródło prawdy: **klasa** (pozwala na przełącznik użytkownika) albo **preferencja systemu**
(bez przełącznika). Połączenie obu wymaga skryptu początkowego.

## Przełącznik bez migotania

Skrypt w `<head>` ustawia klasę przed pierwszym malowaniem (inaczej strona mignie jasna):

```html
<script>
  try {
    var zapisany = localStorage.getItem('motyw');
    var system = matchMedia('(prefers-color-scheme: dark)').matches;
    if (zapisany === 'ciemny' || (!zapisany && system)) document.documentElement.classList.add('dark');
  } catch (e) {}
</script>
```

Dostęp do `localStorage` w `try`, bo bywa zablokowany. Przycisk przełączający ma `aria-pressed` i
nazwę („Tryb ciemny”).

## Zasady jasności

1. **Głębia = jasność.** W jasnym motywie wyższa warstwa jest cieniem, w ciemnym — jaśniejszym tłem:
   tło `#0c0f16` → powierzchnia `#141925` → wyskakujące `#1c2336`. Cienie w ciemnym są mało widoczne,
   więc zastąp je obrysem 1 px (`border-obrys`).
2. **Tekst nie jest białym.** `#e8ebf3` zamiast `#fff` (mniej oślepia, mniej „wibruje”); tło nie jest
   czystą czernią (`#0c0f16`).
3. **Zmniejsz nasycenie akcentu na dużych powierzchniach**, ale zwiększ jasność akcentu w tekście:
   link `#c0c9ff` na ciemnym, `#28389f` na jasnym.
4. **Wypełnienia akcentu zostają ciemne** (`#4457d6` z białym tekstem), bo ciemny tekst na jasnym
   akcencie ma niski kontrast (APCA `#0a0e1f` na `#6a7df0`: Lc 40, biały na `#4457d6`: Lc 84).
5. **Stany: tło ciemne i tekst jasny** (np. błąd: tło `#351a19`, tekst `#ffc2ba`), nie odwrócone
   kolory jasnego motywu.
6. **Obrazy i rysunki**: `dark:brightness-90`, a logotypy w wersji na ciemne.

## Kontrast: APCA bardziej wymagająca niż WCAG 2

WCAG 2 przyznaje jasnym tekstom na ciemnym tle wysokie współczynniki, ale ludzkie oko odbiera je
słabiej. Przykład z pomiaru panelu (tło karty `#141925`):

| Tekst | WCAG 2 | APCA (Lc) | Ocena |
|---|---|---|---|
| `#a9b3c8` (intuicyjnie „przygaszony”) | 8,3:1 | 59,7 | tekst treści 14 px za słaby |
| `#c3cbdb` | 10,8:1 | 73,6 | granica |
| `#cdd4e3` | 11,8:1 | 79,0 | dobry |
| `#e8ebf3` (tekst główny) | 14,7:1 | 93,6 | najlepiej |

Marka Nexus (dokument marki) ma w ciemnym motywie `#9A9EA9` na `#0D0F17`: WCAG 7,14:1, ale APCA
Lc 49 — dozwolone tylko jako tekst pomocniczy większy niż 14 px (tabela w księdze marki). Wniosek:
w ciemnym motywie **tekst przygaszony jest o jeden-dwa stopnie jaśniejszy**, niż podpowiada
intuicja; hierarchię buduj rozmiarem i wagą, nie tylko jasnością (różnica między tekstem głównym i
przygaszonym kurczy się do ok. 10–15 Lc).

## Pomiar

```bash
node $SKILL_DIR/scripts/zrzuty-i-pomiar.mjs file://$PWD/index.html --katalog zrzuty --nazwa strona --ciemny --klasa-ciemna dark
```

`--ciemny` ustawia `prefers-color-scheme: dark` i dopisuje klasę z `--klasa-ciemna` do `<html>`.
Zrzuty mają sufiks `-ciemny`. Wykonaj ten sam pomiar i obejrzyj zrzut w obu motywach: w ciemnym
najczęściej zawodzą tekst pomocniczy, tekst w plakietkach stanów, obramowania pól (< 3:1) i fokus.

## Najczęstsze usterki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| tekst pomocniczy szary i mało czytelny | token jasnego motywu odwrócony | jaśniejszy token przygaszony, Lc ≥ 75 |
| biała „dziura” na ciemnej stronie | stały `bg-white` w komponencie | rola `bg-powierzchnia` |
| migotanie przy ładowaniu | klasa ustawiana po wczytaniu | skrypt w `<head>` |
| pola formularza zlewają się z tłem | obrys `obrys` zamiast `obrys-mocny` | obrys ≥ 3:1 |
| paski przewijania i kontrolki jasne | brak `color-scheme: dark` | dodaj do `.dark` |
| zdjęcia za jasne | brak ściemnienia | `dark:brightness-90` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `tailwindcss` · danaco-id-1246 · plik `references/tryb-ciemny.md`
