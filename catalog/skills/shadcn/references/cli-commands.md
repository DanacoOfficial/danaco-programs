---
skill: shadcn
danaco-id: danaco-id-1102
program: shadcn
plik: references/cli-commands.md
temat: "CLI shadcn 4.21.1: init, add, diff, info, view, search, docs, apply, build, registry validate; pułapki automatyzacji (kod 0 bez efektu, pytania, overwrite), sieć, czas"
---

# Polecenia CLI i pułapki automatyzacji

Kiedy czytać ten plik: gdy uruchamiasz `shadcn` w skrypcie albo bez terminala, aktualizujesz komponenty
w cudzym projekcie albo `init`/`add` „przeszły”, a plików brak. Wersja sprawdzona: 4.21.1 (Node 26).

## Polecenia

| Polecenie | Działanie | Uwagi (sprawdzone) |
|---|---|---|
| `init -t vite -b radix -p nova -n APP --no-monorepo -y` | zakłada projekt Vite z React, Tailwind 4, `components.json`, `button`, `utils`, `theme-provider` | ok. 16 s i 279 MB `node_modules`; wymaga sieci; `-b base\|radix\|aria` |
| `add a b c -y [--overwrite]` | kopiuje komponenty i ich zależności (npm, inne komponenty) do `src/components/ui` | 3,7 s dla 38 komponentów; wymaga `components.json` |
| `add NAZWA --dry-run` | plan: pliki, zależności, ostrzeżenie o nadpisaniu | nic nie zapisuje |
| `add NAZWA --dry-run --diff` | różnice lokalny plik ↔ rejestr (`-` lokalne, `+` rejestr) | szum po formaterze (cudzysłowy w selektorach) jest normalny |
| `add ./public/r/x.json` | element z lokalnego pliku (własny rejestr) | rozwiązuje `registryDependencies` |
| `add @przestrzen/x` | element z rejestru z `components.json` → `registries` | |
| `info` | framework, wersja Tailwind, styl, baza, aliasy, kod presetu | pierwszy krok w cudzym projekcie |
| `view @shadcn/button`, `search @shadcn -q card`, `docs button --json` | przegląd rejestru bez instalacji | wymaga sieci |
| `apply PRESET --only theme,font` | zmienia motyw i kroje w istniejącym projekcie | nie zastępuje koncepcji |
| `preset decode KOD`, `preset info` | odczyt presetu projektu | `info` pokazuje kod presetu |
| `migrate --list` | migracje (kolor bazowy, biblioteka ikon) | |
| `eject` | wciela `shadcn/tailwind.css` do projektu i usuwa zależność `shadcn` | gdy projekt ma działać bez pakietu `shadcn` w `dependencies` |
| `build [registry.json] [-o public/r]` | buduje rejestr marki | offline |
| `registry validate [registry.json]` | walidacja schematu | **nie sprawdza** zależności, kolorów ani opisów — to robi `kontrola-rejestru.py` |
| `diff` | wycofane; użyj `add --diff` | |

## Pułapki automatyzacji

1. **Kod 0 nie dowodzi niczego.** `init` bez pełnych odpowiedzi i `add` poza projektem z `components.json`
   czekają na wybór i po EOF wychodzą kodem 0 bez plików. Po każdym `add` sprawdź istnienie plików
   (`szkielet-aplikacji.sh` to robi dla każdego komponentu z listy). `-y` pomija tylko pytania tak/nie.
2. **`</dev/null` i `timeout` zawsze.** Zmieniony plik wywołuje pytanie o nadpisanie; w terminalu proces
   wisi. `timeout 120 shadcn add … -y </dev/null`.
3. **`--overwrite` kasuje lokalne zmiany w `ui/*`.** Najpierw `add NAZWA --dry-run --diff`; marka
   żyje w tokenach i opakowaniach (`common-agent-mistakes.md`, sekcja „Edycje w `components/ui/*`”).
4. **`add` ostrzega o `TooltipProvider`.** Komunikat po `add tooltip` (przykład z Next) dotyczy `layout.tsx`;
   w Vite owiń aplikację w `main.tsx`. To samo `Toaster` (sonner) — raz, w `main.tsx`.
5. **`init` tworzy `index.html` z `lang="en"` i tytułem `vite-app`**, ikonę `vite.svg` i `App.tsx` z napisem
   „Project ready!”. Zmień przed pierwszym zrzutem; pomiar zgłasza `lang="en"` przy polskiej treści.
6. **Zależności z `add` trafiają do `package.json`** (`radix-ui`, `lucide-react`, `cmdk`, `sonner`,
   `next-themes`). Sprawdź, czy któryś jest zbędny, jeśli usuwasz komponent.
7. **`cn` pochodzi z pakietu `cn`** (`src/lib/utils.ts`: `export { cn } from "cn"`), scala klasy jak
   `tailwind-merge`; konflikty rozstrzyga ostatnia klasa.
8. **Sieć.** `init`, `add` z rejestru, `view`, `search`, `docs` wymagają dostępu do npm i rejestru;
   `build`, `registry validate` i `add ./plik.json` działają bez rejestru zewnętrznego (zależności npm nadal z npm).
9. **Projekt w `$TMPDIR`**, nie w `~` ani w `/danaco-nexus/danaco-programs`; po pracy usuń przez `rm`.
10. **Wersje.** `tsc -b` w projekcie Vite 8 / TypeScript 6; polecenia projektu przez `npx --no-install`, żeby nie
    pobierać innych kopii.

## Aktualizacja komponentów w istniejącym projekcie

```bash
shadcn info </dev/null                                        # co to za projekt
shadcn add button input dialog --dry-run --diff </dev/null    # co zmieniono lokalnie
# lokalne zmiany w tych plikach są celowe? przenieś je do tokenów/opakowań, potem:
shadcn add button input dialog -y --overwrite </dev/null
npx --no-install tsc -b && npx --no-install vite build        # nic się nie rozjechało
$SKILL_DIR/scripts/zrzuty-projektu.sh . wyniki                # wygląd nie zmienił się niezamierzenie
```

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `shadcn` · danaco-id-1102 · plik `references/cli-commands.md`
