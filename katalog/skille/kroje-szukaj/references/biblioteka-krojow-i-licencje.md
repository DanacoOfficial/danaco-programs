---
skill: kroje-szukaj
danaco-id: danaco-id-0578
program: kroje-szukaj
plik: references/biblioteka-krojow-i-licencje.md
temat: "Biblioteka krojów pisma serwera: źródła, indeks TSV, kategorie, polskie znaki, licencje i kroje tylko niekomercyjne"
---

# Biblioteka krojów i licencje

## Kiedy czytać ten plik

Czytaj go, gdy trzeba wiedzieć, skąd pochodzi dany krój i gdzie leży jego plik, jak zbudowany jest indeks
przeszukiwany przez `kroje-szukaj`, co znaczy kolumna `polskie_znaki`, czy krój wolno użyć komercyjnie i co
zrobić z krojem, który ma ograniczoną licencję.

## Spis treści

1. Źródła krojów na serwerze
2. Indeks wyszukiwalny
3. Kategorie i polskie znaki
4. Licencje krojów i ich skutki
5. Kroje niekomercyjne i warunkowe
6. Fontconfig i programy biurowe
7. Odświeżenie indeksu
8. Liczby

## 1. Źródła krojów na serwerze

Biblioteka leży w `/danaco-nexus/danaco-programs/zasoby` i jest tylko do odczytu dla kont; zapis robi właściciel serwera.

| Biblioteka | Ścieżka | Zawartość | Licencja |
|---|---|---|---|
| Google Fonts, pełne repozytorium | `web/kroje/google/{ofl,apache,ufl}/<rodzina>` | 2006 rodzin OFL, 52 Apache i UFL (Ubuntu); pliki TTF zmienne i statyczne oraz `METADATA.pb` z kategorią, projektantem, osiami i podzbiorami | OFL-1.1, Apache-2.0, UFL-1.0 |
| Fontshare (Indian Type Foundry) | `kroje/fontshare`, `web/kroje/fontshare` | 65 pozycji, między innymi Satoshi, Clash Display, General Sans, Switzer, Cabinet Grotesk, Gambarino | ITF Free Font License (komercyjnie bezpłatnie); szczegóły w `kroje/manifest.json` |
| Velvetyne | `kroje/velvetyne` | 41 krojów eksperymentalnych i display | OFL-1.1 |
| Collletttivo | `kroje/collletttivo` | 16 krojów, między innymi Absans, Mattone, Ronzino | OFL-1.1 |
| Tunera, usemodify, League | `kroje/{tunera,usemodify,league}` | kroje display i tekstowe | OFL-1.1, per pozycja w manifeście |
| kroje mono i inne | `kroje/inne` | 0xProto, Commit Mono, Departure Mono, Maple Mono, Monaspace | OFL-1.1 |
| Fontsource spoza Google | `kroje/fontsource/<id>` | 101 rodzin, między innymi Iosevka (5 odmian), Adwaita Sans i Mono, Aileron, Bagnard Sans, Clear Sans, Cooper Hewitt, DejaVu, FiraGO, iA Writer, Metropolis, Pretendard, LXGW WenKai, DSEG; pliki `static/*.{ttf,woff2}` i gotowy `<id>.css` z `@font-face` | per rodzina: OFL-1.1 (116 z 120), Apache-2.0, MIT, CC0, Unlicense |
| Polskie kroje GUST e-foundry | `kroje/polskie-gust/{antt,poltawski,iwona,kurier,tex-gyre}` | Antykwa Toruńska, Antykwa Półtawskiego, Iwona, Kurier, TeX Gyre (Heros zbliżony do Helvetiki, Termes do Timesa, Pagella do Palatino, Bonum, Schola, Adventor, Chorus, Cursor); OTF z pełnym ąćęłńóśźż | GUST Font License (LPPL 1.3c); Antykwa Toruńska: GUST Font Nosource License; użycie komercyjne dozwolone |
| Victor Mono, Intel One Mono, Uncut Sans | `kroje/inne/{victor-mono,intel-one-mono,uncut-sans}` | OTF i WOFF2 | OFL-1.1 |
| systemowe | `kroje/systemowe/{opentype,truetype,...}` | 242 pliki krojów zainstalowanych w systemie (Cascadia Code, Hack, Inter, DejaVu) | według pakietu dystrybucji |
| lista Fontsource | `kroje/fontsource/fontsource-meta.json` | metadane wszystkich 2100 rodzin Fontsource (1980 z Google Fonts i 120 innych) | brak |

Szczegóły rodziny Google Fonts: `web/kroje/google/ofl/<rodzina>/METADATA.pb` (projektant, osie, podzbiory, data
dodania) i `DESCRIPTION.en_us.html`.

## 2. Indeks wyszukiwalny

`kroje-szukaj` czyta indeks `/danaco-nexus/danaco-programs/zasoby/kroje/indeks-rodzin.tsv`, w którym jest jeden wiersz na
rodzinę. Obok leży `kroje/indeks.tsv` z jednym wierszem na plik (5928 plików). Kolumny indeksu plików: rodzina,
styl, waga, kategoria, polskie_znaki, zmienny, licencja, źródło, format, ścieżka. Nazwy kolumn indeksu rodzin
czytaj z pierwszego wiersza pliku (`head -n 1`), bo kolejność kolumn jest inna niż w indeksie plików.

Indeks krojów powstaje z następujących źródeł:

- `kroje/manifest.json` (pozycje spoza Google),
- `web/kroje/google/*/METADATA.pb`,
- `kroje/fontsource/*/metadata.json`,
- `kroje/polskie-gust`,
- `kroje/inne/{victor-mono,intel-one-mono,uncut-sans}`,
- `kroje/systemowe`.

Nowe źródło dopisuje się w słowniku `NOWE` skryptu budującego indeks.

## 3. Kategorie i polskie znaki

Kategorie w indeksie: `sans`, `serif`, `display`, `mono`, `handwriting` i `nieokreslona`. Nieznana kategoria w
poleceniu nie daje błędu, tylko wynik „0 wynikow”.

Wartość `polskie_znaki = tak` oznacza, że tablica znaków (cmap) pliku zawiera wszystkie 18 znaków:
ą ć ę ł ń ó ś ź ż oraz ich wielkie odpowiedniki. Sprawdzono to biblioteką fontTools. Na poziomie rodziny
wartość `tak` oznacza, że komplet ma co najmniej jeden plik rodziny. Stan z 2026-09-29: 1749 z 2448 rodzin ma
komplet polskich znaków.

Krój z `polskie_znaki = nie` może mieć ą i ę złożone mechanizmem `mark` z GPOS, ale przeglądarka tego nie
gwarantuje, więc traktuj taki krój jako niepełny. Wartość z indeksu nie zastępuje kontroli konkretnego pliku:
pokrycie potwierdź programem `hb-shape` albo `fontforge`. Wyświetlenie ą w przeglądarce niczego nie dowodzi,
bo przeglądarka podstawia brakujące glify z kroju zastępczego.

## 4. Licencje krojów i ich skutki

| Licencja | Komercyjnie | Atrybucja | Uwagi |
|---|---|---|---|
| OFL-1.1 | tak, także osadzanie w stronach, aplikacjach i PDF | nie | nie wolno sprzedawać samych plików; zmieniona wersja pod inną nazwą (Reserved Font Name) |
| Apache-2.0 | tak | zachowaj plik LICENSE przy dystrybucji plików | brak |
| UFL-1.0 (Ubuntu) | tak | nie | zmiany pod inną nazwą |
| GUST Font License, LPPL 1.3c | tak | nie | zmienione pliki pod inną nazwą; GUST Font Nosource to samo bez obowiązku źródeł |
| ITF Free Font License (Fontshare) | tak | nie | nie odsprzedawać plików |
| CC0-1.0 | tak | nie | brak |
| MIT | tak | zachowaj informację o licencji przy dystrybucji | brak |

W pracach dla klienta dodawaj opcję `--komercyjne`, a licencję wybranego kroju (kolumna `licencja`) zapisz w
dokumentacji projektu.

## 5. Kroje niekomercyjne i warunkowe

Decyzja właściciela z 29.09.2026: projekt nie jest komercyjny i nie będzie przez co najmniej rok, więc na
serwerze są też zasoby na licencjach niekomercyjnych (NC), bez licencji i z warunkiem „na tych samych zasadach”
(SA). Kroje PicNic, Velvelyne (CUTE) i bianzhidai (Be Nice) leżą w `kroje/velvetyne` na licencjach własnych i są
oznaczone jako warunkowe. W kolekcjach Uncut.wtf, Collletttivo i Bye Bye Binary nie ma pozycji NC ani „personal
use”.

Każdy `manifest.json` kolekcji ma pola: nazwa, zrodlo, commit_lub_wersja, licencja, komercyjnie (`nie`, `tak`
albo `warunkowo`), uwagi_licencyjne, uznanie_autorstwa, liczba_plikow, rozmiar_mb i data. Przed komercjalizacją
każdy użyty plik z ograniczeniem trzeba zastąpić albo wykupić licencję.

## 6. Fontconfig i programy biurowe

Fontconfig widzi `zasoby/kroje` rekurencyjnie, więc kroje desktopowe są od razu dostępne w LibreOffice,
Inkscape, Blenderze, Typst i Chromium (PDF). Wolne zamienniki znanych krojów komercyjnych: TeX Gyre Heros
zamiast Helvetiki i TeX Gyre Termes zamiast Timesa. Zamiennik konkretnego kroju komercyjnego wskazuje program
`kroj-zastepczy`, a rozpoznanie kroju ze zrzutu program `rozpoznaj-kroj`.

## 7. Odświeżenie indeksu

Indeks odbudowuje właściciel albo konto z prawem zapisu w `/danaco-nexus/danaco-programs/zasoby`, po zmianach w bibliotece:

```bash
/danaco-nexus/danaco-programs/zasoby/kroje/program/zbuduj_indeks_krojow.py
python3 /danaco-nexus/danaco-programs/katalog/zbuduj_indeks.py
```

Pierwszy skrypt przebudowuje `kroje/indeks*.tsv`, a drugi katalog programów. Skrypt indeksu czyta też
`tylko-niekomercyjnie/kroje/*/manifest.json`.

## 8. Liczby

| Pozycja | Wartość |
|---|---|
| pliki w indeksie | 5928 |
| rodziny w indeksie | 2448 |
| rodziny z kompletem polskich znaków | 1749 (stan 2026-09-29) |
| Google Fonts | 2006 rodzin OFL, 52 Apache i UFL |
| Fontsource spoza Google | 101 rodzin, około 1,2 GB (TTF i WOFF2) |
| GUST e-foundry | 5 kolekcji, 161 plików |

Manifesty: `kroje/manifest.json`, `kroje/fontsource/manifest.json`, `kroje/polskie-gust/manifest.json` i
`kroje/inne/*/manifest.json`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `kroje-szukaj` · danaco-id-0578 · plik `references/biblioteka-krojow-i-licencje.md`
