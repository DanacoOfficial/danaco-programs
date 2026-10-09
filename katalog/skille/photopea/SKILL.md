---
name: photopea
description: "photopea — steruje edytorem Photopea (zgodny z formatem PSD, w przeglądarce) skryptem w języku Photoshop JS (ExtendScript-podobny), bez okna: otwiera PSD/obrazy, wykonuje skrypt (`app.activeDocument...`), eksportuje PNG/JPG/WebP/PSD/PDF przez `saveToOE(...)`. Zawiera przetestowane skrypty: lista warstw z wymiarami, wstawienie projektu w ekran mockupu urządzenia (MacBook, iPhone), zmiana tła mockupu. WAŻNE: narzędzie ładuje żywą stronę `https://www.photopea.com` w headless Chromium przy każdym uruchomieniu — wymaga dostępu do internetu (działa z kont admin i agent). Sięgaj po ten skill przy „wstaw projekt/zrzut ekranu w mockup PSD”, „zmień warstwę w pliku PSD skryptem”, „otwórz PSD klienta i wyeksportuj do PNG/WebP/PDF”, „oddaj zmieniony plik nadal jako PSD”."
license: Photopea — usługa własna (proprietary) firmy Photopea s.r.o., dostępna bezpłatnie do użytku z reklamami/limitami API; ten wrapper korzysta z publicznej strony przez postMessage, nie z licencjonowanego SDK — patrz sekcja 8.
---

# photopea — PSD sterowany skryptem (mockupy, warstwy, eksport)

## 1. Co to jest i kiedy po to sięgać

`/danaco-nexus/danaco-programs/bin/photopea` → `node …/web/biblioteki-dodatki/program/photopea.mjs`: headless
Chromium otwiera **żywą stronę www.photopea.com** w ramce, przekazuje pliki przez `postMessage`
(lokalnie w przeglądarce, nie na serwer Photopea), wykonuje skrypt Photoshop JS i odbiera pliki z
`saveToOE`. Wymaga internetu; sprawdzone 02.10.2026 z kont **admin i agent** (eksport PSD 2,26 MB →
PNG w 1,3–2,0 s).

| Zadanie | Narzędzie |
|---|---|
| wstawić projekt w mockup PSD, ukryć/przesunąć warstwy, zachować PSD | **photopea** |
| mockup bez PSD (scena 3D, wizytówka z folią) | `blenderproc` (`mockup`), `blender-produkt` |
| konwersja/skalowanie rastrów, PSD spłaszczony do PNG bez edycji | `magick`/`vips` (lokalnie, szybciej) |
| retusz, malowanie, offline | `gimp`, `krita` |

Mockupy PSD na serwerze: `/danaco-nexus/danaco-programs/zasoby/grafika/mockupy/html5-device-mockups/device-mockups/`
(MacBook, iPhone, iPad, Galaxy, Surface, TV… — 33 pliki PSD w zasobach). Warstwa na treść nazywa się
zwykle „PUT YOUR DESIGN/SCREEN HERE”.

## 2. Uruchamianie

```bash
photopea [obraz.png …] plik.psd -s 'SKRYPT' | -f skrypt.js [-o katalog] [-n nazwa] [--limit 180]
```
- Pliki otwierają się po kolei, **ostatni jest aktywny** (`app.activeDocument`); wcześniejsze są w
  `app.documents[0…]`. Do wstawiania: projekt PIERWSZY, mockup OSTATNI.
- Wynik powstaje **tylko** z `app.activeDocument.saveToOE("png" | "jpg:0.9" | "webp" | "psd" | "pdf")`;
  kilka wywołań = kilka plików `nazwa-1.png`, `nazwa-2.jpg`…; bez `-n` nazwa `wynik.*`.
- Skrypt bez `saveToOE` → kod 1 i `Photopea nie zwrocila pliku - czy skrypt wywoluje saveToOE?`.
- `app.echoToOE("tekst")` → wiersz `[photopea] tekst` na wyjściu (diagnostyka).
- Na stderr zawsze `[blad strony] Cannot read properties of undefined (reading 'U')` — nieszkodliwe.
- `DISPLAY` czyści wrapper sam. Limit domyślny 180 s — duże PSD: `--limit 600`.
- Konto `agent` w powłoce bez profilu: pełna ścieżka `/danaco-nexus/danaco-programs/bin/photopea`.

## 3. Przepis główny: projekt w ekranie mockupu (sprawdzone 02.10.2026)

```bash
R=/danaco-nexus/danaco-programs/katalog/skille/photopea/references
M=/danaco-nexus/danaco-programs/zasoby/grafika/mockupy/html5-device-mockups/device-mockups
# 1. rozpoznanie: nazwy warstw i prostokąt celu w pikselach
photopea "$M/iPhone7Hand_2/iphone 7 mockup PSD.psd" -f $R/listuj.js -o tmp -n x 2>&1 | /usr/bin/grep photopea
#   [photopea] PUT YOUR DESIGN HERE :: ArtLayer kind=1 [349,105,706,738]     ← 357×633 px
# 2. projekt w proporcjach celu (wypełnij i przytnij środek)
magick projekt.png -resize 357x633^ -gravity center -extent 357x633 projekt_tel.png
# 3. wstawienie: w skrypcie ustaw nazwę warstwy-celu
sed 's/var CEL = "PUT YOUR SCREEN HERE";/var CEL = "PUT YOUR DESIGN HERE";/' $R/wstaw_projekt.js > wstaw.js
photopea projekt_tel.png "$M/iPhone7Hand_2/iphone 7 mockup PSD.psd" -f wstaw.js -o wynik -n telefon
```
Wyniki: MacBook Silver (cel 1440×900 w dokumencie 1916×1102) i iPhone w dłoni (cel 357×633, dok.
846×1340) — projekt dokładnie w prostokącie ekranu (`wklejone: 238,81,1678,981` = cel), ~2 s.
`wstaw_projekt.js`: kopiuje projekt (`selection.selectAll(); copy()`), wkleja nad warstwę-cel,
skaluje `resize(sx, sy, AnchorPosition.TOPLEFT)` do wymiarów celu i przesuwa `translate`.

Zasady jakości:
- **Proporcje projektu = proporcje celu** — skrypt skaluje osobno w poziomie i pionie, więc inne
  proporcje = rozciągnięty obraz. Kadruj wcześniej `magick -resize WxH^ -extent WxH`.
- **Rozdzielczość projektu ≥ wymiary celu** (najlepiej 2× i eksport mockupu w 2×) — pomniejszanie
  jest bezpieczne, powiększanie rozmywa.
- Ekrany pod kątem (perspektywa) wymagają inteligentnego obiektu albo przekształcenia perspektywicznego —
  ten skrypt obsługuje tylko prostokąty na wprost; sprawdź `listuj.js`, czy cel to prostokąt.
- Zawartość ekranu: zrzut strony w tej samej rozdzielczości co urządzenie (np. `shot-scraper`,
  Playwright) zamiast skalowanej grafiki.

## 4. Inne sprawdzone operacje na warstwach

| Operacja | Kod | Wynik próby |
|---|---|---|
| ukrycie warstwy/grupy | `znajdz(d.layers,"legs").visible = false` | działa (TV bez nóżek, inny plik) |
| przesunięcie | `warstwa.translate(50, 0)` | działa |
| skalowanie | `warstwa.resize(sx, sy, AnchorPosition.TOPLEFT)` (w %) | działa (w `wstaw_projekt.js`) |
| **zmiana koloru tła** | nowa warstwa + `selection.fill(SolidColor)` + przeniesienie na spód + ukrycie starej | działa — `zmien_tlo.js`, róg #E8E6F0 |
| zmiana koloru warstwy wypełnienia („Color Fill”) przez `foregroundColor` + menu | — | **nie działa** (plik bez zmian, bez błędu) |
| eksport kilku formatów w jednym uruchomieniu | kilka `saveToOE` | `-1.png`, `-2.jpg`, `-3.pdf` |
| zapis z powrotem do PSD | `saveToOE("psd")` | PSD 1056×682, 5 kanałów (2,05 MB z 2,26 MB — struktura równoważna, nie bajtowo identyczna) |

Wnioski: właściwości warstwy (`visible`, `opacity`, `translate`, `resize`, `move`) i operacje na
zaznaczeniu działają przewidywalnie; parametry warstw specjalnych (wypełnienia, korekcyjne, style)
— obejście przez nową warstwę albo sprawdź API w dokumentacji Photopea (photopea.com/learn/scripts).
`bounds` to obiekty `UnitValue` — liczby przez `.value`; dla grup Photopea zwraca `[0,0,0,0]` —
wymiary bierz z warstw w środku.

Szkielet wyszukiwania warstwy (rekurencyjnie):
```js
function znajdz(w, n){ for (var i=0;i<w.length;i++){ if (w[i].name==n) return w[i];
  if (w[i].layers){ var r=znajdz(w[i].layers,n); if (r) return r; } } return null; }
```

## 5. Kontrola wyniku

```bash
magick identify wynik/telefon.png                          # wymiary = wymiary dokumentu PSD
magick wynik/telefon.png -format "%[hex:p{5,5}]\n" info:     # np. kolor tła po zmianie
magick wynik/telefon.png -resize 30% podglad.png            # obejrzyj: projekt w ekranie, bez rozciągnięcia
```
Cicha porażka = plik identyczny jak eksport bez zmian (porównaj rozmiar/sumę `md5sum` z eksportem
przed modyfikacją). Zawsze obejrzyj podgląd: przesunięcie o kilka pikseli, zła warstwa (ta sama nazwa
występuje wiele razy — np. dwie „Hand”) i odwrócona kolejność plików to najczęstsze błędy.

## 6. Scenariusz: PSD od klienta

1. Eksport podglądu (`-s 'app.activeDocument.saveToOE("png")'`) — sprawdza też łączność.
2. `listuj.js` — drzewo warstw, ukryte warstwy, prostokąty; nazwy z PSD bywają w innych językach
   („Ebene 1”, „Rechteck 1” — niemieckie).
3. Zmiana na jednym elemencie → podgląd → dopiero potem cały skrypt.
4. Oddanie: PNG/WebP do publikacji (`oxipng`, `cwebp`), PSD gdy klient będzie dalej edytował.

## 7. Ograniczenia

- Zależność od zewnętrznej strony: zmiana Photopea może zmienić zachowanie; brak internetu = brak
  narzędzia. Dane klienta nie są wysyłane na serwer Photopea (przetwarzanie w przeglądarce), ale
  strona i jej skrypty są pobierane z sieci — przy ściśle poufnych plikach rozważ `gimp` offline.
- Inteligentne obiekty i perspektywa: ten skill ich nie testował; nie obiecuj klientowi podmiany
  inteligentnego obiektu bez próby na jego pliku.

## 8. Licencja

Photopea: usługa własnościowa (Photopea s.r.o.), bezpłatna z ograniczeniami; wrapper używa publicznej
strony przez `postMessage`, nie licencjonowanego SDK — przy dużej skali automatyzacji sprawdź
warunki (photopea.com). Mockupy `html5-device-mockups`: kod zbioru MIT (`LICENSE.txt`), same PSD to darmowe
materiały różnych autorów z Dribbble (`CREDITS.txt`) — warunki każdego autora sprawdź przed użyciem komercyjnym; znaki towarowe urządzeń (Apple, Samsung) — tylko prezentacja.
