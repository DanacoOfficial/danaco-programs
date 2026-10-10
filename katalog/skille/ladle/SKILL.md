---
name: ladle
description: "ladle 5.1.1 buduje lekki katalog komponentów React z plików .stories.tsx na Vite: nazwane historie z argumentami i kontrolkami, dekoratory, motyw jasny i ciemny, presety szerokości, dodatek dostępności (axe), dokumenty MDX, build w kilka sekund i stały adres każdej historii do zrzutów (?story=…&mode=preview). Używaj zawsze, gdy projekt ma komponenty React i trzeba pokazać warianty klientowi, zebrać stany w jednym miejscu, zrobić zrzuty do regresji wizualnej albo obejrzeć komponent bez uruchamiania aplikacji, także gdy nikt nie wymienia ladle. Projekt Vue to histoire, duży system z dodatkami i testami interakcji to storybook."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1088
  program: ladle
  dziedzina: web
  plik: SKILL.md
  wersja-programu: "5.1.1"
---

# ladle

Ladle zbiera komponenty React w katalogu: każdy nazwany eksport pliku `*.stories.tsx` to historia, a parametry (`args`) i ich kontrolki (`argTypes`) pozwalają zmieniać właściwości w przeglądarce. W odróżnieniu od cięższych katalogów build trwa 3–7 s i nie wymaga konfiguracji. Wersja `5.1.1` jest najnowszą na npm (stan 10.10.2026).

Środowisko serwera: nakładka `/danaco-nexus/danaco-programs/bin/ladle` uruchamia Node z projektu `/danaco-nexus/danaco-programs/web/prototypy-ui/program` (Vite 7, React 19, `@ladle/react` ze swoim Vite). `ladle --version` nie istnieje (`unknown option`): do sprawdzenia działania użyj `ladle --help`.

## Zanim zaczniesz: decyzja, nie narzędzie

Katalog z jedną historią `Default` na komponent nic nie pokazuje. Przeczytaj `references/koncepcja-katalogu.md`: trzy kierunki katalogu różniące się ideą (paleta decyzji, macierz motywów i szerokości, żywy dokument z zasadami), test koncepcji i banały do ominięcia.

## Przygotowanie projektu

1. `bash "$SKILL_DIR/scripts/przygotuj-projekt.sh" katalog-projektu` tworzy `node_modules` jako zwykły katalog z dowiązaniami do pakietów wspólnych, `package.json` z `"type": "module"`, `src/` i `.ladle/`. Do `ladle build` wystarczy dowiązanie całego `node_modules`, ale `ladle serve` zapisuje pamięć podręczną w `node_modules/.vite`, co przy dowiązaniu kończy się `EACCES`.
2. Pliki historii: `src/*.stories.tsx` obok komponentów (wzór: `assets/Przycisk.stories.tsx`). Wzorzec domyślny to `src/**/*.stories.{js,jsx,ts,tsx,mdx}`, więc komponent bez własnego pliku historii nie trafi do katalogu.
3. Katalog konfiguracji `.ladle/`: `config.mjs` (wzór: `assets/config.mjs`), `components.tsx` z globalnym `Provider` i importem tokenów (wzór: `assets/components.tsx`), opcjonalnie `head.html` dopisywany do `<head>`.
4. Dla `ladle serve` dodaj konfigurację Vite zezwalającą na pliki z pakietów wspólnych (wzór: `assets/vite.config.mjs`) i uruchamiaj z `--viteConfig vite.config.mjs`. Bez niej strona odpowiada komunikatem `outside of Vite serving allow list`.

## Polecenia

| Polecenie | Działanie |
|---|---|
| `ladle build` | katalog statyczny do `build/` (opcja `-o`), z `meta.json`; w automatyzacji zawsze to |
| `ladle serve -p PORT` | serwer deweloperski (domyślnie 61000), działa bez końca (`timeout` albo `trap`) |
| `ladle preview` | serwer zbudowanego katalogu (domyślnie port 8080) |
| `--theme light|dark|auto` | motyw startowy katalogu |
| `--stories glob`, `--config folder`, `--base ścieżka`, `--viteConfig plik` | wzorzec historii, folder konfiguracji, ścieżka bazowa, konfiguracja Vite |

Pomiar na tym serwerze: build projektu z czterema historiami trwa 3–7 s i daje ok. 0,5 MiB (z dodatkiem dostępności ok. 1 MiB).

## Adresy do zrzutów

Zbudowany katalog to strona statyczna, której stan wyznaczają parametry adresu:

| Parametr | Znaczenie |
|---|---|
| `story` | identyfikator historii z `meta.json`, np. `formularze--przycisk--drugi` |
| `mode=preview` | sam komponent bez menu i paneli (do zrzutów) |
| `theme` | `light`, `dark`, `auto` |
| `width` | szerokość w pikselach |
| `arg-<nazwa>` | wartość argumentu, np. `arg-children=Kup%20teraz&arg-wariant=drugi` |

Identyfikator powstaje z tytułu i nazwy historii: `storyName` ze znakami diakrytycznymi zmienia identyfikator (np. `główny`), więc zawsze czytaj identyfikatory z `meta.json`. Nieistniejący identyfikator daje stronę `Story not found`, którą `shot-scraper` zapisze jak zwykły zrzut: kontroluj zrzuty oczami albo przez porównanie z listą z `meta.json`. `scripts/zrzuty-historii.py` robi to w jednym wywołaniu.

## Przepisy

### Budowa katalogu z wzorców

```bash przepis
bash "$SKILL_DIR/scripts/przygotuj-projekt.sh" projekt
cp "$SKILL_DIR/assets/Przycisk.tsx" "$SKILL_DIR/assets/Przycisk.stories.tsx" projekt/src/
cp "$SKILL_DIR/assets/config.mjs" "$SKILL_DIR/assets/components.tsx" "$SKILL_DIR/assets/tokeny.css" projekt/.ladle/
cd projekt
nice -n 10 timeout 120 ladle build </dev/null > build.log 2>&1
grep -a -o "Ladle finished the production build" build.log
python3 -c "
import json
historie = json.load(open('build/meta.json'))['stories']
print(sorted(h['name'] for h in historie.values()))"
# oczekiwane: Ladle finished the production build
# oczekiwane: ['Drugi', 'Długi tekst', 'Główny', 'Wyłączony']
```

### Zrzuty historii w dwóch motywach

```bash przepis
bash "$SKILL_DIR/scripts/przygotuj-projekt.sh" projekt
cp "$SKILL_DIR/assets/Przycisk.tsx" "$SKILL_DIR/assets/Przycisk.stories.tsx" projekt/src/
cp "$SKILL_DIR/assets/config.mjs" "$SKILL_DIR/assets/components.tsx" "$SKILL_DIR/assets/tokeny.css" projekt/.ladle/
(cd projekt && nice -n 10 timeout 120 ladle build </dev/null > build.log 2>&1)
python3 "$SKILL_DIR/scripts/zrzuty-historii.py" projekt/build zrzuty --port 20984
python3 "$SKILL_DIR/scripts/zrzuty-historii.py" projekt/build zrzuty --port 20985 --motyw dark > /dev/null
ls zrzuty | wc -l
python3 -c 'import struct; print(*struct.unpack(">II", open("zrzuty/formularze--przycisk--główny-dark.png", "rb").read(24)[16:24]))'
# oczekiwane: Formularze / Przycisk / Długi tekst
# oczekiwane: 8
# oczekiwane: 400 120
```

Obejrzyj zrzut `Długi tekst` (zawijanie w wąskim kontenerze z dekoratora) i parę `główny` w obu motywach: zrzut pokazuje kontrast tokenów, którego sam build nie sprawdzi.

### Sprawdzenia: brak opcji wersji i pusty katalog

```bash przepis
# opcja-spoza-pomocy: --version — program zgłasza unknown option, przepis sprawdza właśnie to
ladle --version </dev/null 2>&1 | head -1 || true
mkdir -p pusty/src && cp "$SKILL_DIR/assets/Przycisk.tsx" pusty/src/
echo '{"type":"module"}' > pusty/package.json
ln -s /danaco-nexus/danaco-programs/web/prototypy-ui/program/node_modules pusty/node_modules
(cd pusty && nice -n 10 timeout 120 ladle build </dev/null > build.log 2>&1; echo "kod=$?")
python3 -c "import json; print('historii:', len(json.load(open('pusty/build/meta.json'))['stories']))"
# oczekiwane: unknown option '--version'
# oczekiwane: kod=0
# oczekiwane: historii: 0
```

Pusty katalog buduje się poprawnie z kodem 0: po buildzie zawsze sprawdź liczbę historii w `meta.json`.

## Pułapki

- `ladle --version` nie istnieje. Użyj `ladle --help` (`</dev/null` nie jest potrzebne dla `build`, ale `serve` i `preview` działają bez końca).
- Build bez żadnej historii kończy się kodem 0 i pustym katalogiem; sprawdź `meta.json`.
- Komponent bez pliku `*.stories.tsx` nie pojawia się w katalogu; React i `react-dom` muszą być widoczne w `node_modules` projektu.
- Nazwa historii z polskimi literami w `storyName` zmienia identyfikator, więc stare adresy i zrzuty przestają działać (`Story not found`).
- `ladle serve` przy symlinku całego `node_modules` kończy się `EACCES` w `node_modules/.vite`, a bez `--viteConfig` z `server.fs.allow` strona zgłasza `outside of Vite serving allow list`.
- Motyw ciemny katalogu ustawia `data-theme="dark"` na elemencie `html`, więc tokeny CSS kieruj selektorem `[data-theme="dark"]`.
- Interfejs Ladle jest po angielsku (Search, Story not found); po polsku są tytuły i nazwy historii.
- Katalogi `build/` i `node_modules` projektu dopisz do `.gitignore`.

## Pliki paczki

- `references/koncepcja-katalogu.md`: decyzja przed historiami, trzy kierunki, test koncepcji, banały dziedziny, przykład; czytaj przed zaprojektowaniem katalogu.
- `references/historie-i-konfiguracja.md`: argumenty i kontrolki, dekoratory, `Provider`, MDX, dodatki i pola konfiguracji (zweryfikowane w typach pakietu); czytaj przy pisaniu historii i konfiguracji.
- `references/dev-i-publikacja.md`: serwer deweloperski, adresy, zrzuty i wysyłka klientowi; czytaj, gdy katalog ma być pokazany lub porównywany.
- `scripts/przygotuj-projekt.sh`: przygotowanie `node_modules`, `package.json` i katalogów.
- `scripts/zrzuty-historii.py`: zrzut każdej historii z `meta.json` w wybranym motywie.
- `assets/Przycisk.tsx`, `assets/Przycisk.stories.tsx`: komponent z tokenami i historie z argumentami, kontrolkami i dekoratorem.
- `assets/config.mjs`, `assets/components.tsx`, `assets/tokeny.css`, `assets/vite.config.mjs`: konfiguracja z dodatkami, globalny `Provider`, tokeny w obu motywach i konfiguracja Vite dla serwera deweloperskiego.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ladle` · danaco-id-1088 · plik `SKILL.md`
