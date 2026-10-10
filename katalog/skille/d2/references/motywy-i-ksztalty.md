---
skill: d2
danaco-id: danaco-id-0543
program: d2
plik: references/motywy-i-ksztalty.md
temat: "Motywy d2 z numerami, kształty węzłów, pola stylu, warstwy, scenariusze i kroki, ikony lokalne"
---

# d2 — motywy, kształty i style

Kiedy czytać ten plik: gdy trzeba dobrać motyw pod materiał (jasny, ciemny, dostępny dla daltonistów,
C4), wybrać kształt węzła o właściwym znaczeniu, nadpisać styl pojedynczego elementu, zbudować kilka
plansz w jednym pliku albo wstawić ikonę bez dostępu do sieci. `SKILL.md` mówi, jak renderować; ten
plik jest słownikiem odniesienia. Lista motywów pochodzi z `d2 themes` (d2 0.9.0, sprawdzone 10.10.2026).

## Motywy (`--theme`, `--dark-theme`, `theme-id` w `vars.d2-config`)

| Numer | Nazwa | Kiedy wybrać |
|---|---|---|
| 0 | Neutral Default | dokumentacja techniczna na jasnym tle, wybór domyślny |
| 1 | Neutral Grey | dokument czarno-biały, druk |
| 3 | Flagship Terrastruct | materiał z wyraźnym akcentem niebieskim |
| 4, 5, 6 | Cool Classics, Mixed Berry Blue, Grape Soda | prezentacje z mocniejszym kolorem |
| 7 | Aubergine | fioletowe akcenty, punkt wyjścia do dostrojenia pod fiolet marki |
| 8 | Colorblind Clear | materiały publiczne: barwy rozróżnialne przy daltonizmie |
| 100–105 | Vanilla Nitro Cola, Orange Creamsicle, Shirley Temple, Earth Tones, Everglade Green, Buttered Toast | ciepłe palety do ofert i materiałów marketingowych |
| 300, 301 | Terminal, Terminal Grayscale | procesy CI/CD, polecenia, styl konsoli |
| 302 | Origami | lekki styl papierowy |
| 303 | C4 | diagram w konwencji modelu C4 |
| 200 | Dark Mauve (ciemny) | baza pod markę ciemną |
| 201 | Dark Flagship Terrastruct (ciemny) | ciemny z akcentem niebieskim |

`--theme 0 --dark-theme 200` zapisuje w jednym SVG oba warianty; przeglądarka przełącza je według
`prefers-color-scheme`. Działa tylko w SVG oglądanym w przeglądarce — PNG i PDF dostają motyw jasny.
Gotowy motyw nie odda palety marki: nadpisz barwy przez `theme-overrides` (wzorzec w
`assets/motyw-ciemny-marki.d2`). Klucze palety: `N1`–`N7` (neutralne; `N1` tekst, `N7` tło),
`B1`–`B6` (podstawowe; `B1`, `B2` obrysy i linie), `AA2`, `AA4`, `AA5`, `AB4`, `AB5` (akcenty).

## Kształty węzłów (`shape:`)

| Kształt | Znaczenie w diagramie |
|---|---|
| `rectangle` (domyślny) | komponent, usługa, czynność |
| `square` | jak `rectangle`, proporcje 1:1 |
| `circle`, `oval` | stan, początek albo koniec procesu |
| `diamond` | decyzja |
| `cylinder` | baza danych |
| `queue` | kolejka komunikatów |
| `cloud` | usługa zewnętrzna, internet |
| `package` | moduł, pakiet kodu |
| `step` | krok procesu liniowego |
| `callout` | dymek z adnotacją |
| `stored_data` | dane trwałe inne niż baza (plik, magazyn obiektów) |
| `person` | aktor, użytkownik |
| `hierarchy` | drzewo, struktura organizacyjna |
| `page`, `document` | dokument, strona |
| `parallelogram`, `hexagon` | wejście i wyjście danych, element wyróżniony |
| `sql_table` | tabela z kolumnami i typami (`constraint: primary_key`, `foreign_key`, `unique`) |
| `class` | klasa z polami i metodami (uproszczony UML) |
| `sequence_diagram` | typ całego kontenera albo pliku: diagram sekwencji |
| `text`, `code` | blok tekstu lub kodu jako węzeł (`|md ... |`, `|go ... |`) |
| `image` | sam obraz jako węzeł (z `icon:`) |

Kształt niesie znaczenie: ten sam kształt dla różnych rodzajów elementów myli odbiorcę.

## Pola stylu (`style:` węzła albo krawędzi)

```d2
serwer: Serwer {
  style: {
    fill: "#EEF2FF"
    stroke: "#4F46E5"
    stroke-width: 2
    stroke-dash: 3
    border-radius: 8
    shadow: true
    opacity: 0.9
    font-color: "#111827"
    font-size: 16
    bold: true
    italic: false
    underline: false
    3d: false
    multiple: true
    double-border: false
  }
}
a -> serwer: {style.animated: true}
```

- `multiple: true` rysuje stos kopii kształtu — czytelny znak skalowania poziomego (kilka instancji).
- `animated: true` działa tylko na krawędziach i tylko w SVG.
- Styl lokalny wygrywa z motywem, więc wyróżnienie jednego elementu nie wymaga własnego motywu.
- Kolor ma nieść znaczenie (nowy element, system zewnętrzny, błąd); dodaj legendę jako osobny
  kontener, a w druku czarno-białym rozróżniaj też obrysem (`stroke-dash`).

## Kontenery, klasy i odwołania

- Kontener to węzeł z blokiem `{ }`; elementy wewnątrz adresujesz kropką: `serwer.api -> serwer.baza`.
- Najwyżej dwa poziomy zagnieżdżenia — głębsze kontenery zjadają miejsce i utrudniają układ.
- Wspólny styl wielu węzłów: `classes: { zewn: { style.stroke-dash: 3 } }`, potem `crm.class: zewn`.
- `direction: right` w pliku albo kontenerze zmienia kierunek układu (domyślnie z góry na dół).
- `near: top-center` przypina tytuł (`tytul: |md # Architektura | {near: top-center}`).

## Warstwy, scenariusze i kroki

| Mechanizm | Zapis | Dziedziczenie | Zastosowanie |
|---|---|---|---|
| warstwa | `layers: { po: { ... } }` | nie dziedziczy niczego | zupełnie inna plansza (przed i po) |
| scenariusz | `scenarios: { awaria: { ... } }` | dziedziczy całość, nadpisuje elementy | ten sam diagram z inną ścieżką wyróżnioną |
| kroki | `steps: { 1: { ... }; 2: { ... } }` | każdy krok dziedziczy z poprzedniego | architektura pokazywana narastająco na slajdach |

Plik z planszami renderowany do `wynik.svg` nie daje jednego pliku, tylko katalog `wynik/`
(`index.svg`, `scenarios/awaria.svg`, `steps/1.svg` — sprawdzone 10.10.2026). Jedna plansza:
`--target='scenarios.awaria'`; wszystkie w jednym animowanym SVG albo GIF: `--animate-interval 1500`.
PDF i PPTX dostają po jednej stronie lub slajdzie na planszę (plik z 3 planszami pochodnymi → PDF
z 4 stronami).

## Ikony bez sieci

Ikony z adresów URL (`icons.terrastruct.com`) wymagają sieci; w piaskownicy agenta pobranie kończy
się błędem 403, a d2 zapisuje częściowy render. Wskaż plik lokalny:

```d2
serwer: Serwer {
  icon: ./server.svg
}
logo: {
  shape: image
  icon: ./logo.svg
}
```

Ikona w węźle zwykłym ląduje w rogu kształtu; z `shape: image` węzłem jest sam obraz. Pliki ikon
znajdziesz w zasobach serwera (`danaco-ikona`, `danaco-zasoby szukaj <fraza>`); skopiuj potrzebny SVG
do katalogu diagramu, żeby źródło `.d2` pozostało przenośne.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `d2` · danaco-id-0543 · plik `references/motywy-i-ksztalty.md`
