---
name: storybook
description: "Storybook 10.6 — katalog komponentów UI projektu (React/Vue/Svelte/Angular przez Vite) ze statycznym eksportem do akceptacji przez klienta. Uczy pisania dobrych stories (CSF3: `args`, `argTypes`, macierz wariantów i stanów, motyw ciemny przez `globals` i dekorator, style projektu w `preview.tsx`), a potem automatycznej kontroli każdego wariantu: zrzuty wszystkich stories z `index.json` przez `shot-scraper multi` i audyt dostępności `achecker` na `iframe.html?id=…` z odfiltrowaniem reguł stronowych. Sprawdzone na projekcie shadcn (Vite+React): `init` 8,6 s, `build` 1,9 s. Najważniejsza pułapka: po `init` tylko `npx storybook …`. Sięgaj po ten skill przy „katalog komponentów marki”, „pokaż klientowi warianty”, „zrzuty wszystkich stanów komponentu”, „kontrola dostępności komponentów”. Lżejsze katalogi → `ladle` (React), `histoire` (Vue) w `narzedzia-systemu-projektowego-web`; dodawanie komponentów → `shadcn`."
license: Storybook i dodatki — MIT.
---

# storybook — katalog komponentów i kontrola wariantów

## 1. Do czego i kiedy

Storybook renderuje każdy komponent w izolacji, w zadanych stanach („stories”), z dokumentacją
generowaną z typów (`autodocs`), panelem kontrolek i dodatkami (dostępność, testy). `storybook
build` daje statyczny katalog — do wysłania klientowi albo do automatycznych zrzutów.

Kiedy NIE: dodawanie komponentów (`shadcn`); szybki katalog React bez konfiguracji (`ladle`, 0,46 MB
wyniku zamiast kilku MB); build aplikacji (`vite build`); komponent mocno zależny od routera lub
globalnego stanu bez dekoratorów — najpierw rozdziel logikę od widoku.

## 2. Na serwerze

| Element | Wartość (sprawdzone 02.10.2026) |
|---|---|
| Polecenie globalne | `/danaco-nexus/danaco-programs/bin/storybook` → `storybook@10.6.0` (tylko do `init`) |
| Po `init` | **`npx storybook …`** z katalogu projektu (wersja z `node_modules` projektu) |
| `init` | `storybook init --yes --no-dev --features docs a11y` — 8,6 s, sieć (npm) |
| `build` | `npx storybook build -o sb --quiet` — 1,9 s |

Globalne `storybook build` po `init` kończy się kodem 1 i `ERR_MODULE_NOT_FOUND` — szuka
`@storybook/react-vite` przy globalnej instalacji, a `init` zainstalował go w projekcie.

## 3. Wiedza: dobre stories

1. **Story = stan, który ktoś musi zobaczyć**: warianty API (`variant`, `size`), stany (wyłączony,
   ładowanie, błąd walidacji), treść skrajna (długi tekst, puste dane, polskie znaki), motywy
   (jasny/ciemny), szerokości (telefon/komputer). Nie dubluj stanów, których produkt nie ma.
2. **`args` zamiast zakodowanych wartości** — kontrolki w panelu i dokumentacja działają same;
   `argTypes` z listą opcji zamiast wolnego tekstu.
3. **Kontekst przez dekoratory**: style projektu (`import "../src/index.css"` w `preview.tsx`),
   motyw, dostawcy (router, i18n, zapytania) — bez tego komponenty shadcn wyglądają jak gołe HTML.
4. **Nazwy czytelne dla klienta**: `title: "Marka/Przycisk"`, eksporty `Glowny`, `Wylaczony`,
   `DlugiTekst` → identyfikatory `marka-przycisk--dlugi-tekst`.
5. **Każda story przechodzi kontrolę**: zrzut (regresja) i dostępność (rozdz. 4).

## 4. Przepisy (sprawdzone 02.10.2026 na projekcie z `shadcn init -t vite -b base -p nova`)

### Przepis 1. Inicjalizacja i porządek

```bash
storybook init --yes --no-dev --features docs a11y       # .storybook/main.ts z addon-a11y i addon-docs
rm -r src/stories                                        # przykłady z init (Button/Header/Page) — nie są komponentami projektu
```

Komponenty dodane wcześniej (np. przez `shadcn add`) **nie** pojawiają się w katalogu same —
Storybook pokazuje tylko to, co ma plik `*.stories.tsx`.

### Przepis 2. `preview.tsx`: style projektu, motyw ciemny, dostępność jako błąd

```tsx
import type { Preview } from "@storybook/react-vite"
import "../src/index.css"                                  // Tailwind i zmienne motywu projektu

const preview: Preview = {
  globalTypes: { motyw: { description: "Motyw", toolbar: { title: "Motyw", items: ["jasny", "ciemny"], dynamicTitle: true } } },
  initialGlobals: { motyw: "jasny" },
  decorators: [
    (Story, { globals }) => {
      document.documentElement.classList.toggle("dark", globals.motyw === "ciemny")
      return <div className="bg-background p-6 text-foreground"><Story /></div>
    },
  ],
  parameters: { a11y: { test: "error" } },                 // naruszenia a11y oznaczane jako błąd
}
export default preview
```

Sprawdzone: zrzut story z `globals: { motyw: "ciemny" }` ma tło `srgb(10,10,10)`, domyślny —
`srgb(255,255,255)`.

### Przepis 3. Stories z macierzą wariantów

```tsx
// src/components/ui/button.stories.tsx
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
export const Destrukcyjny: Story = { args: { variant: "destructive", children: "Usuń zamówienie" } }
export const Wylaczony: Story = { args: { disabled: true } }
export const DlugiTekst: Story = { args: { children: "Zamów ekspres z bezpłatną dostawą jutro do 12:00" } }
export const Ciemny: Story = { globals: { motyw: "ciemny" } }
```

```bash
npx storybook build -o sb --quiet            # 1,9 s, „Storybook build completed successfully”
jq -r '.entries | to_entries[] | "\(.value.type) \(.key)"' sb/index.json
# docs marka-przycisk--docs, story marka-przycisk--glowny, …--obrys, …--destrukcyjny, …--wylaczony, …--dlugi-tekst, …--ciemny
```

### Przepis 4. Zrzuty wszystkich stories

```bash
(cd sb && python3 -m http.server 18141 --bind 127.0.0.1 &)
jq -r '.entries[] | select(.type=="story") | .id' sb/index.json > id.txt
python3 - <<'EOF'
ids = open('id.txt').read().split()
with open('zrzuty.yml', 'w') as f:
    for i in ids:
        f.write(f"- output: zrzuty/{i}.png\n  url: http://127.0.0.1:18141/iframe.html?id={i}&viewMode=story\n"
                f"  selector: '#storybook-root'\n  padding: 8\n  wait_for: \"document.querySelector('#storybook-root > *')\"\n")
EOF
mkdir -p zrzuty && shot-scraper multi zrzuty.yml --silent </dev/null      # 6 zrzutów w 4,1 s
```

`iframe.html?id=…&viewMode=story` to sama story bez interfejsu Storybooka — właściwy adres do zrzutów
i audytów. Zrzuty zestaw z poprzednią wersją przez `odiff` (skill `shot-scraper`, przepis regresji).

### Przepis 5. Dostępność każdej story (achecker) i filtr reguł stronowych

```bash
for i in $(cat id.txt); do
  achecker --outputFolder "ach/$i" --outputFormat json --reportLevels violation \
    "http://127.0.0.1:18141/iframe.html?id=$i&viewMode=story" >/dev/null
done
```

Wynik dla przycisków: 2 naruszenia na story, zawsze te same — `aria_content_in_landmark`
i `skip_main_exists` (96–97 testów zaliczonych). To reguły **całej strony** (landmarki, link
„przejdź do treści”), które w izolowanej ramce story zawsze się odpalą; odfiltruj je przy ocenie
komponentu i zostaw dla audytu stron aplikacji. Pozostałe naruszenia (kontrast, nazwy dostępne,
role) dotyczą komponentu — to realne błędy. W przeglądarce te same kontrole pokazuje panel
„Accessibility” (`addon-a11y`, silnik axe).

## 5. Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `ERR_MODULE_NOT_FOUND … @storybook/react-vite` | globalny `storybook build` | `npx storybook build` |
| komponenty bez stylów | brak importu CSS projektu w `preview.tsx` | `import "../src/index.css"` |
| w katalogu tylko przykłady | brak `*.stories.tsx` dla komponentów projektu | dopisz stories; usuń `src/stories` |
| motyw ciemny bez efektu | klasa `dark` nie ustawiana | dekorator z `globals` (przepis 2) |
| każda story ma `skip_main_exists` | reguła stronowa w izolowanej ramce | filtr reguł stronowych |
| ostrzeżenie Vite o chunkach > 500 kB | silnik Storybooka | nieszkodliwe dla katalogu |
| `Could not resolve the postinstall hook of @storybook/addon-docs` przy `init` | hak instalacyjny | nieszkodliwe, dodatek działa |

## 6. Łączenie z innymi programami

| Program / skill | Rola |
|---|---|
| `shadcn` | komponenty, których warianty katalogujesz |
| `shot-scraper`, `odiff` | zrzuty i regresja wariantów |
| `achecker` | dostępność każdej story |
| `narzedzia-systemu-projektowego-web` | `ladle`/`histoire` (lżejsze katalogi), kontrast motywu |
| `caddy` | publikacja katalogu `sb/` jako strony statycznej |

## 7. Licencja

Storybook 10 i dodatki (`addon-docs`, `addon-a11y`, `react-vite`) — MIT.
