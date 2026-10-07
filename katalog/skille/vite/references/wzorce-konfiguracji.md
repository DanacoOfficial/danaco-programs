# Wzorce konfiguracji Vite dla projektów Danaco — pogłębienie

## Wtyczki frameworkowe (instalowane per projekt)

Vite samo z siebie obsługuje zwykły JS/TS/CSS. Dla frameworków komponentowych trzeba dołożyć wtyczkę
(nie jest częścią samego `vite`):

```bash
npm install -D @vitejs/plugin-react     # JSX/React (Fast Refresh)
npm install -D @vitejs/plugin-vue       # Single File Components Vue (.vue)
npm install -D @sveltejs/vite-plugin-svelte  # Svelte
```

```js
import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

export default defineConfig({
  plugins: [react()],
});
```

Bez wtyczki `@vitejs/plugin-react` pliki `.jsx`/`.tsx` z Fast Refresh (odświeżanie komponentu bez
utraty stanu w developmencie) nie zadziałają poprawnie — sam esbuild/Rolldown w rdzeniu Vite potrafi
transpilować JSX, ale bez integracji Fast Refresh i bez obsługi niektórych wzorców Reacta (np.
`react-refresh` runtime).

## Code splitting ręczny — Vite 8 / Rolldown (sprawdzone 02.10.2026)

Domyślny podział na chunki zwykle wystarcza. Przy dużej aplikacji wydziel duże, rzadko zmieniane
zależności do osobnego chunka (przeglądarka trzyma go w pamięci podręcznej niezależnie od kodu
aplikacji):

```js
export default defineConfig({
  build: {
    rolldownOptions: {
      output: {
        codeSplitting: {
          groups: [
            { name: "vendor", test: /node_modules/ },
            { name: "dane", test: /duza\.js/ },
          ],
        },
      },
    },
  },
});
```

W Vite 8.3 `build.rollupOptions` jest oznaczone w typach jako `@deprecated Use rolldownOptions
instead` (jeszcze działa), a w Rolldown `output.manualChunks` i `output.advancedChunks` są
przestarzałe na rzecz `output.codeSplitting`. **Obiektowa forma `manualChunks`** z czasów Rollupa
(`manualChunks: { vendor: ["pakiet"] }`) kończy budowę błędem `TypeError: manualChunks is not a
function` — Rolldown przyjmuje tylko funkcję. Próba: `codeSplitting.groups` wydzielił
`dane-*.js` (204 kB) z głównego `index-*.js` (2 kB).

## `optimizeDeps` — kontrola nad pre-bundlowaniem zależności w developmencie

Vite w developmencie wstępnie bundluje zależności z `node_modules` (dla wydajności — wiele małych
plików ESM z głęboko zagnieżdżonymi importami jest wolne do serwowania pojedynczo). Czasem trzeba to
kontrolować ręcznie:

```js
export default defineConfig({
  optimizeDeps: {
    include: ["pakiet-z-cjs-w-srodku"], // wymuś pre-bundlowanie pakietu wykrywanego niepoprawnie
    exclude: ["pakiet-juz-esm-natywny"], // pomiń pre-bundlowanie (pakiet już jest czystym ESM)
  },
});
```

Objaw problemu, który to rozwiązuje: błąd „does not provide an export named X" dla pakietu, który w
rzeczywistości ten eksport ma — zwykle mieszanka CommonJS/ESM źle wykryta automatycznie; `--force`
(przepis 11 głównego pliku) czyści cache tego mechanizmu, `optimizeDeps.include`/`exclude` kontroluje
go na stałe w configu.

## Wdrożenie wielu aplikacji Vite pod różnymi podścieżkami jednej domeny

Typowy wzorzec przy skali ~30 projektów Danaco, gdzie kilka mniejszych aplikacji SPA dzieli jedną
domenę (np. `danaco.pl/panel/`, `danaco.pl/raporty/`):

1. Każda aplikacja ma własny `vite.config.js` z `base` odpowiadającym jej podścieżce
   (`base: "/panel/"`, `base: "/raporty/"`).
2. Każda buduje się do własnego `outDir` (np. `dist-panel/`, `dist-raporty/`).
3. Serwer web (np. `caddy`) mapuje odpowiednie podścieżki na odpowiednie katalogi `dist-*` —
   konfiguracja serwera, nie Vite, ale `base` w Vite **musi** się zgadzać z tym mapowaniem, inaczej
   assety będą się odwoływać do złych ścieżek (typowy objaw: strona się ładuje, ale bez stylów/JS,
   błędy 404 w konsoli przeglądarki na ścieżkach `assets/...`).

## Debugowanie „działa w dev, nie działa w preview/produkcji"

Kolejność diagnostyki:
1. Sprawdź `base` w configu vs rzeczywista ścieżka, pod którą serwowana jest zbudowana paczka —
   niezgodność to najczęstsza przyczyna.
2. Sprawdź, czy kod nie zakłada obecności zmiennych dostępnych tylko w developmencie (np.
   `import.meta.hot`, API modułu HMR) bez sprawdzenia `if (import.meta.hot)` — w buildzie
   produkcyjnym `import.meta.hot` jest `undefined`, odwołanie się do niego bez sprawdzenia rzuci
   błąd.
3. Sprawdź różnice w zmiennych środowiskowych między trybami (`vite build --mode production` vs
   `--mode development` — różne pliki `.env.production`/`.env.development` mogą nadpisywać wartości).
4. Otwórz konsolę przeglądarki na stronie serwowanej przez `vite preview` (nie dev) — błędy specyficzne
   dla minifikacji/code splittingu (np. odwołanie do zmiennej usuniętej przez tree-shaking, jeśli kod
   polegał na efekcie ubocznym importu, który bundler uznał za nieużywany) pojawiają się tylko tu.
