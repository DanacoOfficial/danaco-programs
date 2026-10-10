---
skill: mitosis
danaco-id: danaco-id-1092
program: mitosis
plik: references/skladnia-lite.md
temat: "Podzbiór JSX w plikach .lite.tsx: stan, gettery, Show, For, Slot, useRef, onMount, css i ich wynik w celach"
---

# Składnia `.lite.tsx`

Kiedy czytać ten plik: piszesz albo poprawiasz komponent w `.lite.tsx` i chcesz wiedzieć, co wolno oraz jak to wychodzi w React, Vue i Svelte.

Wszystko poniżej sprawdzono budując komponenty z `assets/` w wersji 0.14.0 dla celów React (`stateType: "useState"`, `stylesType: "style-tag"`), Vue (`api: "composition"`) i Svelte (`typescript: false`).

## Importy i właściwości

Funkcje pomocnicze pochodzą z `@builder.io/mitosis`: `useStore`, `useRef`, `onMount`, `Show`, `For`, `Slot`. Komponent to funkcja z eksportem domyślnym, która przyjmuje `props`; typ właściwości eksportuj jako interfejs obok komponentu. Właściwości opcjonalne i wartości domyślne zapisuj w wyrażeniu (`props.otwarty ?? false`).

## Stan: `useStore`

```tsx
const state = useStore({
  otwarta: false,
  przelacz() {
    state.otwarta = !state.otwarta;
  },
  get obnizka() {
    return Math.round((1 - props.kwota / props.poprzedniaKwota) * 100);
  },
});
```

- Zmienna MUSI nazywać się `state`. Inna nazwa przechodzi dosłownie do wyniku (`s.otwarta`), a build kończy się kodem 0.
- Pola stają się: React `useState`, Vue `ref`, Svelte zwykła zmienna. Metody stają się funkcjami, a odczyt pola w metodzie jest zastępowany odpowiednim zapisem celu (`setOtwarta(!otwarta)`, `otwarta.value = !otwarta.value`).
- Getter (`get nazwa()`) staje się funkcją w React, `computed` w Vue i `$: nazwa = () => …` w Svelte. W szablonie React wywołujesz go jako `obnizka()`, a generator robi to sam.
- Zwykła funkcja pomocnicza w `useStore` (np. `formatuj(wartosc)`) jest przenoszona do funkcji lokalnej w każdym celu. Funkcje pomocnicze definiuj wewnątrz `useStore`: poza nim przeniesienie nie było weryfikowane i opis programu ostrzega przed dowolnymi funkcjami w renderze.

## Szablon

| Składnia | Wynik |
|---|---|
| `class="x"` | React `className`, Vue i Svelte `class` |
| `onClick={() => state.przelacz()}` | React `onClick`, Vue `@click`, Svelte `on:click` |
| `<Show when={warunek}>…</Show>` | React `warunek ? … : null`, Vue `v-if`, Svelte `{#if}` |
| `<For each={lista}>{(x) => <li>{x}</li>}</For>` | React `lista?.map`, Vue `v-for`, Svelte `{#each}` |
| `<Slot />` | React `{props.children}`, Vue `<slot />`, Svelte `<slot />` |
| `ref={pole}` z `useRef` | React `useRef` i `.current`, Vue `ref`, Svelte `bind:this` |
| `css={{ display: "flex" }}` | React `<style>` z klasą ze skrótem (z `stylesType: "style-tag"`), Vue `<style scoped>`, Svelte `<style>` |

Warunki i pętle zapisuj przez `Show` i `For`, nie przez dowolne wyrażenia JavaScript w JSX: tylko one mają odpowiedniki w każdym celu.

## Cykl życia

`onMount(() => { … })` staje się `useEffect(…, [])` w React, `onMounted` w Vue i `onMount` w Svelte. Odwołanie do elementu sprawdzaj przez nazwę zmiennej (`if (pole)`): generator zamienia to na `pole.current` w React i `pole.value` w Vue.

## Co nie przechodzi albo wymaga ostrożności

- Własne hooki, `useContext` frameworka i biblioteki specyficzne dla stosu: nie zakładaj, że przejdą.
- Szablony inline w handlerach (`@click="async (event) => przelacz()"` w Vue) działają, lecz są nadmiarowe.
- Interpolacje tekstu z mieszanką liter i wyrażeń (`-{state.obnizka}%`) przechodzą, ale sprawdź wynik w każdym celu.

## Kontrola po każdej zmianie

Po `mitosis build` uruchom `node scripts/sprawdz-cele.cjs output`. Kontrola kompiluje wynik każdego celu i znajduje nazwy, których generator nie zastąpił (`Cannot find name 's'`, `'s' is not defined`). Zielona kontrola nie zastępuje obejrzenia komponentu w katalogu.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `mitosis` · danaco-id-1092 · plik `references/skladnia-lite.md`
