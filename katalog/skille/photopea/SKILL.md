---
name: photopea
description: "Edytuje pliki PSD skryptem Photoshop JS w edytorze Photopea uruchamianym w Chromium bez okna: lista warstw z prostokątami, wstawienie projektu lub zrzutu strony w ekran mockupu urządzenia (33 mockupy PSD na serwerze), ukrywanie i przesuwanie warstw, zmiana tła, eksport do PNG, JPG, WebP, PDF i z powrotem do PSD. Używaj zawsze, gdy trzeba zmienić warstwę w pliku PSD, wstawić projekt w mockup PSD, otworzyć PSD klienta bez Photoshopa albo oddać wynik nadal jako PSD. Wymaga internetu (strona photopea.com)."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie, wymaga dostępu do internetu; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0590
  program: photopea
  dziedzina: grafika
  plik: SKILL.md
  wersja-programu: "photopea.com (strona bieżąca), nakładka photopea.mjs"
---

# photopea — PSD sterowany skryptem

Nakładka otwiera w Chromium bez okna żywą stronę www.photopea.com, przekazuje pliki przez
`postMessage` (przetwarzanie w przeglądarce, pliki nie trafiają na serwer Photopea), wykonuje skrypt
w języku Photoshop JS i odbiera pliki zapisane `saveToOE`. Dzięki temu warstwy PSD zmieniasz bez
Photoshopa i bez ręcznego składania obrazu w `magick`.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `photopea` → `node …/web/biblioteki-dodatki/program/photopea.mjs` |
| wymaganie | internet (strona ładowana przy każdym uruchomieniu) |
| czas | lista warstw PSD 0,8 MB: ok. 7 s; wstawienie projektu z kadrowaniem: ok. 20 s |
| mockupy PSD | `/danaco-nexus/danaco-programs/zasoby/grafika/mockupy/html5-device-mockups/device-mockups/` (MacBook, iPhone, iPad, Galaxy, Surface, TV i inne) |

Kiedy co innego: konwersja i skalowanie rastra albo PSD spłaszczony do PNG bez edycji — `magick`
albo `vips` (lokalnie, szybciej); retusz i malowanie offline — `gimp`, `krita`; odczyt warstw PSD
w Pythonie — `python-druk` (psd-tools); mockup bez PSD, scena 3D — `blender-produkt`.

## Wywołanie

```bash
photopea [obraz.png …] plik.psd -s 'SKRYPT' | -f skrypt.js [-o katalog] [-n nazwa] [--limit 180]
```

- Pliki otwierają się po kolei, **ostatni jest aktywny** (`app.activeDocument`), wcześniejsze są
  w `app.documents[0…]`. Przy wstawianiu projekt podaj pierwszy, mockup ostatni.
- Plik wynikowy powstaje tylko z `app.activeDocument.saveToOE("png" | "jpg:0.9" | "webp" | "psd" | "pdf")`.
  Kilka wywołań daje `nazwa-1.png`, `nazwa-2.jpg`…; bez `-n` nazwa to `wynik.*`.
- Skrypt bez `saveToOE` kończy się kodem 1 i komunikatem „Photopea nie zwrocila pliku”. Przy samym
  odczycie (lista warstw) to stan oczekiwany.
- `app.echoToOE("tekst")` wypisuje wiersz `[photopea] tekst` — jedyna droga diagnostyki.
- Na stderr zawsze pojawia się `[blad strony] Cannot read properties of undefined (reading 'U')`;
  komunikat jest nieszkodliwy, o wyniku świadczy plik.
- Duże PSD (setki MB): `--limit 600`.

## Przepisy

Przepisy wymagają internetu. Zmienna `M` wskazuje zbiór mockupów na serwerze.

### Pomoc nakładki

```bash przepis
photopea -h
# oczekiwane: saveToOE
# oczekiwane: --limit
```

### Lista warstw mockupu (nazwy i prostokąty celu)

```bash przepis
M=/danaco-nexus/danaco-programs/zasoby/grafika/mockupy/html5-device-mockups/device-mockups
bash "$SKILL_DIR/scripts/listuj-warstwy.sh" "$M/iPhone7Hand_2/iphone 7 mockup PSD.psd"
# oczekiwane: PUT YOUR DESIGN HERE :: ArtLayer kind=1 [349,105,706,738]
# oczekiwane: DOKUMENT 846x1340
```

Prostokąt `[x0,y0,x1,y1]` to granice warstwy w pikselach dokumentu; tu cel ma 357×633 px.
`[ukryta]` oznacza warstwę niewidoczną, a grupa (`LayerSet`) zawsze ma `[0,0,0,0]` — wymiary bierz
z warstw w środku grupy.

### Projekt w ekranie telefonu

```bash przepis
# limit: 240
M=/danaco-nexus/danaco-programs/zasoby/grafika/mockupy/html5-device-mockups/device-mockups
magick -size 800x600 gradient:'#1D4ED8-#F59E0B' projekt.png
bash "$SKILL_DIR/scripts/wstaw-w-mockup.sh" projekt.png "$M/iPhone7Hand_2/iphone 7 mockup PSD.psd" "PUT YOUR DESIGN HERE" wynik telefon
magick identify -format '%wx%h\n' wynik/telefon.png
# oczekiwane: wklejone: 349,105,706,738
# oczekiwane: 846x1340
```

Skrypt sam odczytuje prostokąt celu, kadruje projekt do jego proporcji (wypełnia i przycina środek)
i dopiero wkleja, bo wklejona warstwa jest skalowana osobno w poziomie i w pionie — projekt w innych
proporcjach zostałby rozciągnięty. Wiersz `wklejone` równy prostokątowi celu potwierdza trafienie.

### Zmiana tła mockupu na kolor marki

```bash przepis
# limit: 240
M=/danaco-nexus/danaco-programs/zasoby/grafika/mockupy/html5-device-mockups/device-mockups
bash "$SKILL_DIR/scripts/zmien-tlo.sh" "$M/iPhone7Hand_2/iphone 7 mockup PSD.psd" E8E6F0 "Bg|Rechteck 1" wynik tlo
magick wynik/tlo.png -format '%[hex:p{5,5}]\n' info:
# oczekiwane: ukryta: Bg
# oczekiwane: E8E6F0
```

## Inne operacje na warstwach

| Operacja | Kod | Wynik próby |
|---|---|---|
| ukrycie warstwy lub grupy | `znajdz(d.layers,"legs").visible = false` | działa |
| przesunięcie | `warstwa.translate(50, 0)` | działa |
| skalowanie w procentach | `warstwa.resize(sx, sy, AnchorPosition.TOPLEFT)` | działa |
| kilka formatów naraz | kolejne `saveToOE("png")`, `saveToOE("jpg:0.9")`, `saveToOE("pdf")` | pliki `-1.png`, `-2.jpg`, `-3.pdf` |
| zapis z powrotem do PSD | `saveToOE("psd")` | PSD równoważny strukturą, nie bajtowo |
| kolor warstwy wypełnienia przez `foregroundColor` | — | **nie działa**, plik bez zmian i bez błędu; użyj `zmien-tlo.sh` |

Funkcję `znajdz` (rekurencyjne szukanie warstwy po nazwie) skopiuj z `scripts/zmien-tlo.sh`.
`bounds` to obiekty `UnitValue` — liczby przez `.value`.

## Praca z PSD klienta

1. Eksport podglądu: `photopea klient.psd -s 'app.activeDocument.saveToOE("png")' -o pod` — sprawdza
   też łączność.
2. `scripts/listuj-warstwy.sh` — drzewo, ukryte warstwy, prostokąty. Nazwy bywają w innych językach
   („Ebene 1”, „Rechteck 1”) i powtarzają się (dwie warstwy „Hand”) — `znajdz` bierze pierwszą.
3. Zmiana jednego elementu, podgląd, dopiero potem pełny skrypt.
4. Oddanie: PNG lub WebP do publikacji (`oxipng`, `cwebp`), PSD, gdy klient będzie dalej edytował.

Kontrola wyniku: wymiary pliku = wymiary dokumentu; cicha porażka to plik identyczny z eksportem
bez zmian (porównaj `md5sum`). Zawsze obejrzyj pomniejszony podgląd — przesunięcie o kilka pikseli,
zła warstwa o powtórzonej nazwie i odwrócona kolejność plików to najczęstsze błędy.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| projekt rozciągnięty | proporcje projektu inne niż celu | `scripts/wstaw-w-mockup.sh` (kadruje sam) |
| rozmyty ekran | projekt mniejszy niż cel | projekt co najmniej w wymiarach celu, najlepiej 2× |
| ekran pod kątem źle wypełniony | cel jest w perspektywie albo inteligentnym obiektem | skrypt obsługuje tylko prostokąty na wprost; perspektywa — `magick -distort Perspective` |
| kod 1 bez pliku | brak `saveToOE` albo błąd skryptu | `app.echoToOE` w kolejnych krokach, sprawdź nazwy warstw |
| przekroczony czas | brak internetu albo duży PSD | sprawdź sieć, `--limit 600` |

Zależność od zewnętrznej strony: zmiana Photopea może zmienić zachowanie, a bez internetu narzędzie
nie działa. Przy ściśle poufnych plikach rozważ `gimp` offline, bo skrypty strony są pobierane z sieci.

## Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [scripts/listuj-warstwy.sh](scripts/listuj-warstwy.sh) | zawsze na początku pracy z nieznanym PSD: nazwy warstw, ukrycie, prostokąty |
| [scripts/wstaw-w-mockup.sh](scripts/wstaw-w-mockup.sh) | gdy projekt lub zrzut strony ma trafić w ekran mockupu (kadrowanie i wklejenie); wzór skryptu wklejania w Photoshop JS |
| [scripts/zmien-tlo.sh](scripts/zmien-tlo.sh) | gdy tło mockupu ma dostać kolor marki; wzór funkcji `znajdz` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `photopea` · danaco-id-0590 · plik `SKILL.md`
