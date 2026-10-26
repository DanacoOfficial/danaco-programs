---
skill: krita-mcp
danaco-id: danaco-id-0576
program: krita-mcp
plik: references/narzedzia.md
temat: "Narzędzia krita-mcp: parametry, współrzędne, zapis i pułapki"
---

# Narzędzia krita-mcp: parametry, współrzędne, zapis i pułapki

## Kiedy czytać ten plik

Czytaj go, gdy planujesz scenariusz malowania, nie wiesz, jakie parametry przyjmuje narzędzie, interpretujesz odpowiedź tekstową albo szukasz przyczyny, dla której płótno wygląda inaczej niż oczekiwano. Serwer ma 15 narzędzi,
a pełną listę z parametrami wypisuje `scripts/klient-mcp.py POLECENIE lista` także bez uruchomionej Krity.

## Spis treści

- Zasady sesji
- Narzędzia
- Współrzędne i kolory
- Zapis i katalog wyników
- Pułapki

## Zasady sesji

1. Najpierw `krita_health`: bez działającego mostu (`krita-mcp-krita`) każde narzędzie zwraca tekst `Cannot connect to Krita…` z `isError=false`, więc czytaj treść odpowiedzi, nie flagę.
2. `krita_new_canvas` przed rysowaniem; domyślnie 800×600 z tłem `#1a1a2e` (ciemny granat), więc podawaj `background` jawnie.
3. Kolejność: kolor (`krita_set_color`), pędzel (`krita_set_brush`), rysunek (`krita_draw_shape`, `krita_stroke`, `krita_fill`), kontrola (`krita_get_canvas`), zapis (`krita_save`).
4. Kilka wywołań w jednej sesji MCP zachowuje stan płótna; most trzyma jedno płótno naraz.

## Narzędzia

| Narzędzie | Parametry | Działanie i wynik |
|---|---|---|
| `krita_health` | — | `Krita is running. Plugin: kritamcp` albo błąd połączenia |
| `krita_new_canvas` | `width` (800), `height` (600), `name`, `background` (`#1a1a2e`) | `Created canvas: 400x300, background: #ffffff` |
| `krita_set_color` | `color` (hex) | kolor pierwszoplanowy |
| `krita_set_brush` | `preset` (częściowa nazwa, np. `Basic`, `Soft`, `Airbrush`), `size`, `opacity` (0–1) | `Brush set: preset=Basic, size=8, opacity=None` |
| `krita_stroke` | `points` (lista `[x, y]`), `pressure` (0–1) | pociągnięcie pędzlem przez punkty |
| `krita_fill` | `x`, `y`, `radius` (50) | wypełnione koło o środku w (x, y), nie wypełnienie obszaru |
| `krita_draw_shape` | `shape` (`rectangle`, `ellipse`, `line`), `x`, `y`, `width` (100), `height` (100), `fill` (true), `stroke`, `x2`, `y2` | kształt; `x`, `y` to lewy górny róg (dla linii punkt początkowy) |
| `krita_get_canvas` | `filename` (`canvas.png`) | zapis PNG do katalogu wyników (do kontroli postępu) |
| `krita_save` | `path` | zapis do wskazanej ścieżki (pełna) |
| `krita_undo`, `krita_redo` | — | cofnięcie i ponowienie ostatniej operacji |
| `krita_clear` | `color` (`#1a1a2e`) | wypełnia płótno jednolitym kolorem |
| `krita_get_color_at` | `x`, `y` | w tej wersji kończy się `Error: unsupported format string passed to bytes.__format__`; kolor piksela odczytaj z zapisanego PNG (`magick … %[pixel:p{x,y}]`) |
| `krita_list_brushes` | `filter`, `limit` | lista presetów, np. `b) Basic-1`, `b) Basic-2 Opacity`, `b) Basic-3 Flow` |
| `krita_open_file` | `path` | otwiera plik obrazu jako płótno (`Opened:  (400x300)`) |

## Współrzędne i kolory

Początek układu to lewy górny róg płótna, oś y rośnie w dół. Elipsa 160×120 w (200, 150) ma środek w (280, 210), nie w (200, 150): kolor `#d02020` w tym punkcie zapisanego PNG to `srgba(208,32,32,1)`.
Kolory podawaj w zapisie `#rrggbb`; kolor tła płótna i kolor rysowania to osobne ustawienia.

## Zapis i katalog wyników

`krita_save` zapisuje pod wskazaną ścieżką, `krita_get_canvas` do katalogu `KRITA_MCP_OUTPUT` (lub `$XDG_DATA_HOME/krita-mcp-output`). Nazwa pliku w `krita_get_canvas` bywa składana z katalogiem bez kontroli (`../x.png`
wychodzi poza katalog wyników), więc podawaj zwykłą nazwę bez ukośników. Wynik zawsze sprawdź: `magick identify plik.png` i kolor kontrolnego piksela.

## Pułapki

- Ten sam tekst błędu przy braku mostu dla wszystkich narzędzi: `scripts/klient-mcp.py` traktuje odpowiedzi zaczynające się od `Error` i `Cannot connect` jako porażkę (kod 1).
- `krita_fill` nie wypełnia obszaru ograniczonego konturem; do dużych płaszczyzn użyj `krita_draw_shape` lub `krita_clear`.
- Po `krita_undo` stan wraca (zapis po cofnięciu ma białe tło tam, gdzie wcześniej było koło), a `krita_redo` przywraca zmianę.
- `krita --export` i inne operacje na plikach `.kra` należą do osobnego programu `krita`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `krita-mcp` · danaco-id-0576 · plik `references/narzedzia.md`