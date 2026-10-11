---
name: wails
description: "Wails 2.16 buduje aplikacje desktopowe z logiką w Go i interfejsem HTML/CSS/JS (Vanilla, React, Vue, Svelte, Lit, Preact z Vite) w systemowym WebView — małe binarki (około 9 MB) dla Linuksa i Windows z jednego serwera; metody Go wywołuje się z JS przez generowane powiązania. Na tym serwerze budowa wymaga -tags webkit2_41. Używaj zawsze, gdy pada „aplikacja desktopowa w Go”, „okno z interfejsem web dla programu Go”, „wails build”, „Package webkit2gtk-4.0 was not found”, „exe dla Windows z Go i HTML”. Backend w Rust to tauri, pełny Chromium i Node to electron, natywne widżety Go to fyne."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (okno tylko pod xvfb-run); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0909
  program: wails
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "2.16.0"
---

# wails

Wails łączy program Go z frontendem WWW w jednym pliku wykonywalnym. Okno rysuje systemowy
WebView: na Linuksie WebKitGTK, na Windows WebView2. Ten plik podaje drogę od pustego katalogu
do binarki dla Linuksa i Windows na tym serwerze oraz miejsca, w których budowa się wykłada.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `wails` → nakładka dodaje do PATH Go i Node z katalogu programów |
| wersja | Wails CLI v2.16.0 |
| WebKitGTK | tylko 4.1 — każde `wails build` na Linuksa z `-tags webkit2_41` |
| pamięć modułów Go | wspólna `GOMODCACHE=/danaco-nexus/danaco-cache/packages/go-mod`, zapisywalna; w sesji bez zmiennych: `. /etc/profile.d/51-danaco-cache.sh` |
| czasy | `wails build` szablonu vanilla z `npm install` 34 s; budowa dla Windows bez frontendu 14–20 s |
| ekran | brak — okno uruchamiaj `xvfb-run -a` z `timeout` |

Kiedy co innego: logika w Rust i najmniejszy rozmiar — `tauri`; potrzebny pełny Chromium,
Node w procesie głównym albo identyczny silnik na każdym systemie — `electron`; natywne widżety
bez HTML — `fyne`; aplikacja .NET — `avalonia-nowy`.

## Przepisy

Każdy przepis zakłada projekt od zera: `wails init -q` nie pyta o nic i nie inicjuje gita. Nie używaj `-ci` — wypisuje dane „GitHub workspace” i kończy się kodem 1, choć projekt powstaje.

### Projekt i binarka na Linuksa

```bash przepis
# limit: 600
. /etc/profile.d/51-danaco-cache.sh
wails init -n apka -d apka -t vanilla -q && cd apka
GOMAXPROCS=4 wails build -tags webkit2_41 -nocolour 2>&1 | grep -o 'Compiling application: Done'
file build/bin/apka | grep -o 'ELF 64-bit'
timeout 8 xvfb-run -a ./build/bin/apka > /dev/null 2>&1 || echo "okno=$?"
# oczekiwane: Compiling application: Done
# oczekiwane: ELF 64-bit
# oczekiwane: okno=124
```

Kod 124 to `timeout` zabijający działające okno — aplikacja wystartowała. Natychmiastowy kod 1
znaczy brak ekranu albo błąd w Go. Szablony: `wails init -l` (vanilla, react, vue, svelte, lit,
preact, każdy też w wersji `-ts`).

### Binarka dla Windows z tego serwera

```bash przepis
# limit: 600
. /etc/profile.d/51-danaco-cache.sh
wails init -n apka -d apka -t vanilla -q && cd apka
GOMAXPROCS=4 wails build -platform windows/amd64 -nocolour 2>&1 | grep -o "Built '.*apka.exe'"
file build/bin/apka.exe | grep -o 'PE32+ executable'
# oczekiwane: apka.exe
# oczekiwane: PE32+ executable
```

Odbiorca potrzebuje WebView2 (jest w Windows 10 i 11). Instalator NSIS: `-nsis` (wymaga
`makensis`). Uruchomienie bez Windows — strefa `maszyna-windows`.

### Powiązania Go → JavaScript

```bash przepis
# limit: 300
. /etc/profile.d/51-danaco-cache.sh
wails init -n apka -d apka -t vanilla -q && cd apka
grep 'func (a \*App) Greet' app.go
wails generate module > /dev/null 2>&1
cat frontend/wailsjs/go/main/App.d.ts | grep Greet
# oczekiwane: func (a *App) Greet(name string) string
# oczekiwane: export function Greet(arg1:string):Promise<string>;
```

Każda eksportowana metoda struktury przekazanej w `Bind` w `main.go` staje się funkcją JS
zwracającą `Promise`. Nazwy parametrów giną (`arg1`) — opisz je w komentarzu. Dane z frontu
waliduj w Go: frontend to niezaufany kod. Pliki w `frontend/wailsjs/` generuje Wails przy każdym
`build`/`dev` — nie edytuj ich ręcznie.

### Wersja i diagnoza środowiska

```bash przepis
wails version > v.txt 2>&1; head -1 v.txt
# oczekiwane: v2.16.0
```

`wails doctor` sprawdza Go, npm, GTK i WebKit, ale szuka `webkit2gtk-4.0` i zgłasza jego brak,
choć budowa z `-tags webkit2_41` działa — nie traktuj tego jako blokady.

## Opcje `wails build`

| Opcja | Działanie |
|---|---|
| `-tags webkit2_41` | Linux: WebKitGTK 4.1 zamiast 4.0 (obowiązkowe tutaj) |
| `-platform windows/amd64`, `linux/amd64`, `linux/arm64` | cel; kilka po przecinku |
| `-s` | pomija budowę frontendu (szybciej, gdy zmieniłeś tylko Go) |
| `-clean` | czyści `build/bin` przed budową |
| `-o nazwa` | nazwa pliku wynikowego |
| `-nsis` | instalator Windows przez NSIS |
| `-ldflags`, `-trimpath`, `-upx` | jak w `go build`; `-upx` wymaga programu `upx` |
| `-nocolour` | bez kodów kolorów — czytelny log w skrypcie |

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Package webkit2gtk-4.0 was not found` | serwer ma WebKitGTK 4.1 | `-tags webkit2_41` |
| `ERROR open …/wails.json: no such file` | `wails build` poza katalogiem projektu | `cd` do katalogu z `wails.json` |
| pusta biała strona w zbudowanej aplikacji | `-s` przy pustym `frontend/dist` (świeży projekt) | pierwszą budowę rób bez `-s` |
| aplikacja kończy się od razu | brak ekranu | `xvfb-run -a`, z `timeout` |
| `wails dev` wisi | tryb deweloperski czeka na zmiany i otwiera okno | na serwerze tylko `wails build` |
| budowa zajmuje wszystkie rdzenie | `go build` i Vite równolegle | `GOMAXPROCS=4`, `nice -n 10` |
| aplikacja nie startuje u odbiorcy na Linuksie | brak `libwebkit2gtk-4.1` | zależność w pakiecie (`nfpm`) albo AppImage |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `wails` · danaco-id-0909 · plik `SKILL.md`
