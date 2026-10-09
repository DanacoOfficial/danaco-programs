---
name: danaco-web-katalog
description: "danaco-web-katalog to wyszukiwarka gotowych składników stron: Danaco Web Kit (261 sekcji, 51 motywów, 12 presetów, 65 typów podstron) i kolekcji zewnętrznej (1029 szablonów, 17 649 bloków z 54 bibliotek jak shadcn/ui, daisyUI, flowbite, hyperui) z licencjami i zrzutami ekranu, wynik tekstowy lub JSON dla agentów. Sięgaj po ten skill ZAWSZE przed napisaniem od zera sekcji strony (hero, cennik, stopka, formularz, siatka produktów), przy doborze motywu do projektu, wyborze presetu branżowego, składaniu witryny z Kitu i szukaniu bloku UI razem z jego licencją. Ikony, kroje, ilustracje i zasoby 3D to danaco-zasoby."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program danaco-web-katalog i Danaco Web Kit: własność Danaco; kolekcja zewnętrzna: licencja per pozycja"
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0099
  program: danaco-web-katalog
  dziedzina: danaco
  plik: SKILL.md
  wersja-programu: "brak numeru wersji w rejestrze"
---

# danaco-web-katalog

Skill programu `danaco-web-katalog`: wybór klocków i złożenie witryny z Danaco Web Kit. Ten plik jest rdzeniem i
mapą paczki; szczegóły tematyczne leżą w plikach `references/` i `scripts/`, opisanych w sekcji „Pliki paczki”.

## 1. Do czego służy `danaco-web-katalog`

`danaco-web-katalog` przeszukuje dwa zbiory gotowych składników stron i zwraca je z opisem, tagami, plikami,
przykładowymi `props`, licencją i zrzutami ekranu.

| Zbiór | Położenie | Zawartość |
|---|---|---|
| Danaco Web Kit | `/danaco-nexus/danaco-programs/zasoby/web/kit` | system Astro i Tailwind 4: 261 sekcji, 51 motywów, 12 presetów branżowych, 65 typów podstron |
| kolekcja zewnętrzna | `/danaco-nexus/danaco-programs/zasoby/web/kolekcja` | 1029 szablonów stron i 17 649 bloków z 54 bibliotek, każdy z licencją |

Cechy sekcji Kitu: nie znają motywu (znają tylko tokeny), mają schemat Zod, przykładowe dane po polsku,
działają bez JavaScriptu i spełniają WCAG 2.2 AA (kontrakt: `kit/KONTRAKT.md`).

Reguła podstawowa: przed napisaniem od zera jakiejkolwiek sekcji strony sprawdź przez `danaco-web-katalog`, czy
gotowy komponent już istnieje. Pisanie duplikatu marnuje czas i rozbija spójność witryny.

## 2. Kiedy użyć `danaco-web-katalog`, a kiedy innego programu

| Zadanie | Wybór |
|---|---|
| gotowa sekcja hero, cennik albo stopka do strony | `danaco-web-katalog` |
| szablon strony dla branży zamiast pisania od zera | `danaco-web-katalog` (preset lub szablon z kolekcji) |
| bloki shadcn/ui albo daisyUI na licencji MIT | `danaco-web-katalog --kolekcja` |
| motyw i zrzuty sekcji w trybie ciemnym | `danaco-web-katalog` z `--tryb dark` |
| ikony, kroje, ilustracje, zasoby 3D | `danaco-zasoby` |
| pojedyncze bloki z kodem do skopiowania | `bloki-ui` |
| ikony do sekcji | `danaco-ikona` |
| krój z Google Fonts | `danaco-kroj` |
| konfiguracja motywu shadcn | `motyw-shadcn`, `shadcn` |

## 3. Instalacja i ścieżki

| Element | Wartość |
|---|---|
| polecenie | `danaco-web-katalog` |
| ścieżka | `/danaco-nexus/danaco-programs/bin/danaco-web-katalog` |
| dziedzina w rejestrze | danaco |
| stan w rejestrze | działa, zweryfikowano 2026-10-01 |
| test działania | `danaco-web-katalog statystyki` |
| Kit | `/danaco-nexus/danaco-programs/zasoby/web/kit` (tylko do odczytu) |
| kolekcja | `/danaco-nexus/danaco-programs/zasoby/web/kolekcja` (tylko do odczytu) |
| powiązane programy | `bloki-ui`, `danaco-zasoby`, `shadcn`, `motyw-shadcn` |

Gdzie działa:

- na `danaco-nexus` polecenie `danaco-web-katalog` uruchamiasz po nazwie,
- na innych serwerach przez serwer MCP `danaco-programy` i narzędzie `uruchom`.

Kit i kolekcja są tylko do odczytu. Zawsze kopiuj wybrane pliki do projektu.

## 4. Polecenia

```text
danaco-web-katalog szukaj FRAZA... [--kolekcja] [--rodzaj sekcja|motyw|preset|typ|szablon|blok]
                   [--kategoria K] [--tag T] [--motyw M] [--tryb light|dark] [--urzadzenie desktop|phone]
                   [--biblioteka B] [--licencja MIT|Apache-2.0|ISC|CC0-1.0] [--limit N] [--json]
danaco-web-katalog pokaz ID [--json]
danaco-web-katalog sekcje|motywy|presety|typy|szablony|bloki|biblioteki|kategorie|statystyki
danaco-web-katalog sciezka
```

| Polecenie | Działanie |
|---|---|
| `szukaj FRAZA` | wyszukiwanie; bez `--kolekcja` przeszukuje tylko Kit |
| `pokaz ID` | szczegóły pozycji: id, nazwa, opis, kategoria, warianty, tagi, pliki, przyklad_props, uzycie, zrzuty |
| `sekcje`, `motywy`, `presety`, `typy` | listy zasobów Kitu |
| `szablony`, `bloki`, `biblioteki`, `kategorie` | listy zasobów kolekcji i kategorii |
| `statystyki` | liczba zasobów (test działania) |
| `sciezka` | przeglądarka HTML katalogu ze zrzutami wszystkich sekcji |
| `odswiez` | przebudowuje indeks i miniatury w katalogu programów; tylko na zlecenie koordynatora |

### Opcje `szukaj`

| Opcja | Znaczenie |
|---|---|
| `--kolekcja` | dołącza kolekcję zewnętrzną |
| `--rodzaj` | zawęża rodzaj: sekcja, motyw, preset, typ, szablon, blok |
| `--kategoria K` | kategoria sekcji |
| `--tag T` | tag |
| `--motyw M` | motyw, do którego dobierane są zrzuty |
| `--tryb light\|dark` | tryb jasny lub ciemny zrzutów |
| `--urzadzenie desktop\|phone` | urządzenie zrzutów |
| `--biblioteka B` | biblioteka bloków kolekcji |
| `--licencja` | MIT, Apache-2.0, ISC lub CC0-1.0 |
| `--limit N` | liczba wyników |
| `--json` | wynik JSON z pełnymi ścieżkami i zrzutami |
| `--wszystkie`, `--tier` | pokazuje także szablony archiwalne |

## 5. Zasady działania

1. `szukaj` bez `--kolekcja` i bez `--rodzaj blok` albo `--rodzaj szablon` przeszukuje tylko Kit. Pusty wynik
   nie znaczy, że nic nie ma.
2. Wynik tekstowy skraca opisy. Dla agenta i skryptu zawsze `--json`: zawiera ścieżki bezwzględne i zrzuty.
3. Szablony archiwalne są ukryte. Odsłaniają je `--wszystkie` i `--tier`.
4. `odswiez` przebudowuje dane i miniatury w katalogu programu. Nie uruchamiaj go przy zwykłym
   wyszukiwaniu.
5. Wynik `szukaj` ma pole `uzycie` z gotowym fragmentem `{use: ..., props: {...}}` do `site.yaml`.
6. Pełne `props` bierz z `pokaz ID --json`, pole `przyklad_props`.

Przykład: `danaco-web-katalog szukaj cennik --limit 4` zwraca `pricing/billing-toggle` (przełącznik
miesięcznie i rocznie bez JavaScriptu, `:has()`), `pricing/legal-fees` (widełki kancelarii),
`pricing/tiers` i `pricing/price-list`. Zapytanie `danaco-web-katalog szukaj cennik --json --limit 1` zwróciło
169 trafień, z pierwszą sekcją `pricing/billing-toggle`.

## 6. Decyzja: Kit, kolekcja czy od zera

1. Kit pierwszy: sekcje są spójne, a gdy sekcja ma kilka wariantów (`warianty`), wybierz wariant zamiast pisać
   nową.
2. Kolekcja, gdy Kit nie ma odpowiednika: blok przepisz na kontrakt Kitu (tokeny, `props` ze schematem, bez
   zewnętrznych skryptów).
3. Licencja przed użyciem: MIT, Apache-2.0, ISC i CC0-1.0 bez warunków; `aceternity` zakazuje redystrybucji
   plików źródłowych, `animate-ui` ma MIT z Commons Clause; `[brak licencji]` oznacza wszystkie prawa
   zastrzeżone.
4. Od zera dopiero, gdy nic nie pasuje, według `KONTRAKT.md`.

Szczegóły, skład strony głównej i dobór motywu: `references/sklad-strony-i-motywy.md`.

## 7. Przepisy

Wszystkie przepisy uruchamiaj w pustym katalogu. Zmienna `SKILL_DIR` wskazuje katalog tej paczki.

### Przepis 1: test działania

```bash przepis
danaco-web-katalog statystyki > statystyki.txt && test -s statystyki.txt && echo dziala
# oczekiwane: dziala
```

### Przepis 2: wyszukiwanie sekcji cennika w formacie JSON

```bash przepis
danaco-web-katalog szukaj cennik --json --limit 1 > wynik.json
test -s wynik.json && echo wynik-niepusty
grep -c 'pricing/billing-toggle' wynik.json
# oczekiwane: wynik-niepusty
# oczekiwane: pricing/billing-toggle
```

Wynik JSON ma pełne ścieżki i zrzuty. Pierwszą sekcją cennika jest `pricing/billing-toggle`.

### Przepis 3: wynik tekstowy z limitem

```bash przepis
danaco-web-katalog szukaj cennik --limit 4
# oczekiwane: pricing/tiers
```

### Przepis 4: szczegóły sekcji z przykładowymi `props`

```bash przepis
danaco-web-katalog pokaz pricing/tiers --json
# oczekiwane: przyklad_props
```

### Przepis 5: preset i motyw na listach

```bash przepis
danaco-web-katalog presety | grep -q saas && echo preset-saas
danaco-web-katalog motywy | grep -q saas-bright && echo motyw-saas-bright
# oczekiwane: preset-saas
# oczekiwane: motyw-saas-bright
```

### Przepis 6: kolekcja zewnętrzna z licencją MIT

```bash przepis
danaco-web-katalog szukaj cennik --kolekcja --rodzaj blok --licencja MIT --json --limit 5 > bloki.json
python3 -c 'import json; json.load(open("bloki.json")); print("json-poprawny")'
# oczekiwane: json-poprawny
```

### Przepis 7: lista bibliotek i licencji

```bash przepis
danaco-web-katalog biblioteki > biblioteki.txt
test -s biblioteki.txt && echo lista-bibliotek
# oczekiwane: lista-bibliotek
```

### Przepis 8: złożenie witryny z presetu

```bash przepis-bez-uruchomienia
# powód: wymaga Kitu w zasobach serwera, instalacji zależności przez pnpm i budowy 96 stron
sh $SKILL_DIR/scripts/zloz-witryne.sh "$PWD/klient-www" saas-bright saas
```

### Przepis 9: przebudowa indeksu

```bash przepis-bez-uruchomienia
# powód: przebudowuje dane i miniatury w katalogu programu, tylko na zlecenie koordynatora
danaco-web-katalog odswiez
```

## 8. Złożenie witryny z Kitu

Skrypt `scripts/zloz-witryne.sh KATALOG MOTYW PRESET` wykonuje przepis Kitu z jedną poprawką instalacji:

1. kopiuje rdzeń Kitu (`core`) bez `node_modules`, `demo` i podglądów,
2. kopiuje wszystkie sekcje, jeden motyw i preset (`site.yaml` oraz `content`),
3. tworzy `danaco.config.mjs` z ustawieniami katalogów i motywu,
4. poprawia ścieżki w `src/styles/global.css` i `tsconfig.json`,
5. instaluje zależności: `pnpm install --prefer-offline`,
6. buduje: `pnpm build`, wynik w `dist`.

Poprawka instalacji: `README` Kitu podaje `--offline`, co kończy się komunikatem „Failed to resolve ... package
mirror”. Działa `--prefer-offline` (3,2 s). Budowa trwa 9,8 s i daje 96 stron dla presetu `saas`.

Po złożeniu:

- uzupełnij `site.yaml` (nazwa, adres, kontakt, `site.theme`) i `package.json` (`name`),
- podmień treść w `content/`,
- podgląd: `pnpm dev --host 127.0.0.1 --port PORT` z portu przydzielonego zadaniu, a po teście zatrzymaj proces,
- sprawdź jakość według `references/kontrola-witryny.md`.

## 9. Najczęstsze pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `szukaj` nic nie znajduje | przeszukuje tylko Kit | `--kolekcja` lub `--rodzaj blok` |
| wynik tekstowy bez ścieżek | opisy skrócone | `--json` |
| `pnpm install --offline` kończy się błędem | brak metadanych w pamięci podręcznej | `--prefer-offline` |
| budowa nie widzi sekcji albo motywu | niepoprawione ścieżki | `scripts/zloz-witryne.sh` |
| strona wygląda jak kilka różnych stron | bloki z kolekcji wklejone bez zmian | przepisz na tokeny Kitu |
| w witrynie klienta nazwa „Planora” | treść presetu nie podmieniona | `grep -ri planora content site.yaml` |
| blok z restrykcyjną licencją | nie sprawdzono `biblioteki` | `--licencja MIT` |
| setki błędów CSS w `vnu` | nowoczesne właściwości CSS | filtr `CSS:` |
| indeks się zmienił po `odswiez` | przebudowa danych | tylko na zlecenie koordynatora |
| zmiany w Kicie znikają | Kit jest tylko do odczytu | pracuj na kopii w projekcie |

## 10. Weryfikacja wyniku

1. `danaco-web-katalog statystyki` kończy się bez błędu.
2. Wynik `szukaj --json` jest poprawnym JSON i zawiera ścieżki bezwzględne.
3. Licencja wybranego bloku jest dozwolona w projekcie (`pokaz ID --json`).
4. Po złożeniu witryny: `pnpm build` zwraca 0, a liczba stron zgadza się z oczekiwaną.
5. Brak nazwy fikcyjnej firmy presetu w `content`, `site.yaml` i `dist`.
6. Kontrola HTML, linków, dostępności i wyglądu według `references/kontrola-witryny.md`.

## 11. Scenariusze zleceń

### Scenariusz A: gotowa sekcja do strony

1. `danaco-web-katalog szukaj FRAZA --json --limit 5`.
2. Wybierz sekcję i wariant; `danaco-web-katalog pokaz ID --json`.
3. Skopiuj plik sekcji lub użyj wpisu `{use: ..., props: {...}}` w `site.yaml`.
4. Sprawdź kontrast i działanie bez JavaScriptu.

### Scenariusz B: szablon strony dla branży

1. `danaco-web-katalog presety`, wybierz preset zgodny z branżą.
2. Sprawdź `recommendedThemes` w `meta.json` presetu.
3. `scripts/zloz-witryne.sh` z presetem i motywem.
4. Podmień treść i dane kontaktowe, sprawdź witrynę.

### Scenariusz C: motyw do nowego projektu

1. `danaco-web-katalog motywy`, wybierz 2 do 3 motywów według branży.
2. Zbuduj witrynę, zmień `site.theme`, porównaj na zrzutach (`sciezka`, `shot-scraper`).
3. Kolory marki: skopiuj motyw i zmień `tokens.css`, sprawdź kontrast.

### Scenariusz D: blok z konkretnej biblioteki

1. `danaco-web-katalog szukaj FRAZA --kolekcja --rodzaj blok --biblioteka shadcn --licencja MIT --json`.
2. Zapisz licencję i źródło bloku w dokumentacji projektu.
3. Przepisz blok na tokeny Kitu, jeśli witryna korzysta z Kitu.

### Scenariusz E: brak odpowiednika

Jeśli ani Kit, ani kolekcja nie mają sekcji, napisz ją według `KONTRAKT.md` (`Section.astro`, `schema.ts`,
`example.json`, `meta.json`), żeby dało się ją dodać do Kitu.

## 12. Lista kontrolna

Przed użyciem składnika:

- [ ] sprawdzono Kit przed kolekcją, kolekcję przed pisaniem od zera,
- [ ] użyto `--json` przy pracy agenta,
- [ ] licencja składnika sprawdzona,
- [ ] składnik skopiowany do projektu (Kit i kolekcja są tylko do odczytu),
- [ ] blok z kolekcji przepisany na tokeny Kitu.

Przed oddaniem witryny:

- [ ] `pnpm build` bez błędów,
- [ ] treść presetu podmieniona,
- [ ] kontrola HTML, linków, dostępności i wyglądu przeprowadzona,
- [ ] proces podglądu zatrzymany.

## 13. Słownik pojęć

| Pojęcie | Znaczenie |
|---|---|
| Kit | Danaco Web Kit, własny system sekcji i motywów |
| sekcja | gotowy komponent strony, na przykład `pricing/tiers` |
| motyw | zestaw tokenów kolorów, krojów, promieni i ruchu |
| preset | mapa całej witryny dla branży z treścią przykładową |
| typ podstrony | gotowy układ podstrony, na przykład integracje |
| kolekcja | zewnętrzny zbiór szablonów i bloków z licencjami |
| `props` | parametry sekcji zgodne ze schematem Zod |
| token | zmienna projektowa zamiast stałego koloru lub wymiaru |
| wariant | odmiana tej samej sekcji |

## 14. Łączenie z innymi programami

- `danaco-zasoby`: biblioteki npm, kroje, ilustracje, 3D, Lottie.
- `danaco-ikona`: ikony do sekcji; `danaco-kroj`: kroje z Google Fonts.
- `vnu`, `lychee`, `pa11y`, `axe`, `lighthouse`: kontrola jakości witryny.
- `shot-scraper`: zrzuty ekranu.
- `pagefind`: wyszukiwarka, w Kicie wbudowana.
- `bloki-ui`, `shadcn`, `motyw-shadcn`: bloki i motywy shadcn.

## 15. Mapa: cel i polecenie

| Cel | Polecenie |
|---|---|
| sprawdzić, że program działa | `danaco-web-katalog statystyki` |
| znaleźć sekcję Kitu | `danaco-web-katalog szukaj FRAZA --json` |
| znaleźć blok z kolekcji | `danaco-web-katalog szukaj FRAZA --kolekcja --rodzaj blok --json` |
| znaleźć szablon strony | `danaco-web-katalog szukaj FRAZA --kolekcja --rodzaj szablon --json` |
| ograniczyć do licencji MIT | `--licencja MIT` |
| ograniczyć do jednej biblioteki | `--biblioteka shadcn` |
| zobaczyć sekcję w trybie ciemnym | `--tryb dark` |
| zobaczyć sekcję na telefonie | `--urzadzenie phone` |
| zobaczyć szczegóły pozycji | `danaco-web-katalog pokaz ID --json` |
| pobrać przykładowe `props` | `pokaz ID --json`, pole `przyklad_props` |
| przejrzeć listę motywów | `danaco-web-katalog motywy` |
| przejrzeć listę presetów | `danaco-web-katalog presety` |
| przejrzeć typy podstron | `danaco-web-katalog typy` |
| przejrzeć biblioteki i licencje | `danaco-web-katalog biblioteki` |
| przejrzeć kategorie | `danaco-web-katalog kategorie` |
| obejrzeć zrzuty wszystkich sekcji | `danaco-web-katalog sciezka` |
| złożyć witrynę | `scripts/zloz-witryne.sh KATALOG MOTYW PRESET` |

## 16. Wzorce wywołań

Sekcja po frazie, kilka wyników, ścieżki dla agenta:

```bash
danaco-web-katalog szukaj hero --json --limit 5
```

Sekcja z kategorii, w trybie ciemnym na telefonie:

```bash
danaco-web-katalog szukaj formularz --kategoria contact --tryb dark --urzadzenie phone --json --limit 3
```

Blok shadcn na licencji MIT:

```bash
danaco-web-katalog szukaj cennik --kolekcja --rodzaj blok --biblioteka shadcn --licencja MIT --json --limit 5
```

Wywołanie z rejestru (kolekcja, JSON, pięć wyników):

```bash
danaco-web-katalog szukaj cennik --kolekcja --json --limit 5
```

Szczegóły pozycji z przykładowymi `props`:

```bash
danaco-web-katalog pokaz pricing/tiers --json
```

Wszystkie szablony archiwalne w wynikach:

```bash
danaco-web-katalog szukaj sklep --kolekcja --rodzaj szablon --wszystkie --json --limit 10
```

W przykładach zmień frazę i kategorię na właściwe dla zlecenia. Nazwy kategorii sprawdź poleceniem
`danaco-web-katalog kategorie`, zanim użyjesz `--kategoria`.

## 17. Szablon wpisu o wyborze składnika

Dla każdego wybranego składnika zapisz w dokumentacji projektu wpis w tej samej kolejności pól:

1. Identyfikator (na przykład `pricing/tiers`) albo nazwa bloku z kolekcji.
2. Zbiór: Kit czy kolekcja, a w kolekcji nazwa biblioteki.
3. Licencja i jej źródło (`pokaz ID --json`).
4. Wariant i `props` użyte w `site.yaml`.
5. Zmiany względem wzoru: przepisanie na tokeny, usunięte skrypty zewnętrzne.
6. Kontrola: kontrast, działanie bez JavaScriptu, wynik `pa11y`.

Zasady wpisu:

- jedna pozycja katalogu to jeden wpis,
- licencja zapisana przed pierwszym użyciem składnika,
- brak licencji jest decyzją „nie używać”, dopóki właściciel nie rozstrzygnie inaczej.

## 18. Pomiary

Sprawdzone 02.10.2026 na `danaco-nexus`:

| Element | Wynik |
|---|---|
| wyszukiwanie | natychmiastowe |
| `szukaj cennik --json --limit 1` | 169 trafień, pierwsza sekcja `pricing/billing-toggle` |
| złożenie witryny z presetu `saas` i motywu `saas-bright` | 96 stron |
| instalacja zależności | 3,2 s |
| budowa | 9,8 s |
| linki wewnętrzne | 9024 linki, 0 błędów, 0,2 s (`lychee`) |
| dostępność | `pa11y`: „No issues found!” |

## 19. Decyzje przy niejednoznacznej sytuacji

| Sytuacja | Decyzja |
|---|---|
| Kit ma sekcję w kilku wariantach | wybierz wariant, nie pisz nowej |
| Kit nie ma odpowiednika, kolekcja ma | blok jako wzór, przepisz na tokeny Kitu |
| blok bez licencji | nie używaj |
| blok z restrykcyjną licencją | nie używaj w projekcie klienta bez decyzji właściciela |
| nic nie pasuje | napisz sekcję według `KONTRAKT.md` |
| klient ma własne kolory marki | skopiuj motyw i zmień `tokens.css` |
| wątpliwości co do kontrastu | `pa11y` w trybie jasnym i ciemnym |
| błąd w samym Kicie | zgłoś koordynatorowi, popraw kopię w projekcie |

## 20. Czego nie robić

- Nie edytuj plików w Kicie ani w kolekcji: są tylko do odczytu.
- Nie uruchamiaj `odswiez` przy zwykłym wyszukiwaniu.
- Nie wklejaj bloku z kolekcji bez przepisania na tokeny Kitu.
- Nie używaj bloku bez sprawdzenia licencji.
- Nie zostawiaj w witrynie klienta nazwy fikcyjnej firmy z presetu.
- Nie zostawiaj uruchomionego `pnpm dev` po teście.

## 21. Licencja programu

Narzędzie `danaco-web-katalog` i Danaco Web Kit są własnością Danaco. Kolekcja zewnętrzna ma licencję per
pozycja; sprawdzaj ją poleceniami `pokaz` i `biblioteki`.

## 22. Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `references/sklad-strony-i-motywy.md` | gdy decydujesz o źródle sekcji, układasz stronę główną, dobierasz motyw albo podmieniasz treść presetu |
| `references/kontrola-witryny.md` | gdy sprawdzasz złożoną witrynę przed oddaniem albo diagnozujesz błąd budowy |
| `scripts/zloz-witryne.sh` | gdy składasz witrynę z presetu i motywu Kitu (przepis 8) |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `danaco-web-katalog` · danaco-id-0099 · plik `SKILL.md`
