---
name: danaco-zasoby
description: "danaco-zasoby: jedno wyszukiwanie po wszystkich gotowych zasobach serwera naraz: biblioteki npm (React, Vue, Astro), szablony stron, bloki, ikony, kroje, ilustracje i grafika, modele 3D, animacje ruchu i dźwięki. OBOWIĄZKOWO użyj przy budowie strony lub aplikacji, gdy trzeba sprawdzić, czy potrzebny gotowiec (biblioteka wykresów, szablon portfolio, model 3D, animacja Lottie, dźwięk interfejsu) już jest na serwerze, zamiast pobierać go z internetu albo budować od zera, oraz na początku większego zadania jako szybkie statystyki zasobów. Skill prowadzi też przez ocenę licencji, zgodności wersji i ciężaru znalezionego gotowca."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program danaco-zasoby: narzędzie wewnętrzne Danaco; licencje zawartości w polu licencja każdej pozycji"
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0100
  program: danaco-zasoby
  dziedzina: danaco
  plik: SKILL.md
  wersja-programu: "narzędzie wewnętrzne"
---

# danaco-zasoby

Skill opisuje polecenie `danaco-zasoby`, wspólną wyszukiwarkę zasobów serwera danaco-nexus. Znalezienie
kandydata to połowa pracy. Druga połowa to ocena: licencja, zgodność wersji z resztą projektu, ciężar
zależności i spójność. Ten skill prowadzi przez obie.

## Do czego służy

`danaco-zasoby` przeszukuje jednym poleceniem manifesty wszystkich zasobów serwera i zwraca dla każdej
pozycji nazwę, opis, licencję i ścieżkę na dysku. Dzięki temu przed dodaniem zależności albo pobraniem
czegokolwiek z internetu można sprawdzić, czy gotowiec już jest na serwerze.

Zasoby, które przeszukuje polecenie:

| Rodzaj (`--rodzaj`) | Co zawiera |
|---|---|
| `biblioteka` | biblioteki npm (React, Vue, Astro i inne) w półce pnpm |
| `szablon` | szablony całych stron z kolekcji |
| `bloki` | biblioteki bloków i sekcji stron |
| `ikony` | zestawy ikon (Iconify i ikony 3D) |
| `kroj` | kroje pisma spoza Google Fonts |
| `grafika` | ilustracje i grafika |
| `3d` | modele 3D |
| `animacja` | animacje Lottie |
| `ruch` | zasoby ruchu |
| `dzwiek` | dźwięki, w tym dźwięki interfejsu |

Pomiar z 02.10.2026 na danaco-nexus: polecenie `statystyki` pokazało razem 3362 pozycji (biblioteka 1053,
szablon 1029, animacja 459, ikony 265, 3d 208, kroj 190, bloki 54, ruch 43, grafika 41, dzwiek 20). Wywołanie
trwa poniżej 40 ms. Instalacja z półki do nowego projektu trwała 0,47 s bez sieci.

## Kiedy użyć, a kiedy innego programu

| Potrzeba | Polecenie |
|---|---|
| czy jest biblioteka do X (wykresy, tabele, edytor, mapy) | `danaco-zasoby szukaj X --rodzaj biblioteka`, potem ocena |
| szablon całej strony | `--rodzaj szablon`, potem `danaco-web-katalog` (Kit czy kolekcja) |
| pojedyncze bloki z biblioteki bloków | `--rodzaj bloki` wskazuje bibliotekę; bloki pojedynczo: `danaco-web-katalog` i `bloki-ui` |
| konkretna ikona jako SVG | `danaco-ikona` (render, kolor, rozmiar); `danaco-zasoby` wskaże tylko zestaw |
| kroje Google Fonts | `danaco-kroj` i `kroje-szukaj`; tu tylko kroje spoza Google Fonts |
| zdjęcia | `zdjecia-szukaj` |
| logotypy marek | `logo-marki` |
| model 3D, animacja Lottie, dźwięk, ilustracja | `--rodzaj 3d`, `animacja`, `dzwiek`, `grafika`; konwersja: `gltf-transform`, `f3d`, `ffmpeg` |

Zasada rozstrzygania: `danaco-zasoby` odpowiada na pytanie „co już mamy”. Gdy potrzebny jest render ikony,
konkretny krój Google Fonts, zdjęcie albo logo marki, użyj wyspecjalizowanego programu z tabeli.

### Czego danaco-zasoby nie robi

- Nie renderuje ikon ani nie konwertuje zasobów. Wskazuje ścieżkę, a przetwarzanie robią inne programy.
- Nie indeksuje Google Fonts. Te kroje wyszukuje `kroje-szukaj`.
- Nie ocenia licencji za użytkownika. Podaje pole `licencja` pozycji, a decyzja należy do wykonawcy.
- Nie waliduje wartości `--rodzaj`. Błędna nazwa rodzaju daje wynik „Brak wynikow.” z kodem 0.
- Nie pokazuje szablonów archiwalnych bez opcji `--wszystkie`.

## Instalacja i ścieżki na serwerze

| Element | Wartość |
|---|---|
| Polecenie | `danaco-zasoby` |
| Ścieżka | `/danaco-nexus/danaco-programs/bin/danaco-zasoby` |
| Zasoby | `/danaco-nexus/danaco-programs/zasoby` (tylko do odczytu) |
| Manifesty | `/danaco-nexus/danaco-programs/zasoby/*/manifest.json` |
| Półka bibliotek npm | `/danaco-nexus/danaco-programs/zasoby/web-biblioteki`, instrukcja w `README.md` tego katalogu |
| Magazyn pnpm | `/danaco-nexus/danaco-programs/zasoby/pnpm/store/v11` |
| Serwer | danaco-nexus (programy Danaco działają wyłącznie tu) |
| Test działania | `danaco-zasoby statystyki` |

`/danaco-nexus/danaco-programs` jest szafką tylko do odczytu. Zasoby kopiuj do katalogu projektu i pracuj na kopii.
Nigdy nie edytuj plików w półce, bo są twardymi dowiązaniami do wspólnego magazynu i zmiana trafiłaby do
każdego projektu.

## Polecenie i opcje

```
danaco-zasoby szukaj FRAZA... [--rodzaj R] [--limit N] [--wszystkie] [--json]
danaco-zasoby statystyki [--json]
```

| Opcja | Znaczenie |
|---|---|
| `--rodzaj R` | zawęża do rodzaju: `biblioteka`, `szablon`, `bloki`, `ikony`, `kroj`, `grafika`, `3d`, `animacja`, `ruch`, `dzwiek` |
| `--limit N` | liczba wyników; `--limit 0` oznacza wszystko; domyślnie ostatni wiersz to `... i N wiecej` |
| `--wszystkie` | dołącza szablony oznaczone jako archiwalne |
| `--json` | wynik jako obiekt z polami `liczba` i `wyniki` |

Wynik `--json` ma kształt `{"liczba": N, "wyniki": [{rodzaj, id, nazwa, kategoria, opis, licencja,
sciezka, zrodlo, ...}]}`. Szablony mają dodatkowo pole `tier`.

### Jak działa wyszukiwanie

- Słowa frazy łączy operator AND: każde musi trafić w nazwę, id, kategorię albo opis.
- Ranking: trafienie w nazwę ma wagę 3, w id lub kategorię 2, w opis 1.
- Opis zasobów jest w języku mieszanym. Pomiar: `szukaj postac --rodzaj 3d` dało 0 trafień, a `character`
  modele Kenney. `szukaj klik --rodzaj dzwiek` dało 2 trafienia, a `click` 0.
- Brak wyników i błędny rodzaj dają ten sam komunikat i kod 0. Przy zerze sprawdź pisownię rodzaju i
  spróbuj frazy w drugim języku, a potem pojedynczego słowa.

## Zasady uruchamiania

1. **Rodzaj zawsze zawężaj.** Szeroka fraza w rodzaju dowolnym zwraca setki pozycji ze wszystkich źródeł.
2. **Przy zerze sprawdź język i rodzaj.** Fraza po polsku i po angielsku, jedno słowo zamiast frazy.
3. **Zasoby tylko kopiuj.** Przetwarzaj kopię w projekcie, nie oryginał w półce.
4. **Wersje z manifestu.** Przy instalacji bibliotek podawaj wersje z manifestu, bo bez wersji pnpm pyta
   rejestr o `latest`.
5. **`--prefer-offline`, nie `--offline`.** Druga opcja kończy się błędem o brakującym lustrze pakietu.
6. **Licencję czytaj przed użyciem.** Pole `licencja` rozstrzyga o wolno-nie wolno.
7. **Jedna biblioteka na zadanie.** Sprawdź `package.json` projektu przed dodaniem nowej.

## Ocena znalezionego gotowca

Szczegółowa ocena bibliotek npm i szablonów jest w plikach `references/`. Skrót:

| Pytanie | Odpowiedź dobra | Sygnał ostrzegawczy |
|---|---|---|
| licencja | MIT, ISC, Apache, BSD | GPL, AGPL, CC-BY-NC, brak pliku LICENSE |
| peerDependencies | zakres obejmuje wersję frameworka projektu | zakres starszy niż framework na półce |
| ciężar | mało zależności | drugi system komponentów wciągany za biblioteką |
| typy i ESM | są | brak typów, tylko CJS |
| spójność | jedna biblioteka na zadanie | dwie biblioteki wykresów w projekcie |

Szablon bez licencji (brak pliku LICENSE) znaczy: wszystkie prawa zastrzeżone. Takiego szablonu nie wolno
użyć w produkcie klienta; można wzorować się na układzie i pomyśle. Opis oceny:
`references/ocena-biblioteki-npm.md` i `references/szablony-i-multimedia.md`.

## Przepisy

Przepisy uruchamiane nie zmieniają zasobów ani nie instalują pakietów. Odczytują manifesty i wyniki
wyszukiwania. Wyniki zależą od zawartości półki z daty weryfikacji, dlatego oczekiwane wartości dotyczą
stabilnych pozycji (`react:recharts`) i stałych komunikatów.

### Przepis 1: statystyki zasobów

```bash przepis
danaco-zasoby statystyki | grep -o 'razem' | sort -u
# oczekiwane: razem
```

### Przepis 2: fraza w niewłaściwym języku daje zero

```bash przepis
danaco-zasoby szukaj postac --rodzaj 3d
# oczekiwane: Brak wynikow.
```

### Przepis 3: błędny rodzaj nie jest zgłaszany jako błąd

```bash przepis
danaco-zasoby szukaj ikony --rodzaj ikona
echo "kod=$?"
# oczekiwane: Brak wynikow.
```

### Przepis 4: ta sama fraza po angielsku daje modele

```bash przepis
danaco-zasoby szukaj character --rodzaj 3d --json | jq -e '.liczba > 0' > /dev/null && echo znaleziono-modele
# oczekiwane: znaleziono-modele
```

### Przepis 5: „czy to już mamy” przed dodaniem zależności

```bash przepis
danaco-zasoby szukaj wykres --rodzaj biblioteka --limit 0 | grep -E '^biblioteka +react:' | grep -o 'react:recharts' | sort -u
# oczekiwane: react:recharts
```

### Przepis 6: licencja pozycji z pola json

```bash przepis
danaco-zasoby szukaj recharts --rodzaj biblioteka --json | jq -r '.wyniki[] | select(.id=="react:recharts") | .licencja'
# oczekiwane: MIT
```

### Przepis 7: karta pakietu

```bash przepis
bash "$SKILL_DIR/scripts/ocen-pakiet.sh" react:recharts | grep '^licencja:'
# oczekiwane: MIT
```

### Przepis 8: niezgodność peerDependencies

`@tremor/react` deklaruje `react@^18.0.0`, a półka ma React 19. Karta pakietu pokazuje to przed instalacją.

```bash przepis
bash "$SKILL_DIR/scripts/ocen-pakiet.sh" react:@tremor/react | grep '^peer:'
# oczekiwane: react@^18.0.0
```

### Przepis 9: pozycja, której nie ma w półce

```bash przepis
bash "$SKILL_DIR/scripts/ocen-pakiet.sh" inne:pakiet-ktorego-nie-ma
# oczekiwane: brak w polce
```

### Przepis 10: obejście przez manifesty

Skrypt `scripts/zasoby-szukaj.sh` szuka bezpośrednio w manifestach, gdy `danaco-zasoby` nie działa.

```bash przepis
sh "$SKILL_DIR/scripts/zasoby-szukaj.sh" recharts | grep -o 'react:recharts' | sort -u
# oczekiwane: react:recharts
```

### Przepis 11: instalacja biblioteki z półki do własnego projektu

```bash przepis-bez-uruchomienia
# powód: instaluje pakiety w katalogu projektu wskazanym zmienną PROJEKT i korzysta z magazynu pnpm
mkdir -p "$PROJEKT" && cd "$PROJEKT" && pnpm init
V=$(jq -r '.pozycje[]|select(.id=="react:recharts").wersja' /danaco-nexus/danaco-programs/zasoby/web-biblioteki/manifest.json)
pnpm add "recharts@$V" react@19.3.0 react-dom@19.3.0 --prefer-offline
```

### Przepis 12: kopiowanie modelu 3D do projektu

```bash przepis-bez-uruchomienia
# powód: wymaga katalogu projektu w zmiennej PROJEKT i ścieżki wybranego modelu w zmiennej MODEL
danaco-zasoby szukaj character --rodzaj 3d --json | jq -r '.wyniki[] | "\(.id)\t\(.licencja)\t\(.sciezka)"'
mkdir -p "$PROJEKT/public/modele" && cp "$MODEL" "$PROJEKT/public/modele/"
```

### Przepis 13: zestawienie licencji użytych zasobów

```bash przepis-bez-uruchomienia
# powód: wymaga katalogu projektu w zmiennej PROJEKT, do którego zapisuje plik zestawienia
for id in react:recharts react:@tanstack/react-table; do
  danaco-zasoby szukaj "${id#*:}" --rodzaj biblioteka --json |
    jq -r --arg i "$id" '.wyniki[] | select(.id==$i) | "\(.id)\t\(.licencja)\t\(.zrodlo // "")"'
done > "$PROJEKT/LICENCJE-ZASOBOW.tsv"
```

## Scenariusze zleceń

### A. Czy mamy bibliotekę do X

1. Wyszukaj `danaco-zasoby szukaj X --rodzaj biblioteka --limit 0`.
2. Zawęź wynik do stosu projektu (na przykład wiersze `biblioteka react:`).
3. Wybierz 2 do 3 kandydatów i przepuść przez `scripts/ocen-pakiet.sh`.
4. Odrzuć niezgodne peerDependencies, licencje spoza permisywnych i pakiety ciągnące drugi system UI.
5. Zapisz w notatce projektu, dlaczego wybrano daną bibliotekę.

Pomiar: dla frazy „wykres” jest 39 bibliotek, z czego 18 dla React (między innymi `@mantine/charts`,
`@mui/x-charts`, `recharts`, `@visx/visx`).

### B. Szablon strony dla klienta

1. Wyszukaj `--rodzaj szablon` z hasłem tematycznym (na przykład `portfolio`).
2. Odczytaj licencje i stos każdego kandydata.
3. Odrzuć szablony bez licencji, z GPL i CC-BY-NC.
4. Wybierz szablon w stosie projektu.
5. Po skopiowaniu usuń treści demo.
6. Rozstrzygnięcie Kit czy kolekcja: skill `danaco-web-katalog`.

### C. Zasoby multimedialne do projektu

1. Wyszukaj `--rodzaj 3d`, `animacja`, `dzwiek` lub `grafika`, a przy zerze zmień język frazy.
2. Skopiuj plik do projektu i przetwarzaj kopię (`gltf-transform optimize`, `ffmpeg`).
3. Dla licencji CC-BY zapisz autora, tytuł, licencję i źródło w pliku podziękowań.

### D. Przegląd zasobów na początku większego zadania

1. Uruchom `danaco-zasoby statystyki`.
2. Dla każdej potrzeby projektu wykonaj jedno wyszukiwanie z `--rodzaj`.
3. Zapisz listę kandydatów z licencjami, zanim cokolwiek zostanie pobrane z internetu.

### E. Awaria wyszukiwarki

1. Jeśli `statystyki` pokazuje `razem 0`, sprawdź, czy katalog `/danaco-nexus/danaco-programs/zasoby` ma poprawną
   strukturę (zdarzał się rozjazd ścieżek manifestów).
2. Awaryjnie użyj `scripts/zasoby-szukaj.sh FRAZA`, który odpytuje manifesty przez `jq`.
3. Zgłoś awarię koordynatorowi zasobów w raporcie.

### F. Zestawienie licencji dla klienta

1. Zbierz identyfikatory użytych zasobów.
2. Dla każdego pobierz pole `licencja` i `zrodlo` z `--json`.
3. Zapisz wynik w pliku `LICENCJE-ZASOBOW.tsv` i oddaj razem z projektem.

## Wzory zapytań

Opisy zasobów są w języku mieszanym, więc dla każdej potrzeby wypróbuj obie postacie frazy. Przykłady
punktów wyjścia (wyniki zależą od zawartości półki):

| Potrzeba | Fraza polska | Fraza angielska | Rodzaj |
|---|---|---|---|
| wykresy | `wykres` | `chart` | `biblioteka` |
| tabele danych | `tabela` | `table` | `biblioteka` |
| edytor tekstu | `edytor` | `editor` | `biblioteka` |
| mapa | `mapa` | `map` | `biblioteka` |
| strona portfolio | `portfolio` | `portfolio` | `szablon` |
| sklep internetowy | `sklep` | `shop` | `szablon` |
| postać 3D | `postac` | `character` | `3d` |
| dźwięk kliknięcia | `klik` | `click` | `dzwiek` |
| animacja ładowania | `ladowanie` | `loading` | `animacja` |
| ilustracja | `ilustracja` | `illustration` | `grafika` |

Zasady budowania frazy:

1. Zacznij od jednego słowa. Kolejne słowa zawężają wynik operatorem AND.
2. Przy zerze wyników zmień język, a potem usuń rodzaj, żeby sprawdzić, czy zasób jest w innej kategorii.
3. Przy setkach wyników dodaj słowo zawężające (stos, kategoria) albo ustaw `--rodzaj`.
4. Przy zasobach graficznych używaj `--limit` z rozsądną liczbą, a pełną listę (`--limit 0`) zapisuj do
   pliku, nie wypisuj na ekran.

## Wzór raportu z wyszukiwania

Raport dla zamawiającego jest krótki i oparty na wynikach polecenia:

| Pole | Treść |
|---|---|
| Zapytanie | fraza, rodzaj i opcje, w obu językach |
| Liczba wyników | z pola `liczba` lub z końcowego wiersza `... i N wiecej` |
| Kandydaci | identyfikatory 2 do 3 pozycji, licencje |
| Ocena | wynik karty pakietu albo oceny szablonu |
| Wybór | jedna pozycja i uzasadnienie |
| Ryzyka | peerDependencies, licencja, treści demo, przypisanie autora |

Raport nie zawiera pozycji, których nie potwierdziło polecenie. Jeśli zasobu nie znaleziono, napisz to
wprost i podaj, jakie frazy i rodzaje sprawdzono.

## Typowe błędy i jak je rozpoznać

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| „Brak wynikow.” | rodzaj w złej formie (`ikona`, `kroje`), język frazy, fraza zbyt długa (AND) | rodzaj z tabeli, drugi język, jedno słowo |
| `[WARN] Issues with peer dependencies found` | biblioteka nie wspiera React 19 | inny kandydat albo świadoma decyzja z testem |
| `Failed to resolve ... in package mirror` | opcja `--offline` albo brak wersji | `pnpm add pakiet@WERSJA --prefer-offline` |
| projekt ma dwa systemy UI | biblioteka ciągnie własny ekosystem | sprawdzaj `peer` przed dodaniem |
| szablon bez licencji w produkcie | nie przeczytano pola licencji | szablon MIT, z bezlicencyjnego tylko inspiracja |
| `statystyki` pokazuje `razem 0` | rozjazd ścieżek manifestów | awaryjnie `scripts/zasoby-szukaj.sh` |
| zmieniony plik w półce | edycja zasobu na miejscu | kopia do projektu i zgłoszenie koordynatorowi |
| setki wyników | fraza ogólna bez `--rodzaj` | zawęź rodzaj, dodaj słowo |

## Najczęstsze pułapki

1. **Błędny rodzaj bez ostrzeżenia.** Literówka daje „Brak wynikow.” i kod 0, jak brak zasobu.
2. **Język opisów.** Zero wyników nie znaczy braku zasobu; spróbuj drugiego języka.
3. **Pierwsze trafienie z licencją MIT.** To nie jest ocena. Sprawdź peerDependencies i ciężar.
4. **Ostrzeżenie pnpm łatwe do przeoczenia.** Jeden wiersz `WARN` może oznaczać niezgodny framework.
5. **Szablon bez licencji.** Wszystkie prawa zastrzeżone, nie kopiuj kodu.
6. **Rozmiar katalogu to nie rozmiar w bundlu.** Służy tylko do porównań.
7. **Edycja w półce.** Zmiana w twardym dowiązaniu trafia do każdego projektu.
8. **Treści demo w szablonie.** Usuń przed oddaniem klientowi.
9. **CC-BY bez przypisania.** Dopisz autora do podziękowań projektu.
10. **Szablony archiwalne.** Są ukryte bez `--wszystkie`.

## Kontrola jakości wyboru

Przed oddaniem projektu, w którym użyto gotowców:

1. Każda zależność ma licencję permisywną albo zapisaną zgodę klienta.
2. `pnpm peers check` nie zgłasza problemów, a `pnpm ls --depth 0` pokazuje jedną bibliotekę na zadanie.
3. Zasoby CC-BY mają przypisanie autora w projekcie.
4. Z szablonu usunięto treści demo.
5. Nic nie zmieniono w `/danaco-nexus/danaco-programs/zasoby`; w projekcie są tylko kopie.

## Łączenie z innymi programami

`danaco-ikona` renderuje ikony, `danaco-kroj` i `kroje-szukaj` obsługują Google Fonts, `danaco-web-katalog`
i `bloki-ui` oceniają bloki i szablony, `pnpm` instaluje z magazynu, `jq` czyta manifesty
(`/danaco-nexus/danaco-programs/zasoby/*/manifest.json`), `gltf-transform` i `f3d` przetwarzają i podglądają modele 3D,
`ffmpeg` obsługuje dźwięk, a animacje Lottie opisuje skill animacji.

## Listy kontrolne

### Przed wyszukiwaniem

- [ ] Wiadomo, jakiego rodzaju zasobu szukamy.
- [ ] Wiadomo, w jakim stosie pracuje projekt.
- [ ] Fraza przygotowana w dwóch językach.
- [ ] Ustalono, czy potrzebna jest zgoda klienta na licencje spoza permisywnych.

### Przed użyciem znaleziska

- [ ] Odczytano pole `licencja` pozycji.
- [ ] Dla bibliotek sprawdzono peerDependencies i ciężar.
- [ ] Dla szablonów sprawdzono licencję i stos.
- [ ] Zasób skopiowano do projektu, a nie edytowano w półce.
- [ ] Zapisano przypisanie autora, jeśli licencja tego wymaga.

## Notatka decyzyjna

Wybór gotowca zapisz w notatce projektu w kilku wierszach:

| Pole | Treść |
|---|---|
| Potrzeba | do czego zasób jest potrzebny |
| Kandydaci | 2 do 3 pozycji z identyfikatorami |
| Kryteria | licencja, peer, ciężar, typy, spójność |
| Wybór | jedna pozycja i uzasadnienie |
| Licencja | rodzaj i obowiązki (przypisanie, udostępnienie zmian) |

## Najczęstsze pytania

**Czy mogę pobrać bibliotekę z internetu, skoro jest na półce?**
Nie bez powodu. Najpierw użyj półki z `--prefer-offline`; pobranie z sieci jest decyzją wyjątkową.

**Czy mogę zmienić plik w półce?**
Nie. Skopiuj do projektu i zmieniaj kopię.

**Co zrobić, gdy potrzebnej biblioteki nie ma?**
Zgłoś brak w raporcie i dopiero wtedy rozważ dodanie do półki przez koordynatora zasobów.

**Czy wynik jest zawsze aktualny?**
Pomiary w tym skillu pochodzą z 02.10.2026. Liczby pozycji mogą się zmienić, dlatego w przepisach
oczekiwane wartości dotyczą stałych komunikatów i stabilnych pozycji.

## Słownik pojęć

- **Półka:** katalog zasobów serwera w trybie tylko do odczytu.
- **Manifest:** plik JSON opisujący pozycje zasobu (id, nazwa, licencja, ścieżka).
- **peerDependencies:** zakresy wersji pakietów, które biblioteka oczekuje od projektu.
- **Magazyn pnpm:** wspólne repozytorium pakietów, do którego prowadzą twarde dowiązania.
- **Licencja permisywna:** licencja bez warunków utrudniających użycie komercyjne (MIT, ISC, Apache, BSD).
- **CC-BY:** licencja wymagająca przypisania autora.
- **Tier:** pole szablonu używane przy wyborze między kolekcją a Kit.

## Pliki paczki

- `references/ocena-biblioteki-npm.md`: sięgnij po nią, gdy wybierasz bibliotekę spośród kandydatów,
  instalacja zgłasza ostrzeżenie o peerDependencies albo trzeba zainstalować pakiet z półki bez sieci.
- `references/szablony-i-multimedia.md`: sięgnij po nią, gdy oceniasz szablon strony, kopiujesz model 3D,
  animację lub dźwięk do projektu albo przygotowujesz zestawienie licencji.
- `scripts/ocen-pakiet.sh`: uruchom go na identyfikatorach z `danaco-zasoby`, żeby dostać kartę pakietu
  (wersja, licencja, ESM, zależności, peer, typy, rozmiar).
- `scripts/zasoby-szukaj.sh`: uruchom go jako obejście, gdy `danaco-zasoby` nie działa, żeby przeszukać
  manifesty bezpośrednio przez `jq`.

## Licencja programu

`danaco-zasoby` jest narzędziem wewnętrznym Danaco. Licencje zawartości określa pole `licencja` każdej
pozycji; licencje bibliotek `jq` i `pnpm`, z których korzystają przepisy, są odrębne i nie dotyczą tego
skilla.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `danaco-zasoby` · danaco-id-0100 · plik `SKILL.md`
