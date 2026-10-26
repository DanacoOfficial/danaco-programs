---
skill: shadcn
danaco-id: danaco-id-1102
program: shadcn
plik: references/radix-czy-base.md
temat: "Baza komponentów shadcn: radix (radix-ui) czy base (@base-ui/react): różnice w API, które łamią przenoszony kod, i reguły wyboru"
---

# Radix czy Base UI

Kiedy czytać ten plik: przy `shadcn init` (wybór `-b`), przy przenoszeniu kodu między projektami albo
gdy kompilator zgłasza `asChild`, `onCloseAutoFocus` lub `indeterminate`, a kod „wyglądał dobrze”.
`shadcn init -b radix -p nova` daje styl `radix-nova` (pakiet `radix-ui`), `-b base -p nova` — `base-nova`
(`@base-ui/react` 1.9.0); trzecia baza to `aria`. Sprawdzone: wzór `faktury` zbudowany z `--baza base`
**nie kompiluje się** bez zmian — tabela niżej to lista rozbieżności z tego uruchomienia.

## Reguła wyboru

- **Domyślnie `radix`.** Najwięcej przykładów, `asChild` znane, wzorce i rejestry zewnętrzne zwykle
  na nim. Wzór paczki i skrypty (`dostepnosc-klawiatury.mjs`, role) sprawdzono na Radix.
- `base` — gdy projekt już go używa albo klient tego wymaga. Nie mieszaj baz w jednym projekcie.
- Wybór jest przy `init`; zmiana bazy później to przepisanie `ui/*` (`add --overwrite` w innej bazie).

## Różnice, które łamią kod

| Obszar | Radix (`radix-ui`) | Base UI (`@base-ui/react`) |
|---|---|---|
| zmiana elementu wyzwalacza | `<DropdownMenuTrigger asChild><Button/></DropdownMenuTrigger>` | `<DropdownMenuTrigger render={<Button/>}>` |
| powrót fokusu po zamknięciu | `onCloseAutoFocus={(e) => { e.preventDefault(); … }}` na `…Content` | `finalFocus` na `Popup` (ref, element albo funkcja) |
| `Checkbox` stan pośredni | `checked="indeterminate"` | osobny prop `indeterminate` |
| `Select` | etykieta wartości z dzieci `SelectItem` | dane `items` w `Select` (prop `items` w `SelectRoot`) do etykiety wybranej wartości |
| import | `import { Dialog } from "radix-ui"` | `import { Dialog } from "@base-ui/react/dialog"` |

## Co jest wspólne

Tokeny, `index.css`, `@theme inline`, `cn`, `cva`, klasy semantyczne, `Field`, `Table`, `Sidebar`, ikony
`lucide-react` i cały wzór wyglądu. Przeniesienie ekranu między bazami to wymiana kilkunastu wywołań
(wyzwalacze, fokus, `Checkbox`, `Select`), nie przepisanie stylu.

## Kontrola po przeniesieniu

1. `npx --no-install tsc -b` — wypisze każde użycie `asChild`, `onCloseAutoFocus`, `indeterminate`.
2. `dostepnosc-klawiatury.mjs` — rola, uwięzienie fokusu, Escape, powrót fokusu muszą przejść tak samo.
3. Zrzuty: animacje wejścia i rozmiary nakładek bywają różne. Atrybuty stanu nie są różnicą: `shadcn/tailwind.css` definiuje wariant `data-open:`, który łapie zarówno `data-state="open"` (Radix), jak i `data-open` (Base UI).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `shadcn` · danaco-id-1102 · plik `references/radix-czy-base.md`
