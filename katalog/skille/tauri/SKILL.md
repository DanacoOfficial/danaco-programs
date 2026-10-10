---
name: tauri
description: "Tauri CLI 2.11 buduje lekkie aplikacje desktopowe (i Android) z frontendem WWW (HTML, React, Vue, Svelte) i rdzeniem w Ruście na systemowym WebView (WebKitGTK 4.1, WebView2) zamiast własnego Chromium: tauri init nad istniejącym frontendem, komplet ikon z jednego logo, klucze podpisu aktualizacji, model uprawnień capabilities, CSP, budowa i paczki deb, rpm, AppImage. Używaj zawsze, gdy pada „aplikacja desktopowa z frontendem web i Rust”, „Tauri”, „ikony aplikacji ze logo”, „tauri build”, „capabilities”, „podpis aktualizacji”, „klient Danaco Console”. Wbudowany Chromium i Node to electron, Go z HTML wails, interfejs w Ruście dx."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (okno tylko pod xvfb-run); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0897
  program: tauri
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "2.11.5"
---

# tauri

Tauri łączy frontend WWW z rdzeniem w Ruście i wyświetla go w systemowym WebView, więc paczka
ma megabajty zamiast setek MB. Między stroną a Rustem stoi wąski most: komendy
`#[tauri::command]` i uprawnienia z `capabilities/`. Ten plik prowadzi przez szkielet, ikony,
klucze i bezpieczeństwo bez kompilacji oraz mówi, ile kosztuje pełna budowa na tym serwerze.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `tauri` → Node uruchamia `@tauri-apps/cli` z `zasoby/web-biblioteki/mobilne` |
| wersja | tauri-cli 2.11.5; `tauri info`: webkit2gtk-4.1 2.52.6, rustc i cargo 1.98.1, node 26.8.2 |
| `CARGO_HOME` | konta (`/danaco-nexus/danaco-cache/konta/<konto>/cargo`), zapisywalny — w sesji bez zmiennych `. /etc/profile.d/51-danaco-cache.sh` |
| pełna budowa | `tauri build --debug --no-bundle` szablonu: 104 s na 4 zadaniach, `target/` 3,2 GB |
| ekran | brak — okno aplikacji pod `xvfb-run -a` z `timeout` |

Kiedy co innego: identyczny silnik na każdym systemie, Node w procesie głównym — `electron`;
logika w Go — `wails`; interfejs pisany w Ruście — `dx`; C# z XAML — `avalonia-nowy`; zwykła
strona bez natywnego okna — serwer WWW, nie Tauri.

## Przepisy

### Szkielet nad istniejącym frontendem i stan domyślny

```bash przepis
bash "$SKILL_DIR/scripts/projekt-probny.sh" app > /dev/null && cd app
ls src-tauri | tr '\n' ' '; echo
python3 -c "import json; d=json.load(open('src-tauri/tauri.conf.json')); print('identifier', d['identifier']); print('csp', d['app']['security']['csp'])"
python3 -c "import json; print(json.load(open('src-tauri/capabilities/default.json'))['permissions'])"
# oczekiwane: Cargo.toml build.rs capabilities icons src tauri.conf.json
# oczekiwane: identifier com.tauri.dev
# oczekiwane: csp None
# oczekiwane: ['core:default']
```

`tauri init` bez `--ci` pyta interaktywnie. Flagi: `-A` nazwa aplikacji, `-W` tytuł okna,
`-D` katalog zbudowanego frontendu, `-P` adres serwera deweloperskiego. Stan domyślny wymaga
dwóch poprawek przed wydaniem: `identifier` (trwały identyfikator w systemie, np.
`pl.danaco.faktury` — skrypt przyjmuje go drugim argumentem) i `csp` (brak polityki).

### Komplet ikon z jednego logo

```bash przepis
bash "$SKILL_DIR/scripts/projekt-probny.sh" app > /dev/null && cd app
python3 "$SKILL_DIR/scripts/logo-probne.py" logo.png 1024
tauri icon logo.png -o src-tauri/icons > /dev/null 2>&1
ls src-tauri/icons | grep -E '^(icon.ico|icon.icns|128x128@2x.png|android|ios)$' | tr '\n' ' '
# oczekiwane: 128x128@2x.png android icon.icns icon.ico ios
```

Źródło: PNG z przezroczystością, co najmniej 1024 × 1024 — duże warianty (`Square310x310Logo.png`,
`StoreLogo.png`) z mniejszego źródła wyjdą rozmyte. Powstaje zestaw dla desktopu, iOS i Androida.

### Klucze podpisu aktualizacji

```bash przepis
tauri signer generate -w aktualizacje.key -p 'haslo-proby' --ci > wynik.txt 2>&1
ls aktualizacje.key aktualizacje.key.pub
grep -o "If you lose your private key OR password" wynik.txt
# oczekiwane: aktualizacje.key.pub
# oczekiwane: If you lose your private key OR password
```

Klucz prywatny nigdy nie trafia do repozytorium; w CI podawaj go zmiennymi
`TAURI_SIGNING_PRIVATE_KEY` i `TAURI_SIGNING_PRIVATE_KEY_PASSWORD`.

### Uprawnienia przed pierwszą budową

```bash przepis
bash "$SKILL_DIR/scripts/projekt-probny.sh" app > /dev/null && cd app
tauri permission ls > p.txt 2>&1 || head -1 p.txt
# oczekiwane: permission file not found, please build your application once first
```

Lista uprawnień powstaje z pierwszej budowy (`src-tauri/gen/schemas`); po niej `tauri permission ls`
wypisuje m.in. `core:default` i zestaw `core:window:default`, `core:event:default` itd.

### Budowa i uruchomienie

```bash przepis-bez-uruchomienia
# powód: pierwsza budowa kompiluje kilkaset crate'ów (104 s, 3,2 GB w target/) — za ciężka do każdego testu paczki
. /etc/profile.d/51-danaco-cache.sh
bash "$SKILL_DIR/scripts/projekt-probny.sh" app pl.danaco.faktury > /dev/null && cd app
CARGO_BUILD_JOBS=4 CARGO_TARGET_DIR="$TMPDIR/tauri-target" nice -n 10 tauri build --debug --no-bundle
timeout 10 xvfb-run -a "$TMPDIR/tauri-target/debug/app" || echo "okno=$?"
# oczekiwane: Built application at:
# oczekiwane: okno=124
```

Sprawdzone 10.10.2026: budowa zakończona, okno żyło do `timeout`. Paczki: `tauri build --bundles
deb` (także `rpm`, `appimage`); Windows i Android — `danaco-platformy`. Po pracy usuń
`CARGO_TARGET_DIR`.

## Bezpieczeństwo przed oddaniem

1. CSP w `tauri.conf.json`: `"security": {"csp": "default-src 'self'; img-src 'self' data:; connect-src 'self' https://api.klienta.pl"}`
   — bez `'unsafe-inline'`, `'unsafe-eval'` i `*`.
2. `capabilities/*.json`: tylko potrzebne uprawnienia, z zakresami (pliki tylko w `$APPDATA/**`),
   osobne zestawy dla okien o różnych rolach. `tauri add <wtyczka>` dopisuje domyślne
   uprawnienia wtyczki — przejrzyj je i zawęź.
3. Komendy `#[tauri::command]` to publiczne API: waliduj argumenty, nie przyjmuj surowych ścieżek
   ani poleceń powłoki.
4. Aktualizacje tylko podpisane; klucz prywatny poza repozytorium.
5. Przy każdej zmianie przejrzyj `git diff` plików `tauri.conf.json` i `capabilities/`;
   zależności: `cargo audit` albo `osv-scanner` na `Cargo.lock` i lockfile frontendu.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `tauri init` czeka | brak `--ci` | `--ci` z `-A -W -D -P` |
| `unexpected argument '--dist-dir'` | flaga z Tauri 1 | `--frontend-dist` (`-D`) |
| funkcja działa w dev, po budowie nie | brak uprawnienia w `capabilities/` | dodaj uprawnienie z zakresem |
| `permission file not found` | brak pierwszej budowy | `tauri build --debug --no-bundle` |
| aplikacja kończy się od razu | brak ekranu | `xvfb-run -a` z `timeout` |
| dysk znika po budowie | `target/` 3 GB i więcej | `CARGO_TARGET_DIR` w `$TMPDIR`, usuń po pracy |
| budowa zajmuje wszystkie rdzenie | domyślnie tyle zadań, ile wątków | `CARGO_BUILD_JOBS=4`, `nice -n 10` |
| różnice wyglądu między systemami | inny WebView na Linuksie i Windows | testuj na docelowych systemach (`maszyna-windows`) |
| ostrzeżenie `STATIC_VCRUNTIME is deprecated` | szablon Tauri 2.11 | nieszkodliwe na Linuksie |

## Pliki paczki

- `scripts/projekt-probny.sh` — minimalny frontend i `tauri init --ci`; drugi argument ustawia
  `identifier`. Użyj jako startu nowego projektu albo do sprawdzenia narzędzi bez dotykania projektu.
- `scripts/logo-probne.py` — jednolity PNG RGBA o zadanym boku jako źródło do `tauri icon`,
  gdy logo klienta jeszcze nie istnieje.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `tauri` · danaco-id-0897 · plik `SKILL.md`
