---
name: shadcn
description: "Wstawia komponenty shadcn/ui jako kod do projektu React z Tailwind 4 (CLI shadcn 4.21, styl base-nova na Base UI): init projektu bez pytań, add z podglądem różnic przed aktualizacją, przegląd i wyszukiwanie rejestrów, własny rejestr komponentów marki budowany offline (shadcn build), info o konfiguracji cudzego projektu. Używaj zawsze, gdy zadanie brzmi: nowy projekt React lub Vite z shadcn, dodaj komponent shadcn (button, card, dialog, formularz), zaktualizuj komponenty bez utraty zmian, rejestr komponentów marki, także gdy użytkownik nie wymienia shadcn."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom; init, add, view i search wymagają sieci"
metadata:
  danaco-id: danaco-id-1102
  program: shadcn
  dziedzina: web
  plik: SKILL.md
  wersja-programu: "4.21.1"
---

# shadcn — komponenty jako kod w projekcie

shadcn/ui nie jest biblioteką w `node_modules`: `shadcn add button` **kopiuje kod** komponentu do
`src/components/ui/button.tsx`. Masz pełną kontrolę nad kodem, a aktualizacja to ponowne `add`
z nadpisaniem. Styl `base-nova` (`-b base -p nova`) opiera się na `@base-ui/react`, warianty na
`class-variance-authority`, kolory na zmiennych CSS (`--primary`, `--ring`…) w `src/index.css`.
CLI to pakiet `shadcn` 4.21.1 w `kod/node`.

## Kiedy shadcn, a kiedy inny program

- **shadcn** — projekt React (Vite, Next, React Router, Astro, Laravel) na komponentach shadcn/ui.
- **motyw-shadcn** — zmienne CSS motywu w kolorach marki z kontrolą kontrastu.
- **bloki-ui** — gotowe sekcje stron; **storybook** — katalog wariantów komponentów.
- Projekt bez Reacta albo gotowa biblioteka do `npm install` (MUI, Ant) — inny model pracy.

## Zasady pracy

1. **Marka w zmiennych CSS i opakowaniach, nie w `ui/*`.** `add --overwrite` przywraca plik
   z rejestru i kasuje lokalne zmiany (próba: dopisane `ring-2` w `button.tsx` zniknęło). Własne
   komponenty buduj jako opakowania (`PrzyciskZamow` używa `Button`).
2. **`init` i `add` bez pełnych odpowiedzi kończą się kodem 0, nic nie tworząc.** `-y` pomija tylko
   pytania tak/nie, nie wybory z listy: `init` bez `-t -b -p --no-monorepo` i `add` poza projektem
   z `components.json` czekają na wybór i po EOF wychodzą z sukcesem. Zawsze sprawdzaj
   `components.json` i utworzone pliki.
3. **Przed aktualizacją `add … --dry-run --diff`.** Bez `--overwrite` zmieniony plik wywołuje pytanie
   o nadpisanie: w terminalu proces wisi, z `</dev/null` kończy się kodem 0 bez zmiany pliku.
   W automatyzacji zawsze `timeout` i `</dev/null`.
4. **`shadcn info` jako pierwszy krok na cudzym projekcie** — framework, wersja Tailwind, styl,
   aliasy, rejestry; brak `components.json` widać od razu.
5. **Sieć jest potrzebna** dla `init` (npm, ok. 30 s i 295 MB `node_modules`), `add`, `view`,
   `search`; `build` rejestru działa offline.
6. **Pola dotyku:** domyślny przycisk ma `h-8` (32 px), `lg` — `h-9`; główne akcje na ekranach
   dotykowych celuj w 44 px (`min-h-11`).

## Przepisy

Rejestr komponentów marki zbudowany offline: plik elementu z kodem i zależnością od `button`:

```bash przepis
cp -r "$SKILL_DIR/assets/rejestr" rejestr && cd rejestr
shadcn build > build.log 2>&1
ls public/r
python3 -c "import json; d=json.load(open('public/r/przycisk-zamow.json')); print(d['registryDependencies'], 'min-h-11' in d['files'][0]['content'])"
# oczekiwane: przycisk-zamow.json
# oczekiwane: registry.json
# oczekiwane: ['button'] True
```

Przegląd rejestru `@shadcn` bez projektu i cichy sukces `add` poza projektem:

```bash przepis
timeout 60 shadcn view button > button.json
python3 -c "import json; d=json.load(open('button.json'))[0]; print(d['name'], d['files'][0]['path'].endswith('button.tsx'))"
timeout 60 shadcn search @shadcn -q card | grep -m1 -o '@shadcn/card (ui)'
timeout 60 shadcn add button -y < /dev/null > add.log 2>&1 && echo "add: kod $?"
ls src 2> /dev/null || echo "add: brak plików"
# oczekiwane: button True
# oczekiwane: @shadcn/card (ui)
# oczekiwane: add: kod 0
# oczekiwane: add: brak plików
```

Projekt Vite bez pytań, nowe komponenty i podgląd różnic przed nadpisaniem zmienionego pliku:

```bash przepis
# limit: 600
timeout 500 nice -n 10 shadcn init -t vite -b base -p nova -n app --no-monorepo -y < /dev/null > init.log 2>&1
cd app && grep -o '"style": "base-nova"' components.json
timeout 120 shadcn add card input -y < /dev/null > add.log 2>&1 && ls src/components/ui | tr '\n' ' '; echo
sed -i 's|bg-primary text-primary-foreground|bg-primary text-primary-foreground ring-2|' src/components/ui/button.tsx
timeout 60 shadcn add button --dry-run --diff < /dev/null 2>&1 | sed 's/\x1b\[[0-9;]*m//g' | grep -c -- '-.*ring-2'
# oczekiwane: "style": "base-nova"
# oczekiwane: button.tsx card.tsx input.tsx
# oczekiwane: 1
```

## Polecenia

| Polecenie | Działanie |
|---|---|
| `init -t vite\|next\|start\|react-router\|laravel\|astro -b base -p nova -n NAZWA --no-monorepo -y` | nowy projekt bez pytań |
| `add KOMPONENT… [-y] [--overwrite] [--dry-run --diff]` | kod komponentów do `src/components/ui` |
| `view NAZWA`, `search @rejestr -q fraza`, `docs NAZWA` | przegląd rejestru bez projektu |
| `info` | wykryta konfiguracja projektu |
| `build` | `registry.json` → `public/r/*.json` (rejestr marki, offline) |

Rejestr marki publikuje się jako statyczne pliki `public/r/*.json`; w projektach klientów
`"registries": {"@marka": "https://ui.marka.example/r/{name}.json"}` w `components.json`
i `shadcn add @marka/przycisk-zamow`. Kolory marki dopisz na końcu `src/index.css` (motyw z
`motyw-shadcn`, kontrast sprawdzony).

## Weryfikacja wyniku

`npx tsc -b` bez błędów, `npx vite build` z rozmiarem JS i CSS porównanym z poprzednim, audyt
dostępności podglądu (`achecker` albo `pa11y` na `vite preview`: 0 naruszeń — formularz z `Label
htmlFor` i `Input id` przechodzi), `vnu` na DOM po renderze, zrzuty jasny i ciemny (`shot-scraper`).

## Pliki paczki

- `assets/rejestr/registry.json` — wzór rejestru marki z jednym komponentem zależnym od `button`;
  skopiuj do repozytorium biblioteki komponentów klienta.
- `assets/rejestr/registry/marka/przycisk-zamow.tsx` — komponent marki jako opakowanie `Button`
  z polem dotyku 44 px.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `shadcn` · danaco-id-1102 · plik `SKILL.md`
