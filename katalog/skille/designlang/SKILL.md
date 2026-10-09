---
name: designlang
description: "designlang 13.3 — wyciąga system projektowy z żywej strony (Playwright/Chromium): kolory z rampami OKLCH, typografię, odstępy, promienie, cienie, ruch, kontrast WCAG, i zapisuje 35 plików (tokeny DTCG, Tailwind 3/4, motyw shadcn, zmienne Figma, theme.json WordPressa, DESIGN.md/AGENT.md); ocenia (`stats`, `score`, `lint`), porównuje (`diff`, `brands`, `battle`), ma serwer MCP. Uczy, jak ocenić system projektowy (taksonomia tokenów, skala typografii i odstępów, dyscyplina palety, kontrast liczony samodzielnie) i jak nie ufać ślepo heurystykom: sprawdzone na stronie wzorcowej i chaotycznej, gdzie część ocen kategorii była myląca, a ekstrakcja pominęła stan :hover i 5 z 6 odstępów. Sięgaj po ten skill przy „wyciągnij system projektowy ze strony klienta”, „audyt spójności wizualnej”, „porównaj markę z konkurencją”, „tokeny do Tailwind/Figma z istniejącej strony”. Motyw shadcn z koloru → `narzedzia-systemu-projektowego-web`; katalog komponentów → `storybook`."
license: designlang — pakiet npm bez jawnej licencji open source w pomocy; traktuj jako narzędzie do użytku wewnętrznego, bez redystrybucji kodu. Wyciągnięte dane należą do właściciela strony.
---

# designlang — ekstrakcja i ocena systemu projektowego

## 1. Do czego służy

`designlang URL` otwiera stronę w Chromium, zbiera style obliczone elementów i zapisuje komplet
plików: tokeny w wielu formatach, opis dla agentów (`DESIGN.md`, `AGENT.md`), ruch (CSS, GSAP,
Framer, WAAPI), stany formularzy, „DNA” wizualne, analizę SEO i stosu. Podpolecenia oceniają
system (`stats`, `score`, `grade`, `lint`), porównują strony (`diff`, `brands`, `battle`) i
udostępniają wynik przez MCP (`mcp`).

Kiedy NIE: kopia strony 1:1 (to szkic, nie klon — `clone` daje starter Next.js); treść tekstowa
(`trafilatura`); motyw shadcn z jednego koloru marki (`motyw-shadcn`); formalny audyt WCAG
(`achecker`, `pa11y` + człowiek).

## 2. Na serwerze

| Element | Wartość (sprawdzone 02.10.2026) |
|---|---|
| Polecenie | `/danaco-nexus/danaco-programs/bin/designlang`, wersja 13.3.2 |
| `designlang doctor` | Node, Playwright 1.63.0, Chromium `/danaco-nexus/danaco-programs/web/playwright/chromium-1243/…`, zapis, sieć — `All checks passed.` |
| Czas | `stats`/`score` 1 s na stronie lokalnej; pełna ekstrakcja 0,9 s → **35 plików** |
| Uwaga | `doctor` zakłada w bieżącym katalogu `design-extract-output/` — uruchamiaj w katalogu roboczym zadania |

Przy realnej ekstrakcji poprzedzaj polecenie `env -u DISPLAY` (Chromium bez ekranu). Strony
lokalne (`http://127.0.0.1:PORT`) działają — wygodne do prób i do budowanych projektów klienta.

## 3. Wiedza: jak ocenić system projektowy

Dobry system ma **mało decyzji powtarzanych konsekwentnie**:

| Obszar | Dobrze | Źle (sygnał w wynikach) |
|---|---|---|
| Tokeny | dwie warstwy: prymitywy (`blue-600`) → semantyka (`kolor-glowny`, `tekst-pomocniczy`); zmienne CSS | wartości wpisane wprost w style, `style=""` w HTML |
| Paleta | 1 kolor główny + rampa, neutralne, 3–4 kolory stanów; łącznie ~6–12 tokenów bazowych | wiele bliskich odcieni (`#aaa`, `#b0b0b0`, `#c4c4c4`), kolor główny z niską pewnością |
| Typografia | skala o stałym stosunku (1,2–1,333), 4–6 rozmiarów, 1–2 rodziny | rozmiary „na oko” (13, 14, 15, 19, 20, 22, 37 px) |
| Odstępy | jednostka bazowa 4 lub 8 px, skala 4/8/16/24/32/48 | 3, 5, 7, 9, 13, 17, 21, 27 px |
| Kształt | 1–3 promienie, 2–3 poziomy cienia | promień inny w każdym komponencie |
| Kontrast | tekst ≥ 4,5:1, duży tekst i elementy UI ≥ 3:1 (WCAG 2.2 AA) | jasnoszary tekst na białym, biały na pomarańczowym |
| Stany | `:hover`, `:focus-visible`, `:disabled` zdefiniowane tokenami | brak widocznego fokusu |

## 4. Przepisy (sprawdzone 02.10.2026 na dwóch stronach wzorcowych, 127.0.0.1:18110)

`dobry.html` — 6 kolorów jako zmienne CSS, odstępy 4/8/16/24/32/48, typografia 16/20/25/31,25 px
(stosunek 1,25), jeden promień 8 px, jeden cień, stan `:hover`. `chaos.html` — wartości wpisane
wprost, 12 kolorów, 8 rozmiarów pisma, odstępy 3–27 px, 3 promienie, jasnoszary tekst.

### Przepis 1. Szybki obraz: `stats`

```bash
env -u DISPLAY designlang stats http://127.0.0.1:18110/dobry.html
env -u DISPLAY designlang stats http://127.0.0.1:18110/chaos.html
```

| Wskaźnik | dobry | chaos |
|---|---|---|
| Grade | A · 94/100 | C · 74/100 |
| Primary | `#0b5fff` ×3, 100% conf | `#ff7a00` ×1, ~39% conf |
| Type scale | 4 sizes | 8 sizes |
| Spacing | no base · 1 steps | no base · 7 steps |
| Shape | 1 radii · 1 shadows | 3 radii · 1 shadows |
| Colours | 6 tokens | 12 tokens |
| WCAG | 100% | 0% |

Najbardziej wiarygodne są **liczby** (rozmiary, kolory, promienie, pewność koloru głównego),
nie ocena literowa.

### Przepis 2. `score` — kategorie i ich pułapki

```bash
env -u DISPLAY designlang score http://127.0.0.1:18110/chaos.html
# Color Discipline 100, Typography 100, Spacing 55, Shadows 100, Radii 100, Accessibility 0, Tokenization 50
# ! No consistent spacing base unit detected  ! 3 WCAG contrast failures
```

Strona chaotyczna dostała **100 za dyscyplinę kolorów i typografię** mimo 12 kolorów i 8 rozmiarów
pisma — kategorie `score` są łagodne. Strona wzorcowa dostała 70 za odstępy, choć ma czystą skalę
8 px (ekstrakcja wykryła tylko 8 px). Wnioski do raportu buduj z liczb z przepisu 1, z tokenów
(przepis 3) i z własnych pomiarów (przepis 4); `score` traktuj jako sygnał, nie werdykt.

### Przepis 3. Pełna ekstrakcja i kontrola jej kompletności

```bash
env -u DISPLAY designlang http://127.0.0.1:18110/dobry.html -o wynik --quiet      # 35 plików
jq -r 'paths(type=="object" and has("$value")) as $p | "\($p|join(".")) \(getpath($p)."$value")"' wynik/*-design-tokens.json | head
```

Tokeny DTCG mają warstwy `primitive` i `semantic`; dla strony wzorcowej: kolor `brand.primary
#0b5fff`, neutralne, rampy OKLCH 50–950 (wygenerowane), `spacing.s0 8px`, `radius.r0 8px`, cień,
rozmiary h1–h3. **Czego zabrakło** w porównaniu ze źródłem: koloru `:hover` (`#0846bd`), 5 z 6
odstępów (4, 16, 24, 32, 48 px); pojawił się neutralny `#000000`, którego strona nie używa.

Kontrola kompletności — prawdziwe zmienne strony z jej arkuszy:

```bash
shot-scraper javascript http://127.0.0.1:18110/dobry.html "Object.fromEntries([...document.styleSheets]
  .flatMap(s => [...s.cssRules]).filter(r => r.selectorText === ':root')
  .flatMap(r => [...r.style].filter(p => p.startsWith('--')).map(p => [p, r.style.getPropertyValue(p).trim()])))" | jq -c .
# {"--kolor-tlo":"#ffffff",…,"--kolor-glowny-ciemny":"#0846bd",…,"--odstep-1":"4px",…,"--rozmiar-3":"31.25px"}
```

Jeśli strona ma zmienne CSS — **one** są źródłem prawdy, a designlang uzupełnia obraz (rampy,
użycie, kontrast). Arkusze z innej domeny (CDN) mogą być niedostępne dla `cssRules` (CORS) — wtedy
zostaje ekstrakcja. Stany (`:hover`, `:focus`) dopisz ręcznie po przeglądzie CSS.

### Przepis 4. Kontrast liczony samodzielnie (do raportu dla klienta)

```python
def lum(h):
    c = [int(h.lstrip('#')[i:i+2], 16) / 255 for i in (0, 2, 4)]
    c = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]
def kontrast(a, b):
    la, lb = sorted((lum(a), lum(b)), reverse=True); return (la + 0.05) / (lb + 0.05)
```

| Para | Kontrast | AA tekst (4,5) | AA duży/UI (3) |
|---|---|---|---|
| `#59636e` na `#ffffff` (opis, dobry) | 6,11:1 | tak | tak |
| `#ffffff` na `#0b5fff` (przycisk, dobry) | 5,13:1 | tak | tak |
| `#aaaaaa` na `#ffffff` (opis, chaos) | 2,32:1 | **nie** | **nie** |
| `#ffffff` na `#ff7a00` (przycisk, chaos) | 2,61:1 | **nie** | **nie** |
| `#ffffff` na `#00b36b` (przycisk, chaos) | 2,74:1 | **nie** | **nie** |

`designlang lint wynik/*-design-tokens.json` (kod 1 przy błędach) na tokenach strony wzorcowej
zgłosił `5 fg/bg pair(s) fail WCAG AA` — sprawdza także pary z wygenerowanych ramp, których
strona nie używa. Dla raportu liczą się pary **faktycznie użyte**: tekst/tło z komponentów strony
(przepis 4) i wynik `achecker`/`pa11y` na żywej stronie.

### Przepis 5. Porównanie z konkurencją lub wersją poprzednią

```bash
env -u DISPLAY designlang diff http://127.0.0.1:18110/dobry.html http://127.0.0.1:18110/chaos.html
# ≠ Colors — primary: #0b5fff → #ff7a00     ≠ Accessibility — WCAG score: 100% → 0%
env -u DISPLAY designlang brands https://marka-a.pl https://marka-b.pl https://marka-c.pl
```

`diff` zapisuje `diff.md` i `diff.html`. Do porównania z konkurencją zestaw tabelę z przepisu 1
dla każdej marki (kolor główny, liczba kolorów, skala pisma, kontrast) — to czytelniejsze dla
klienta niż ocena literowa.

### Przepis 6. Wynik do dalszej pracy

- `*-tailwind-v4.css`, `*-tailwind.config.js`, `*-variables.css` → projekt Vite/Astro;
  `*-shadcn-theme.css` → projekt shadcn (porównaj z `motyw-shadcn`);
  `*-figma-variables.json` → import zmiennych w Figmie; `*-wordpress-theme.json` → motyw blokowy.
- `*-DESIGN.md` — zwięzły opis z metrykami (klasyfikacje z „heuristic confidence”) do kontekstu
  agenta piszącego nowy widok w stylu klienta.
- `designlang URL --json -q` — surowy JSON na stdout (klucze m.in. `colors`, `spacing`,
  `accessibility`, `components`, `breakpoints`) zamiast 35 plików.
- `--dark` (tryb ciemny), `--pages N`/`--depth N` (więcej podstron), `--ignore-widgets` (czaty
  i banery nie zanieczyszczają palety), `--palette N` (kompresja palety), `--cookie-file`
  (strony za logowaniem — plik sesji klienta, prawa 600).

## 5. Raport spójności wizualnej — kryteria dobrego wyniku

1. Tabela liczb (przepis 1) dla strony klienta i 2–3 konkurentów.
2. Lista par kontrastu użytych w interfejsie z wynikiem i rekomendacją zmiany koloru (przepis 4).
3. Proponowana skala: kolory (główny + rampa, neutralne, stany), typografia (stosunek, rozmiary),
   odstępy (baza 4/8 px), promienie, cienie — jako tokeny dwuwarstwowe.
4. Lista rozbieżności ekstrakcji ze źródłem (przepis 3), żeby nikt nie przyjął niepełnych tokenów.
5. Zrzuty przed/po (`shot-scraper`) przy proponowanych zmianach.

## 6. Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `error: unknown option '--system-chrome'` | flaga tylko w poleceniu głównym | nie używaj; wbudowany Chromium działa |
| `No browser available` z `--system-chrome` | nie widzi Chrome serwera | zostań przy domyślnej przeglądarce |
| kolor czatu jako „primary” | widżety firm trzecich | `--ignore-widgets` |
| za mało odstępów/kolorów w tokenach | ekstrakcja z elementów widocznych, bez stanów | przepis 3 (zmienne CSS), przegląd stanów |
| `lint` zgłasza kontrast, którego na stronie nie ma | pary z wygenerowanych ramp | oceniaj pary użyte (przepis 4) |
| katalog `design-extract-output/` w bieżącym katalogu | domyślne wyjście `doctor`/`mcp` | uruchamiaj w katalogu roboczym, `-o` |

## 7. Łączenie z innymi programami

| Program / skill | Rola |
|---|---|
| `shot-scraper` | zmienne CSS ze źródła, zrzuty do raportu |
| `achecker`, `pa11y` | kontrast i dostępność na żywej stronie |
| `narzedzia-systemu-projektowego-web` (`motyw-shadcn`, `kroj-zastepczy`) | motyw z koloru, krój zastępczy |
| `storybook`, `shadcn`, `vite` | wdrożenie tokenów w bibliotece komponentów |
| `starlight-nowy` | księga marki jako portal |

## 8. Licencja

`designlang` nie podaje licencji open source w pomocy — traktuj jako narzędzie wewnętrzne bez
redystrybucji. Kolory, kroje i układ wyciągnięte ze strony należą do jej właściciela; używaj ich
w projektach tego właściciela albo jako materiału analizy konkurencji, nie do kopiowania marki.
