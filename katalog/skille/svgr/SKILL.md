---
name: svgr
description: "Zamienia pliki SVG na komponenty React i TypeScript (SVGR 8.1): ikony w rozmiarze 1em skalujące się z tekstem, kolor przez currentColor, optymalizacja SVGO, plik index.ts z eksportami całego katalogu, nazwa dostępna przez title, memo i React Native. Używaj zawsze, gdy zadanie brzmi: zrób komponenty z ikon SVG, zestaw ikon marki do aplikacji React, logo jako komponent TSX, ikony dziedziczące kolor z CSS, także gdy użytkownik nie wymienia svgr."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1111
  program: svgr
  dziedzina: web
  plik: SKILL.md
  wersja-programu: "8.1.0"
---

# svgr — SVG jako komponenty React

SVGR czyta plik, katalog albo stdin, czyści SVG przez SVGO, zamienia atrybuty na składnię JSX
(`stroke-width` → `strokeWidth`) i zapisuje komponent `.jsx` albo `.tsx` z `{...props}`, więc
`className`, `aria-*` i rozmiar przekazuje się jak do zwykłego `<svg>`. Działa bez przeglądarki,
w ułamku sekundy na katalog ikon.

## Kiedy svgr, a kiedy inny program

- **svgr** — ikony i logo w projekcie React (Vite, Next, React Native) jako komponenty.
- **svgo** — sama optymalizacja SVG bez zamiany na kod (strona bez Reacta, `<img src>`).
- **danaco-ikona** — wyszukanie i wyrenderowanie ikony ze zbiorów Iconify.
- **svg-sprite**, **fantasticon** — sprite SVG albo font ikon dla stron bez Reacta.

## Zasady pracy

1. **Ikony zawsze z `--icon`.** Bez tej opcji SVGO usuwa `viewBox`, gdy plik ma `width` i `height`
   — komponent dostaje stały rozmiar i przestaje się skalować. `--icon` zachowuje `viewBox`
   i ustawia `width="1em"`, więc ikona rośnie z `font-size` rodzica.
2. **Kolor przez `--replace-attr-values` z wartością PO optymalizacji.** SVGO skraca `#000000` do
   `#000`, więc `"#000000=currentColor"` niczego nie zmienia; podaj `"#000=currentColor"` (albo
   wyłącz SVGO `--no-svgo`). Sprawdź wynik `grep currentColor`.
3. **Wejście po `--`** (`svgr -d src/ikony -- svg/`), żeby katalog nie został wzięty za wartość opcji.
4. **Dostępność:** SVGO usuwa `<title>` z pliku źródłowego. Ikona niosąca znaczenie (przycisk bez
   tekstu) potrzebuje `--title-prop` i nazwy przy użyciu (`<Kosz title="Usuń" />`); ikona
   dekoracyjna dostaje `aria-hidden="true"`.
5. **Katalog = komponenty + `index.ts`** z eksportami; importuj zbiorczo
   `import { Strzalka } from "./ikony"`.

## Przepisy

Katalog ikon do TSX z kolorem `currentColor` i indeksem eksportów:

```bash przepis
mkdir ikony
printf '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"><title>Strzałka</title><path d="M5 12h14M13 5l7 7-7 7" stroke="#000000" fill="none" stroke-width="2"/></svg>\n' > ikony/strzalka.svg
printf '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"><circle cx="12" cy="12" r="9" stroke="#000000" fill="none"/></svg>\n' > ikony/zegar.svg
svgr --typescript --icon --replace-attr-values "#000=currentColor" -d src/ikony -- ikony/
cat src/ikony/index.ts
grep -o 'width="1em"\|stroke="currentColor"\|strokeWidth={2}' src/ikony/Strzalka.tsx | sort -u
# oczekiwane: export { default as Strzalka } from "./Strzalka";
# oczekiwane: export { default as Zegar } from "./Zegar";
# oczekiwane: stroke="currentColor"
# oczekiwane: strokeWidth={2}
# oczekiwane: width="1em"
```

Pułapka koloru i `viewBox`: zła wartość zamiany oraz brak `--icon` przy pliku z wymiarami:

```bash przepis
printf '<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24"><path d="M5 12h14" stroke="#000000"/></svg>\n' > ikona.svg
echo "zamiana #000000: $(svgr --replace-attr-values '#000000=currentColor' -- ikona.svg | grep -o 'stroke="[^"]*"')"
echo "bez --icon: $(svgr -- ikona.svg | grep -c viewBox || true) viewBox"
echo "z --icon: $(svgr --icon -- ikona.svg | grep -o 'viewBox="[^"]*"')"
# oczekiwane: zamiana #000000: stroke="#000"
# oczekiwane: bez --icon: 0 viewBox
# oczekiwane: z --icon: viewBox="0 0 24 24"
```

Nazwa dostępna (`--title-prop`), nazwy plików w kebab-case, stały rozmiar i `React.memo`:

```bash przepis
mkdir ikony
printf '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"><path d="M3 6h18"/></svg>\n' > ikony/kosz-na-smieci.svg
svgr --typescript --icon 32 --title-prop --memo --filename-case kebab -d wynik -- ikony/
ls wynik
grep -o 'title?: string\|width={32}\|memo(' wynik/kosz-na-smieci.tsx | sort -u
# oczekiwane: kosz-na-smieci.tsx
# oczekiwane: title?: string
# oczekiwane: width={32}
# oczekiwane: memo(
```

## Opcje używane na co dzień

| Opcja | Działanie |
|---|---|
| `-d, --out-dir KATALOG` | zapis plików i `index` zamiast stdout |
| `--typescript` | `.tsx` z typami `SVGProps<SVGSVGElement>` |
| `--icon [rozmiar]` | `1em` albo podany rozmiar, zachowany `viewBox` |
| `--replace-attr-values 'A=B'` | zamiana wartości atrybutów (kolory na `currentColor`) |
| `--title-prop`, `--desc-prop` | propsy `title` i `desc` z `aria-labelledby` |
| `--filename-case pascal\|kebab\|camel` | nazwy plików wyniku |
| `--memo`, `--ref` | `React.memo`, `forwardRef` |
| `--native` | komponenty dla `react-native-svg` |
| `--no-svgo`, `--svgo-config PLIK` | bez optymalizacji albo własne wtyczki SVGO |
| `--ignore-existing`, `--index-template PLIK` | bez nadpisywania istniejących, własny `index` |
| `--stdin`, `--stdin-filepath NAZWA` | wejście ze stdin z nazwą komponentu |

## Pułapki

- `--replace-attr-values` zamienia tekst wartości, nie rozumie kolorów: `black`, `#000` i `#000000`
  to dla niego różne wartości. Sprawdź źródłowe SVG i wynik po SVGO.
- `--no-svgo` zostawia `<title>` i wszystkie atrybuty edytora (Inkscape, Illustrator) — plik jest
  większy, ale nic nie znika; używaj, gdy SVGO psuje rysunek.
- Domyślnie powstaje plik `.js`/`.jsx` bez typów; w projekcie TypeScript zawsze `--typescript`.

## Weryfikacja wyniku

`tsc --noEmit` w projekcie, `grep viewBox` w każdym komponencie ikony, podgląd ikon w `storybook`
albo na stronie z różnymi `font-size` i kolorami tekstu.

## Pliki paczki

Paczka nie ma plików dodatkowych — całość jest w tym `SKILL.md`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `svgr` · danaco-id-1111 · plik `SKILL.md`
