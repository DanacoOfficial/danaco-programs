---
skill: tailwindcss
danaco-id: danaco-id-1246
program: tailwindcss
plik: references/typografia-i-rytm.md
temat: "Skala typografii, interlinia, długość wiersza, pary krojów, polska typografia i rytm pionowy w Tailwind 4"
---

# Typografia i rytm pionowy

Kiedy czytać ten plik: przy dobieraniu krojów, definiowaniu skali pisma w `@theme`, ustawianiu
nagłówków i długich tekstów oraz gdy zrzut wygląda „płasko” mimo poprawnych kolorów. Typografia niesie
60–80% wrażenia w interfejsach tekstowych; domyślna skala Tailwinda (`text-sm`…`text-9xl`) jest
zbiorem rozmiarów, nie systemem.

## Skala: mało rozmiarów o stałym stosunku

Pomiar paczki ostrzega, gdy na stronie jest więcej niż 14 różnych rozmiarów obliczonych. Dobry
ekran ma **5–9** (strona wzorcowa Nexus Home: 17 wartości na całej witrynie, ale to ok. 8 ról,
bo `clamp()` wylicza inną liczbę w każdej szerokości). Każda rola to osobna decyzja. Wybierz stosunek według charakteru:

| Stosunek | Wrażenie | Przykład od 17 px (treść) |
|---|---|---|
| 1,2 (mała tercja) | gęsty interfejs, panel | 17 → 20,4 → 24,5 → 29,4 → 35,3 |
| 1,25 (wielka tercja) | strona usługowa, uniwersalny | 17 → 21,3 → 26,6 → 33,2 → 41,5 → 51,9 |
| 1,333 (kwarta) | publikacja, nagłówki wyraziste | 17 → 22,7 → 30,2 → 40,3 → 53,7 |

Interfejs aplikacji używa mniejszych stopni (treść 14 px, drobny 12–13 px, tytuł 24 px, wskaźnik 28 px),
bo gęstość jest wartością; strona marketingowa — większych (treść 17–18 px, `h1` 56–80 px).

Skala jako tokeny (nazwy po roli, nie po rozmiarze; `--text-*--line-height`, `--letter-spacing`
i `--font-weight` w `@theme` są obsługiwane):

```css
@theme {
  --text-drobny: 0.875rem;          --text-drobny--line-height: 1.55;
  --text-tresc: 1.0625rem;          --text-tresc--line-height: 1.65;
  --text-wstep: clamp(1.1875rem, 1.1rem + 0.4vw, 1.375rem);  --text-wstep--line-height: 1.55;
  --text-sekcja: clamp(2rem, 1.45rem + 2.2vw, 3rem);
  --text-sekcja--line-height: 1.08; --text-sekcja--letter-spacing: -0.018em;
  --text-tytul: clamp(2.625rem, 1.6rem + 4.4vw, 5rem);
  --text-tytul--line-height: 1.02;  --text-tytul--letter-spacing: -0.028em;
}
```

Użycie: `text-tytul`, `text-sekcja`, `text-tresc`. Jedna klasa niesie rozmiar, interlinię i tracking,
więc nie da się ich rozjechać.

### Płynne rozmiary

Wzór na `clamp(min, wyraz-wolny + nachylenie·vw, max)` dla zakresu okien 360–1280 px:

```
nachylenie [vw]     = (max − min)[rem] · 1600 / (1280 − 360)
wyraz wolny [rem]   = min − (max − min) · 360 / (1280 − 360)
```

Przykład `h1` od 2,25 do 4,25 rem: nachylenie 3,478 vw, wyraz wolny 1,467 rem →
`clamp(2.25rem, 1.467rem + 3.478vw, 4.25rem)` (przy 375 px daje 36,5 px, przy 1280 px 68 px);
w praktyce zaokrąglij do czytelnych liczb i **obejrzyj zrzuty w 375, 768 i 1280 px**. Płynne mają
być nagłówki i odstępy sekcji; treść zostaje stała (17 px), bo płynny tekst akapitu zaskakuje.

## Interlinia i tracking zależą od rozmiaru

| Rola | Rozmiar | Interlinia | Tracking |
|---|---|---|---|
| treść | 16–18 px | 1,55–1,7 | 0 |
| tekst drobny, podpisy | 12–14 px | 1,4–1,55 | 0 do +0,01em |
| wstęp | 19–22 px | 1,5–1,6 | 0 |
| nagłówek h3 | 20–26 px | 1,25–1,35 | −0,005em |
| nagłówek h2 | 28–48 px | 1,08–1,2 | −0,01 do −0,02em |
| nagłówek h1 | 44–80 px | 1,0–1,1 | −0,02 do −0,035em |
| etykieta WIELKIMI | 11–13 px | 1,3–1,4 | +0,08 do +0,14em |
| liczby w tabeli | dowolny | jak tekst | `tabular-nums` |

Dlaczego: im większe pismo, tym mniejszy odstęp między wierszami wygląda dobrze (oko widzi całość, nie
czyta linii), a ścisły tracking pogrubia wrażenie nagłówka; małe wersaliki bez rozstrzelenia zlewają
się. Pułapka Tailwinda: `text-5xl` i większe mają w domyślnym motywie interlinię **1**, co dla nagłówka
łamiącego się na 3 wiersze jest za ciasne dla polskich znaków diakrytycznych (ogonki i kreski kolidują
z wierszem niżej) — ustaw własną w tokenie.

## Długość wiersza

Akapit: **45–75 znaków** w wierszu (optimum ok. 66). W Tailwindzie `max-w-[65ch]`, `max-w-prose`
(65ch) albo `max-w-[34rem]` przy 17 px. Nagłówki mają własny limit: `max-w-[20ch]` utrzymuje 2–3
wiersze (`text-balance` równoważy łamanie). Pomiar paczki wypisuje ostrzeżenie dla akapitów
powyżej 85 znaków w wierszu.

Kolumna węższa niż 35 znaków tworzy poszarpane brzegi; w wąskich kolumnach wyłącz justowanie
(`text-left`), a długie słowa łam `wrap-anywhere` albo `hyphens-auto` z `lang="pl"`.

## Para krojów: decyzja, nie domyślność

Kroje dostępne na serwerze (`/danaco-nexus/danaco-programs/zasoby/kroje`, polskie znaki sprawdzone
poleceniem `fc-list :lang=pl family`): Newsreader, Literata, Lora, IBM Plex Serif (szeryfowe);
Figtree, Manrope, Inter, IBM Plex Sans, Libre Franklin, Outfit, Archivo (bezszeryfowe);
Bricolage Grotesque (nagłówkowy o osobowości); JetBrains Mono, IBM Plex Mono (stałej szerokości).

| Wrażenie | Nagłówek | Tekst | Gdzie |
|---|---|---|---|
| rzemiosło, zaufanie, ciepło | Newsreader | Figtree | strona usługowa, kancelaria, pracownia |
| spokój, klinika, edukacja | IBM Plex Serif | IBM Plex Sans | formularze, medycyna, urzędy |
| energia, handel | Bricolage Grotesque | Manrope | cennik, sprzedaż, start-up |
| narzędzie, gęstość | Inter | Inter + JetBrains Mono dla identyfikatorów | panel, tabele |
| publikacja, długi tekst | Literata | Literata | blog, raport |

Zasady: (1) maksymalnie dwie rodziny; (2) kontrast między nimi — szeryfowy z bezszeryfowym albo ta sama
rodzina w różnych grubościach, nie dwa podobne bezszeryfy; (3) do 3 grubości na stronie (400, 500/600,
700); (4) kroje zmienne z osią `opsz` (Newsreader, Inter, Literata) dobierają szczegóły do rozmiaru
automatycznie, dzięki `font-optical-sizing: auto` (domyślne).

### Wysyłka krojów: przytnij do polskiego WOFF2

Pełny plik kroju to 100–900 KB, przycięty do polskiego zestawu — 10–30 KB:

```bash
$SKILL_DIR/scripts/fonty-na-strone.sh Figtree "/danaco-nexus/danaco-programs/zasoby/kroje/Figtree[wght].ttf" "300 900" fonty
# fonty/figtree.woff2: 13284 B, plus blok @font-face w fonty/fonty.css
```

W `@theme`: `--font-sans: "Figtree", ui-sans-serif, system-ui, sans-serif;` — kolejność awaryjna ma
istnieć, a `font-display: swap` jest w wygenerowanym `@font-face`. Wzorce paczki odwołują się do
krojów po nazwie rodziny (zainstalowane na serwerze), co wystarcza do zrzutów; na stronę klienta
zawsze przycięty WOFF2.

## Polska typografia

| Zasada | Zapis | Dlaczego |
|---|---|---|
| spacja twarda po jednoliterowych spójnikach i przyimkach (a, i, o, u, w, z) | `w&nbsp;domu`, `z&nbsp;drewna` | sierota na końcu wiersza psuje akapit |
| spacja twarda w liczbach i przed jednostką | `18&nbsp;000&nbsp;zł`, `22&nbsp;123&nbsp;45&nbsp;67` | liczba nie łamie się w środku |
| cudzysłów polski | „tak” (U+201E i U+201D) | prosty `"` zdradza maszynę |
| półpauza w zakresach | `6–8 tygodni` (U+2013) | łącznik jest krótszy |
| wielokropek jako jeden znak | `…` | stały odstęp |
| liczby tabelaryczne w kolumnach | `tabular-nums` (klasa `liczby` w `podstawy.css`) | cyfry równo pod sobą |
| `lang="pl"` na `<html>` | atrybut | poprawne łamanie, czytniki |
| wersaliki z diakrytykami | `uppercase` wystarczy | sprawdź na zrzucie, że krój ma Ą Ć Ę Ł Ń Ó Ś Ź Ż |

Sprawdzenie pokrycia treści znakami kroju po przycięciu: `pyftsubset` z opcją
`--no-ignore-missing-unicodes` (skrypt `fonty-na-strone.sh` ją ustawia) zatrzyma budowę przy
braku znaku zamiast po cichu podstawić inny krój.

## Rytm pionowy

Rytm to powtarzalność odstępów: wszystkie odstępy to wielokrotności bazy 4 px (`--spacing: 0.25rem`
w Tailwindzie to robi domyślnie). Praktyczne reguły:

1. **Nagłówek bliżej swojej treści.** Nad nagłówkiem sekcji 2–3 × więcej niż pod nim: `mt-14` nad,
   `mt-4` pod. Nagłówek „pływający” w środku odstępu wygląda jak błąd.
2. **Etykieta, nagłówek, akapit, działanie** to cztery elementy o odstępach 16, 20, 32 px (przykład:
   `mt-4` po etykiecie, `mt-5` po nagłówku, `mt-8` przed przyciskami); zapisz je raz jako wzorzec.
3. **Jednostka rytmu = interlinia treści.** Przy 17 px i 1,65 to 28 px: odstępy między akapitami
   i sekcjami układaj wielokrotnościami 14 lub 28 px (`my-7`), a nie 20 i 30.
4. **Odstęp między akapitami nie jest pustym wierszem.** `mt-4` do `mt-5` w akapitach ciągłych,
   w `prose` (`@plugin "@tailwindcss/typography"`, wbudowane w CLI) skala jest już ustawiona.
5. **Rytm sekcji** (`siatka-i-odstepy.md`): `py-sekcja` jako token płynny, zmienna gęstość sekcji.

## Pomiar i przegląd

```bash
node $SKILL_DIR/scripts/zrzuty-i-pomiar.mjs file://$PWD/index.html --katalog zrzuty --nazwa strona
# wypisuje "rozmiary tekstu (px)" w każdej szerokości: oczekuj 5–9 wartości
```

Na zrzucie sprawdź: czy `h1` ma wyraźnie największy rozmiar i wygląda dobrze w 2–3 wierszach, czy
nagłówki łamią się w sensownych miejscach (`text-balance`), czy nad nagłówkiem sekcji jest
więcej przestrzeni niż pod nim, czy liczby w kolumnach są równo pod sobą.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `tailwindcss` · danaco-id-1246 · plik `references/typografia-i-rytm.md`
