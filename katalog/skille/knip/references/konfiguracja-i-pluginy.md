# Wykrywanie frameworków, monorepo i typowe fałszywe alarmy — pogłębienie

## Automatyczne wykrywanie frameworków przez pluginy

Knip ma wbudowane pluginy rozpoznające konwencje popularnych frameworków/narzędzi — automatycznie
dodają odpowiednie punkty wejścia i pliki konfiguracyjne do analizy bez ręcznego `entry`:

- **Vite** — rozpoznaje `vite.config.*`, `index.html` jako punkt wejścia, pliki wtyczek.
- **Next.js** — rozpoznaje strukturę `pages/`/`app/` (każdy plik w tych katalogach to niejawny punkt
  wejścia routingu, nawet bez bezpośredniego importu z innego pliku).
- **Vitest/Jest** — rozpoznaje pliki testowe (`*.test.js`, `*.spec.js`) jako punkty wejścia, żeby nie
  zgłaszać ich jako „nieużywane pliki" mimo że nic ich nie importuje (uruchamia je bezpośrednio
  runner testów, nie import z kodu aplikacji).
- **ESLint/Prettier/Stylelint** — rozpoznaje pluginy/configi tych narzędzi wymienione w
  `package.json`/plikach konfiguracyjnych jako używane zależności, nawet jeśli nie są bezpośrednio
  importowane w kodzie źródłowym (są konsumowane przez narzędzie, nie przez `import` w aplikacji).

Lista rozpoznawanych pluginów i ich stan wykrycia dla bieżącego projektu:
```bash
knip --debug 2>&1 | grep -i plugin
```
Jeśli projekt używa frameworka, dla którego knip nie ma dedykowanego pluginu (albo plugin nie
rozpoznał niestandardowej struktury), trzeba dodać punkty wejścia ręcznie w `knip.json` — patrz
przepis 5 głównego pliku.

## Monorepo z wieloma workspace'ami

Dla projektów Danaco zorganizowanych jako monorepo (`"workspaces"` w `package.json` głównym, patrz
też skill `node`, sekcja o `workspaces`):

```json
// knip.json w katalogu głównym monorepo
{
  "workspaces": {
    "pakiety/*": {
      "entry": ["src/index.ts"],
      "project": ["src/**/*.ts"]
    },
    ".": {
      "entry": ["skrypty/*.js"]
    }
  }
}
```

Uruchomienie z filtrem tylko jednego workspace'a (przydatne przy dużym monorepo, gdy interesuje tylko
jeden pakiet):
```bash
knip --workspace pakiety/panel-klienta
```

Domyślnie knip analizuje **cały** graf monorepo naraz, co ma sens dla wykrywania nieużywanych
zależności między pakietami (np. `pakiet-a` eksportuje coś, czego żaden inny pakiet w monorepo nie
importuje) — filtrowanie po jednym workspace jest głównie do szybszej iteracji przy pracy nad
konkretnym pakietem, nie do docelowego, pełnego audytu.

## Typowe fałszywe alarmy i jak je wyciszyć świadomie

**Eksport używany tylko w testach tego samego pliku (typowy wzorzec `export` dla testowalności):**
```json
{ "ignoreExportsUsedInFile": true }
```
Knip domyślnie **nie** liczy użycia wewnątrz tego samego pliku jako uzasadnienia `export` (bo po co
eksportować coś, co i tak jest dostępne lokalnie) — ale jeśli projekt ma konwencję eksportowania
funkcji pomocniczych specjalnie po to, żeby plik testowy w tym samym katalogu mógł je zaimportować
osobno, ta opcja zapobiega fałszywym alarmom.

**Zależność używana tylko w configu narzędzia, nie w kodzie źródłowym** (np. wtyczka PostCSS
wymieniona z nazwy w `postcss.config.js`, ale sam kod nigdy jej nie `import`-uje):
```json
{ "ignoreDependencies": ["autoprefixer", "nazwa-wtyczki-configowej"] }
```
Zawsze dodawaj **komentarz w commit message albo dokumentacji projektu**, dlaczego dana zależność jest
na liście ignorowanych — inaczej kolejna osoba pracująca nad projektem nie będzie wiedziała, czy to
świadoma decyzja, czy zapomniane wyciszenie faktycznie martwej zależności.

**Plik będący punktem wejścia dla zewnętrznego narzędzia (np. skrypt migracji bazy danych uruchamiany
ręcznie, nie importowany przez aplikację):**
```json
{ "entry": ["src/index.js", "skrypty/migracja-*.js"] }
```
Dodaj wzorzec globu do `entry`, żeby knip traktował te pliki jako celowo istniejące punkty startowe,
nie martwy kod.

**Typy TypeScript eksportowane dla konsumentów zewnętrznych (biblioteka publikowana do innych
projektów Danaco), których żaden plik **wewnątrz tego samego repo** nie importuje:**
```json
{ "exclude": ["exports"] }
```
Dla pakietów-bibliotek (nie aplikacji końcowych) całe wykrywanie „nieużywanych eksportów" bywa
niemiarodajne — z definicji ich eksporty mają być używane **na zewnątrz**, nie wewnątrz własnego repo.
Rozważ całkowite wyłączenie tej kategorii dla takich pakietów w monorepo, zamiast dodawać każdy
publiczny eksport osobno do listy wyjątków.

## Różnica względem `depcruise` i `eslint` w praktyce — kiedy którego użyć

| Pytanie | Narzędzie |
|---|---|
| „Czy ta zmienna w tej funkcji jest w ogóle używana?" | `eslint` (`no-unused-vars`) |
| „Czy ten plik/eksport jest używany **gdziekolwiek** w projekcie?" | `knip` |
| „Czy ta zależność w `package.json` jest w ogóle importowana w kodzie?" | `knip` |
| „Czy moduł `warstwa-ui` powinien móc importować z `warstwa-danych` bezpośrednio, czy tylko przez `warstwa-logiki`?" | `depcruise` (reguły granic architektonicznych — patrz skill osobny) |
| „Czy jest cykl importów A→B→C→A?" | `knip --cycles` **albo** `depcruise` (oba to wykrywają, knip jako część ogólnej analizy grafu, depcruise jako dedykowaną regułę z możliwością wizualizacji grafu) |

Dla pełnego obrazu porządku w repozytorium Danaco warto uruchamiać oba narzędzia — nie zastępują się
nawzajem, tylko patrzą na graf projektu z różnych perspektyw (knip: żywe/martwe; depcruise: dozwolone/
niedozwolone kierunki zależności).

## Wzorzec raportu porządkowego dla wielu projektów Danaco naraz

Przy ~30 projektach warto mieć jeden skrypt zbierający raport `knip --reporter json` z każdego
repozytorium do jednego zbiorczego podsumowania (np. do przeglądu raz na miesiąc, nie jako bramka
commita — patrz sekcja „Poziom jakości" w głównym pliku):

```bash
#!/usr/bin/env bash
for projekt in */; do   # w katalogu, w którym leżą projekty
  if [ -f "$projekt/knip.json" ] || [ -f "$projekt/package.json" ]; then
    echo "== $projekt =="
    (cd "$projekt" && knip --reporter json 2>/dev/null | python3 -c "
import json, sys
d = json.load(sys.stdin)
n_plikow = sum(len(i.get('files', [])) for i in d['issues'])
n_zaleznosci = sum(len(i.get('dependencies', [])) for i in d['issues'])
n_eksportow = sum(len(i.get('exports', [])) for i in d['issues'])
print(f'martwe pliki: {n_plikow}, nieużywane zależności: {n_zaleznosci}, nieużywane eksporty: {n_eksportow}')
")
  fi
done
```

Taki zbiorczy przegląd pomaga priorytetyzować, które repozytoria najbardziej potrzebują porządków,
zamiast uruchamiać pełne sprzątanie „na wyczucie" bez danych. Uruchamiaj taki skrypt z ograniczonym
`nice`/`ionice`, jeśli robisz to dla wielu repozytoriów naraz na współdzielonym serwerze — sama
analiza knip jest lekka per projekt, ale zsumowana po ~30 projektach może na chwilę obciążyć CPU
bardziej niż pojedyncze zwykłe zadanie. Rozłóż taki przegląd w czasie (np. partiami po kilka
projektów) zamiast jednego wielkiego przebiegu przez całe portfolio naraz, szczególnie przy
ograniczonym miejscu na dysku i innych usługach działających równolegle na tym samym serwerze produkcyjnym.

## Interpretacja liczby zgłoszeń — kiedy to sygnał realnego problemu, a kiedy szum

Świeżo założony projekt zwykle ma zero albo bardzo mało zgłoszeń. Rosnąca liczba „nieużywanych
eksportów" w czasie zwykle oznacza jedno z dwóch: (a) naturalne starzenie się kodu po refaktoryzacjach
— warto sprzątać okresowo, albo (b) zbyt szeroki, domyślny eksport wszystkiego z każdego modułu jako
nawyk pisania kodu, niezależnie od realnej potrzeby — warto to omówić jako konwencję zespołu
(eksportuj tylko to, co faktycznie ma być publicznym API modułu, reszta zostaje wewnętrzna). Duża,
nagła liczba „nieużywanych plików" po dodaniu `knip.json` z nowym `entry` często oznacza błędną
konfigurację (zbyt wąski `entry`/`project`, patrz „Configuration hints" w przepisie 5 głównego pliku),
nie faktyczny martwy kod — zawsze najpierw podejrzewaj config, dopiero potem realny stan repozytorium,
gdy liczba zgłoszeń wygląda nierealistycznie wysoko względem znajomości projektu.
