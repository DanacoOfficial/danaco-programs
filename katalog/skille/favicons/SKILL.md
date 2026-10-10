---
name: favicons
description: "Tworzy z jednego znaku SVG lub PNG komplet ikon strony i aplikacji PWA (favicons 7.3.1): favicon.ico z warstwami 16–64 px, ikony Android i Apple Touch, kafelki Windows, manifest.webmanifest i gotowy fragment head.html ze znacznikami; skrypt paczki dorabia ikonę maskable, której favicons nie tworzy, i sprawdza strefę bezpieczną. Używaj zawsze, gdy pada: favicon, ikona strony, ikony PWA, apple-touch-icon, manifest aplikacji webowej, ikona na ekran telefonu, nowy znak marki na stronie — także gdy użytkownik nie wymienia favicons. Ikony do sklepów Google Play i App Store: pwa-asset-generator; pojedynczy PNG ze znaku: resvg."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0554
  program: favicons
  dziedzina: grafika
  plik: SKILL.md
  wersja-programu: "7.3.1"
---

# favicons — ikony strony i PWA z jednego znaku

Jedno polecenie zamienia znak marki w komplet plików, które przeglądarki, iOS, Android i Windows
pobierają z `<head>` strony, oraz w gotowe znaczniki do wklejenia. Polecenie na serwerze to polska
nakładka Danaco nad biblioteką `favicons` 7.3.1 (Node).

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `favicons` → Node, biblioteka `favicons` 7.3.1; `--version` nie istnieje |
| wynik | 31 obrazów, `manifest.webmanifest`, `browserconfig.xml`, `head.html` (25 znaczników) w ok. 1 s |
| błędy | brak pliku źródłowego: ślad stosu Node i kod 1 |

## Opcje

```
favicons ZNAK.svg [-o katalog] [--sciezka /ikony] [--nazwa "Marka"] [--krotka-nazwa M]
        [--tlo #hex] [--motyw #hex] [--jezyk pl-PL] [--tylko favicons,android,appleIcon,appleStartup,windows,yandex]
```

| Opcja | Znaczenie |
|---|---|
| `--sciezka` | adres katalogu ikon na stronie — z niego powstają `href` w `head.html` i w manifeście |
| `--nazwa`, `--krotka-nazwa` | `name` i `short_name` w manifeście (krótka — pod ikoną na ekranie telefonu) |
| `--tlo` | `background_color` i tło ikon bez przezroczystości (Apple Touch, kafelki) |
| `--motyw` | `theme_color` — kolor paska przeglądarki na Androidzie |
| `--tylko` | ogranicza zestaw; `favicons,android,appleIcon` pomija kafelki Windows |

## Co wdrożyć

Większość z 31 plików obsługuje stare systemy. Współczesnej stronie wystarczą:

1. `favicon.ico` (warstwy 16–64) — dla narzędzi pytających o `/favicon.ico`;
2. `icon.svg` — wektorowa favicona; `favicons` jej **nie tworzy**: skopiuj uproszczony znak i dopisz
   `<link rel="icon" href="/icon.svg" type="image/svg+xml">` (w SVG można dać wariant ciemny przez
   `@media (prefers-color-scheme: dark)`);
3. `apple-touch-icon.png` 180×180 z pełnym tłem — iOS zamienia przezroczystość na czerń;
4. w manifeście 192 i 512 px `"purpose": "any"` oraz **512 px `"purpose": "maskable"`** — tej
   `favicons` nie robi; daje ją `scripts/ikona-maskable.py` (przepis 2).

Favicona to znak, nie logo: w 16 px czytelna jest jedna litera albo prosty symbol na kontrastowym tle.
Pełny logotyp z napisem zamienia się w plamę — przygotuj osobny, uproszczony SVG do małych rozmiarów.

## Przepisy

### 1. Komplet ikon z przezroczystego znaku

```bash przepis
cat > znak.svg <<'EOF'
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"><circle cx="50" cy="50" r="44" fill="#1D4ED8"/><path d="M30 64 50 28 70 64z" fill="#F59E0B"/></svg>
EOF
favicons znak.svg -o ikony --sciezka /ikony --nazwa "Żuraw Ceramika" --krotka-nazwa "Żuraw" --tlo '#0B0D14' --motyw '#1D4ED8'
grep -o '"short_name": "[^"]*"' ikony/manifest.webmanifest
grep -c '<link\|<meta' ikony/head.html
echo "warstw w favicon.ico: $(magick identify ikony/favicon.ico | wc -l)"
# oczekiwane: 31 obrazow, 2 plikow, 25 znacznikow
# oczekiwane: "short_name": "Żuraw"
# oczekiwane: warstw w favicon.ico: 5
```

### 2. Ikona maskable i kontrola strefy bezpiecznej

Android przycina ikonę aplikacji do kształtu systemu (koło, zaokrąglony kwadrat). Ikona `maskable` ma
pełne tło, a całą treść w kole o średnicy 80% boku; ikona z `favicons` sięga brzegów i zostałaby ucięta.

```bash przepis
cat > znak.svg <<'EOF'
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"><circle cx="50" cy="50" r="44" fill="#1D4ED8"/><path d="M30 64 50 28 70 64z" fill="#F59E0B"/></svg>
EOF
favicons znak.svg -o ikony --tylko android > /dev/null
"$SKILL_DIR/scripts/ikona-maskable.py" --sprawdz ikony/android-chrome-512x512.png || echo "kod=$?"
"$SKILL_DIR/scripts/ikona-maskable.py" znak.svg '#0B0D14' ikony/maskable-512.png
# oczekiwane: WYCHODZI POZA STREFE
# oczekiwane: kod=1
# oczekiwane: maskable-512.png: najdalszy piksel treści 136 px od środka, strefa 205 px -> OK
```

Do manifestu dopisz: `{"src": "/ikony/maskable-512.png", "sizes": "512x512", "type": "image/png",
"purpose": "maskable"}`. `--udzial` (domyślnie 0,6) zmienia wielkość znaku na tle.

### 3. Strona bez PWA: zestaw okrojony i podgląd małej favicony

```bash przepis
cat > znak.svg <<'EOF'
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"><circle cx="50" cy="50" r="44" fill="#1D4ED8"/><path d="M30 64 50 28 70 64z" fill="#F59E0B"/></svg>
EOF
favicons znak.svg -o min --sciezka / --nazwa "Żuraw" --tylko favicons,android,appleIcon
ls min | grep -c mstile || true
magick min/favicon-16x16.png -filter point -resize 800% podglad-16.png
magick identify -format '%wx%h\n' podglad-16.png
# oczekiwane: 26 obrazow, 1 plikow, 22 znacznikow
# oczekiwane: 0
# oczekiwane: 128x128
```

Podgląd 16 px w powiększeniu 800% obejrzyj (Read na PNG) — tak ocenisz, czy znak jest czytelny.

## Pułapki

- `--sciezka` musi odpowiadać miejscu publikacji ikon; zła ścieżka daje 404 na wszystkich ikonach.
- Znak z cienkimi liniami i małym napisem w 16–32 px znika — uproszczony SVG do małych rozmiarów.
- `apple-touch-icon` z przezroczystego znaku dostaje tło `--tlo`; bez tej opcji — białe.
- `start_url` i `display` w manifeście dopisz według routingu strony (`"display": "standalone"` dla PWA).
- Źródło PNG mniejsze niż 512 px daje rozmyte duże ikony — używaj SVG albo PNG ≥ 1024 px.

## Pliki paczki

- `scripts/ikona-maskable.py` — ikona maskable ze znaku SVG na tle marki i kontrola strefy bezpiecznej
  (przepis 2); sięgnij przy każdej stronie z manifestem PWA. Działa w interpreterze `python-druk`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `favicons` · danaco-id-0554 · plik `SKILL.md`
