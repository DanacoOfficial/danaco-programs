# D2 — pełna lista motywów i kształtów (materiał uzupełniający)

Czytaj ten plik, gdy trzeba dobrać konkretny motyw kolorystyczny pod materiał albo przypomnieć sobie pełny
zestaw dostępnych kształtów węzłów. SKILL.md pokazuje jak renderować; ten plik jest słownikiem odniesienia.

## Pełna lista motywów (`d2 themes`)

**Jasne** (ID):
- 0 — Neutral Default (domyślny; bezpieczny wybór do dokumentacji technicznej czytanej na jasnym tle)
- 1 — Neutral Grey
- 3 — Flagship Terrastruct
- 4 — Cool Classics
- 5 — Mixed Berry Blue
- 6 — Grape Soda
- 7 — Aubergine (fioletowe akcenty — blisko akcentu Iris marki Nexusa, dobry punkt startowy do dostrojenia)
- 8 — Colorblind Clear (wysoki kontrast, bezpieczny dla osób z daltonizmem — używaj w materiałach publicznych/
  dostępnościowych)
- 100 — Vanilla Nitro Cola
- 101 — Orange Creamsicle
- 102 — Shirley Temple
- 103 — Earth Tones
- 104 — Everglade Green
- 105 — Buttered Toast
- 300 — Terminal (styl konsoli — dobry do diagramów procesów CI/CD, poleceń)
- 301 — Terminal Grayscale
- 302 — Origami
- 303 — C4 (styl notacji C4 architektury oprogramowania — jeśli diagram ma naśladować konwencję C4)

**Ciemne** (ID):
- 200 — Dark Mauve (użyty w przepisie 2 SKILL.md — dobry punkt startowy pod markę dark-first Nexusa)
- 201 — Dark Flagship Terrastruct

**Rekomendacja dla marki Nexus**: motyw 200 (Dark Mauve) jako baza, z lokalnymi nadpisaniami `style.fill`/
`style.stroke` na węzłach/krawędziach kluczowych dla akcentu Iris (`#6C5CE7`) — patrz przepis 4 w SKILL.md.
Dla materiałów, które muszą działać zarówno w jasnym, jak i ciemnym trybie przeglądania (SVG osadzony na
stronie WWW), użyj `--theme <jasny> --dark-theme <ciemny>` jednocześnie — D2 doda oba warianty do jednego
pliku SVG i przełącza je przez `prefers-color-scheme` w CSS.

## Kształty węzłów (`shape:`)

| Kształt | Zastosowanie |
|---|---|
| `rectangle` (domyślny) | ogólny węzeł, komponent, proces |
| `square` | jak rectangle, wymuszone proporcje 1:1 |
| `circle` / `oval` | stan w automacie, punkt startowy/końcowy |
| `diamond` | decyzja w diagramie przepływu |
| `cylinder` | baza danych, magazyn danych |
| `cloud` | usługa zewnętrzna, internet, „gdzieś w chmurze" |
| `queue` | kolejka komunikatów (np. Redis/Valkey, RabbitMQ) |
| `package` | moduł/paczka kodu |
| `step` | krok w procesie liniowym |
| `callout` | dymek z komentarzem/adnotacją |
| `stored_data` | dane trwałe inne niż klasyczna baza (np. plik, S3) |
| `person` | aktor/użytkownik w diagramie sekwencji lub przepływu |
| `hierarchy` | drzewo/hierarchia (np. struktura organizacyjna, drzewo katalogów) |
| `sql_table` | tabela bazy danych z kolumnami i typami (przepis 8 w SKILL.md) |
| `class` | klasa UML z metodami/polami (uproszczone UML) |
| `sequence_diagram` | typ CAŁEGO diagramu (nie pojedynczego węzła) — zamienia cały plik w diagram sekwencji |
| `text` / `code` | blok tekstu/kodu jako węzeł (np. fragment configu obok diagramu) |
| `image` | osadzenie obrazu jako węzła (lokalny plik lub — jeśli sieć dostępna — URL) |

## Styl per-węzeł/krawędź — pełny zestaw pól `style:`

```
style: {
  fill: "#kolor"
  stroke: "#kolor"
  stroke-width: liczba
  stroke-dash: liczba          # przerywana linia
  border-radius: liczba
  shadow: true|false
  opacity: 0.0–1.0
  font-color: "#kolor"
  font-size: liczba
  font: mono|regular            # rodzina fontu
  bold: true|false
  italic: true|false
  underline: true|false
  3d: true|false                 # efekt bryły 3D dla prostokątów/walców
  multiple: true|false           # rysuje "stos" kilku kopii kształtu (np. wiele instancji serwera)
  double-border: true|false
  animated: true|false           # animuje przepływ wzdłuż krawędzi (tylko krawędzie, tylko SVG)
}
```

`multiple: true` na węźle typu „serwer" czytelnie pokazuje skalowanie poziome (kilka instancji) bez rysowania
osobnych kopii ręcznie — przydatne przy diagramach infrastruktury z load balancerem i wieloma workerami.

## Warstwy, sceny i kroki (dokumentacja różnic między trzema mechanizmami)

- **`layers.<nazwa>: {...}`** — alternatywna wersja CAŁEGO diagramu (np. „przed" i „po"), renderowana jako
  osobna plansza dostępna przez `--target layers.nazwa` albo złożona w animację (`--animate-interval`).
- **`scenarios.<nazwa>: {...}`** — jak warstwa, ale dziedziczy WSZYSTKO z bazowego diagramu i tylko nadpisuje
  wybrane elementy — lżejsza składniowo, gdy różnica między wariantami jest mała (np. podświetlenie innej
  ścieżki w tym samym diagramie).
- **`steps.<numer>: {...}`** — sekwencja kroków tego samego diagramu, do pokazania procesu narastająco
  (np. krok 1: tylko klient i serwer; krok 2: dochodzi baza danych) — dobre do slajdów wyjaśniających
  architekturę stopniowo.

## Ikony lokalne bez internetu

Zamiast zdalnego URL (zablokowanego w piaskownicy, patrz SKILL.md rozdz. 5), wskaż lokalny plik SVG:

```d2
serwer: Serwer {
  icon: ./server.svg   # np. danaco-ikona svg tabler:server --wyjscie server.svg
  shape: image
}
```

Zbiór ikon: `/danaco-nexus/danaco-programs/zasoby/web/ikony/` (238 zestawów Iconify + ikony 3D) — przeszukaj przez
`danaco-ikona` albo `danaco-zasoby szukaj <fraza>`, znajdź konkretny plik `.svg` i podaj ścieżkę bezwzględną
z prefiksem `file://`. Uwaga: węzeł z `icon:` zwykle chce też `shape: image` albo pozostaje przy domyślnym
kształcie z ikoną w rogu — zależnie od potrzeby wizualnej sprawdź oba warianty na małym przykładzie przed
finalnym renderem.
