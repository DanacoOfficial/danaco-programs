---
name: motyw-shadcn
description: "Generuje motyw shadcn/ui w kolorach marki: zmienne CSS trybu jasnego i ciemnego z @theme inline dla Tailwind 4 (albo @layer base dla Tailwind 3) z jednego z 42 presetów tweakcn albo z własnego pliku JSON, z kolorem głównym marki, promieniem i krojem; skrypt paczki sprawdza kontrast WCAG par tekst–tło motywu. Używaj zawsze, gdy zadanie brzmi: motyw shadcn w kolorach marki, globals.css dla nowego projektu, warianty motywu do akceptacji klienta, ciemny tryb, czy przyciski w kolorze marki są czytelne, także gdy użytkownik nie wymienia tweakcn."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1093
  program: motyw-shadcn
  dziedzina: web
  plik: SKILL.md
  wersja-programu: "a3b47b3"
---

# motyw-shadcn — motyw shadcn/ui z koloru marki

Komponenty shadcn/ui czytają kolory, promienie i kroje ze zmiennych CSS (`--background`,
`--primary`, `--primary-foreground`, `--radius`…) w `:root` i `.dark`. `motyw-shadcn` (skrypt Node
w `web/motyw-shadcn`, presety tweakcn z rewizji `a3b47b3`) wypisuje komplet tych zmiennych (149
wierszy dla obu trybów) z presetu albo pliku JSON i podmienia kolor główny na kolor marki.

## Kiedy motyw-shadcn, a kiedy inny program

- **motyw-shadcn** — nowy projekt na shadcn/ui w kolorach marki, kilka wariantów motywu do akceptacji.
- **shadcn** — dodawanie komponentów do projektu (czytają zmienne z tego motywu).
- **dembrandt**, **dembrandt-mcp** — tokeny wyciągnięte z istniejącej strony klienta.
- **apca-kontrast** — czytelność tekstu według APCA, gdy WCAG 2 to za mało.

## Zasady pracy

1. **`--glowny` nie zmienia `--primary-foreground`.** Podmienia `--primary`, `--ring` i
   `--sidebar-primary` (w obu trybach, chyba że podasz `--glowny-ciemny`), a biały tekst przycisku
   zostaje. Na jasnym kolorze marki to porażka WCAG (`#ffffff` na `#c08552`: 3,13:1). Zawsze
   sprawdź motyw `scripts/kontrast-motywu.py` (wymaga `--format hex`).
2. **Naprawa kontrastu:** ciemniejszy odcień marki w trybie jasnym (`#895737`: 6,03:1); w trybie
   ciemnym z jasnym akcentem zmień `primary-foreground` na ciemny przez plik JSON (`--json`, edycja,
   ponowne wywołanie z plikiem) — `#1f1410` na `#e0a370`: 8,27:1. Presety mają też własne słabe
   pary (`modern-minimal`: biały na `destructive` `#ef4444` — 3,76:1); poprawiaj je w tym samym JSON.
3. **`-o app/globals.css` nadpisuje cały plik** razem z `@import "tailwindcss"`; własne style
   przenieś wcześniej albo pisz do osobnego pliku.
4. **Tailwind 4 domyślnie** (`@import "tailwindcss"`, `@custom-variant dark`, `@theme inline`);
   projekt na Tailwind 3 wymaga `--tailwind 3` (`@tailwind base` i `@layer base`).
5. **W pliku produkcyjnym zostań przy `oklch`** (domyślne); `--format hex` służy kontroli i ludziom.
6. **`border` poniżej 3:1 jest dopuszczalny dla obramowań dekoracyjnych** (karty), ale nie dla pól
   formularza — ich granica musi być widoczna (WCAG 1.4.11).

## Przepisy

Lista presetów i motyw z kolorem marki: kontrola kontrastu wykrywa biały tekst na jasnym kolorze:

```bash przepis
motyw-shadcn --lista | grep -c ''
motyw-shadcn modern-minimal --glowny '#c08552' --format hex -o motyw.css > /dev/null
grep -o -- '--primary: #c08552;' motyw.css | head -1
python3 "$SKILL_DIR/scripts/kontrast-motywu.py" motyw.css > kontrast.txt || echo "kod $?"
grep -m1 'primary-foreground' kontrast.txt | tr -s ' '
# oczekiwane: 42
# oczekiwane: --primary: #c08552;
# oczekiwane: kod 1
# oczekiwane: ŹLE tekst primary-foreground #ffffff na primary #c08552 3.13:1 (próg 4.5)
```

Naprawa: ciemniejszy odcień w trybie jasnym, ciemny tekst przycisku w trybie ciemnym przez JSON;
czerwony przycisk usuwania z presetu nadal wymaga poprawki tą samą drogą:

```bash przepis
motyw-shadcn modern-minimal --glowny '#895737' --glowny-ciemny '#e0a370' --json > motyw.json
python3 -c "import json; d=json.load(open('motyw.json')); d['dark'].update({'primary-foreground': '#1f1410', 'sidebar-primary-foreground': '#1f1410'}); json.dump(d, open('wlasny.json', 'w'))"
motyw-shadcn wlasny.json --format hex -o poprawiony.css > /dev/null
python3 "$SKILL_DIR/scripts/kontrast-motywu.py" poprawiony.css > kontrast.txt || echo "kod $? (destructive-foreground z presetu)"
grep -E ' (primary|destructive)-foreground' kontrast.txt | tr -s ' '
# oczekiwane: kod 1 (destructive-foreground z presetu)
# oczekiwane: ŹLE tekst destructive-foreground #ffffff na destructive #ef4444 3.76:1 (próg 4.5)
# oczekiwane: OK tekst primary-foreground #ffffff na primary #895737 6.03:1 (próg 4.5)
# oczekiwane: OK tekst primary-foreground #1f1410 na primary #e0a370 8.27:1 (próg 4.5)
```

Tailwind 3, promień i krój, błędna nazwa presetu:

```bash przepis
motyw-shadcn modern-minimal --tailwind 3 --promien 0.5rem --font-sans "Inter, sans-serif" > tw3.css
grep -m1 -o '@tailwind base;' tw3.css
grep -o -- '--radius: 0.5rem;' tw3.css | head -1
grep -o -- '--font-sans: Inter, sans-serif;' tw3.css | head -1
motyw-shadcn nieistnieje 2> blad.txt || cat blad.txt
# oczekiwane: @tailwind base;
# oczekiwane: --radius: 0.5rem;
# oczekiwane: --font-sans: Inter, sans-serif;
# oczekiwane: brak presetu "nieistnieje"
```

## Opcje

| Opcja | Działanie |
|---|---|
| `PRESET` albo `motyw.json` | preset tweakcn (`--lista`) albo plik `{"light": {...}, "dark": {...}}` z kluczami shadcn |
| `--glowny '#hex'`, `--glowny-ciemny '#hex'` | kolor główny (oba tryby albo osobno ciemny) |
| `--promien 0.75rem` | `--radius` dla wszystkich komponentów |
| `--font-sans "Rodzina, sans-serif"` | krój bezszeryfowy |
| `--format oklch\|hsl\|rgb\|hex` | zapis kolorów (domyślnie `oklch`) |
| `--tailwind 4\|3` | składnia arkusza |
| `--json` | zmienne jako JSON (do edycji i ponownego wywołania) |
| `-o plik.css` | zapis do pliku (na stdout wypisuje nazwę pliku) |

## Weryfikacja wyniku

`kontrast-motywu.py` na wersji `--format hex` z kodem 0 (wszystkie pary tekstowe od 4,5:1), wersja
produkcyjna w `oklch` z tymi samymi decyzjami, podgląd przycisku, karty i pola formularza w obu
trybach (np. `storybook` albo strona próbna i `shot-scraper`), kontrast APCA kluczowych par
(`apca-kontrast`).

## Pliki paczki

- `scripts/kontrast-motywu.py motyw.css` — kontrast WCAG par tekst–tło i elementów UI w trybie
  jasnym i ciemnym, kod 1 przy porażce pary tekstowej; uruchamiaj po każdej zmianie koloru marki.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `motyw-shadcn` · danaco-id-1093 · plik `SKILL.md`
