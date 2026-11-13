---
skill: shadcn
danaco-id: danaco-id-1102
program: shadcn
plik: references/themes-and-tokens.md
temat: "Motyw shadcn/ui z decyzji projektowej: zmienne :root i .dark, @theme inline, tokeny stanu, promień, kroje, tryb ciemny, kontrola kontrastu skryptem, współpraca z motyw-shadcn"
---

# Motywy i tokeny

Kiedy czytać ten plik: przy tworzeniu albo zmianie wyglądu aplikacji shadcn/ui, przy trybie ciemnym
i zawsze, gdy chcesz dodać kolor stanu (sukces, ostrzeżenie). Tailwind w ogóle (zmienne `@theme`,
skala) opisuje paczka `tailwindcss` (`tokeny-theme`, `tryb-ciemny`); tu jest mechanizm specyficzny
dla shadcn i błędy, które popełnia agent.

## Mechanizm w czterech liniach

1. Komponenty używają klas semantycznych: `bg-primary`, `text-muted-foreground`, `border-input`.
2. Te klasy odwołują się do `--color-primary` zdefiniowanych w bloku `@theme inline`.
3. `--color-primary: var(--primary)` — wartość `--primary` jest w `:root` (jasny) i `.dark` (ciemny).
4. `ThemeProvider` (generowany przez `init`) przełącza klasę `.dark` na `<html>`; wariant
   `@custom-variant dark (&:is(.dark *))` pozwala na `dark:` w klasach.

`inline` jest konieczne: bez niego Tailwind zamroziłby wartość zmiennej przy budowie i `.dark` nie miałby
czego przesłonić. **Nowy token to zawsze trzy miejsca:** `--nazwa` w `:root`, `--nazwa` w `.dark`
i `--color-nazwa: var(--nazwa)` w `@theme inline`. Brak jednego z nich daje klasę, która „nie działa”
(brak w `@theme`) albo kolor niezmieniony w ciemnym (brak w `.dark`). `kontrola-rejestru.py` sprawdza to
dla motywów w rejestrze (zmienne jasne bez ciemnych).

## Pary i role (komplet tokenów shadcn)

| Para | Rola |
|---|---|
| `background` / `foreground` | tło strony i tekst podstawowy |
| `card` / `card-foreground`, `popover` / `popover-foreground` | powierzchnie wyniesione (okno, menu, karta) |
| `primary` / `primary-foreground` | **akcja główna i akcent**; w całym ekranie 1–3 miejsca |
| `secondary` / `secondary-foreground` | akcja drugorzędna na neutralnym tle |
| `muted` / `muted-foreground` | tło pomocnicze, tekst drugorzędny |
| `accent` / `accent-foreground` | tło najechania i zaznaczenia (hover wiersza, pozycja menu) |
| `destructive` | usuwanie i błąd; tekst i obramowanie, tło przez przezroczystość |
| `border`, `input`, `ring` | linia dekoracyjna, krawędź pola, obrys fokusu |
| `sidebar-*` (8 tokenów) | powłoka; osobny zestaw pozwala przyciemnić panel bocznie |
| `chart-1…5` | serie wykresów (kolory rozróżnialne, nie tylko odcienie) |
| `radius` | bazowy promień; `sm…4xl` to mnożniki (0,6 / 0,8 / 1 / 1,4 / 1,8 / 2,2 / 2,6) |

Tokeny stanu, których shadcn nie ma, a ekrany biznesowe potrzebują — rodziny `success`, `warning`, `info`
(plus `destructive-soft`): trzy wartości na rodzinę: kolor pełny (kropka, obrys), tło miękkie
i tekst na tym tle (`-soft`, `-soft-foreground`). Wzór: `assets/wzorce/faktury/src/index.css`.

## Progi (sprawdza `scripts/kontrast-tokenow.py`)

| Para | Próg | Dlaczego |
|---|---|---|
| każde `X-foreground` na `X` | 4,5:1 | tekst na przycisku, w znaczniku, w pozycji menu |
| `muted-foreground` na `background`, `card`, `muted` | 4,5:1 | tekst pomocniczy bywa jedynym nośnikiem informacji (opis wiersza) |
| `destructive` na `background`, `card`, `muted` | 4,5:1 | komunikat błędu to tekst |
| `input` na `background` i `card` | 3:1 | krawędź pola formularza (WCAG 1.4.11); domyślne `oklch(0.922 0 0)` ma 1,26:1 |
| `ring` na `background` i `card` | 3:1 | obrys fokusu klawiatury; domyślne `oklch(0.708 0 0)` ma 2,59:1 |

Domyślny motyw neutralny **nie przechodzi** tej kontroli: 6 par poniżej progu (`muted-foreground`
na `muted` 4,34:1, `destructive` na `muted` 4,37:1, pole i fokus). Ekran w domyślnym motywie wygląda
dobrze na dobrym monitorze, a w słońcu i przy wadzie wzroku pola formularza znikają.

## Tryb ciemny: nie inwersja

- Tło **nie jest czarne**: oklch 0,19 z tym samym odcieniem co jasny (265), nie `oklch(0 0 0)`.
- Powierzchnie wyższe są **jaśniejsze** (card 0,225, popover 0,25): wysokość to jasność, nie cień.
- Tekst podstawowy 0,94, nie 1,0 (plamy bieli rozlewają się na ciemnym).
- Akcent jaśniejszy i mniej nasycony (`--primary` 0,76 / 0,11), tekst na akcencie ciemny.
- Krawędzie jako biel o przezroczystości 9–11% (`oklch(1 0 0 / 11%)`), nie szare linie.
- Kolory stanu: tło miękkie ciemne (0,30), tekst jasny (0,85+), nie odwrócone jasne pastele.
- `html.dark { color-scheme: dark }` — paski przewijania i natywne kontrolki.
- Skrót `d` w domyślnym `ThemeProvider` przełącza motyw tylko poza polami edycji; nie usuwaj tej reguły.

Zrzuty w trybie ciemnym: `zrzuty-projektu.sh PROJEKT WYNIKI --ciemny` (emulacja `prefers-color-scheme`,
`ThemeProvider` w trybie `system` nakłada klasę).

## Przepis na motyw w pięciu krokach

1. Z karty koncepcji wybierz odcień tła (ciepły 85, chłodny 250, neutralny z chromą 0,005) i odcień akcentu.
2. Wpisz `:root`: `background` L 0,975–0,985; `foreground` L 0,22–0,26 w odcieniu akcentu; `muted-foreground`
   L ≤ 0,45; `border` L 0,88–0,90; `input` L 0,58–0,62; `ring` L 0,50.
3. Wpisz `.dark` według reguł wyżej.
4. `python3 -I scripts/kontrast-tokenow.py src/index.css` do kodu 0. Przy `ŹLE` zmieniaj luminancję `L`
   (pierwszy składnik oklch), nie odcień.
5. Zrzuty jasny i ciemny, obejrzenie: czy akcent jest w ≤ 3 miejscach.

## Gotowy motyw z `motyw-shadcn`

Program `motyw-shadcn` generuje komplet zmiennych z jednego z 42 presetów albo z koloru marki
(`motyw-shadcn modern-minimal --glowny '#0b5fff' -o motyw.css`). Ograniczenia, które sprawdziłeś:
`--glowny` nie zmienia `--primary-foreground` (biały tekst na jasnym kolorze marki przegrywa kontrast),
a presety mają własne słabe pary (np. biały na `destructive`). Po wygenerowaniu zawsze `kontrast-tokenow.py`
(czyta zapis `oklch` bezpośrednio, więc nie trzeba przełączać na `--format hex`). Preset daje poprawny
punkt wyjścia, ale **to nie jest koncepcja**: odcień tła, kroje i promień nadal wynikają z karty.

## Typowe błędy

| Błąd | Skutek | Naprawa |
|---|---|---|
| zmiana koloru w `button.tsx` | `add --overwrite` ją kasuje; drugi przycisk ma inny kolor | zmień `--primary` albo zrób opakowanie |
| `bg-blue-600` w ekranie | omija motyw, nie reaguje na tryb ciemny | token albo nowa rodzina tokenów |
| `dark:bg-zinc-900` w każdym komponencie | kolor ciemny w 40 miejscach, rozjazd | tokeny `.dark` |
| nowy token tylko w `:root` | w ciemnym zostaje jasny | trzy miejsca |
| `--radius` zmieniony, a komponenty z `rounded-xl` na sztywno | niespójne rogi | używaj mnożników, nie stałych |
| kroje bez `latin-ext` | polskie znaki w kroju zastępczym | `@fontsource-variable/*` |
| akcent w 12 miejscach | akcent traci znaczenie | jedna akcja główna, reszta `outline` i `ghost` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `shadcn` · danaco-id-1102 · plik `references/themes-and-tokens.md`
