---
name: danaco-web-katalog
description: "Start strony od gotowców Danaco zamiast od zera i przeróbka ich na markę: wyszukuje w Danaco Web Kit (261 sekcji, 51 motywów, 12 presetów branżowych, 65 typów podstron) i w kolekcji zewnętrznej (744 szablony, 10 766 bloków z 43 bibliotek) ze zrzutami ekranu, a paczka uczy doboru do koncepcji, składania witryny z presetu, koloru marki z kontrolą kontrastu, podmiany fikcyjnej marki, strony głównej z własnych sekcji i pomiaru wyniku w trzech szerokościach w trybie jasnym i ciemnym. Używaj ZAWSZE przed napisaniem od zera sekcji, strony lub witryny, przy wyborze motywu, presetu, szablonu i bloku, także gdy użytkownik nie wymienia katalogu."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0099
  program: danaco-web-katalog
  dziedzina: danaco
  plik: SKILL.md
---

# danaco-web-katalog: gotowce Danaco jako start, nie jako wynik

`danaco-web-katalog` przeszukuje dwa zbiory gotowych składników stron i zwraca je z opisem, tagami, plikami, przykładowymi `props`
i zrzutami. Model zwykle bierze pierwszy wynik, składa preset i oddaje: strona jest poprawna technicznie i wygląda jak preset, z tekstem
domyślnym i cudzą marką w stopce. Ta paczka uczy, jak z gotowca zrobić stronę z ideą: **koncepcja, dobór, przeróbka na markę, pomiar i
oglądanie zrzutów**. Gotowiec daje strukturę, dostępność (WCAG 2.2 AA), tokeny i stany; ideę, treść, kolor marki i weryfikację dokładasz Ty.

| Zbiór | Położenie | Zawartość |
|---|---|---|
| Danaco Web Kit | `/danaco-nexus/danaco-programs/zasoby/web/kit` | Astro 7 i Tailwind 4: 261 sekcji, 51 motywów, 12 presetów branżowych, 65 typów podstron |
| kolekcja zewnętrzna | `/danaco-nexus/danaco-programs/zasoby/web/kolekcja` | 744 szablony stron (każdy ze zrzutem w `podglad/`) i 10 766 bloków z 43 bibliotek; przestarzałe i niedziałające usunięto 10–13.10.2026 |

Kit i kolekcja są tylko do odczytu: zawsze kopiuj wybrane pliki do projektu.

## Jak myśleć o zadaniu

1. **Koncepcja przed katalogiem.** Rdzeń marki, trzy kierunki różne ideą, wybór, dowód, zdanie na pierwszy ekran
   (`references/koncepcja-strony.md`, wzór karty: `assets/karta-koncepcji-strony.md`). Katalog ogranicza wybór do swoich pozycji;
   bez idei strona staje się średnią presetu.
2. **Przegląd poziomu wykonania.** `wzorce-przegladaj`, 3 arkusze kategorii `web`: trzy cechy najlepszych i trzy banały do ominięcia.
3. **Obejrzyj, zanim wybierzesz.** `szukaj --json`, arkusz kandydatów (`scripts/arkusz-kandydatow.py`), rubryka 0–2, próg 7 z 10
   (`references/dobor-do-koncepcji.md`). Motyw wybierz z trzech na zrzutach, w tym jednego spoza listy presetu.
4. **Przeróbka to sześć dźwigni, nie jedna**: kolor marki z kontrolą kontrastu, krój, treść i podmiana marki, własna strona główna,
   obrazy, ruch i gęstość (`references/przerabianie-na-marke.md`).
5. **Pętla wzroku z liczbami.** `scripts/kontrola-witryny.cjs` w trybie jasnym i ciemnym, zrzuty w 375, 768 i 1280 px obejrzane
   (Read na PNG), poprawki, ponowny pomiar (`references/kryteria-jakosci.md`).
6. **Ślad źródła.** Przy oddaniu: karta koncepcji, identyfikatory sekcji, motyw, preset, wynik pomiaru, lista zmian względem presetu.

## Cztery ścieżki

| Ścieżka | Kiedy | Start |
|---|---|---|
| A. preset z Kitu | witryna wielostronicowa dla jednej z 12 branż | `scripts/zloz-witryne.sh KATALOG MOTYW PRESET` |
| B. sekcje Kitu na własnej mapie | branża spoza presetów, nietypowa struktura | najbliższy preset jako szkielet, `site.yaml` od nowa |
| C. szablon z kolekcji | klient wskazał wygląd albo potrzebny panel | `szukaj --kolekcja --rodzaj szablon`, `references/szablony-z-kolekcji.md` |
| D. bloki z kodem | sekcja do istniejącego projektu | paczka `bloki-ui` (HTML, React), komponenty: paczka `shadcn` |

Odsyłanie zamiast powielania: klasy Tailwind, skala pisma i kolor to paczka `tailwindcss`; komponenty shadcn i panele to paczka
`shadcn`; archetypy hero, cennika i stopki z kodu HTML to paczka `bloki-ui`; koncepcja to skill `myslenie-koncepcyjne`
(`references/integracje.md`).

## Przepływ w skrócie

| # | Krok | Plik |
|---|---|---|
| 1 | wybór ścieżki, kolejność, kontrole | `references/przeplyw-pracy.md` |
| 2 | karta koncepcji, banały katalogu | `references/koncepcja-strony.md` |
| 3 | preset, motyw, sekcje, rubryka | `references/dobor-do-koncepcji.md` |
| 4 | skład strony głównej, źródło sekcji | `references/sklad-strony-i-motywy.md` |
| 5 | kolor, krój, treść, marka | `references/przerabianie-na-marke.md` |
| 6 | pomiar i oglądanie | `references/kryteria-jakosci.md` |
| 7 | kontrola końcowa witryny | `references/kontrola-witryny.md` |

Szablony wybieraj od drzewa kategorii (`danaco-web-katalog kategorie --rodzaj szablon`: rodzaj strony lub aplikacji i branża albo technologia), potem zawęź `szukaj` przez `--kategoria` i `--podkategoria`.

## Polecenia

```text
danaco-web-katalog szukaj FRAZA... [--kolekcja] [--rodzaj sekcja|motyw|preset|typ|szablon|blok]
                   [--kategoria K] [--podkategoria P] [--tag T] [--motyw M] [--tryb light|dark] [--urzadzenie desktop|phone]
                   [--biblioteka B] [--limit N] [--json]
danaco-web-katalog pokaz ID [--json]
danaco-web-katalog sekcje|motywy|presety|typy|szablony|bloki|biblioteki|kategorie|statystyki
danaco-web-katalog sciezka
```

| Polecenie | Działanie |
|---|---|
| `szukaj FRAZA` | wyszukiwanie; bez `--kolekcja` przeszukuje tylko Kit |
| `pokaz ID` | szczegóły: id, opis, kategoria, warianty, tagi, pliki, `przyklad_props`, `uzycie`, zrzuty |
| `sekcje`, `motywy`, `presety`, `typy` | listy zasobów Kitu (domyślnie 20 pozycji, `--limit 0` pokazuje wszystko) |
| `szablony`, `bloki`, `biblioteki`, `kategorie` | listy kolekcji i kategorii |
| `statystyki` | liczby zasobów (test działania) |
| `sciezka` | przeglądarka HTML katalogu ze zrzutami sekcji |
| `odswiez` | przebudowa indeksu i miniatur w katalogu programów; tylko na zlecenie koordynatora |

Opcje `szukaj`: `--kolekcja` dołącza kolekcję zewnętrzną; `--rodzaj` zawęża rodzaj; `--kategoria` kategorię sekcji albo rodzaj szablonu (nazwy:
`kategorie`, szablony: `kategorie --rodzaj szablon`); `--podkategoria` branżę lub technologię szablonu; `--tag`; `--motyw` i `--tryb` dobierają zrzuty; `--urzadzenie desktop|phone`; `--biblioteka`; `--limit N`; `--json`
(ścieżki bezwzględne i zrzuty); `--wszystkie`, `--tier` odsłaniają szablony archiwalne; `--wycofane` pozycje wycofane (po modernizacji
10.10.2026 brak takich: przestarzałe usunięto z kolekcji).

## Zasady działania

1. `szukaj` bez `--kolekcja` i bez `--rodzaj blok` albo `szablon` przeszukuje tylko Kit. Pusty wynik nie znaczy, że nic nie ma.
2. Wynik tekstowy skraca opisy. Dla agenta zawsze `--json`: ścieżki bezwzględne i zrzuty.
3. `odswiez` przebudowuje dane w katalogu programu; nie uruchamiaj go przy zwykłym wyszukiwaniu.
4. Pole `uzycie` ma gotowy fragment `{use: ..., props: {...}}` do `site.yaml`; pełne `props` w `pokaz ID --json`, pole `przyklad_props`.
5. Decyzja o źródle: Kit pierwszy (jeden system tokenów), kolekcja gdy Kit nie ma odpowiednika (blok przepisany na tokeny), od zera
   dopiero gdy nic nie pasuje, według `kit/KONTRAKT.md` (`references/sklad-strony-i-motywy.md`).

## Przepisy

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
jq -r '.wyniki[0].id' wynik.json
# oczekiwane: wynik-niepusty
# oczekiwane: pricing/billing-toggle
```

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
danaco-web-katalog presety --limit 0 > presety.txt
danaco-web-katalog motywy --limit 0 > motywy.txt
grep -q '^preset  saas ' presety.txt && echo preset-saas
grep -q '^motyw   saas-bright ' motywy.txt && echo motyw-saas-bright
# oczekiwane: preset-saas
# oczekiwane: motyw-saas-bright
```

### Przepis 6: kolekcja zewnętrzna, bloki cennika

```bash przepis
danaco-web-katalog szukaj cennik --kolekcja --rodzaj blok --json --limit 5 > bloki.json
python3 -c 'import json; json.load(open("bloki.json")); print("json-poprawny")'
# oczekiwane: json-poprawny
```

### Przepis 7: lista bibliotek

```bash przepis
danaco-web-katalog biblioteki > biblioteki.txt
test -s biblioteki.txt && echo lista-bibliotek
# oczekiwane: lista-bibliotek
```

### Przepis 8: usunięta biblioteka

```bash przepis
danaco-web-katalog szukaj cennik --kolekcja --rodzaj blok --biblioteka hyperui --json --limit 3 > aktualne.json
danaco-web-katalog szukaj cennik --kolekcja --rodzaj blok --biblioteka hyperui --wycofane --json --limit 3 > z-wycofanymi.json
python3 -c 'import json; print(json.load(open("aktualne.json"))["liczba"], json.load(open("z-wycofanymi.json"))["liczba"])'
# oczekiwane: 0 0
```

### Przepis 9: kolor marki z kontrolą kontrastu

Skrypt zamienia kolor na skalę `--brand-50…950` i dobiera stopień główny z kontrastem 4,5:1 na tłach; za jasny kolor na szarym tle
kończy się kodem 1.

```bash przepis
python3 -I "$SKILL_DIR/scripts/blok-marki.py" '#8A4B1F' > blok.css 2> raport.txt
grep -c -- '--brand-' blok.css
grep -o 'jasny: brand-[0-9]*' raport.txt
python3 -I "$SKILL_DIR/scripts/blok-marki.py" '#8A4B1F' --tlo-jasne '#808080' > /dev/null 2> zly.txt || echo "kod=$?"
cat zly.txt
# oczekiwane: 11
# oczekiwane: jasny: brand-600
# oczekiwane: kod=1
# oczekiwane: żaden stopień skali
```

### Przepis 10: podmiana fikcyjnej marki

Zamiana nazwy, wariantu bez polskich znaków i domeny; odmieniona forma „bistro Sóli” zostaje na liście do ręcznej poprawki (kod 1).

```bash przepis
mkdir -p witryna/content witryna/public
printf 'site:\n  name: Bistro Sól\n  url: https://bistrosol-przyklad.pl\n  locale: pl\n' > witryna/site.yaml
printf 'Bistro Sól zaprasza. Pisz: rezerwacje@bistrosol-przyklad.pl\nRano w bistro Sóli pachnie chlebem.\n' > witryna/content/o-nas.md
python3 -I "$SKILL_DIR/scripts/podmien-marke.py" witryna --nowa Zakwas --domena zakwas.pl > wynik.txt || echo "kod=$?"
grep -c 'zmienionych plików: 2' wynik.txt
grep -o 'pozostało: content/o-nas.md:2' wynik.txt
head -n 1 witryna/content/o-nas.md
# oczekiwane: kod=1
# oczekiwane: 1
# oczekiwane: pozostało: content/o-nas.md:2
# oczekiwane: Zakwas zaprasza. Pisz: rezerwacje@zakwas.pl
```

### Przepis 11: pomiar witryny w trzech szerokościach

Dwie strony statyczne: poprawna (0 błędów) i zła (obraz bez `alt`, nazwa fikcyjnej marki, brak `lang`); pomiar uruchamia zrzuty w
Chromium i kończy się kodem 1 dla złej.

```bash przepis
# limit: 240
export NODE_PATH=/danaco-nexus/danaco-programs/kod/node/lib/node_modules
mkdir -p dobra zla
printf '<!doctype html><html lang="pl"><head><meta charset="utf-8"><title>Piekarnia</title></head><body style="margin:0;font:16px sans-serif;background:#faf6f0;color:#1a1208"><main><h1 style="font-size:48px">Chleb na zakwasie</h1><p>Pieczemy od wtorku do soboty.</p><img src="data:image/gif;base64,R0lGODlhAQABAAAAACw=" alt="Bochenek"></main></body></html>\n' > dobra/index.html
printf '<!doctype html><html><head><meta charset="utf-8"><title>Zla</title></head><body><h1>Planora</h1><p>Plan</p><img src="data:image/gif;base64,R0lGODlhAQABAAAAACw="></body></html>\n' > zla/index.html
node "$SKILL_DIR/scripts/kontrola-witryny.cjs" dobra wyniki-dobra --zakazane Planora | tail -n 1
node "$SKILL_DIR/scripts/kontrola-witryny.cjs" zla wyniki-zla --zakazane Planora > zla.txt || echo "kod=$?"
grep -m1 -o 'alt-brak=1' zla.txt
grep -m1 -o 'zakazane napisy: Planora' zla.txt
ls wyniki-dobra | grep -c 'png$'
# oczekiwane: Razem błędów: 0
# oczekiwane: kod=1
# oczekiwane: alt-brak=1
# oczekiwane: zakazane napisy: Planora
# oczekiwane: 3
```

### Przepis 12: arkusz kandydatów ze zrzutów

```bash przepis
PY=/danaco-nexus/danaco-programs/kod/python/srodowiska/dane/bin/python
$PY -I -c "
from PIL import Image
for i, k in enumerate(['#cc3333', '#3366cc', '#33aa66']): Image.new('RGB', (640, 400), k).save(f'z{i}.png')"
printf '{"liczba":3,"wyniki":[{"id":"hero/a","zrzuty":[{"plik":"z0.png","tryb":"light","urzadzenie":"desktop"}]},{"id":"hero/b","zrzuty":[{"plik":"z1.png","tryb":"light","urzadzenie":"desktop"}]},{"id":"hero/c","zrzuty":[{"plik":"z2.png","tryb":"light","urzadzenie":"phone"}]}]}' > wynik.json
$PY -I "$SKILL_DIR/scripts/arkusz-kandydatow.py" arkusz.png --kolumny 3 < wynik.json > legenda.txt
cat legenda.txt
$PY -I -c "from PIL import Image; print(Image.open('arkusz.png').size)"
# oczekiwane: 3	hero/c
# oczekiwane: arkusz.png
# oczekiwane: (1440, 334)
```

### Przepis 13: złożenie witryny z presetu

```bash przepis-bez-uruchomienia
# powód: instalacja zależności przez pnpm i budowa 53 do 96 stron, ponad 15 s i zapis ok. 280 MB
sh $SKILL_DIR/scripts/zloz-witryne.sh "$PWD/klient-www" warm-earth restaurant
```

### Przepis 14: przebudowa indeksu

```bash przepis-bez-uruchomienia
# powód: przebudowuje dane i miniatury w katalogu programu, tylko na zlecenie koordynatora
danaco-web-katalog odswiez
```

### Przepis 15: szukaj po kategorii

```bash przepis
danaco-web-katalog kategorie --rodzaj szablon | grep -c '^blog '
danaco-web-katalog szukaj --rodzaj szablon --kategoria blog --podkategoria technologia --json --limit 1 | jq -r '.wyniki[0].rodzaj'
# oczekiwane: 1
# oczekiwane: szablon
```

## Złożenie witryny z Kitu

`scripts/zloz-witryne.sh KATALOG MOTYW PRESET` kopiuje rdzeń (`core`) bez `node_modules`, `demo` i podglądów, wszystkie sekcje, jeden
motyw i preset (`site.yaml` oraz `content`), ustawia `site.theme`, tworzy `danaco.config.mjs`, poprawia ścieżki w
`src/styles/global.css` i `tsconfig.json`, instaluje (`pnpm install --prefer-offline`) i buduje (`pnpm build`, wynik w `dist`).
Zmierzone 10.10.2026: preset `restaurant` z motywem `warm-earth`, 16 s łącznie, 53 strony. `README` Kitu podaje `--offline`, co
kończy się błędem „package mirror”; działa `--prefer-offline`.

Po złożeniu: `site.yaml` (nazwa, adres, kontakt), `package.json` (`name`), treść w `content/`, strona główna z własnych sekcji
(`replace: true`), podgląd `pnpm dev --host 127.0.0.1 --port PORT` (proces zakończ po teście).

## Najważniejsze progi (pełne w `references/kryteria-jakosci.md`)

| Cecha | Próg |
|---|---|
| przepełnienie poziome | 0 w 375, 768 i 1280 px |
| h1, `alt`, `lang` | dokładnie 1 h1; 0 obrazów bez `alt`; `lang="pl"` |
| kontrast tekstu | ≥ 4,5:1 (duży tekst ≥ 3:1), w trybie jasnym i ciemnym |
| kolor główny | ≥ 4,5:1 na `--color-bg`, `--color-surface` i `--color-surface-2` motywu |
| skala pierwszego ekranu | największy element ≥ 6 × treść na 1280 px, ≥ 2,5 × na 375 px |
| akcent | 1–3 elementy na ekran, poniżej 5% powierzchni |
| treść | po polsku, bez fikcyjnej marki presetu, bez tekstu domyślnego `home` |
| pomiar i zrzuty | `kontrola-witryny.cjs` kod 0 w obu trybach; zrzuty obejrzane |

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `szukaj` nic nie znajduje | przeszukuje tylko Kit | `--kolekcja` lub `--rodzaj blok` |
| lista kończy się na 20 pozycjach | domyślny limit | `--limit 0` |
| wynik tekstowy bez ścieżek | opisy skrócone | `--json` |
| `pnpm install --offline` błąd | brak metadanych w pamięci | `--prefer-offline` |
| strona wygląda jak preset | tekst domyślny, atrapa okna, cudza marka | własna strona główna, `podmien-marke.py` |
| link w kolorze marki słabo czytelny | kolor wpisany ręcznie | `blok-marki.py --motyw` |
| tryb ciemny niezmierzony | przełącznik czyta `localStorage` `danaco-mode` | `kontrola-witryny.cjs --tryb dark` |
| strona wygląda jak kilka stron | blok z kolekcji bez przepisania | tokeny Kitu |
| zmiany w Kicie znikają | Kit jest tylko do odczytu | praca na kopii w projekcie |
| zrzut szablonu Next z pustymi wykresami | serwer deweloperski | `scripts/podglad-szablonu.sh` (wersja produkcyjna) |
| setki błędów CSS w `vnu` | nowoczesne właściwości CSS | filtr `CSS:` |

Pełna diagnoza: `references/diagnoza.md`.

## Weryfikacja wyniku

1. `pnpm build` kod 0, liczba stron zgodna z `site.yaml`.
2. `kontrola-witryny.cjs` kod 0 w trybach jasnym i ciemnym, z `--zakazane` (stara marka presetu, „lorem”).
3. Zrzuty 375, 768 i 1280 px obejrzane (Read), osiem pytań z `references/kryteria-jakosci.md` odpowiedzianych.
4. `vnu`, `lychee`, `pa11y`, `lighthouse` według `references/kontrola-witryny.md`.
5. Karta koncepcji, identyfikatory sekcji i motyw w raporcie.

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `references/przeplyw-pracy.md` | na początku zlecenia: cztery ścieżki, kolejność kroków, kontrole, kryterium zatrzymania |
| `references/koncepcja-strony.md` | przed wyborem gotowca: karta, kierunki różne ideą, banały katalogu, test koncepcji |
| `references/dobor-do-koncepcji.md` | gdy wybierasz preset, motyw i sekcje: macierz branża–preset–motyw, archetypy strony głównej, rubryka |
| `references/sklad-strony-i-motywy.md` | gdy decydujesz o źródle sekcji (Kit, kolekcja, od zera), układasz kolejność sekcji, podmieniasz treść presetu |
| `references/przerabianie-na-marke.md` | po złożeniu witryny: sześć dźwigni, kolor marki, krój, treść, strona główna, obrazy |
| `references/szablony-z-kolekcji.md` | gdy klient wskazuje wygląd albo potrzebny panel: wybór po zrzutach, uruchomienie Next i Vite, pułapki |
| `references/kryteria-jakosci.md` | przed oddaniem i po zrzucie: progi pomiaru i wzroku, osiem pytań, lista kontrolna |
| `references/bledy-typowe-agenta.md` | przed wyborem i po pierwszym zrzucie: piętnaście błędów z poprawkami |
| `references/przyklad-piekarnia.md` | gdy chcesz zobaczyć cały przebieg z liczbami: piekarnia z presetu restauracji |
| `references/kontrola-witryny.md` | po złożeniu witryny: budowa, HTML, linki, dostępność, wydajność, wygląd |
| `references/integracje.md` | gdy zadanie dotyka kilku programów: podział z `bloki-ui`, `tailwindcss`, `shadcn`, potok witryny |
| `references/diagnoza.md` | gdy coś nie działa: objaw, przyczyna, naprawa |
| `scripts/zloz-witryne.sh` | składa witrynę z Kitu: rdzeń, sekcje, motyw, preset, budowa |
| `scripts/kontrola-witryny.cjs` | zrzuty w trzech szerokościach i pomiar witryny (przepełnienie, h1, `alt`, kontrast, zakazane napisy), tryb jasny i ciemny |
| `scripts/blok-marki.py` | kolor marki na skalę `--brand-*` z kontrolą kontrastu na tłach motywu |
| `scripts/podmien-marke.py` | podmiana fikcyjnej marki presetu i lista pozostałych wystąpień |
| `scripts/arkusz-kandydatow.py` | arkusz zrzutów z wyniku `szukaj --json` do oglądania kandydatów |
| `scripts/podglad-szablonu.sh` | instalacja, budowa produkcyjna i zrzuty szablonu Next lub Vite z kolekcji |
| `scripts/zrzut-strony.cjs` | zrzuty desktop i telefon strony pod adresem (używa go `podglad-szablonu.sh`) |
| `assets/karta-koncepcji-strony.md` | wzór karty koncepcji do wypełnienia przed wyborem gotowca |
| `assets/przyklad-zakwas/home-sekcje.yaml` | sekcje strony głównej piekarni: wzór własnej strony głównej z `replace: true` |
| `assets/przyklad-zakwas/tokeny-marki.css` | blok `@danaco:marka` wygenerowany dla koloru piekarni |
| `assets/przyklad-zakwas/start-1280.webp` | zrzut strony głównej po przeróbce: poziom odniesienia do porównania |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `danaco-web-katalog` · danaco-id-0099 · plik `SKILL.md`
