---
name: tailwindcss
description: "Buduje arkusz CSS z klas Tailwind CSS v4 użytych w szablonach (samodzielna binarka 4.3, bez Node i bez npm w projekcie): skanuje HTML, szablony Zoli, Hugo, Jinja i Astro, generuje tylko użyte klasy, motyw w CSS przez @theme, minifikacja, tryb --watch, porządkowanie zapisów klas (canonicalize). Używaj zawsze, gdy zadanie brzmi: dodaj Tailwind do strony statycznej albo szablonów bez Node, zbuduj CSS z klas utility, kolory i kroje marki jako zmienne Tailwind, zmniejsz CSS do użytych klas, sprawdź, czy klasa trafia do arkusza, także gdy użytkownik nie wymienia Tailwind CLI."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1246
  program: tailwindcss
  dziedzina: web
  plik: SKILL.md
  wersja-programu: "4.3.3"
---

# tailwindcss — CSS z klas Tailwind bez Node

Samodzielny CLI Tailwind CSS v4 (binarka `tailwindcss-linux-x64`, 107 MB, wersja 4.3.3) zawiera
silnik Tailwinda, Lightning CSS do minifikacji i wykrywanie źródeł klas. Czyta plik wejściowy CSS
z `@import "tailwindcss";`, skanuje pliki projektu w poszukiwaniu nazw klas i zapisuje arkusz
zawierający tylko klasy faktycznie użyte. Konfiguracja v4 jest w CSS (`@theme`, `@source`,
`@utility`), nie w `tailwind.config.js`.

## Kiedy tailwindcss, a kiedy inny program

- **tailwindcss** — strona z `zola`, `hugo`, Jinja (Django, `wagtail`), czysty HTML; projekt bez
  `package.json`, gdzie CSS ma powstać jednym poleceniem.
- **vite** z wtyczką `@tailwindcss/vite` — aplikacja JS (React, Vue, Svelte) z własnym
  `node_modules`; tam Tailwind jest zależnością projektu.
- **astro-nowy** — Astro ma integrację Vite; samodzielny CLI użyj tylko, gdy szablon ma zostać bez
  dodatkowych pakietów.
- **motyw-shadcn**, **shadcn** — gotowe motywy i komponenty na zmiennych Tailwind.
- **stylelint** — kontrola jakości ręcznie pisanego CSS; tailwindcss niczego nie lintuje.

## Zasady pracy

1. **Skanowanie zaczyna się od katalogu roboczego** (`--cwd`, domyślnie `.`), z pominięciem plików
   z `.gitignore` i binarnych. Uruchamiaj z katalogu głównego projektu albo ustaw źródła jawnie:
   `@import "tailwindcss" source(none);` i `@source "../templates";`.
2. **Klasa musi wystąpić w źródłach dosłownie.** Nazw składanych w kodzie (`"bg-" + kolor`) skaner
   nie widzi; dopisz je przez `@source inline("bg-red-500 bg-green-500")`.
3. **Motyw marki w `@theme`.** `--color-marka: #0b5fff;` tworzy klasy `bg-marka`, `text-marka`
   i zmienną CSS dostępną w całym arkuszu.
4. **Wynik budowy to plik, nie proces.** `-o static/css/style.css` przed `zola build` albo `hugo`;
   `--watch` tylko w podglądzie, w tle i z zakończeniem procesu po pracy.
5. **Produkcja zawsze z `--minify`**, a o sukcesie świadczy kod 0 i obecność kluczowych klas
   w wyniku, nie sam komunikat `Done`.

## Przepisy

Budowa z motywem marki: tylko użyte klasy, wariant `md:`, zmienna motywu:

```bash przepis
mkdir -p css templates
printf '@import "tailwindcss";\n@theme {\n  --color-marka: #0b5fff;\n}\n' > css/wejscie.css
printf '<div class="bg-marka text-white p-4 md:p-8">Oferta</div>\n' > templates/index.html
tailwindcss -i css/wejscie.css -o styl.css 2>/dev/null
grep -o '\.bg-marka\|\.md\\:p-8\|--color-marka: #0b5fff' styl.css | sort -u
grep -c '\.text-9xl' styl.css || echo "nieużyta klasa pominięta"
# oczekiwane: .bg-marka
# oczekiwane: .md\:p-8
# oczekiwane: --color-marka: #0b5fff
# oczekiwane: nieużyta klasa pominięta
```

Jawne źródła i klasy składane w kodzie (`@source inline`), pliki z `.gitignore` pominięte:

```bash przepis
mkdir -p css szablony ukryte
printf '<p class="p-4">x</p>\n' > szablony/a.html
printf '<p class="text-9xl">x</p>\n' > ukryte/b.html
printf 'ukryte/\n' > .gitignore
printf '@import "tailwindcss" source(none);\n@source "../szablony";\n@source inline("grid-cols-3");\n' > css/wejscie.css
tailwindcss -i css/wejscie.css -o styl.css 2>/dev/null
grep -o '\.grid-cols-3\|\.p-4\|\.text-9xl' styl.css | sort -u
# oczekiwane: .grid-cols-3
# oczekiwane: .p-4
```

Minifikacja i porządkowanie zapisów klas przed przeglądem kodu:

```bash przepis
mkdir -p css && printf '@import "tailwindcss";\n' > css/wejscie.css
printf '<a class="mt-4 px-6 rounded-lg">x</a>\n' > index.html
tailwindcss -i css/wejscie.css -o pelny.css 2>/dev/null
tailwindcss -i css/wejscie.css -o min.css --minify 2>/dev/null
test "$(wc -c < min.css)" -lt "$(wc -c < pelny.css)" && echo "minifikacja zmniejszyła arkusz"
tailwindcss canonicalize 'mt-[0.5rem]' '[color:red]' '!font-bold'
# oczekiwane: minifikacja zmniejszyła arkusz
# oczekiwane: mt-2
# oczekiwane: text-[red]
# oczekiwane: font-bold!
```

Podgląd z przebudową (proces w tle, zakończ go sam):

```bash
tailwindcss -i css/wejscie.css -o static/css/style.css --watch=always > tw.log 2>&1 &
TW=$!; zola serve --interface 127.0.0.1 --port 1111; kill $TW
```

## Opcje używane na co dzień

| Opcja | Działanie |
|---|---|
| `-i PLIK`, `-o PLIK` | wejście CSS i wynik (bez `-o` — stdout) |
| `-m`, `--minify` | minifikacja wyniku |
| `--optimize` | optymalizacja bez minifikacji |
| `-w`, `--watch[=always]` | przebudowa po zmianach; `always` działa także bez stdin |
| `--cwd KATALOG` | katalog, od którego zaczyna się skanowanie |
| `--map` | mapa źródeł |
| `canonicalize KLASY` | kanoniczny zapis klas (`--format json`, `--stream`) |

Dyrektywy CSS v4, warianty, migracja z v3 i integracja z generatorami stron:
`references/dyrektywy-i-integracje.md`.

## Pułapki

- `tailwind.config.js` z v3 jest ignorowany, dopóki nie dodasz `@config "./tailwind.config.js";`;
  bez tego kolory i fonty z konfiguracji v3 znikają z wyniku bez błędu.
- Uruchomienie z katalogu nadrzędnego skanuje wszystko pod nim (także cudze projekty), co spowalnia
  budowę i dokłada klasy; trzymaj się katalogu projektu albo `source(none)` z `@source`.
- Komunikaty (`Done in 40ms`) idą na stderr; w potokach z `-o -` wynik CSS jest na stdout.
- Klasy w plikach pominiętych przez `.gitignore` nie trafią do arkusza, nawet bez repozytorium Git.

## Weryfikacja wyniku

Kod 0, `grep` kluczowych klas i zmiennych motywu w wyniku, rozmiar po `--minify`, strona w
przeglądarce (`shot-scraper`) wygląda jak w projekcie; dla stron statycznych potem `vnu` i `lychee`.

## Pliki paczki

- `references/dyrektywy-i-integracje.md` — czytaj, gdy piszesz `@theme`, `@utility`, `@variant`,
  `@plugin`, przenosisz projekt z Tailwind v3 albo wpinasz budowę CSS w Zolę, Hugo albo Django.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `tailwindcss` · danaco-id-1246 · plik `SKILL.md`
