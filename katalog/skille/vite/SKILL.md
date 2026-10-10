---
name: vite
description: "Buduje i serwuje aplikacje frontendowe narzędziem Vite 8 (silnik Rolldown): serwer deweloperski z odświeżaniem na żywo, build produkcyjny do dist/ z podziałem kodu, mapami źródeł i ścieżką bazową, podgląd zbudowanej paczki, zmienne VITE_*, proxy do API backendu. Używaj zawsze, gdy zadanie brzmi: zbuduj aplikację React, Vue, Svelte albo stronę z modułami JS, uruchom serwer deweloperski, sprawdź build przed wdrożeniem, skonfiguruj vite.config.js (base, proxy, outDir, zmienne środowiskowe), napraw błąd budowania, także gdy użytkownik nie wymienia Vite."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1114
  program: vite
  dziedzina: web
  plik: SKILL.md
  wersja-programu: "8.3.2"
---

# vite — serwer deweloperski i build produkcyjny

Vite ma dwie części: serwer deweloperski, który serwuje moduły ES wprost z transformacją na żądanie
(start w ok. 130 ms niezależnie od wielkości projektu), oraz bundler produkcyjny Rolldown (Rust),
który składa zoptymalizowaną paczkę z podziałem na pliki i nazwami z hashem. `vite` w katalogu
programów to instalacja globalna (`kod/node/lib/node_modules/vite`, 8.3.2).

## Kiedy vite, a kiedy inny program

- **vite** — aplikacja SPA (React, Vue, Svelte, Solid) albo strona z modułami JS, CSS i obrazami
  do zbudowania; serwer deweloperski z odświeżaniem.
- **astro-nowy** — strona treściowa z Markdown i komponentami (Astro też używa Vite pod spodem).
- **zola**, **hugo** — strona statyczna z Markdown bez JavaScriptu do bundlowania.
- **tailwindcss** — sam arkusz CSS z klas Tailwind bez projektu Node.
- **storybook** — katalog komponentów; też buduje na Vite.
- **tsc** — kontrola typów TypeScript; `vite build` transpiluje TS, ale błędów typów nie zatrzymuje.

## Zasady pracy

1. **Config z `import { defineConfig } from "vite"` wymaga `vite` w `node_modules` projektu.** Config
   ładuje się w kontekście projektu, więc sama globalna binarka kończy się
   `[UNRESOLVED_IMPORT] Could not resolve 'vite'`. W projekcie: `npm install -D vite`; do prób
   wystarczy config bez importu (`export default { … }`).
2. **Serwer w automatyzacji: `--host 127.0.0.1 --port N --strictPort`, w tle i z `kill`.** Bez
   `--strictPort` Vite przy zajętym porcie cicho przeskakuje na inny.
3. **Przed wdrożeniem sprawdzaj `vite preview`, nie `vite`.** Dev i build to różne ścieżki kodu:
   minifikacja, podział na pliki i `base` ujawniają się dopiero w zbudowanej paczce.
4. **Zmienne `VITE_*` trafiają jako tekst do publicznego JS.** To konfiguracja (adres API), nie
   sekrety; zmienne bez przedrostka nie trafiają do paczki. Klucze i hasła trzyma backend.
5. **`base` = ścieżka wdrożenia.** Aplikacja pod `/klient/` z domyślnym `base: "/"` ładuje zasoby
   z `/assets/…` i pokazuje pustą stronę.

## Przepisy

Build bez configu: podział na pliki, CSS osobno, `VITE_*` w paczce, zmienna bez przedrostka nie:

```bash przepis
bash "$SKILL_DIR/scripts/projekt-proba.sh" app > /dev/null && cd app
vite build --logLevel error
ls dist/assets | sed 's/-[A-Za-z0-9_-]*\./-HASH./' | sort
echo "VITE_API_URL w paczce: $(cat dist/assets/*.js | grep -c 'api.klient.pl')"
echo "TAJNE w paczce: $(cat dist/assets/*.js | grep -c 'nie-powinno-wyciec' || true)"
# oczekiwane: index-HASH.css
# oczekiwane: panel-HASH.js
# oczekiwane: VITE_API_URL w paczce: 1
# oczekiwane: TAJNE w paczce: 0
```

Ścieżka bazowa i mapy źródeł z configu bez importu; config z importem bez lokalnego `vite` — błąd:

```bash przepis
bash "$SKILL_DIR/scripts/projekt-proba.sh" app > /dev/null && cd app
printf 'export default { base: "/klient/", build: { outDir: "dist-prod", sourcemap: true } };\n' > vite.config.js
vite build --logLevel error
grep -o 'src="/klient/assets/index-[^"]*\.js"' dist-prod/index.html | sed 's/index-[^"]*/index-HASH.js/'
ls dist-prod/assets | grep -c '\.js\.map$'
printf 'import { defineConfig } from "vite";\nexport default defineConfig({});\n' > vite.config.js
vite build > blad.log 2>&1 || echo "kod $?"
grep -m1 -o "Could not resolve 'vite'" blad.log
# oczekiwane: src="/klient/assets/index-HASH.js"
# oczekiwane: 2
# oczekiwane: kod 1
# oczekiwane: Could not resolve 'vite'
```

Serwer deweloperski i podgląd buildu na wolnym porcie, zatrzymane po sprawdzeniu:

```bash przepis
bash "$SKILL_DIR/scripts/projekt-proba.sh" app > /dev/null && cd app
P=$(python3 -c 'import socket; s=socket.socket(); s.bind(("127.0.0.1", 0)); print(s.getsockname()[1])')
vite --host 127.0.0.1 --port "$P" --strictPort > dev.log 2>&1 & DEV=$!
sleep 3
node -e "fetch('http://127.0.0.1:$P/src/main.js').then(r => r.text()).then(t => console.log(t.includes('from \"/src/powitanie.js\"') ? 'dev: import przepisany' : t))"
kill $DEV; wait $DEV 2>/dev/null || true
vite build --logLevel error
vite preview --host 127.0.0.1 --port "$P" --strictPort > preview.log 2>&1 & PODGLAD=$!
trap 'kill $PODGLAD' EXIT; sleep 2
node -e "fetch('http://127.0.0.1:$P/').then(r => r.text()).then(t => console.log(/assets\/index-[^\"]+\.js/.test(t) ? 'preview: paczka produkcyjna' : t))"
# oczekiwane: dev: import przepisany
# oczekiwane: preview: paczka produkcyjna
```

## Polecenia i opcje używane na co dzień

| Polecenie, opcja | Działanie |
|---|---|
| `vite` | serwer deweloperski (domyślnie port 5173) |
| `vite build` | paczka produkcyjna do `dist/` (`--outDir`, `--sourcemap`, `--watch`) |
| `vite preview` | serwowanie zbudowanej paczki (domyślnie port 4173) |
| `--host 127.0.0.1`, `--port N`, `--strictPort` | adres i port bez przeskakiwania |
| `--base /ścieżka/` | ścieżka bazowa zasobów |
| `-m, --mode nazwa` | tryb i plik `.env.<tryb>` |
| `-c, --config plik` | inny plik konfiguracji |
| `--force` | odbudowa pamięci wstępnie zbundlowanych zależności |
| `-l, --logLevel error` | tylko błędy w logu automatyzacji |

Konfiguracja frameworków, podział kodu w Vite 8 (`rolldownOptions`), proxy, tryby i wdrożenie
pod podścieżką: `references/wzorce-konfiguracji.md`.

## Pułapki

- `build.rollupOptions` jest w Vite 8 przestarzałe, a `manualChunks` w formie obiektu kończy budowę
  błędem `manualChunks is not a function`; podział kodu konfiguruje `build.rolldownOptions`.
- Wtyczki (`@vitejs/plugin-react` i inne) muszą być w `node_modules` projektu — globalnie ich nie ma.
- Plik `.env` musi leżeć w katalogu głównym projektu (obok `package.json`), nie w `src/`; inaczej
  zmienna wychodzi `undefined`.
- Zajęty port z `--strictPort` kończy się `Error: Port N is already in use` — wybierz inny port.
- Osierocony serwer dev albo preview trzyma port; zawsze kończ go `kill` (w skryptach `trap`).

## Weryfikacja wyniku

`tsc --noEmit` osobno, `vite build` z kodem 0, rozmiary plików w podsumowaniu porównane z poprzednim
buildem, `vite preview` zwraca stronę z zasobami pod właściwym `base`, potem `lighthouse` albo
`pa11y` na adresie podglądu, nie serwera deweloperskiego.

## Pliki paczki

- `scripts/projekt-proba.sh <katalog>` — minimalny projekt bez zależności (moduły, CSS, leniwy
  import, `.env`); użyj do sprawdzenia opcji i konfiguracji przed zmianą w projekcie klienta.
- `references/wzorce-konfiguracji.md` — czytaj, gdy konfigurujesz React, Vue albo Svelte, dzielisz
  kod na pliki, ustawiasz proxy i tryby `.env`, optymalizujesz zależności albo wdrażasz kilka
  aplikacji pod podścieżkami jednej domeny.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `vite` · danaco-id-1114 · plik `SKILL.md`
