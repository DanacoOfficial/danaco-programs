---
name: mitosis
description: "mitosis 0.14.0 (Builder.io) kompiluje jeden komponent napisany w podzbiorze JSX (plik .lite.tsx) do React, Vue, Svelte, Angular, Solid, Qwik, Lit, Alpine, HTML i innych celów, żeby biblioteka komponentów marki istniała raz i działała w kilku stosach. Używaj zawsze, gdy ten sam komponent ma trafić do projektów w różnych frameworkach, gdy klient ma jednocześnie aplikację React i Vue albo gdy trzeba ocenić, czy komponent da się przenieść między frameworkami, także gdy nikt nie wymienia mitosis. Wynik zawsze buduj poleceniem mitosis build z konfiguracją i sprawdzaj każdy cel, bo pojedynczy compile bez opcji daje wadliwy kod."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1092
  program: mitosis
  dziedzina: web
  plik: SKILL.md
  wersja-programu: "0.14.0"
---

# mitosis

Mitosis czyta komponent z pliku `*.lite.tsx` (JSX z kilkoma funkcjami pakietu `@builder.io/mitosis`) i generuje po jednym pliku na każdy wybrany framework. Zysk ma biblioteka marki używana w kilku stosach; przy jednym frameworku piszesz komponent wprost. Wersja zainstalowana to `0.14.0` (na npm jest `0.14.1`).

Środowisko serwera: nakładka `/danaco-nexus/danaco-programs/bin/mitosis` uruchamia Node z projektu `/danaco-nexus/danaco-programs/web/prototypy-ui/program` (pakiety `@builder.io/mitosis` i `-cli`, a obok `vue`, `@vue/compiler-sfc`, `svelte` 3.59, `typescript`, `esbuild`). W projekcie wystarczy dowiązanie `node_modules`, bo mitosis zapisuje tylko w katalogu `output`.

## Zanim zaczniesz: decyzja, nie narzędzie

Kompilowanie wszystkiego do wszystkiego daje biblioteki, których nikt nie umie rozwijać. Przeczytaj `references/koncepcja-biblioteki.md`: jakie komponenty w ogóle mają sens w `.lite.tsx`, trzy kierunki pracy (kontrakt marki, pilot jednego komponentu, wspólny rdzeń z dwóch istniejących implementacji) i test przenośności.

## Przepływ pracy

1. `bash "$SKILL_DIR/scripts/przygotuj-projekt.sh" projekt` tworzy `package.json`, `src/` i dowiązanie `node_modules`.
2. Komponenty piszesz w `src/*.lite.tsx` (wzory: `assets/Karta.lite.tsx`, `assets/Cena.lite.tsx`, `assets/Panel.lite.tsx`), składnia i zakazy w `references/skladnia-lite.md`.
3. Konfiguracja `mitosis.config.cjs` (wzór: `assets/mitosis.config.cjs`): `targets`, opcje na cel (`react.stateType`, `react.stylesType`, `vue.api`, `svelte.typescript`), `files`, `dest`.
4. `mitosis build --config mitosis.config.cjs` zapisuje `output/<cel>/src/<Nazwa>.<rozszerzenie>` (pomiar: ok. 1,3 s dla trzech komponentów i trzech celów).
5. `node "$SKILL_DIR/scripts/sprawdz-cele.cjs" output` kompiluje wynik każdego celu: Vue przez `@vue/compiler-sfc`, Svelte przez kompilator Svelte, React przez TypeScript, i szuka odwołań do nieistniejących nazw. Kod wyjścia 1 oznacza błąd w którymś celu.
6. Wynik obejrzyj w docelowym frameworku: React w katalogu `ladle` (przepis 4), Vue w katalogu `histoire`, a w projektach klienta w ich własnych testach.

## Polecenia

| Polecenie | Działanie |
|---|---|
| `mitosis build --config plik` | wszystkie komponenty i cele z konfiguracji do `dest` (domyślnie `output`); nie ma pomocy `--help`: wywołanie z `--help` uruchamia build |
| `mitosis compile -t <cel> [opcje] plik` | jeden komponent na stdout; opcje `--state=useState`, `--api=composition`, `--styles=style-tag` |
| `mitosis compile --list` | lista celów |
| `mitosis compile -t react --out-dir katalog -- src/*.lite.tsx` | wiele plików; pliki zachowują nazwę `.lite.tsx`, więc do użycia w projekcie lepszy jest `build` |

Cele według `mitosis --help`: alpine, angular, builder, customComponent, html, liquid, lit, marko, mitosis, preact, qwik, react, reactNative, rsc, solid, stencil, svelte, swift, template, vue. Wejście inne niż Mitosis: `--from=svelte` albo `--from=builder`. Weryfikację z tej paczki przeprowadzono dla React, Vue i Svelte.

## Przepisy

Przepisy używają wzorców z `assets/`; generowanie trwa ok. 1–2 s.

### Build z konfiguracji i kontrola celów

```bash przepis
bash "$SKILL_DIR/scripts/przygotuj-projekt.sh" projekt
cp "$SKILL_DIR/assets/Karta.lite.tsx" "$SKILL_DIR/assets/Cena.lite.tsx" "$SKILL_DIR/assets/Panel.lite.tsx" projekt/src/
cp "$SKILL_DIR/assets/mitosis.config.cjs" projekt/
cd projekt
mitosis build --config mitosis.config.cjs </dev/null 2>&1 | tail -1
node "$SKILL_DIR/scripts/sprawdz-cele.cjs" output
ls output
# oczekiwane: Mitosis: generation completed.
# oczekiwane: ok	vue	output/vue/src/Panel.vue
# oczekiwane: ok	react	output/react/src/Cena.tsx
# oczekiwane: svelte
```

### Pojedynczy compile: opcje decydują o poprawności

```bash przepis
# opcja-spoza-pomocy: --api — opcja generatora Vue, sprawdzona w działaniu 10.10.2026 (pomoc wymienia tylko --state i --styles)
cp "$SKILL_DIR/assets/Karta.lite.tsx" .
mitosis compile -t vue Karta.lite.tsx </dev/null > domyslny.vue 2>&1
mitosis compile -t vue --api=composition Karta.lite.tsx </dev/null > kompozycja.vue 2>&1
echo "domyslny: $(grep -c 'state\.otwarta' domyslny.vue) odwołań do state, ostrzeżeń: $(grep -c 'Could not replace node' domyslny.vue)"
echo "kompozycja: $(grep -c 'ref(false)' kompozycja.vue) ref, odwołań do state: $(grep -c 'state\.' kompozycja.vue || true)"
# oczekiwane: domyslny: 2 odwołań do state, ostrzeżeń: 6
# oczekiwane: kompozycja: 1 ref, odwołań do state: 0
```

Bez opcji cel Vue używa Options API i zostawia `state.otwarta` w szablonie i metodach (niezdefiniowane `state`), a ostrzeżenia `Could not replace node.` trafiają do tego samego strumienia co kod. Z `--api=composition` powstaje poprawny `<script setup>`. Dla React analogiczna opcja to `--state=useState`; bez niej wynik używa `useLocalProxy`, którego nie ma w żadnej bibliotece.

### Zła nazwa magazynu stanu: kontrola łapie błąd

```bash przepis
bash "$SKILL_DIR/scripts/przygotuj-projekt.sh" projekt
sed 's/const state = useStore/const s = useStore/; s/state\./s./g' "$SKILL_DIR/assets/Karta.lite.tsx" > projekt/src/Zla.lite.tsx
cp "$SKILL_DIR/assets/mitosis.config.cjs" projekt/
cd projekt
mitosis build --config mitosis.config.cjs </dev/null > /dev/null 2>&1
node "$SKILL_DIR/scripts/sprawdz-cele.cjs" output || echo "kod=$?"
# oczekiwane: BŁĄD	react	output/react/src/Zla.tsx	Cannot find name 's'.
# oczekiwane: BŁĄD	svelte	output/svelte/src/Zla.svelte	's' is not defined
# oczekiwane: kod=1
```

Mitosis rozpoznaje magazyn stanu tylko pod nazwą `state`: inna nazwa przechodzi do wyniku dosłownie, a build kończy się kodem 0. Dlatego kontrola wyniku jest obowiązkowa.

### Wynik React w katalogu ladle

```bash przepis
bash "$SKILL_DIR/scripts/przygotuj-projekt.sh" projekt
cp "$SKILL_DIR/assets/Karta.lite.tsx" projekt/src/
cp "$SKILL_DIR/assets/mitosis.config.cjs" projekt/
(cd projekt && mitosis build --config mitosis.config.cjs </dev/null > /dev/null 2>&1)
mkdir -p katalog/src
cp projekt/output/react/src/Karta.tsx "$SKILL_DIR/assets/Karta.stories.tsx" katalog/src/
echo '{"type":"module"}' > katalog/package.json
ln -s /danaco-nexus/danaco-programs/web/prototypy-ui/program/node_modules katalog/node_modules
(cd katalog && nice -n 10 timeout 120 ladle build </dev/null > build.log 2>&1)
python3 -c "
import json
print(sorted(json.load(open('katalog/build/meta.json'))['stories']))"
# oczekiwane: ['karta--dluga-tresc', 'karta--zamknieta']
```

Komponent wygenerowany dla React ładuje się jako zwykły komponent z historiami. Analogicznie wynik Vue można obejrzeć w katalogu `histoire`.

## Pułapki

- Magazyn stanu musi nazywać się `state` (`const state = useStore(...)`); inna nazwa daje niedziałający kod i kod wyjścia 0.
- Pojedynczy `compile` bez `--api=composition` (Vue) lub `--state=useState` (React) daje wadliwy kod; ostrzeżenie `Could not replace node.` jest na stdout razem z kodem.
- `css={{...}}` w React domyślnie generuje `<style jsx>` (wymaga `styled-jsx`); ustaw `stylesType: "style-tag"`, a klasa dostaje skrót (np. `div-608d3b86`).
- Svelte w tym środowisku to kompilator 3.59: celuj w składnię Svelte 3 i 4 (`export let`, `on:click`), z `typescript: false`. Svelte 5 nie jest weryfikowany.
- Vue i Svelte generują szablony inline (`@click="async (event) => przelacz()"`): działają, ale bywają zaskoczeniem w przeglądzie.
- Obsługiwany jest podzbiór JSX: funkcje pomocnicze poza `useStore`, dowolne hooki Reacta i warunki w wyrażeniach spoza `Show` i `For` nie przenoszą się; sprawdzaj każdy cel osobno.
- `mitosis build --help` nie wyświetla pomocy, tylko buduje.
- Glob w `compile --out-dir` podawaj bez cudzysłowu (`-- src/*.lite.tsx`).
- Katalog `output/` i `node_modules` projektu dopisz do `.gitignore`; wynik w `output/` jest generowany, nie edytuj go ręcznie.

## Pliki paczki

- `references/koncepcja-biblioteki.md`: decyzja przed biblioteką, trzy kierunki, test przenośności, banały dziedziny, przykład; czytaj przed wyborem komponentów.
- `references/skladnia-lite.md`: co wolno w `.lite.tsx` (stan, gettery, `Show`, `For`, `Slot`, `onMount`, `useRef`, `css`) i jak to wychodzi w celach; czytaj przy pisaniu komponentu.
- `references/cele-i-opcje.md`: opcje celów, konfiguracja, `compile` kontra `build`, nazwy plików, kontrola wyniku; czytaj przy konfiguracji i diagnozie błędów.
- `scripts/przygotuj-projekt.sh`: `package.json`, `src/` i dowiązanie `node_modules`.
- `scripts/sprawdz-cele.cjs`: kompilacja wyniku React, Vue i Svelte oraz wykrywanie nieistniejących nazw.
- `assets/Karta.lite.tsx`, `assets/Cena.lite.tsx`, `assets/Panel.lite.tsx`: komponenty ze stanem, getterem, `Show`, `For`, `Slot`, `useRef`, `onMount` i `css`.
- `assets/mitosis.config.cjs`: konfiguracja trzech celów z opcjami poprawnymi dla tego środowiska.
- `assets/Karta.stories.tsx`: historie do sprawdzenia wyniku React w `ladle`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `mitosis` · danaco-id-1092 · plik `SKILL.md`
