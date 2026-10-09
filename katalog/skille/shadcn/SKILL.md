---
name: shadcn
description: "shadcn CLI 4.21 — komponenty shadcn/ui wstawiane jako kod do repozytorium projektu (React + Tailwind 4; styl `base-nova` na Base UI), rejestry (`@shadcn`, zewnętrzne, własny rejestr marki przez `shadcn build`), aktualizacje z podglądem różnic (`add --dry-run --diff`), serwer MCP. Uczy, jak budować na shadcn tak, żeby marka i aktualizacje się nie gryzły: kolory marki w zmiennych CSS (nie w plikach `ui/*`), własne komponenty jako opakowania, kontrola kontrastu i dostępności (achecker: 0 naruszeń, 96 testów zaliczonych), rozmiary pól dotyku, pułapki nieinteraktywnego `init`/`add` (cichy sukces bez plików, zawieszenie na pytaniu o nadpisanie). Sięgaj po ten skill przy „nowy projekt React/Vite z shadcn”, „dodaj komponent shadcn”, „rejestr komponentów marki”, „zaktualizuj komponenty shadcn”. Gotowy motyw z koloru → `narzedzia-systemu-projektowego-web` (`motyw-shadcn`); katalog wariantów → `storybook`/`ladle`."
---

# shadcn — komponenty jako kod w projekcie

## 1. Model pracy

shadcn/ui nie jest biblioteką z `node_modules`: `shadcn add button` **kopiuje kod** komponentu do
`src/components/ui/button.tsx`. Masz pełną kontrolę, ale aktualizacja to ponowne `add` (z
nadpisaniem). Styl `base-nova` (domyślny przy `-p nova`) opiera się na `@base-ui/react`, warianty
na `class-variance-authority`, kolory na zmiennych CSS (`--primary`, `--ring`…) w `src/index.css`.

Konsekwencje dla dobrej pracy:
1. **Marka w zmiennych CSS**, nie w plikach `ui/*` — wtedy `add --overwrite` nie zgubi marki.
2. **Własne komponenty jako opakowania** (`PrzyciskZamow` używa `Button`), nie edycja `ui/button.tsx`.
3. **Przed każdą aktualizacją** `add … --dry-run --diff` i decyzja per plik.
4. **Kontrast i dostępność sprawdzone po zmianie koloru** (rozdz. 4).
5. Rozmiary pól dotyku: domyślny przycisk ma `h-8` (32 px), `lg` — `h-9` (36 px); WCAG 2.2 AA wymaga
   ≥ 24 px, na ekranach dotykowych celuj w 44 px (`min-h-11`) dla głównych akcji.

Kiedy NIE: projekt bez Reacta (wszystkie szablony renderują React); gotowa biblioteka do
`npm install` (MUI, Ant) — inny model; tylko katalog wariantów — `storybook`/`ladle`.

## 2. Na serwerze

| Element | Wartość (sprawdzone 02.10.2026) |
|---|---|
| Polecenie | `/danaco-nexus/danaco-programs/bin/shadcn` → pakiet `shadcn@4.21.0` w `/danaco-nexus/danaco-programs/kod/node` |
| Sieć | potrzebna dla `init`, `add`, `view`, `search` (rejestr i npm przez pośrednika); `build` działa offline |
| Szablony `init -t` | `next`, `start`, `vite`, `react-router`, `laravel`, `astro` |

## 3. Przepisy (sprawdzone 02.10.2026)

### Przepis 1. Nowy projekt bez pytań

```bash
shadcn init -t vite -b base -p nova -n app --no-monorepo -y     # 14,7 s: „Project initialization completed.”
test -f app/components.json && echo OK
```

`-y` pomija tylko potwierdzenia tak/nie, **nie** wybory z listy. Bez `--no-monorepo`, `-b` i `-p`
(albo `-d`) polecenie kończy się w ułamku sekundy **kodem 0, nie tworząc nic** (czeka na wybór,
którego nikt nie poda). Zawsze sprawdzaj `components.json` po `init`.

Wynik: Vite + React 19 + TypeScript + Tailwind 4, `components.json` (`style: base-nova`,
`iconLibrary: lucide`, aliasy `@/components`, `@/lib/utils`), `src/index.css` ze zmiennymi motywu
i fontem Geist, `src/components/ui/button.tsx`.

### Przepis 2. Komponenty i marka

```bash
cd app && shadcn add card dialog input label field -y      # 1,5 s; button pominięty („Skipped 1 file … identical”)
```

Kolory marki — dopisz na końcu `src/index.css` (po zmiennych szablonu):

```css
:root { --primary: #895737; --primary-foreground: #ffffff; --ring: #895737; --radius: 0.5rem; }
.dark { --primary: #e0a370; --primary-foreground: #1f1410; --ring: #e0a370; }
```

Pary sprawdź skryptem `references/kontrast_motywu.py` ze skilla
`narzedzia-systemu-projektowego-web` (dla `#895737`/biały: 6,03:1; dla jasnego `#c08552`/biały:
3,13:1 — za mało). W motywie ciemnym jasny akcent wymaga ciemnego tekstu na przycisku.

```bash
npx tsc -b && npx vite build      # 1,7 s: CSS 40,3 kB (gzip 7,8), JS 267 kB (gzip 87) dla formularza z Card/Input/Label/Button
npx vite preview --port 18140 --strictPort --host 127.0.0.1 &
achecker --outputFolder ach --outputFormat json --reportLevels violation,potentialviolation http://127.0.0.1:18140/
# counts: violation 0, potentialviolation 1 (style_color_misuse — do przeglądu ręcznego), pass 96
```

Formularz zbudowany poprawnie (`Label htmlFor` ↔ `Input id`, `type="email"`, `autoComplete`)
przechodzi audyt bez naruszeń; najczęstsze błędy wprowadza kod wokół komponentów (pola bez etykiet,
ikony bez nazw, kolory poza zmiennymi).

### Przepis 3. Aktualizacja z podglądem różnic

```bash
shadcn add button --dry-run --diff
# │ --- a/src/components/ui/button.tsx  +++ b/…  @@ … @@
# │ -        default: "bg-primary text-primary-foreground hover:bg-primary/90",   ← zmiana lokalna
shadcn add button --dry-run -y          # „src/components/ui/button.tsx (overwrite)” — co by się stało
```

Decyzja: zmiana lokalna ważna → przenieś ją do opakowania albo zmiennych CSS, potem `--overwrite`;
nieważna → `--overwrite`. Stare `shadcn diff` działa, ale jest przestarzałe.

### Przepis 4. Rejestr komponentów marki

```bash
mkdir -p registry/marka
# registry/marka/przycisk-zamow.tsx:
#   import { Button } from "@/components/ui/button"
#   export function PrzyciskZamow({ children = "Zamów" }) { return <Button size="lg" className="min-h-11 px-6">{children}</Button> }
cat > registry.json <<'EOF'
{ "$schema": "https://ui.shadcn.com/schema/registry.json", "name": "kawa", "homepage": "https://ui.kawa.example",
  "items": [{ "name": "przycisk-zamow", "type": "registry:component", "title": "Przycisk Zamów",
    "registryDependencies": ["button"],
    "files": [{ "path": "registry/marka/przycisk-zamow.tsx", "type": "registry:component" }] }] }
EOF
shadcn build                                    # 0,27 s → public/r/registry.json, public/r/przycisk-zamow.json
shadcn add ../rej/public/r/przycisk-zamow.json -y --overwrite    # w projekcie docelowym (ścieżka lub URL)
```

`registryDependencies: ["button"]` dociąga `button` z `@shadcn`. **Pułapka sprawdzona:** gdy
`button.tsx` w projekcie różni się od wersji rejestru, `add … -y` **zawiesza się** na pytaniu
o nadpisanie (próba: przerwana po 60 s przez `timeout`). Z `--overwrite` kończy się w 0,8 s —
i nadpisuje lokalną zmianę w `button.tsx` (próba: `hover:bg-primary/90` wróciło do `/80`). Stąd
zasada z rozdz. 1: zmiany marki poza `ui/*`. W automatyzacji zawsze `timeout` i `</dev/null`.
Rejestr publikuje się jako statyczne pliki (`public/r/*.json` na dowolnym serwerze, np. Caddy);
w projektach klientów: `"registries": {"@kawa": "https://ui.kawa.example/r/{name}.json"}` w
`components.json` i `shadcn add @kawa/przycisk-zamow`.

### Przepis 5. Przegląd bez projektu

```bash
shadcn view button                 # pełny registry-item JSON (kod, zależności), 0,4 s
shadcn search @shadcn -q card      # 60 pozycji (komponenty, przykłady, bloki)
shadcn docs button                 # link do dokumentacji i przykładów
shadcn info                        # wykryta konfiguracja projektu (framework, Tailwind, alias, styl)
```

`info` to pierwszy krok na cudzym projekcie: brak `components.json` widać od razu, zamiast trafić
na cichy sukces `add` (rozdz. 3, przepis 1).

## 4. Kontrola jakości projektu na shadcn

| Kontrola | Polecenie | Próg |
|---|---|---|
| typy | `npx tsc -b` | 0 błędów |
| budowa | `npx vite build` | sukces; rozmiar JS/CSS porównany z poprzednim buildem |
| kontrast motywu | `kontrast_motywu.py` | wszystkie pary tekstowe ≥ 4,5:1 |
| dostępność | `achecker` na `vite preview` | 0 naruszeń; potencjalne przejrzane |
| HTML | `vnu` na zrzuconym DOM (`shot-scraper html`) | 0 błędów z naszego kodu |
| wygląd | `shot-scraper` + `odiff` jasny/ciemny | brak nieoczekiwanych różnic |

## 5. Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `init`/`add` kończy się kodem 0, nic nie powstaje | pytanie z listy bez odpowiedzi | `-t -b -p --no-monorepo -y`; `test -f components.json` |
| `add` wisi | pytanie o nadpisanie zmienionego pliku | `--dry-run --diff`, potem `--overwrite` albo przeniesienie zmian |
| marka zniknęła po aktualizacji | kolory/klasy w `ui/*.tsx` | zmienne CSS i opakowania |
| biały tekst nieczytelny na przycisku | jasny kolor marki | ciemniejszy odcień albo ciemny `--primary-foreground` |
| `Skipped 1 file … use --overwrite` | plik identyczny lub istniejący | informacja, nie błąd |
| polecenia sieciowe nie działają | brak dostępu do rejestru/npm | `build` i praca na lokalnych plikach rejestru |

## 6. Łączenie z innymi programami

| Program / skill | Rola |
|---|---|
| `narzedzia-systemu-projektowego-web` | `motyw-shadcn`, `kontrast_motywu.py`, `kroj-zastepczy` |
| `storybook`, `ladle` | katalog wariantów komponentów marki |
| `vite` | budowa i podgląd |
| `achecker`, `vnu`, `shot-scraper`, `odiff` | kontrola jakości (rozdz. 4) |
| `pocketbase`, `python-web` | backend dla formularzy |

## 7. Licencja

shadcn CLI i kod komponentów shadcn/ui — MIT; Base UI — MIT; lucide — ISC.
