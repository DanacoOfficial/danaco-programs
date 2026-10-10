---
skill: designlang
danaco-id: danaco-id-1075
program: designlang
plik: references/pliki-wynikowe.md
temat: "Wykaz 35 plików wyniku, podpolecenia, opcje ekstrakcji i strony za logowaniem"
---

# Pliki wynikowe, podpolecenia i opcje

## Kiedy czytać ten plik

Gdy wybierasz, który plik wyniku trafi do projektu docelowego, dobierasz opcje ekstrakcji (tryb ciemny, więcej podstron, ruch, strony za logowaniem) albo szukasz podpolecenia do porównania i restylu.

## Pliki wyniku (pełna ekstrakcja, 35 pozycji)

Nazwa pliku to `prefiks-…`, gdzie prefiks ustawia `-n`.

| Plik | Do czego |
|---|---|
| `DESIGN.md`, `AGENT.md`, `design-language.md` | zwięzły opis systemu z metrykami do kontekstu agenta piszącego nowy widok |
| `design-tokens.json` | tokeny DTCG w warstwach `primitive` i `semantic`; wejście dla `designlang lint` |
| `variables.css`, `reset.css` | zmienne CSS i reset do projektu bez frameworka |
| `tailwind-v4.css`, `tailwind.config.js`, `theme.js`, `tokens.d.ts` | motyw Tailwind 4 i 3, obiekt motywu, typy tokenów |
| `shadcn-theme.css` | zmienne motywu shadcn; porównaj z programem `motyw-shadcn` |
| `figma-variables.json` | import zmiennych w Figmie |
| `wordpress-theme.json` | motyw blokowy WordPressa |
| `motion-tokens.json`, `motion.css`, `motion.gsap.js`, `motion.framer.js`, `motion.waapi.js`, `motion.one.js`, `motion.tailwind.js`, `motion.html` | ruch: czasy, krzywe, gotowe fragmenty dla bibliotek animacji |
| `gradients.css`, `gradients.json` | gradienty strony |
| `form-states.json`, `anatomy.tsx`, `library.json` | stany formularzy, anatomia komponentów, biblioteka komponentów |
| `intent.json`, `voice.json`, `visual-dna.json` | rola strony, ton wypowiedzi, charakter wizualny |
| `seo.json`, `stack-intel.json` | metadane SEO i rozpoznany stos |
| `mcp.json`, `prompts/` | konfiguracja serwera MCP i podpowiedzi dla narzędzi generujących (Cursor, v0, Claude, Lovable) |
| `preview.html`, `brand.html` | podgląd i księga marki do obejrzenia w przeglądarce |

## Podpolecenia

| Polecenie | Do czego | Pliki wyjściowe |
|---|---|---|
| `stats URL…` | jednoekranowe podsumowanie, bez plików | brak |
| `score URL` | kategorie jakości i lista problemów | brak |
| `grade URL` | karta oceny do pokazania klientowi | HTML, JSON, Markdown |
| `lint plik.json` | audyt lokalnego pliku tokenów; kod 1 przy błędach | brak (`--json` na stdout) |
| `diff A B` | różnice dwóch stron | `diff.md`, `diff.html` w `design-diff-output/` |
| `brands URL…` | porównanie wielu marek | HTML i Markdown |
| `battle A B` | pojedynek z oceną | HTML, JSON, Markdown |
| `pair A B` | połączenie osi dwóch systemów (kolory, typografia, odstępy, kształt, ruch) | pliki w `-o` |
| `theme-swap URL --primary #hex` | przekolorowanie wokół nowego koloru głównego; typografia i odstępy bez zmian | `prefiks.themeswap.*` |
| `remix URL --as słownik` | restyle w słowniku wizualnym (`--list` wypisuje dostępne, m.in. brutalist, swiss, editorial) | `prefiks.remix.słownik.html` |
| `clone URL` | startowy projekt Next.js z tokenami strony | katalog `cloned-design` |
| `site URL --max-pages N` | jeden system z wielu podstron | pliki jak pełna ekstrakcja |
| `sync URL -o katalog` | aktualizacja lokalnych tokenów względem żywej strony | zmiana w katalogu |
| `watch URL` | monitoring zmian projektu | historia |
| `history URL` | dotychczasowe pomiary strony | stdout |
| `mcp` | serwer MCP na stdio | brak |
| `doctor` | kontrola instalacji | brak |

`--no-history` jest opcją polecenia głównego, `stats --json` i pozostałe podpolecenia jej nie przyjmują.

## Opcje ekstrakcji

| Opcja | Efekt |
|---|---|
| `-o katalog`, `-n prefiks` | miejsce i prefiks plików |
| `--dark` | dodatkowo tryb ciemny |
| `--pages N`, `--depth N` | dodatkowe podstrony (cennik, dokumentacja, blog) |
| `--responsive`, `--responsive-shots` | punkty przełamania i zrzuty w czterech szerokościach |
| `--interactions`, `--deep-interact`, `--full` | stany `:hover`, `:focus`, menu i okna; `--full` włącza wszystko |
| `--motion-runtime` | rzeczywiste czasy animacji z `document.getAnimations()` |
| `--ignore-widgets`, `--ignore 'sel'`, `--selector 'sel'` | wyłączenie widżetów firm trzecich, usunięcie albo zawężenie do elementu |
| `--palette N` | kompresja palety do N odrębnych kolorów |
| `--wait ms`, `--width px`, `--height px` | opóźnienie po załadowaniu i rozmiar okna |
| `--json`, `--json-pretty` | surowy JSON na stdout zamiast plików (klucze m.in. `colors`, `typography`, `spacing`, `accessibility`, `score`) |
| `--perf` | Core Web Vitals i profil paczek |
| `--pdf`, `--paper`, `--landscape` | księga marki w PDF |

## Strony za logowaniem

`--cookie-file plik` przyjmuje JSON ciasteczek, stan sesji Playwrighta (`storageState`) albo `cookies.txt` w formacie Netscape. Plik sesji klienta trzymaj z prawami 600 poza repozytorium i usuń po pracy. `--header 'nazwa:wartość'` dodaje nagłówek, `--insecure` pomija błędy certyfikatu w środowiskach próbnych.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `designlang` · danaco-id-1075 · plik `references/pliki-wynikowe.md`
