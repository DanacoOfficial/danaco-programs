---
name: excalidraw-eksport
description: "Renderuje scenę Excalidraw (plik .excalidraw, JSON) do SVG albo PNG oficjalną biblioteką @excalidraw/utils w Chromium bez okna: szkice i schematy w stylu odręcznym z osadzonym krojem Excalifont, polskie znaki, skala PNG, margines, tło, tryb ciemny. Używaj zawsze, gdy scena Excalidraw (od klienta, z excalidraw-mcp albo napisana przez agenta) ma trafić do dokumentu, prezentacji, oferty albo na stronę jako obraz — także gdy użytkownik mówi tylko „szkic” albo „schemat odręczny”. Diagram z automatycznym układem z tekstu: d2, mmdc, dot; edycja sceny przez agenta: excalidraw-mcp."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (z env -u DISPLAY); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0551
  program: excalidraw-eksport
  dziedzina: grafika
  plik: SKILL.md
  wersja-programu: "@excalidraw/utils 0.1.5"
---

# excalidraw-eksport — scena Excalidraw do obrazu

Program tylko eksportuje: współrzędne, kolory i teksty są w pliku sceny. Scenę może napisać agent
(szablon w `assets/`), zbudować `excalidraw-mcp` albo dostarczyć klient. Render wykonuje ta sama
biblioteka co aplikacja Excalidraw, więc obraz wygląda jak w przeglądarce.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `excalidraw-eksport` → Node + Chromium, `web/biblioteki-dodatki/program/excalidraw-eksport.mjs` |
| składnia | `excalidraw-eksport scena.excalidraw -o x.svg\|x.png [--tlo '#hex'] [--ciemny] [--skala 2] [--margines 24]` |
| czas | ok. 2 s (start Chromium) |
| kody wyjścia | 0 sukces; 1 brak pliku albo błąd sceny |

Uruchamiaj z `env -u DISPLAY` — odziedziczony wspólny ekran wirtualny potrafi zawiesić Chromium.
Na stderr pojawia się ślad `WorkerInTheMainChunkError` — nieszkodliwy (podzbiór kroju liczy się w wątku
głównym); o sukcesie świadczą kod 0 i plik.

## Kiedy excalidraw-eksport, a kiedy inny program

| Zadanie | Program |
|---|---|
| gotowa scena Excalidraw do SVG/PNG | **excalidraw-eksport** |
| budowanie sceny element po elemencie przez agenta | `excalidraw-mcp`, potem eksport tutaj |
| diagram z tekstu z automatycznym układem | `d2`, `mmdc` (Mermaid), `dot` |
| diagram do edycji przez klienta w draw.io | `drawio` |

## Przepisy

### 1. Szkic z szablonu do PNG na slajd

```bash przepis
cp "$SKILL_DIR/assets/szkielet.excalidraw" proces.excalidraw
env -u DISPLAY excalidraw-eksport proces.excalidraw -o proces.png --skala 2 2>/dev/null
magick identify -format '%wx%h\n' proces.png
# oczekiwane: 1136x256
```

Szablon ma dwa prostokąty z wyśrodkowanym tekstem i strzałkę. Tekst w ramce wymaga pary pól:
`containerId` w tekście i `boundElements` w kształcie. `fontFamily` 5 to Excalifont (odręczny),
6 Nunito, 8 Comic Shanns; `roughness` 0 czyste linie, 1 odręczne, 2 szkicowe; stały `seed` daje ten
sam „odręczny” kształt przy każdym eksporcie.

### 2. SVG z polskimi znakami na stronę

```bash przepis
cp "$SKILL_DIR/assets/szkielet.excalidraw" proces.excalidraw
env -u DISPLAY excalidraw-eksport proces.excalidraw -o proces.svg 2>/dev/null
grep -o 'Zamówienie\|Wysyłka' proces.svg | sort -u | tr '\n' ' '; echo
grep -q '@font-face' proces.svg && echo 'krój osadzony'
# oczekiwane: Wysyłka Zamówienie
# oczekiwane: krój osadzony
```

SVG osadza podzbiór kroju jako `@font-face`. Przeglądarki go użyją, ale `rsvg-convert` i narzędzia na
librsvg (WeasyPrint) go ignorują i rysują krój zastępczy — do PDF, pakietów biurowych i maili dawaj
PNG `--skala 2`, do druku `--skala 3`–`4`.

### 3. Tło i tryb ciemny

```bash przepis
cp "$SKILL_DIR/assets/szkielet.excalidraw" proces.excalidraw
env -u DISPLAY excalidraw-eksport proces.excalidraw -o jasne.png --tlo '#F4F1EA' 2>/dev/null
env -u DISPLAY excalidraw-eksport proces.excalidraw -o ciemne.png --ciemny --tlo '#0B0D14' 2>/dev/null
magick jasne.png -format 'jasne: %[hex:p{2,2}]\n' info:
magick ciemne.png -format 'ciemne z --tlo: %[hex:p{2,2}]\n' info:
env -u DISPLAY excalidraw-eksport brak.excalidraw -o x.svg > /dev/null 2>&1 || echo "kod=$?"
# oczekiwane: jasne: F4F1EAFF
# oczekiwane: ciemne z --tlo: E0E2E8FF
# oczekiwane: kod=1
```

`--ciemny` odwraca kolory całej sceny **razem z tłem z `--tlo`**: ciemne `#0B0D14` wychodzi jasne.
Dla ciemnej wersji podaj jasne `--tlo` albo samo `--ciemny` (tło przezroczyste) i nałóż tło później.

## Pliki paczki

- `assets/szkielet.excalidraw` — minimalna scena: dwa bloki z tekstem i strzałka (przepisy 1–3); kopiuj,
  gdy agent pisze scenę sam zamiast przez `excalidraw-mcp`.

## Kryteria dobrego szkicu

- Jeden kierunek czytania, strzałki bez krzyżowań, wyrównanie do siatki 20 px.
- Najwyżej 3 kolory wypełnień; kolor niesie znaczenie, nie dekorację.
- Tekst co najmniej 16 px przy skali 1; `--margines` ≥ 24, żeby groty przy krawędzi nie były ucięte.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `excalidraw-eksport` · danaco-id-0551 · plik `SKILL.md`
