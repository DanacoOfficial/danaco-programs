---
skill: storybook
danaco-id: danaco-id-1108
program: storybook
plik: references/stories-and-verification.md
temat: "Stories CSF dla React i shadcn, preview z motywem ciemnym i stylami projektu, audyt dostępności każdej story"
---

# Stories, preview i kontrola dostępności

Kiedy czytać ten plik: gdy katalogujesz komponenty React (np. shadcn na Vite), potrzebujesz motywu
ciemnego i stylów projektu w każdej story albo audytujesz dostępność wszystkich wariantów.
Przykłady sprawdzono 02.10.2026 na projekcie z `shadcn init -t vite` (init 8,6 s, build 1,9 s).

## Inicjalizacja dla React i Vite

```bash
storybook init --yes --no-dev --features docs a11y
rm -r src/stories
```

`--features docs a11y` dodaje dokumentację generowaną z typów i panel dostępności (silnik axe).
Komunikat `Could not resolve the postinstall hook of @storybook/addon-docs` jest nieszkodliwy.

## preview.tsx — style projektu i motyw ciemny

```tsx
import type { Preview } from "@storybook/react-vite"
import "../src/index.css"

const preview: Preview = {
  globalTypes: { motyw: { description: "Motyw", toolbar: { title: "Motyw", items: ["jasny", "ciemny"], dynamicTitle: true } } },
  initialGlobals: { motyw: "jasny" },
  decorators: [
    (Story, { globals }) => {
      document.documentElement.classList.toggle("dark", globals.motyw === "ciemny")
      return <div className="bg-background p-6 text-foreground"><Story /></div>
    },
  ],
  parameters: { a11y: { test: "error" } },
}
export default preview
```

Zrzut story z `globals: { motyw: "ciemny" }` miał tło `srgb(10,10,10)`, domyślny `srgb(255,255,255)`.
`a11y.test: "error"` oznacza naruszenia dostępności jako błąd w panelu i testach.

## Stories z macierzą wariantów

```tsx
import type { Meta, StoryObj } from "@storybook/react-vite"
import { Button } from "./button"

const meta = {
  title: "Marka/Przycisk", component: Button, tags: ["autodocs"],
  args: { children: "Zamów ekspres" },
  argTypes: {
    variant: { control: "select", options: ["default", "outline", "secondary", "ghost", "destructive", "link"] },
    size: { control: "select", options: ["default", "xs", "sm", "lg"] },
  },
} satisfies Meta<typeof Button>
export default meta
type Story = StoryObj<typeof meta>

export const Glowny: Story = {}
export const Obrys: Story = { args: { variant: "outline" } }
export const Wylaczony: Story = { args: { disabled: true } }
export const DlugiTekst: Story = { args: { children: "Zamów ekspres z bezpłatną dostawą jutro do 12:00" } }
export const Ciemny: Story = { globals: { motyw: "ciemny" } }
```

Identyfikatory w `index.json`: `marka-przycisk--glowny`, `marka-przycisk--dlugi-tekst` itd.
(tytuł i eksport zamienione na małe litery z łącznikami).

## Dostępność każdej story

```bash
for id in $(python3 -c 'import json; [print(k) for k, v in json.load(open("sb/index.json"))["entries"].items() if v["type"] == "story"]'); do
  achecker --outputFolder "dostepnosc/$id" --outputFormat json --reportLevels violation \
    "http://127.0.0.1:6006/iframe.html?id=$id&viewMode=story" > /dev/null
done
```

W izolowanej ramce story zawsze odpalają się dwie reguły całej strony: `aria_content_in_landmark`
i `skip_main_exists`. Odfiltruj je przy ocenie komponentu (zostaw dla audytu stron aplikacji);
pozostałe naruszenia — kontrast, nazwy dostępne, role — to realne błędy komponentu.

## Publikacja katalogu

Katalog `sb/` to strona statyczna: za Caddy (`file_server`) albo dowolny hosting. Dla klienta
z ograniczonym dostępem dodaj uwierzytelnienie po stronie serwera WWW, nie w Storybooku.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `storybook` · danaco-id-1108 · plik `references/stories-and-verification.md`
