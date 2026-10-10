---
name: histoire
description: "histoire 1.0.0-beta.1 buduje katalog komponentów Vue 3 z plików .story.vue (wtyczka plugin-vue na Vite): macierz wariantów i stanów, kontrolki do zmiany właściwości, presety szerokości i tła, motyw marki, serwer podglądu i statyczna strona do pokazania klientowi (.histoire/dist). Używaj zawsze, gdy projekt ma komponenty Vue i trzeba pokazać je do akceptacji, zebrać warianty i stany w jednym miejscu, zrobić zrzuty wariantów do regresji wizualnej albo sprawdzić komponent bez uruchamiania aplikacji, także gdy nikt nie wymienia histoire. Projekt React to ladle, duży system z dodatkami i testami interakcji to storybook, Svelte 5 nie jest obsługiwany."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1083
  program: histoire
  dziedzina: web
  plik: SKILL.md
  wersja-programu: "1.0.0-beta.1"
---

# histoire

Histoire zbiera komponenty Vue 3 w katalogu: każdy plik `*.story.vue` to historia (`Story`), a jej warianty (`Variant`) to nazwane sytuacje komponentu. Wynik to statyczna strona, którą klient przegląda bez instalacji, i adres każdego wariantu osobno, który nadaje się do zrzutów. Wersja `1.0.0-beta.1` jest najnowszą na npm (stan 10.10.2026), wtyczka `@histoire/plugin-vue` ma ten sam numer.

Środowisko serwera: nakładka `/danaco-nexus/danaco-programs/bin/histoire` uruchamia Node z projektu `/danaco-nexus/danaco-programs/web/prototypy-ui/program` (Vite 7, Vue 3.5, `@vitejs/plugin-vue`, `@histoire/plugin-vue`). Wtyczki muszą być widoczne w `node_modules` projektu, a katalog wspólny jest tylko do odczytu, więc projekt przygotowuje `scripts/przygotuj-projekt.sh`.

## Zanim zaczniesz: decyzja, nie narzędzie

Katalog bez pytania „co klient ma tu zatwierdzić” kończy się zbiorem przycisków `Default`. Przeczytaj `references/koncepcja-katalogu.md`: opisuje trzy różne kierunki katalogu (księga akceptacji, stół stanów skrajnych, plac z kontrolkami), test dla klienta i banały do ominięcia. Dopiero potem pisz historie.

## Przygotowanie projektu

1. `bash "$SKILL_DIR/scripts/przygotuj-projekt.sh" katalog-projektu` tworzy `node_modules` jako zwykły katalog z dowiązaniami do pakietów wspólnych (545 wpisów), `package.json` z `"type": "module"` i `src/`. Zwykły katalog jest konieczny: `histoire dev` zapisuje pamięć podręczną w `node_modules/.hst-vite` i przy dowiązaniu całego `node_modules` kończy się `EACCES: permission denied, mkdir`.
2. Dodaj `histoire.config.ts` (wzór: `assets/histoire.config.ts`). Wtyczki `HstVue()` i `vue()` w `vite.plugins` są obie obowiązkowe.
3. Pisz historie obok komponentów jako `*.story.vue` (wzór: `assets/Przycisk.story.vue`). Domyślny wzorzec to `**/*.story.vue` i `**/*.story.svelte`, a katalogi `node_modules` i `dist` są pomijane.
4. Style globalne (tokeny, czcionki) wstawiaj w pliku `setupFile` (wzór: `assets/histoire-setup.ts` i `assets/tokeny.css`), bo każdy wariant renderuje się w osobnym `iframe` bez stylów aplikacji.

## Polecenia

| Polecenie | Działanie |
|---|---|
| `histoire build` | zapis katalogu do `.histoire/dist` (opcja `outDir` w konfiguracji); w automatyzacji zawsze to |
| `histoire dev -p PORT` | serwer z odświeżaniem; start ok. 20 s, działa bez końca (`timeout` albo `trap`) |
| `histoire preview -p PORT` | serwer zbudowanego katalogu |
| `--config plik` | inny plik konfiguracji (dla `build` i `dev`) |

Pomiar na tym serwerze: `histoire build` jednej historii z pięcioma wariantami trwa 25–35 s (większość to zbieranie historii i pakiet `vendor` 11 MB), cały katalog to ok. 12 MB. Komunikat sukcesu: `Built 1 story (5 variants) in …`. Ostrzeżenia Rollupa o `setupVanilla` i `setupVue3` są nieszkodliwe.

## Adresy do zrzutów i linków

- Wariant sam, bez ramki katalogu: `__sandbox.html?storyId=<id historii>&variantId=<id wariantu>`. Identyfikatory są w `.histoire/dist/histoire.json` (np. `src-przycisk-story-vue`, `src-przycisk-story-vue-0`). To adres do `shot-scraper`.
- Cały katalog z menu: `index.html`. Przy domyślnym `routerMode: "history"` adres historii (`/story/...`) wymaga serwera z przepisywaniem tras; `routerMode: "hash"` daje adresy `/#/story/<id>` działające z `jwebserver` i z każdego hostingu statycznego, także z `?variantId=<id wariantu>`.
- `scripts/zrzuty-wariantow.py` robi zrzut każdego wariantu z `histoire.json` w jednym wywołaniu.

## Przepisy

Wszystkie przepisy budują w katalogu przepisu (czas ok. 30 s każdy, `nice`, `collectMaxThreads: 2` w konfiguracji ogranicza obciążenie).

### Budowa katalogu z wzorców

```bash przepis
# limit: 300
bash "$SKILL_DIR/scripts/przygotuj-projekt.sh" projekt
cp "$SKILL_DIR/assets/histoire.config.ts" projekt/
cp "$SKILL_DIR/assets/Przycisk.vue" "$SKILL_DIR/assets/Przycisk.story.vue" "$SKILL_DIR/assets/histoire-setup.ts" "$SKILL_DIR/assets/tokeny.css" projekt/src/
cd projekt
nice -n 10 timeout 250 histoire build </dev/null > build.log 2>&1
grep -a -o "Built 1 story (5 variants)" build.log
python3 -c "
import json
d = json.load(open('.histoire/dist/histoire.json'))
print([v['title'] for v in d['stories'][0]['variants']])"
ls .histoire/dist
# oczekiwane: Built 1 story (5 variants)
# oczekiwane: ['Główny', 'Drugi', 'Wyłączony', 'Długi tekst', 'Z kontrolkami']
# oczekiwane: __sandbox.html
```

### Zrzuty wariantów do oglądania i regresji

```bash przepis
# limit: 400
bash "$SKILL_DIR/scripts/przygotuj-projekt.sh" projekt
cp "$SKILL_DIR/assets/histoire.config.ts" projekt/
cp "$SKILL_DIR/assets/Przycisk.vue" "$SKILL_DIR/assets/Przycisk.story.vue" "$SKILL_DIR/assets/histoire-setup.ts" "$SKILL_DIR/assets/tokeny.css" projekt/src/
(cd projekt && nice -n 10 timeout 250 histoire build </dev/null > build.log 2>&1)
python3 "$SKILL_DIR/scripts/zrzuty-wariantow.py" projekt/.histoire/dist zrzuty --port 20962
python3 -c 'import struct; print(*struct.unpack(">II", open("zrzuty/src-przycisk-story-vue-3.png", "rb").read(24)[16:24]))'
# oczekiwane: Przycisk / Długi tekst
# oczekiwane: 400 120
```

Obejrzyj co najmniej wariant ze skrajną treścią (`Długi tekst`) i wyłączony: zrzut pokazuje, czy tekst się zawija, a nie tylko, czy build przeszedł. Do porównań przed i po zmianie użyj `odiff` (skrypt stabilizujący i wzorzec: skill `shot-scraper`).

### Brak wtyczki Vite: komunikat i kod wyjścia

```bash przepis
# limit: 300
bash "$SKILL_DIR/scripts/przygotuj-projekt.sh" projekt
cp "$SKILL_DIR/assets/Przycisk.vue" "$SKILL_DIR/assets/Przycisk.story.vue" projekt/src/
printf 'import { defineConfig } from "histoire";\nimport { HstVue } from "@histoire/plugin-vue";\nexport default defineConfig({ plugins: [HstVue()] });\n' > projekt/histoire.config.ts
cd projekt
nice -n 10 timeout 250 histoire build </dev/null > build.log 2>&1 || echo "kod=$?"
grep -a -o "Install @vitejs/plugin-vue to handle .vue files" build.log | head -1
# oczekiwane: kod=1
# oczekiwane: Install @vitejs/plugin-vue to handle .vue files
```

## Pułapki

- Brak `@vitejs/plugin-vue` w `vite.plugins` daje `Install @vitejs/plugin-vue to handle .vue files` i kod 1; import `histoire/vue` kończy się `Cannot find module`: wtyczka to `@histoire/plugin-vue`.
- `histoire dev` przy symlinku całego `node_modules` kończy się `EACCES` w `node_modules/.hst-vite`; strona odpowiada, ale bez zależności. Użyj `przygotuj-projekt.sh`.
- `collectMaxThreads` domyślnie wynika z liczby rdzeni (16 wątków na tym serwerze), więc ustaw 2–4 w konfiguracji.
- Svelte: `@histoire/plugin-svelte` wymaga Svelte 3 lub 4, a plugin ani Svelte nie są zainstalowane. Dla Svelte 5 użyj `storybook`.
- Interfejs Histoire jest po angielsku (Controls, Docs, Select a variant); po polsku są tytuły historii i wariantów, więc nazywaj je dla klienta.
- Log zawiera znaki sterujące: szukaj w nim przez `grep -a`.
- Pliki `.histoire/` i `node_modules` w projekcie dopisz do `.gitignore`.

## Pliki paczki

- `references/koncepcja-katalogu.md`: decyzja przed pisaniem historii, trzy kierunki katalogu, test koncepcji, banały dziedziny, przykład; czytaj przed zaprojektowaniem katalogu.
- `references/konfiguracja.md`: pola konfiguracji (zweryfikowane w typach pakietu), kontrolki, presety, motyw, plik `setupFile`; czytaj przy dopasowaniu katalogu do marki klienta.
- `references/dev-i-publikacja.md`: serwer deweloperski, przeglądanie zbudowanego katalogu, zrzuty i wysyłka klientowi; czytaj, gdy katalog ma być pokazany lub porównywany.
- `scripts/przygotuj-projekt.sh`: przygotowanie `node_modules` z dowiązań i `package.json`.
- `scripts/zrzuty-wariantow.py`: zrzut każdego wariantu z `histoire.json` przez `shot-scraper`.
- `assets/histoire.config.ts`, `assets/histoire-setup.ts`, `assets/tokeny.css`: konfiguracja z presetami, plik ustawień i tokeny.
- `assets/Przycisk.vue`, `assets/Przycisk.story.vue`: komponent i historia z pięcioma wariantami, w tym kontrolkami.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `histoire` · danaco-id-1083 · plik `SKILL.md`
