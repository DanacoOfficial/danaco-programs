---
skill: shadcn
danaco-id: danaco-id-1102
program: shadcn
plik: references/block-registries.md
temat: "Rejestry komponentów i bloków shadcn: budowa własnego rejestru marki offline, typy elementów, zależności, motyw jako element, kontrola jakości bloku, instalacja i weryfikacja"
---

# Rejestry i bloki: budowa i kontrola jakości

Kiedy czytać ten plik: gdy budujesz rejestr komponentów marki (powtarzalne elementy w kilku projektach
klienta), oceniasz cudzy blok z rejestru przed wstawieniem albo przenosisz ekran z projektu do wspólnego
zasobu. Gotowe sekcje stron (hero, cenniki) dają `bloki-ui` i `danaco-web-catalog`; tu chodzi o
mechanizm `shadcn build` / `shadcn add` i jakość tego, co nim dystrybuujesz.

## Model

Rejestr to `registry.json` z listą elementów i pliki kodu. `shadcn build` zamienia go na statyczne
`public/r/NAZWA.json` (offline), a `shadcn add ./public/r/NAZWA.json` albo `shadcn add @przestrzen/NAZWA`
(adres w `components.json` → `registries`) kopiuje kod do projektu i rozwiązuje zależności.

| Typ elementu | Użycie |
|---|---|
| `registry:ui`, `registry:component` | komponent (opakowanie, własny element) |
| `registry:block`, `registry:page` | złożony fragment ekranu albo strona z kilku plików |
| `registry:hook`, `registry:lib` | logika bez interfejsu |
| `registry:theme` | zmienne CSS (`cssVars.light`, `cssVars.dark`, `cssVars.theme`) — **motyw marki jako element** |
| `registry:file` | plik konfiguracyjny z docelową ścieżką |

## Wzór: rejestr „biuro”

`assets/rejestr` (3 elementy, wszystkie zbudowane, zainstalowane w czystym projekcie i przepuszczone przez `tsc`):

| Element | Typ | Po co |
|---|---|---|
| `motyw-papier-i-tusz` | `registry:theme` | tokeny jasne i ciemne, tokeny stanu, kroje; po `add` zmienne trafiają do `src/index.css` |
| `znacznik-statusu` | `registry:component` | pigułka statusu: kropka + tekst, 5 tonów z tokenów; `dependencies: class-variance-authority` |
| `pusty-stan` | `registry:component` | `Empty` z ikoną, tytułem, zdaniem i akcją; `registryDependencies: button, empty` |

Przepływ:

```bash
python3 -I $SKILL_DIR/scripts/kontrola-rejestru.py rejestr      # statyczna kontrola jakości
cd rejestr && shadcn build                                     # public/r/*.json
cd ../projekt && shadcn add ../registry/public/r/pusty-stan.json -y </dev/null
npx --no-install tsc -b                                        # element działa w projekcie
```

## Kontrola jakości elementu (to sprawdza `kontrola-rejestru.py`)

| Kryterium | Powód |
|---|---|
| `name` małymi literami z myślnikami, bez `-v2`, `-new`, `-final`, `-copy` | zmieniasz istniejący element, nie tworzysz kopii |
| `title` i `description` ≥ 30 znaków, co robi i kiedy użyć | opis jest jedynym, co zobaczy ktoś szukający w rejestrze |
| każdy import `@/components/ui/X` ma `X` w `registryDependencies` | inaczej `add` nie dociągnie komponentu i projekt się nie zbuduje |
| każdy pakiet spoza `react` jest w `dependencies` | j.w. dla `lucide-react`, `class-variance-authority` |
| zero kolorów spoza tokenów (`bg-blue-500`, `#fff`) | element musi działać w każdym motywie i w trybie ciemnym |
| motyw ma identyczne klucze w `light` i `dark` | brak klucza w `dark` zostawia jasny kolor w nocy |
| brak kodu diagnostycznego i zaślepek w kodzie | czystość kodu rozdawanego dalej |
| pliki istnieją, typy elementów dozwolone | `shadcn build` zgłasza to późno i nieczytelnie |

Dodatkowo po stronie ekranu: `kontrola-kodu-ui.py registry/registry` (etykiety pól, ikony bez nazw).

## Ocena cudzego bloku przed wstawieniem

1. `shadcn view @registry/nazwa` — kod i zależności bez instalacji.
2. Zależności: ile pakietów dociąga? Każdy to utrzymanie.
3. `shadcn add … --dry-run --diff` — co zostanie nadpisane w projekcie.
4. Po wstawieniu: `kontrola-kodu-ui.py`, `zrzuty-projektu.sh` w jasnym i ciemnym, oba z 3 szerokościami.
5. Dopasowanie do koncepcji: blok z `rounded-2xl`, cieniem i gradientem w projekcie „papier i tusz” jest
   obcy; przerób na tokeny albo odrzuć.

## Zasady dla autora rejestru

- Element jest **opakowaniem** komponentów `ui/*`, nie ich kopią: `znacznik-statusu` nie duplikuje
  `Badge`, tylko daje inną semantykę; `pusty-stan` składa `Empty`.
- Dane i teksty przekazywane propsami (`tytul`, `opis`), nie zaszyte; domyślne teksty tylko neutralne.
- Jedna odpowiedzialność, jeden plik; pliki z `registry/<przestrzen>/`.
- Motyw jako element `registry:theme` instaluje się w każdym projekcie klienta jednym poleceniem; kroje
  (`@fontsource-variable/*`) dopisz do dokumentacji elementu, bo `cssVars.theme` ustawia tylko nazwę kroju.
- Publikacja: statyczne `public/r/*.json` pod stałym adresem; w projektach `registries` w `components.json`
  (`"@biuro": "https://ui.biuro.example/r/{name}.json"`).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `shadcn` · danaco-id-1102 · plik `references/block-registries.md`
