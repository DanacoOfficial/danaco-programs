---
name: storybook
description: "Zakłada w projekcie katalog komponentów UI Storybook 10 (React, Vue, Svelte, HTML, Web Components przez Vite) i buduje go jako statyczną stronę do akceptacji przez klienta: stories z wariantami i stanami w formacie CSF, dokumentacja z typów, dodatek dostępności, indeks wszystkich stories do automatycznych zrzutów. Używaj zawsze, gdy zadanie brzmi: katalog komponentów marki, pokaż klientowi warianty przycisków i formularzy, zrzuty wszystkich stanów komponentu, kontrola dostępności komponentów, dokumentacja biblioteki UI, także gdy użytkownik nie wymienia Storybooka."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-1108
  program: storybook
  dziedzina: web
  plik: SKILL.md
  wersja-programu: "10.6.1"
---

# storybook — katalog komponentów i kontrola wariantów

Storybook renderuje każdy komponent w izolacji, w zadanych stanach (stories), z panelem kontrolek
i dokumentacją. `storybook build` daje statyczny katalog z plikiem `index.json` — do wysłania
klientowi albo do automatycznych zrzutów i audytów. Globalne polecenie `storybook` (10.6.1) służy
do `init`, `add`, `upgrade`, `doctor`; budowę i serwer uruchamia wersja z projektu (`npx storybook`).

## Kiedy storybook, a kiedy inny program

- **storybook** — katalog komponentów projektu z wariantami, dokumentacją i kontrolą dostępności.
- **shadcn** — dodawanie komponentów do projektu; Storybook je tylko kataloguje.
- **vite** — build samej aplikacji; Storybook nie zastępuje strony produkcyjnej.
- **shot-scraper**, **odiff** — zrzuty i porównanie wariantów z katalogu.
- **achecker**, **pa11y** — audyt dostępności każdej story pod jej adresem `iframe.html`.

## Zasady pracy

1. **`init` zawsze nieinteraktywnie:** `--yes --no-dev --type TYP --builder vite --disable-telemetry`.
   Bez `--no-dev` po instalacji startuje serwer i polecenie się nie kończy; bez `--type` w katalogu
   bez rozpoznanego frameworka pojawia się pytanie o typ projektu. `init` instaluje pakiety z npm
   (sieć, ok. 30 s, ok. 90 MB w `node_modules`).
2. **Po `init` tylko `npx storybook …` z katalogu projektu.** Globalne `storybook build` szuka
   frameworka (np. `@storybook/html-vite`) przy instalacji globalnej i kończy się
   `CriticalPresetLoadError`.
3. **Story = stan, który ktoś musi zobaczyć:** warianty API, stany (wyłączony, błąd, ładowanie),
   treść skrajna (długi tekst, puste dane, polskie znaki), motyw ciemny. Wartości w `args`, opcje
   w `argTypes`, nazwy czytelne dla klienta (`title: "Marka/Przycisk"`, eksport `DlugiTekst`).
4. **Style i kontekst w `.storybook/preview.*`:** import CSS projektu i dekoratory (motyw, router,
   i18n); bez tego komponenty wyglądają jak gołe HTML.
5. **Przykłady z `init` usuń** (`stories/` albo `src/stories/` z Button, Header, Page) — to nie są
   komponenty projektu.

## Przepisy

Pełny cykl na projekcie HTML: `init` z instalacją, własna story, build i lista identyfikatorów:

```bash przepis
# limit: 600
printf '{"name": "katalog", "private": true, "type": "module"}\n' > package.json
storybook init --yes --no-dev --type html --builder vite --no-features --disable-telemetry --package-manager npm > init.log 2>&1
grep -o 'Storybook was successfully installed' init.log
cat > stories/Cena.stories.js <<'EOF'
export default { title: 'Sklep/Cena', render: ({ kwota }) => `<p class="cena">${kwota} zł</p>`, args: { kwota: '39,99' } };
export const Zwykla = {};
export const Promocja = { args: { kwota: '29,99' } };
EOF
npx storybook build -o sb --quiet > build.log 2>&1 && echo "build: kod 0"
python3 -c 'import json; print(*sorted(k for k, v in json.load(open("sb/index.json"))["entries"].items() if k.startswith("sklep")))'
# oczekiwane: Storybook was successfully installed
# oczekiwane: build: kod 0
# oczekiwane: sklep-cena--promocja sklep-cena--zwykla
```

`init` bez instalacji pakietów — tylko konfiguracja i zależności w `package.json`:

```bash przepis
# limit: 300
printf '{"name": "katalog", "private": true, "type": "module"}\n' > package.json
storybook init --yes --no-dev --type html --builder vite --no-features --disable-telemetry --skip-install > init.log 2>&1
ls .storybook
python3 -c 'import json; print(sorted(json.load(open("package.json"))["devDependencies"]))'
# oczekiwane: main.js
# oczekiwane: preview.js
# oczekiwane: '@storybook/html-vite', 'storybook'
```

Globalne CLI: wersja, polecenia (bez `build` i `dev`) oraz plik serii zrzutów z indeksu stories:

```bash przepis
storybook --version
storybook --help | grep -o '^  init\|^  doctor\|^  upgrade' | tr -d ' '
printf '{"v": 5, "entries": {"sklep-cena--zwykla": {"id": "sklep-cena--zwykla", "type": "story"}, "sklep-cena--docs": {"id": "sklep-cena--docs", "type": "docs"}}}\n' > index.json
python3 "$SKILL_DIR/scripts/stories-do-yaml.py" index.json http://127.0.0.1:6006 > zrzuty.yml
head -2 zrzuty.yml
# oczekiwane: 10.6.1
# oczekiwane: init
# oczekiwane: doctor
# oczekiwane: - output: zrzuty/sklep-cena--zwykla.png
# oczekiwane: url: http://127.0.0.1:6006/iframe.html?id=sklep-cena--zwykla&viewMode=story
```

Zrzuty wszystkich stories zbudowanego katalogu (serwer statyczny i `shot-scraper multi`):

```bash
python3 -m http.server 6006 --bind 127.0.0.1 --directory sb >/dev/null 2>&1 & SERWER=$!
python3 "$SKILL_DIR/scripts/stories-do-yaml.py" sb/index.json http://127.0.0.1:6006 > zrzuty.yml
mkdir -p zrzuty && shot-scraper multi zrzuty.yml --silent < /dev/null; kill $SERWER
```

## Polecenia używane na co dzień

| Polecenie | Działanie |
|---|---|
| `storybook init --yes --no-dev --type T --builder vite` | konfiguracja i pakiety w projekcie |
| `npx storybook build -o sb --quiet` | statyczny katalog w `sb/` z `index.json` |
| `npx storybook dev -p 6006 --host 127.0.0.1 --ci` | serwer z odświeżaniem (w tle, zakończ `kill`) |
| `storybook add @storybook/addon-a11y` | dodatek (tu: dostępność, silnik axe) |
| `storybook doctor`, `storybook upgrade` | diagnoza konfiguracji, aktualizacja pakietów |

Stories dla React i shadcn, `preview` z motywem ciemnym i stylami, audyt dostępności każdej story
i reguły stronowe do odfiltrowania: `references/stories-and-verification.md`.

## Pułapki

- `storybook` uruchomione w katalogu z prawem zapisu tworzy w nim `node_modules/.cache`; w katalogu
  bez zapisu nakładka przenosi pamięć do katalogu konta.
- Ostrzeżenie `Unable to save global settings file … .storybook/settings.json` wynika z zamkniętego
  katalogu domowego i nie wpływa na budowę.
- Komponenty dodane przez `shadcn add` nie pojawiają się w katalogu same — każdy potrzebuje pliku
  `*.stories.*`.
- Ostrzeżenie Vite o plikach powyżej 500 kB dotyczy silnika Storybooka i jest nieszkodliwe.

## Weryfikacja wyniku

`npx storybook build` z kodem 0, w `sb/index.json` wszystkie oczekiwane identyfikatory stories,
zrzut każdej story bez pustego kadru, audyt dostępności bez naruszeń poza regułami stronowymi.

## Pliki paczki

- `scripts/stories-do-yaml.py` — z `index.json` tworzy plik serii zrzutów `shot-scraper multi`
  (jedna pozycja na story, adres `iframe.html`); użyj po każdym buildzie katalogu.
- `references/stories-and-verification.md` — czytaj, gdy piszesz stories dla React lub shadcn, ustawiasz
  motyw i style w `preview`, albo audytujesz dostępność każdej story.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `storybook` · danaco-id-1108 · plik `SKILL.md`
